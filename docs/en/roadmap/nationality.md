# Player nationality (analysis, not programmed)

Status: analysis of December 11, 2026. Nothing implemented. ES: `docs/roadmap/nacionalidad.md`.

## Goal
A country per player. First to **show** it (a flag on the player card and on the draft list); later to **filter and
search** by country, give **generated players** a country and, further on, a **WBC-like mode** (national teams).

User decisions: real players' country comes from **PowerUp+**; the flag shows on the **player card** and the **draft
list**.

## Where the game keeps players
- **0xB0-byte record** per player (name, number, position, hand/side, looks, abilities, pitches, birth, years in the
  majors, card stats), few-bit fields. `fn_1_2ECBA0` (`0x808621F4`) gives the record by id. Id blocks: 1-1300 base
  roster, 4001-5000 Success, 7001-9000 Season, 9001-12000 MLB Life.
- **Tables by id:** A (0x18: team, salary, stars, flags), B (0xA0), C (0x84; 0x44 in MLB Life) and the card (a map,
  `0x80B2D27C`).
- On disk: the save (`pm3usse0.dat` for Season); the stock roster in `game_data.pack`.
- **No country field.** The record cannot grow (0xB0 fixed in the game, saves and `game_data.pack`); unnamed bits are
  not proven free and PowerUp+ could overwrite them.
- **Decision:** a field of the recomp's own, outside the record.

## PowerUp+
- It already knows the birth country: generating rosters from stats it queries the MLB API
  (`Fetchers/MLBStatsApi/PeopleResults.BirthCountry`, `PlayerGenerationData.BirthCountry`), but only uses it to guess
  skin tone (`ComplexionGuesser` with `CountryAndComplexion_Library.csv`) and drops it.
- `Entities/Players/Player.cs` has no country field.
- Needed (in `tools/patches/powerupplus-2008.patch`, GPLv3):
  - a `Nationality` field on `Player`, stored in its database;
  - the generator fills it from `BirthCountry`;
  - a picker in the editor;
  - fill the imported 2008 roster (which has no country) with its existing name lookup (`MLBLookupService`),
    checking namesakes;
  - export: an extra file in the "MLB Power Pros 2008 Mod" zip (e.g. `nationality.json` per roster player), leaving
    the `.dat` alone (the 2007 save format, no room).

## Recomp
- **Loading the mod:** the runtime already converts the `.dat` at start; it would read the countries file there and
  tie it to the base roster ids (1-1300).
- **Reverse engineering left:** how those ids move to Season (7001-9000) and MLB Life (9001-12000) when a game starts
  (fixed offset or a copy in another order).
- **During a game:** a file next to the save (like `.minors`) that follows the player on every id change: AA/A moves
  (already ours), the draft (the generated player gets a country), retirements (the game reuses the id).
- **Generated prospects:** country given in `fn_1_5E10F4` (decompiled) with an MLB-like spread (USA, Dominican
  Republic, Venezuela, Puerto Rico, Cuba, Mexico, Japan, Korea…).
- Must work in MLB Life too.

## Showing it
- **Card:** `fn_1_5772C4` → `fn_1_D0C8` (decompiled). **Draft row:** `fn_1_644F18` (99%): age, hand/side (picture
  `[throws*3 + bats]` at +0x37D0), 5 stars (+0x37D4), skin (+0x37E8), ability chart.
- Neither has room for a flag. Native UI (no overlays): reuse a layout node or a hidden one, with the flag as an atlas
  picture (like the AA/A labels). Layout reverse engineering left.
- **Flags:** original generated art (never from a game), about 20 countries for MLB and 16-20 for a WBC; a star's
  height. No country: no flag.

## Later
- Filtering and search by country: direct once the field exists.
- **WBC:** the field is the base (national teams = filter by country). The mode (format, groups, uniforms, parks,
  menus) is its own project. Nothing from MLB Power Pros 2009 can be included (code, art or data); at most reading
  data from the player's own 2009 disc, to be studied.

## Risks
- Id changes: a missed add, remove or reuse path leaves the country on another player.
- Old rosters or other modders' rosters without countries: the UI must cope.

## Proposed order
1. Reverse engineering: base ids → Season / MLB Life; card and draft row layouts.
2. PowerUp+: field, auto-fill, editor, export.
3. Recomp: reading the mod, the save file, following ids, generated players' country.
4. Flags and drawing them on the card and draft.
5. Filters and search; then the WBC.
