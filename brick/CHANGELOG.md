# Changelog — Slot. for TrimUI Brick

## Unreleased
- HOME → Emulation now has a page for every system, not only Game Boy / GBC, Game Boy Advance, NES, SNES and PlayStation. Genesis / Mega Drive, Master System, Game Gear, Arcade, TurboGrafx-16, Atari 2600, Intellivision, Atari Lynx, Atari 7800, Game & Watch, ColecoVision, Atari 5200, Atari 800, Vectrex, Sega 32X, Nintendo 64, Nintendo DS and PSP each open Shader, Overlay and Aspect, the same rows the first five have. Their Shader is now their own: it used to be shared (the television systems all used the NES's, Game Gear, Lynx and the other handhelds the Game Boy's), so changing it for one moved the rest. A system you haven't changed still starts on what it was using, so nothing looks different until you pick a shader. Emulation → Aspect, the setting for every system, is now the last row of the longer list.
- PSP games now run at playable speed. PPSSPP was starting on its slowest setting, the plain interpreter, because Slot never told it to use its dynarec (JIT) the way RetroArch does; on the Brick's and SP's A53 cores that is a few frames a second, so games looked broken. Slot now sets the PSP's CPU to JIT, and turns off the 16x texture filtering and texture-pack lookup PPSSPP starts with, which the Brick's and SP's GPUs cannot afford, and sets Cross as the confirm button. Whether a given game keeps full speed still depends on the game: lighter 2D and early-3D titles are the ones to start with (`docs/curated/curated-psp.csv`). If a PSP or N64 game still will not start, `Slot/Logs/slot.log` now carries the core's own warnings and errors (up to 300 lines a launch). HOME → Update now also refreshes PPSSPP's own data folder (`Slot/BIOS/PPSSPP`: fonts, shaders, compatibility lists), which an update never carried before, so a card that missed it gets it; nothing else under `Slot/BIOS` is touched.
- Scrolling left or right along the shelf no longer jumps backward visually when a frame is slow. The titles were already advancing, but a stall while the next cartridge faces were drawn could make the row slide the wrong way, often about every sixth press on the Brick. The scroll now always settles on the title you moved to.
- Vectrex games that ship with a hack variant no longer look like duplicates on the title card. Armor Attack, Bedlam, Pole Position, Solar Quest and Star Castle each have a spinner-hack version, and Star Trek a controller-hack version; the card had dropped the bracketed part, so each pair read the same. The plain game keeps the short name, and the variant now shows it, like "Armor Attack (Spinner Hack)". The same rule applies on every system.
- The pause menu (tap Home in a game) has a new SHADER row, after Aspect. It names the shader in use, and while it is picked a small close-up of the game in each shader the system has sits beside the menu, the one in use outlined. Left/Right or A steps through them, and L1/R1 step them from anywhere in the menu; the choice takes effect at once and is kept for that system. In a game, L1 and R1 stay the game's own buttons (the GBA's L and R); SELECT+A / SELECT+B and the quick menu still change the shader too.
- New "Sharp" shader, now the GBA's default: each game pixel stays a crisp square and only the edge between two pixels is softened, so the GBA's picture, drawn about 4.27 times its size on the Brick, no longer has uneven rows and columns. The GBA had been on "Grid" since the first Slot. That shader darkens every game pixel's edges, which at a scale that isn't a whole number lands unevenly and made text hard to read. A GBA still on Grid from before is moved to Sharp once; Grid can be chosen again and is then kept. Shaders by system: GBA Off, Sharp, LCD3x, Grid, Dot; GB and GBC Off, Sharp, Grid, Simpletex; NES, SNES and PlayStation Off, Sharp, Grid.
- GBA carts are Slot's original drawing again (the moulded GAME BOY ADVANCE lettering, the arrow and the label well), now with the open bottom edge seen from a little below: a lit lip, then the green board and its gold contacts in the mouth. The cart reads as tilted rather than flat, and its turn uses the same front.
- See-through carts (the smoky GBC-only paks, the coloured clear ones, crystal and glitter, on GB, GBC, GBA and NES) are really see-through now: whatever is behind them, the wallpaper or the shelf, shows through the plastic in its colour, most through the thin top and flat face, less through the moulded screw post and rails, and hardly at all where the walls are seen edge on round the outline. Inside a Game Boy or GBA pak you see its board as it is modelled in Blender: the green board with its traces, the chips, the battery, the gold contacts, the screw post and the rails that hold the board, softer the deeper they lie. The label stays solid paper. The plastic still glows in its colour where it is clear, light comes through its edges and top, a bright rim catches the edge, and a gloss streak slides across it as it scrolls along the shelf and swings over it as it turns to go in; the turn starts from the see-through face and thickens into the turning cart over its first frames. It is two extra quads per see-through cart and a picture worked out once per cart, so it costs next to nothing on the Brick, SP and RG280V. Opaque carts are unchanged and still never show their board.
- An opaque GBA cart's turn now starts from the same picture as its shelf face: the board edge and gold contacts in its open bottom lip no longer vanish as the turn begins.
- PlayStation discs have smooth round edges, outside and round the hole, on the shelf and as they turn (and on the RG280V's smaller turn). A disc's label scan is used for the print only; the clear hub and mirror ring are Slot's own, so the hub is no longer a dark, lumpy, off-centre ring.
- Cache achievement sets no longer loops a "Cached N achievement sets" toast. Playing a game while online already saved its set, but not which cart it belonged to, so a later cache pass (or the background pass for favorites and recently played games) kept finding the same sets, announcing them as newly cached, and starting again — including after a reboot. Those sets are now marked as already on the card, and the toast only appears for sets that were actually downloaded.
- Starting a game now always shows the cart's whole trip: it turns, slides all the way into the slot and sits there a moment before the game comes up, and coming back out it slides out and turns back every time. Before, a slow moment while the game was loading (the emulator starting, the save state being read or written, the cart's turn being drawn for the first time) could make the cart jump straight to the end, so the slide into the console was often missed, more so on a game's first launch. On the RG280V the emulator now starts only after the seated cart is on the screen. The turn before the slide is also 20% quicker (about 1.6 seconds instead of 1.9); the slide itself is unchanged.
- Vectrex games no longer play as two squashed copies of the picture in pink and blue. The Vectrex core draws in the old 15-bit colour format (0RGB1555), which Slot refused and then read as 32-bit colour, so each row came out as two rows side by side with the white vectors tinted. Slot now reads that format, and the picture is one, in white.
- Every animation is about 40% faster on every platform that shares this code (Brick, SP, Android, RG280V): shelf scrolling, cart turns, the slide into and out of the slot, the label peel, menu and lid opens, link-cable motion, toasts sliding in, the slot-name fade, power on and off, and the rest. The turn is about 1.9 seconds instead of 2.6, the slide into the slot is 0.52 seconds instead of 0.73. Toast, HUD, and slot-name hold times, and how long an unlock toast stays up, are unchanged so they can still be read and enjoyed.
- The Vectrex shelf now shows the game's overlay art on the console's screen, not the whole box cover. The cover already pictured that overlay under the VECTREX wordmark, so the screen was showing two images.
- The Companion (Pip) is removed from Slot completely: its HOME → Companion screen, its missions, streaks and XP, its toasts and sounds, and its pictures. It was never in a release. A `Slot/Config/companion.txt` left on a card is no longer read, and can be deleted.
- HOME → Online → RetroAchievements → Cache achievement sets now opens a list of systems on the card so you can choose which games to cache (Select all / None, or press Right on a system to pick individual games), then Cache selected. The last choice is remembered. Caching keeps going if you leave the screen: coming back shows live progress, and a short toast appears when it finishes. Starring or starting a game still queues its set in the background, as do favorites and the last 20 games you played.
- The Slot OS boot logo now reads "slotted": the original pixel "slot" letters with a red graffiti "ted" tagged onto them.
- HOME → Apps → GrainBrick no longer closes straight away on Slot OS: GrainBrick's NumPy needs zlib (`libz.so.1`), which Slot OS does not have, so the Python runtime now carries one in `Slot/Apps/python/lib/compat`.
- The Anbernic RG280V port (a separate OpenDingux build called Slotted; the Brick and SP cards are unchanged) now cross-compiles the shelf, letterboxed at 320×240, hides the N64, DS and PSP shelves, and can start the 21 shipped systems through standalone emulators already on an Adam card.
- HOME has a new Apps menu (Brick only), for apps you have put on the card yourself. Its first is [GrainBrick](https://github.com/ETRNLIAM/GrainBrick), ETRNLIAM's granular ambient sound instrument: put the contents of its release's `grainbrick-beta2/` folder in `Slot/Apps/GrainBrick/` (or the folder itself in `Slot/Apps/`), and HOME → Apps → GrainBrick opens it. Slot saves, steps aside so GrainBrick has the screen, sound and buttons, and comes back on the shelves when you quit it (START + SELECT). GrainBrick is not included with Slot (its licence does not allow passing it on); until it is on the card, its row says Unavailable. The card now carries what it needs to run, which neither the stock firmware nor Slot OS has: Python 3.12 with pygame in `Slot/Apps/python/` (about 70 MB), which shows the app's screen on the Brick's display, a stand-in for the Brick's buttons as a joystick, and a SoundTouch built for the Brick (GrainBrick's own needs a newer system). Its output goes to `Slot/Logs/apps.log`.
- HOME → Cart Art can now fetch art from ScreenScraper for every system, not only GB, GBC, GBA, NES and SNES. Slot fits each picture to its cart by itself: it finds the label on a cart photo or label scan, straightens it, trims the backdrop and borders, cuts or extends it to the cart's label shape, evens the colour and sharpens it, so the label sits on the cart like a real one. When a game has no label picture it uses its box cover, then its logo (a Game & Watch shows the handheld itself, an arcade game its marquee). Labels are now twice as sharp. It is on by default and needs your free ScreenScraper account: log in on HOME → Cart Art → SCREENSCRAPER with the on-screen keyboard, test the login (it shows your daily lookups) and sign out there too; GET CART ART takes you to the login if you haven't. Each game is fetched and fitted once, then kept in `Labels/`. ScreenScraper is now the only source: the old art set and LaunchBox pictures are gone, and FIND A LABEL searches ScreenScraper too.
- `Slot/System/licenses` now has every licence on both cards: the RG35XX SP card gains the ones it was missing (FCEUmm, Snes9x, PCSX ReARMed, FBNeo, gw-libretro, rcheevos, libchdr, sevenz-rust2, the overlays, the sounds and the new cores), and both gain Open Sans (OFL) and the Nerd Font symbols (MIT). Genesis Plus GX and FinalBurn Neo are listed under their own non-commercial licences, shipped in full, and Handy under zlib, no longer as GPL.
- Every shelf's cart now turns at the same unhurried pace before it goes in: the turn eases in and out, finishes, and the cart rests a moment before it drops straight into the slot. A Game & Watch opens or lights up over the same time. GB, GBC, GBA, NES and SNES carts now turn too: once round, showing their edge and back, then down into the slot; a PlayStation disc spins as it turns over.
- Every cart is now a real 3D model, on the shelf and as it turns: the GB, GBC, GBA, NES, Famicom, SNES (US and PAL) carts and the PlayStation disc have their moulded lettering, label wells, ridges, screws and stickers, and their real sides, back and connector end. Each still takes the shell colour you chose for that game, clear and glitter shells included. The other systems' carts gained their backs and bottoms too: screws, stickers, moulded maker's text, grips and the connector's opening with its contacts; the Vectrex has its vents and handle, the UMD its read window.
- New shelves: ColecoVision (`Games/COLECO`, gearcoleco), Atari 5200 (`Games/A5200`, a5200), Atari 800 (`Games/A800`, atari800), Vectrex (`Games/VECTREX`, vecx), 32X (`Games/32X`, PicoDrive), Nintendo DS (`Games/NDS`, melonDS), Nintendo 64 (`Games/N64`, mupen64plus-next) and PSP (`Games/PSP`, PPSSPP; `.iso`, `.cso`, `.chd`, `.pbp`). Library → Systems shows or hides each one, and a label picture in `Labels/<that folder>` sits on the cart.
- A cart label whose picture is not the shape of its cart's label window is no longer cropped: a near fit is eased to fit, anything further off is shown whole with the colour round its edge filling the rest, so no title or logo is cut off.
- The RG280V build (Slotted) is offline by design: it never makes a network call (no ScreenScraper, time server or link play); its cart art comes preloaded on the card.
- The PC Engine HuCard's gold contacts show on the shelf and as it turns; they had rendered almost black.
- North American carts only: every SNES game is drawn on the US cart (the PAL / Super Famicom shape is gone from the cart menu, and a shape saved by an older Slot is ignored), and a NES game released in North America, "(Japan, USA)" titles such as Excitebike and Punch-Out!! included, is on the grey NES cart with its North American label. Only Japan-only games keep the Famicom cart.
- The Genesis cart has real depth: rounded edges, raised side bulges with ridged grips, and the label sunk in its well; it tips toward you as it turns. The N64 cart is the real rectangular Game Pak with straight sides and a ridged, rounded top.
- The Vectrex shelf shows the console itself, switched off, with the game's art dim on its screen. Picked, it turns round, its screen lights up, and it goes in lit.
- Each new shelf has its own cart: the ColecoVision, 5200 and 32X carts, a 5¼" floppy for the Atari 800, the DS card, the N64 cart and a UMD for PSP. Each turns until its contacts point down and goes into the slot contacts first, as the earlier new shelves do. A UMD instead spins its disc inside the still shell, behind the clear window, then the UMD turns over end to end and round to face out again, settles, and only then slides straight down into the slot curved end first with its disc art upright.
- ColecoVision will not start without `Slot/BIOS/colecovision.rom`. The 5200 uses `Slot/BIOS/5200.rom` when it is there. The Atari 800 has AltirraOS built in and uses `ATARIXL.ROM` and `ATARIBAS.ROM` when present. The DS starts without `bios7.bin`, `bios9.bin` and `firmware.bin` and uses them when present. PSP needs the PPSSPP assets in `Slot/BIOS/PPSSPP`, which the card package includes.
- N64 and PSP have no stick on these handhelds, so the D-pad drives the stick; on PSP, hold L2 to get the D-pad back. N64's C buttons are on the face and shoulder buttons. The DS shows both screens but has no touch input yet. Vectrex has no colour overlays: the core draws white vectors, and Slot's overlays cover only GB, GBC, GBA, NES and SNES.
- N64 and PSP draw with GLES on the device. Fixed for them: a core that asks for its framebuffer from its own thread gets it, and a core that switches threads (libco) can no longer corrupt Slot's floating-point registers.
- SELECT on a shelf now steps through filters as well as orders: A–Z, Last Played, Most Played, then Top 100 (best rated by players), Popular (the most rated), Best Selling (from the system's best-selling list) and First Party (made by Nintendo, Sega, Sony, NEC/Hudson, Atari or Mattel). A filter that would show nothing on that shelf is skipped. Each shelf remembers its own, and a pill in the top corner names it. In Top 100, Popular and Best Selling the title card numbers each game (#1, #2, …), and a game that is on the card more than once (regions, arcade clones) shows once. On Favorites, SELECT is Added, Last Played or Most Played. The rankings are built into Slot, so nothing is looked up online. HOME → Library → Sort By still sets every shelf at once.
- Intellivision labels made by `brick/build_sp_art.py` from cart scans are the whole end label, the right shape for the cart, so a title's lower line or the bottom of its letters is no longer cut off.
- The Arcade shelf shows each game's real title ("Metal Slug - Super Vehicle-001", not "mslug") and sorts and jumps by letter on it. Keep arcade zips named by their MAME/FBNeo short name, as the core needs: Slot looks the title up in a table made from the FBNeo and MAME DATs, so a new set is named with no work. The label stays `Labels/ARCADE/<short name>.png`.
- CACHE ACHIEVEMENT SETS, over Wi-Fi, now saves sets only for favorited games and the 20 most recently played, including badges, and can be resumed (sets already on the card are skipped). Starring a game or starting one queues its set in the background. Unstarring stops prioritizing it but leaves a saved set on the card.
- HOME → Online → Encore Mode (on by default): already-earned achievements pop and unlock again when you replay them. This is still softcore: the server will not count a second award.
- An unlock toast has a short burst around the badge, and stays up a second longer so it can be enjoyed.
- A TurboGrafx-16 / PC Engine HuCard turns end-over-end on the way in, so its contact edge enters the slot first and the pins face into the connector, not out at you.
- Switching All games and Favorites, and changing a setting in the menus, no longer waits on the SD card. The shelves are rearranged in memory from an index, and slot.state is written in the background (it is still flushed when the handheld sleeps or powers off).
- A Favorites shelf collects starred games from every system in one row, each in its own cart or handheld. Y still stars or unstars a game. SELECT on that shelf is Added or Last Played. Library → Systems has Favorites as the top row, and you can hide every other system and keep only that shelf.
- New shelf: Game & Watch (`Games/GW`, `.mgw`), run by gw-libretro. Each game sits on the shelf as its own handheld: Donkey Kong, Donkey Kong II, Mario Bros. and Lifeboat as closed clamshells that open when picked, every other one (Wide Screen, Panorama, Table Top, and the VTech, Mattel, Tomytronic, Gakken, Bandai, Epoch and Elektronika games) with its screen dark until it lights up. The art is `Labels/GW/<game>.png` and `Labels/GW/open/<game>.png`, made by `brick/gw-art`. The picture keeps its shape on screen whatever size the game draws it. No save states (the core has none).
- New shelves: Genesis / Mega Drive (`Games/MD`), Master System (`Games/SMS`), Game Gear (`Games/GG`), Arcade (`Games/ARCADE`), TurboGrafx-16 (`Games/PCE`), Atari 2600 (`Games/A2600`), Intellivision (`Games/INTV`), Atari Lynx (`Games/LYNX`) and Atari 7800 (`Games/A7800`). Library → Systems shows or hides each one. A label picture in `Labels/<that folder>` sits on the cartridge.
- Each new shelf's cartridge looks like the real one: the US Genesis cart, the US Sega Card for the Master System, the HuCard, the Intellivision cart with its label on the sloped end, the 2600, 7800, Game Gear and Lynx carts, and a lit marquee for arcade games. The label takes the cart's light and sits in its recess. Tall carts such as the Sega Card and the HuCard are drawn no taller than the NES cart, so they stay on screen. `brick/build_sp_art.py` cuts each label to its cart's window (a cart scan gives just its label; a box cover is cut from the top, where its title is) and uses marquees for arcade games, from ES-DE first and then arcadeitalia.
- On the new shelves, a cart turns to face the slot before it goes in: it spins on the shelf until its connector points down, then drops into the slot as every other cart does. It shows that game's own label all the way round, and an Intellivision cart or a HuCard, which turn over end to end, still go in with the label upright. Ejecting one turns it back. The other systems go in as before.
- Genesis is a 6-button pad: B is B, A is C, Y is A, X is Y, L is X, R is Z, Select is Mode. Atari 2600 and 7800 use L and R as the difficulty switches. Intellivision: the D-pad is the disc, A and B and Y are the action buttons, and holding L or R shows the keypad (D-pad moves, A B X or Y presses, X repeats the last key, L2 is Clear, R2 is Enter).
- Intellivision will not start without `Slot/BIOS/exec.bin` and `Slot/BIOS/grom.bin`. Lynx will not start without `Slot/BIOS/lynxboot.img`. Neo Geo games need `Slot/BIOS/neogeo.zip`; other arcade games start without it and Slot says so if it is missing.
- The Anbernic RG35XX SP can run this same Slot. TF1 is BaseOS, TF2 holds a `Slot` folder with the same Games, BIOS, Saves, States and Config as the Brick, and the screen is the Brick's layout at the SP's own 640×480. How to flash the cards is in `docs/rg35xxsp.md`.
- System → Continue is gone. Saves, the resume point, and last-played stay on this handheld.
- L1 and R1 no longer change the picture while a game is running. On NES, Game Boy and Game Boy Color they do nothing. Emulation → Aspect, and the same row on each system's page, chooses Native, 4:3, Full or Integer. A system can follow that, or use its own. The pause menu has Aspect too, and the choice is remembered.
- Videos and Music are gone. HOME no longer lists them, and Slot no longer downloads or plays them.
- The system menu shows the same battery, Wi-Fi and clock as the shelf. The battery stays the usual colour above 20%, turns yellow below that, and red at 10% or less. The charging mark shows only while a cable is plugged in.
- RetroAchievements on Game Boy Color can read the console's work RAM again, including the extra banks, so a condition that looks there is no longer skipped.
- HOME → Online → Update checks this Slot's own releases and installs a newer one. It checks the download before replacing Slot, keeps the previous one, and puts it back if the new one does not start. The screen shows the release's title and what changed. With no Wi-Fi it says so and leaves Slot as it is.
- HOME → Online → RetroAchievements works away from Wi-Fi once a game's set has been saved. CACHE ACHIEVEMENT SETS, over Wi-Fi, saves favorited games and the 20 most recently played, including their badges. Unlocks still happen on the device, show a toast, and stay in VIEW ACHIEVEMENTS. They are sent when Wi-Fi returns, and a torn save is restored from its spare copy. This is softcore only: a hardcore unlock is not kept to send later.
- Gameplay → Swap A/B: trade A and B's places, in games and in Slot's own menus. Also reachable without leaving the game: HOME's own menu now has a Buttons entry with the same switch.
- Fixed: on Slot OS, the mute switch did nothing, on the Brick and the Brick Pro. Thanks to @jyav-19 for testing Slot OS on a Brick Pro.
- Tidier downloads: each release now holds only `slot-stock-…zip` for stock firmware and `slot-os-brick-…img.xz` / `slot-os-brickpro-…img.xz` for Slot OS. Online → Update gets its files from a separate Updates release. Coming from v0.60 or older, update to this version by hand once: on stock firmware, copy what is inside the `SD-CARD` folder of `slot-stock-…zip` onto your card; on Slot OS, do the same with `slot-os-brick-…-update.zip` (or the Brick Pro's) from the Updates release. Your games, saves and settings stay.

## v0.60
**New since v0.50:**

### Features
- Added a check for updates: on boot, then every 30 minutes and whenever you slot a game out, while Wi-Fi is on. A small arrow shows in the footer when a newer Slot is out.
- Added a pause menu: tap HOME in a game to resume, save or load a state, reset or quit. By @kirby-letsgo
- Added support for zipped games (`.zip` and `.7z`) for every system except PS1. By @kirby-letsgo
- Favorites got a makeover: press Y on a cartridge and a star pops onto it with a nice sound.
- Added various system sounds, and you can turn each one on or off in System → System Sounds.
- Speaking of menus, the settings have been reorganized so related things sit together. They're still rough in places, so expect more changes.

### Fixes
- Fixed PS1 games slowing down startup. By @TT-Hipster1941
- Fixed Wi-Fi not showing as connected after waking from sleep.
- Fixed the GBA cart colour during the label animation.

**Slot OS for the Brick Pro** hasn't been fully tested on a Brick Pro, so if anything acts weird, please open an issue.

## v0.50
**New since v0.44:**
- PlayStation: PS1 games from `Slot/Games/PS1` (`.cue`/`.bin`, `.chd`, `.pbp`, `.iso`, `.m3u`) on a shelf of discs that spin into the slot, games of several discs included.
- Rumble: games that rumble now drive the Brick's motor.
- Favorites (Y) and sorting (SELECT), with play time and a title card for the selected game.
- Brick Pro support: its left stick works as the D-pad, and its stick lights have their own LED row.
- Fonts: HOME → System → Font, with GohuFont included, and room for your own in `Slot/Fonts`.
- A reworked HOME menu: Emulation, Gameplay, Library, Online and System.
- Faster startup, and Wi-Fi fixes.

## v0.44
**New since v0.43:**
- HOME → Update: update Slot over Wi-Fi. It shows what's new (L1 / R1 scroll long notes), asks before installing, and leaves your games, saves, states, labels and settings alone. Updates are signed and checked before anything is replaced; if the new version doesn't start, the previous one is put back, and an update cut short by the Brick switching off is cleared away. Needs 20% battery or a charger.
- HOME → System: LEDs, Date & Time and About are now under System, leaving the menu shorter.
- System → Auto Clock: with Wi-Fi on, the clock now sets itself from an internet time server, on connecting and every six hours. On by default; the time zone is still set under Date & Time.

## v0.43
**New since v0.42:**
- Overlays for every system come with Slot: KrutzOtrem's *Vanilla* set for GB, GBC and GBA and *CRT* set for NES and SNES, made for the Brick. Thanks to @KrutzOtrem!
- Overlays with a grid or tint over the game (such as KrutzOtrem's LCD and DMG grids) now work: the game fills the part of the overlay that isn't fully opaque, at the size the overlay was drawn for.
- An overlay name too long for its row is shortened, and scrolls slowly while the row is selected.
- Gameplay → Auto Save: save the game every 1, 5 or 10 minutes, or never. It was every minute.
- Gameplay → Low Battery Shutdown: save and shut down at 3%, 5% or 10% battery, or never. It was 5%.

## v0.42
**New since v0.41:**
- Screen settings are sorted by system: Game Boy / GBC, Game Boy Advance, NES and SNES each have their own page. NES and SNES shaders can now be set there too.
- Colour correction is set separately for the Game Boys and the GBA. A setting saved before keeps working for both.
- Overlays: put your own 1024×768 PNG overlays in `Slot/Overlays/<system>` and pick one on the system's Screen page. The game fits itself into the overlay's window. In game, HOME + L1 / R1 switches between them.

## v0.41
**New since v0.40:**
- Choosing a label now ends with it peeling onto the cart like a sticker, on every cart. On GBA carts the front closes for it, then opens again.
- Low-battery warning on the F1/F2 lights: steady red at 15% or below, blinking at 10% or below, even with the lights turned off. Thanks to @wargenng!
- Fixed: the About screen showed the wrong version.

## v0.40
**New since v0.23:**
- Wifi status icon on the shelf footer. Icons may change.
- Label Picker. Press Y when in the edit screen on a game cart. It has a label editor built in, so you can resize the label and make it fit the cart cutout
- Finally fixed Wi-Fi
- Customize cartridges: color, finish and shape for all shelves.
- Add SNES support: SNES and PAL cartridges
- Add NES support: NES and FAMICOM Cartridges
- Add RetroAchievements support, softcore only
- Automatic label fetcher in main menu, it fetches labels for all carts at once, but it is really barebones, so refer to the label picker for more control

**FOR DEVELOPERS**
- The Brick simulator - for testing in the browser before real hardware testing. Refer to the Development part of the Readme.

## v0.23
- Settings > About credits the port to LordNordyx.
- Short app names in the stock Apps list: Slot, Logo, Check and Stock, each with its own icon.
  Folder names are unchanged, so existing Apps/BootLogo/Image pictures keep working.
- Card README rewritten with the Brick's actual button layout (HOME = left button, SELECT = middle).
- Removed leftovers: the old Tools/tg5040/Slot.pak launcher and the RetroAchievements research note.

## v0.22.2
- Fixed "works once, then stock menu": the startup hook now waits until the real SD card is
  mounted instead of reading a stray Slot folder on internal storage.
- Check lists files hidden under the card mount on internal storage.

## v0.22.1
- The startup hook waits up to 30 s (was 10 s) for slow-mounting cards and logs each decision
  to Slot/Logs/hook.log.

## v0.22
- A read-only or damaged card no longer drops silently to the stock menu; Slot shows
  "Can't write to SD card".
- Check writes startup-report.txt at the top of the card.

## v0.21
- Fixed autostart failing after a firmware update or reinstall.
- New Check app: read-only startup report.

## v0.17 – v0.20
- SELECT + X switches GBA between 3:2 and 4:3 full screen, remembered per game.
- About screen describes the Brick port.

## v0.16
- Waking no longer needs two Power presses; Wi-Fi reconnects in the background.

## v0.15
- Merged upstream Slot 1.6.0: GB cartridge clocks kept in saves, read-only card alarm, faster
  library loading, shuffled wallpapers, crash logs.
- Boot Logo app (now Logo) replaces the separate install/restore logo apps.

## v0.14
- Lower sleep drain: radios off during suspend, real suspend-to-RAM where available.

## v0.13
- Auto-sleep after 5 min idle in menus or 15 min in game (Slot/DISABLE_AUTO_SLEEP turns it off).

## v0.12
- Wi-Fi works on stock firmware; minimum CPU clock in games fixes crackling audio.

Earlier versions: Brick screen, input, LEDs, power menu and autostart (see SOURCES.md).
