/*
 * Darner's native mode (its default since December 2026): the game is a Windows
 * program of its own there, with no DirectStorage of a runner's between it and
 * its archives, so there is no queue to hook. Its files are read with ReadFile,
 * and Darner looks for mods that change what is read: one that has put a
 * function of its own where kernelbase.dll keeps the address of NtReadFile gets
 * every read of the archives whole and finished (Darner's
 * native/crates/darner-pc/src/mods/file_reads.rs). That is what this does.
 *
 * What is read is still packed (zlib) and the game unpacks it itself, so the
 * replacement has to be a zlib stream too, and no longer than the game's own at
 * that place. pack_zlib.c makes such streams; what is made is kept beside the
 * replacement as <file>.packed and made anew when the replacement changes.
 *
 * Since 1.2.0 (2027-01-02) also for the native modes that come from Darner's
 * (Tequila, Vodka Continued, Suspect, Clancy). Those do not look for such a
 * mod: their reads may end later, and may take in a part of a piece or several
 * pieces. So: NtReadFile is also replaced in the native module's own imports, a
 * read that is still under way is waited for before the caller gets it back,
 * and whatever part of a listed piece lies in a read is replaced.
 *
 * This file is GPL-3.0-or-later, as the rest of VODKA-CarPacks.
 */

#include "libdeflate.h"
#include "pack_zlib.h"

typedef struct IoStatus {
    void *status;
    uintptr_t bytes;
} IoStatus;
typedef LONG(NTAPI *NtReadFileFn)(HANDLE, HANDLE, void *, void *, IoStatus *, void *, ULONG, LARGE_INTEGER *, ULONG *);

static NtReadFileFn g_read;

/* ---- the packed replacements ---- */

#define PACKED_MAGIC 0x31304b434150ull /* "PACK01" */
typedef struct PackedHead {
    uint64_t magic, plain_hash;
    uint32_t plain_size, packed_size;
} PackedHead;

typedef struct Packed {
    HANDLE done;    /* set once `bytes` says what there is */
    uint8_t *bytes; /* NULL: it could not be made */
    uint32_t size;
    volatile LONG checked; /* 1: the game's own stream there unpacks to the size the manifest says; -1: it does not */
    volatile LONG said;
    uint32_t room;         /* how long the game's own stream is */
    SRWLOCK lock;
} Packed;
static Packed *g_packed; /* one for each of g_entries */
static volatile LONG g_next_to_pack;

static uint64_t hash_of(const uint8_t *p, size_t n) {
    uint64_t h = 0xcbf29ce484222325ull, w;
    for (; n >= 8; p += 8, n -= 8) {
        memcpy(&w, p, 8);
        h = (h ^ w) * 0x100000001b3ull;
        h ^= h >> 29;
    }
    while (n--) h = (h ^ *p++) * 0x100000001b3ull;
    return h;
}

/* Whether a zlib stream unpacks to exactly these bytes (or, without them, to so many). */
static int unpacks_to(const uint8_t *packed, size_t packed_size, const uint8_t *plain, uint32_t size) {
    struct libdeflate_decompressor *d = libdeflate_alloc_decompressor();
    uint8_t *out = (uint8_t *)VirtualAlloc(NULL, size, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    size_t used = 0, made = 0;
    int ok = d && out &&
             libdeflate_zlib_decompress_ex(d, packed, packed_size, out, size, &used, &made) == LIBDEFLATE_SUCCESS &&
             made == size && (!plain || memcmp(out, plain, size) == 0);
    if (out) VirtualFree(out, 0, MEM_RELEASE);
    if (d) libdeflate_free_decompressor(d);
    return ok;
}

static uint8_t *kept_packed(const wchar_t *path, const uint8_t *plain, uint32_t plain_size, uint64_t hash, uint32_t *size) {
    PackedHead head;
    DWORD got;
    uint8_t *bytes = NULL;
    HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (f == INVALID_HANDLE_VALUE) return NULL;
    if (ReadFile(f, &head, sizeof head, &got, NULL) && got == sizeof head && head.magic == PACKED_MAGIC &&
        head.plain_hash == hash && head.plain_size == plain_size && head.packed_size && head.packed_size < 0x40000000) {
        bytes = (uint8_t *)VirtualAlloc(NULL, head.packed_size, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
        if (bytes && (!ReadFile(f, bytes, head.packed_size, &got, NULL) || got != head.packed_size ||
                      !unpacks_to(bytes, head.packed_size, plain, plain_size))) {
            VirtualFree(bytes, 0, MEM_RELEASE);
            bytes = NULL;
        }
        *size = head.packed_size;
    }
    CloseHandle(f);
    return bytes;
}

static void keep_packed(const wchar_t *path, const uint8_t *bytes, uint32_t size, uint32_t plain_size, uint64_t hash) {
    PackedHead head = {PACKED_MAGIC, hash, plain_size, size};
    wchar_t part[MAX_PATH + 8];
    DWORD a = 0, b = 0;
    HANDLE f;
    int ok;
    swprintf_s(part, MAX_PATH + 8, L"%s.new", path);
    f = CreateFileW(part, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, 0, NULL);
    if (f == INVALID_HANDLE_VALUE) return; /* made again at the next start */
    ok = WriteFile(f, &head, sizeof head, &a, NULL) && a == sizeof head && WriteFile(f, bytes, size, &b, NULL) && b == size;
    CloseHandle(f);
    if (!ok || !MoveFileExW(part, path, MOVEFILE_REPLACE_EXISTING)) DeleteFileW(part);
}

static void pack_entry(size_t i) {
    static const unsigned splits[] = {200, 190, 160, 140}; /* the first is the compressor's own */
    Entry *e = &g_entries[i];
    Packed *p = &g_packed[i];
    const uint8_t *plain = (const uint8_t *)bytes_of(e);
    wchar_t path[MAX_PATH];
    uint8_t *best = NULL, *next;
    uint64_t hash;
    size_t room, made;
    uint32_t size = 0;
    ULONGLONG since = GetTickCount64();
    int k;
    if (!plain) return; /* bytes_of has said why */
    hash = hash_of(plain, e->size);
    if (swprintf_s(path, MAX_PATH, L"%s.packed", e->path) < 0) path[0] = 0;
    if (path[0] && (best = kept_packed(path, plain, e->size, hash, &size)) != NULL) {
        p->size = size;
        p->bytes = best;
        return;
    }
    room = (size_t)e->size + e->size / 1000 + 1024;
    for (k = 0; k < 4; k++) {
        next = (uint8_t *)VirtualAlloc(NULL, room, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
        if (!next) break;
        made = pack_zlib(plain, e->size, next, room, splits[k]);
        if (made && (!best || made < size)) {
            if (best) VirtualFree(best, 0, MEM_RELEASE);
            best = next;
            size = (uint32_t)made;
        } else {
            VirtualFree(next, 0, MEM_RELEASE);
        }
    }
    if (!best || !unpacks_to(best, size, plain, e->size)) {
        if (best) VirtualFree(best, 0, MEM_RELEASE);
        say("%ls could not be packed; the archive's bytes are read", e->path);
        return;
    }
    if (path[0]) keep_packed(path, best, size, e->size, hash);
    say("packed %ls: %u bytes from %u, %llu ms (kept for the next start)", e->path, size, e->size, GetTickCount64() - since);
    p->size = size;
    p->bytes = best;
}

static DWORD WINAPI packer(LPVOID unused) {
    LONG i;
    (void)unused;
    while ((i = InterlockedIncrement(&g_next_to_pack) - 1) < (LONG)g_count) {
        __try {
            pack_entry((size_t)i);
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            say("packing %ls failed (0x%08lx); the archive's bytes are read", g_entries[i].path, GetExceptionCode());
            g_packed[i].bytes = NULL;
        }
        SetEvent(g_packed[i].done);
    }
    return 0;
}

/* ---- the reads ---- */

#define ROOM_MAX (64u << 20)
static uint64_t g_reach; /* the largest piece listed: how far before a read a piece can begin and still lie in it */

/* Looks once at the game's own piece, through a handle of our own: is it what the manifest was made for? */
static int piece_ok(Entry *e, Packed *p, HANDLE file, uint32_t whole_read) {
    wchar_t path[MAX_PATH * 2];
    uint32_t room = e->room ? e->room : whole_read;
    uint8_t *b = NULL;
    HANDLE f;
    LONG ok = -1;
    DWORD n;
    if (p->checked) return p->checked > 0;
    if (!room || room > ROOM_MAX) return 0;
    AcquireSRWLockExclusive(&p->lock);
    if (!p->checked) {
        n = GetFinalPathNameByHandleW(file, path, MAX_PATH * 2, FILE_NAME_NORMALIZED);
        f = n && n < MAX_PATH * 2 ? CreateFileW(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, NULL, OPEN_EXISTING, 0, NULL) : INVALID_HANDLE_VALUE;
        if (f != INVALID_HANDLE_VALUE) {
            IoStatus io = {0};
            LARGE_INTEGER at;
            at.QuadPart = (LONGLONG)e->offset;
            b = (uint8_t *)VirtualAlloc(NULL, room, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
            if (b && g_read(f, NULL, NULL, NULL, &io, b, room, &at, NULL) == 0 && io.bytes == room && unpacks_to(b, room, NULL, e->size)) ok = 1;
            if (b) VirtualFree(b, 0, MEM_RELEASE);
            CloseHandle(f);
        }
        if (ok < 0) say("what the game has in %s at 0x%llx does not unpack to %u bytes (another game version?); left as it is", e->suffix, e->offset, e->size);
        p->room = room;
        InterlockedExchange(&p->checked, ok);
    }
    ReleaseSRWLockExclusive(&p->lock);
    return p->checked > 0;
}

static Entry *first_from(uint64_t offset) {
    size_t lo = 0, hi = g_count;
    while (lo < hi) {
        size_t mid = (lo + hi) / 2;
        if (g_entries[mid].offset < offset) lo = mid + 1;
        else hi = mid;
    }
    return g_entries + lo;
}

static void replace_read(HANDLE file, uint8_t *buffer, ULONG length, uint64_t offset, Entry *e) {
    char name[MAX_PATH * 3];
    uint64_t end = offset + length, done_to = 0;
    int named = 0;
    for (; e < g_entries + g_count && e->offset < end; e++) {
        Packed *p = &g_packed[e - g_entries];
        uint64_t from, to;
        LONG n;
        if (e->room ? e->offset + e->room <= offset : e->offset != offset) continue; /* without a #room: only a read of just this piece */
        if (done_to && e->offset < done_to) continue;                                 /* listed twice: the first one counts */
        if (!named) {
            if (!handle_name(file, name, sizeof name)) return;
            named = 1;
        }
        if (!ends_with(name, e->suffix) || !piece_ok(e, p, file, length)) continue;
        WaitForSingleObject(p->done, INFINITE);
        if (!p->bytes) continue;
        if (p->size > p->room) {
            if (!InterlockedExchange(&p->said, 1))
                say("%ls takes %u bytes packed, the game has room for %u; left as it is", e->path, p->size, p->room);
            continue;
        }
        from = e->offset > offset ? e->offset : offset;
        to = e->offset + p->size < end ? e->offset + p->size : end;
        if (from < to) memcpy(buffer + (from - offset), p->bytes + (from - e->offset), (size_t)(to - from)); /* (what stands behind a stream is not looked at) */
        done_to = e->offset + 1;
        n = InterlockedIncrement(&g_replaced);
        if (n <= 40 || (n & 255) == 0)
            say("read %ld replaced: %s at 0x%llx, %u bytes in %u of %u <- %ls", n, e->suffix, e->offset, e->size, p->size, p->room, e->path);
    }
}

static LONG NTAPI read_hook(HANDLE file, HANDLE event, void *apc, void *context, IoStatus *io, void *buffer, ULONG length,
                            LARGE_INTEGER *offset, ULONG *key) {
    uint64_t at = offset ? (uint64_t)offset->QuadPart : 0;
    LONG status = g_read(file, event, apc, context, io, buffer, length, offset, key);
    Entry *e;
    if ((status != 0 && status != 0x103) || !offset || (int64_t)at < 0 || !io) return status;
    /* Almost every read ends here: nothing listed begins in it or shortly before it. */
    e = first_from(at > g_reach ? at - g_reach : 0);
    for (; e < g_entries + g_count && e->offset < at + length; e++)
        if (e->room ? e->offset + e->room > at : e->offset == at) break;
    if (e < g_entries + g_count && e->offset < at + length) {
        DWORD error = GetLastError();
        __try {
            /* Still under way (0x103): wait here, the caller has not been told yet. Looking at the status takes nothing from whoever waits for the event. */
            if (status == 0x103 && !apc) {
                ULONGLONG since = GetTickCount64();
                while (*(volatile LONG *)&io->status == 0x103 && GetTickCount64() - since < 20000) SwitchToThread();
            }
            if ((status == 0 || !apc) && *(volatile LONG *)&io->status == 0 && io->bytes == length)
                replace_read(file, (uint8_t *)buffer, length, at, e);
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            say("a bad access (0x%08lx) in a read at 0x%llx", GetExceptionCode(), at);
        }
        SetLastError(error);
    }
    return status;
}

/* The native modes that are known, by the module the game's code is in. */
static HMODULE native_module(void) {
    static const wchar_t *const names[] = {L"darner_native.dll", L"tequila_native.dll", L"hustler_game.dll", L"suspect_native.dll", L"clancy_native.dll"};
    HMODULE m = NULL;
    int i;
    for (i = 0; i < 5 && !m; i++) m = GetModuleHandleW(names[i]);
    return m;
}

/* Where a module keeps the address of NtReadFile. */
static void **read_slot(HMODULE module) {
    uint8_t *base = (uint8_t *)module;
    IMAGE_NT_HEADERS64 *nt;
    IMAGE_IMPORT_DESCRIPTOR *d;
    if (!base) return NULL;
    nt = (IMAGE_NT_HEADERS64 *)(base + ((IMAGE_DOS_HEADER *)base)->e_lfanew);
    if (!nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress) return NULL;
    d = (IMAGE_IMPORT_DESCRIPTOR *)(base + nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress);
    for (; d->Name; d++) {
        IMAGE_THUNK_DATA64 *names;
        size_t i;
        if (_stricmp((const char *)(base + d->Name), "ntdll.dll") != 0 || !d->OriginalFirstThunk) continue;
        names = (IMAGE_THUNK_DATA64 *)(base + d->OriginalFirstThunk);
        for (i = 0; names[i].u1.AddressOfData; i++) {
            if (names[i].u1.Ordinal & IMAGE_ORDINAL_FLAG64) continue;
            if (strcmp((const char *)((IMAGE_IMPORT_BY_NAME *)(base + names[i].u1.AddressOfData))->Name, "NtReadFile") == 0)
                return (void **)(base + d->FirstThunk) + i;
        }
    }
    return NULL;
}

/* Called while the native mode loads its mods, before the game opens a file. The hook has to stand when this returns: Darner looks for it once, right after.
 * (The threads begin when the loading is over; a read that comes before its replacement is packed waits for it.) */
static void native_start(void) {
    void **slot, **own;
    size_t i;
    int t;
    load_manifests();
    if (!g_count) return;
    slot = read_slot(GetModuleHandleW(L"kernelbase.dll"));
    own = read_slot(native_module());
    g_packed = (Packed *)calloc(g_count, sizeof *g_packed);
    if (!slot || !g_packed) {
        say("native: kernelbase's NtReadFile was not found; car packs are off");
        return;
    }
    for (i = 0; i < g_count; i++) {
        if (g_entries[i].room > g_reach) g_reach = g_entries[i].room;
        InitializeSRWLock(&g_packed[i].lock);
        g_packed[i].done = CreateEventW(NULL, TRUE, FALSE, NULL);
        if (!g_packed[i].done) {
            say("native: no event could be made; car packs are off");
            return;
        }
    }
    for (t = 0; t < 2; t++) {
        HANDLE h = CreateThread(NULL, 0, packer, NULL, 0, NULL);
        if (h) CloseHandle(h);
        else if (t == 0) {
            say("native: no thread could be made; car packs are off");
            return;
        }
    }
    g_read = (NtReadFileFn)*slot;
    if (!patch_slot(slot, (void *)read_hook)) {
        say("native: the reads could not be hooked; car packs are off");
        return;
    }
    if (own && !patch_slot(own, (void *)read_hook)) say("native: the module's own NtReadFile could not be hooked");
    say("native: the game's reads are hooked; car packs are on, %u reads listed", (unsigned)g_count);
}
