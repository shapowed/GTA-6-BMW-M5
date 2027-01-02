# BMW M5 Competition (F90) for GTA 6
![BMW M5 at the airport](picture.jpg)

Replaces the Ocelot Jugular with a 2019 BMW M5 Competition: the maker's full detail model, working headlights, brake lights and indicators, crash damage, licence plate, its own wheels and BMW wheel caps.

**Original car by [bao481](https://www.gta5-mods.com/vehicles/2019-bmw-m5-f90-competition-add-on).** Shared here with their permission.

## What you need
- Your own copy of GTA VI, version 1.0.2.1, story mode
- A launcher that runs VISE: VODKA, [VODKA Continued](https://git.gtahub.st/ClemEsBot1/vodka-continued), Tequila, [Darner](https://git.gtahub.st/TrustNo1/Darner) or another one
- [VISE](https://github.com/letilav0/VISE), installed for your launcher. Best the newest one (1.0.1 at least, 1.2.0 for Darner)

## Install
1. Click the green **Code** button above, then **Download ZIP**, and unzip it.
2. Close the game and the launcher.
3. Double-click **INSTALL.cmd**. It finds your launcher and your game by itself. If you have several launchers, it asks which one.
4. Only if the installer says so at the end: start with the **Start with mods.cmd** it made. Otherwise start the game as always.

To take the car out again, double-click **UNINSTALL.cmd**.

The installer only reads your game files and never changes them. Some tables and all shop parts belong to the game, so they are not in this download: the installer reads them from your own game and adds only our changes. Anything it replaces in the mod folder is backed up first.

## If something does not fit
The installer no longer stops because your game is "another version". It looks for what it needs by content, also when your game files are packed differently, and leaves out only what it can't use:
- **Wheel list changed by another mod:** the car comes with the old car's wheels and parts. Change them in a mod shop.
- **Some shop parts are different:** those keep the old car's shape.
- **Light table is different:** the small light dots stay where the old car had them.

Something wrong? Open an issue and attach **install-report.txt** (the installer writes it next to INSTALL.cmd, without your Windows user name) and `mods\VODKA-CarPacks.log`.

**Darner with VISE 1.2.0 or 1.2.1:** the installer replaces VISE's texture plugin there, or the logos are missing (1.2.0) or the screen stays black (1.2.1). **UNINSTALL.cmd** puts it back. After repairing VISE, run **INSTALL.cmd** again. Newer VISE versions do not need this.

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
**1.3.1**
- No more "Your game is another version than this mod was made for" on a game that is 1.0.2.1
- Installs for any launcher with VISE, Tequila included, and finds the launcher and the game by itself
- Tried in the game with Tequila 1.1.0 and 2.0.0 (VISE 1.3.0)
- The BMW wheels and lamps no longer go missing when VISE's texture plugin takes over the loader's place
- Works together with mods that change the same game files, where possible; what does not fit is left out with a note
- New file install-report.txt for questions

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
