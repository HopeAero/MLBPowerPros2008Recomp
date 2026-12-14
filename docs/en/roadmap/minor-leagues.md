# Minor leagues: AA and A

*Español: [../../roadmap/aa-a.md](../../roadmap/aa-a.md)*

**Status:** in progress; phase 1 reverse engineering started on 10 December 2026 · [Roadmap](../../../ROADMAP.md)

Requested by the project owner (2026-12-10). Besides MLB and AAA, every organization gets an **AA** and an **A** team of 30 players each, in Season and MLB Life, visible and managed in the game with its own UI.

## Why
- **Realism:** the game only knows MLB and AAA in 44 slots per team. Draft picks take those slots and the CPU has to let players go to make room.
- **Id limit:** the player table holds 1686 records (ids 7001-9000; MLB Life 1498, 9001-12000). Each draft class (up to 320 prospects) uses ids, and long games run out of free ids: broken prospects with id 0 show up.

## Decisions (10 December 2026)
- **A native store, not the game's table.** The game keeps seeing MLB + AAA in its 44 slots and its save block does not change. AA and A players live in a runtime store with its own file next to the save (`<save>.minors`): they use no ids, the orphan collector (`fn_1_61148C`) does not delete them and they do not count in the roster margins. Details and rejected alternatives: `local/analysis/player-table/estudio.md` section 5.
- **The draft goes to A.** A drafted player leaves the table and joins his organization's A team; his id goes back to the free-id list. This frees the most ids.
- **30 in AA and 30 in A** per organization (about 1800 players; a ~1 MB file).
- **In-game UI from the first version**, with the game's scenes, lists and textures (no overlays).
- **MLB Life parity:** everything that works in Season has to work in MLB Life.

## Phases
1. **Data** (in progress).
   - Export a player from the game to the store: the 0xB0 record + table A (0x18) + B (0xA0) + C (0x84; 0x44 in MLB Life), and release him the game's way (`0x80B9587C`), which gives his id back.
   - Import him back as AAA with a new id, the game's own way (new player, slot, team, contract).
   - A `.minors` file on save and load; a new game = an empty store; a save without the file loads as the original.
   - Reverse engineering: `local/analysis/player-table/export-import.md`.
2. **Rules.** The draft sends players to A. At season end: promotions (A -> AA -> AAA when the 44 have room), demotions (the worst of AAA to AA), development and age retirement in AA and A, and the CPU using all of it.
   - **Development** (12/11/2026, done): the game grows CPU teams during the season (`fn_1_5FB3F0`, phases 4-9) and the user's (points, `fn_1_688128`), never AA or A. AA and A use the CPU rule at the same moment (a `fn_1_5FB384` native): per organization and level, score = stars + 2 for a record flag + age (≤ 22: 5 … 35+: 1), draw `random(score + 1)`, and the top 3, 4 or 5 by how the club is doing raise one ability each (`fn_1_5FB9B8`, its three bugs fixed for everyone: CPU MLB/AAA included). The user's organization too. `MLBPP_MINORS_GROW_TEST=N` runs N passes when the roster screen opens, to see it on the card.
   - **Free-agent reserve during the draft** (12/11/2026, done): the class asks for rounds × teams + 10 prospects and each needs an id and a pool place (500). When they do not fit, the least wanted free agents (the oldest, then the lowest salary) wait out the draft in the store (a reserve level, never shown) and go back to the pool when it ends, with new ids. Tested on the tester's save: 279 free agents, 144 reserved, 310 prospects and 10 of 10 rounds, all 144 back.
3. **UI.** AA and A lists in the game's roster screens and moving players up or down. Reverse engineering: `local/analysis/player-table/ui-aa-a.md`.
4. **More ids (optional).** Capacity from 1686 to 2000 (study section 5.1), if ids still run short with AA and A.

## Known risks
- A player who comes back from the store gets a new id: whatever the game keeps under the old id (history, awards) is lost or orphaned. Phase 1 lists every place that stores ids.
- The free-id list can get stuck (its last id points at a used record) and a full free-agent pool deletes or overwrites players: this has to be handled before importing.
- MLB Life has its own layout (`fn_1_4E008C`) and constants.
