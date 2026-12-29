# BMW M5 Competition (F90) for GTA 6
![BMW M5 at the airport](picture.jpg)

Replaces the Ocelot Jugular with a 2019 BMW M5 Competition: the maker's full detail model, working headlights, brake lights and indicators, crash damage, licence plate, its own wheels and BMW wheel caps.

**Original car by [bao481](https://www.gta5-mods.com/vehicles/2019-bmw-m5-f90-competition-add-on).** Shared here with their permission.

## What you need
- Your own copy of GTA VI, version 1.0.2.1, story mode
- VODKA, [VODKA Continued](https://git.gtahub.st/ClemEsBot1/vodka-continued) or [Darner](https://radicle.network/nodes/oak.radicle.garden/rad%3Az3ULDktgDAGeQZNxJa1e6gfoNzFzt)
- [VISE](https://github.com/letilav0/VISE) 1.0.1 or newer, installed for the one you use (Darner: 1.2.0 or newer)

## Install
1. Click the green **Code** button above, then **Download ZIP**, and unzip it.
2. Close the game and the launcher.
3. Double-click **INSTALL.cmd**. If it can't find your VODKA, Darner or game folder, it asks you to pick it.
4. **VODKA Continued only:** from now on, start with **Start with mods.cmd** in the VODKA folder. Otherwise the logos and wheel caps are missing.

To take the car out again, double-click **UNINSTALL.cmd**.

The installer only reads your game files and never changes them. Some tables and all shop parts belong to the game, so they are not in this download: the installer reads them from your own game and adds only our changes. Anything it replaces in the mod folder is backed up first.

## Darner
**New.** Tried in the game with Darner v2026.12.28.01 and VISE 1.2.0 and 1.2.1. If something is wrong, please open an issue and attach `mods\VODKA-CarPacks.log`.

- You need Darner v2026.12.25.01 or newer. The installer puts the car where your VISE is (beside `darner.exe`, or in Darner's folder `native`).
- Is Darner in a folder of its own, not in the game folder? Then start it with **Start Darner with mods.cmd**, which the installer makes there. Otherwise the logos and wheel caps are missing.
- In Darner, VISE 1.2.0 leaves out the logos and wheel caps, and with VISE 1.2.1 the game hangs on a black screen as soon as any texture mod is installed. The installer therefore replaces VISE's texture plugin with a changed one, only in Darner, and **UNINSTALL.cmd** puts the original back.
- **Black screen after updating or repairing VISE?** Close the game and run **INSTALL.cmd** again.
- If you move VISE to the other place, run **UNINSTALL.cmd** first and **INSTALL.cmd** again afterwards.
- The first start with the car takes about 10 seconds longer, and the game may load a little slower than without it.

## Good to know
- Every Jugular in the game becomes the M5.
- It works together with my [BMW M2](https://github.com/shapowed/GTA-6-BMW-M2). Install them in any order. Without the M2 mod, Cyphers get one fixed set of the game's own rims.
- Not perfect yet: reversing lights stay dark, the dials are a fixed picture, the front edge of the rear doors swings slightly inward, and hoods and bash bars in the shop are still shaped for the Jugular.
- For a V8 sound, see [Redline](https://github.com/ywsav/redline-suite) by ywsav (separate mod).

## In the mod shops
![BMW M5 from behind with the round exhaust tips and carbon ducktail](rear.jpg)

- **Exhausts:** four round tips (standard), square tips, or carbon wrapped tips, in the game's own metal and with the game's exhaust colours
- **Spoilers in carbon:** a ducktail comes with the car. The shop's wings are now shaped after real ones: Sports Wing = CSR-Automotive swan neck wing, Curved Wing = M5 CS, Cornered Wing = M Performance Spoiler Pro, Aggressive Wing = M Performance lip. They were drawn from photos, so they are close, not exact.
- **Body:** splitters, canards, diffusers, side skirts and roof scoops now follow the M5's shape
- What you pick in a shop stays. Take a part off and the standard one comes back.

## Changes
**1.3.0**
- Works with Darner too (new)
- The small light dots now move to the M5's lamps on an unmodified game too. Before, the installer skipped them with a note about "another mod"

**1.2.1**
- Rear lights stay on after a jump or a small knock (they used to go nearly dark)
- Works with VISE 1.1.0 too: it no longer turns the tail lights dark
- The shop's exhaust flames now come out of the four pipes

**1.2.0**
- New exhausts, carbon ducktail and four new spoilers
- Splitters, canards, diffusers, skirts and scoops fitted to the M5
- Wheels sit 1 cm further out, and the Track Racing Setup no longer pushes them out of the body
- No more red dots under the tail lights when braking

**1.1.0**
- Tail lights, brake lights and the other lamps now light up properly
- The BMW wheel caps stay on with every ready-made setup

Updating from an older version: run **INSTALL.cmd** from the new download. If you also have my M2, update both.

## Made with AI
Directed and checked in the game by shapowed. The conversion work, installer and scripts were made with Claude (Anthropic).

## Credits
The car belongs to bao481 and the people they credit: please ask them before you upload it anywhere else. Full list: [CREDITS.md](CREDITS.md). Fan project, not connected with BMW, Rockstar Games or Take-Two.
