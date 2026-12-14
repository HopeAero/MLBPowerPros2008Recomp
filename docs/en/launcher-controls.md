# Launcher and controls

*Versión en español: [../launcher-controles.md](../launcher-controles.md)*

The local build keeps the original launcher's background, colors and glowing buttons. Video, Audio, Controls and Interface open through their tabs; Mods and Tools keep their entry from the main menu.

## Adaptive layout

The settings panel uses the frame drawn on the background only when the window has an aspect ratio close to 16:9. With other ratios (narrow, tall or 4:3 windows) the panel fills the window over the blurred background, instead of being boxed in. Long lists scroll and pagination is recalculated when the size changes. Pop-up windows are centered when they open.

## Using a controller

- **Main menu:** D-pad or stick to choose, Cross/A to enter.
- **Settings lists (Video, Audio, Interface, Mods):** up/down choose the row (highlighted in orange); left/right or Cross change its value; L1/R1 switch tabs; L2/R2 change page; Circle/B goes back. In narrow windows, Triangle/Y opens the setting's explanation. The bottom bar shows these keys.
- **Controls:** the D-pad moves the focus around the grid; Cross assigns; L1/R1 and Circle as above.
- Accept and Back don't repeat when held, so entering a screen with Cross doesn't also change the first setting.
- The launcher listens to all connected controllers, not just the first one SDL lists (DS4Windows exposes the physical controller and its virtual Xbox twin).
- With a keyboard: arrows or WASD, Enter to change, Q/E for tabs, Esc to go back.

## Controls (Dolphin style)

`Settings > Controls` (`Ajustes > Controles`) is a single screen with groups, like Dolphin's GameCube controller dialog:

- **Header:** Player (1–4), Device (connected controllers or Keyboard and mouse), Button names (automatic, PlayStation or Xbox) and Default. It is laid out in 4, 2 or 1 columns depending on the width.
- **Groups:** Buttons (A, B, X, Y, Z, START), D-pad, Main stick, C stick, Triggers (L, R, analog L, analog R) and Options. They are laid out in 4, 3, 2 or 1 columns depending on the width; if they don't fit, the area scrolls.
- **Assign:** click (or Cross/A/Enter) on a binding. The button turns orange and waits for the previous input to be released; after that it accepts the new one. Esc, another click on the same button or 8 seconds without input cancel without changing anything. Right-click clears the binding of a button or key.
- Game buttons accept controller buttons, triggers or stick directions. Stick directions and analog triggers accept an axis or a button. With Keyboard and mouse, keys and mouse buttons too. Duplicates between main buttons are swapped.
- **Sticks:** each group shows an octagonal gate with the dead zone and the signal MLB receives, using `PADRead` and the port's same conversion to GameCube ranges (87/74, normalized by MLB between 88/64). Below, dead zone and sensitivity. A sensitivity below 1 softens the response near the center; one above 1 speeds it up. Both keep the full range of travel.
- **Test sticks** (**Probar sticks**) (in Options) stops the sticks from moving the menu while you test them; Esc or OPTIONS ends it.

### Diagonals while fielding

A modern stick is round: pushed fully on a diagonal it gives about `(60, 61)` on the GameCube scale, and with that the fielder walks. The keyboard (W + D, for example) gives `(87, 87)` and runs. While you control a fielder, the runtime reads that controller's main stick as a square: same direction, and the stick's full travel on each axis. A full diagonal then arrives just like the keyboard's, and the fielder runs. Straight directions and partial tilts do not change, so you can still walk.

It only applies while the game uses that controller's fielding control. When batting, pitching and in menus the stick stays the same, and **Test sticks** shows the usual signal. Patch `tools/patches/wiicompiled-mlb-fielding-diagonals.patch`; test `mlb_fielding_stick_tests`. Details in `docs/en/reverse-engineering.md` (section 9, "Controllers").

## Back and closing

Back (Esc, Backspace, K or Circle/B) only counts on the frame it is pressed and never repeats. That way, the press that closes a drop-down or cancels a capture doesn't also close the settings page. Before, holding it for a moment caused those chained closes.

## Language

The launcher is in Spanish or English. By default it follows Windows: Spanish when Windows is in Spanish, English otherwise. To change it: **SETTINGS > INTERFACE > IDIOMA / LANGUAGE** (Automatic, Español or English). The change shows right away and is saved in `Config.toml` (`[ui] language = "auto" | "es" | "en"`); the Setup and Texture Studio use the same setting.

**SETTINGS > INTERFACE > DEVELOPER MODE** (No by default) shows testing tools: the **Developer** menu in the F10 bar (save state slots with their time, save, load and free the memory) and the keys **F5** (save state), **F7** (load) and **F6** (change slot, 1-3). A saved state only lasts while the game stays open. It applies right away and is saved in `Config.toml` (`[debug] developer_mode`). Details in `docs/en/debugging.md` ("Save states").

## Enhancements

**SETTINGS > ENHANCEMENTS** holds what the Wii game does not have: changes to how it plays or to what it offers. Graphics (FSR, filtering, MSAA) stay in VIDEO, since they change how the game looks, not the game.

- Every enhancement starts as on the Wii: off, or at its original value, until you change it.
- The ones players are still trying are tagged **EXPERIMENTAL**, and their help asks you to report problems in GitHub Discussions or an issue. Once they have been tried enough, they lose the tag and stay here.

## Seasons (Season mode)

**SETTINGS > ENHANCEMENTS > SEASONS** (experimental) sets how long Season mode lasts: **10 (original)**, which ends after the 2017 season as on the Wii; **20**, which goes on to 2027; or **No limit**, which never ends. It is saved in `Config.toml` (`[season] max_seasons = 10 | 20 | 0`; 0 is no limit).

- With 20 or no limit, a save the original game already finished (after season 10, which replays the ending on load) goes on to 2018.
- A save already past the chosen cap keeps going, so it is not damaged: one past 10 seasons keeps going with 20, and one past 2027 with no limit.
- The game keeps 10 years of finances and team records; years 11 to 20 go in the free part at the end of the save file (`pm3usse<slot>.dat`). With 10, the save stays byte for byte as the original writes it.
- **No limit:** the game's tables hold 20 years. After each season from 2027 on, the oldest year leaves them and goes to an archive of old seasons inside the same save (about 34 fit; after that the oldest is dropped). The game's screens show the latest 20 years, with the real year and that year's days of the week.
- The ending's farewell text says «10 years» even after 20.

**Retirements and the draft in long games** (past 10 seasons, in Season mode and MLB Life) are not in the launcher: they are changed in the game, under SYSTEM > OPTIONS > SEASON SETTINGS. RETIRE AGE (35 to 50, **45** by default): every player that age or older retires when the season ends, up to the RETIRE LIMIT cap. RETIRE LIMIT (**80-90** by default, Original (not recommended), 100, 120, 150, 200 or No Limit): how many retire each year, half batters and half pitchers, those at the retirement age first and then the game's rolls; with "80-90" the cap is drawn each year, and with Original players retire as on the Wii (16-24, no retirement age). No team drops below its minimum of batters or pitchers (the game decides that). DRAFT ROUNDS (1 to 10, **3** by default): rounds of the June draft (the original has 2; the screen labels them 1st to 10th ROUND); the class has at least 100 prospects (rounds x teams + 10). Every rookie needs one of the game's free ids, and retirements give those back: with few of them the class is smaller and only the rounds it can fill are played (10 rounds, about 300 rookies a year, need about 300 retirements a year: RETIRE LIMIT at 200 or No Limit). They are saved in `Config.toml` (`[season] retire_age`, `retire_limit` = 90, 0 original, 1 no limit or the number, `draft_rounds`).

Details in `docs/en/reverse-engineering.md` («Season year») and `docs/superpowers/plans/2026-10-19-season-20-build.md`.

## DH in both leagues (Season mode and MLB Life)

**SETTINGS > ENHANCEMENTS > DH IN BOTH LEAGUES** (experimental): the designated hitter in every Season mode and MLB Life game, as in the major leagues since 2022. The original game only uses it in American League parks; in National League parks the pitcher bats. It is saved in `Config.toml` (`[season] universal_dh = true`).

- It only changes Season mode and MLB Life. Exhibition has its own DH setting and keeps it.
- A season pack with `dh = "both"` in its `mod.toml` turns it on even when this says No (`docs/en/mods.md`).
- It applies to whatever game is being played: it is not stored in the save.

Details in `docs/en/reverse-engineering.md` («DH in both leagues»).

## 15 and 15 leagues (Season mode and MLB Life)

**SETTINGS > ENHANCEMENTS > 15 AND 15 LEAGUES** (experimental): Houston moves to the American League West, as since 2013, and both leagues have 15 teams. It is saved in `Config.toml` (`[season] modern_leagues = true`).

**SETTINGS > ENHANCEMENTS > OHTANI RULE** (experimental): with the DH, a starting pitcher can also be the designated hitter and keep batting after he leaves the mound, as in the major leagues since 2022. In the lineup, on **PITCHER**, make the player who is the DH the starter (Ohtani, say): he keeps both spots and the team's former starter goes to the bullpen. When the pitcher is changed later, the player stays the DH. It works in every mode with the DH. Also, when creating a pitcher in MLB Career, choosing **Pitcher** makes the panel ask **Select Second Position**: pick a fielding position (or **None**) and the player starts with it as a second position (aptitude 5 of 7), like Pawapuro's two-way players. When the game builds a lineup itself (Season mode, MLB Life, CPU teams), a two-way pitcher (aptitude 4 or more at a fielding position, or a hitter's batting, like Ohtani in updated rosters) is the **DH** on days he does not start, and P and DH on the day he does. In MLB Life, with your two-way player (a pitcher with a second position), **X** on the practice list switches between pitcher and batter drills (the bar at the bottom shows it: "X CHANGE"); on days you pitch the game rates you and grows you as a pitcher, and on days you only bat, as a hitter. You start every fifth game of your team by its schedule (off days do not count; a turn you are injured for is skipped), also without the DH batting as the pitcher, and are the DH in the others. On the MLB Life menu, **X** switches the bottom panel between your pitcher numbers (ERA, W-L, K, SV) and your batter numbers (AVG, HR, RBI, SB); the choice lasts until the next day. In practice, the bottom panel shows your batter abilities when you pick the batter drills. To change your role, talk to the manager (FREE › CHAT › STAFF › MLB Manager › **About my two-way role.**): **Two-way player**, **Batter only** (DH every game, never pitches) or **Pitcher only** (starts every fifth game without batting and sits out the others). It is saved with the game and can be changed as often as you like. It is saved in `Config.toml` (`[season] two_way_player = true`).

- It applies to new Season mode games and new MLB Life careers; games already started stay as they were.
- With 15 and 15 the game's schedule generator leaves uneven schedules (142 to 162 games a team), so the runtime uses its own with the major leagues' format since 2023: 162 games a team, 13 against each division rival (52), 6 or 7 against the rest of the league (64) and 46 interleague (3 against each team of the other league and 4 against the natural rival: Yankees–Mets, Cubs–White Sox, Dodgers–Angels…), in series of 2 to 4 games, about 81 at home, from March 25 to late September. Dates and matchups are not a real year's: for that, a season pack with `schedule/<year>.csv`.
- A season pack with `[divisions]` uses its divisions even when this says No (`docs/en/mods.md`).
- With Start (instead of Quick Start), the Custom League screen opens on 15/15 and lets you confirm 15 and 15 (the original game only takes even leagues). If you change the layout there and confirm it, yours is played; the enhancement only changes 2008's leagues as they are.

**Success teams in Exhibition and Season** (always on since December 13, 2026; it used to be the option SETTINGS > ENHANCEMENTS > SUCCESS TEAMS IN EXHIBITION): Success mode's ten teams (Green Apples, Golden Apples, Burgers, Mach Socks, Aegis, Wild Jokers, Gigantes, Guava Strawberrys, Mon Mon Monkeys and Galaxy Sharks) can be picked in Exhibition, with their logo, name, uniform and the players on the disc: Marvin, Sittch, Frank and Tom on Green Apples, each rival's star and supporting players; the rest of the roster (up to 25) are generic players named after each team's theme. They show in a row of their own at the end of the grid, after the 32 Arrange places, so they take no Arrange place. They also show in **Season** (Start › Major League Mode › ENTER ARRANGE TEAM, after Arrange 32: they swap in for an MLB team like an Arrange team and play with their short name, logo, uniform and players, in their stadium: Green Apples in GreenApples Stadium, Golden Apples in GoldenApples Stadium and the others in the replaced team's; in Team Entry, **X Stadium Info** on one of them opens HOME STADIUM to pick another, mod stadiums too) and in **League**'s team entry. Marvin, Sittch and the other characters look as they do in Success (hair, face and accessories): the match loads Success's model pack for that. Marvin and Sittch are on both Apples teams; on the second one they look like ordinary players. `[exhibition] success_teams` in `Config.toml` is no longer read. Arrange's own PNG marks and logos (`UserData/arrange/marks` and `logos`) and imported uniforms are always on too; `[arrange] custom_marks` is no longer read.

## Season Editor (TOOLS)

**TOOLS > SEASON EDITOR** opens the Season Editor in its own window (`docs/en/season-studio.md`). There you see what a new Season mode or MLB Life game will use, set up each mod (start year, roster ages, DH and leagues, with «Original» to keep the game's), download real schedules and see them month by month. The foot of **ENHANCEMENTS** sums up in one line what the next new game will start with, since what a mod brings overrides those options.

## Updates (from v0.1.8)

When it opens, the launcher checks in the background whether GitHub has a new version (the latest release's `update-manifest.txt`). Offline or if the check fails, nothing happens: **PLAY** works as usual.

- **The notice shows once per version:** «New version vX.Y.Z», the version you have, the download size and whether it is a **quick update** (the game is translated again and only what changed is recompiled: a couple of minutes) or a **full** one (the whole game is translated and compiled again, as when installing). **What's new** opens the release notes (its Discussion).
- **Yes:** downloads only the parts that changed, builds the new version next to the installed one and, when it is done, the launcher closes, switches versions and the game opens by itself in the new one. Your saves, settings and mods are not moved. Meanwhile you see the step, the MB downloaded and a progress bar; **Cancel** (or closing the launcher) stops everything and leaves the previous version playable. Only in the last seconds, while it switches folders, is **Cancel** no longer offered.
- **If something fails** (download, check or build) the error is shown with **Retry**; the installed version was not touched. The full log is `Update\update.log` in the installation.
- **Before saying Yes, close the Texture, Season, Callname and Uniform Studio** if you opened them from TOOLS: they stay open after the launcher closes and keep game files in use. If the version switch cannot be done (a studio open, a file in use), nothing is touched or what was done is undone: the game opens again in the version you had and the launcher shows the error once. The switch's log is `Update\swap.log` (`Update\rollback.log` for GO BACK TO).
- **No:** saves `[update] notified = "X.Y.Z"` in `Config.toml` and leaves an orange «New version vX.Y.Z» marker next to the version, bottom right. Clicking it opens the notice again; **TOOLS > CHECK FOR UPDATES** checks again and opens it even if you said no.
- **TOOLS > GO BACK TO vX.Y.Z** (shown after the first update) returns to the previous version. It first asks whether to also **bring back the saves from before the update** (Yes: those come back and what you played in the new version is lost; No: you keep the current ones). The launcher closes, switches versions and opens by itself. Afterwards the option becomes **SWITCH TO vX.Y.Z** (the newer version you left, with no question about saves), and that version's notice no longer pops up by itself: the marker stays.
- **If the power went out in the middle of a version switch**, **REINSTALL** with the Setup makes the game whole again (saves and mods are kept) and removes what was left halfway (`Staging`, `Rollback.tmp`), so updates work again.
- **Space:** the installation keeps about 2 GB so it can update itself: the `Build` folder (the runtime's source code and the tools to rebuild it) and `Previous` (the previous version, for GO BACK TO). An update needs a few hundred MB more while it runs (the download and the new version in `Staging`).
- **v0.1.7 and older** cannot update themselves: install v0.1.8 once with its Setup (**REINSTALL** keeps saves and mods); from then on the launcher updates. The same if the notice says this copy cannot update itself (button **Download the Setup**).
- **Linux and Steam Deck:** only installs made from a kit on that same machine (`kit.txt` next to the executable and the kit folder present) update from the launcher: the launcher downloads the new kit and runs `tools/linux/update.sh` (see `docs/en/linux.md`). A copy built from a git clone, or copied from another PC, offers **Download the kit**. Logs: `<install>.download/update.log` and `<kit>/local/analysis/update-build.log`.

## Saving

The existing mapping files and the `[controller]` section of `Config.toml` are kept. The additional settings are saved under `UserData` in portable installations:

- `stick_response.txt`: sensitivity of both sticks per player; versioned file, with default values of 1 if it is missing or invalid.
- `launcher_prompts.txt`: chosen button-name family.

The binary format of the existing mappings doesn't change. A stick direction assigned to a button uses the `nativeButton` field that already existed in the axis mapping. The reproducible patch is `tools/patches/wiicompiled-launcher-controls.patch`, applied after the existing patches by `tools/wiicompiled-translate.ps1`.

## Verification

`tools/test-launcher.ps1` creates a private portable copy under `local/analysis/launcher-tests/` and runs a short test with an SDL virtual controller. It checks:

- button-name changes and rejection of small stick noise;
- sensitivity applied by `PADRead` with the full range of travel;
- capture on the button itself and swapping of duplicates;
- stick direction assigned to a button;
- cancelling with Esc;
- controller disconnection;
- reading the settings in a new process;
- in a third pass, the settings list with the controller: one row per press, changing with right, held Cross that changes only once, and R1 for the next tab.

It doesn't start a game or modify the settings of the user's installation.

The `mkw_stick_response_tests` target checks center, dead-zone edge, diagonals, monotonic response, sensitivity and extremes. The interface was reviewed at 640×480, 800×1061, 1280×720 and 1920×1061. This does not replace a physical check with the user's controller.
