# Debugging the game

Tools to find bugs in any mode (Exhibition, Season, MLB Life, League, Arrange, Success) without blindly pressing through menus. Patch `wiicompiled-debug-console` (code in `runtime/src/hle/mlb/debug_console.cpp`).

## Debug console

Off by default. Turn it on with the environment variable `MLBPP_DEBUG=1` when starting the game (also in the port players get, so a tester can send their log).

- **Commands:** written to `<user data>\debug\cmd.txt`, one per line (in the dev build, `local\wiicompiled-mlb\build\UserData\debug\cmd.txt`). The game runs them on the next frame and deletes the file.
- **Results:** on the console (`[debug]` lines) and in `<user data>\debug\debug.log`.

| Command | What it does |
|---|---|
| `help` | lists the commands |
| `state` | game mode, current / next / previous scene and its phase, Season or MLB Life date |
| `peek ADDR N` | N bytes (1–256) from address ADDR (hex) |
| `poke ADDR HEX` | writes bytes from ADDR |
| `watch ADDR N [NAME]` | logs every change of those bytes (checked every frame); `unwatch ADDR` removes it |
| `date` | Season / MLB Life date |
| `goto-date MM-DD` | moves the Season / MLB Life date within the same year (today and the day before) |
| `dump NAME` | MEM1 and MEM2 to `debug\NAME.mem1` / `.mem2` |
| `trace ADDR...` | traces those functions: each entry with r3–r7 and LR (the first 40, then 1 in 1000) |
| `trace-group NAME` | traces a group from `debug\groups.txt` (template in `tools/debug/groups.txt`) |
| `untrace ADDR` / `untrace all` | removes traces |
| `trace-stats` | calls counted per traced function |

Also, every **scene change** is logged (`scene A -> B`, with the date), no command needed.

## Per-function traces

The translator (`translation.trace_entries: true` in `config/wiicompiled/rl8e54.yml`) starts each function with `MKW_TRACE_ENTER(address, ctx)` (`ppc_runtime.h`): it reads one byte of a 64K-entry table (`g_wiicompiled_trace_bits`, index `(address >> 2) & 0xFFFF`) that stays 0 while nothing is traced, so it costs nothing measurable. **Measured** with the match benchmark (Yankees–Colorado, 40 s, D3D12, x4): without traces 59.88 fps and 4.19 % process CPU; with the checks in all 48,223 functions, 59.90 fps and 4.09 % (noise). Turning a trace on needs no retranslation or rebuild.

- The state-free copies of 1,731 leaf functions are traced too, but without registers (they have no `CpuContext`).
- Not traced: leaves the translator **copies into** their callers (seen as `// inline leaf 0x…`) and functions the runtime **replaces** with a native one (`REGISTER_NATIVE_FUNCTION_AS`).
- Changing the translator or `trace_entries` needs a retranslation (`tools/wiicompiled-translate.ps1 -Build`).
- **Switch:** the yml is shared; the Switch patch chain must include `wiicompiled-debug-console` (it defines the table and `WiicompiledTraceEnter`) or linking fails.

## Automatic detection

With the console on, no commands needed:
- **No frames for 10 s** (a separate thread): logs the state. For hangs where the game stops drawing.
- **Date unchanged for 60 s** with Season or MLB Life up: logs the state once per scene and day. For "the simulation got stuck".

## Frame pacing and camera

Without the console, through environment variables (output on stderr; the match benchmark keeps it in `UserData\Benchmarks\monitor-*\*.stderr.log`):
- `MLBPP_PRESENTLOG=1`: one `[present]` line per presented frame, with the time, DWM's last vblank, the phase within the refresh and its period (Windows only). A steady phase away from 0 and 16.7 ms = one frame per refresh. Analysis: count presents per refresh (0 or 2 = judder).
- `MLBPP_CAMLOG=1`: one `[cam]` line per view rebuild (`0x80055D24`), with the shot (`view`, 1 = play), the camera, whether it is the main one, eye, target and `cot`.
- `MLBPP_VBLANK_LOCK=0`: turns off anchoring the VI to the monitor's refresh (`docs/en/pitfalls.md`), to compare.

## Scenes seen in Season mode

Read with `state` (12/8/2026): 212 season menu, 213 start-of-month talk, 214 notices, 220 match preview, 411 match, 222/223/226/227/228 after-match screens, 239 calendar, 240 calendar simulation.

## Example: the 7/14/2026 hang

A tester's save (White Sox, 2022, simmed to 2026). With the console: roll it to 2026, at the menu `goto-date 07-12`, `watch <state+4> 2 day`, and on the calendar "Skip to the end of 7/16". The log shows each simulated day (`00C1 -> 00C2 … -> 00C6`, scene 240) and then 7/22 to 7/29, past the 7/21 All-Star Game. **It did not get stuck here**; the 2026 schedule is rebuilt each new season, so theirs may differ. Their save from right before the hang is still needed.

## Next phases

1. More groups per mode (draft, finances, Success, match) as functions get documented.
2. Per-mode state dumps (`dump season`, `dump match`…) with the known fields.
3. A command to play a match in fast mode without going through the pause menu.
