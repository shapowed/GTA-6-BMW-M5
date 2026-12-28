#pragma once
#include <stddef.h>
/* The size made, 0 if it does not fit in `room`. `split`: 200 is libdeflate's own. */
size_t pack_zlib(const void *in, size_t n, void *out, size_t room, unsigned split);
