# AR Codes catalog

The F10 **AR Codes** window and the launcher's Action Replay page list the codes from the code sheet
("AR Codes" and "Value Lists" tabs), and only those. They are compiled into the runtime as `runtime/include/ar_catalog.h`,
which `tools/patches/wiicompiled-action-replay.patch` creates.

## Updating the codes

1. In the sheet, export each tab with File > Download > Comma-separated values, and save them over
   `ar_codes.csv` and `value_lists.csv` in this folder.
2. Run `python -I tools/action-replay/build_catalog.py --patch tools/patches/wiicompiled-action-replay.patch`
3. Re-apply the patch and rebuild.

## Original values (to undo a code)

`python -I tools/action-replay/find_originals.py` reads the game's own value of every address the codes write and
makes `ar_originals.csv` (opens in Excel) and `ar_revert_codes.txt` in `local/ar-codes/`, from the disc in
`local/disc`. The Windows Setup and `tools/linux/build.sh` make them too, in the install's `AR Codes` folder. They hold
words of the game's program: never commit or publish them (`tools/check_no_game_data.py` refuses them).

## How the sheet becomes the window

- Column 1 (**Category**) is the first screen. Categories show in sheet order.
- Column G (**Right side (min-max)**) is the text shown at the right of a line's value box in the
  editor (any text: `0-30`, `1-15`, `-30 to 30`). Empty shows the range the `x` digits allow.
- A code whose lines are all fixed is an on/off checkbox.
- A code with `x` digits (for example `01036B89 0000000x`) gets an **Edit** button. Each line becomes a
  field with a tick box ("set this one"), a number, and a drop-down when the line names a value list
  (`(see Value Lists: Items)`) or lists options inline (`Day = 0, Night = 1.`). After **Save and turn on**,
  the checkbox works like any other code.
- `ActionReplay.ini` is not read: to add or change a code, change the sheet and rebuild the catalog.
- `build_catalog.py`'s LINE_FIXES corrects sheet lines that are wrong (Stretch Only writes `38800001`,
  not the original `38800000`).
- A code that rewrites game instructions (an address in the DOL or `ovl_main.rel` text) works on PC
  where the runtime covers it: the game functions the sheet's codes patch (runtime/src/hle/mlb/action_replay)
  run through the Action Replay interpreter (runtime/src/ar_interp.cpp) while the code is on, and Stretch
  Only is handled by hle/mlb/pitcher_delivery.cpp. A new instruction code outside them is tagged
  **(Dolphin/Wii only)** until a hook is added for its function.
