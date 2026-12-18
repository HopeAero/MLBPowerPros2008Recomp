# Debugging the game

Tools to find bugs in any mode (Exhibition, Season, MLB Life, League, Arrange, Success) without blindly pressing through menus. Patch `wiicompiled-debug-console` (code in `runtime/src/hle/mlb/debug_console.cpp`).

## Debug console

Off by default. Turn it on with **SETTINGS > INTERFACE > DEVELOPER MODE** in the launcher (`[debug] developer_mode = true`, no variables: so a tester can send their log) or with the environment variable `MLBPP_DEBUG=1` when starting the game. Besides `UserData/debug/debug.log`, every run leaves its full output (version, each patch's messages such as `[two-way]`) in `UserData/Logs/<product>_<time>_pid<pid>/console.log` (portable install) or in `%LOCALAPPDATA%\WiiCompiled\Logs`; they are deleted after 4 days.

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
| `cover on` / `cover off` / `cover dump NAME` | coverage: with `on`, every translated function that runs sets its bit (all of them, not just 256); `dump` writes `debug\NAME.cover`, one address per line. Comparing two runs tells which functions only run in one (that is how the draft was found) |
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

## Save states

Like an emulator's, within one session (patch `wiicompiled-save-states`, `src/save_state.cpp`): **F5** saves, **F7** loads and **F6** picks the slot (1-3). In the console: `savestate [N]` and `loadstate [N]`. On with **SETTINGS > INTERFACE > DEVELOPER MODE** in the launcher (`[debug] developer_mode = true`) or with the debug console (`MLBPP_DEBUG`); otherwise the keys do nothing, so a player cannot load a state by accident. With it on, the F10 bar has a **Developer** menu with the three slots (empty or the time it was saved; a click picks it), save, load and "Clear all slots", which frees the memory. The notice shows at the top left.

- **How it works:** the game's threads are fibers on one host thread. In `GXCopyDisp` (frame done, Aurora's worker idle) all but the drawing one wait in a fiber switch; a separate fiber copies MEM1, MEM2, the Kamek area and the locked cache, each thread's `FIBER` block and committed stack, the fiber table, the shared `CpuContext` and the modules' state (sleep timers as time left, the time base, VI, AI, interrupts). Loading writes it all back and switches to the fiber that saved, which wakes up inside its own save; then GX texture and display-list caches and the audio sample window are invalidated.
- **Measured** (tester's save, 5/9/2022): save 26-36 ms, load 12-18 ms, 5 threads and about 4 MB of stacks; each slot takes about 160 MB of RAM. Tested: Season menu <-> Options, inside a game (warm-up and after a play), game to menu and menu to game, with real F5/F6/F7.
- **Limits:** only while the game stays open. If a game thread ended after the save, the load is refused ("no longer matches the game's threads"); threads created after it are destroyed. With a NAND file open the save waits (up to about 5 s). Aurora's GPU state is not saved: the first frame after a load can show some of the previous one. The MLB natives' caches (Arrange marks, `season_cap`) are not saved: do not load a state from another archived season.

## Next phases

1. More groups per mode (draft, finances, Success, match) as functions get documented.
2. Per-mode state dumps (`dump season`, `dump match`…) with the known fields.
3. A command to play a match in fast mode without going through the pause menu.
