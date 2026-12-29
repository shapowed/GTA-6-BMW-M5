# VISE's texture plugin, changed for Darner
`files/darner/vise-textures.asi` is `plugins/vise-textures` of [VISE](https://github.com/letilav0/VISE) v1.2.0 by letilav0 (MIT, see `LICENSE`) with `darner.patch`, changed by shapowed on 2026-12-27 and 2026-12-28. It is not an official VISE file; please don't report problems with it there.

- finds Darner's module, which reads the texture files itself
- shows added textures to it too (VISE 1.2.0 can only replace textures with such a launcher)
- asks the game to load the added textures' smallest sizes, as VISE does elsewhere
- lets go of the hook that VISE 1.2.1's own `xinput1_4.dll` puts into Darner; otherwise the game waits for it on a black screen

To build it: get VISE v1.2.0, apply the patch, build the target `vise_textures`.
