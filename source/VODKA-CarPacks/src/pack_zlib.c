/* zlib streams as small as libdeflate (Eric Biggers, MIT) can make them.
 * The game's own streams are libdeflate's level 12 to the byte, and a changed one
 * has to fit where the game's lies. When level 12 as it is comes out a few bytes
 * too long, blocks that end elsewhere usually save them: libdeflate ends one when
 * what it sees has changed by 200/512, and here that number can be another.
 * One file with the compressor in it, because this is private to it. */
static __declspec(thread) unsigned pack_split = 200;
#define PACK_SPLIT pack_split
#include "deflate_compress.c"
#include "pack_zlib.h"

size_t pack_zlib(const void *in, size_t n, void *out, size_t room, unsigned split)
{
	struct libdeflate_compressor *c = libdeflate_alloc_compressor(12);
	size_t made;
	if (!c)
		return 0;
	pack_split = split;
	made = libdeflate_zlib_compress(c, in, n, out, room);
	libdeflate_free_compressor(c);
	return made;
}