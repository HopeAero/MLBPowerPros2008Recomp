# Mods

*Versión en español: [../mods.md](../mods.md)*

**First time?** The [modding guide](modding-guide.md) explains it step by step; this is the reference.

Mods are enabled in the launcher: **MODS** in the main menu (with the MoonInning art) or the **MODS** tab in Settings (with the hand-drawn style). Each change is saved in `Config.toml` (`[mods] enabled = [...]`) and applied when you press PLAY (JUGAR), because the game reloads mods at startup.

## Where they go

In the `mods` folder next to the executable (`<installation>\Game\mods`). The **OPEN MODS FOLDER** (**ABRIR CARPETA DE MODS**) row opens it and leaves a `LEEME.txt` in it. Each mod is a folder:

```
mods\
  UniformesHD\
    mod.toml
    textures\      replacement textures
    disc\          files that replace the disc's files
    riivolution\   Riivolution patches (.xml)
    project\       project.bin packages (.pack/.dat/.arc) with their names
    roster\        a PowerUp / PowerUp+ roster (.dat)
    schedule\      Season mode schedules (<year>.csv)
    callnames\     new names for the commentators (callnames.toml + WAV or MP3)
    players\       Success players: passwords, looks.txt and saved players (.ppr)
```

`mod.toml` is optional; without it, the folder name is used:

```toml
name = "HD Uniforms"
author = "Your name"
version = "1.0"
description = "Uniforms redrawn at 4x."
```

## Content types

- **`textures/`**: texture replacements with Dolphin names, `tex1_<width>x<height>_<hash>[_<palette hash>]_<format>.png` or `.dds`. They can have a higher resolution than the original.
  - **The recommended way is Power Pros Wii 2008 Texture Studio** (`docs/en/texture-studio.md`): it shows all textures, exports them to PNG and saves your edited or HD versions with the correct name in your mod's `textures/`.
  - By hand: to get the names, set `texture_replacements = true` and `texture_dumps = true` under `[video]` in `UserData\Config.toml`. Play until you reach the screen you want to change: the game's textures are exported to `UserData\Cache\texture_dumps`.
  - Edit the one you want and save it in your mod's `textures/` with the same name.
  - Many textures are atlases, that is, one image with several pieces; only the areas the game uses are visible.
- **`disc/`**: files with the same path as inside the disc's `files` folder. For example, `disc/sound/SeData.bin` replaces `files/sound/SeData.bin` and `disc/project.bin` replaces the content file (see below).
- **`project/`**: `project.bin` entries with their exact name, for example `project/PWM_mdl_uniform_MLB_BOS_00.pack`.
  - At startup, the game generates a copy of `project.bin` with those files in `UserData\Cache\mods\disc\project.bin` and uses it instead of the disc's.
  - The copy is reused as long as neither the mods nor the disc change. Generating it takes less than a second on an SSD and it takes up 406 MB.
  - If two mods bring the same file, the first in alphabetical order wins.
  - It is the right way to distribute `project.bin` changes: the mod only carries its `.pack` files, never the whole file.
- **`roster/`**: a [PowerUp / PowerUp+](https://github.com/ogura-connection/PowerUpPlus) roster (the MLB Power Pros 2007 `.dat`). The game converts it to the 2008 format at startup and it works for all modes, **MLB Life included**. Details in `docs/en/roster-2008.md`.
- **`schedule/`**: Season mode game schedules, one per year: `schedule/2026.csv` replaces the games of the season the game calls 2026 when the game builds that year's schedule, that is, when the game starts (the first year) or on the year rollover. A season already under way does not change.
  - Format: one line per game, `date,home,away,time`. The date is `YYYY-MM-DD` (or `MM-DD`), teams go by code (`BOS`, `NYY`, `LAD`…; `MIA`/`FLA`, `ATH`/`OAK`, `TBR`, `CHW`, `WSN`… work too) and the time is the start time in Eastern time, `HH:MM` (19:05 when missing). Blank lines, lines starting with `#` and the `date,...` header are skipped.
  - The game's limits: March 1 to October 31 and 16 games a day; what does not fit is dropped and the log (`console.log`) says so. The game's regular season runs from March 19 to October 1. The game's All-Star Game stays on its day.
  - A year's real schedule is downloaded from the launcher (TOOLS > SEASON EDITOR, `docs/en/season-studio.md`, 2002 to 2026) or with `python tools/season_schedule.py mlb 2026 mymod/schedule/2026.csv`. If it does not fit the game's season (3/19 to 10/1, 16 games a day), the game places it a few days earlier or later without losing games. To play the 2026 schedule in the first year, save it as `schedule/2008.csv`, or better make a season pack (below).
  - The schedule does not change divisions: for Houston to count in the AL West a season pack needs `[divisions]` (below). The DH in both leagues is separate (`dh = "both"` or the launcher option). Details in `docs/en/reverse-engineering.md`, "Game schedule".
- **`callnames/`**: new player names the commentators say, which also appear in the editor's voice list (Arrange › VOICE SETUP) and in PowerUp+'s voice picker. Details in [Callnames](#callnames).
- **`players/`**: Success players to share.
  - `<First Last> password.txt`: a player's password. With the mod on, **My Data > Password Input > Import** lists it after your own files, with the mod's folder name in brackets.
  - `looks.txt`: players drawn as a Success character (own head and face) wherever they play, one per line, `<character id> <last name> [<first name>] [<position>]` (4002 Marvin to 4016). It is read after your own `UserData\players\looks.txt`, so your lines win. With a `looks.txt`, the mod turns on the Success Teams support those faces need even with that option off, so the Success teams also show up in Exhibition.
  - `.ppr` files saved with Player Transfer (F10): its **Put on a team** list shows them with yours.
  - The game comes with one: **Success Players** (`mods\SuccessPlayers`, 14 players, off until you turn it on).
- **`riivolution/`**: Riivolution XMLs (`<wiidisc>`) valid for `RL8E54`. The mod folder acts as the SD root.
  - File patches work.
  - **Memory** patches only work for data: the game code is already translated to native, so changing PowerPC instructions in memory has no effect. The same goes for Gecko/Action Replay codes that modify code.

If two active mods replace the same texture, the one in `UserData\texture_replacements` wins, then the first mod in alphabetical order.

## Callnames

The easiest way is the [Callname Editor](callname-studio.md): create and edit several names with your audio, without writing TOML.

Each name has three recordings: the surname in a normal and an excited tone (main commentator) and the full name (colour commentator). You provide the audio: your own recording, TTS, etc. Only share audio you have the right to share.

```
mods\
  MyCallnames\
    mod.toml
    callnames\
      callnames.toml
      acuna.wav
      acuna_hype.wav
      acuna_full.wav
```

```toml
[[callname]]
voice = 7300                 # voice number, 7223 to 10239; unique across your mods
list = "Acuna Jr."           # text in the editor's list, up to 15 characters
normal = "acuna.wav"         # surname, normal tone (required)
excited = "acuna_hype.wav"   # excited surname (optional: normal is used when missing)
full = "acuna_full.wav"      # full name (optional: normal is used when missing)
```

- **WAV or MP3:** 16-bit PCM WAV or MP3, mono or stereo, 8,000–192,000 Hz and up to 5 seconds per variant. The `normal`, `excited` and `full` fields may mix extensions (for example, `full = "acuna_full.mp3"`). The game converts them to its format at startup, matches the loudness of the game's names and keeps the result in `UserData\Cache\mods\callnames`: the first start with a new name takes a little longer.
- **Text:** the game has no accents and no Ñ: "Acuña" shows as "Acuna". Anything it cannot show is dropped and the log (`console.log`) says so. In the name search (Search Type) it shows in upper case, without spaces.
- **Giving it to a player:** in the game, Arrange › a team › VOICE SETUP › the player › Select Type › the initial. In PowerUp+ (MODS › EDIT ROSTER), the voice picker shows it as "Callname" and the `list` text; the exported roster gives the player the callname's voice number.
- PowerUp+ saves callnames as direct 14-bit IDs (for example, 7300). A name whose audio fails or does not fit bank 14 is left out of the game editor. A complete bank replacement through `disc/` or Riivolution disables its callname extension.
- **A roster that uses a callname needs the callname mod enabled.** Without it that player has no name (silence), as with an empty voice.
- If two enabled mods use the same voice number, the first in alphabetical order wins and the log says so.
- It works in every mode with commentary, MLB Life included.
- **On the Switch:** copy the mod folder as it is to `sdmc:/switch/mlbpowerpros2008/mods/<Mod>/` (next to the `.nro`) and enable it in the Switch launcher (MODS); it applies on the next start. It works the same with `Data/` as with the ISO read directly (`game.iso`). The converted audio is kept in `sdmc:/switch/mlbpowerpros2008/UserData/Cache/mods/callnames`. The conversion happens before the first picture: the first start with new audio stays on the black screen a little longer, later starts do not. Make the mod and the roster on the PC (Callname Editor, PowerUp+) and copy them to the SD card.
- How it works inside: `docs/en/reverse-engineering.md`, "Voice banks and player names".

## `project.bin`

Almost all MLB content (models, uniforms, menus, stadiums, data) is in `files/project.bin`, a custom 406 MB file with 2,424 entries (`.pack`, `.dat`, `.arc`). `tools/projectbin.py` reads and rebuilds it:

```
python tools/projectbin.py list    <project.bin>                      # position, size and path of each entry
python tools/projectbin.py extract <project.bin> <folder> [filter]    # e.g. filter "uniform_MLB_BOS"
python tools/projectbin.py build   <project.bin> <replacements> <output>
```

`build` copies the original and replaces the entries whose name (e.g. `PWM_mdl_uniform_MLB_CHC_00.pack`) is in the replacements folder, recalculating sizes and positions. Without replacements it reproduces the file byte for byte. You don't need it to play: just put the `.pack` files in the mod's `project/`, and the game does the same at startup (with a result identical to `build`'s). `extract` is for pulling out the original to edit it.

To find out which entry each screen uses, run the game with `WIICOMPILED_DEBUG_DVD=1`: the log shows each `project.bin` read with its position, which `projectbin.py list` translates into a name.

Format (verified on all 2,424 entries): header with version 2 and sector 0x800; 0x1C-byte records at 0x6000 (name, sectors, alignment, size); order table at 0x26000 (record, start sector); names at 0x2B000; data from 0x3D800. The internal format of the `.pack` files is in `docs/en/reverse-engineering.md`, section 5.

A mod must not distribute a full `project.bin` (it is game content): only its `.pack` files in `project/`.

### Textures inside a `.pack`

`tools/packwii.py` pulls the textures out of a `.pack` to PNG and puts back the ones you edit. It needs `pip install numpy pillow`.

```
python tools/projectbin.py extract <project.bin> pack env_mainmenu
python tools/packwii.py info   pack/env_mainmenu.pack                 # textures, format and palette
python tools/packwii.py export pack/env_mainmenu.pack png             # one PNG per texture + textures.json
#   edit the PNGs you want, without changing their size
python tools/packwii.py import pack/env_mainmenu.pack png mimod/project/env_mainmenu.pack
```

- Each PNG is named `<position>_<width>x<height>.png`. `import` only re-encodes the ones that changed. If none changed, the `.pack` comes out identical byte for byte.
- **Formats:** RGBA8, RGB5A3, I4, I8, C4 and C8.
- **Palettes (C4/C8):**
  - If the palette belongs only to that texture, it is recalculated with the new colors.
  - If several textures share it, or the palette was found only by its position in the file, the colors don't change: the game may draw the texture with another palette. Edited pixels take the closest color and the rest keep their exact index.
- **Textures that cannot be imported:**
  - About 400 have their palette in another pack: they come out gray and `import` rejects them.
- **Checked in the game:** a box painted over "Exhibition" in `env_mainmenu.pack` appears in the main menu and the rest of the buttons don't change.

Do not upload or share the exported PNGs or the game's `.pack` files. A mod distributes only the `.pack` files it modified, just like with uniforms.

## New stadiums

A mod can **add** stadiums: they appear as new entries in the Exhibition stadium selection, after the game's own, and don't remove any.

```toml
[[stadium]]
code = "truist"          # its files: project/stadium_truist.pack and project/stadium_truisttbl.pack
name = "Truist Park"
base = "atl"             # stadium whose game data it uses (dimensions, menu, saves)
```

- The easy way to make them is the Blender add-on, "New stadium" («Estadio nuevo») option when exporting (`docs/en/stadiums.md`).
- `project/env_stadium_menu_<code>.pack` is optional: a copy of the base stadium's menu pack (`env_stadium_menuNN.pack`, NN = stadium number) with a different image. Without it, the base stadium's image is shown.
- The game stores the base stadium's number in saves and settings, so disabling the mod never breaks anything: that game goes back to the base stadium.
- For now only in Exhibition.
- The name banner comes from `project/env_stadium_name_<code>.pack` if the mod brings it (format in `docs/en/reverse-engineering.md`). If not, the runtime draws it with the mod's `name` and a system font.
- The new files get free `project.bin` numbers (from 4388), which the game doesn't use.

## Season packs

A mod that brings a roster and some years' schedules can be a **season pack**: with `start_year` in its `mod.toml`, a new season starts in that year. These keys (`start_year`, `roster_year`, `dh`, `[divisions]` 15/15) can also be changed in the launcher, in TOOLS > SEASON EDITOR, `docs/en/season-studio.md`, which also shows what the next new game will use and warns when two mods clash.

```toml
name = "Season 2026"
start_year = 2026
roster_year = 2023 # optional: the season the roster was made for (default start_year)
dh = "both"      # optional: the DH in both leagues, as since 2022 ("original": only in the American League, even if the launcher says Yes)

[divisions]      # optional: only the divisions that change
al_west = ["HOU", "LAA", "OAK", "SEA", "TEX"]
```

```
mods\
  Season2026\
    mod.toml
    roster\      the 2026 roster (a PowerUp+ .dat)
    schedule\    2026.csv, 2027.csv…
```

- When a new season starts with the pack enabled, the first year is 2026: the date, the days of the week, the calendar (Y) and the save list say so, and `schedule/2026.csv` is the one used. The following years are 2027, 2028…
- **Ages:** the roster keeps each player's age for the season it was made for (PowerUp works out the birth year from the age). `roster_year` says which season that is: a 2023 roster used with `start_year = 2026` takes `roster_year = 2023`, and in 2026 every player is 3 years older than in the roster, their real age. Without `roster_year`, `start_year` is used (the roster's ages as they are). Players the game creates later (draft) already use the year shown.
- **Family in MLB Life:** the wife and children are created with the original game's dates (2007); with the pack they move to the year shown and keep the age they are created with.
- **DH:** with `dh = "both"` every Season mode game has the designated hitter, National League parks too (it is the launcher's DH IN BOTH LEAGUES option, turned on by the pack). With `dh = "original"` the DH stays as in the game, only in American League parks, even when that option says Yes. With `leagues = "original"` the leagues stay 2008's even when 15 AND 15 LEAGUES says Yes. When several enabled mods say so, the first by name decides.
- **Divisions:** `[divisions]` with `al_east`, `al_central`, `al_west`, `nl_east`, `nl_central` and `nl_west` (lists of team codes). Only the ones that change are needed: a team in a list moves to that division and the others stay where they were. With the example, Houston moves to the AL West and the leagues are 15 and 15, as since 2013. It applies when a new season starts: standings, screens and each team's league (for the DH too) follow the new divisions. Each division takes 1 to 7 teams; if something does not fit (an unknown or repeated code), the game keeps the usual ones and the log says so.
  - With changed divisions the game does not use its official 2008 schedule and generates one. Its generator is made for even leagues; with 15 and 15 the runtime uses its own (162 games a team, see «15 and 15 leagues» in `docs/en/launcher-controls.md`). For the real schedule, the pack brings `schedule/<year>.csv`.
  - Without a pack, the **15 AND 15 LEAGUES** option in ENHANCEMENTS does the same with Houston.
- **What does not change:** the game's economy (salaries, luxury tax) follows its seasons 1, 2, 3…, as from 2008. The postseason still has 8 teams.
- The start year is set when the game is created and travels inside the save: a 2026 game stays in 2026 even if the pack is disabled later, and saves without a pack do not change.
- With several packs enabled, the first one by name that has `start_year` wins.
- **MLB Life too:** a new MLB Life career with the pack enabled starts in the previous off-season (November 2025 for `start_year = 2026`), with the roster's ages, the pack's divisions and `schedule/2026.csv` for its first season. The year travels inside its save (`pm3usmy*.dat`) as in Season mode.
- Textures, uniforms and stadiums are better as separate mods: they combine with the pack when enabled together.

## Saves per roster

An MLB Life career, a season or a league started with a modified roster only makes sense with that roster. That's why mods that change the roster have their own saves. Those that bring `roster/` or a `game_data.pack` in `project/` count as such.
- With one or more of them active, the game's save folder (`title/00010000/524c3845/data` in the NAND) is read from and written to `<user data>\ModSaves\<mod+mod...>`. Each combination has its own.
- Without them, the normal saves come back.
- Texture mods, uniform mods (`project/` without `game_data.pack`), `disc/` or Riivolution mods use the normal saves.
- If a Riivolution mod defines its own `<savegame>`, that one takes priority.
- A new combination starts without saves.
- **In the launcher** (MODS), the first row, **SAVES IN USE**, says which saves the game will use ("Normal" or the active roster mods) and opens their folder when pressed. Switching a roster mod on or off warns that this set has its own saves and that the others stay saved. Patch `wiicompiled-launcher-saves`. A player thought the game did not save because their saves "vanished" when switching mods.
- Games played with a roster before this change stayed in the normal saves.
- Patch `wiicompiled-mod-saves`. It uses the same redirector as Riivolution's `<savegame>`, but takes the data folder from the disc title that appears in the path: the game code in low memory doesn't last once the game is running, and `CurrentNandDataDir` goes back to `RMCP`.
- Verified:
  - with Roster2025 active, the game looks for `pm3usma.dat` in `ModSaves\Roster2025\`;
  - with only uniforms and textures, in the normal NAND.
  - Creating a save inside that folder has not been tested yet.

## Custom marks and logos (Arrange)

Your own PNG images as the mark (emblem) and logo of Arrange teams. This is not a mod: it does not go in `mods\`.

- **Turning it on:** the **CUSTOM MARKS AND LOGOS (ARRANGE)** option in the launcher's ENHANCEMENTS tab. It is off by default and tagged EXPERIMENTAL. In `Config.toml` it is `[arrange] custom_marks = true`.
- **Folders** (the launcher creates them when you turn the option on):

```
UserData\arrange\
  marks\   marks: listed after the game's marks in Team Mark
  logos\   logos: listed in a new row of Logo Text
```

  On the Switch they are `sdmc:/switch/mlbpowerpros2008/UserData/arrange/marks` and `.../arrange/logos`.

**How to use it**
- Copy PNG files into `marks` or `logos`. Transparency is fine, and so is any size within the limits; the game fits them without distortion, padding with transparency.
- **Mark:** Arrange › a team › Team Name/Mark › MARK. The PNGs come after the game's 38 marks, with the file name. Pick one and confirm. If the PNG can no longer be used (changed or damaged since the list opened), the error sound plays and the list stays open.
- **Logo:** Arrange › a team › Logo Text. The new row sits between LETTERS and DELETE. Left/right cycles through "- - -" and the logos, TEAM LOGO shows the preview and OK keeps it. The row only appears when there are valid logos or the team already had one.
- The choice is saved with the game (`pm3usma.dat`), in an extension the original game does not read. Each choice goes with a fingerprint of the team: its name, initial and base team.
- It shows in the Arrange team list, the team screens, the Exhibition grid and VS screen, HOME/ROAD, "X AT Y", the starting lineup and the scoreboard.

**Behaviour**
- A PNG mark hides the initial, the letter the game draws on the mark.
- A PNG logo replaces the letters. The game's letters stay as the fallback. Typing new letters in Logo Text and confirming them removes the PNG logo.
- If the PNG is deleted, renamed or invalid, the team goes back to the game mark or letters it had.
- COPY also copies the custom mark and logo to the target slot. DELETE removes them.
- Renaming a team, or changing its initial, base team, colours or uniform, with the option on keeps its mark and logo: saving updates the fingerprint. "Reset to Base Team" and "Save as Arrange" do remove the custom mark and logo from the slot they change.
- With the option off the game is the original and the extension is neither read nor written. Saving does not erase it: turn the option back on and the choices are still there.
- Except those of teams changed while the option was off (in another session, in Dolphin or on a Wii): if the team was deleted, another team was created in its slot, or its name, initial or base team changed, the fingerprint no longer matches and that team loses its custom mark and logo. It goes back to the game's and they can be chosen again. Changing the game mark, colours, letters or uniform with the option off does not count as another team. Limit: the fingerprint only covers the name, initial and base team, so a new team created with the option off with those three equal (for example the default name and the same base team) is taken as the same team and keeps the choice.
- An extension this version does not understand (from a later version, or damaged) is ignored and is not erased by saving, until a mark or logo is chosen in that session.

**Limits**
- Each folder lists its first 64 `.png` files by name (case-insensitive; files over 8 MiB do not count). Files dropped afterwards, for a long name or because they are not a valid PNG, still take a place: with more than 64 files, a valid one may be left out.
- File names over 31 bytes in UTF-8 are not listed: shorten them.
- Files of at most 8 MiB and 4096×4096 pixels.
- Truncated files, non-PNG files and files with data after the end of the PNG (the IEND chunk) are ignored, with no message on screen.
- The name shows in upper case, only with letters of the game's font, cut to 10 visible characters. When two names match, the second gets a number.

**Pending**
- Season and League copy the team into their own table: there the game's mark and initial show.
- Home Run has not been tested.
- The Z key (underline) in Logo Text changes nothing visible with a PNG logo.
- The first preview of a large PNG may pause while it is decoded, especially on the Switch. Later ones come from the cache.
- In 16:9 the game's 2D units are not square. A mark or logo looks about 1.5 times wider than the file, just like the game's own marks.
- Not tested on a Switch yet.

Patch `wiicompiled-arrange-marks`. Technical details in `docs/en/reverse-engineering.md` ("Custom marks and logos").

## Imported uniforms (Arrange)

Your own uniforms for Arrange teams, made with the Uniform Studio editor. It is not a mod: it does not go in `mods\`.

- **Always on:** it is part of the game, not an optional enhancement (no ENHANCEMENTS switch; `[arrange] custom_uniforms` is no longer read). The editor opens from the launcher: TOOLS > UNIFORM STUDIO.
- **Folder** (the launcher creates it when the option is turned on): `UserData\arrange\uniforms\<name>\uniform.ppu`. On Switch it is `sdmc:/switch/mlbpowerpros2008/UserData/arrange/uniforms/<name>/uniform.ppu`.
- **Editor:** **Uniform Studio** (`UniformStudio.exe`, a PC tool; open it from the launcher's TOOLS > UNIFORM STUDIO). It is simple: pick the uniform, place logos and text, adjust the colors and save the `.ppu` in the folder above. The Setup installs it next to the game with everything it needs (its own Python too, in `uniform-studio\`): nothing else to install.
- **What is imported:** logos, text and colors. From MLB 2K `.iff` files and MVP Baseball `.fsh` files you can take logos and other elements to place on your uniform, but not the whole uniform: their clothing does not fit the game's mould as it is.

**How to use it**
- Arrange > a team > ORIGINAL TEAM > UNIFORM > **LINE TYPE** row: the game's window with the three line types continues to the right in pages of three with your uniforms. Each shows its thumbnail (or its name if the `.ppu` has none) and the bar at the top names the one under the cursor; the HOME and ROAD figures show it while you move. A picks it, B undoes and the screen's OK keeps it. Picking one of the game's three types goes back to the game uniform. It is chosen per side (R switches HOME/ROAD).
- **The Studio window:** at the top, New, Open (your saved uniforms, with their thumbnail), the name, Save (with "*" when there are unsaved changes), Undo and Redo. On the left, four tabs: Colours, Logos & text (the zone's layers), Number and Drawing. In the middle, the zones as buttons, the layer toolbar (Centre, Fit to zone, Duplicate, Up, Down, Delete) and the mould. On the right, the figure and the selected layer. Shortcuts: Ctrl+Z / Ctrl+Y undo and redo, Ctrl+S save, Ctrl+D duplicate, Del delete. Save also keeps the editable project in `UserData\arrange\uniforms\<name>\studio\` (your layers and choices) so Open brings it back. Uniforms saved earlier also show in Open (tagged "older"): they open with each part as one base image, on which you can keep adding logos and text.
- **Any colour:** clicking a piece (CAP, UPPER…) shows "Free colour" under the game's 32: a wheel, RGB values and a hex code. The piece takes that colour with light, mid and dark shades (from the game colours' average ratios). The uniform carries it as is, since it is saved as an image; the record's backup keeps the nearest game colour (shown under the wheel). UNIFORM # and # OUTLINE stay with the game's 32 colours, because the game paints the number with its palette.
- **Drawing and line patterns:** the Drawing tab turns the mould into a canvas. Above the mould: the tools (Brush B, Line L, Rectangle R, Filled rect. Shift+R, Fill F —fills the patch of the colour you see—, Eraser E and Picker I), the colour in use, the width (also the wheel or [ and ]), "Only in the zone" (nothing spills out of the zone picked above: chest, trousers…) and the zoom (Ctrl + wheel). On the left, the colour (wheel, RGB, hex, the uniform's colours and the game's 32) and the drawing layer. On the right, "Line pattern": vertical, horizontal or diagonal stripes or checks, with width, spacing and shift, and "Preview" to see it on the mould and the figure before applying it. Everything goes into the part's "Drawing" layer, listed in Logos & text (it can be hidden or deleted), undone with Ctrl+Z and saved in the project.
- **From scratch, by piece:** in Uniform Studio, "Start from scratch: colour by piece" paints the uniform as the game's Arrange editor does: CAP, BRIM, SLEEVES / ETC, UPPER, LOWER, LINE and LINE TYPE, each piece with one of the game's 32 colours (COLOR NO. 1–32). Your logos and text go on top. The number and the mark colour are still chosen in the game (UNIFORM #, # OUTLINE, COLOR OF MARK).
- **Zones and logos:** "Uniform zone" picks where you work: Chest (front), Back, Sleeves / etc., Trousers, Cap, Brim, Whole uniform, Cap letter, Helmet and Number. The body zones come from your game (which piece paints each atlas pixel and which side faces front on the figure). The mould zooms to the zone and darkens the rest, and what you import or type goes in centred on it. On the mould: dragging moves, the corner handles change the size, the side handles stretch wider or taller, the wheel changes the size and the arrows move pixel by pixel (Shift: 5). The knob above the box turns the picture (Shift: steps of 15). "Selected layer" also has size, width and height, the turn (−90 / +90 / 0°), X / Y, "Original shape" and "Fit to zone". Shrinking or squeezing a picture does not spoil it: the Studio keeps the original and every change starts from it, averaging what falls in each pixel. The limit is the game's: the whole body is one 128 × 128 atlas with 256 15-bit colours, so a chest logo is about 20–30 pixels.
- **Studio stripes (in "Colours"):** under "Line type", "Studio stripes" paints Fine, Double or Braided stripes on the jersey (and the trousers, if you want), with their own colours and spacing. They add to the game's line type: "Piping" in the LINE colour plus stripes of another colour gives a gold trim with chain stripes. They follow along when you change the piece colours.
- **Two-colour stripes:** "Drawing" → "Line pattern" has "Double" (two thin lines together, one of each colour) and "Braided" (two strands of different colours crossing each other, like chain pinstripes). The first colour is the drawing colour and the other is "Second colour". For piping on collar and sleeves plus stripes, pick "Piping" in Colours (with the LINE colour) and apply the pattern on top, zone by zone.
- **What repeats:** the game's model uses the same atlas pixels for both sides of the body. What you put on "Sleeves / etc." or "Trousers" shows on both sleeves or both legs, mirrored (text reads backwards on one side), and the same goes for the sides of the cap. Chest and back are unique. The cap logo and the helmet logo are a single 64 × 32 picture on the front. Wristbands are not part of the uniform: each player wears their own; "Wristbands" only takes them off or puts them on in the preview. Without them, the whole forearm takes the colour of a single atlas pixel (the SLEEVES / ETC one): it can get another colour, but no stripes or drawings.
- **Number:** among the pieces, UNIFORM # and # OUTLINE and a "Sample number" shown on the figure (back and chest, drawn with the game's palette and position tables). The real number is the game's. When the uniform is picked in the LINE TYPE window, the game takes those two colours for that side, as if chosen in its own rows; B undoes it and you can change them later in the game. **Where it goes:** "Chest" picks as the game, no number or one of the game's 8 positions; "chest X / Y" fine-tunes it in pixels; "back X / Y" and "back %" move and enlarge the back number. It is saved with the uniform and the game applies it to any player wearing it; "Number as the game" puts it back.
- **Mould and figure:** − / + / Fit buttons, Ctrl + wheel (or the wheel with nothing selected) to zoom the mould and the right button to pan it; "Centre", "Centre across" and "Up/down" put the layer in the middle of the zone. A click on the figure (or "Enlarge") opens a big viewer: dragging rotates, the wheel zooms, the right button moves, with front, back, side and top views.
- **The game's figure in the preview:** the Studio shows the Power Pros character wearing your uniform. Like the pieces, it is read from **your** installed game (`[paths] dvd_root` in `Config.toml`) and cached in `UserData\arrange\uniform\` (`game_base.bin`, `game_doll.bin`). None of it is in the repository or the downloads; without the game the Studio uses its own mannequin and offers no pieces.
- **Thumbnail:** Uniform Studio makes it when saving (the game figure from the front, or its own mannequin without the game). `.ppu` files saved before 9 November 2026 do not have one: save them again to get it.
- The choice is saved with the game (`pm3usma.dat`), in the same extension as the marks, which becomes version 3.
- With the option off, the game is the original.

**Limits**
- **128x128 resolution:** the game's uniform is a 128x128 pixel atlas. Long or small lettering loses sharpness and looks pixelated.
- The Switch test is pending.

Patch `wiicompiled-arrange-uniforms`. Design in `docs/superpowers/specs/2026-11-07-arrange-imported-uniforms-design.md` (Spanish).

## Rules

A mod must only bring its own files or differences, **never copies of the game** (no unmodified original textures, no `project.bin`, no executable).

## Status

- **Verified** (October 12, 2026):
  - enabling a mod on the MODS screen saves it and asks for a restart;
  - a mod with `textures/` replaces the Wii Remote strap screen (`tex1_512x512_fdbf0c48ec7ed2b1_25db17d8ad4d988a_9`);
  - the log shows `mods: enabled ...` and `Indexed N texture replacements from 2 folder(s)`.
  - a real Dolphin texture pack (2023 logos and uniforms, 206 textures) works unchanged as `textures/`;
  - a mod with only `project/PWM_mdl_uniform_MLB_CHC_00.pack` (the Yankees one, 6.9 KB) makes the Cubs appear with the "NY" cap in team selection. The game generates the copy in 656 ms, reuses it on the next startup and it is identical to the one from `projectbin.py build` (same SHA-256).
  - (October 13, 2026) an `env_mainmenu.pack` edited with `packwii.py` (box over "Exhibition") shows up in the main menu without altering the other buttons.
  - (October 14, 2026) a mod made with Texture Studio (main menu atlas and Coors Field fences and scoreboard, ×4) shows up in the menu and during a game.
- **Not tested yet:** `riivolution/` in MLB. It uses the same Wiicompiled code that already works with Mario Kart Wii.
- **Done:** dumping textures without editing `Config.toml`: Texture Studio's "Capture in game" («Capturar en juego») (launcher → TOOLS (HERRAMIENTAS) → TEXTURE EDITOR (EDITOR DE TEXTURAS)).
- **Pending:**
  - models inside `PACKWII` (textures can already be edited with Texture Studio or `packwii.py`). Stadiums can already be imported and exported with Blender, collision included, and can be made with your own models (`docs/en/stadiums.md`);
  - C++ code mods compiled by the Setup.
