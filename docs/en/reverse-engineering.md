# MLB Power Pros 2008 (Wii) — Reverse-engineering reference
*Versión en español: [../ingenieria-inversa.md](../ingenieria-inversa.md)*

What is known about the game's internals, ordered by system: addresses, structures, file formats, threads and the scene flow. It comes from the work of the native recompilation project and is meant for the modding community and for future developers.

- **Version:** `RL8E54` (USA, NTSC-U). All addresses are for this version.
  - `main.dol` SHA-256 `789c208f1611c4b150d272eb32cbd461d24aebbc5d7c11a420102d868ff1c5f7`
  - `ovl_main.rel` SHA-256 `dcc37a1a4824702feff5bcaa6aae7cefdedfc3b5d832fbf3de92b982a59b4edc`
- **What it is not:** it is not a decompilation. The whole game is recompiled (translated from PowerPC to C++), but almost all of its code is still unnamed (`func_8003A248`…). What is here was found while fixing specific bugs or building tools (mods, roster, benchmark).
- **Reliability:** each fact says where it comes from. "Disassembly" and "runtime" are checked in the binary or in the running game. "Observed" is behavior seen without reading the code that produces it.
- **No game content:** this document does not include game bytes, resources or code, only descriptions.
- **How to build the PDF:** `python tools/build_re_pdf.py` (it writes it to `local/docs/`).

## Quick access

What you are looking for and where it is:

| Looking for… | Go to |
|---|---|
| Season mode: date, year, seasons, per-year tables | [Season mode](#9-season-mode) |
| Game schedule (table, team numbers, generator) | [Game schedule](#game-schedule) |
| Season save (`.dat`) | [Season save file](#season-save-file) |
| Players and roster (`game_data.pack`) | [Roster: `game_data.pack` and player format](#7-roster-game_datapack-and-player-format) |
| Stadiums (models, collision, adding stadiums) | [Stadiums: `PJ7M` models and `tbl` table](#6-stadiums-pj7m-models-and-tbl-table) |
| Textures and packs (`PACKWII`) | [`PACKWII` format](#packwii-format) |
| Disc files (`project.bin`) | [Disc and `project.bin`](#5-disc-and-projectbin) |
| Menus and scenes | [Scenes, menus and setting up a match](#8-scenes-menus-and-setting-up-a-match) |
| Commentator and sound | [Sound engine and commentator](#4-sound-engine-and-commentator) |
| Match camera | [Match camera](#match-camera) |
| Controllers | [Controllers](#11-controllers) |
| Save data, NAND | [Save data, NAND, SYSCONF and ES](#12-save-data-nand-sysconf-and-es) |
| Porting the game: what must be respected | [Game quirks that matter when porting](#14-game-quirks-that-matter-when-porting) |
| Tools and how to keep investigating | [How to keep investigating](#15-how-to-keep-investigating) |

## Contents

1. [Executable and memory map](#1-executable-and-memory-map)
2. [Boot and operating system](#2-boot-and-operating-system)
3. [Threads and timing](#3-threads-and-timing)
4. [Sound engine and commentator](#4-sound-engine-and-commentator)
    [Threads](#threads) · [AX channels and voices](#ax-channels-and-voices) · [Commentator streams](#commentator-streams) · [Voice banks and names](#voice-banks-and-player-names-callnames)
5. [Disc and `project.bin`](#5-disc-and-projectbin)
    [`PACKWII` format](#packwii-format)
6. [Stadiums: `PJ7M` models and `tbl` table](#6-stadiums-pj7m-models-and-tbl-table)
    [`PJ7M` model](#pj7m-model) · [`tbl` table](#tbl-table) · [Trees A and B](#trees-a-and-b) · [Writing the collision](#writing-the-collision) · [Writing stadiums](#writing-stadiums) · [Bringing in an external model](#bringing-in-an-external-model) · [Field inventory for writing packs from scratch](#field-inventory-for-writing-packs-from-scratch) · [Writing packs from scratch](#writing-packs-from-scratch) · [What the fields do, tested in the viewer](#what-the-fields-do-tested-in-the-viewer) · [Stadium from scratch in the game](#stadium-from-scratch-in-the-game) · [Game stadium list](#game-stadium-list) · [Pending](#pending) · [Tools](#tools)
7. [Roster: `game_data.pack` and player format](#7-roster-game_datapack-and-player-format)
8. [Scenes, menus and setting up a match](#8-scenes-menus-and-setting-up-a-match)
9. [Season mode](#9-season-mode)
    [Screens and menus](#screens-and-menus) · [State, date and year](#state-date-and-year) · [Game schedule](#game-schedule) · [Year rollover and number of seasons](#year-rollover-and-number-of-seasons) · [Per-year data](#per-year-data) · [Season save file](#season-save-file)
10. [Graphics (GX and VI)](#10-graphics-gx-and-vi)
    [Match camera](#match-camera)
11. [Controllers](#11-controllers)
12. [Save data, NAND, SYSCONF and ES](#12-save-data-nand-sysconf-and-es)
13. [Identified libraries and functions](#13-identified-libraries-and-functions)
14. [Game quirks that matter when porting](#14-game-quirks-that-matter-when-porting)
15. [How to keep investigating](#15-how-to-keep-investigating)

---

## 1. Executable and memory map

The game is a small DOL and a large REL module with almost the whole game.

| | File | Text | Data | BSS |
|---|---:|---:|---:|---:|
| `sys/main.dol` | 2,299,840 | 1,200,448 | 1,099,136 | 954,200 |
| `files/ovl_main.rel` | 11,229,928 | 7,820,936 | 1,806,784 | 154,196 |

- **Entry point:** `__start` at `0x8000403C`; `main` at `0x8005E4C4`.
- **Functions:** the REL has 87% of the code. There are 48,177 functions in the map: 5,065 in the DOL and 43,112 in the REL. Only 1,794 have a name (almost all from the SDK, in the DOL).
- **Small data areas:** `r13` (`_SDA_BASE_`) = `0x80322060` and `r2` (`_SDA2_BASE_`) = `0x80323940`. They are set by `__init_registers` (`0x800041A8`).
- **REL `ovl_main.rel`:**
  - Module 1, REL format version 3.
  - Loaded at `0x80575580`, with its BSS at `0x8102B0C0`.
  - `_prolog` `0x80AA0718`, `_epilog` `0x80AA0794`, `_unresolved` `0x80AA07DC`.
- **REL BSS details** (runtime):
  - The REL takes a whole free gap of `0xAB5B20` bytes in the main heap and ends at `0x8102B0A0`.
  - The BSS comes right after, behind a `0x20`-byte block header: at `0x8102B0C0`.
  - If the BSS ends up `0x20` lower, its last variables overwrite the header of the next block and break the heap's free list.
- **Arena top:** `0x817FFD40`. Dolphin places the FST (`0x2C0` bytes) at the very top of MEM1.
  - The game sizes its main heap with the whole arena and fills it almost to the byte.
  - With a lower arena, a 278 KB load returns NULL. The game then copies a `PACKWII` package to `0x80000000` and destroys the system's global variables.
- **Main heap** (disassembly of `0x80051474`):
  - Object at `0x802B57A8`; first-fit search through the free list (`+0x10`).
  - `0x20`-byte block header before the data:

| Offset | Field |
|---|---|
| `+0x00` | flags (`0x80000000` free, `0x40000000` used) |
| `+0x08` | data size |
| `+0x0C` / `+0x10` | free-list links |
| `+0x14` / `+0x18` | previous / next block in memory |

- **Game heaps** (created by `0x8005AF78` at boot; allocate with `0x8005A804` from the head, `0x8005A9DC` from the tail and free with `0x8005ABAC`, handle in `r3`):
  - `0x802B57A8`, MEM1: the whole MEM1 arena (from `0x8032EAE0`, which the game forces) up to `0x81800000`.
  - `0x802B57C8`, MEM2: a **fixed** `0x033E0000 - 0x800` bytes from the MEM2 arena start, i.e. `0x90000800`–`0x933E0000`, the whole retail arena. It ignores the arena top.
  - The MEM2 tail holds, among others, 1 and 2 MB buffers (`0x800329A4`) and the stadium graphics pack (`0x800434B8`). When an allocation fails, `0x800434B8` retries it forever: that is the hang on "Preparando partido" with a 32 MB pack (traced on 18 October 2026).
  - The recomp replaces `0x8005AF78` with a native version (`hle/mlb/game_heaps.cpp`, patch `wiicompiled-mlb-mem2-heap`) that gives the MEM2 heap the whole arena: 125.7 MB with the runtime's 128 MB of MEM2.
- **Game singleton objects**, pointers inside the REL BSS:
  - `0x81033268`: scene manager ([section 8](#8-scenes-menus-and-setting-up-a-match))
  - `0x8104E1D8`: match configuration
  - `0x8103D118`: common match data

Sources: `docs/en/phase0-report.md`, `config/wiicompiled/rl8e54.yml`, `tools/patches/wiicompiled-mlb-overlay-loader.patch`, `wiicompiled-rel-bss-address.patch`, `wiicompiled-match-benchmark.patch`.

## 2. Boot and operating system

**Sequence:**
1. `__start` calls `__init_registers` and `__init_cpp` (`0x800A8730`), and then `main`.
2. `main` loads `ovl_main.rel` from the DVD, links it (`OSLink`) and calls its `_prolog`.
3. Screens: Wii Remote strap warning (asks for A), "NOW LOADING" (while it loads the REL and reads more of `project.bin`), memory check ("The Wii system memory is being checked."), 2K Sports logo, intro video, main menu.

**REL loader, `0x80051474`** (rebuilt in `hle/mlb/rel_loader.cpp`):
- Takes the module index in `r4` and returns 1 if it loads it successfully.
- Module table at `0x8020B920`, `0x28`-byte entries:

| Offset | Field |
|---|---|
| `+0x0C` | pointer to the file name |
| `+0x10` | use counter |
| `+0x14` | module address; if not 0, it is already loaded and only one use is added |
| `+0x18` | size |
| `+0x1C` | BSS address |
| `+0x20` | BSS size |

- Load steps:
  1. `DVDOpen` `0x800A9764`
  2. allocation with `HeapAlloc` `0x8005A804` (aligned to `0x20`)
  3. `memset` + `DCFlushRange` `0x8009C488`
  4. `DVDReadPrio` `0x800A9CDC` with priority 2
  5. `DVDClose` `0x800A9A10`
  6. allocates the BSS
  7. `OSLink` `0x800A1678`
  8. calls `_prolog` (module header `+0x34`)
- If anything fails, it frees with `HeapFree` `0x8005A76C`.

**Low memory:** the disc header at `0x80000000` holds `RL8E` + `54`. The game overwrites it once running, so the game code cannot be read from there after boot.

**SYSCONF:**
- `OSInit` (`0x8009AA90`) waits while `SCCheckStatus` (`0x800D1AB0`) returns "busy"; the read is started by `SCInit` (`0x800D1A10`).
- Job state at `0x8031B788` (1 busy, 3 read finished, 0 ready).
- Control block at `0x802D3E40` and SYSCONF buffer at `0x802D3FE0` (`0x4000` bytes).
- If the SYSCONF is not valid (checked by `0x800D2064`), the game creates an empty one with the `SCv0` and `SCed` markers and boots with default values.

**STM:** `__OSInitSTM` (`0x800A5B6C`) stores its init flag at `r13-0x6DDC` (`0x8031B284`). At `+4` and `+8` are the descriptors for `/dev/stm/immediate` and `/dev/stm/eventhook`.

**Located SDK global variables:**

| Address | What it is |
|---|---|
| `0x802B6CD0` | `__OSErrorTable` (at `+0x40`, the floating-point one) |
| `0x802B7078` | `DefaultThread` |
| `0x802B7390` | `RunQueue` |
| `0x802B7490` | `IdleThread` |
| `0x8031B1F0` | alarm queue (`r13-0x6E70`) |
| `0x8031B248` | pointer to the interrupt table |
| `0x8031B268` | `OSDisableScheduler` counter |
| `0x8031A5D8` | `SwitchThreadCallback` |
| `0x8031B290` / `0x8031B298` | power button notice and callback |
| `0x8031B740`, `0x8031B744` | IPC: initialized, low/high buffer |
| `0x80308898` | `btm_cb` (Bluetooth) |

**Thread object (`OSThread`):** `+0x2C8` state (u16), `+0x2CC` suspend count, `+0x2D0` priority, `+0x2DC` wait queue.

Sources: `docs/en/wiicompiled-feasibility.md`, `config/wiicompiled/rl8e54-data.csv`, `hle/mlb/sc_check_status.cpp`, `wiicompiled-mlb-stm-sda.patch`, `wiicompiled-mlb-bringup.patch`.

## 3. Threads and timing

- **The game runs at 60 frames per second** and waits for the vertical retrace (`VIWaitForRetrace`, `0x800B327C`). It does not draw extra frames.
- **Sound threads:** the game has a timer thread that wakes the sound thread every 5 ms (section 4). It measures time in ticks of its loop: each loop is worth 5 ms.
- **The main thread almost never blocks:**
  - During "NOW LOADING" it spins in a loop that does not block. On the console, the other threads make progress because the VI interrupt hands over to the highest-priority ready thread.
  - At the start of a match, while the players walk to their positions, it computes for 17-20 ms in a row (a whole frame) without yielding.
- **Interrupts:** the game code often calls `OSDisableInterrupts` (`0x800A0944`), `OSEnableInterrupts` (`0x800A0958`) and `OSRestoreInterrupts` (`0x800A096C`). On the console, a pending interrupt (for example, an expired timer) is handled right when they are re-enabled.
- **SDK thread functions:**

| Function | Address |
|---|---|
| `OSCreateThread` | `0x800A4448` |
| `OSResumeThread` | `0x800A4B50` |
| `OSInitThreadQueue` | `0x800A3E90` |
| `SelectThread` | `0x800A41CC` |
| `OSSleepThread` | `0x800A4F7C` |
| `OSWakeupThread` | `0x800A5068` |
| `OSSleepTicks` | `0x800A526C` |

- **Mii library (RFL) wait:** `RFLWaitAsync` (`0x800876A0`) spins on `RFLiIsWorking` (`0x80087B94`), which reads the flag at `+0x1B34` of the manager (pointer at `0x8031B168`). Until October 14, 2026 the HLE of `RFLiIsWorking` read the pointer at the Mario Kart Wii address (`0x80386298`, free memory in MLB); it now uses the MLB one (patch `wiicompiled-mlb-disc-identity`).
- **IPC:** `IPCCltInit` (`0x800CC534`) only initializes once: it checks and sets to 1 the flag `r13-26876` (`0x8031B764`), calls `IPCInit` (`0x800CC038`) and allocates `0x1000` bytes from the low buffer (`r13-26908`; the high one is at `r13-26904`). Disassembly, `RL8E54`.
- **The frame loop only waits when it is early:** `func_800472B4` compares `VIGetRetraceCount` (`0x800B442C`) with the count saved at `+0x1E94` of its object and only calls `VIWaitForRetrace` if no retrace has passed (`0x800472F8`-`0x80047308`). When a frame is late it does not block. On the console there is time to spare; on a machine that cannot hold 60 fps, with cooperative threads, lower-priority threads get no turn. That is how the boot loader (priority 24, entry `0x80051A7C`), which reads `project.bin`, never ran and the intro never ended (seen on the slow cores of an ARM phone, October 25, 2026). Fix in `wiicompiled-aarch64`: `VIGetRetraceCount` waits one retrace when a lower-priority thread has been ready for 100 ms without running; a fix to the host scheduler, not something that happens on the console.
- **DSP busy-wait when audio starts:** after `DSPAddTask`, `__AXOutInitDSP` (`0x800BA458`) spins on `while (*(r13-27264) == 0)` (`0x8031B5E0`, at `0x800BA520`), and nothing inside the loop can set the flag: the task's init callback (`0x800BA3E4`, at `task+0x28`) sets it, which `__DSPHandler` calls on the console once the DSP reports the task booted. The runtime's `DSPAddTask` never called it. On x86 the guest read is a plain load and clang removes the side-effect-free loop (the C++ forward-progress rule), so it went unnoticed; on ARM64 with the runtime page-size check the loop stayed and spun forever. Fix in `wiicompiled-aarch64`: `DSPAddTask` calls the init callback of the task it boots.
- **For porting:** the game assumes that timers arrive on time and that interrupts cut into any computation. With cooperative threads you have to provide switch points (after `GXCopyDisp` and when interrupts are re-enabled) and catch up on missed periods.

Sources: disassembly of `0x80027A54`/`0x80027BF8`, `0x800472B4` and `0x800BA458`; thread dumps on an ARM phone; `wiicompiled-preemption-point.patch`, `wiicompiled-periodic-sleep.patch`, `wiicompiled-aarch64.patch`, `docs/en/wiicompiled-feasibility.md`.

## 4. Sound engine and commentator

Investigated in October 2026 to fix the commentator crackle (disassembly, memory watchpoints and runtime). The unnamed AX functions were identified by their behavior, not by signature.

**Sound files on the disc:**

| File | Contents |
|---|---|
| `sound/SeData.bin` | "KSS SE Link Data" |
| `sound/TrSeData.bin` | "KSS BGM Link Data" |
| `sound/WaveData.bin` | "KSS Wave Link Data" |
| `sound/strbgm.bin` | streamed music (321,687,552 bytes) |
| `sound/voice0.bin` … `voice17.bin` | 18 commentator voice banks |

- "KSS" is the label that appears in the files; it is not confirmed which middleware it comes from.
- The REL also has JAudio2/JASystem (`JAS*`, `JAU*`).
- The game's output goes in 3 ms blocks at 32 kHz.

### Threads

| Address | What it is | Priority |
|---|---|---|
| `0x80027A54` | **Sound thread.** Loop: sound work and `OSSleepThread(r13-0x7378)` until the next wakeup. Thread object at `0x80242888` | 4 |
| `0x80027BF8` | **Sound timer.** Loop: `OSSleepTicks(5 ms)` and `OSWakeupThread(r13-0x7378)` | 3 |

- They are created together with `OSCreateThread`, `0x1000`-byte stacks, and started with `OSResumeThread`.
- The period comes from the bus clock: `[0x800000F8] / 4 / 1000 × 5` ticks = 5 ms (303,750 ticks at 243 MHz).
- **The game counts time in loops, not with a clock:** on the console there are 200 loops per second, and if they arrive late, the audio that depends on them gets longer.
- Each loop, in order:
  1. `0x800329BC`, `0x80027CD4`, `0x80028290`, `0x80027F60`, `0x8002809C`, `0x80027EAC`
  2. `0x8002F660`
  3. the stream manager `0x80038E50`
  4. `0x80035A3C`
  5. the channel processing `0x8002C604`
- Every 4 loops it also calls `0x80007360` and `0x800073B0`. The loop counter is at `r13-0x73C0`.

### AX channels and voices

- **55 channels** at `0x80236930`, 596 (`0x254`) bytes each. The pointer to the AX voice (`AXVPB`) is at `+584`.
- The commentator uses **channel 19**.
- **Sound command queue** at `0x80297C20`: 28-byte entries (type, channel, value).
  - Type 8 changes the resampling ratio; ratio 0 = pause.
  - Dispatcher: `0x8002D038`.
- `0x8002C480(channel, mode)`: 0 query, 1 acquire, 2 release. Stopping follows the chain `0x8002C480` → `0x8002C310` → `AXSetVoiceState`.
- **Located AX functions:**

| Function | Address |
|---|---|
| `AXSetVoiceSrc` | `0x800BBD38` |
| `AXSetVoiceSrcRatio` | `0x800BBDBC` |
| `AXSetVoiceState` | `0x800BB99C` |
| `AXSetVoiceAddr` | `0x800BBB08` |
| `AXAcquireVoice` | `0x800B8CC0` |
| `AXFreeVoice` | `0x800B8C44` |
| `__AXSetupDsp` | `0x800BA458` |

- AX DSP task at `0x802C12A0`; microcode image at `0x80225E00`.
- Task callbacks: init `0x800BA3E4`, resume `0x800BA3F0`, done `0x800BA444`, request `0x800BA454`.

### MIX mixer and reverb (CPU cost)

Measured in October 2026 with the Switch profiler (test match) and checked against the translated code, `RL8E54`.

- **The game's AX callback is empty:** `0x80027BF4` is a `blr`, registered at `0x800278EC` with `AXRegisterCallback` (`0x800BA740`). Mixing does not go through it.
- **The sound thread drives the mixing:** on every 5 ms turn, `0x8002D768` walks the 55 channels and, for each channel that starts or changes volume, calls `MIXSetFader` (`0x800BFAE8`) and `MIXUpdateSettings` (`0x800BFB24`).
  - `MIXUpdateSettings` walks **every** AX voice and calls `__MIXRmtUpdateSettings` (`0x800C1264`) for each.
  - `__MIXGetVolume` (`0x800BE098`) turns decibels ×10 into a volume with the table at `0x802290B0`.
  - The cost grows with fading channels × voices; the Wii paid the same, the recomp does not inflate it.
- **Reverb:** `0x800BC3AC` is the AXFX ReverbHi processing function. `AXFXReverbHiCallback` (`0x800BC0E8`) is a single branch to it. `__AXOutNewFrame` (`0x800BA0D4`) calls it from the audio DMA callback (`0x800BA3F0`). Each DMA block is `0x180` bytes = 96 samples = 3 ms, so it runs 333 times a second (about 5.6 per frame).
  - The game registers `0x800BC0E8` with `0x800B958C` (stores the aux bus callback and context) at `0x8002C260` and `0x8002DD54` (context `r31+0x6508`) and at `0x80069500` (context `r30+0x634`, after setting it up with `0x800BBFFC`).
  - Input: `r3` points to 3 pointers to 96-sample `int32` buffers (L, R, S), rewritten in place; `r4` is the work area. It is a leaf: it calls nothing. 112-byte stack frame (`r25`-`r31` at `+84`).
  - If `+0x10C` is nonzero, it clears bit 1 there and returns without processing.
  - Per sample and channel: `x = (float)(input + bus input)` (an `int32` sum, converted with the double `0x4330000080000000` at `r2-30248`). Then 3 early taps, an optional predelay, 3 parallel combs, 2 all-passes, a one-pole low-pass and a final all-pass of the channel's own.
  - After the 3 channels: crosstalk `L' = L + (R+S)·k` (likewise for R and S), `fctiwz(· × +0x140)` to the output and, with a bus output, `fctiwz(· × +0x144)` to the bus.
  - Constants at `r2-30268`..`r2-30256`: `0.0`, `1.0`, `0.6` (times `+0x134`) and `0.5` (times `+0x12C`, gives `k`).
  - Every index steps by 1 per sample and wraps to 0 at its length (unsigned compare).

| Offset | Reverb work area content |
|---|---|
| `+0x00` | 3 pointers: each channel's early line |
| `+0x0C` | 3 early-line indices: reads at all three, writes `x` at the third |
| `+0x18` | early-line length |
| `+0x20` | 3 early-tap coefficients |
| `+0x2C` | 3 pointers: each channel's predelay line |
| `+0x38` / `+0x3C` | predelay index / length (length 0 = no predelay) |
| `+0x44` | 9 pointers: combs, 12 bytes per channel (channel × comb) |
| `+0x68` / `+0x74` | 3 comb indices / 3 comb lengths |
| `+0x8C` | 3 comb feedback coefficients |
| `+0x98` | 6 pointers: all-passes, 8 bytes per channel (channel × stage) |
| `+0xB0` / `+0xB8` | 2 all-pass indices / 2 lengths |
| `+0xC8` / `+0xD4` / `+0xE0` | 3 pointers / 3 indices / 3 lengths of each channel's final all-pass |
| `+0xF8` | all-pass coefficient |
| `+0xFC` | 3 low-pass states |
| `+0x108` | low-pass coefficient |
| `+0x10C` | bypass word (see above) |
| `+0x12C` | crosstalk |
| `+0x134` | reverb tail gain |
| `+0x138` / `+0x13C` | bus input / output descriptor (3 pointers) or 0 |
| `+0x140` / `+0x144` | output gain / bus send gain |

- In the Switch port, `MIXUpdateSettings` with its two inner calls is a bit-identical native (`runtime/src/hle/mlb/mix_natives.cpp`, phase 32 of the Switch patch).
- In the Switch port, `0x800BC3AC` is a bit-identical native too (`runtime/src/hle/mlb/reverb_natives.cpp`). A call that would store a NaN is undone and run by the translation.

### Commentator streams

- **Table of 4 stream objects** at `0x802A1A78`. `0x80038E50` walks the 4 and calls the handler `0x80038F08` for each valid one.
- An object is valid if it has `0x5A5A5A5A` at `+0x824` and `0x8A8A8A8A` at `+0x1960`. `+0x820` is its index.
- **State at `+0x828`.** The handler jumps through the table `0x801559E0` and stores what each case returns as the next state:

| State | Target | What it does |
|---|---|---|
| 0 | `0x80038F4C` | clears the stream (frees what `+0x898`, `+0x8A0`, `+0x89C`, `+0x894` point to) |
| 1 | `0x800398BC` | load; depends on `+0x848` (DVD request) through `0x8003B398` |
| 2 | `0x80039B94` | reads the phrase header and sets up its clock; returns 3 |
| 3 | `0x8003A048` | starts playback |
| 4 | `0x8003A248` | plays: advances the clock; returns 4 or 5 |
| 5 | `0x800392E8` | end of phrase |
| 6 | `0x800392E0` | exit without changes |
| 7 | `0x800391C0` | `+0x8C0 = 5000`, goes to 8 |
| 8 | `0x800391D4` | `+0x8C0 = 5000`, goes to 3 |

- **Voices:** mono DSP-ADPCM at 22,050 Hz. They are resampled to 32 kHz with linear interpolation; the AX ratio is the frequency × 2.048 (`0xB066` for 22,050 Hz).
- There are **two stream voices** that alternate, each with its own 64 KB ring buffer, and one voice is played per phrase or name.
- **Phrase header** (`0x800`-byte block before the data):

| Offset | Contents |
|---|---|
| `+0x00` | phrase data bytes |
| `+0x04` | `(0xB4 or 0x78) << 16 \| 22050`: flags and frequency |
| `+0x10` | **duration in milliseconds** (e.g. `0x0A0F` = 2,575 ms) |
| `+0x88` | length in ADPCM nibbles |
| `+0xB0` | initial predictor scale |

- **Clock of each phrase:**
  - `0x80039B94` (state 2) copies the duration to `+0x858`; if it is 0, it computes it with `0x80038430`. It adjusts it by `+0x8F8`/`+0x8FA` (`(x + 0x100) >> 8`) and stores it in `+0x874` (total duration) and `+0x85C`. Then it sets `+0x858 = 0` and `+0x8C0 = 5000`.
  - `0x8003A248` (state 4) **adds 5 to `+0x858` on every loop**. When it reaches `+0x874 − 10`, it stops the voice with `0x8002C7CC(+0x834)` and moves to state 5.
  - `0x8003A248` also advances the buffer positions (`+0x888`, `+0x8AC`, `+0x8B8`) according to `+0x904` and `+0x8FC`.
  - `0x80038358(index)` returns the ms left in the phrase (`max(0, +0x874 − +0x858)`) in state 4, `0xFFFF` in other states and 0 if the stream does not exist.
  - After each loop in state 4, the handler calls `0x8002670C` with `+0x854`. It is an empty stub (`blr`).
- **How the game stops a phrase:** pause (ratio 0) and then release and reassign the voice. It does this 2-4 blocks (6-12 ms) after the data runs out, while the ADPCM decoder holds its last level. That is why the original DSP applies a ramp to zero (*depop*).
- **Clipping:** the commentator phrases reach ±32767 in the disc data itself: 11 of 12 phrases decoded separately clip. It is not a recompilation bug.

**Bug found and its cause (for porters):** if the 5 ms timer does not wake up 200 times per second, the phrase clock runs slow. The phrase is then stopped between 1.2 and 1.7 times late: the zero padding and the beginning of the next phrase are heard, and then it is cut off. It sounds like clicks and clipped words.

**The same with a hidden window on Windows 11** (October 19, 2026): Windows 11 stops honouring `timeBeginPeriod(1)` while the program's window is minimized or fully covered, and timers go back to 15.6 ms. Measured with a `Sleep(5)` test program: 135 wakes/s with the window visible and 64/s minimized. At that pace the 5 ms timer runs at a third and the commentary breaks for as long as it lasts (a player: about 15 seconds in the seventh inning). The runtime asks for the opt-out with `SetProcessInformation(ProcessPowerThrottling)` (`PROCESS_POWER_THROTTLING_IGNORE_TIMER_RESOLUTION` and `EXECUTION_SPEED`): 171-177/s minimized too. Patch `wiicompiled-timers-when-hidden`.

Sources: disassembly (`0x80027A54`, `0x80027BF8`, `0x80038E50`-`0x8003A41C`); `wiicompiled-periodic-sleep.patch`, `wiicompiled-audio-depop.patch`, `config/wiicompiled/rl8e54-data.csv`, `docs/en/wiicompiled-feasibility.md`.

### Voice banks and player names (callnames)

Researched on October 31, 2026 to make adding new names possible (disassembly and the disc reads of a match with `WIICOMPILED_DEBUG_DVD=1`).

**Bank table:** `0x80153950` holds 18 descriptors of `0x14` bytes, one per `voiceN.bin`. `0x80025708` registers it with `0x80032E50(table, 18)`, and `0x80032C74` opens the files.

| Descriptor field | Contents |
|---|---|
| `+0x00` | pointer to the name (`"voice0.bin"`…) |
| `+0x04` | start offset inside the file (always 0) |
| `+0x08` | file size |
| `+0x0C` | DVD `entrynum`, or -1 when missing |

- Accessors: `0x80032DDC` (name), `0x80032E00` (`+0x04`), `0x80032E28` (`+0x10`), `0x80032EDC` (`+0x0C`).

**`voiceN.bin` format** (all in `0x800`-byte sectors):

| Part | Contents |
|---|---|
| Sector 0 | header: `0x005A8AAB`, index sector, phrase count, index bytes (= phrases × 4), phrase count again, `0x80` |
| Sectors 1… | phrases: each is 1 header sector (format in [Commentator streams](#commentator-streams)) and its ADPCM data, padded to the next sector |
| Index sector | `u16 sector[phrases]` followed by `u16 duration_ms[phrases]` (the same duration as `+0x10` of the phrase header) |

- The virtual index is zero-padded to a full `0x800` sector before the original tail: the game rounds index reads to whole sectors. A new phrase header stores `+0x88 = 2 × ADPCM_bytes − 1` (end address, rather than nibble count).
- The game reads sector 0 and the index of all 18 banks at boot (seen in the disc reads); during a match it only reads each phrase's header + data.
- Empty phrases point to a 3-sample (9 ms) filler phrase. The first 3 of every bank are filler.
- Phrase header, more detail: the high byte of `+0x04` is `0xB4`, `0xC8`, `0x96` or `0xD2` depending on the bank, and the low 16 bits are the rate (22,050 Hz, or 10,000/44,100 for filler). That high byte looks like the volume, unconfirmed. `+0x8C` is the start address (2), `+0x90` the 16 DSP-ADPCM coefficients, `+0xB0` gain, `+0xB2` initial scale, then the history samples.

**Phrase id → bank and sector:**

- `0x8003B398(id)` returns the bank and `0x8003B530(id)` the local index (`id − base`). The ranges are hard-coded:

| Bank | Id base | Phrases |
|---|---|---|
| 0 | `0x4000` | 995 |
| 1 | `0x4800` | 1619 |
| 2 | `0x5000` | 2400 |
| 3 | `0x6000` | 1902 |
| 4 | `0x6800` | 2765 |
| 5 | `0x7800` | 2741 |
| 6 | `0x8800` | 6186 |
| 7 | `0xA800` | 4661 |
| 8 | `0xC800` | 874 |
| 9 | `0xD000` | 1585 |
| 10 | `0xD800` | 2431 |
| 11 | `0xE800` | 1659 |
| 12 | `0xF000` | 2593 |
| 13 | `0x10000` | 2737 |
| 14 | `0x11000` | 5175 |
| 15 | `0x13000` | 3650 |
| 16 | `0x15000` | 820 |
| 17 | `0x16000` | 3650 |

- `0x8003ACF0(id)` returns the phrase's sector: `index[local] + (k << 16)`. Each bank's sector table is at `0x8029C1A0 + bank × 12` (pointer, phrase count), and `k` comes from 32 thresholds per bank at `0x8029C2D8 + bank × 0x80` (low 24 bits), for banks over 65,536 sectors. No bank on the disc gets there.
- `0x8003A648` reads the phrase header at `sector × 0x800` and the data after it. When the bank's table is not loaded, `0x8003AEB8` reads the index sector it needs.

**Player names:**

- A player's voice is `VoiceId` (14 bits at `0x92.2` of the record, see `docs/en/roster-2008.md`). In the 2008 roster it runs from 2051 to 4789: 1004 distinct voices.
- **Local index = `VoiceId − 0x800`** in the name banks. Checked in a Yankees match: the first bank-17 phrase was index 260 (`VoiceId` 2308, Derek Jeter). No roster `VoiceId` lands on an index gap (locals `0x5F6`-`0x5F7`, `0x63E`-`0x63F`, `0x9BC`-`0x9BD`) or outside `3..0xE3C`.
- **Banks with names:** 14, 15 and 17 have one recorded name per `VoiceId` (locals `3..0xE3C`, 3636 names; 15 and 17 have exactly 3650 phrases). Bank 6 has the same layout, but all of it is 9 ms filler (no real phrase).
  - Jeter's durations: bank 14, 396 ms; bank 15, 431 ms; bank 17, 1310 ms.
  - Listened to (October 31, 2026, Jeter):

| Bank | Who | What it says |
|---|---|---|
| 14 | main commentator | the surname, normal tone ("Jeter") |
| 15 | main commentator | the surname, excited, pitch rising ("Jeter!") |
| 17 | colour commentator | the full name ("Derek Jeter") |
- Free slots: locals `0xE3D`-`0xE41` of banks 15 and 17 are inside the code's range but hold no real phrase. More than 5 new names needs wider ranges in `0x8003B398`/`0x8003B530`: no bank answers between `0x13E42` and `0x14FFF`.
- Converters accept callname keys only when the local is within the grown index of the destination bank; without an extension they retain the original result. PCM16 WAV and MP3 (dr_mp3 0.7.4, MIT-0/public domain) share mono mixing, resampling to 22,050 Hz and the early 5 s limit.
- **Implemented** (patch `wiicompiled-callnames`, `docs/en/mods.md`): mods' `VoiceId`s 7223-10239, with natives for the ranges, the four converters and the editor list readers, compared with the original (run in a PowerPC interpreter) for every input.
- **From `VoiceId` to phrase id** (found on October 31, 2026 with a guest stack trace in the `0x8003B398` native): the player's match object keeps his **key** = `0x8000 + VoiceId` at `+0xA4` (`0x8058256C`), and the commentary runs it through four converters with hard-coded ranges:

| Function | Returns | For |
|---|---|---|
| `0x80659DE8` | key + `0x8800` (bank 14, normal surname); a bank-7 id + `0x8800` (bank 15); 0 for `0x963F-0x9A31`; anything else unchanged | main commentator |
| `0x80659C98` | x + `0x2000`: key to bank-7 id (all filler), and bank-14 id to bank-15 id (excited surname); 0 out of range | main, excited |
| `0x80659F70` | key + `0xD800` (bank 17, full name); 0 out of range | colour commentator (`0x807A9390`: `0x807A9AFC` → `0x80659F70`) |
| `0x8065A14C(key, other)` | list B only: `0x80659DE8(key) + 0xE3E` (the **fourth recording**, bank 14 locals `0xE41-0x1433`; Jeter, 743 ms) or, with `other`, key + `0x1231` (bank 6, filler) | variant |

  - Accepted key ranges: `0x8803-0x8DF5`, `0x8DF8-0x8E3D`, `0x8E40-0x91BB`, `0x91BE-0x963C`, `0x963F-0x9A31`, and the same + `0x8800`. A key outside them has no name: the commentary skips it.
  - The excited form is asked as `0x80659C98(0x80659DE8(key))` (`0x806F91E8`). The commentary keeps 16-bit ids and adds `0x10000` when playing (`0x119C` → `0x1119C`).
  - So a new `VoiceId` needs natives for these four functions, not just larger banks.

**Editor name list (`env_voice_data.pack`, file 3081 of `project.bin`):**

- Read by a group of REL functions at `0x807EDF4C`-`0x807EE354`, through `0x8000BBFC(3081, 0x40000000 | offset)` (pointer inside the pack).
- Each name's **key** is `0x8000 + VoiceId` (= the bank-6 id with the same local index). The functions also accept key + `0x8800` (= the bank-14 id).
- Names are 15 u16 characters (30 bytes, `0xFFFF` terminated) in the roster's character table.

| List | Keys | Names | Entries | Contents |
|---|---|---|---|---|
| A | `+0x20` | `+0x1E0C` | 1915 (`0x77B`) | generic upper-case surnames in alphabetical order (`AARDSMA`…`ZUNIGA`); keys `0x8E40`-`0x963C` |
| B | `+0xFEB4` | `+0x10ED0` | 970 (`0x3CA`) | MLB players (`Jeter`, `K.Jimenez`…), grouped by initial; `0xFEFE` separates the letters; keys `0x8803`-`0x8DF6` |
| C | `+0x10DDC` | `+0x1807C` | 61 (`0x3D`) | legends (`VoiceId` 4466-4789) |

- `+0xFE80`: 26 `s16`, the list-B position where each letter starts (-1 = none, the X).
- `0x8065A0D4(key)` decides whether list B is searched (`0x8803`-`0x8DF5`) and `0x8065A110`, whether list C is searched first (`0x8E40`-`0x91BB`); when not found, list A is searched.
- `0x807EDF4C(key)` returns the name; `0x807EE0C8(key)`, the list (1 = B or C, 2 = A, 0 = none); `0x807EE2D0(i)`/`0x807EE310(i)`, key and name of list-A entry i; `0x807EE240`/`0x807EE288`, the same for B; `0x807EE280` returns 970; `0x807EE200(letter)`, the letter's start.
- Each list's entry count is hard-coded (`0x77B`, `0x3CA`, `0x3D`). Adding names to the list needs those functions changed.
- The same player can be in two lists: David Aardsma has `VoiceId` 2052 (list B) and there is also a generic `AARDSMA` in A (key `0x91BE`).
- **Careful:** bank 14 holds another 1523 phrases from local index `0xE41` on. A new `VoiceId` above `0x1640` cannot go at the end of bank 14 without overwriting them.

**What the editor uses** (checked on October 31, 2026 in Arrange › a team › VOICE SETUP › a player):

- **Select Type** ("Choose a voice from the players used during a game"): a grid of initials (X, with no names, is shown in another colour), then that letter's list with the **list B** names ("A", "Aardsma", "B.Abreu", "T.Abreu", "Accardo"…). Aardsma's key is `0x8804` = `0x8000` + his `VoiceId` 2052.
- **Search Type**: the name is typed with the letters A-Z, `-` and `.`, and searched in **list A** (upper case).
- Interface functions that read the lists (by what they call): list A `0x807E5494`, `0x807E5A24`, `0x807E5C18`, `0x807E65C0`, `0x807E7480`, `0x807E7614`, `0x807E772C`; list B `0x807E78B8`, `0x807E84DC`, `0x807E85F0` (count + letters), `0x807E867C`, `0x807E8EC0`, `0x807E974C`, `0x807E97F8`; name by key `0x80581A68`, `0x807E57A8`, `0x807E5890`, `0x807E60A4`, `0x807E8B38`, `0x807EB8B8`, `0x807EBCBC`, `0x807ED7D8`.
- The sizes are only hard-coded in the reader: `0x77B` in `0x807EDF4C`, `0x807EE0C8` and `0x807EE358` (returns list A's count, called from `0x807E7480`, `0x807E7614` and `0x807E772C`); `0x3CA` in `0x807EDF4C`, `0x807EE0C8` and `0x807EE280`; `0x3D` in `0x807EDF4C` and `0x807EE0C8`. Other `0x3CA`s at `0x80754C3C`/`0x80754CB8` check `+0xF4 − 1` of another object (no proven link).

**Bank indexes in memory** (read in the menu):

- `0x8029C1A0 + bank × 12` = {pointer to the index, phrase count, index sector}. The indexes live in the MEM2 heap, back to back (bank 0 at `0x97D84500` … bank 17 at `0x97DB5500`), each the index bytes rounded to `0x1000`. The MEM2 heap has about 125 MB (patch `wiicompiled-mlb-mem2-heap`), so a larger index fits.
- `0x8029C2D8 + bank × 0x80`: the first word is `0x80000000` and the next 31 are `0xFFFFFFFF`, with no thresholds: with sectors below `0x10000`, `k` = 0.

Sources: disassembly (`0x80025708`, `0x80032C74`-`0x80032F28`, `0x80659C98`-`0x8065A1C0`, `0x807A9390`, `0x8065A0D4`, `0x807EDF4C`-`0x807EE354`, `0x8003A648`, `0x8003ACF0`, `0x8003AEB8`, `0x8003B220`, `0x8003B398`, `0x8003B530`); `voiceN.bin` reads of a test match; `game_data.pack` roster.

## 5. Disc and `project.bin`

- **Disc:** `RL8E54`, internal title `MLB Power Pros`. The FST has 28 files, with no `.map`, `.sym` or `.elf`. The main ones:
  - `sys/main.dol`, `files/ovl_main.rel`
  - `files/project.bin` (406,388,736 bytes)
  - `files/sound/*`
  - `files/movie/*.thp` (3 videos)
  - `opening.bnr`

**`project.bin`** (all big-endian; verified over its 2,424 entries):

| Offset | Contents |
|---|---|
| `0x00` | version = 2 |
| `0x04` | sector size = `0x800` |
| `0x0C` | hash table slots = `0x1211` |
| `0x10` | hash table, at `0x40` |
| `0x14` | record table, at `0x6000` |
| `0x28` | order table, at `0x26000` |
| `0x2C` | name table, at `0x2B000` |
| `0x34` | data start, at `0x3D800` (the file ends exactly at `0x18390000`) |

- **Records** of `0x1C` bytes: 0, name offset, size in sectors, alignment (`0x800`), 0, 0, size in bytes.
- **Order table:** it is split into **buckets**. The game code confirms it: mount `0x80059E7C`, index `0x8005A334`, lookup `0x800599E4`.
  - The bucket positions inside the order table are in the table at `[0x18]` (`0x5800`); their count, at `[0x20]` (2).
  - Each bucket is: u32 entry count, u32 0 and the pairs (file number, start sector relative to `0x3D800`), sorted by sector.
  - The disc has an empty bucket at `+0` and another at `+8` with the 2,423 files.
  - `tools/projectbin.py` reads that bucket's header, (2423, 0), as an unnamed first pair. It is harmless for listing, extracting and rebuilding.
  - **Adding files requires raising the counter of the last bucket.** Without that, the game does not find the new file and reads from sector 0 (verified).
- **File number table** (`0x800`, [`0x0C`] = 4,625 slots):
  - Slot i holds the position of record i − 1 in the record table.
  - The game indexes it with number + 1, so file number n is record n.
  - The game requests files by number, never by name: there are no file names in the executable.
- **Names:** NUL-terminated paths starting with `/`.
- **Types:**
  - `.pack`: 2,356 start with `PACKWII ` and 2 with `PACKPS2` (`team_logo.pack`, little-endian). Format below.
  - `.dat`: 60 `PCD`, 2 `TCD` and 1 `SID`, little-endian: comments for the player and team cards, and for the shop. They start with the tag and a NUL, a `float` 1.0, the number of texts and their positions. The text is in u16 with its own character table, not decoded yet.
  - `.arc`: 2 Nintendo U8 files (`RFLRes01`, `SpeakerSe`).
- **Mounting:** `0x800431E8` mounts `/PROJECT.BIN` (string at `0x80155DD0`) by calling `0x80059E7C`.
- **DVD resource manager:** `0x80042C28` only processes its queue when `DVDGetDriveStatus` says the drive is idle. At boot, the game issues `DVDInquiryAsync` and then polls the status.
- **Known entries:**
  - `/game_data.pack` (roster, [section 7](#7-roster-game_datapack-and-player-format))
  - `/ClaimTheTitle.pack`, `team_logo.pack`
  - `env_title_logo`, `env_mainmenu`, `env_teamnameNN`
  - `PWM_mdl_uniform_MLB_<team>_<n>.pack`: uniforms. Swapping CHC's for NYY's puts the "NY" cap on the Cubs.
- **For mods:** a rebuilt `project.bin` only changes the record sizes (`+0x08` sectors, `+0x18` bytes) and the start sectors. The header, the hash table and the names do not change (`tools/projectbin.py`).

### `PACKWII` format

Big-endian, an object graph with pointers. Verified over the 2,356 entries.

- **Header:** `"PACKWII "`, u32 0, u32 entry count (`+0x0C`), pointer to the table (`+0x10`), u32 `0x20` (header size).
- **Pointer:** `0x40000000 | position in the file` (base 0).
- **Table:** 12-byte entries {u32 0, u32 id, pointer}. Only 19 packs have it; the rest reach their objects from a root structure at `+0x20`.
- **Tags at `+0x20`:**
  - `1MPP`: pitcher motions (263 packs).
  - `1MBP`: batter motions (249).
  - `PJ7M`: models (8).
  - Others: `1HMP`, `1UAP`, `1LMP`, `pM_U`.
  - 1,822 have no tag: `env_*` interfaces (`pM2`), models, stadiums, seasons.
- **`SURF`:** 2D layer of the interfaces. Size `0x2C`, name, scale 100/100 and pointers.

**Textures** (checked by decoding them; `tools/packwii.py`):

| Type | Header |
|---|---|
| Model | u16 **height**, u16 **width**, u8 type (`0x80` RGBA8, `0x81` RGB5A3, `0x82` C8, `0x84` C4), `+0x08` pointer to the pixels, four words `0x82000000`. In C4/C8 the palette header is at `+0x24`. |
| Interface | u16 **height**, u16 **width**, u32 GX format, `+0x08` pixels, `+0x14` 1, `+0x18` 1, `+0x24` u16 palette entries, `+0x28` u32 palette format (2 = RGB5A3), `+0x2C` pointer to the palette (0 if it is elsewhere). |
| Palette | u16 entries (16 or 256), u16 0, u8 `0x81`, u8 0, u16 `0x6000`, `+0x08` pointer to the RGB5A3 colors. |

- **Texture sets:** {u32 n, → n textures, u32 m, → m palettes}. There is one palette for all or one per texture.
- **Pixels:** in GX block order (C4 8×8, C8 8×4, RGB5A3 and RGBA8 4×4; RGBA8 stores AR and GB in two 32-byte halves per block).
- **Coverage:** 11,292 textures in 1,637 packs; 10,769 of the 11,200 with a palette end up paired.
  - By pointer: interface header, texture sets, model with palette at `+0x24`.
  - By position: the palette colors come right after the pixels. The palette header right before a texture belongs to the previous texture, not to it.
  - The rest get the palette from another pack.
- **Checked against the game** (October 14, 2026, runtime texture dump up to the main menu):
  - The XXH64 hash of the pixels computed from the pack matches the game's: the game uses the pack bytes as they are. With the orientation fixed (below), Texture Studio computes the exact name of 37 of the 39 dumps that come from packs.
  - Of 38 pack textures seen with a palette, 36 have the same palette as the one paired here. The other two: a loose palette in `env_common.pack` with no known pointer, and `env_mainmenu.pack` `0x163A0`, which the game draws with a palette different from the one its header points to (palette change at runtime).
  - The rest of the dump does not come from packs: THP video frames (I8 at 512×448 and 256×224) and a few non-power-of-two textures (text generated at runtime, to be confirmed).
- **Main menu label atlas:** `env_mainmenu.pack` `0x2A920` (512×512, C8) has the 12 labels in their colors; the top half is the normal one and the bottom half the selected one. A box painted over "Exhibition" shows up in the game.
- **On import**, `packwii.py` keeps the palette of the position-paired textures fixed and preserves the exact index of the unedited pixels, because the game may draw a texture with another palette.
- **Height before width** (October 14, 2026): the texture headers store the height first and then the width.
  - The 19 non-square menu dumps have their dimensions the other way round from how they were read (for example `env_mainmenu.pack` `0x12140`: the game uses it as 256×64).
  - Also measured by image smoothness on 1,600 non-square textures from packs: 1,585 look right when read as height and width, model ones included.
  - It was the cause of the "striped" textures in `env_mainmenu.pack` (`0x12140`, `0x9B6E0`, `0xBB940`): they now decode correctly (`0x9B6E0` is the Wii Remote menu art).

**DVD functions:**

| Function | Address |
|---|---|
| `DVDInit` | `0x800A9F7C` |
| `DVDOpen` | `0x800A9764` |
| `DVDClose` | `0x800A9A10` |
| `DVDReadPrio` | `0x800A9CDC` |
| `DVDLowInquiry` | `0x800B0F40` |
| `DVDLowRead` | `0x800B1840` |
| `DVDLowSeek` | `0x800B19F0` |

- Retail drive reply the game expects: `+0` = `0x00000002`, `+4` = `0x20060526`, `+8` = `0x41000000`.

Sources: `docs/en/phase0-report.md`, `docs/en/mods.md`, `tools/projectbin.py`, `tools/packwii.py`, `wiicompiled-dvd-low-completion.patch`.

## 6. Stadiums: `PJ7M` models and `tbl` table

Each stadium is two `project.bin` entries:
- `stadium_<code>.pack`: the graphics. Between 50 and 100 `PJ7M` models and their textures, about 1.1 MB.
- `stadium_<code>tbl.pack`: the placement of each model and the collision mesh.

The codes are the team ones (`col` = Coors Field, `nyy` = Yankee Stadium…), plus `org01`–`org06`, `ml01`, `bullpen`, `bullpen2` and `season`. There are also `stadium_sky_*` (skies, no table), `stadium_common`, `stadium_hanabi` and `stadium_debug`.

Verified (October 14, 2026):
- `tools/stadium_re.py check` walks the 47 stadium packs and they meet the invariants below.
- Four changes in a copy of Coors Field, loaded as a mod in a match, show up in the game (see "Verified in-game").

### `PJ7M` model

Big-endian, pointers `0x40000000 | position`.

| Structure | Contents |
|---|---|
| Header (`0x28`) | `'PJ7M'`, u32 `0x28`, → name (placed right before it), → root, 0, 0, u32 textures, u32 positions (sum over all meshes), u32 triangles, 0 |
| Root | u32 9, → scene, → texture table, → palette table, zeros, `+0x40` → `"_Wmodel_<name>"` |
| Scene | {1, → node}, {1, → ?}, {n, → texmaps}, {n, → materials}, u32 `0x37` |
| Node (`0x0C`) | u16 mesh count, u16 0, → mesh list, → Maya node name (`pPlane650`…) |
| Mesh list | 8-byte entries: u16 material, u16 1, → mesh |
| Mesh (`0x1C`) | u32 0, u32 display list size, → display list, → POS, → NRM, → CLR0, → TEX0 |
| Material (`0x34`) | u16 3, u16 first texmap (`0xFFFF` without texture), 3 RGBA8 colors, `+0x1C` 8 u16 texmap slots (`0xFFFF` = free; one is always used) |
| Texmap (`0x4C`) | u16 texture index, `+0x0C` u16 width − 1 and height − 1, `+0x1C` u16 and `+0x1E` u16 how many times the texture repeats in U and V; bytes `+2..+0x0C` are the same in the 11,281 of all stadiums |
| Texture and palette tables | 8-byte entries {→ header, 0}, in parallel. The headers are the model texture ones from the texture table above. Without a palette, the pointer is 0. |

- **Vertices:** not quantized.
  - POS and NRM in f32 xyz, CLR0 in RGBA8, TEX0 in f32 uv.
  - UVs go up to 32: textures repeat.
  - **Texmap repeats** (`+0x1C` U, `+0x1E` V): in the meshes of the 43 stadium packs, always `≥` the largest `|u|` and `|v|` of the meshes using it (usually rounded up; up to 280). With 1 the game does not repeat the texture in that direction and stretches the edge: flat colour with 1/1, stripes with 1 in one direction only. Seen on 18 October 2026 in the viewer with the Polo Grounds on AT&T Park (SketchUp UVs up to ±1,600, templates 1/1 and 1/2): grey stands and striped towers; with the fields set right, the same as in Blender.
  - Each array is as long as the highest index in its display list asks for; there is no size field.
  - A few normals are (0, 0, 0).
- **Display lists:**
  - Aligned to 32 bytes and padded with NOP.
  - They only use `0x98` (strip, 182,126) and `0x90` (triangles, 3,647), always with VAT 0.
  - Each vertex takes 9 bytes: u8 matrix index (`PNMTXIDX`: 0, or 3/6/9/12 only in skies and `common`) and u16 for POS, NRM, CLR0 and TEX0.
- **Header triangle count:** counts n − 2 per strip, degenerate ones included (450 of 450 models checked).
- **Triangle winding:** clockwise seen from the front (as in GX). The geometric normal is opposite to the stored one in 11,093 of the 11,109 triangles of Coors Field.
- **Units:** decimeters. Y up, home plate at the origin, −Z toward center field and +X toward right field.
  - The pitcher's rubber is 6 long (61 cm) and is at z ≈ −190.
- **The field is fixed; the stadium adapts to it** (October 14, 2026):
  - in the collision of every stadium except Toronto, the mound (surface 8) has its center 18.51 m from home plate and a 5.64 m diameter;
  - the stadium has no data with the position of the bases, the batter's box or the fielders: its graphics only draw them;
  - that is why a custom model has to be placed in that frame (home plate at the origin, bases 90 feet apart), so that what is drawn matches where the game puts the players;
  - unchecked: where the fielders get the distance to the fences from, whether from the collision or from the base stadium's data.
  - The left field fence is at about 1,085 (108 m).
- **Textures:** C4, C8, RGB5A3 and RGBA8.
  - They are shared between models of the same pack; Coors Field has 115.
  - The `*_ALP_*` pieces carry textures with alpha: patches on the grass, dirt and lights.
- **No transform in the model:** almost everything is in world coordinates. Repeated pieces (flags, fountains) are in local coordinates and are placed with the table.
- **Piece names:** `DP_ground`, `DP_MIP_turf`, `DP_stand_L1`…`R3`, `DP_fence_L/R`, `DP_score`, `DP_auroravision`, `DP_Audience*`, `DP_FLG_flagNN`, `DP_*_lumine_*`, `DP_EVC_NOUPCAM_outside_*`…

### `tbl` table

- **Root:** it is the last object in the file: u32 model count and 11 pointers. It is found by searching from the end for the count followed by the pointer to `0x20`.
- **Root pointers, in order:**
  1. placements;
  2. tree A: plane nodes that partition the placements (see "Trees A and B");
  3. u16 lists of tree A (placement indices);
  4. tree B: plane nodes that partition the collision triangles;
  5. u16 lists of tree B (triangle indices);
  6. collision vertices;
  7. collision header;
  8. position-plus-direction records (`0x18` bytes, unidentified; they come right after the collision vertices);
  9. two {→, 7} pairs, unidentified;
  10. texture list of the graphics pack;
  11. unidentified.
- **Placement** (`0x54` bytes, one per model): → `PJ7M` header in the graphics pack, xyz translation, xyz rotation in radians, xyz scale, box (min. and max.), sphere (center and radius), u32 flags.
  - Only 12 of the 2,925 placements across all stadiums rotate in X or Z. The axis order is not checked; the importer uses XYZ.
- **Collision:** u16 triangle count, u16 vertex count, u32 0; then triangles of four u16 (a, b, c, surface) and f32 xyz vertices.
  - Coors Field has 2,922 triangles and 2,133 vertices.
  - **Orientation:** the normal (b − a) × (c − a) points to the side the ball hits. All floors (5, 6, 8) face up and almost all walls (0, 1, 2, 9, 15) face home plate. In the stands (11) there are both orientations.

### Trees A and B

October 14, 2026; `tools/stadium_re.py check` checks them in the 47 packs.
- **`0x1C`-byte node**, in preorder and with node 0 as the root:

| Offset | Contents |
|---|---|
| `+0x00` | plane: nx, ny, nz, d (f32) |
| `+0x10` / `+0x12` | u16 child of side H / side L (0 = the side is a leaf) |
| `+0x14` / `+0x16` | u16 start of the list of side H / L |
| `+0x18` / `+0x19` | u8 entry count of the list of side H / L |
| `+0x1A` | u16 0 |

- **Side H:** what reaches n·p + d < 0. **Side L:** what reaches n·p + d > 0. Whatever crosses the plane is in both.
  - In the 47 packs, every triangle (by its vertices) and every placement (by its box and its sphere) is on the correct side of all the planes above it.
  - From the root, every triangle and every placement can be reached.
- **Tree A:** partitions the placements by their box. In AT&T Park, Coors Field and Yankee Stadium it uses diagonal planes; in all packs it has at most 32 per leaf. The game uses it to **cull by camera**: see «Writing packs from scratch».
- **Tree B:** partitions the collision triangles. It uses axis-aligned planes, depth ≤ 13, leaves of 11 to 15 triangles on average and at most 111.
- **Traversal:** `0x80C860E4` and `0x80C862EC` are recursive (index × 28). They call `0x80CCB438` with the plane to decide which sides they visit. At each leaf they set `flags[index]` to 1 in an array of one byte per element: there is no fixed-size buffer.
  - **They read the leaf count as signed** (`lbz` + `extsb`): a leaf with more than 127 entries is not traversed.

### Writing the collision

October 14, 2026, `tools/blender/powerpros_stadium/tbl_write.py`.
- **Where the data goes:** the collision, the vertices and the two new trees go after the root, and their fields are repointed. The root does not move: the game's stadium table points to it, and the runtime still finds it when searching from the end.
- **Building the trees:** axis-aligned planes and, at each node, the cut that splits best without duplicating much; leaves of at most 127.
  - With the Coors Field triangles this gives a tree of 240 nodes and 6,450 entries; the game's has 1,086 nodes and 13,047 entries.
- The Blender exporter rebuilds tree A when a piece changes its box, and writes the collision when its mesh is edited.
- **Checked outside the game:** round trip in Blender (`tools/blender/test_export.py`) and the same checks as the game packs.
- **Verified in-game** (October 14, 2026): new stadium "Polo Grounds", made from a SketchUp model converted with the add-on, based on AT&T Park, 7.8 MB of graphics and generated collision of 7,116 triangles.
  - The benchmark match loads and plays at 60 FPS.
  - The model's home plate, batter's box, bases and mound match the players.
  - A ground ball rolls across the new field normally, and no faces are missing nor are back faces visible.
  - Checked by the user (October 15): batted balls hit the fences and home runs are scored. But the generated collision did not follow the visible model everywhere: in some spots the ball should have landed in the stands that are drawn there and instead bounced off a wall that is not visible. What the player sees is not always what the game collides with; the collision generator needs work.
  - There are 3 degenerate or duplicate triangles.
- **Surface IDs** (by geometry in Coors Field and Yankee Stadium; their effect in the game is unchecked):

| ID | Geometry | Probably |
|---|---|---|
| 0, 1, 2 | 70 m vertical walls around the field | invisible boundaries |
| 5 | floor at height 0, from home plate to the back | grass |
| 6, 7 | floor at height 0 | dirt and warning track |
| 8 | 25 m² at 16–21 m from home plate, barely raised | mound |
| 9 | low walls (up to 4 m) | fences and field walls |
| 11 | the most numerous, 40 to 170 m from home plate, up to 34 m high | stands |
| 13 | raised horizontal surfaces | stands and roofs |
| 14 | vertical at about 108 m, up to 25 m high | foul poles |
| 15 | wall at 15–16 m (Coors) or 25 m (Yankee) from home plate | backstop |
| 17, 18 | few faces | unidentified (18 in Coors: plane at 138 m, the fountain?) |

**Verified in-game** (October 14, 2026): a modified copy of `stadium_col.pack` and `stadium_coltbl.pack` in a mod's `project/`, in a benchmark match at Coors Field.
- Raising the positions of `DP_stand_C` by 15 m raises the center stands.
- Making the vertex color of `DP_ground` blue turns the infield dirt blue.
- Changing the second color of the `DP_MIP_turf` material to red changes nothing: the stadium is drawn without material lighting.
- Changing the translation of the `DP_FLG_*` placements puts the flags in a row on the center field grass. The game uses the table, even though the placement's box and sphere stay in the old place.
- Flags (`0x500`) are cloth the game animates from the placement, not from the piece's mesh: with the piece emptied they keep waving in place. They are drawn without depth test: moved 100 m under the field they showed through the ground. With the placement scale at `1e-4` they disappear (18 October 2026).
- **Per-stadium menu pack:** `env_stadium_menuNN.pack`, NN being the stadium number (`kStadiumCodes` order, Coors Field = 27). Two C8 textures with their own 256-colour palette: the photo (512 × 256, pixels at `0x60`) and "Home of…" (512 × 64). A pack of the same size with both textures re-encoded works as a new stadium's menu.

### Writing stadiums

Verified in Coors Field matches, October 14, 2026.
- **New data at the end of the pack:** it accepts it, with new pointers (`0x40000000 | position`). A mesh repointed to a new display list of separate triangles (`0x90`) instead of strips, and to new arrays, draws fine. There is no relocation table to update.
- **Size:** a 9.5 MB and a 21 MB `stadium_col.pack` load and the match plays. A 31.5 MB or a 43 MB one gets stuck on "Preparando partido" (Preparing match): it does not fit in the MEM2 heap (section 1). With the enlarged heap (patch `wiicompiled-mlb-mem2-heap`), a 32 MB and an 80 MB one load and the match plays; at 96 MB the pack is read but the match does not start.
- **Texture and palette tables:** they end with an 8-byte zero entry, in the 82 models of Coors Field. The game walks them up to that entry: when copying them elsewhere without it, the model's palette textures come out white. Enlarging the texmap array or the material array (which use their count from the scene) works. **Texmaps per piece limit:** no piece of the 47 packs goes over 30. Each material holds at `+0` (s16) an index that `0x800613BC` passes to `0x800537B4`, which uses it in a table of `0x78`-byte slots; with 82 texmaps in one piece (a converted downloaded model, 18 October 2026) the indices ran past it: `GXLoadTexObj: invalid tex map id`, corrupt TLUT objects, fences not drawn and out-of-memory reads from `0x8069CF38` until the game closed. Spread over pieces of at most 30, the match runs fine. The table's exact capacity is not measured.
- **`tbl` texture list:** entries {→ texture, → palette, u32, u32}. The two u32 (`0xAC800`, `0xB2540`…) look like TMEM addresses: preloaded textures. Unchecked.

### Bringing in an external model

Polo Grounds from SketchUp, October 14 and 15, 2026; benchmark matches.
- **Sizes of the game's stadiums**, in the 47 packs:
  - at most 24,768 bytes of display list, 573 vertices per draw call, 1,303 positions per mesh and 29 meshes per model;
  - textures from 32 to 256 pixels, almost all single-level (`MIP` pieces, such as the turf, also use smaller levels: see «Field inventory…»): 8,135 CI4, 3,130 CI8, 77 RGBA8 and 33 RGB5A3 (`tools/stadium_re.py stats`). The recomp builds mipmaps for them on load (patch `wiicompiled-auto-mipmaps`).
  The exporter splits meshes at 600 triangles, 1,300 positions and 570 vertices per call, and reduces new textures to 256 pixels. Without splitting, what was missing on screen was later explained by the coplanar surfaces, not by the size: the splitting is a precaution.
- **Depth:** parallel surfaces 0–2 cm apart (windows on a wall, a seat texture on the stands, the two faces of a wall) flicker or hide each other at 100–150 m; in Blender they look fine. Separating them or leaving a single face fixes it. The recomp draws with `Depth32Float` reversed-Z depth (aurora, `UseReversedZ`), far more precise than the Wii's 24-bit one: faces at 0 cm will always flicker, but at 2 cm they should not. Not checked with an isolated test.
- **Back faces:** the model, with both faces of each wall in the same place, showed the back one covering the good one. With a single face facing the field it looks fine. It is not checked whether the game culls back faces in stadiums.
- **Large textures** (512 px or more) look noisy at 100 m: almost no stadium texture carries mipmaps (only those of `MIP` pieces).
- **`0x80047874`** does not draw models. It sets `GXSetZMode(1, GX_ALWAYS, …)`, changes the color and alpha writes and draws a square: it is a screen clear.
- **Stadium crowd:**
  - `DP_AudienceF_*` are almost horizontal faces over the stands (normal z ≈ 0.95), with 128 × 64 textures that repeat every 6 m of width and 4 m of height;
  - `DP_AudienceS_*` are vertical billboards that repeat every 6 × 3 m;
  - the stands use a 128 × 128 seat texture every 25 m.
  - New faces in those pieces, with their materials, show in Blender, but they did not appear in the test match. Unresolved.
- **A texture with a palette from another piece:** reusing it in a different piece (enlarged texture and palette tables) drew it black. Converted to RGB5A3 it shows.
- **Piece order:** rebuilding tree A as a single leaf in table order changed nothing visible.

### Field inventory for writing packs from scratch

18 October 2026; a survey of the 43 graphics packs and 40 tables, field by field in 2- or 4-byte steps.
- **`PJ7M` model:** everything that varies is a pointer, count or size, worked out when writing, except:
  - the scene's second list `{1, → ?}`: it points to a pointer to the word `0x01000000`, the same in the 2,925 stadium models that have a table (what was read after it was zero padding and the start of a display list). Only one `stadium_common` model has another word and fields at `+0x10..+0x3C` of the root;
  - the material: `+0x00` is 3 (11,239) or 4 (6); the three RGBA8 colours at `+0x04` are almost always `000000FF`, `CCCCCCFF`/`FFFFFFFF` and `000000FF` (no visible effect seen); `+0x32` is 1 (7,567) or 0 (3,678), not decoded;
  - the texmap: besides index, size and repeats, all constant;
  - the texture header: `+0x06` is `0x2000` for C4, `0x0000` for C8/RGBA8 and `0x6000` for RGB5A3;
  - the video board (`DP_auroravision`) uses an 8 × 8 RGB5A3 texture with a «placeholder» palette header: 0xFFFF entries, format `0x4000` and no colours (pointer 0); it looks like where the game puts the board's picture;
  - unused textures: several packs carry texture headers (with their palette at `+0x24`) that nothing points at, neither the models nor the table;
  - after the pixels of some textures come their **mipmaps**: for Arizona's 32 × 64 C4 texture, the 16 × 32 and 8 × 16 levels. The model's texture table says which level each entry uses: the second u32 of each entry {→ header, level} is 0, 1 or 2 (176 entries are not 0). `MIP` pieces repeat the same texture at levels 2, 1 and 0 (`DP_ALP_MIP_line` in Arizona);
  - the texmap has its own size (`+0x0C`): in 129 texmaps it is not its texture's. In crowd pieces, an 8 × 8 texture is declared 128 × 64: it looks like the game swaps it at run time for the crowd's frames.
- **The game's code does not look pieces up by name:** neither `main.dol` nor `ovl_main.rel` contains `DP_`, `Audience`, `FLG` or `auroravision`. Each piece's role comes from the **placement flags**.
- **Placement flags by piece** (from the names of the models carrying them; hypotheses to check in the game):
  - **byte `0x0000FF00`, piece type:** `0x01` scoreboard, `0x02` video board (`auroravision`), `0x04` mound and lines (`BCL`), `0x05` flags (no depth test), `0x06` shadows, `0x08` lights (`lumine`), `0x09` lit floodlights, `0x0A` floodlight parasols, `0x11` fences, `0x12` backstop net, `0x15` crowd C, `0x16` crowd F (lying), `0x17` crowd S (upright), `0x18` fountains, `0x19` `MIP` turf, `0x1A` turf with alpha; `0x00` stands and the rest;
  - **byte `0x00FF0000`, how it is drawn:** `0x06` alpha (`ALP`), `0x0A`/`0x0F` additive (`ADD`), `0x81`/`0x87`/`0x90`/`0x93` ground, `0x20` `LOF`;
  - **high bits:** `0x40000000` upper decks behind home (`2F`), `0x20000000` `EVC`, `0x80000000` `NOUPCAM`; `0x04000000`/`0x08000000` go with ground and turf.
- **Undecoded table blocks** (Coors Field):
  - `unk_20`: `0x20`-byte groups {→ point list, u32 n, box min xyz, max xyz} closed by a zero group; each point is `0x18` bytes {position xyz, rotation xyz}. Coors Field has 4 groups (32, 50, 50 and 25 points) about 50 m up and Yankee Stadium 2 (150 and 144); Arizona, `bullpen`, `bullpen2` and `season`, none. From the counts and the rotation, it looks like crowd placed in 3D;
  - `unk_24`: two pairs {→ list, u32 n} of `0x1C`-byte records {position xyz, scale xyz = 1, angle}; in Coors, 7 per list, 24 m to each side of home and 0.64 m below ground: they look like the dugout seats. `bullpen`, `bullpen2` and `season` have a single pair {0, 0} with the root right after it;
  - `textures` (pointer 10): `0x10`-byte entries {→ texture header, → palette, u32, u32}, the two u32 being TMEM addresses (preloaded textures);
  - `unk_2c`: {u32 n, n × u32 order} (always 8 and 0 to 7) followed by the texture list, which ends with an entry {0, 0, u32, 0}; that u32 goes from `0x692800` to `0x703280` depending on the stadium (not decoded). In `bullpen`, some entries point at no texture.

### Writing packs from scratch

18 October 2026; `tools/blender/powerpros_stadium/stadium_model.py`, `stadium_read.py` and `stadium_write.py`.
- **Description:** a stadium as data (textures, palettes, models, placements, collision, tree A and the table blocks), with indices instead of offsets. The reader takes it from the game's two packs; the writer writes both packs from empty buffers, reading no pack.
- **Checked outside the game** (`tools/test_stadium_writer.py`, 45 s):
  - the reader covers every non-zero byte of the 40 stadiums with a table;
  - every structure written is byte for byte the game's, with its pointers zeroed (except tree B, which is rebuilt);
  - read, write and read again gives the same for the 40, and what is written passes `stadium_re.py check`;
  - a description turned into lists, numbers and hex text writes the same bytes: the writer uses nothing else.
- **Checked in the game:**
  - an **invented minimal stadium** (`tools/stadium_minimal.py`: checkered ground, fence, stands and collision, reading nothing from the game, with the table blocks empty) shows in the viewer after 7.6 s and a 2-minute match plays in it, at 60 FPS with no out-of-memory accesses;
  - **Coors Field, AT&T Park and Yankee Stadium rebuilt** (`tools/stadium_rebuild.py`, as new stadiums) look in the viewer the same as their originals, loaded the same way, from the batter's view and two free cameras: mean pixel difference 0 to 0.003 out of 255. A 2-minute match with each, with no out-of-memory accesses.
- **Tree A culls by camera:** rebuilt as a single leaf (as the add-on's exporter does), Coors Field seen from outside drew the stands behind home and other pieces the original does not draw from there; from the batter's view nothing changed. The game walks that tree with the camera position and drops the placements on the sides it does not visit (`0x80CCB438` decides the sides). That is why the description keeps the game's tree A.
- **Pending** (phase 2): what each placement flag does, the `unk_20` and `unk_24` blocks, the preloaded textures, the material fields and how to build a tree A of our own that culls well.

### What the fields do, tested in the viewer

Phase 2, 18 October 2026. Method: Coors Field rebuilt with the writer, with a single value changed, compared in the viewer with the unchanged rebuild from the same cameras (the agent's `exp.py`, captures at 17 and 19 s to see what animates).
- **Placement flags, byte `+0x52` (piece type).** The code reads it in `0x80C600C8`, which treats 17 (fences) and 18 (the backstop net) apart. Removing the type (to 0):
  - `0x16` and `0x17` (lying and upright crowd): the crowd **stops animating** (the difference between two captures drops from 1.44 to 0.25 on a 0-255 scale) and is still drawn;
  - `0x01` (scoreboard): what the game draws on it live disappears (the score rows come out as black blocks);
  - `0x02` (video board): the board comes out black: the game paints its picture into the «placeholder» texture;
  - `0x05` (flags): the flags are drawn as normal, still pieces. With their type the stadium does not draw them; a flag system of their own does, which hangs from the match's state tree: **in the viewer, with the match frozen, they do not show** (those of a stadium written from scratch do show in the viewer: see «Stadium from scratch in the game»);
  - `0x11` (fences): no visible change: their effect is on play, not on drawing.
- **Placement flags, byte `+0x51` (draw group).** `0x80C600C8` looks it up in a list of groups of the scene object (`+1528`, entries with their number at `+4`). Changing it:
  - `0x06` (`ALP` pieces) to 0: the field's stains and lines go from soft transparency to hard-edged cut-outs: `0x06` is the alpha-blended group;
  - the ground's `0x81` to 0: the grass shows through the infield dirt: `0x81` is the background layer, drawn before the rest. Within it depth does not count, order does: in the Polo Grounds from scratch, the infield dirt at height 0 did not show because the grass plane 4 cm below was drawn after it; drawing the layers from the bottom up shows it (October 19, 2026);
  - `0x06` on a stand: the ads on its fence turn semi-transparent: the group affects the whole piece.
- **High bits:** without `0x80000000` (`NOUPCAM`), from a high camera outside the stadium the surrounding buildings and trees the original hides show up: it hides the piece when the camera is up. It also hides it from the batter's view (checked in phase 3, in the viewer and in a match). Removing `0x40000000` or `0x20000000` changed nothing from the views tested (batter, aerial, stands); they depend on other match cameras.
- **`unk_20`:** emptying it changes nothing by day. Its points lie inside the boxes of the `lumine` pieces, 46-57 m up and turned towards the field, one group per tower (Coors: 32, 50, 50 and 25): almost certainly the floodlights, one by one, for night games. Not checked in a night game.

### Stadium from scratch in the game

Phase 3, October 19, 2026; `tools/blender/powerpros_stadium/scratch.py`. A test collection with one object per role, written with no base stadium and opened in the viewer and in a match:
- **Flags (type `0x05`):** every flag in the game is the same 10-vertex plane (5 columns × 2 rows, pole at x = 0, cloth towards +x, 32.64 × 23.78 units before scaling), one piece per flag, with rotation 0: the flag system turns it with the wind. The four test flags joined in one 16-vertex piece made the system write out of memory (6 accesses per piece; `lr` `0x8005D5A0`, `0x8005BA60`, `0x8005D364`) and the stadium never got ready. One piece per flag loads fine, with the game's plane or a 4-vertex rectangle; with the plane the cloth folds.
- **Crowd (types `0x16`/`0x17`):** the game animates it through the **preloaded textures**. The preload list (`textures` and `unk_2c` of the table) always has 8 entries with a fixed role, in the 37 stadiums with a preload: 0 to 2 scoreboard (C4), 3 video board (the 8 × 8 RGB5A3 «slot»), 4 and 5 upright crowd, 6 and 7 lying crowd (C8 of 128 × 64, or 8 × 8 in two stadiums, always declared 128 × 64 in the texmap). Crowd pieces that use those textures show the game's people, changing pose every few seconds, whatever the texture's image (with our own textures in those entries the same people show). Without the preload, Coors Field's crowd stops animating; a crowd piece with a texture that is not preloaded is drawn still with its image.
- **`0x80C5DA4C`:** walks the placements and, by type (`0x13`/`0x17`, `0x14`/`0x16`, `0x15`), writes three different values to a per-piece visibility table (scene `+1720`); the piece with `0x40000000` uses another (scene `+1973`). It looks like the crowd amount by attendance.
- **Lights (type `0x08`, `lumine`):** with `0x000A0800` (as the game's `ADD_lumine` pieces) a test glow is not drawn by day; with `0x000A0000` it is drawn adding light (247 over a sky of 98). Type `0x08` is what lights up at night; not checked at night.
- **`NOUPCAM`:** a test building with `0x80000000` does not show even from the batter's view, in the viewer and in the match; without the bit, it does.
- **Unexplained:** with a free viewer camera right in front of the test building, 150 m from home plate, it is not drawn even without `NOUPCAM`; moved 150 m towards the field, it is.

### Game stadium list

October 14, 2026, from the REL data; for adding stadiums.
- **File numbers:** the game does not store file names. It requests `project.bin` entries by record number: Coors Field = 75, its table = 76. There are 4,681 records, of which 2,424 have a name: 2,256 remain free for new files.
- **Stadium table:** `ovl_main.rel` `+0x92A450` (in memory `0x80E9F9D0`, section 5). It has 40 entries of 12 bytes: {u32 graphics pack number, u32 `tbl` number, pointer to the `tbl` root (`0x40000000 | position`)}.
  - The game does not search for the `tbl` root: it reads it from here. A rebuilt `tbl` must leave it in the same place or update this table.
  - **Order:** that of the MLB teams by division: BAL, BOS, NYY, TB, TOR, CWS, CLE, DET, KC, MIN, LAA, OAK, SEA, TEX, ATL, FLA, NYM, PHI, WSH, CHC, CIN, HOU, MIL, PIT, STL, ARI, COL, LAD, SD, SF. Then come `org01`–`org06`, `ml01`, `bullpen`, `bullpen2` and `season`.
  - Right after it there is a vtable: the table cannot be extended in place.
- **`0x80C7AF48`** (`GetStadiumFiles`, our own name): copies `table[(number − 1) × 12]` to its first argument. The stadium number goes from 1 to 40 and is not checked. It is the only reference to the table in the code.
- **There are two stadium selection screens:**
  - **Exhibition:** constructor at `0x80CD29xx`, without the generic list widget.
    - Number list at `+0x296C`, entry count at `+0x2968` and cursor at `+0x2938`, with room for 38 entries. Fields in use come after it.
    - The list is built with the 30 MLB ones (via `0x807A8BE8(team)`) plus `org01`–`org06` and `ml01` if they are unlocked (`0x805C719C(0x2E..0x34)`) or are the home stadium.
    - The cursor moves inside the update function: +1 or −1, wrapping around with the entry count.
    - `0x80CD3F6C` (`ShowStadium`) shows the entry after each move:
      - requests the stadium's menu pack once (`0x80EA23D8[number]`, flag at `+0x2941 + number`);
      - when it is loaded it draws it with `0x807A8EBC` on the two view objects at `+0x2A18` (mode 1) and `+0x2A1C` (mode 2);
      - stores the shown stadium at `+0x293C`.
  - **The other screen** (vtable `0x80D3DE58`, constructor `0x805C6DC4`, list at `+0x5250` and list widget at `+0x5538`) is not the Exhibition one: it is not used when choosing a stadium in Exhibition (checked with a log). It is probably the Arrange or Season one.
- **`0x807A8EBC(view, mode, stadium)`:** draws the textures of the stadium's menu pack.
  - It uses the table `0x80D99E38` (28 bytes per stadium: menu pack and pointers to its textures).
  - It caches the last (mode, stadium) at `+0xDC`/`+0xE0`.
- **Stadium menu images:** `ovl_main.rel` `+0x7C8814` (`0x80D3DD94`) stores 37 file numbers `env_stadium_menu01`…`36` and `100`. They are used by functions from `0x805C6DDC` to `0x805C8660` (stadium selection screen), with the base at `0x80D3DD90`.
- **`env_order_stadiumNN`:** `ovl_main.rel` `+0x7DCD0C` (`0x80D5228C`), 20-byte entries {file number, four pointers into the pack}. Used by `0x80672F20` to `0x8067312C`.
- **New stadiums** (done on October 14, 2026; patch `wiicompiled-new-stadiums`, `runtime/src/hle/mlb/new_stadiums.cpp`):
  - A mod declares `[[stadium]]` in `mod.toml` and ships `project/stadium_<code>.pack` and `stadium_<code>tbl.pack`, and optionally `env_stadium_menu_<code>.pack`.
  - The runtime gives those files free numbers from 4388 (the game's highest is 4387) and adds them to the last bucket of the modded `project.bin`.
  - **`ShowStadium` replaced:**
    - it puts the new stadiums in the free slots of the list, as a scrolling window (going past the last slot shows the next one), so there is no limit;
    - the slot carries the number of the base stadium, so dimensions, saves and the rest of the game see a stadium they know;
    - it shows the new stadium's menu pack by briefly changing the `0x80D99E38` entry.
  - **`GetStadiumFiles` replaced:** it returns the new stadium's files when it was the one chosen and the match is an Exhibition one.
  - **Verified:**
    - in the Exhibition carousel, left from Fenway shows the new entry with its image;
    - when confirming it, the match loads "Coors Field 2" from its files 4389/4390;
    - with two stadium mods at once, the benchmark loads either of them (`WIICOMPILED_MATCH_BENCH_STADIUM=<code>`).
  - **Name banner** (done on October 14, 2026, `runtime/src/stadium_banner.cpp`):
    - the banner does not come from the stadium's menu pack, but from the common pack `env_stadium_menu.pack` (file `0x8E2`), through the tables `0x80EA2490` (texture) and `0x80EA2528` (palette);
    - the screen stores it at `+0x2A24` (texture) and `+0x2A28` (palette) on the frame of the move, and the sprite reads those slots;
    - the drawing table `0x80D99E38` has, per stadium: the menu pack, the banner (common `+4`, 512 × 64) with its palette (common `+8`), the photo (512 × 256) with its palette and "Home of…" (512 × 64) with its palette. These last two are in the stadium's pack;
    - resolvers: `0x8000C330(id, pointer)` gives the texture and `0x8000C3E0` the palette;
    - format of the game's banner:
      - header {u16 height 64, u16 width 512, u32 format 9 (C8), → pixels, 0, 0, 1, 1}, with the pixels at `+0x40` and the palette colors after them;
      - palette header: {256, 0, `0x81`, 0, `0x6000`, →};
      - the text takes rows 4 to 37;
    - a new stadium uses `project/env_stadium_name_<code>.pack` if the mod ships it. If not, the runtime draws one with a system font (never with game data) and stores it in the cache, `mods/banners/`;
    - on every frame, the screen writes that banner to `+0x2A24`/`+0x2A28` while the new stadium is in view;
    - **verified:** "Coors Field 2" and "Coors Field 3" show their own banner (first version of the drawing). The current version, closer to the game's style, has only been seen decoded.
  - **Pending:**
    - the "Home of the…" line is still the base stadium's;
    - the other stadium selection screen;
    - Season, League and MLB Life choose the stadium by team.
- **What was needed (done above except what is pending):**
  - being able to add new files to `project.bin`;
  - replacing `GetStadiumFiles` and the functions that read the other two tables with native versions with extra entries;
  - finding the number of stadiums in the selection screen (36 plus "random");
  - checking whether there are more per-stadium tables and whether saves store the stadium number.

### Pending

- the placement flags (`0x500`, `0x1700`, `0x40000000`…);
- what selects the additive blending of the `*_ADD_*` pieces;
- the texmap and material bytes that do not vary;
- what the game uses tree A for (which pieces are drawn?) and what `0x80CCB438` decides;
- the in-game effect of each surface ID. Hypothesis: 1 marks the home run, 0 the foul into the stands and 2 the outer boundary. It will be checked with the Polo Grounds.

### Tools

- `tools/stadium_re.py` (`info`, `check`, `stats`);
- the Blender add-on `tools/blender/powerpros_stadium` (`docs/en/stadiums.md`).

## 7. Roster: `game_data.pack` and player format

- **`/game_data.pack`** (inside `project.bin`, 278,176 bytes): `PACKWII ` + `0x20` header + **`0x43E80`-byte roster block**.
  - It is the same block that MLB Power Pros 2007 stores in its save (`pm2maus.dat`, offset `0x68C74`).
  - **All modes read it at boot**, MLB Life included. In 2008 the base roster is not in the save data.
  - What is changed in Edit mode does not reach MLB Life. Observed: the game leaves players marked as edited out of MLB Life.

**Roster block:**

| Offset | Contents |
|---|---|
| `0x00000` | 1,500 players × `0xB0` (2008 uses 1,007) |
| `0x40740` | 32 lineups × `0x48`: 18 entries of 4 bytes (u16 player; high nibble of byte 2 = position) |
| `0x41040` | 200 free agents × 8 bytes (2008 uses 25) |
| `0x41680` | 32 teams × `0x140` (30 franchises + AL and NL All-Star): 40 entries × 8 bytes |

- Empty entries and slots without a player: they carry a fixed "empty" record, not zeros.
- Free agents: empty = `00000000000f1400`; used = id + `000000001400`.
- The All-Stars point to the same record as the normal team.
- The player number decides their slot and their salary.

**Player record (`0xB0` bytes).** Bits are counted from the most significant one at the start. There are two notations: `0x50.3` is byte `0x50`, bit 3; `0x283` without a dot is the bit number (the same place: `0x283` = `0x50 × 8 + 3`). "`/ 9`" gives the width in bits.

| Field | Position |
|---|---|
| Player ID | u16 at `0x00` (0 = empty slot) |
| Special name ID | u16 at `0x02`; `≥ 0xF00` = long name, and the game does not read `0x04`-`0x15` |
| Last name / first name | `0x16` and `0x32`, 14 u16 characters each (2007 character table) |
| Needed for the lineup | bits `0x4E.1`, `0x4E.2`, `0x4F.0`, `0x92.0` = 1 in every 2008 player. Without them, the lineup screen comes out empty and everyone as "P" |
| Not edited / edited | bits `0x50.3` = 1 and `0x50.4` = 0 in the original players |
| Face | bit `0x2A4`, 8 bits |
| Skin and eyes | bit `0x2AC`, 4 bits |
| Batting / pitching form | `0x2E4` / 9 and `0x2ED` / 9 (they were 8 in 2007) |
| Main position, P/C capability | `0x2F6` / 4, `0x2FA` / 3, `0x2FD` / 3 |
| Pitcher roles (starter, reliever, closer) | `0x62.5`, `0x63.0`, `0x63.3`, 3 bits each |
| Date of birth | year `0x414` / 11 (2008 = 2007 year + 1), month `0x420` / 4, day `0x424` / 5 |
| Years in the majors, AVG, RBI, HR | `0x42A` / 5, `0x42F` / 10, `0x440` / 10, `0x44A` / 10 |
| ERA | `0x460` / 14 |
| Voice | bit `0x492`, 14 bits (same position as 2007, new numbering; see "Renumbered voices") |
| Repertoire | `0x4A0`-`0x4FF`: 12 pitches of 5 type bits + 3 movement bits |

**Changes from 2007:**
- Bytes `0x00`-`0x5B` and `0x60`-`0x6E` are the same, except for the face.
- The second "vs. lefties" field (`0x6F.5`) is gone: the 2007 bits from `0x380` to `0x3BE` move 3 positions back.
- 2008 adds a bit at `0x77.4`: the bits from `0x3BF` to `0x41A` move 2 back.
- The −3/−2 boundary is at `0x77.7` (pull hitter).
- Abilities confirmed with real players:
  - "push hitter" `0x71.0` (Ichiro, Mauer, Helton…)
  - "free swinger" `0x71.7` (Soriano, Guillén…)
  - "pull hitter" `0x77.7` (42 players: Giambi, A-Rod…)
- **Renumbered faces:** +0 / +1 / +2 / +7 / +12 for 2007 faces below 28 / 106 / 161 / 177 / the rest. 707 of 729 shared players match.
- **Skin and eyes:** 2008 inserts a tone at position 2, and brown eyes add 6 (in 2007, 5).
- **New long names** (special IDs): Van Benschoten 3867, Pignatiello 3893, E. Patterson 3895, Saltalamacchia 3896, Sonnanstine 3897, Chamberlain 3899, S. Rodriguez 3900, Lillibridge 3901.
- The full table of about 140 fields is in `kRosterFields` (`wiicompiled-mods.patch`) and in `PowerPros2008Fields.cs` (patched PowerUp+). The 127 bits that PowerUp does not name (including the hidden trait) are in `kRosterUnnamedRuns`, in runs.

**Record getters in the code (disassembly).** The game reads each field with a small function: `lwz rX, D(r3)` + field extraction + `blr`, one after another from `0x8082B000` (`ovl_main.rel` + `0x2B5A80`) in record order. It is the field list as the game sees it, with position, width and sign:
- The following match the table above: batting and pitching form (9 bits), clutch `0x6F.5`/3, mood `0x70.1`/2, all batting abilities from `0x70.3` to `0x73.0` (push hitter `0x71.0`, free swinger `0x71.7`…), the fielding ones and the pitcher ones up to `0x80.7`, and the birth date.
- **"Table setter" `0x70.0` is still alive in 2008:** getter `0x8082B068` (`srwi 31`), per-player-ID setter at `0x8085EF74` (clamps to 0–1; not an editor: Arrange does not edit abilities) and two gameplay functions that read it together with "rally hitter": `0x80985E4C` and `0x80A30C54`. No 2008 player has it, but it works if one is given it.
- Some fields that PowerUp treats as a single bit are **2 bits** for the game. The other bit travels as an "unnamed bit", so the converter keeps the full value:
  - `0x73.5`/2 (head-first slide): only 0 and 2 appear; the bit PowerUp models is the right one.
  - `0x75.4`/2 signed ("cannon arm" for PowerUp): +1 in 96 players (Carpenter, Randy Johnson, Dye…) and −1 in 11 (Furcal, Rollins, Eckstein…). It does not appear on the player card: it is a hidden trait.
  - `0x77.0`/2 and `0x77.2`/2 signed (aggressive runner and fielder): only 0 and +1.
  - `0x78.4`/2 signed: **new 2008 ability, night game** (Gd/Pr Night Game). +1 in 11 (Figgins, Cora, Easley…), −1 in 16 (Giambi, Kendall, Dellucci…).

**Verified on screen** (Arrange → a team → Fielder Select → C stick, "Player ABL"; screenshots of Cora, Varitek, Casey, J.D. Drew, Eckstein and Rios cross-checked with their bits):

| 2008 bits | What the game shows | In PowerUp |
|---|---|---|
| `0x73.5`/2 | HD 1st Slide (value 2) | WillSlideHeadFirst, correct |
| `0x73.7` | Tough Runner | IsToughRunner, correct |
| `0x74.4` | **Cannon Arm** (in MLB Life messages, "Laser Beam") | calls it CanBarehandCatch (fixed for 2008) |
| `0x75.2` | Gd Block | IsGoodBlocker, correct |
| `0x75.4`/2 signed | **nothing on any tab**: hidden trait. +1 in power pitchers and big hitters, −1 in small infielders; it could be the build (unconfirmed) | **wrong:** calls it HasCannonArm |
| `0x76.2`/2 | Slugger (+1) / Slap Hitter (−1) | SlugOrSlap, correct |
| `0x76.4`/2 | Aggressive (+1) / Patient Hitter (−1) | correct |
| `0x76.6`/2 | Aggressive (+1) / Cautious Stealer (−1) | correct |
| `0x77.0`/2 | Aggressive Runner (+1) | IsAggressiveBaserunner, correct |
| `0x77.2`/2 | Aggressive Fielder (+1) | IsAggressiveFielder, correct |
| `0x77.4` | **Gd Eye**, new 2008 bit | does not exist |
| `0x77.5` | **Barehand Catch** | unnamed (Bit_77_7); in 2008 CanBarehandCatch gets it |
| `0x78.0`/2, `0x78.2`/2 | Gd/Pr Day Game, Gd/Pr Rain | correct |
| `0x78.4`/2 | **Gd (+1) / Pr (−1) Night Game**, new in 2008 | does not exist |

- The same players have these bits in 2007, so in 2007 PowerUp also gets the names wrong.
- **For 2008 it is fixed by meaning, and 2007 is left as it is.** The rosters PowerUp generates already use the slots by their name (its 2025 roster marks "Cannon arm" on Tatis, Arenado, Salvador Pérez and Betts). That is why the 2008 table (`MOVED` in `powerup_to_2008.py`) takes "Barehand catch" to `0x77.5` and "Cannon arm" to `0x74.4`. The hidden trait is kept from the 2008 record, or is 0 for a new player, and the leftovers of the 2007 base save are no longer copied.
- Result with the 2025 roster: before, 0 cannon arms, 117 random barehand catches and 100 garbage hidden traits; now, the 4 real cannon arms and nothing else.
- In PowerUp+, a 2008 roster imported again shows each slot with its real ability (Rios: Cannon Arm; Eckstein: Barehand). The round trip is still byte-for-byte identical. 2008 rosters imported before this change have to be imported again.
- **Gd Eye and Night Game can be edited in PowerUp+** (General section, marked "(2008)"). A 2008 import reads them from the original record.
  - The 2008 export writes them into two slots of the 2007 format that the conversion no longer uses (`MOD_2008`: `0x77.7` → `0x77.4` and `0x78.6`/2 → `0x78.4`/2).
  - The game's converter only takes them from a mod with `roster_ids = "2008"`. A generic 2007 `.dat` is converted the same as before.
  - The 2007 export leaves them empty, so a 2007 save is written bit for bit as before.
- Verified: Payton (Pr Night Game) changed in the editor to Gd Night Game and Gd Eye, saved, exported and converted. In the game roster exactly those bits change; the runtime gives the same as Python.
- When copying a player (needed to edit an imported one), PowerUp did not copy Day Game, Rain, the date of birth, the age, the years in the majors or the stats. Without a date, the export failed. They are now copied.
- The card opens in the game from Arrange → create team → Fielder Select (or Pitcher Select) → C stick. To automate it, `WIICOMPILED_PAD_SCRIPT` accepts bits `0x10000`–`0x80000` as the C stick (patch `wiicompiled-pad-script-cstick`).

**Renumbered voices.** 2008 keeps the order of the 2007 voices, but inserts and removes some. Between two players present in both games whose gaps are the same size, the voices map one to one, unless a known 2008 name contradicts it. This places 810 of PowerUp's 968 voices, in 206 runs (`VOICE_RUNS`). Hiding 10% of the reference players, all 739 cases land on their real voice. Ryan Braun and two "Great" players have their voice re-recorded somewhere else.

Sources: `docs/en/roster-2008.md`, `tools/roster/powerup_to_2008.py`, `tools/roster/align_2007_2008.py --voices`, `wiicompiled-mods.patch`, `wiicompiled-roster-flags.patch`, `wiicompiled-roster-voices.patch`, disassembly of `ovl_main.rel`.

**Abilities by ID and Arrange mode** (6 November 2026; disassembly, MEM1 dumps and game screens):

*Accessors*
- Besides the per-record getters (`0x8082AF38`–`0x8082D63C`) there are per-player-ID getters and setters (`0x8085E820`–`0x80860990`).
- They go through `0x80862314`, which maps the ID to the record by ranges: 1–1300 are MLB; from 4001, other groups.
- A game does not read the record: `0x8082A02C` copies it into the game's player struct, with abilities packed at `+0x7C`.

*Abilities by ID*
- There are 131. IDs 1–17 are graded, with function tables at `0x80DA704C`/`0x80DA7008`; 18–131 are booleans (`0x80DA7090`).
- The lookup is `0x807FBCF4 (player, id, grade)`.
- With an ID and read by gameplay, but held by no 2008 player:
  - 30 (`0x70.0`, table setter);
  - 87/88 (`0x70.1` ±1);
  - 28 (`0x70.6`), 38 (`0x72.7`), 71 (`0x7D.2`), 72 (`0x7D.3`), 52 (`0x7F.1`) and 85 (`0x80.6`).

*Fields without an ID that gameplay reads*
- `0x75.4`/2 (11 functions, e.g. `0x8095DAE0`; they set the game's `+0x228D` to 2/1/0).
- `0x75.6`/1 (Delgado, Helton, Hunter, Kent, Thome, Chávez and Ichiro; read by `0x808B1E0C`, `0x809623C8` and `0x809597B8`).

*Table of 33 obtainable abilities* (`0x80E8D278`, copy at `0x80E8F700`)
- 20-byte entries: {getter, setter, index, ID, random flag}.
- 33 is hard-coded at `0x80B72330`, `0x80BB0F24`, `0x80BB0FFC` and `0x80BB1120`. Probably Success or MLB Life (unverified).

*Arrange mode* (seen in game)
- A team's menu: Original Team, Pitcher Select, Fielder Select, Role Setup, Voice Setup, Uniform Number and Save. There is no ability editor.
- 32 slots, each starting from a base MLB or AAA team. Editable:
  - name, city and initial;
  - emblem: 38 drawings with colours A–D;
  - wordmark: up to 7 letters, 3 underlines and 12 colours;
  - stadium;
  - home and away uniforms: 10 pieces, 32-colour palette.
- Untouched, the team uses the base team's emblem, wordmark and uniform. Changing a colour switches to the generic Arrange uniform, with the initial on the cap.
- Team record (working copy at `0x8106D84E`):

| Offset | Contents |
|---|---|
| `+0x00` | name, 10 two-byte characters |
| `+0x16` | city |
| `+0x17` | emblem |
| `+0x18` | emblem colour |
| `+0x19` | wordmark colour |
| `+0x1B` | flags: `0x01` name, `0x02` emblem, `0x04` custom uniform, `0x10` wordmark, `0x20` city, `0x40` initial (details below) |
| `+0x1C`–`0x25` | home uniform (cap at `+0x21`) |
| `+0x26`–`0x2F` | away uniform |
| `+0x30`… | wordmark letters |

*Arrange assets*
- Emblems: `env_arrange_logo01`–`38.pack`, 256×256 C8 with 4 palettes.
- Icons and letters: `env_arrange_teamflag` and `env_arrange_teamlogo`.
- Cap and chest letters: `PWM_arrange_uniform`, 52 64×32 textures.
- MLB uniforms (`PWM_mdl_uniform_MLB_*`, ~6.9 KB) carry a colour table and 2–3 64×32 textures. The body is composed per character at `0x806CC2EC`.

*Arrange teams in memory, in the save and on screen* (6 November 2026; disassembly and runs with an isolated NAND, memory pokes and screenshots)
- **Slots:** the main save block is at `[0x8104E1D8]`; slot i (0..31) at `+0x3AC + i × 0x2448`: `+0` in use, `+1` slot index, `+2` base team, `+0x42` team record (`0x37` bytes), `+0x7C` players. Arrange teams have ids `0x21`–`0x40` (`0x80C88E18`); `0x8059E108(id)` and `0x8059E134(i)` return the slot. The editor works on the real slot (`[0x8102B2C8]`; `0x8059E1F4` returns its record). Seen at run time.
- **Record, more fields:** `+0x14` wordmark underline (0..2), `+0x15` initial (0..25 = A..Z), `+0x1A` base team, wordmark letters at `+0x30`–`0x36` (1..26 = A..Z, `0xFF` end). `+0x1B` flags (by who sets or reads them, disassembly): `0x01` the name (`0x805C07A4`; `0x805BA770` sets the default name), `0x02` the Team Mark confirmation (`0x805BD1E4`), `0x04` the custom uniform (copied by `0x805CB1F4`; read by `0x806C07C8`/`0x806C0878` when composing the uniform), `0x10` Logo Text (`0x805B87CC`) and Logo Color (`0x805B969C`), `0x20` the city (`0x805B5104`), `0x40` the initial (`0x805B71A0`); "Reset to Base Team" (`0x805BC394`) clears it. `0x805BFB64` treats `+0x1B != 0` as "customised team": with any flag set, the icon switches from the base team's logo to emblem + initial. Values seen at run time: `0x03` and `0x13`.
- **Save:** `pm3usma.dat` (`0xD4000` bytes; `"PAWAMAJOR3"` at 0, u32 check value at `0x50`). It is not a copy of the block: it is bit-packed (about `0x1B58` bytes per slot from ≈`0x21A1A`; letters take 5 bits). Saving a team changed only the check value and its record's bytes; loading brings the record back. The game does not write from `0xD0060` on (expected end of its data: `0x50` + `0xD0000`): markers changed on disk at `0xD0060`, `0xD0410`, `0xD2000` and `0xD3F00` with the game already loaded were still there after saving, and the rest of the file did not change. Seen at run time. The check value at `0x50` is not a byte, u16 or u32 sum; its function has not been found (untested what the game does with a wrong value).
- **Team Mark list** (vtable `0x80D3D4B0`): builds 38 fixed entries (`0x805BD300`: cells at `screen + 0x3050 + i × 0x100`, labels at `+0x5650`), 12 visible rows × 2 columns; position → emblem through table `0x80CEDE44`; refresh `0x805BDCE0`, cursor `0x805BD240`/`0x805BD28C`. The names are images from the `env_arrange_original_common` pack (SURF table `0x80CEB658`), not text; the label (`0x8059A9D0`) also carries a number display at `+0xF4` (`0x8065AC44`; `0x8065B0F4` writes numbers, not text). Colours A–D only apply to emblems 0–23. Changing the SURF table in memory changed the name in the list and under MARK (seen at run time).
- **Emblem:** packs per emblem at `0x80D3D590` (`0x805BE740`); widget `0x805BE408`/`0x805BE664` (it only gets the emblem index); team → pack at `0x807B3250(id)` (in a match, `0x80612434`); 64×64 icon `0x805BEFB8` (`env_arrange_teamflag` pack, table `0x80CEDF00`). Changing `0x80D3D590[0]` in memory drew the LION instead of DOG (seen at run time). Only `0x805BE408`/`0x805BE664` bind the texture; `0x807B3250`, `0x80B2F1C4`, `0x80924BE8` and the preloads of the Original Team (`0x805BADE8`) and Team Name/Mark (`0x805C1250`) screens only ask for the pack to be loaded.
- **Letter wordmark:** `0x807B4740` (wordmark widget; team `0x92` + record = letters), per-slot entries `0x807B5118`/`0x807B5184`, composer `0x807B2054` (`env_arrange_teamlogo` pack). Letters poked in memory showed in TEAM LOGO and in the Exhibition VS panel (seen at run time).
- **Initial:** the team icon (`0x805BFA58`/`0x805BFB74`) draws the emblem icon with the initial on top (`0x805BF9C0`); the standalone red letter is class `0x805B76E4` (`0x805B7940`, atlas in the `env_arrange_teamflag` pack). Mode dispatcher: `0x807B34FC(icon, slot)` / `0x807B336C(icon, record)`.
- **Text in the game font:** the team name is a text widget (`0x805C28D4(parent, 0, style)`, vtable `0x80D3DB98`) that draws a u16 string from memory: vtable `+0x40` = `0x805C2684(text, string)` (up to 10 characters) → `0x807B3E3C`. Putting "Leones CCS" into a slot's name in memory made TEAM NAME show it in the game font (seen at run time).
- **COPY / DELETE:** `0x8059E2E8(source, destination)` copies the whole slot except its index; `0x8059EC78(slot)` zeroes it except the index. Both set the "changes pending" flag (`0x8102FBE8`). Seen at run time.

*Custom marks and logos: what implementing them showed* (7 November 2026; disassembly, `WIICOMPILED_ARRANGE_TRACE` traces and screenshots with an isolated NAND; patch `wiicompiled-arrange-marks`, user guide in `docs/en/mods.md`)
- **Screen nodes** (base class, vtable `0x80146A88`): `+0x14` parent, `+0x18` next sibling, `+0x20` first child; visible = bit `0x40` of byte `+0x24` (vt `+0x10` = `0x800127F0`); position `+0x40/+0x44` (`fn_8001A7B0`), scale `+0x60/+0x64` (`fn_8001ABA0`). New node: `fn_8005B060(0x100)` + `fn_8001E9BC(node)` + `8057A180(node, parent)`; deleted with vt `+0x08(node, 1)`. The base destructor `fn_8001305C` only deletes children with bit `0x80` of byte `+4`, which nodes made this way lack: custom nodes are deleted from their parent's destructor. Seen at run time.
- **Text widget `0x805C28D4`:** glyphs at `[+0x130]`, `0x1C` bytes each (`+4` x0, `+8` x1, u16), count at `+0x10A`; space has no glyph; a letter is 34 high. Colour with `807B4090(w, c)`: 0 pink, 1 blue (list names), 2 green (team name), 3 and 4 pale. It animates its own scale `+0x60`: scaling it needs a parent node (the list uses 0.45).
- **Mark texture (`env_arrange_logoNN`):** descriptor `{0x01000100, 9 (C8), texels, 0, 0, 1, 1}` (`0x40` bytes, texels right after) and palette `{0x01000000, 2 (RGB5A3), data}` (`0x200` bytes of data right before). The mark widget only draws texels `(0, 0)-(158, 190)` (the `0x9E × 0xBE` rectangle of `fn_8000ABBC` in `0x805BE408`). In the widget: `+0xE4` texture, `+0xE8..+0xF4` the four palettes, then `fn_8000A77C(material, 1, w+0xE4)` / `fn_8000A790(material, 4, w+0xE8)`.
- **Team Mark list:** 24 drawings + 14 flags (24 UNITED STATES … 37 SOUTH AFRICA). Confirming with A goes through vt `+0xB8` (`0x805BD1AC`, always 1) and vt `+0xDC` (`0x805BD1E4`). In Team Name/Mark the "COLOR" label is made by the build (`0x805C1840`) only if `+0x17 ≤ 0x17`; the A–D letter is `screen+0x3940` and its pair `[screen+0x3DC4]`; the game's CANCEL only refreshes (`0x805C2340`).
- **"Cancel" copies of the edited record** (`0x8102FB78 + i × 0x38`): keep `0x8059EE10`, restore `0x8059EFE0`, "changed?" `0x8059EF94`.
- **Logo Text screen** (vtable `0x80D3CEC8`, constructor `0x805B7BD8`, base = keyboard `0x8063F7A8`): vt `+0x24` `0x805B7ED0` pack set (`0x8064FEB0(0x8064ED54(), list, 1)` copies the ids into a set; what is missing gets unloaded), `+0x38` `0x805B7FEC` input, `+0xE8` `0x805B8838` build widgets, `+0xEC` `0x805B8CE4` start, `+0xF0` `0x805B8E98` side cursor, `+0xF4` `0x805B87CC` confirm, `+0x08`/`+0x18` destructor and release. Side column: LETTERS, DELETE (`0x805B85AC`), CANCEL = undo (`0x805B6FFC` compares 7 letters), OK; there is a free gap between LETTERS and DELETE. Z (`0x805B86CC`) writes the underline `rec+0x14` at once, not on confirm.
- **Letters widget** (`0x805BA65C`, `0x300` bytes, vtable `0x80D3D378`, destructor `0x805B9F14`): `+0x210` container (position by mode, `0x805BA61C`: 0 → (0, 0), 1 → (−79, −43)) with the underline at `+0xE0` and the letter composer at `[+0xDC]`. Hiding `+0x210` hides letters and underline, and nothing in the game shows it again.
- **Sprite class** (constructor `fn_8001D098`, `0x110` bytes, vtable `0x80146A48`): `fn_8001D25C(sprite, desc)` sets up a `SPRD` descriptor (`0x1C` bytes: `"SPRD"`, `0x1C`, texture, palette, s16 pivot x/y, origin u/v, width/height in texels). UVs divide by the power of two ≥ the side: keep sides at powers of two.
- **2D units in 16:9:** not square (≈ 3.2–3.5 px per unit across and 2.3 down at 1920 × 1080). All of the game's 2D stretches like this, its marks too: a PNG looks ~1.5 times wider than the file. Logo Text's TEAM LOGO box ≈ 160 × 87 units.
- **Team flag** (class `0x80D3D960`, destructor `0x805BE7FC` = vt `+0x08`): `+0x3E0` image node with the mark (pack `0x219`), `+0x4E0` palette list, `+0x4EC` the letter (class `0x805B76E4`), `+0x4FC` MLB logo. `0x805BFC04(b, mode)`: mode 0 mark + letter (the letter is hidden for marks 24–37, the flags), mode 1 MLB logo.
- **Heap wrappers** (translated code; the heaps themselves are under "Game heaps" near the top): `fn_8005B060(size)` allocates from the MEM1 heap (`0x802B57A8`); `fn_8005B1B8(size, r4)` uses that same MEM1 heap with `r4 = 0` and the MEM2 heap (`0x802B57C8`) with any other value; both go through `0x8005A804(heap, size, 32)`. `fn_8005B088(p)` frees from either: it checks whether `p` lies in `[+0, +0 + [+4])` of the MEM1 heap, else of the MEM2 heap, and calls `0x8005ABAC` with the one it belongs to (a pointer from neither does nothing). Each flag's own `0x60`-byte block (SURF, quad, texture and palette lists) comes from `fn_8005B1B8(0x60, 1)` and is freed **after** the destructor `0x805BE7FC`: until then the flag's image node `+0x3E0` points to it at `+0xDC` and the draw reads it.
- **Image node** (`fn_8001E9BC`): `+0xDC` SURF descriptor, `+0xE0` texture list {n, ptr}, `+0xE4` palette list. SURF: `+0x14` u16 mode (bit 0: palette per row), `+0x16` quad count, `+0x18` quads, `+0x1C` textures, `+0x20` palettes. Quad (`0x1C`): `+4..+A` s16 x0, y0, x1, y1; `+C..+12` s16 u0, v0, u1, v1 in texels; `+18` texture index, `+19` palette index. The draw reads the SURF every frame. Marks LION (2) and UNITED STATES (24) share the quad (0,0)-(35,38).
- **Initial field** (class `0x805C6898`, TEAM FLAG and scoreboard): `+0x300` letter sprite (`0x140` bytes, SPRD at `+0x110`: pivot `+0x120`, cell `+0x128`/`+0x12A`, e.g. 26 × 34). `0x805C6A98(field, letter, colour)` sets letter and palette; `0x805C6B58(field, slot)` → `0x805C6BCC(field, record)`.
- **Logo widget `0x807B4740`:** `+0xDC` mode; 0, 1 and 3 draw letters at `+0x7D0`, 2 (the "X AT Y" one) only the image `+0x3D0`. `+0xE4/E8/EC/F4` cache the last call.
- **Where mark and initial show** (traced in game): slot list and Exhibition grid `0x807B34FC` mode 1 (LR `0x807B95F8`); Exhibition VS `0x807B5118` from `0x80CDB1DC`, **every frame**; HOME/ROAD `0x80CDADFC` → `0x807B34FC` mode 2; "X AT Y" `0x80638678` → `0x807B34FC` mode 2; starting lineup `0x8063A400` → mode 1; **scoreboard `0x80624840`** → `0x807B34FC` mode 3 → field `0x805C6B58`. In a match the record is the temporary slot's `0x8102D730` (record `0x8102D772`, slot index at `+1`). Season and League copy the team into their table (`[0x8104B5F8]`, slot at `+0x3C`, record at `+0x40`, `0x80924674`).
- **Mark in a match without a widget** (10 November 2026; `WIICOMPILED_ARRANGE_TRACE` trace + disassembly): the stadium's team flags and the replay wipe do not go through the mark widgets or the icons (in a match trace, icons of modes 1, 3 and 4 showed the custom mark and these did not). They read the mark from the team's pack: `0x80612C64` loads both teams' packs into `0x81032978` / `0x8103297C` (`0x80612434(team)`: record copy at `[0x8103D118] + team × 0x89C + 0x6D8` → `0x807B3250`), `0x80612AF8` requests them again and replays load them once more with `0x80877E18` (`0x80E5B908` / `0x80E5B90C`, list `0x80E5B8F0`). Texture and palettes come from the generic getters `0x8000C330(pack, id)` / `0x8000C3E0(pack, id)` with the widget's ids (`0x80D3D590[m]` pack, `0x80D3D628[m]` texture, `0x80D3D6C0[m × 4 + 0..3]` palettes). Match scene: manager `[0x81033268]` `+0x408 == 409`. **Confirmed in game on 11 November 2026:** in an Exhibition with an Arrange team, the `match-texture` trace served the custom mark 26 times (callers `0x805BE48C` and `0x805BE6A0`, packs `0xF05` and `0x158`, id `0x40000020`), and the replay wipe showed it. A PNG that is not loaded (for example, a file name over 31 bytes) leaves the game mark there too.
- **Uniform screen side** (`+0x487C`): an `int` (`stw`/`lwz` in `0x805EF5F4` / `0x805EF564`), 0 HOME and 1 ROAD; its ten bytes at `screen + side × 10 + 0x4881` (`0x805CC298`). Read as a byte, the high byte always says HOME.
- **Save extension (version 2):** an `MLBARRMK` block (u32 version = 2, FNV-1a 32 of the data, 32 slots × {mark 32 bytes, logo 32 bytes, fingerprint u32}; 2192 bytes, `0xD3000` to `0xD3890`) in `pm3usma.dat`, in the free tail the game never writes (its data ends at `0xD0050`; a save kept markers placed by hand at `0xD0060`, `0xD0410`, `0xD2000` and `0xD3F00`). Version 1 (no fingerprints, 2064 bytes) was never published and reads as invalid. An invalid block (another version, a bad checksum, a torn write) is ignored and not rewritten until some choice changes in that session. The **fingerprint** is the FNV-1a 32 of the team record's identity as the save keeps it: the 10 name codes (`+0x00`, 13 bits; `0x1FFF` and up read back as `0xFFFF`), the initial (`+0x15`, 5 bits) and the base team (`+0x1A`, 6 bits). It is computed from the live records at every save (renaming with the option on keeps the choice) and checked once after each load: the choice of an empty slot or of one with another fingerprint (team deleted, replaced or changed with the option off) is dropped. The match's temporary slot (`0x8102D730`) takes the choice of the slot in its `+1` only when its record has the same fingerprint. The game's load reads the file from 0 in 16 KB chunks and stops at `0xD0000`: the chunk that reaches `0xD0000` is when to read the block. **On save, NANDSafeOpen first copies the original file** (a mode 1 read that crosses `0xD0050`) to `/tmp/sys/pm3usma.dat`: that read must not reload the block, or unsaved choices are lost. With the block present the original game loads and saves the game as before.
- **Slots in the save:** `0x805A25D4(buffer)` packs the 32 slots (`0x805A2738` per slot, `0x1B58` bytes each in the file) and `0x805A263C(buffer)` unpacks them: per slot `0x805A31EC(buffer, slot)` reads the header and the record, then the 40 players (`0xE4`), and sets `+0x01` = index. They are called by the main save's section table (`0x805A3E94` / `0x805A3EB0`, which do `lwz r3, 0x68(r3)` and branch; table at `0x80D3BE98`) and, `0x805A263C`, also by `0x80839700` and the boot load `0x80C89A9C`.
- **Fields and widths in the file:** `0x805A31EC` decodes with `0x8080C0C8(source, destination, table)`, a bit-field reader (one output byte per field, each field's width in the table, `0xFF` end). Header and record table `0x80CEB828` (162 fields): `+0x00` in use 2 bits, `+0x01` index 5, `+0x02` base team 7, … `+0x5D` (= record `+0x1B`, flags) **5 bits: flags `0x20` and `0x40` are not saved**; name 10 × (5 + 8) = 13 bits; `+0x14` underline 2, initial 5, city 8, mark 6, mark colour 2, logo colour 4, the record's base team (`+0x1A`) 6; letters `+0x30..+0x36` 5 bits each (hence `0xFF` coming back as `0x1F`). A value wider than its field comes back with its low bits.
- **Boot load** `0x80C89A9C` (traced in game): reserves `0xD0000` on the MEM2 heap, reads the save and, for each section (`0x805DA828(i)`, valid when `0x805D54D4` returns 0), unpacks it; an invalid one gets defaults (`0x8059CD60` for the Arrange slots). The last chunk read (`0xD0000`) comes before the unpack: at that point the slots at `[0x8104E1D8] + 0x3AC` are still empty (`+0x00` = 0), and right after `0x805A263C` they hold the save's teams, before anything draws them.

*Imported uniform: verified hooks G1–G4* (7 November 2026; disassembly + run with an isolated NAND, memory pokes and screenshots; detail in `local/analysis/arrange/uniform/re.md` and `spike/spike.md`)
- **G1 — Per-character body, isolated from the global atlas.** The body is composed per character at `0x806CC2EC` from the character's slots: the body texture slot is `char+0x8C` {type `0x80D617B8`, pack `0x6A1`, id `0x4000D800`, **resolved pointer at `+0xC`**} and the palette slot is `char+0x9C`. The default resolved pointer, `0x977A2720` (a 36-byte descriptor with the texels at `+0x08`), is **global**: every character shares it, which is why home and away looked identical in the spike. **Isolation:** pointing `char+0x8C+0xC` at a private descriptor (a copy of the 36 bytes with `+0x08` → private texels in MEM2) changes only that character and leaves the global one intact; the palette is already per-model (objects `0x8114E940` home / `0x8114E968` away, data at `0x8119E6E0` / `0x8119ED40`). Seen at run time: in the Uniform editor, home with one atlas (black, "Aguilas") and away with another (white, "Leones") at the same time, with `0x977A2720` untouched (still pointing to `0x977A2960`). The compositor reads `char+0x8C` every frame but does not re-resolve: the private pointer persists until the next `0x806DC9E8`. In a match each player has its own `char+0x8C` (filled per player by `0x806DC9E8` from `0x806C0E88`/`0x806C05D8`): the same redirect isolates home from away [inferred from code; full match integration pending].
- **G2 — Cap/helmet/chest logo with no dark box and the initial suppressed.** The cap letter (`desc+0x0C` → struct `0x974A2F80`) and the chest letter (`desc+0x1C` → `0x974B3C20`) are composed as 64×32 decals (type 1, `0x806CC9DC`) over the cap front and the chest. **Correction to the plan:** pointing the cap decal at transparent texels does **not** remove the initial — it leaves a black box, because the decal compositor starts from a cleared black 64×32 target and alpha does not reveal the fabric (the chest decal does tolerate transparency with no box). **Clean fix:** replace the cap decal with an **opaque** 64×32 = the cap colour (navy) fill + the crest centred; it composes like the original "L", no box. The chest decal is left transparent (palette shared with the cap: entry 0 = alpha 0, 1 = navy, 2.. = crest). Seen at run time: both caps show the CBC crest on navy, no box and no "L"; the chest shows the baked wordmark with no "L". Alternative (baking the crest inside the cap atlas): the cap-front crown is only **atlas x112–128, y0–28** (≈16 px wide, measured with quadrant probes), too small; the opaque 64×32 decal gives more resolution.
- **G3 — Map (manager, idx) → (slot, side).** The uniform manager is `[0x81033438]`; its descriptors are at `manager+0x2908 + idx×0x44`. In the editor idx0 = home and idx1 = away (seen at run time): the home character has `char+0x1BC0 = 0x81150730` (descriptor idx0) and the away one `0x81150774` (idx1). Who fills the idx from the slot record: `0x805A83F0(record)` (idx 0/1), `0x806C10FC(idx, bytes, initial)` and its four callers (`0x806C05D8`, `0x806C0774`, `0x806C07C8`, `0x806C0878`), and `0x80BC1558` (Season). Manager cleanup: `0x806BD974(g, mode)` (load) and `0x806BD8D0` (destructor) [from disassembly].
- **G4 — The back number survives replacing the body.** The number uses other slots: `char+0xAC`/`char+0xBC` (textures, pack `0x6A1`, ids `0x4002A7C0`/`0x40026580`) and `char+0xCC`/`char+0xDC` (palettes), filled by `0x806DEFAC` from `desc+0x24..+0x30` and drawn over the base by `0x806CD258`. Replacing only the body texture (`char+0x8C+0xC`) does not touch those slots. Seen at run time: after redirecting the body, `char+0xAC` still held {`0x80D617B8`, `0x6A1`, `0x4002A7C0`, `0x977BF6E0`} and `char+0xBC` {…, `0x977BB4A0`} on both models; the number is on the back, not visible in the editor's front view.

## 8. Scenes, menus and setting up a match

**Scene manager** (pointer at `0x81033268`; object with vtable `0x80D4EB88`):

| Offset | Field |
|---|---|
| `+0x400` | current scene object (its phase at `+0x38`, a control field at `+0x48`) |
| `+0x404` | next scene ID |
| `+0x408` | current scene ID |
| `+0x40C` | previous scene ID |
| `+0x410` | u8: a change is requested (corrected 9 Nov 2026; was "transition in progress") |
| `+0x412` | u8: replace the top of the history |
| `+0x413` | u8: leave the history alone (was "confirm the change"; the benchmark sets `+0x410` and `+0x413`) |
| `+0x418` | map scene ID → saved cursor (`0x8064F988` saves, `0x8064F9E4` restores) |
| `+0x428` | history of scene IDs (linked list; "back" = ID `0x1A1`) |

Scene changes, factories and the screen framework in detail: "Screen framework and Arrange menus", at the end of this section.

**Known scene IDs:**

| ID | Scene |
|---|---|
| 1, 2 | boot and strap screens (phases 5 and 6 wait for a button press) |
| 3 | opening video (`+0x48 = 3` closes it cleanly) |
| 4 | title screen ("Press +"; with no input it starts the CPU vs. CPU demo) |
| 409 | the field: match in play in Exhibition; 411 Season, 412 League, 413 MLB Life, 415 Success (the manager, `0x8064F1E0`, loads the field of 409..413 and 415 in one branch, by mode `config+0xD`) |
| 419 | pre-boot scene (it appears in the logs before 1) |

**Setting up a match from code** (as the benchmark does: Yankees against Colorado at Coors Field, CPU vs. CPU):
1. Write `0x4D4C4208` ("MLB\x08") to `r13-32744`.
2. Call `0x80C8BAF0`, the game's match initializer.
3. `config = *(0x8104E1D8)`, `common = *(0x8103D118)`.
4. Teams: `config+19 = 3` (Yankees), `config+20 = 27` (Rockies).
5. For each side (0, 1): write the team ID to `common+1752+side·2204` and `common+1753+side·2204`, and call `0x80973828(side, team)`. Each side takes 2,204 (`0x89C`) bytes.
6. `0x807A8BE8(27)` returns the team's stadium (Coors Field); it is written to `config+31` and `common+4`.
7. `config+18 = 0`, `config+13 = 0` (Exhibition), `config+14 = 0` (no human controller), `config+26 = 3`, `config+27 = 3`, `common+976 = 0` (u16), `common+978 = 0` (u8).
8. Next scene = 409 and `+0x413 = 1`.

**Code points tied to menus:**
- **Home Run (Practice):** `0x8057BEEC`, 10-entry jump table bounded with `cmplwi r3, 9`.
- **Fielding view:** `0x8092F450`, 9-entry table indexed by a byte, with no prior comparison.
- **Exhibition → LINEUP:** `0x80663264` calls `0x80664C30` through `bctrl`.
  - At `0x80664C18` there are five consecutive functions that dtk took as a single one. `C20`, `C28` and `C30` are two-instruction getters called only from the vtable `0x80D5183C`.
  - About 450 similar candidates remain unreviewed.
- **Controllers per mode:** Exhibition, Home Run and other modes ask for a Nunchuk or Classic Controller. Without a Nunchuk, "Power Pros via Wii Remote" is offered.

**Season mode, walked with the controller** (October 19, 2026; scripted GameCube controller, `WIICOMPILED_PAD_SCRIPT`):
- **Boot to the main menu:** strap warning (two A) → «Loading data» → Konami, 2K Sports, licences and Power Pros Production logos (skipped with Start) → title around 32 s → controllers screen («You can use the following Controllers»), which waits for a press → main menu.
- **Main menu:** 12 options in 3 rows: Exhibition, Success, Home Run, Practice / MLB Life, Season, League, Arrange / Wii Remote, Shop, Baseball Cards, My Data. The cursor starts on Exhibition. Switching controller shows «1P Nintendo GameCube Controller detected».
- **Season mode screens** (entering, new season, menu, MLB Data): in [Season mode › Screens and menus](#screens-and-menus).
- **For scripts:** timings vary between boots (the intro talk started between 84 and 160 s), so a fixed-time script drifts; better press L repeatedly until the talk is over.

Sources: `wiicompiled-match-benchmark.patch` (`match_benchmark.cpp`), `docs/en/wiicompiled-feasibility.md`.

### Screen framework and Arrange menus

9 November 2026. Static analysis: Ghidra pseudo-C of about 4,250 functions (Arrange, the framework and what they call), produced from a MEM1 dump taken in Arrange with `tools/ghidra/PowerProsBatchDecompile.java`, plus the disassembly and the dump for vtables and tables. **None of this has been checked at run time yet.** Full (private) notes: `local/analysis/arrange/ghidra/notas-framework.md`, `notas-menus.md` and `notas-uniform-listas.md`.

**Every screen is a task with a state machine.** Root class vtable `0x80D4DCB8`, per-frame dispatcher `0x8064BC4C` by the state at `+0x38` (`0x80588710` sets it): 1 → vt `+0x24` request packs; 2 → `+0x28` wait for loading; 4 → `+0x30` **build**, then `+0x60` compiles each layer's picture lists; 5 → `+0x34` enter transition; 6 → `+0x38` **input loop**; 7 → `+0x3C` exit transition; 8 → finished; 9–11 modal. All 404 screen vtables of the game share this root. The menu base is `0x80D99490` (ctor `0x807A5570`): 14 layout layers at `+0xC70 + k × 0xE0` (`0x805862FC(screen, k)`), static picture lists at `+0x28F0[k]`. On top, `0x80D4F270` adds `+0xD0` (config at `+0x2929`; byte `+0x292A` turns on the standard button bar: pack `0x647`, `0x400775D0`, layer 7). `+0x1A70`/`+0x1A8C` are the layer transition animators, not the help bar.

**What a derived screen overrides:** `+0x24` (its packs, `PackSet_add 0x8064FEB0`), `+0x30` (its widgets, after the base), `+0x38` (input), `+0xB8(index)` (A: picks the next scene; returns non-zero to leave), `+0xBC` (B: the base asks for "back"), `+0x8C` (refresh after input), `+0x94`/`+0xB0` (add own nodes to the enter/exit animations), `+0x18` (release). Static pictures (`0x807A642C` / `0x807A64F4(screen, pack, id, layer)`) can only be added inside `+0x30`: `+0x60` compiles those lists once, right after.

**A screen does not create the next one: it requests a scene ID.** On A, the derived class calls `vt+0xC0(this, id, mode)` (`0x807A6160`: stores `+0x1AE4` = id, `+0x1AE8` = mode; not a message ID) and goes to state 7. When the exit ends, `+0xC8` (`0x807A616C`) hands the ID to the manager (`0x8061459C`: `+0x404` = id, `+0x410` = 1). The manager (`0x8064F1E0`) kills the current screen, records the ID in the history and calls the **factory** from table `0x80D4DDE8[id]` (8 bytes per ID; read by `0x8064E160`), which allocates, constructs and attaches the screen with `0x80062254(screen, manager, −1)`. **Back** is ID `0x1A1`: the manager pops the history and **rebuilds** the previous screen from its factory (there is no stack of live objects); to come back to the same row, a screen saves its cursor before leaving with `0x8064F988(manager, id, index)` and restores it with `0x8064F9E4`.

**Arrange scenes** (IDs `0x4E`–`0x6A`, from the table; checked in the dump): `0x51` Arrange menu (`0x80D3C0A8`, opens `0x53`, `0x5E`, `0x5D`, `0x62`, `0x4B`, `0x69`, `0x52`), `0x53` Original Team (`0x80D3D3B8`: OK, TEAM NAME/MARK, UNIFORM, HOME STADIUM, RESET TO BASE TEAM; opens `0x54`, `0x5B`, `0x5C`), `0x54` Team Name/Mark (`0x80D3DAB0`, opens `0x55`–`0x5A`), `0x58` Team Mark list (`0x80D3D4B0`), `0x59` Logo Text (`0x80D3CEC8`), `0x5B` **Uniform** (factory `0x805C9BF8`, `0x80D3E1E0`), `0x5C` Home Stadium (`0x80D3DE58`), `0x6A` generic keyboard (`0x80D991F0`). **ID `0x68` has no factory** and nothing in the REL requests it. MLB Life also uses the Original Team class (Expansion Team, scene `0xC2`): changing it affects both modes.

**Menus: there is no option table, only counts fixed in the code.** Each menu builds N buttons in loops with N written in (7 the team menu, 5 Original Team, 8 Team Name/Mark); the pictures come from small tables (`0x80CEB9E8[7]`, `0x80CEDD10[2][5]`, `0x80CEE2C0[8]`) and the cursor is the generic list set up with `0x805F76BC(list, N, orientation, 0)`. Option → scene is an `if` chain in `+0xB8` (Original Team `0x805BB3F0`: 0 → `0x1A1`, 1 → `0x54`, 2 → `0x5B`, 3 → `0x5C`). In Original Team the 5 appears in 12 places (factories with size `0x74B0`, ctor and dtor arrays, build loops, the list, the picture table, the cursor, the scene chain), and the arrays cannot grow in place.

**Positions come from the pack, not the code.** Each pack picture carries its position and scale, which `Node_setPackImage` (`0x8001DFB8`) applies to the node; there are also locators (s16 x, y positions) read with `0x80020CA0(&vec, pack, id)`. Team Mark computes the row pitch by subtracting locators (`0x400736B8`/`BC`/`C0`); Original Team rows sit at x = 24, y = 85 + 39·i, coming from the pictures. A new element can be placed from the existing ones (neighbouring row position + pitch) instead of invented coordinates.

**Generic list** (ctor `0x805F75BC`, `0x6C` bytes; set up with `0x805F76BC`): only keeps the index, draws nothing. Entry count, entries per line, four edge modes, continuous or paged scrolling, visible rows/columns and disabled entries; `0x805F7A60` = current index, `0x805F77E8` = set it. Each screen draws its own highlight (in Uniform, an animated box `0x805E934C` at `+0x2938`, placed on the row node by `0x805CB528`). The Arrange stadium screen (`0x80D3DE58`) is the game's example with a variable entry count, animated scrolling and a scroll bar.

**Uniform screen:** the 12 rows are built in `0x805CB8FC` from pack `0x94C` pictures (table `0x80CEE578`; the label is painted in the picture), with no position written in the code. The column cursor wraps (OK ↔ CANCEL). The `+0x35C0` nodes mark unavailable rows (table `0x80CEE534`). `0x805CBD04` is not a function (it is part of `0x805CBA8C`, the HOME/ROAD panels). The LINE TYPE (`+0x4860`) and colour (`+0x4864`) windows share base `0x805C8880`; the screen opens and closes them with its modes 1–3 through `+0x4868`. The 12 is written in about 10 places.

**Imported uniforms in the LINE TYPE window** (9 November 2026, patch `wiicompiled-arrange-uniforms`; seen at run time): the window (`0x805C8AD8`, a `0x480` object) is built in `0x805C8CE8` and refreshed in `0x805C8F28` (also from its interface thunk `0x805CCF70`). Its list `+0x1F0` takes more entries than cells: with `0x805F77D0`/`0x805F77D8(list, 3 + N)` the game's input (`0x805CA8A4`) walks and wraps on its own. The three cells (`+0x470..`, panel `0x807127FC`) have their origin at their **top-left corner**. Node `+0x270` draws **one SURF of 4 quads**: quad 0 is the word "LINE" of the bar (texture 0) and 1–3 the three line types (70 × 64, texture 1); the type name is node `+0x370` (pack `0x93B`), whose origin is the picture's **top centre**. Move (`0x805CB0BC`) and A (`0x805CAF4C`) write type = index; on open (`0x805CACC8`) the game copies the side's 10 bytes to `screen + 0x486D` (type at `+4`) and B (`0x805CB064`) restores them.
**Uniform slots, deferred fill:** `0x806DC9E8(character, desc)` only stores `desc` at `character + 0x1BC0`; if the character is not ready yet (`+0x1BD5 == 0`) it sets `+0x1BC6 = 1` and the slots are filled later by `0x806DEFAC(character)` from another path (`0x806BF728`, `0x806BFA18`, `0x806DCFB4`). Anything written to the slots right after `0x806DC9E8` is lost (seen: Original Team showed the game uniform after OK); write after `0x806DEFAC`.
**Body palette by piece, exact** (9 November 2026; compared entry by entry with the running game: 70 of 70 on home and away): `0x806BDE24(manager, idx)` starts from the template `PWM_arrange_uniform.pack` `+0x20` (256 RGB5A3) and writes with `0x8001614C` each piece's light / mid / dark (colours from `PWM_arrange_color.pack`: "1UAP" at `+0x20`, 32 entries of 12 bytes from `+0x24`, light `+0`, mid `+4`, dark `+8`) and mixes `0x806BF3F8(a, i0, b, i1, i)` = `a·(1 − t) + b·t` with `t = (i − i0)/(i1 − i0)`, single precision, products and sum rounded separately (no FMA), truncated. `0x8001614C` stores an opaque colour as RGB555 and otherwise (alpha < 255) as RGB4A3: the 1/3 mixes give alpha 254 (e.g. brim `0x52`, `0x5B`). The lower mix reads back the already quantised entry `0x71` (`0x80016264`). Implemented in `tools/uniform-studio/pieces.cpp`; the body atlas is the C8 indices of `PWM_mdl_main_Common.pack` `+0xDA40`.
**The uniform number** (9 November 2026; disassembly and tables from the MEM1 dump): `0x806CD258` draws it over the composed body, as quads with positions and UVs in pixels from tables in MEM1. Back number (128 × 128 C8 texture, `PWM_mdl_main_Common.pack` texels at `0x267C0`): 1 digit at x 80–112, 2 digits at 64–96 / 96–128, 3 digits at 64–85 / 85–106 / 106–127, all at y 88–120 of the body atlas; 32 × 32 glyphs (`0x810339E8`) or 16 × 32 for 3 digits (`0x81033948`). Small chest number (64 × 64 texture, texels at `0x2AA00`, 16 × 16 glyphs at `0x810338A8`): 8 position variants (`0x810334A8`–`0x81033728`, 8–12 × 12 cells around x 2–62, y 28–59). Palette (`0x806BEEF4`, over the template `PWM_arrange_uniform.pack` `+0x240`): entry 3 = light of the UNIFORM # colour (`manager + 0x708`), 4–30 a mix towards the light of # OUTLINE (`+0x808`) with `t = (i − 3)/28`, 31 = outline, 32 = outline with alpha 0, 33–51 the outline with alpha 0 to 255 (`t = (i − 32)/20`) and 52 = opaque outline, with the same mix as the body. Uniform Studio reproduces it (`pieces.cpp`). **Number style per uniform:** `0x806DEFAC` passes `desc + 0x3C` (style 0..13) through two tables: `0x80D73A1C[style]` → `info + 0xB4` (`info` = `character + 0x44`; −1 no chest number, 0..7 a position) and `0x80D73A58[style]` → `info + 0x128`. Styles: 0–2 and 7 no chest number, 3–5 position 0, 6 position 7, 8–13 positions 1–6. Arrange uses 9 (position 2; seen in the manager). `0x806CD258(compose)` reads the number at `[compose + 4] = info` (real call from `0x806CC2EC`); the imported-uniform runtime sets `info + 0xB4` after `0x806DEFAC` and shifts the position tables only during that call.
**The figure (pawapurokun) by part** (9 November 2026; `tools/uniform-studio/game_doll.py`): `PWM_mdl_main_Up.pack` holds the body `pM_U_pawapurokun` (shoes included), `pM_U_head_cap` / `pM_U_head_helmet` and `pM_U_hand_R/L` as PJ7M. The skeleton is in the body's own PJ7M: root `+0x10` local translations (19 × 16 B), `+0x14` scales, `+0x1C` inverse bind matrices (3 × 4), `+0x20` envelopes `{u8 joint, s8 %} × 2` (second weight stored negated), `+0x2C` 19 joints, `+0x30` 16 envelopes. A mesh entry is `{u16 material, u16 sub-meshes, →}`; each sub-mesh picks a scene matrix list with its first u16 (`+0x08`/`+0x0C`) and PNMTXIDX / 3 is the position in that list (id < 19 a joint, else envelope − 19). Vertices are in model space at the bind pose (a T). `0x806DAF80` places the head at joint 17 and the hands at 11 (right) and 16 (left) with `W[j] · rot(IB[j])` (`[character + 0x250]`: 19 posed model matrices). Materials whose second colour is black are the outline hulls. The menu's standing pose comes from a compressed motion (`Select_motion.pack`, not decoded); the Studio uses its own approximate pose.

**Mirrored sides and wristbands** (10 November 2026; measured on the `game_doll.bin` mesh): on the body, the 128 × 128 atlas triangles of the right and left halves land on nearly the same UV cells (172 of 204 cells of 4 × 4 px; the legs, all of them). Sleeves, trousers and the sides of the cap share pixels, so what is painted there shows on both sides, mirrored; only chest and back are unique. The wristbands are two materials of the body itself, each with its own 32 × 16 texture (red in the menu), not taken from the uniform atlas; under them the arm keeps the sleeve colour. That forearm (256 triangles over both arms) has all its UVs at a single atlas point, `(61, 86)` in pixels: it is one flat colour and cannot carry a drawing. Each wristband has its own outline hull (a 96-triangle piece around it alone).

**Controller button glyph:** `0x805D4D90(button, 0)` (4 = A, 5 = B) returns the resolved picture, then `Node_setPackImage(node, 0x1F, picture)`; the game uses it in more than 40 places. `0x8055F810` does not exist in this dump (zeroed memory). Uniform's and Team Mark's own bar: glyph and label with `0x805CFDCC(parent, type 0..10)`, placed with locators that change with the controller type (`0x805F44A0`). Controller: logical buttons are mapped through table `0x80D41EB8`; up, down and sides with repeat (`0x805EEE30`), A and B on press only (`0x805EEB70`).

### Success teams in Exhibition

(December 4, 2026; disassembly, live tests through the probe channel and watchpoints; patch `wiicompiled-success-teams`, option `[exhibition] success_teams`.)

- **Team ids** (classifiers `0x80C88xxx`): 1–`0x20` MLB and All-Star (`0x80C88DB4`), `0x21`–`0x40` Arrange (`0x80C88E18`), `0x43`–`0x4C` the ten Success teams (`0x80C88F90`), `0x4D`–`0x50` Mii (`0x80C88FB0`), `0x5D`–`0x7A` MLB Life's AAA teams (`0x80C88FD0`). From the logos `env_scs_teamlogo01..10` (`0x807B3250`): `0x43` Golden Apples, `0x44` Gigantes, `0x45` Guava Strawberrys, `0x46` Mon Mon Monkeys, `0x47` Galaxy Sharks, `0x48` Green Apples, `0x49` Burgers, `0x4A` Mach Socks, `0x4B` Aegis, `0x4C` Wild Jokers.
- **Exhibition's team list:** `0x807BA280(type, index)` → id and `0x807BA47C(type, id)` → index; 8 list types (jump table `0x80D9D348`), counts at `0x80D9D2E8`, ids at `0x80D9D148` (+0 the 30 MLB teams, +0x78 MLB with All-Star, +0x120 Arrange `0x21`…, and +0xF8/+0x108/+0x114 the Mii teams). Exhibition uses type 3 (64: 32 MLB/All-Star and 32 Arrange). The grid (constructor `0x807B8D5C`, count at `+0x60`) keeps one pointer per place in a fixed array of **68** (`this + 0x4D0`; the constructor clears 2 × 32 + 4, the destructor `0x807B90EC` goes over 68: the size of list 5, with the Mii teams): a longer list overwrites the object (tried with 74: crash while drawing). The object is `0xD10` bytes, allocated in one place, `0x807B8CA0` (`li r3, 0xD10` at `0x807B8CD8`, then `0x8005B1B8` and the constructor). Only 19 instructions in seven functions use the array (constructor, destructor, `0x807B933C` that makes the cells, and the readers `0x807BA118`, `0x807BA14C`, `0x807BA1E8`, `0x807BB494`). **Own places for Success** (December 6, 2026): with the option, the runtime answers those instructions (the translator's immediate overrides, now also on `lwz`/`stw`) with the array at `+0xD10` of a `0xD10 + 80 × 4` byte object and the destructor's loop at 80; while the grid is built, lists 3 and 5–7 count 10 more and the new places are the ten Success teams. Without the option, the original values. Changing an Arrange id in that table to `0x43` in memory already shows the Success team with its logo and uniform in the grid, the VS and HOME/ROAD.
- **Per-id-range tables (at `0x8103CF88`):** player records of `0xB0` bytes (`[+4]` size): ids 1–1300 at `[+8]` (MLB), **4001–5000 at `[+0xC]` (Success)**, 5001–5320 `[+0x10]`, 5321–5520 `[+0x14]`, 6001–7000 `[+8]`, 7001–9000 `[+0x1C]`, 9001–12000 `[+0x20]` (MLB Life); reader `0x808621F4`. Team rosters (`0x8103CFB8`: 8-byte entries, 40 per team): MLB at `[+0x10]`, `0x41`–`0x42` at `[+0x14]`, **Success at `[+0x18]`**, Arrange at `[+0x1C]`; reader `0x808623CC`. Saved lineups (`0x8103CFDC`, `0x48` bytes: two sets of 9 entries {u16 id, position in byte 2's high nibble}, without the DH with slot 9 empty and with it): MLB `[+0x2C]`, **Success `[+0x34]`**; reader `0x80862538`. Outside Success the Success pointers are 0; entering a mode zeroes them (`0x8092B4FC`, `0x80B86734`).
- **Building both match teams:** `0x8067275C` looks at each side's id type (`0x805F0FA0(side)`): MLB → `0x80973828(side, team)` (then `0x80973664`, which only uses the generic readers above), Arrange → `0x80672CDC`, Mii → `0x80650AD8`. **Success ids have no branch** and the team stays empty (a lineup of 9 nameless "P"). Calling `0x80973828` with the Success id, with the tables in place, gives the roster and the lineup.
- **Mii branch of the build and the biggest REL function** (December 4, 2026, static only): `0x80650AD8` → `0x80650BCC` → `0x806562E8` → `0x80652CFC` (decomp `fn_1_DD6A8`, 0x35EC bytes, a large `switch` whose jump table targets its own body). `0x806562E8` reads three values from a manager (`0x806CEECC`, readers `0x806CF3A0`/`0x806CF344`/`0x806CF32C`) and calls `0x80652CFC(this+0xC, …)`. `0x8067275C` is slot `+0xD8` of vtable `0x80D52190`, scene **`0x0B`** (factory `0x80672598`, ctor `0x806725F8`). REL text base in memory `0x80575654`, data `0x80D39080` (decomp `.text:X` → `0x80575654 + X`).
- **`0x809DAF8C`** (`fn_1_465938`, 0x42D0 bytes): its only caller is `0x809FDE40`, slot `+0xB8` (chosen option) of scene **`0x194`** (vtable `0x80E74BC0`, factory `0x809FDD18`, ctor `0x809FDD78`). It runs when bit 1 of the word returned by `0x809A9890` is 0; then the scene requests the scene returned by `0x80A0E460` through `vt+0xC0`. It makes about 490 writes into a global REL state with `0x809D9DA0(i, a, b)` (324 calls) and `0x809D9FD8(i, v)` (164). On the other path (earlier) the scene requests `0x191`.
- **Success players on the disc:** `ScsPlayerData.pack` holds full `0xB0` records (no table; found by the id 4001–5000 and the name). The first half (before `0x4C0`) is the AA team, Green Apples: Marvin Lesman (4002, CF), Sittch W (4005, P), Frank Henry (4006, LF) and Tom Osam (4007, C). The second is the AAA team, Golden Apples: Marvin, Sittch, Joey (4008, SS) and Terry Cooper (4009, 1B). `ScsEnemyData1.pack` and `ScsEnemyData2.pack` hold the rivals in blocks of 10 (the star, then generic P C 1B 2B 3B SS LF CF RF with themed names): Walter Hudson (4011, Burgers), Slow Jim (4013, Mach Socks), Wall Rocky (4012, Aegis), Jonathan Diamond (4004, Wild Jokers), Rugged Morgan (4014, Gigantes), Matt Bell (4015, Strawberrys), Scott Pithecus (4016, Monkeys), Gilgamesh Star (4003, Sharks) and the Sharks again with Sittch (4010). The rest of a Success roster is made by the mode.
- **Record fields:** main position `(+0x5C >> 6) & 15` (`0x8057BD3C`); **team at bit `0x285`, 8 bits** (the id: `0x48` for Green Apples players, `0x49` for Burgers…). A Success player's uniform comes from that field: a generic cloned from another team plays in that team's uniform.
- **Special characters:** `0x806C11EC(record)` takes the id (`+0x4C` of the unpacked record, `0x805C64F8`): 4001–4016 → an index of their own (jump table `0x80D56C40`), 4017–4056 → `0xF`, the rest → -1. Those characters have a face (face field 0) and pieces of their own that only Success loads. In Exhibition, with their ids, the match hangs at "NOW LOADING" or crashes while drawing: a model's material is `0x80D5F748`, the vtable of the 6-piece object at `char + 0x44`, set by `0x806DF138` → `0x806D8800` → `0x800157E0`. With another id (≥ 4201) they play as ordinary players, with their name and stats. The match faces `PWM_mdl_face_success*` are in the face table `0x80D57C28` (`0x54` bytes per entry, 247; indices 225–245; `0x806C347C`).
- **Uniforms:** `0x44`-byte descriptors, 14 per team (`0x3B8`): MLB and AAA from `0x80D617C8` (`0x806F0670`; 0–29 MLB, 30–59 AAA), special ones from `0x80D6F6E8` (UMPIRE, JAPAN, FREE, AL, NL, KONAMI, CAMERAMAN, GM) and Success from `0x80D714A8` (`0x806F06C4`; `SUCCESS_01..10`, variant 0 only). For a Success id the uniform comes from table `0x80D56A60` (`0x806BFE4C`); for MLB, from `0x80D569E8` with the first available variant of {10, 12, 0} (home, `0x806F06EC`) or {11, 12, 1} (road, `0x806F075C`; -1 if none).
- **Special uniforms and the JAPAN one** (December 4, 2026): the table `0x80D6F6E8` (`0x806F06A8(i, variant)`) holds 0 UMPIRE (`0xB60`), 1 JAPAN (`0xB5E`), 2 FREE (`0xB5D`), 3 AL (`0xB5C`), 4 NL (`0xB5F`), 5 KONAMI with three variants (`0xB03`, `0xB04`, `0xD56`), 6 CAMERAMAN (`0xB02`) and 7 GM (`0x1014`). A player's uniform is picked by `0x806BFBAC` from its team: 0 → FREE, 1–`0x1D` → MLB, `0x4D`–`0x50` (Mii) → KONAMI (variant per team; also on the VS panel), `0x5D`–`0x7A` → AAA, `0x43`–`0x4C` → Success and **anything else → JAPAN** (`0x806BFE80`, its only use). The only other ids, `0x41`–`0x42`, are MLB Life's expansion teams (Arrange data, `0x80A86878`) and get their uniform earlier, so nobody wears JAPAN. **Seen in the game** by forcing Green Apples' team to `0x51`: navy cap with a red "J" and a white jersey with the same J; the match plays.
- **Verified** (PC, December 4, 2026): with the option, the ten teams show in Arrange places 23–32 while those are free, with their logos; with L, all ten even where those places hold an Arrange team (tested with an Arrange team in place 23: the page turns both ways, the VS panel follows and the chosen team is built). Green Apples against Colorado gives the lineup Marvin CF, Frank LF, Tom C, Sittch P and generics, and the match plays with every player in the Green Apples uniform. All ten teams go into a match (probe `local/analysis/green-apples/teams_match.sh K`, December 4): Golden Apples, Burgers, Mach Socks, Aegis, Wild Jokers, Gigantes, Strawberrys, Monkeys and Sharks, each in its uniform with the game still running after "WARMING UP". Not tested: Switch.
- **Verified with own places** (PC, December 6, 2026; replaces the L page, which was removed): the ten teams show in a row after Arrange 32 (places 64–73 of list 3) and all 32 Arrange places stay; leaving the team select and coming back (destructor over 80) works; Galaxy Sharks (place 73) against Colorado gets its lineup (Gil pitching) and the match starts in its uniform. Without the option the grid is the original one (64 places, the cursor wraps after the last row).
- **Success teams in Season mode** (December 6, 2026; same patch, verified on PC with `local/analysis/green-apples/season_auto.sh`): Season › Major League Mode › ENTER ARRANGE TEAM uses grid list 4 (the 32 Arrange teams), so the ten Success teams show after Arrange 32. When the season is created, `0x80C05ED0(this, slot, team, league, division)` writes each team: an Arrange id goes through `0x80BB1404` (the slot's Arrange flag `0x80BA6510`, 8 bytes from the slot +0x39 with `0x80B2D08C`, the record with `0x80BA6630`, the import list `obj + 0x14` with `0x80BB14D0`; `obj` = `0x80BB13A8()`), an MLB id through `0x80BB14A4`, and any other id gets code 0x92 (no players). Then `0x80C14378` calls `0x80BB152C`, which pairs each Arrange team with an MLB team that left, and `0x80BB1764(obj, team leaving, slot)` copies the slot block's players (`0x8059E108`) over the season roster (base `0x80C47CB0() + 0xA0000 − 0x266C`, 0x2C entries of 8 bytes per slot; MLB/AAA status in bits 16..17, from `+0x55 & 3` of the unpacked player, 1 = MLB) and sets the slot's code to the block's `+2`. The patch builds an Arrange slot block for each Success team (players unpacked with `0x8082A02C`, lineups with and without DH at `+0x1E` / `+3`, an unedited record with its short name and `+0x1A` = the Success id) and answers for it in `0x8059E108`; the slot's code becomes the Success id, which gives the match logo and uniform. The header name is drawn by `0x80B312F0(header, team, ?, record)`: a picture for MLB, the record's text for Arrange and expansion teams, nothing for Success (it gets the Arrange branch). An Arrange slot's home stadium is its record's `+0x1A` (`0x80BA6768`; MLB team numbers are stadium numbers): with a Success id it gave stadium 0 and the home game crashed in `0x80C77424` (per-stadium factory table `0x80E9ED98`). Now it plays in the replaced team's stadium, kept in the record at `+0x30`. The characters' models (Marvin, Sittch…) need `PWM_success.pack` in Season's menus too (preload list kind 4): without it the welcome talk crashed in `0x806DF138`. The per-kind lists are at `0x80CFDEC0` (+0, +0x30, +0x58, +0x80, +0xA0, +0xC0, +0xE8, +0x118), and `0x80658970(models + 0x10 + kind × 4, list)` queues them. The match scoreboard shows a green "A" for Green Apples, as in Exhibition (its own icon). League's team-name screen, though, puts "No.1"…
- **Arrange teams at season creation, decompiled byte for byte** (December 13, 2026; `fn_1_63BED8` and `fn_1_69ED24` at 100%, `fn_1_69087C` at 98.15%): `0x80C14378` (with the expansion on, byte `+0x113`) first adds the two expansion teams with `0x80C1450C` (0x41 in place 0x1E, 0x42 in 0x1F) and walks the team list at `+0x11C` (entries with the code at `+0`, the league at `+8`, the division at `+0xC` and another value at `+0x14`): it numbers the places 0, 1, 2… in order, except entries 0x41 / 0x42, which go to 0x1E / 0x1F with the code `0x80C14690` gives. Each team goes through `0x80C05ED0` (which gets a sixth argument it does not use) and at the end `0x80C05EA8` calls `0x80BB152C`; then it rebuilds the season `+0x108` lists (`0x80BA680C`, `0x80BA68D4`, `0x80BA6928`) and `0x80B719EC`. The `0x80BB13A8` object keeps three lists: at `+0x4`, a set of the 30 MLB teams from which `0x80BB14A4` removes each MLB team that enters (through `0x80BB1F5C`), so it ends up with the ones leaving; at `+0x14`, the places given to an Arrange team (`0x80BB14D0`); and at `+0xB4`, the expansion places 0x1E / 0x1F given to an Arrange team (`0x80BB1500`; `0x80BB1404` splits them). `0x80BB152C` walks the set of MLB teams leaving and the `+0x14` list together and calls `0x80BB1764(obj, MLB team leaving, place)`: the Arrange team in that place inherits that MLB team's ids and spot. For each `+0xB4` place it passes 0x41 (place 0x1E) or 0x42 as the "team leaving", that is, the expansion's default rosters.
- **Season home stadium and Arrange's HOME STADIUM screen** (December 13, 2026; decompiled: `0x80B73B04`, `0x80B73A3C`, `0x80B4A340` and `0x805C849C` at 100%, the rest of the screen at 99–99.95%; notes in `local/analysis/season-stadium/` and `local/analysis/arrange-stadium/`). **Stadium numbers 31–40:** `org01`–`org06`, `ml01`, `bullpen`, `bullpen2`, `season`; **35 (`org05`) is GreenApples Stadium and 36 (`org06`) GoldenApples Stadium**; 31–34 and 37 are the previous Success mode's. All seven play a match (benchmark with `WIICOMPILED_MATCH_BENCH_STADIUM=<number>`). **Season match:** `0x80B6F00C` sets `+0x1F = 0x80B73B04(slot)`; `0x80B73B04` takes the slot (0..0x1F, or 0x21/0x25 for the two All-Star teams): in spring training the zone's stadium (Cactus → Chase Field, Grapefruit → Tropicana or Dolphin), otherwise `0x80BA6D2C(slot)`: Arrange slot → record `+0x1A` (`0x80BA6768`), MLB → its number, All-Star → the year's stadium (2008 Yankee Stadium, 2009 Busch, then random), other → 0. The schedule does not store the stadium: it is recomputed for every match; rain (`0x80BA220C` → `0x80B73A3C(stadium)`, table up to 37) is rolled per stadium and kept in the day's cell. MLB Life uses the same path for MLB games (`0x80975060` / `0x80975508` → `0x80B6ECA0` → `0x80B6F00C`); AAA games use `ml01` (`0x80974C50`). **HOME STADIUM screen** (scene `0x5C`, vtable `0x80D3DE58`, constructor `0x805C6DC4`): takes the current stadium (Arrange: `[0x8102B2C8] + 0x5C` = record `+0x1A`; MLB Life: `0x805C714C()[3]`), lists the 30 MLB stadiums with `0x807A8BE8(0x807BA280(0, i))` and `org01`–`ml01` when unlocked (`0x805C719C(0x2E + k)`) or current; 2-column grid, widget at `+0x5538`, 38 cells, count at `+0x2BA8`. On confirm (`0x805C783C`) Arrange writes the number into the record's `+0x1A`; MLB Life (Expansion Team, scene `0xC2`) writes it into the match and its team. The cursor only starts on the current stadium when coming from scene `0x53`. The picture is requested by `0x805C861C` (pack `0x80D3DD90[stadium]`, drawn by `0x807A8EBC`) and the dimensions by `0x805C849C`. Limits for adding stadiums: with everything unlocked one cell is left, and the load flags (`+0x52E8`) and the name table only reach 37.
- **Mod stadiums as an Arrange team's home stadium in Season** (December 13, 2026; `runtime/src/hle/mlb/arrange_stadium.cpp`, verified on PC: an Arrange team with the Polo Grounds plays its first home game of a new Season there). **HOME STADIUM:** after the constructor (`0x805C6DC4`) the enabled mods' stadiums take the free cells (up to 8 = 38 − 30) with their base stadium number, and `0x805F77D0` gives the list widget the new count. Each row name is its own picture of pack `0x93B` (ids at `0x80CEB770`): a 256 × 32 C8 texture with its palette, text in a 217 × 32 box; the SURF holds the rectangle at `+0x18`, {n, texture list} at `+0x1C` and {n, palette list} at `+0x20`, and `0x8001DFB8` runs them through `0x8000C330` / `0x8000C3E0`. Loading another picture into an already loaded node stops it drawing, so the game builds only its own rows (count lowered during `0x805C7D78`) and the mod rows are built the way it does: button `0x8063F3E0(screen, list node)` with picture `0x40000D8C` of pack `0x959` (`0x8063F3D0`), name node attached to the list node (`0x8057A180`), positions from `+0x2B98` and locator `0x40000120`. The photo (`0x805C861C`) uses the mod's menu pack by briefly swapping the base stadium's entry in `0x80D99E38`, as in Exhibition. On confirm (`0x805C783C`) the record keeps the base number and the mod choice goes in the main save's Arrange block (version 4, `0xD2A00`). **Season:** `0x80BB1764` (importing an Arrange team into a slot) records slot → mod in `<save>.stadiums`; `GetStadiumFiles` (`0x80C7AF48`), in a Season or MLB Life match (config `+0x0D` = 1 or 11) whose home team (`+0x13`, or `+0x14` when `+0x18`) has a mod and whose stadium is the mod's base, returns the mod's files. At season creation the Arrange teams are imported before the new-game notice (`season_schedule.cpp`). Original Team's TEAM STADIUM line is set by `0x8059B488(widget, stadium)` (its only caller, `0x805BBD84`, passes the edited slot's record `+0x1A`): it clears the name node (`+0xE8`, `0x8001DF2C`) and loads the pack `0x93B` picture; with `0x8001DF2C` first, loading a node again does work.
- **Success teams' home stadium in Season** (December 13, 2026; `arrange_stadium.cpp` and `success_teams.cpp`, verified on PC). **Stadium numbers:** 35 = GreenApples Stadium, 36 = GoldenApples Stadium (benchmark with `WIICOMPILED_MATCH_BENCH_STADIUM=35/36`). **Team Entry** (scene `0xC5` = 197, vtable `0x80E94988`, class in `text_0064F41C`): entry `0x80BE0830` builds the screen; the lower grid (`+0x3228`) lists the Arrange teams and then the Success teams (list 4, place 32 = the first); its browsing is `0x80BE0C48` (A takes the team `0x807B9FE8(grid, 0)`, kept at `+0x2D80` as a slot) and `0x80BE1070` puts it in the place under the league grid's cursor (`+0x2BA8`); the swaps live at `+0x2C80 + place × 4` (slot + 1). The help bar is at `+0x2930` and `0x8065A6C8(scene, button, label)` adds an entry: buttons 4 = L, 5 = R, 9 = X (per controller, tables at `0x80D3F648`); labels = 21 pictures of pack `0x1F` (`0x80D3F560`): 0 Advance, 1 Back, 2 Next, 3 Player ABL, 4 Move CRS, 5 Change, 6 Random Select, 7 Replay, 8 Team Data, 9 Arrange Team, 10 Rival Record, 11 Cancel, 12 Team Select, 13 Group Select, 14 Help, 15 Player Move, 16 Scroll, 17 Switch ABL Display, 18 Switch Info, 19 Stadium Info, 20 Delete (the atlas' Switch Page picture has no entry). **Added:** "X Stadium Info" on the bar; X on a Success team opens HOME STADIUM the way Original Team does (`scene->vfC0(0x5C, 0)` and state 7) with a fake slot at `[0x8102B2C8]` (`+0x5C` = the stadium); coming back, Team Entry is built again and the swaps made are repeated with `0x80BE1070`. The choice goes in `UserData/arrange/success_stadiums.txt` (number and mod code). At season creation the team's record keeps the chosen stadium at `+0x31` (`+0x30` is the replaced MLB team) and `0x80BA6768` returns it; a mod stadium goes the same way as an Arrange team's. Default: Green Apples in 35, Golden Apples in 36, the others in the replaced MLB team's. **The Success team's icon in Team Entry and Team Select:** `0x80BE1070` (put the picked team into the place) reads the slot's block with `0x8059E134` (inlined in the generated code; slots 0–31 only) and the OK `0x80BE123C` writes the league from the block table `+0x2D00` (32 entries): a Success slot (0x22–0x2B) showed an empty icon and, in Team Select, another team's name. The patch runs those steps with the Success team's own block (the league entry's record `+0x10`, base code `+4`, slot `+0x18`).
- **Team select screen** (page with L): `0x80CD7A78(screen)` reads the buttons every frame: A, B, the pad, Z (random, `0x805EF8EC`, logical index `0xC`), Y (team data) and the toggle at `+0x2974` (`0x805EF46C` / `0x805EF4E8`). **L is unused** (`0x805EF5F4`; logical indices 4 / 2 / 7 by controller). Side choosing: `[screen + 0x2964]`; with one player there is a grid per side (`[screen + 0x36B0]`, `[+0x36B4]`) and cursor 0, with two a single grid with a cursor per side (`[0x8104E1D8] + 0xE` = players). The team under the cursor is `0x807B9FE8(grid, cursor)`; when the cursor moves the game stores the team at `[screen + 0x2954 + side × 4]`, sets `[screen + 0x295C + side × 4]` from `[screen + 0x296C]` and redoes the VS panel with `0x80CD9F68(screen, side, team, [+0x295C + side × 4], [+0x296C], 0)`, `0x80CDB0C8(screen, side, team)` and `0x80CDB338(screen)` (`0x80CD7FDC`–`0x80CD8074`).
- **Grid cells:** `0x807B933C` makes one per place with `0x807B176C(this + 0x3F0, team, 1)` (`0x100`-byte object, vtable `0x80D9A860`; `+0xE8` kind, `+0xEC` team, `+0xF0` flag; `+0x5C` builds the logo at `+0xE4`). For Arrange it makes it with team 0 and then calls `+0x40` (the slot's data, `0x8059E108(team)`) and `+0x44` (the team). **`+0x44` changes the team of an existing cell** (picks the league colour and calls `0x807B30BC(logo, team)`, which drops the custom crest and rebuilds the logo): that is how the page changes without rebuilding the grid.
- **Special characters' faces** (December 4, 2026): `0x806BFE98(record)` picks the face. With a special index ≤ 14 it takes it from the character's descriptor, `0x806F059C(i)` = `0x80D60F08 + i × 0x94` (static in the DOL): `+0x80` default face, `+0x8C`/`+0x90` a variant table (Gil only), `+0x74..+0x7C` the pieces (`0x10`–`0x12` for Marvin). With -1 (an ordinary player) the face is the record's field (`0x80586368`, bit `0x2A4`, 8 bits) into the table `0x80D57C28`; each entry is an ordinary face pack (face 0 → `0x728`, 225 → `0xC48`). Faces by id from the jump table `0x80D56C40` (each case `li r3, i`): 4002 Marvin 225, 4003 Gil 226, 4004 Jonathan 232, 4005 Sittch 233, 4006 Frank 234, 4007 Tom 235, 4008 Joey 236, 4009 Terry 237, 4010 Sittch (Sharks) 244, 4011 Walter 238, 4012 Wall 239, 4013 Slow 240, 4014 Morgan 241, 4015 Bell 242, 4016 Scott 243 (4001 → index 16, no descriptor). On the disc their face field is 0. The patch, when giving them another id, writes that face into the field: they wear their face and skip the pieces (`0x806DCE34`), which is what hangs outside Success. Checked with a temporary log in `0x806BFE98`: the game picks those faces (4201 → 225, 4202 → 233…) and the match plays, but on screen (the user's screenshot) they still look like ordinary players: what sets them apart are the pieces. The pieces manager (`0x806BF558`, `[0x81033440]`, vtable `0x80D569C0`) is created in every match (`0x8062DE6C`); still to find is what Success loads for the piece models.
- **Special characters' pieces** (December 4, 2026): the head and pieces of a character with a descriptor come from `PWM_success.pack` (resource `0xC19`): `0x806DEB34` builds the model with `0x806EB734(char + 0x1C0, 0xC19, descriptor + 0x84)` (Marvin `0x4006AAC0`). The match preloads its model packs with `0x806EFD34(manager, kind)`, zero-terminated lists from `0x80CFDEC0` (jump table `0x80D5FE10`): Exhibition asks for kind 1 (`0x80877BAC`; `0x80CFDEF0`: `PWM_mdl_main_Common` `0x6A1`, Middle `0x685`, Parts `0x686`, Up `0x681`, Long `0x684`, `PWM_light_desc` `0xBFF`, `PWM_arrange_uniform` `0xBFD`, `PWM_arrange_color` `0xBFE`, 0, and a spare 0 before kind 2's list) and kind 0 adds `PWM_mdl_main_Extra` `0xBF8`, `PWM_success` and `PWM_mylife` `0xF7B` (about 930 KB). Without `PWM_success`, a special's model leaves at `+0xF4` a pointer to the vtable `0x80D5F748` (the pieces class's, constructor `0x806E2E90`) and the destructor `0x800159B4` jumps to 0 (LR `0x80015A4C`): that was the hang. The patch puts `0xC19` in kind 1's terminator (`0x80CFDF10`; the spare 0 ends it) when a Success team plays, and characters 4002–4016 keep their id: **verified**, Green Apples' Sittch shows his orange hair, headband and face, and the match plays. The copy of Marvin and Sittch on the second team (one record per id) still takes another id.
- **Team select VS panel** (`0x80CD9F68(screen, side, team, variant, uniform, …)`): the mascot is `[screen + 0xC9A0 + side × 4]`. For a team that is not Arrange or Mii it takes the uniform `0x806F0670(team − 1, variant)`, the MLB table; a Success id lands in Success's descriptors (index 68 on) but four teams off (Green Apples wore the Monkeys'). The patch then gives it the match's: `0x80D56A60[team − 0x43]` → `0x806F06C4(uniform, 0)` → `0x806DC9E8(mascot, descriptor)`. **The team name** (big and on the plate) is drawn by the widget `[screen + 0x45A0 + side × 4]` with `0x807B51F8(widget, team)`, which already has a branch for Success ids (`0x80C88F90`), but only once the name pack is loaded: `0x80D38360[team − 1]` (`env_teamname01..32` = resources `0x83`–`0xA4`, Mii `0xDA0`…; the screen preloads them at `0x80CD5704` and `0x80CDB0C8` asks for it). For the ten Success teams it is 0, though the packs exist: `env_teamname41`–`50`, and the game's table `0x80CF44E0[team − 0x40]` gives `0xD27`, `0xD28`, `0x49E`–`0x4A5`. Only the team select reads `0x80D38360`; the patch fills it while in Exhibition and leaves 0 elsewhere. The map dot (`0x80CDB338`) only exists for the 30 MLB teams (`team − 1 ≤ 0x1D`); an Arrange team has none either.
- **Community AR codes** (PROMAKER95's thread on mlbppworld, 2021): none loads faces outside Success. The "Teammates Abilities and Face" codes write teammates' ability bytes in the Success save (`0x81037D45`…), and the "Batter N" codes put a character's id (Marvin = `0FA2` = 4002, Gil `0FA3`… Scott `0FB0`) into a teammate; the author warns it "will only work for success. Any other game mode freezes the game", the same hang as ids 4001–4056 above.
- **Also seen:** Exhibition already has a native weather option (Game Settings › Weather). The shop sells the GreenApples Stadium and GoldenApples Stadium.

## 9. Season mode

Everything found about Season mode: date and year, the game schedule, the year rollover and number of seasons, per-year tables and the save file. Investigated on October 19 and 20, 2026 with the translated code, the runtime probe `wiicompiled-season-probe` (sets the date and year, presses buttons and dumps memory) and test saves in a separate mod.

- **Notation:** P = `[0x8104B5AC]`, X = `[0x8104B5A0]`, Q = `[0x8104B59C]` + 1344. They are pointers in the REL BSS to the mode's data block; X + n is a position inside that block.
- **Tools:** `tools/season_save.py` (compares saves and dumps), `tools/season_cap_sites.py` (finds the comparisons and additions with the year in the code).

### Screens and menus

- **Entering Season:** a black screen for a few seconds and a help window («Starting Play», closed with B). On entering, the game tries to open `pm3usse0.dat`, `pm3usse1.dat` and `pm3usse2.dat` in the save folder: in a new save they do not exist. They look like three Season mode save slots, apart from `pm3usma.dat`.
- **Screens of a new season:** From Beginning / Continue → Quick Start / Start → team select (30 teams, with 2007 stats and salary) → options (Game Setup, Controller Setup, Season Settings) → a warning that improvements, free agents, draft and trades can only be changed at certain points of the off-season → intro talk with the secretary (A advances, L skips, R talk history). It starts on Monday March 24, 2008.
- **Season options** (SYSTEM › OPTIONS; 8 Dec 2026, debug console, dumps and traces): scene **`0x12D`** (301), factory `0x80BC4A20` (allocates `0x2E60`, ctor `0x80BC4A70`, base `0x80AEC5B4`), vtable `0x80E914DC`: `+0x30` build `0x80BC4C58`, `+0x38` input `0x80BC4CE4` → `0x80BC4E3C`. Game Setup / Controller Setup / Season Settings tabs with L/R (`0x80BC57B0`, rebuilt by `0x80BC5A6C` / `0x80BC59CC`); A → `0x80BC5110` → `0x80BC54A0`. **Values:** a u32 matrix at `screen + 0x2B98` and the entry copy at `+ 0x2CCC`; `0x80BC54A0` compares 3 × 2 × 9 words (72- and 36-byte blocks) to light OK/CANCEL (`0x80AB49C8`). Season Settings are indices 36–53 (18 slots for 14 rows; switching RECORDS BROKEN INFO moved index 43 from 0 to 1), and each row encodes its value its own way (0, 1 and 2 appear with every row ON). The grey rows (improvement, draft, trades, free agents) can only change in the off-season. **Decomp:** factory, ctor, `+0x30`, `+0x38` and `0x80BC4DA0` are at 100 % (`src/auto/ovl_main/text_00646588.c`); the list builders (`0x80BC5C6C` `fn_1_650618`, `0x80BC57B0`, `0x80BC5A6C`, `0x80BC69CC`, `0x80BC54A0`) are not.
  - **How a row is built and changes** (8 Dec 2026, decompiled in the private decomp repo): `0x80BC5C6C` (`fn_1_650618`) **always creates 18 row widgets** (`screen + 0x2E08`, `fn_1_69F5D0`) and puts them in the list with `fn_1_5455C0(cursor, …, 0x10, 18, 2 columns)`; the picture ids come from local tables of pack `0x139` (arrows, 15 frames per tab, list pieces). `0x80BC57B0` (`fn_1_65015C`) fills the tab: how many rows each shows comes from `{18, 17, 14}` (`lbl_1_rodata_3FED8`, at run time `0x80D2ADA8`), and each row gets `fn_1_69F8A8(widget, i, value, tab)`. That reads `lbl_1_rodata_42240[tab × 18 + i]` (`0x80D2D110`, 12 bytes: index, **value set**, **name picture** in pack `0x139`); free slots are `{0, −1, 0}` (Controller 17; Season 14–17). The value is kept at `widget + 0xE8` (`fn_1_69FBB0`) and drawn by `fn_1_69FBEC`: `lbl_1_data_15F990 + 0x338` holds, per value set, a `{color, picture}` list per value (the color an index into `+0x408`); a set's number of values is `lbl_1_data_15FD30[set]` (`fn_1_69FBD4`), which also adds up the help messages (`screen + 0x2C84`). A on a row (`0x80BC5110`, `fn_1_64FABC`) asks the widget for the next value (`fn_1_69F940`) and keeps it; in Season, changing row 3 zeroes and greys rows 4 and 5, and row 4 does the same to row 5 (unless `screen + 0x2DEC`); in Controller, row 1 is the controller type and the other rows' value names come from `lbl_1_data_158288[controller][row]` (3 = the value as it is). **For a new Season row**, in principle: Season's count at 15, entry 14 of `lbl_1_rodata_42240` (value set and name picture) and, for numbers, a value set with their pictures.
  - **RETIRE AGE row in the recomp** (9 Dec 2026, `hle/mlb/options_row.cpp`, games past 10 seasons): Season's count at 15, entry 14 = {14, set 26, our name}. Set 26 does not exist (`sets[26]` falls on the first word of the counts, `0x80E98DB0`), so its count, next value and draw are native; the draw calls the original `0x80C15240` with `sets[26]` briefly pointing at our own `{color, picture}` table, because after setting the picture the original applies the value's **color** (`0x8001E624`, palette `+0x408[color]`; in set 1 color 0 is OFF's orange and 1 ON's green) and **place** (`0x8001A778`). The pictures are painted in the atlases' free part (x ≥ 640; the names atlas is filled with color 3, the values one with 0) from digits and capitals of the text font sheet (C4 512 × 1024, at `0x96EAB300` with a **128 MB** MEM2: searching only up to `0x94000000` misses it). In the pack each picture is a **`0x1C`-byte quad followed by its `0x2C` SURF** (the SURF's `+4` is its size); a copy without the whole quad leaves garbage at `+0x18` (texture index) and the draw takes `list[1]`, which is the adjacent palette list: `GXInitTexObj` with width 0, height 256 and format 2 (the palette header) and the device is lost. The game's names are stored about 1.5 times narrower than they show. The cursor list reaches the 15th row by itself (left column, scrolling). A keeps `cur[tab][cursor] = widget + 0xE8` (`screen + 0x2B98 + tab × 0x48 + cursor × 4`).
  - **Season decomp for mods** (9 Dec 2026, private decomp repo; fn_1_X = `0x80575654 + X`). At 100 %: the retirement pick `0x80B97624` (`fn_1_621FD0`), the day start `0x80B5C4D4` (`fn_1_5E6E80`), each Season game's setup `0x80B6F00C` (`fn_1_5F99B8`) and OPTIONS' A `0x80BC5110` (`fn_1_64FABC`); the calendar month `0x80B9C4C0` (`fn_1_626E6C`) is at 99.1 % (register allocation only) and the OPTIONS build `fn_1_650618` at 98.5 % (it depends on the `.rodata` of the unit's earlier functions; frame 0x230 against 0x220).
    - **Retirements:** table `0x80E8E7A0` = 2 rules of 24 bytes {group, minimum age, sort key, maximum value, roll 1, roll 2}. Object: `+0x38` candidate list (its virtual +8 gives the count), `+0x3C` retired list, three arrays of 32 per-team counters at `+0xDC` (total), `+0x15C` and `+0x1DC`, filled by `0x80B9759C`. Eligibility: `0x80B97830` needs `+0x15C[team] > 9` and `0x80B97880` needs `+0x1DC[team] > 1`. `0x80B97294` = (`0x80B972BC` >= 0), and `0x80B972BC` is a roster margin: 500 - (sum of the rosters + 70...). The age comes from the player object's virtual +0xC.
    - **Day start:** events 4 and 13 create task `+0x3C` (`0x80B57A20`); 24, only with season index < cap - 1 (`lbl_1_bss_2096C[0]`), task `+0x38` (`0x80B3C430`); 11 resets systems and creates `+0x40` (`0x80B96BB0`, started through its virtual +0x20); news for events 1-10 and 12 through `0x80B41D84` (table `lbl_1_rodata_3D918`), 13-17 through `0x80B41E88` (`lbl_1_rodata_3D944`) and 12 also through `0x80B427D8`; 55 is the September rosters (`0x80B8CC80`).
    - **Season game** (`*lbl_1_bss_23118`): `+0x04` u16 team A at home, `+0x10` DH (byte = `0x80BA1D2C(home) == 0`), `+0x13`/`+0x14` teams A and B, `+0x18`/`+0x19` sides, `+0x1F` stadium = `0x80B73B04(home)`, which `0x80B6F00C` overwrites with 0x21 (`org03`) or 0x25 (`ml01`) at random in spring training (`0x80B4CD70()`: March 1 to 18); in `+0x14C`, bits from the top: 9, 10 and 13 from three queries, 11-12 = `0x80BA22B4(date, home)`, 16-18 = 0 on event 7's day and 3 otherwise, 22-23, 24 and 27-28 from three more; the rest 0.
    - **Calendar:** `0x80B9B5F8(cell, label, rival, flag)` sets the day's label; the month greys what comes before the start (queries `0x80B4AA38` and `0x80B4A8F4`) and draws each day one of three ways (off-season: months < 3 or > 10; past day; day to play). The official schedule (`0x80B97EA4`) walks 245 days x 16 slots with `0x80B98240(day, slot)` and writes each game with `0x80BA0E00(0x80B73DF4(day), slot, buffer)`. The standings (`0x80BAF2B4`) pad to 32 with 0x2C (empty team); league and division ranges from `0x80BA2510` / `0x80BA25DC`. Those three (and `0x80BB1764`, Arrange teams) use STL-like containers: they need declaring for the decomp.
- **Season mode menu:** on the left, seven buttons: Daily Progress, Practice, Management, Commands, MLB Data, System, Exit; on the right, the division standings. At the top, the team, the date, players in MLB and AAA, owner points and total salary. At the bottom, the help bar: Start (help), Y (schedule), R (history), Z (switch info).
- **MLB Data:** tabs «◄ 2008 ►» (the year, changed with L/R), All-Time/Career and Honors. Within a year: Player Stats (Season Stats, Player Records), Team Stats (Team Stats, Team Records), Schedule (Standings, Matchup Chart, Postseason) and Roster (Player List, Transactions).

### State, date and year

- **State:** `[0x8104B5A8]` points to the season state. +4 holds today (u16, day of the year from January 1: 0x54 = 3/25), +6 the previous day and +8 the **year index** (signed byte; year = 2008 + index). `0x80B74BCC` reads the index, `0x80B4A888` returns the year, `0x80B74BA4` sets it and `0x80B74BB4` adds 1.
- **Season mode or MLB Life:** both point `[0x8104B5A8]` and `[0x8104B59C]` at their own block. The first player id tells them apart, the u16 at `[0x8104B608]`: 7001 in Season mode (`0x80C48344`), 9001 in MLB Life (`0x80A556E0`). `0x80C0C50C` also reads the number of seasons (through `0x80BA0878`, into `[0x8104BA2C]`) when the mode starts, before the 7001 is written.
- **Year spans:** day ranges at `0x80D2A700` (8 bytes each: first and last day of the year). Ranges 17 to 28 are the months; `0x80B4AA38` returns today's month. Season ranges: regular season 3/19–10/01, postseason 10/02–10/31, off-season 11/01–2/14. Event days at `0x80D2A7F0` (u32 per event; event 57 is 11/01).
- **Day of the week:** `0x80B4DADC` computes it with a formula from year, month and day, so it also works for years after 2017.
- **The year on screen and the calendar:** `0x80B4A888` (2008 + index) is always called (53 sites). `0x80B4A730` (a date's year, at least 2008), `0x8087B668`, `0x8087E224` and `0x80ADC620` (2008 + the year picked in a selector) add 2008 or 2007 to the index without it. The calendar uses the 2-digit year, index + 8 (`0x80B74C00`), which the translator copied into 32 functions; ten of them (`0x80B4AEE4` to `0x80B4CB84`) clamp it to 8..28 before the day-of-week formula (`li 28` and `cmpwi 28`), and the clamp only guards the formula. A function replaced in the runtime is no longer copied into others (the translator does not inline what has a native replacement).
- **Event dates and the calendar's year** (October 20, 2026): the dates of the season's events (`0x80BAFB8C`, `0x80BAFCC4`, `0x80BAFE40`, `0x80BAFFE8`, and `0x80A38494`) use the season of a date (`0x80B4A7DC`) + 8, not `0x80B74C00`: 13 more year sites (`tools/season_cap_sites.py --years` finds them: `addi r3, 8/2007/2008` right after a call that returns the index). The calendar's title (Y) is a picture: `0x80B9D450` (screen, index, month) sets the year's from a table of 20 (`0x80E8EB40`, 2008–2027) and the month's (`0x80E8EB90`) through `0x8001DFB8` (pane, 1696 = `season_schedule.pack`, picture). Each picture is a `SURF` of `0x48` bytes in the pack, 2007 to 2028 in a row, with its 86 × 37 rectangle in a 512 × 512 C8 atlas. The pack is loaded into MEM2 when the calendar opens. With archived years a native sets the real year's picture up to 2028 and, past 2028, repaints 2007's (which Season mode never shows) with the year made of the game's pictures by cells: "20" from any year, the units digit from 2010 + d, and the same digit one cell (19 columns) to the left for the tens. Tested: April and May 2029, March 2030, and March 2008 with 10 seasons unchanged. Found with a read watchpoint on the index while the calendar opened (the only new read: `0x80B9C034`). The year tables at `0x80D29D18` (1998–2028) and `0x80E65DC4` are not the title.

### Game schedule

- **Game schedule** (October 20, 2026; translated code, memory dumps and saves): a table of 245 days × 16 slots of 16 bytes at X + 10192 (62,720 bytes), stored in the save (file 0x2B8C8). Day 0 is March 1 (day of year 60). `0x80BA0444` (base, day of year, slot) gives the slot: base + 10192 + (day − 60) × 256 + slot × 16, or 0 outside the 245 days. Each game: u32 home, u32 away, u32 start time in Eastern time (hours × 400 + minutes × 4: 13:05 = 0x1464; once played it holds other data), u32 flags (`0x8000` = night game: set on every game starting at 18:00 or later and on none before; in 2008 the rest is `0x00A06700`). Empty slot: teams 44 and 44. The 2008 All-Star Game (7/15, day 136) has teams 33 and 37.
  - **Team numbers** (by division, in 2007 final standings order; found by comparing each team's game days with the real 2008 schedule, 0.98 to 1.0 match for all 30): AL East 0 BOS, 1 NYY, 2 TOR, 3 BAL, 4 TB; AL Central 5 CLE, 6 DET, 7 MIN, 8 CWS, 9 KC; AL West 10 LAA, 11 SEA, 12 OAK, 13 TEX; NL East 14 PHI, 15 NYM, 16 ATL, 17 WSH, 18 FLA; NL Central 19 CHC, 20 MIL, 21 STL, 22 HOU, 23 CIN, 24 PIT; NL West 25 ARI, 26 COL, 27 SD, 28 LAD, 29 SF.
  - **2008 is the official schedule:** 2,431 games (162 per team plus the All-Star Game): the schedule published before the season, without the changes from postponements (212 of the 245 days have the same number of games as the schedule that was played; the rest differ by postponed games). It starts with Athletics–Red Sox in Tokyo on 3/25 and 3/26 (12 and 0; Oakland was the designated home team) and Nationals–Braves on 3/30 (17 and 16).
  - **Later years are generated by the game:** on the step to 1/1, `0x80B4E564` calls `0x80B97D68`, which empties all 245 × 16 slots (`0x80BA0DAC`). `0x80B97DC4` builds the schedule: it empties it, checks `0x80B97E08` and, when it returns 1, calls `0x80B97EA4` (loads the official schedule from REL data at `0x80E8E8B8`, which is not stored raw), and when it returns 0, `0x80B98320` (the generator, which uses the days of the week); then it calls `0x80B98294`, `0x80B73E2C` and `0x80B9890C`. `0x80B97E08` returns 1 only with year index 0 and all six divisions equal to the table at `0x80D29060`: the official schedule only applies to 2008 with the original divisions (a new 2008 game loads the official one, confirmed with the log of the patch below). Generated schedules have 2,491 games (166 per team; about 60 carry other flags, `0x00A40000` and similar) and change every year (2009 and 2027 share only 7 pairings). Skipping the generation day with the date leaves the year without a schedule (test saves from 2017 to 2020 with 0 games).
- **March exhibition games:** they are not in this table. The calendar (Y) marks March 1, 4, 13 and 18, 2008 as «EXHIBITION» although the table is empty on those days; they come from the season's events.
- **Schedule from a mod** (October 20, 2026; patch `wiicompiled-season-schedule`, `runtime/src/hle/mlb/season_schedule.cpp`, format in `docs/en/mods.md`): a native replacement of `0x80B97DC4` makes the same calls and, between the fill and `0x80B98294`, replaces the games with those of `schedule/<year>.csv` from the first enabled mod that has it. It keeps the game's All-Star Game on its day and the empty slots as the game left them. The new games carry 2008's flags (`0x00A06700`, plus `0x8000` from 18:00).
  - **Verified in-game:** a new 2008 season with the 2026 schedule as `2008.csv` (`tools/season_schedule.py`). On 3/25, Giants–Yankees is played at AT&T Park (2026's opening game), that day's «Game Results» has only that game, and in the March calendar the Yankees play on the 27th and 28th in San Francisco and on the 30th and 31st in Seattle, as in 2026. Log: `[season] schedule 2008: 2429 games from mod "…" replace the official one (1 dropped: more than 16 on a day)`; the one that does not fit is from 9/25/2026, which has 17 games.
  - **The tool reproduces the game's schedule:** with MLB's API response for 2008, `tools/season_schedule.py` gives 2,429 of the official table's 2,430 games on the same day (one moved by a day in the published version; the CSV also has the White Sox–Twins tiebreaker) and the same time for 2,249.
- **The All-Star Game** (October 21, 2026; patch `wiicompiled-season-studio`): `0x80B98294` puts it after the schedule, in slot 0 of the day `0x80B4CA10` works out (its only caller): the third Tuesday of July of the year (7/15 in 2008 and 2025, 7/21 in 2026), with the teams of `0x80B3BBCC` (year index) written by `0x80B72B8C`. The slot comes from `0x80B7385C` (day of year, slot). With a real schedule that overwrote a game when that year's break was not on the third Tuesday: in 2026 (real break 7/13 to 7/15) a Guardians–Twins game of 7/21 was lost, leaving 2,429. The real All-Star Game is played on the second or third Tuesday of July (Wikipedia, list for 2002 to 2026: 7/9 to 7/19), the day after the Home Run Derby, with no games Monday to Wednesday; the game's third Tuesday is right in 9 of 24 years. A native replacement of `0x80B98294` does the same with the game's schedule; with a mod's schedule it puts it on the second day of the nearest run of days without games (three weeks each way; `AllStarBreakDay` in `season_schedule.h`), so it follows the break even when the game moved the season a few days: in 2026 on 7/14, in 2009 (moved 5 days) on the game's 7/9, in 2025 (moved 1 day) on the game's 7/16. Simulated with the real schedules of 2002 to 2026 (not 2020): all 24 years land on the real All-Star Game's day, moved as the season is, with no games that day. The 15/15 generator puts its break around `0x80B4CA10`'s day. Checked in game: a new 2025 season with a mod (`start_year = 2025`, `2025.csv` and `2026.csv`), the date set to 12/25 and «Daily Progress» to 1/1/2026: the game loads `2026.csv` (2,430 games, 162 a team, Houston in the AL West) and puts the All-Star Game on 7/14. On the year change the game shows «0/0/<year>» in the 1/1 financials message also without mods: it is the original game's.

### Year rollover and number of seasons

- **Year rollover:** `0x80B4E564` runs when a day passes; when the new day falls in January it adds 1 to the index and sets up the new season (`0x80B962E8`, `0x80B71B1C`, `0x80B97D68`). It can be triggered without playing: from the off-season menu, day = 12/25 and «Daily Progress» goes to 1/1 of the next year («These are last year's financials»). Checked from 2008 to 2009 and from 2009 to 2010.
- **The 10-season cap is a variable:** `[0x8104BA2C]` = 10. It is read by `0x80B40580`, `0x80B4065C` (seasons left, on screen), `0x80B4DB78`, `0x80B50948` and `0x80B5C4D4`, which compare the index with 10 − 1. There are also fixed compares with 9 or 10: `0x80BB4A40` (at 9, message 141), `0x80BF24B4`, two in `0x80BF4BD4` (message 140), `0x80C0CB54`, `0x80BECF40` (year list) and `0x80C0D4F8` (10-year loop of the finances).
- **The fixed compares, instruction by instruction** (`tools/season_cap_sites.py`, which looks for `bl 0x80B74BCC` followed by a `cmpwi` with 9 or 10 in the loaded code): `0x80BB4A6C` (index == 9, message 141), `0x80BF2530` (index < 9, calls `0x80BF619C`), `0x80BF51BC` and `0x80BF52D0` (off-season events when index < 9), `0x80C0CC0C` (index < 10). There are also two 10-year loops on a counter: `0x80BECF8C` walks a UI list with 10 slots (`obj + 11184`, 4 bytes each; it cannot simply grow) and `0x80C0D584` initialises the 10 finance years.
- **End of season 10** (tested with the index set to 9 and the date to 12/25): moving to 1/1 takes the index to 10 (2018 on screen), then the farewell («Take care, now»), the summary of standings, awards and postseason (empty, since it reads year slot 10), the credits, «Save as Arrange Team», and a save. Loading that save replays the ending. It does not come earlier with 10 or 20: 11/01 of 2017 (index 9) only brings the awards and retirements, and the ending comes with the move to 1/1 (tested).
- **Finished save:** bit 0x20 of `[state + 0x104]` marks that the mode ended; a save with it replays the ending on load (tested by setting it in a 2019 save). `0x80C0D438` reads it, but the load-time check goes another way. The save has a checksum: changing that byte in the file makes it «corrupted».
- **Up to 20 seasons** (patch `wiicompiled-season-cap`, launcher option): `0x80C06534` (returns 10) gives the number of seasons, which feeds `[0x8104BA2C]`; the five fixed compares go through the runtime (the translator's `translation.immediate_overrides`); the per-year finance functions (`0x80C0D614`, `0x80C0D658`, `0x80C0D6D0`, `0x80C0D758`, `0x80C0D818`, `0x80C0D85C`) are replaced and keep years 11 to 20 apart; the finished flag of an earlier ending is cleared in memory once, right after a Season save is loaded. The number of seasons is fixed when a game starts or loads (the option, or a save already played with 20: it carries our tail or is past index 10), never from the live index, which passes 10 on its way into the original ending. With 10 the finances always go to the original addresses. Tested: 2016 → 2017 → 2018 without the ending, menu and weekdays of 2018 and 2019, ending after season 20, the original's finished save continued in 2018, and with 10 everything as before.
- **No season limit** (option "No limit", `[season] max_seasons = 0`): the game keeps its 20 years of tables. At the 1/1 rollover after season 20, `0x80B74BB4` (index + 1, called by `0x80B4E564`) does not add: every per-year table moves down one year, the oldest year goes to the save's tail (about 34 fit; then the oldest is dropped) and a year offset, also in the tail, makes `0x80B4A888`, `0x80B74C00` and the year sites give the real year. Weekdays follow the real year (tested: Saturday 1/1/2028, Monday 1/1/2029, Saturday 1/8/2028). Each table's new slot is left as an unplayed year: qualifiers at 44, series without teams or wins, the standings' row 20 (never played), the year's team that left, and finances and records at zero. "Annual Results" shows the last 10 years; title pictures exist only for 2008–2017 and other years have none.
- **One season simulated with "No limit"** (2029, from the 2027 save + 2): exhibition games by Fast Game (pause > FAST GAME > Z, about 12 s a game), the regular season by the calendar (Y, pick the month's last day, "Skip to the end of …?": a month in about 20 s), the postseason and World Series by Fast Game. Right: weekdays, weekly MVPs, All-Star voting, the draft, the final standings (162 games), the postseason bracket, the 1/1/2030 report (income 114,461 P, balance +37,281 P, no tax), 2029's "Annual Results" after the window moved (2010 archived), and save and load in 2030 (offset 3, 3 archived years).

- **A season pack's start year** (October 20, 2026; patch `wiicompiled-season-start-year`, format in `docs/en/mods.md`, "Season packs"): `start_year` in an enabled mod's `mod.toml`. When the schedule is built at index 0 (a new game), the replacement of `0x80B97DC4` sets a year shift of `start_year` − 2008, added to the "No limit" offset everywhere the year is shown (`0x80B4A888`, `0x80B74C00`, the year sites and the calendar pictures); the luxury tax threshold follows the index. It travels in the save's tail, version 3 ("PPSEASON", u32 3, "No limit" offset, start shift, u32 flags with 1 = past season 10, then what version 2 had); version 2 still reads.
  - **The save's players:** Season mode keeps its own copy of the players, 1,500 records of `0xB0` at `[0x8104B59C]` + `0x3564` (ids 7001 to 8500; 1,209 in a game), at the same place in every dump from 2008 to 2028. The age comes from the year shown and the birth date (`0x80B861B0`: `0x80B4A888`, and the birth year, 11 bits from bit 1 of word `+0x80`, read by `0x8082B544`; then `0x80B05E2C` subtracts and adjusts by month and day). So, starting in another year, those players' birth year moves by the same amount.
  - **Retirements** (8 Dec 2026; a tester's save in 2022, index 14, with `local/analysis/retire/season_end.sh`, console traces and a write watchpoint): decided at the end of the season, between 10/31 and 11/1. An object with a state machine (`0x80B96C40`, steps through `0x80129758`) calls `0x80B97624(object, kind)` twice (from `0x80B96CD8` and `0x80B96D2C`), which picks with the table at `0x80E8E7A0` (24 bytes per kind; kind 0 = `1, 35, 31, 200, 80, 30`, kind 1 = `2, 38, 32, 200, 80, 30`). Per kind: filters with `0x80AFFFEC` (first value, probably batters or pitchers), keeps ages 35 (or 38) to 60 with `0x80AFE2A0(list, minimum, 60)`, sorts with `0x80B04398` (third value) and walks it with two `random(100)` rolls against 80 and 30, plus a cut at age < 45. **Cap:** `r30` = 5 or 3 depending on `0x80B97294()`; each pass stops once the counter exceeds it, and there are two passes per kind: **16 retirements a year** (measured the same at index 8 and 14: 16 players aged 38–53 and 45–59). Then `0x80B97004` walks the list (`object + 60`) and clears each record through `0x80B9710C` → `0x80B9587C` (the `0xB0` bytes zeroed). In long games the league ages: in that save, in 2022, the largest band is 40–44 (345 of 1,328), with 36 players aged 50 or more and only 102 under 25. A player over 60 never makes the list.
  - **Player growth and draft stars** (December 11, 2026; byte-matched decomp of `fn_1_5FB3F0`, `fn_1_688128` and, at 99.15%, `fn_1_644F18`, plus dumps of the tester's save). Abilities in the 0xB0 record (big-endian bits): contact 0x357/4, power 0x360/8, speed 0x368/4, arm 0x36C/4, fielding 0x370/4, error 0x374/4, pitch speed in km/h 0x3C6/8, control 0x3CE/8, stamina 0x3D6/8; main position 0x2F6/4 (`fn_1_66E8`, 1 = pitcher). **Stars (potential):** a 3-bit rank in word 4 of table A, bits 20-22 as a hitter (`fn_1_62A9A8` `0x80B9FFFC`, set by `fn_1_62A9D0`) and 17-19 as a pitcher (`fn_1_62AA08` `0x80BA005C`, `fn_1_62A970`). Given when the draft class is made (`fn_1_5E10F4`) by `fn_1_5E1700(age)`: 30+ → 0; 28-29 → 0/1; 24-27 → 0-2; 21-23 → 0-3; 20 or younger → 0-4 (4 at 5%). The draft row (`fn_1_644F18`) lights `rank + 1` of its 5 stars (rank 0 = 1 star), besides throwing/batting hand, age, skin and the 5-ability chart. **CPU growth** (`fn_1_5FB3F0(object, team)`, through `fn_1_5FB384` for every team but the user's, from `fn_1_5D8AD8` in phases 4-9 of `fn_1_5D53E4`): per roster player, score = stars + 2 if the `fn_1_4A40` bit + age (≤ 22 → 5; 23-24 → 4; 25-29 → 3; 30-34 → 2; 35+ → 1), then `random(sum + 1)`; sorted high to low, the top 3 with flag 0, or 4 or 5 with flag 1 (as `vf10(team)` > 0, = 0, < 0), go through `fn_1_5FB9B8` (`0x80B7100C`), which raises a single ability: `r = random(100)`; hitter: r < 40 → power + random(4), else the picker chooses among contact, speed, arm, fielding and error (+1, cap 15); pitcher: r < 25 → one pitch +1 level (slots 1-11, getter `fn_1_4E55DC`, setter `fn_1_4E5668`, byte `0x93+k`: 5 type bits and 3 level bits; cap 7, slot 7 cap 3; flag 0 the lowest level, 1 the highest), else r < 60 → pitch speed +1 km/h (cap 165), else control or stamina + random(4). Pickers `fn_1_5FBDA8` (flag 0, the lowest) and `fn_1_5FB698` (flag 1, the highest). **Three original bugs** (decomp, 99.6-99.94%: only symbol names differ): the pickers divide the ability by its cap in integers (0 or 1), so flag 1 picks an ability already capped or none (nothing rises for 60% of hitters and 40% of pitchers) and flag 0 always the first one below the cap; power, control and stamina only check < 255 and add 0-3 in a byte (253 + 3 = 0); slot 1 has no case and slot 12 is never tried. The recomp always fixes it (a `fn_1_5FB9B8` native): flag 1 = the highest ability below its cap, flag 0 = the lowest, additions capped, slots 2-12. **The user's team growth** (`fn_1_688128` on the object of `fn_1_688070`): every roster player (MLB and AAA) gathers points in 27 categories from two sources (`+0x2C58` and `+0x2C5C`, by flags 2 and 4 of `+0x2C60`); `fn_1_6882FC(stars)` gives, when his age is in his stars' band, a chance (0: 30-35, 10%→1%; 1: 28-33, 15%→3%; 2: 24-29, 20%→5%; 3: 21-28, 25%→10%; 4: 18-28, 35%→15%, linear) of multiplying one random category's points by 1.5; then `fn_1_68A530` adds the points to each ability and builds the results list, and `fn_1_68A46C` writes the values (`fn_1_685384`). In the season-end dumps (10/31 → 11/8) only players of 37 and over go down, and nothing changes at the new year: growth happens during the season.
  - **Contracts: salary, years and their limits** (December 11, 2026; code, dumps and the disc template; detail in `local/analysis/contracts/contratos.md`). In table A (0x18 bytes per id, `fn_1_5C22B8` `0x80B3790C`): **current salary** u16 at +0x02 (`fn_1_62A784`/`fn_1_62A7B4`), **asked or next salary** u16 at +0x04 (`fn_1_62A7D8`/`fn_1_62A808`; moves to +0x02 on signing, `fn_1_5C740C`), **years left** in bits 7..1 of word +0x0C (`fn_1_62A82C`, 128 or more stores 1; `fn_1_62A8E0`; `fn_1_62A880` takes 1 off at season end from `fn_1_60DCA0`, and at 0 the player renews in `fn_1_5D25F4`), service days at +0x06 (172 = 1 year, 516 arbitration, 1032 free agency). **Unit: thousands of dollars** (Santana 22,920, A. Rodriguez 27,000 × 10 years in the `season_stats_data.pack` template; minimum 390; luxury tax at `0x80D2F9B8`: 155,000, 162,000, 170,000 and +8,000 a year, no payroll cap), so the largest value is 65,535 ($65.5M). **The original's limits:** the user's offer dialog (renewal and free agents, `fn_1_6C46AC` `0x80C39D00`) offers 1-5 years (`li r4, 5` at `0x80C39D24`) and 390-30,000 (`0x80C39D40`), with a 1-digit years field (`li r5, 1` at `0x80C3A8DC`, `fn_1_6C4E80`); the renewal clamps to 30,000 (`fn_1_5C7868` `0x80B3CEBC`, with a `subfic`, and `fn_1_5C7348` `0x80B3CA28`); the raise band table (`lbl_1_data_150438` `0x80E894B8`, 6 rows {from, to, scale from, scale to}) ends at 20,000-30,000; the search filter (`fn_1_59E480`) at 30,000; MLB Life keeps its player's salary in $100 units capped at $30M (`fn_1_40145C`, `lis 5` + `subi 0x6C20` at `0x80976C00`/`0x80976C04`); the CPU signs 1-5 years (`fn_1_5CAF2C`, 6 fixed slots at object+0x92FC). The recomp opens them with the Season option **Contracts** (`[season] contract_years` / `contract_salary`; Original 5 years and 30,000, The Show 15 and 35,000, Modern 15 and 65,000): those constants go through the runtime (`immediate_overrides`), `fn_1_5C7868` is native with the configured cap, the last band row reaches the cap, and the CPU is unchanged.
  - **Office header, texts and the roster help** (December 11, 2026; code and packs, checked with screenshots; detail in `local/analysis/season-header/hallazgos.md`). **Header** (scene 212): object `fn_1_6912E8` (`0x80C0693C`, 0x150 bytes, at `menu + 0x2BD0`), filled by `fn_1_6923E4` (`0x80C07A38`); the counts come from `fn_1_6924C4` (`0x80C07B18`: level 1 MLB, anything else AAA) and are written with `fn_1_69208C`/`fn_1_6920A0` (`0x80C076E0`/`0x80C076F4`) into widgets `+0x10C`/`+0x110`; the "MLB" and "AAA" labels are 48 × 20 pictures of pack 0x7A's 512 × 256 C8 atlas (`si_member_mlb` uv (312,99), `si_member_aaa` uv (360,99)); there is no room for more lines. The recomp turns it with L (the office reads neither physical L nor R; L is read in `fn_1_657820` `0x80BCCE74`, run every frame of the menu, and the office bar, list 22 from its vt+0xE4 `0x80BCBDAC` and vtable `0x80E91B60`, gets "L Change": "Level Change" does not fit) between MLB/AAA and AA/A: numbers through the game's setters, labels by copying texels ("AA" and "A" are the game's "AAA" with one or two letters taken out). Z (`fn_1_656CFC`) only rotates the lower panels. The item's label ("MLB/AAA SWITCH", `tab_09` `0x4002A160` of pack 0x7A, 110 × 26 at uv (0,208) of a 256 × 512 C8 atlas) becomes "MLB/AAA/AA/A": original art (`tools/menu_label.py`) painted in the label's own palette colours. **Texts:** the description of Commands' first item is text 0x15:7 of `season_pawa_code.pack` ("Change MLB / AAA registration."), read by `fn_1_57CA8C(group, id)` (`0x80AF20E0`); the game's u16 encoding: "A" 0xDC, "a" 0xFC, "0" 0xCB, space 0, "." 4, "," 3, "/" 0x1E, "-" 0x1D, "'" 0x26, new line 0x1FFE, end 0xFFFF. **Help** (START/PAUSE): topics table `lbl_1_data_15ED20` (`0x80E97DA0`, a record {id, →titles, →bodies, pages} per topic); title `fn_1_68EA00` (`0x80C04054`) and body `fn_1_68EA24` (`0x80C04078`) per (topic, page); the page count is read by a leaf (`fn_1_68E9E8`, inlined by the translator) from the record's +0xC. The roster (264) is topic 21, with 2 pages; a page heading is `0xD02D 0x0060 … 0xD032`. The recomp sets 3 pages in the record and answers the 3rd ("About AA and A"). **Contract dialog:** the number boxes are painted in pack 0x8E1's buttons (512 × 256 C8 atlas: `button_salary` uv (0,0) with 5 boxes, `button_years` uv (0,45) with 1); the field only draws its digits right-aligned, 20 px each (`fn_1_57B5B8`); with 10 years or more the recomp copies two of the salary's boxes into the years button and moves its text 8 px.
    **In the recomp** (patch `wiicompiled-season-retire`, `hle/mlb/season_retire.cpp`): with 10 seasons, the original selection. With 20 or no limit (MLB Life too, through the same option), the same selection natively with the game's functions, plus: per-pass cap ×4 (20 or 12), candidates up to 99, and every eligible candidate `[season] retire_age` or older (45 by default) retires with no rolls or cap. Eligibility (`0x80B97830` batters: the team has more than 9 at `object + 348`; `0x80B97880` pitchers, `+ 476`) is kept, and each retirement takes one off the counts, so no team drops below its minimum. Measured with the same save: 218 retirements in 2022 (166 aged 45 to 59 by age, 52 aged 37 to 44 by rolls) against 16; only 8 aged 45 remain, still 44 on 11/1. The draft of that season (whether it refills the vacancies) is still to be checked.
- **Draft** (9 Dec 2026; tester's save, 6/14/2022, with save states, coverage and traces): on 6/14 the game opens the DRAFT screen (scenes 233/234; the board is `fn_1_647118` and `fn_1_644DEC`). Coverage of the draft day against the May skip: 1,079 draft-only functions. The class is **generated at random during the draft** (on the morning of 6/14 the new records are still empty and two runs give different names): `0x80B56748` (`fn_1_5E10F4`, called by `fn_1_5E09B0`) rolls `random(5)` and `random(70)`, builds each player with the generator `0x80B7519C` (`fn_1_5FFB48`), adjusts it with `fn_1_5E1324`, inserts it with `fn_1_61FCBC` / `fn_1_61FFB4` and registers it with `0x80B9FFC4` (`fn_1_62A970(id, 0, 0x3E24)`); the id goes into a table through `0x80B01AB0` / `0x80B02078`. The CPU picks with `0x80B56288` (`fn_1_5E0C34`, which calls `fn_1_5E0E38`) and the pick is committed by `0x80B57160` (`fn_1_5E1B0C(manager, id, team, ...)`); the automatic draft is `fn_1_5E0A50`. In 2022, **56 players** came in (records from index 1029, ids `0x1F5E`..., born 1997 to 2002; each with a star potential and a one-line bio on screen). The same generator is used by `0x80975728` (`fn_1_4000D4`) and `0x80A34F50` (`fn_1_4BF8FC`), and the insertion also by `fn_1_4C33E8` (MLB Life). Consequence for retirements: with about 56 newcomers a year, 2022's 218 retirements under the long-game rule empty the league.
  - **How the class is generated** (decomp, 9 Dec 2026; `fn_1_5E1700` at 100 %, `5E1F10` 98.7 %, `5E2058` 98.6 %, `5E10F4` 97.6 %, `5E18F8` 96.5 %; the rest read through m2c). `fn_1_5E09B0` only generates with the DRAFT option on (`gen+0x36`). **70 prospects a year** (`li r5, 0x46` in `fn_1_5E10F4`). Positions: 4 groups weighted at `0x80D284B0` (pitchers 45 %, catchers 10 %, infield 25 %, outfield 20 %), each ±10 % at random (`fn_1_5E1A2C`); within a group 1B/2B/3B/SS and LF/CF/RF in turn (`fn_1_5E1810`). **Tier** 0 (worst) to 4 (best) weighted by **season index** (`[0x8104B5A8]+8`; 5 floats per year from `0x80D284C0`): year 0 = 20/25/35/19/1, years 8-9 = 0/5/15/70-71/9-10; **there are only 10 rows**: from index 10 it reads past the table (per the decomp, zeros: an even split). MLB Life uses the index / 2. Abilities at random between a minimum and a maximum by position and tier (batters `0x80D29260`, 7-byte rows, index position x 10 + tier x 2; pitchers `lbl_1_rodata_3E650`, 11-byte rows; speed 80-170 km/h); position aptitudes in `lbl_1_rodata_3E808` (7 for the main one, 2-3 for neighbours). Potential = 5 - tier + an age adjustment (`fn_1_601F6C`: under 20 +0..4, 20-21 -1..+3, 22-23 -2..+2, 24-25 -3..+1, 26+ -4..0), 1 to 5. Age 19-28 weighted 3,4,5,6,7,6,5,4,3,2 (`lbl_1_rodata_3E368`, base 19 in `fn_1_600B4C`). Nationality from {1,2,6,7,8,9,11,10,3,0} weighted {2,1,1,6,4,3,2,1,2,40} (`+0x1B0`/`+0x1D8`; 0 comes out 65 % of the time), which picks the name pool (`fn_1_862DC` / `fn_1_860C4`, no repeats). 0-4 special abilities (`random(5)`, per-position tables `lbl_1_data_154530`...`154630`). 1 in 70 goes through `fn_1_5E1324` (specialist: one ability in the best tier's range). Likely original bug: the pitcher type gets the weight (50/20/30) instead of the index, so no drafted pitcher gets the role aptitude 7. **Draft:** 2 rounds of as many picks as teams (`fn_1_5E1EA8`, `cmpwi r0, 2`); the CPU looks for a pitcher or a batter by what the team lacks (`fn_1_5B6134` / `5B62D0` / `5B6544`), takes the best available and widens the search with rosters under 30 / 38; `fn_1_5E1B0C` assigns team and contract. Draft entry: 8 bytes from `manager+8` (id at +0xC, team at +0x10). Player record: `+0x5C` bits 6-9 main position; `+0x80` bits 1-11 birth year, bits 15-17 (batter) / 12-14 (pitcher) potential; `+0x84` month (bits 28-31) and day (23-27); `+0x8C` bits 13-17 nationality; abilities at `+0x6C` (batter) and `+0x78` (pitcher). `fn_1_5FF578` gives the season index; `fn_1_295F80` the mode (`bss_23118+0xD`, 11 = MLB Life).
  - **Draft limits and the 1-10 round version** (9 Dec 2026; static analysis and patch `wiicompiled-season-retire`, `hle/mlb/season_draft.cpp`). The manager (`[object + 0x35FC]`, 0x2CC bytes of the MEM1 heap, `0x80B56718`; constructor `0x80B56658`) holds 70 entries of 8 bytes from +0xC (id u16, team s32; 0x20 = none), the board u16 [2][32] at +0x23C, round +0x2BC, pick +0x2C0, the user's picks u16 [2] at +0x2C4 and their count +0x2C8. `0x80B5732C` empties it; `0x80B56748` writes the class itself (70 by `li r5, 0x46` at `0x80B567A0`); `0x80B57140` gives an entry, `0x80B57150` the board, `0x80B57160` makes the pick (contract through `fn_1_46A63C` / `fn_1_6206C8`, and records it; it returns the new pick, which the screen uses), `0x80B57318` the round, `0x80B574FC` the end (pick >= teams and round >= 2, `cmpwi r0, 2` at `0x80B5752C`), `0x80B57554` a user pick. The screen (scenes 233/234) only knows round 0 (first), 1 (last) and 2 (over): it reads the board with `0x80B57150(i)` in the first and `(i + 0x20)` in the last, and its prospect list has 70 rows with each one's details in a static 70 x 0x70 array (`lbl_1_bss_209F0`, used only by `fn_1_646354` and `fn_1_644F18`). The Season player table holds 1686 records (capacity 0x696 in `fn_1_6D2CF0`; ids run 7001-9000 but no record lies past 8686; MLB Life: 1498, ids 9001-12000); a record is free when `fn_1_4E5EF0` says so (`+2` = 0xFFFF or the top 4 bits of `+0x50` at 0); a new record comes from a free-id list (`fn_1_61FD00`, which gives id 0 when it is empty); each team has 44 slots (`fn_1_6210CC`). **The recomp's version**, past 10 seasons: the manager is allocated larger and its new part (after the 0x2CC bytes, marked "DRFT") holds up to 320 entries, a 10-round board, 10 user picks and this draft's rounds; the class has `max(100, rounds x teams + 10)` prospects (fewer when few records are free, and then only `prospects / teams` rounds are played), made in chunks of 70 with the original function (the immediate at `0x80B567A0` gives the chunk size) and copied into the new part; entries are handed out in a view order (the available ones first, rebuilt when each non-final round's list is made), so the 70-row list always shows players to pick; the CPU's lists (`0x80B561AC`, its walk through the immediate at `0x80B56228`) hold them all; the original pick runs with the round and user count its object can hold and the runtime records the real ones; the screen gets 0 until the last round, 1 in the last and 2 when it is over. Tested on the tester's save (6/14/2022): 130 prospects for 4 rounds (248 free records); the draft ends and returns to the menu with 120 picks (30 per round), all distinct and with a team (log line `[draft] over`). The 3rd and 4th round labels: next entry.
  - **Draft round labels** (9 Dec 2026; disassembly and a dump of the screen). The screen has two board pages (objects at screen +0x2BF4 and +0x2BF8, made by `fn_1_6797B0` with the page index; `+0x2BB4` says which one shows) and turns to the second one only once, for the 2nd round (`fn_1_646F74`; afterwards, with `+0x2BB4` = 1, it stays), so past 2 rounds the 3rd and 4th would read "2nd". The page setup (`fn_1_679C74`, method +0x3C) sets its label with `fn_1_542CA4(object + 0xE0, 0x369, {0x40000690, 0x400006D8}[page])` and its banner with the layouts `0x400000C8` / `0x400000CC` (+0xE4 / +0xE8). All of it lives in pack 0x369, in a 512 x 512 C8 atlas (palette after the texels): banner ordinals "1st" `0x400004AC` and "2nd" `0x40000464` (154 x 62), "ROUND" `0x4000041C`, pills `0x40000690` / `0x400006D8` (82 x 30); free texels at x 154..462 y 395..457 and x 0..200 y 460..512. From the 3rd round the runtime paints the round's ordinal there, "3rd" to "10th" (banner: original pictures from `tools/draft_ordinals.py`; pill: the "2nd" pill with its ordinal replaced) and points the texture coordinates of the second page's pictures' rectangles (`0x40000464`, `0x400006D8`) at it; in rounds 1 and 2 they get their own back. It does so when the round is read and in the done check (`0x80B574FC`), which the screen calls right after moving the round on and before the banner shows. Colours: the banner and pills show in other colours than the atlas palette has (orange instead of pink; blue instead of green), because only the entries those pictures use are recoloured; the new ordinals are painted with those same entries.
  - **Prospect ids and the board page** (10 Dec 2026; disassembly and the tester's save). Every new player takes its id from the Season data's list of free ids (`fn_1_62B680` = `0x80BA0CD4` returns the data; `+4` is the list's count; `fn_1_61FD00` pops the last one and gives id 0 when it is empty). The list is refilled by retirements, not by the table's empty records: the tester's save had 186 free ids with 248 empty records, and a class of 208 left 22 prospects with id 0 (broken name, "PR", age 2022). The runtime asks for at most `free ids - 20` prospects, drops any that come out with id 0 and plays `prospects / teams` rounds. The screen also takes the round (`0x80B57318`) as its page index (`fn_1_647118` writes the pick into page `[screen + 0x2BF4 + 4 x round]`): the runtime gives 0 in the 1st round, 1 from the 2nd and 2 when it is over, and 0 until the last round only while the screen builds its list (`0x80BBB9A8`, where 0 means "with each one's details").
  - **Rosters, the free-agent pool and free-agent retirement** (10 Dec 2026; disassembly, study in `local/analysis/player-table/estudio.md` and the tester's save). Each team has 44 slots of 8 bytes (`0x805F5554(team, slot)`; id = word >> 16, level = (word >> 14) & 3: 1 MLB, 2 AAA); `0x80642800(team)` counts the used ones (MLB and AAA together; team 0x20 = the free-agent pool, of 500). The draft class goes into the pool, and the game's pick (`0x80B57160`) puts the player in the slot its count names **without checking 44**: with a full team it writes into the next team. With the pool at 500 the game deletes the oldest free agent without giving its id back. The tester's save (6/14/2022) had 1597 players: 1206 on teams (about 40 each) and 303 free agents, most of them young. The value function `0x80AF9130(key, id)` (table `lbl_1_data_14BB40`, keys 0-46) gives key 2 = position (1 pitcher), 3 = salary, 23 = age; 31 and 32 are season stats (what the original retirement sorts by). **In the recomp:** the class is also bounded by `500 - free agents - 20`; a full CPU team at its pick lets go of its worst AAA player of 30 or more (lowest salary, then the oldest) through the game's deletion (`0x80B9587C`, which frees the slot and gives the id back) and picks; with no candidate, or for the user's team, it passes (id 0). When the draft ends, prospects nobody picked are deleted the same way. At the end of the season, with the first retirement kind, each free agent of 33 or more retires with 30/50/70/90 % (33/34/35/36+), times 0.6 if his salary is in the upper half of the players on teams and 0.25 in the top fifth; outside RETIRE LIMIT. Tested with 10 configured rounds: 5 rounds, 145 distinct picks, 35 AAA veterans let go (30-48), no team over 44; on 10/31, 6 of 12 free agents of 33+ retired.
  - **Level after a move and the roster slot** (10 Dec 2026; byte-matching decompilation of `fn_1_6209E8`, `fn_1_6206C8`, `fn_1_61FFB4`, `fn_1_62092C`). `fn_1_6209E8` (`0x80B9603C`), which after a move puts the player in MLB if he fits, checks the position group in the moved player's record instead of each slot's, so the "at least 1 of one group and 9 of the other" condition never holds: **a moved player always ends up in AAA** (a bug in the original game). **Fixed in the recomp** (`MLB_MoveLevel_80B9603C`, `season_draft.cpp`, always on): it counts each slot's own player, as the game means; a draft pick still goes to AAA, and the MLB room is capped at 25 because `fn_1_598A48` says 40 in September and the offseason and nothing in the game brings a team back to 25 at the season start (`fn_1_6CDC18` only promotes). Tested from 12/1 to 2/28 in the tester's season: 5 CPU signings to MLB (teams with 23-24) and 2 to AAA (with 25); `MLBPP_MOVELOG=1` logs them. In the 8-byte slot, bits 18-25 of the first word are the team (written by `fn_1_5F27D0`).
  - **Roster screens, trades and the CPU's roster fill** (10 Dec 2026; byte-matching decompilation). `fn_1_65D0CC` builds the release/trade list: one list with MLB and AAA, 0x18-byte rows with a byte = 1 when the level is 2; marked rows are released with `fn_1_620228` or moved with `fn_1_6203AC`. `fn_1_664194` fills the MLB/AAA assignment list (AAA yes/no; locked when the player is in a batting order or in the +0x50 list) and on confirm `fn_1_664398` writes level 1 or 2: **the main place to add AA and A**. `fn_1_672B34` builds the two batting orders of 9 from level-1 players only (0xFF in the pitcher's spot). `fn_1_620F14` swaps two slots: each gets the other player's id and data, ends up at level 2 and stores in its team field the team the player came from. `fn_1_6CDC18` (the CPU sets its MLB roster) takes two fixed groups of 9 slots of its lineup (`fn_1_5B7AC4`, `fn_1_5B7B38`), looks up each id and moves to level 1 with `fn_1_591848(slot, 1)` whoever is not; for new levels the places to change are that 1, the "not 1" comparison and the fixed 9s.
  - **Verified in-game:** with `start_year = 2026` and the 2026 schedule, the new season starts on «TUESDAY 3/24/2026», the 3/25 menu says «WEDNESDAY» and today's opponent, the Giants at 8:05 PM. Max Fried (31 in the test roster, made for 2025) shows as born 1/18/1995. Saved, game closed and loaded again, it is still 2026 (`[season] season 1 loaded; our tail, year offset 0, start shift 18`), the save list shows 2026 too, and an old 2018 save without a tail loads in 2018 without inheriting the shift.

- **DH in both leagues** (October 20, 2026; patches `wiicompiled-translator-store-overrides` and `wiicompiled-season-universal-dh`): the game rules are a block at `[0x8104E1D8]` (`0x8106D460` in the REL BSS); the DH is byte `+0x10` (getter `0x805F0F1C`, setter `0x805F0F0C`; many functions read it directly). Exhibition copies it from its settings screen. A Season mode game goes through `0x80B6ECA0`, which calls `0x80B6F00C`: it stores `(0x80BA1D2C(home team) == 0)` in `+0x10` with the `stb` at `0x80B6F210` (DH only when the home team is American League). `0x80B6EEAC`, another Season game setup, stores 1 or a `li r0, 0` at `0x80B6EF88`.
- **Two-way player, the "Ohtani rule"** (October 22, 2026; patch `wiicompiled-two-way-player`): a game's lineup is per team at `0x8103D090` + team × 12: {`+0` entries, `+4` players, `+8` groups}. Entries are 6 bytes: `[1]` roster index, `[2]` position (1 P … 9 RF, 10 DH), `[3]` on the MLB roster, `[4]` in the lineup, `[5]` batting order (0 for the P); 44 slots, `groups + 0x16` entries in use (40). Players are `0x2C` bytes per roster index (`+0xC` the record; record `+0x62` == 1 for pitchers). The groups block (`0x17` bytes, home team at `0x8106D563`) holds where the starters, bench fielders, bench pitchers and minor leaguers start and end; `0x808863E0` / `0x808866FC` rebuild it from the entries and `0x8088A090` sorts them (comparators at `0x80D11060`). Every lineup change goes through `0x80886C08` (team, i, j, sort), which swaps the roster indices of two entries: making the DH the starting P swaps them, so the old starter becomes the DH. The PITCHER screen works on a backup of 40 entries + the groups at `[screen + 0x2B30]` (filled at `0x8066CCA0`); B restores it (`0x8066CE48`, entries through `0x80886BBC`, groups through `0x805F10A4`). The native `0x80886C08` keeps the player in both entries and gives the displaced starter a new bench entry after the bench pitchers (41 in use), then lets the game sort and rebuild the groups; when one player is both, a swap that would list him on the bench drops that bench entry. The PITCHER screen's list (`0x8066D754`) offers every starter who is a pitcher (`0x80579DF8`, record `+0x62`) besides the P, so a DH who already starts was listed twice: a native `0x80579DF8` answers 0 for him when called from there (return address `0x8066D844`). The PITCHER screen's backup holds only 40 entries, so natives of `0x8066CD74` (backup the groups) and `0x805F10A4` (set the groups) also keep and put back the entries past 40: B after a change restores all 44 entries and the groups exactly (checked). Season mode keeps the same kind of 40-entry backup of both teams at `[[0x8104B7E0] + team × 0x1E24 + 8]` (`0x80B6BC64` saves, getting the groups through `0x805F1040`; `0x80B6C4E4` restores); a native `0x805F1040` keeps the extra entries when called from there. **Verified in Season mode** (new 2025 season, PowerUp+ roster, Dodgers at Wrigley): Ohtani made the DH in LINEUP, then the starter in PITCHER (he is #2 in the rotation); Yamamoto goes to the bench, the game played by Fast Game (pause › FAST GAME, then Z) ends 2–0 with CPU pitching changes (Wroblewski, T. Scott) and Ohtani still the DH at the end; the next game's lineup is the team's own again (25 entries, Rojas DH, Ohtani on the bench, no player twice). **Verified:** Dodgers (PowerUp+ 2025), DH on: Ohtani bats 1st as DH and starts as P, Yamamoto is in the in-game bullpen (pause › PITCHER) with no player listed twice, and Ohtani bats in his DH turn (seen by the user). A mid-game pitching change needs a reliever warmed in pause › BULLPEN for an inning (slots at `0x810541D8`, warm-up state at `0x8106D6EE`); not tested yet.
- **Two-way pitcher in MLB Career** (October 22, 2026; same patch): the in-memory player record keeps the main position at `+0x5C` (4 bits, 1 P … 9 RF) and an aptitude per position, 3 bits each from bit `0x2FA` (P, C, then 1B…RF from bit `0x300`; 7 the main one, setter `0x80A5B1F4`). MLB Life's creation never asks for more than one position; the Success S. Ohtani is "P RF" (RF 5). The "Select Fielding Position" panel (vtable `0x80E77830`) keeps its buttons at `+0xB44`, cursor at `+0xB6C`; its update `0x80A364E4` asks `0x805EF2F8` for A (return `0x80A36630`) and `0x805EF300` for B (`0x80A36688`); a cursor move or A calls `0x80A367A0`, which sets the main position with `0x8082C8C4`. A new career then sets the main aptitude to 7 at `0x80A210D0` and either keeps the rest (high school, `0x80A22554`) or fills them from a table by main position at `0x80D18EC8` (`0x80A233E8`). With the rule on, A on Pitcher asks again on the same panel for a second position; the answer gets aptitude 5. The panel's pictures are in pack 4003 (`0xFA3`), one 512 × 256 C8 atlas with a 256-colour RGB5A3 palette right after the texels: title 384 × 28 at 0, 0 (`0x400934E4`), buttons 138 × 30 three a row from y 28 (`0x40093550` + `0x48` each), then the short labels. While the question is up the atlas is repainted in memory from its own letters ("Select Second Position" from the title's own columns; "None" from "Second Baseman" over the Pitcher button's background, recoloured to the Pitcher label's palette entries) and restored afterwards; nothing of it is stored outside the running game. **Verified:** a new pitcher (High School, Red Sox) with Right Fielder as the second position has P 7 and RF 5 in his career record.
- **Automatic lineups with two-way players** (October 22, 2026; same patch): `0x80887900` (entries, players, 44, rules) builds a lineup on working copies (`0x808879D0` readies them, `0x80887C48` picks the starter, `0x80887F68` the fielders by the position order at `0x80D10E98`, the DH only when `rules[0]`, `0x808880FC` improves them, then the batting order from `0x80D10EA4` through `0x808881CC`); callers `0x80973664` (two places) and `0x80650B10` then sort (`0x8088A090`) and copy it to the game (`0x808869CC`). A player struct's `+0x24` holds a fixed position (bit `0x00800000`, position in `0x0F000000`). Unpacked records: `+0x62` main position, `+0x63`…`+0x6B` aptitude P, C, 1B … RF. A native `0x80887900` repeats it and, with the rule on and the DH in use, makes a two-way pitcher (main P and aptitude ≥ 4 in the field, or a hitter's batting: contact `+0x72` ≥ 5 and power `+0x73` ≥ 100; every other pitcher has 1 and 16, PowerUp+ 2025's Ohtani, P only, has 9 and 238) the DH when he does not start, or also the DH when he does (the DH moves to a free entry: an empty player, record `+0x51` == 0, which is what `0x808863E0` checks when rebuilding the groups; the caller's sort puts it on the bench). `0x808881CC` gives the batting order to the first entry of a player with a fixed order, the P one for a two-way starter: the order moves to his DH entry and the P one keeps 0. **Verified in MLB Life:** a new two-way pitcher (P, RF 5) on the Red Sox bats 9th as DH in his first spring training game and the game plays through ("In today's game, I broke my own bat"). **His start day verified in Season mode** (Dodgers at Wrigley, a pitcher marked two-way only for the test): Yamamoto starts at P and bats 1st as DH; the Fast Game goes to the 10th (1–0), he gets 4 at-bats and relievers come in without him losing the DH; on the other team a two-way pitcher who does not start bats 4th as DH. The lineup goes from 25 to 26 entries in use (the displaced DH on the bench) with nobody listed twice. **Verified by the user** with the unchanged PowerUp+ 2025 roster: in Season mode with the Dodgers, Ohtani bats as DH and on his start day is P and DH at once. Still untested in MLB Life on the day the user's player starts. MLB Life's training for a pitcher only offers pitching drills.
  - Found by comparing dumps with Exhibition's DH on, off and on again, and with watchpoints on the byte (`WIICOMPILED_DEBUG_WATCH`).
  - **The change:** the translator's `immediate_overrides` already covered `cmpwi`/`cmplwi`/`addi`/`li`; now a listed `stb` also stores its register OR the runtime's value (`expect: 0`, which keeps the original). With the option or with `dh = "both"`, both addresses give 1.
  - **Verified in-game:** Yankees at San Francisco on 3/25/2026 (AT&T Park). Without the option Fried and Verlander bat; with `dh = "both"` in the mod and, separately, with `[season] universal_dh = true` and no mod, Stanton and D. Smith are the DHs and the game plays to the end (Fast Game, 1–0). In Exhibition, with the DH off on its screen and the option on, the pitchers still bat.

- **A season pack's divisions** (October 20, 2026; patch `wiicompiled-season-divisions`): each team has a word at `X + 128 + team × 4` with its division in bits 31..28 (0 East, 1 Central, 2 West) and its league in bits 27..24 (0 American, 1 National, 2 the All-Star teams); `0x80BA1D2C` returns the league. `0x80B719EC` rebuilds the division lists from those words (`X + 256 + league × 4968 + division × 48`: u16 order keys, up to 7 u32 teams at `+16` and the team count in byte `+44`; read by `0x80BA1C64`). The per-year standings table (`X + 0x11CD0 + year × 336`; row 20 is the season under way) keeps 7 entries of 4 bytes per division and 21 per league, laid out by `0x80BAF2B4` (with `0x80BA2510`/`0x80BA25DC`) from those lists.
  - **Order matters:** a new game goes through `0x80BB0B78` (`0x80B86AE0`, `0x80B7AF8C`, `0x80BAF2B4`, `0x80BB0BE0`…) before building the schedule (`0x80B97DC4`). Changing the divisions in `0x80B97DC4` left the lists right but the standings with the old layout (the AL West showed an empty row, «Indians» with no logo). The native replacement of `0x80BB0B78` changes the words and calls `0x80B719EC` right before `0x80BAF2B4`.
  - **The game's editor (Custom League)** (October 21, 2026; patch `wiicompiled-season-custom-league`): Season › Start › Major League Mode › team. The screen's object has 42 slots of `0x24` bytes at `+0x2FD8` (7 per division, league × 3 + division): the team's code at `+0` (0 = empty), the league at `+8`, the division at `+0xC`; a copy of how it started at `+0x35C0`. `0x80BB8AEC` fills them from the game's league list (object from `0x80C12F20`, entries via `0x80C142A0`) and calls `0x80BB8FC4`, which also runs after each move (`0x80BB8CAC`). `0x80BB8FC4` is the check: each division needs 4 teams or more and the American League an even number; otherwise OK goes off (`0x80AB49C8` on `[screen + 0x3BC4]`) and, when odd, the message «There are an odd number of total teams in the League, please make it an even number» shows (virtual `+0x10` of `[screen + 0x3C78]`). On confirming, `0x80BB8994` moves the slots into the list and `0x80C14378` writes each team with `0x80C05ED0` → `0x80BA0794` and rebuilds the lists with `0x80B719EC`. With divisions other than the original ones, `0x80B97E08` returns 0 and the game generates the schedule.
  - **Team codes:** each team's word keeps in bits 23..8 a fixed game code (1..30, by division and alphabetical within it: 1 BAL, 2 BOS, 3 NYY, 4 TB, 5 TOR, 6 CWS, 7 CLE, 8 DET, 9 KC, 10 MIN, 11 LAA, 12 OAK, 13 SEA, 14 TEX, 15 ATL, 16 FLA, 17 NYM, 18 PHI, 19 WSH, 20 CHC, 21 CIN, 22 HOU, 23 MIL, 24 PIT, 25 STL, 26 ARI, 27 COL, 28 LAD, 29 SD, 30 SF). The Custom League slots carry the same code. **Confirming Custom League renumbers the teams** in the screen's order (league, division, slot): with Houston in the AL West, HOU becomes number 14 and the NL teams move up one. Quick Start keeps 2008's order (the numbers above). The runtime finds each team by its code (`TeamSlots`, `kCodeTeam` in `season_schedule.h`) for a mod's schedules, the 15/15 generator and a pack's divisions.
  - **What the runtime changes:** `0x80BB8FC4` has a native replacement that does the same but lets 15 and 15 pass with a pack's divisions or the 15 AND 15 LEAGUES enhancement. Called from the screen's start (return to `0x80BB8C44`), it first puts the teams in those divisions and draws them again (`0x80BB8E6C` per slot, `0x80BB8EF8` per division), so the screen opens on 15/15. The pack's or the enhancement's divisions only apply in `0x80BB0B78` while the leagues are 2008's: a layout confirmed in Custom League stays. Checked in game: the screen opens with Houston in the AL West, OK on and no message; confirming logs `divisions … not used: the leagues were set in Custom League` and the generator gives 2,430 games, Houston (number 14) playing 13 against each AL West team and Yankees–Mets 4. With Quick Start the order stays 2008's and the matchups are the same.
  - **Verified in-game:** a pack with `al_west = ["HOU", …]` and the 2026 schedule. Log: `divisions from mod "…": 15 American League teams, 15 National League`. The standings show the Astros in the AL West (5 teams) and the NL Central with 5. Simulated to 4/30/2026 from the calendar: the AL West reads Mariners 20–12, Astros 17–14, Athletics, Rangers and Angels, with no hangs. In the Yankees' calendar the games against Miami show as interleague and those against Houston do not.

- **Season packs in MLB Life** (October 21, 2026; patch `wiicompiled-mlb-life-packs`): MLB Life uses the same season block (`[0x8104B5A8]`, `[0x8104B5A0]`…) and the same new-game setup: its vtable (`0x80E7A4C8`) has `0x80BB0B78` directly in slot 8, where Season mode's (`0x80E9C180`) has `0x80C48100`, which calls it. The career is created at index 0 and goes back to −1 right away: it starts on 11/8 of the previous year, in the off-season.
  - **MLB Life's players:** its own (ids from 9001, `[0x8104B608]`) are at `[0x8104B59C]` + `0x68E4`, not at `+ 0x3564` like Season mode's; the runtime finds the table by its first three ids.
  - **Its save:** `pm3usmy<slot>.dat`, `0xF8000` bytes, also a copy of the block with a `0x8C` header: the year index is at file `0x47EE8` and the data ends at `0xF22EB` (a load reads up to the 16 KB chunk ending at `0xF4000`). The start year goes in a tail of its own at `0xF7FC0`: "PPLIFE01" and a u32 shift. The game accepts it on load (checked by writing it by hand into an old save) and keeps it when saving.
  - **Verified in-game:** a new career (Dream Player, Crochet) with the `start_year = 2026` pack: «SAT. 11/8/2025», age 25 as in the roster, 1,210 players adjusted, 15/15 divisions and the 2026 schedule; in February, «WED. 2/18/2026». Saved to slot 2, the save list shows it as «WED. 2/18/2026» and, after closing the game, it loads in 2026 (`start shift 18`). A new Season mode game still works the same with the change. **DH in MLB Life** (Freeman's career, Tigers at Dodgers exhibition): with `dh = "both"` the Dodgers play with a DH and Yamamoto outside the batting order; without it, Snell and Mize bat ninth. It goes through the same game setup as Season mode.

- **MLB Life with a two-way player** (October 23, 2026; patch `wiicompiled-two-way-player`): the whole mode decides by its player's main position. `0x80A2F88C` answers whether he is a pitcher (135 calls; with `[0x81048D84]` it reads the packed record through `0x80A2F738` and `0x8057BD3C`, else by id through `0x80B06888`) and `0x8057BD3C` reads the packed record's main position (word `+0x5C`, bits 6..9; 132 calls). The MLB Life player's id is `[[0x8104B5C0]]` (u16, `0x80A16F38`) and a game's player entries (0x2C bytes) hold it at `+0`. `0x80A5B160` (record, 1 P … 9 RF) reads the aptitude per position. Those pick the practice list (`0x80A372C0` fills it, asking and returning to `0x80A37330`), the look back after a game ("I didn't make an appearance" / "went hitless in 3 at-bats", `0x809E01CC`, `0x809E022C`), the growth panel (`0x80A007F0`, `0x80A009E0`, `0x80A00ED4`, `0x80A00528`, `0x809FFF7C`) and the menu panel (`0x809A8B38`, ERA/K or AVG/HR). Setting the main position to RF in memory turns all of it to a hitter. With the rule on, for a pitcher with a second position (aptitude ≥ 4), natives of `0x80A2F88C` and `0x8057BD3C` (only at those sites and for his record) answer by a role: in practice the one picked on the list (X, button 8 of `0x805EEB70`, read in the `0x805EF2F8` native; it calls `0x80A372C0` again), and outside it a pitcher if that day he is the P of his game's lineup (`0x80887900` or a change through `0x80886C08`) and a hitter at his second position if not. **Verified** with Success's S. Ohtani (P, RF 5) on the Dodgers: X turns the list into Practice Swinging / Push-Up / Throwing…, "I worked on Bat Control!", it stays the next day, and after a game at DH "Today, I went hitless in 3 at-bats" with the hitter growth panel. The X choice is not saved with the game. **His turn to start** (October 23, 2026): `0x80887C48` picks as starter the best-rated rested pitcher (`0x808899E8` times the table at `0x80D10FA4`, entries already starting first), which a new MLB Life pitcher almost never is; and MLB Life marks its day's P and nine batters before `0x80887900` (starting entries, only the P with a position). As a daily DH the player never pitched: a DH is never called in to relieve. He now has his turn in the rotation: he starts every 5th game of his team counted on the season's schedule, which the save holds (`[0x8104B5A0]` + 10192, from day 60, spring training included; his team is `[[0x8104B59C]]`, u32, in the schedule's numbering: 28 the Dodgers), so off days do not count and a turn he is injured for (off the roster) is skipped; past the schedule (postseason) every day counts as a game. Before, it was every 5th day of the year, which could fall on an off day. The menu's Vit. and Ftg. bars are `[[0x8104B5C0]] + 4` and `+ 5` (0-100), but they do not change when he pitches in spring training, so they cannot tell his rest. The teams' saved lineups (`[0x8103CFE0 + 4]`, 0x48 bytes per team, two sets of 9 four-byte slots; read by `0x8086261C`) do not hold the P: the day's starter is marked elsewhere (not found). His day: once the game has made its lineup he takes the P's entry and the P takes his, and the rule makes him the DH too. Leaving the game's P out earlier does not work: `0x808880FC` puts him back in the field (at catcher), and two starting Ps (11 at `groups + 0x0D`, `0x805F1188`) crash the game screen at `0x80669B38`, calling a player object that does not exist. `NoteLifePitcher` looks at all his entries (P and DH). **Verified** with Success's S. Ohtani (Dodgers, 3/2/2025, day 60): bats 3rd as DH and pitches the bottom of the 1st and 2nd, Kershaw to the bullpen, no crash; the game plays through (he stays DH after the relief, 4th at-bat in the 9th), the pitcher growth panel follows, and the next game (day 63) has him DH 3rd with Snell starting. Without the DH (`universal_dh` off) he starts too, as the P batting 3rd; on his other days without the DH he is on the bench. **The menu's stats panel** (October 23, 2026): `0x809A8974` builds the MLB Life menu once (`this` in `r27`); its stats panel is at `this + 0x2BB0` (`0x809AB504` reads it, `0x809AB510` replaces it, deleting the old one), made by `0x80A4D2BC` (800 bytes, constructor `0x80A4D34C`) from the layout at `this + 11 × 224 + 3184` (`0x805862FC`) as variant 0 (ERA, W-L, K, SV) or 1 (AVG, HR, RBI, SB) by `0x8057BD3C` (returning to `0x809A8B38`), and filled by `0x80A4D850` from 7 words: `0x80A178D4`, `0x80A17C34` and stats 35, 33, 34, 40, 49 (pitcher) or 15, 6, 7, 11 (batter), this season's through `0x80A4B590` (k, year `0x80B74BCC`) when `0x80B06CD0`(id) says so, else `0x80A4B618`(k). Its virtual `+0x3C` (variant) switches the layout on the same panel. Making another panel does not work: it goes last in its parent node's children (`+0x14` parent, `+0x18` next, `+0x1C` previous, `+0x20` first child) and covers the player's face, a sibling node. Idle, the menu asks for A at `0x809A9B80` (`r31` = the menu, also with the My Data pop-up open). With the rule on and a two-way player, X there calls `+0x3C` with the other variant and fills the panel again; the choice holds until the day changes (`[0x8104B5A8] + 4`) even when the menu is rebuilt coming back from a sub-menu, and the help bar shows "X Change" after "R History" (the same atlases as practice). **Verified:** switches both ways with the face intact, stays after coming back from Profile, and "X Change" is not shown on Profile or under the exit dialog. **Practice's ability panel**: the object at `screen + 11168` (`0x8098BAF8`) has three sub-panels at `+376`, `+380` and `+384`; `0x8097DEFC` (object, n) shows the n-th (0 pitcher, 1 batter, 2 pitcher with another drill, by `0x8097C710` between 9 and 32) and hides the others through their virtual `+0x10`. When made it picks with `0x80A2F88C` (returning to `0x8097D650`), and the screen's update each frame (`0x8098B860`) picks again with `0x80B06888` (id; `0x8085E988` == 1, returning to `0x8098B994`), which did not go through the role. A native of `0x80B06888` answers there by the drills picked with X (a new native: the game must be translated again, or the linker reports "duplicate symbol: func_80B06888"). **Verified:** X turns the panel into the batter one (TRJ, CON, PWR, RUN, ARM, FLD, E.RES and strike zone) and back. **MLB Life talks** (October 24, 2026; researched with Codex in `local/analysis/coach-role/`): FREE › CHAT › FRIENDS (scene 344, `0x809C9940`) keeps the picked contact at `0x810487A8` and `0x809EE488` builds the talk; with the manager it queues bank 1 (`mylife_event2.pack`) script 249 (advice / retire / nothing) or 250 (advice / nothing) (`0x809EE598` / `0x809EE5A8`), with the coach 251 (pitcher: change role) or 261 (batter: batting order). The coach's role change (script 252: starter, set-up, closer) needs trust ≥ 60 (contact byte +18) and once a year (bit `0x08000000` of `[0x8104B5C0] + 0x68C0`), and writes the packed record's role aptitudes (`0x80A39D38`, word +0x60). Scripts are u32 words for an interpreter (vtable `0x80E732D0`; +0x40 code, +0x48 current word, +0x4C PC in words, +0x50 script, +0x54 bank); each opcode has a fixed operand count (table `0x80E8B1B8`, 36 bytes per opcode, count at +24): 19 speaker, text (a line); 24 wait for A; 34 … 35 25 a choice list with rows 36 text followed by their branch; 33 absolute jump; 44 native call; 29 end. `0x80B5C0E4` resolves the script (the bank's descriptor through virtual +0x20, `0x8000BBFC`), `0x80B599F0` a text by id (`0x80B5BEB8`) and `0x80B5C334` jumps. Texts are u16 game font codes: ASCII + 0x9B for letters and digits, 0 space, 3 comma, 4 period, 8 question mark, 0x1D hyphen, 0x26 apostrophe, 0xD000 new line, 0xFFFF end. Careful: a row's end is found by scanning words up to the next 36 or 35, so no operand in the list may be 35 or 36 (a jump to word 35 made another answer be picked). **The role talk**: with the rule on and a two-way pitcher, natives of those three functions give the manager a copy of the script (in the top of MEM2 the IOS reserves, unused here) with one more row, "About my two-way role.", asking Two-way player / Batter only / Pitcher only with his portrait and font; the answer is taken when the copy jumps to it and saved in the MLB Life header's padding, `[0x8104B59C]` + 13..15 (marker 0x7A, role, version 1), which goes into the save (`0x80A55970` copies `0xF21A8` bytes from the object + 80). Batter only: DH every day, batter panel, practice and growth; pitcher only: starts on his turn without the DH and sits out the other days. **Verified** with a test save made at the free night of 3/1/2025: all three answers, saving and reloading (bytes `7A 01 01`), DH 3rd on day 63 with two-way and batter only, and out of the lineup with pitcher only. Not tested: a pitcher-only start day. The help bar at the bottom (A Advance, cross Move CRS) is drawn by the game's scene from its layout; its pictures are in two MEM2 atlases: the buttons (128 × 128 C8: L, Z, C, A, B, R, Y, X, START, crosses) and the labels (two 128 × 512 C4, 23 rows of 22 px: Advance, Back, Next, Player ABL, Move CRS, Change, … / Yearly Schedule, Map, Schedule, …, Forward, Fast Display, History, Skip), each with a header 0x40 bytes before the texels ({height << 16 | width, format, texels}) and its RGB5A3 palette right after. While the list is open the runtime finds those headers, tells the atlases by the XXH64 of their texels (aurora's replacement hash), decodes them and draws "X Change" after Move CRS with those same pictures (nothing leaves the running game). Note MEM2 is 128 MB here (up to `0x98000000`).
- **Rest days of the MLB Life two-way player** (November 17, 2026; patch `wiicompiled-two-way-player`; disassembly and a player's save): after his first regular season start the game simulated every game of his team until his next turn. Not in spring training, where pitching tires no one. Two things keep him out. **His days to his next turn**, `0x80A3D574`(1): `0x80BAEBB8` (rotation, id) finds him in his team's rotation (`0x80B2D000`) and counts from today's place in it (`0x80B2D068`); -1 for a hitter (`0x80B06860`, asked first) or a pitcher out of the rotation, as before his first start. `0x80973664`, which gathers each team's players for a game, leaves the MLB Life player out while it is above 0 (`0x80974DB0`). **His state for the day**: the top 4 bits of word +8 of his entry in the map at `0x81049E90` (`0x80B2D27C`(id), `0x80B36D70`): 1 injured, 2 resting (some days after a start). `0x80AF33E8`(id) is 0 for both and `0x80AF3354`(id) tells them apart: 6 injured, 5 resting. With it the day's plan (`0x80A3D0FC`: {day slot mode, night slot mode, flag}, mode 2 plays / 3 simulated, in `r28`; it asks `0x80A2F88C` last, returning to `0x80A3D22C`) gives his game 3, and `0x80973664` does not mark him available (bit `0x20000000`, `0x80974E6C`). Fix: for a two-way player who is not "pitcher only", the `0x80B06888` native answers "hitter" when `0x80B06860` asks it for `0x80BAEBB8` (its return, `0x80BAEBE8`, is on `0x80B06860`'s stack, +20), and the plan's question clears the resting state. Rested, MLB Life makes him its P of the day; taking him out before the game finishes the lineup puts him back in the field as catcher (`0x808880FC`), so once it is made the game picks another starter without him (`0x80887C48`, his entry off the roster) and they swap entries, and the rule makes him the DH. **Beware:** bits 14..15 of word +0 of his roster slot (`0x80A2F7B4`, `0x805F457C`) also leave him out (`0x80974D84` skips those with 1), but clearing them sends him to the minors (an AAA game that day). **Verified** with the player's save (Red Sox, day 93, the day after his start): Todd DH batting 1st at Rogers Centre, T. Guerrero starting, the game loads; on days 93 and 94 he plays as the DH (and bats) and on day 95, his turn (every 5th game), with the "Two-way" role he starts as the P and bats 1st as the DH at Fenway and the game loads in pitcher mode; with "Batter only" B. Bello starts that day and he plays 2B, his second position. The MLB Life menu dispatches its buttons through a jump table (`0x809A9C44`, 20 entries at `0x80E6EC98`). **"X Change" for everyone**: switching the menu panel and the drills with X no longer depends on being two-way or on the role; for anyone else it only changes the menu and the practice (a pitcher without a position shows as RF).
- **Practice Alone and the shop for the MLB Life two-way player** (November 18 and 19, 2026; patch `wiicompiled-two-way-player`; disassembly and a player's save). **PRACTICE ALONE** (FREE, action 16 of the menu jump table, case at `0x809AA1A0`): first `0x809DFA0C` checks fatigue (when it fires, it queues script 3:217 and subtracts 30 with `0x80A16F48`); then `0x809DF54C` (no arguments; its only caller returns to `0x809AA1A8`) works everything out as soon as it is picked, before any text: it asks `0x80A2F88C` four times (returns `0x809DF560` the scripts, `0x80A3E54C` the practice items, `0x80A3DBEC` and `0x80A3E0DC` the gains), applies the gains and queues its bank 3 scripts (3:211 "I ran my own practice"; 3:212 only with items). The menu then opens scene 355, which plays the queue and looks at it again after each script, so a script queued while another plays follows it. Queueing in bank 3: `0x809D9F74`(script, 0). With the rule on and the "Two-way" role, a native of `0x809DF54C` only queues a question of its own (script 1000 of bank 3, not in the bank's table: the `0x80B5C0E4` native gives it its code) with the player's portrait: "Practice on my own today. What should I work on?" and the rows Batting / Pitching. When it jumps to an answer (`0x80B5C334`) the original runs with that role and its scripts follow the question; the role stays until his next game, like the drill list's pick (so the growth panel follows it too). With "Batter only" or "Pitcher only" the role decides, no question. **Verified:** Batting raises PWR, RUN SPD and ARM STR with the batter panel; Pitching shows the pitching scene and panel. **The shop** (PURCHASE, action 9, case `0x809A9FB4`, scene 347, constructor `0x809BB9C4`, vtable `0x80E71518`): on opening, `0x809BC870` builds the stock at `scene + 15044` with `0x80A3E79C` (return `0x809BC890`), randomly with the day's seed. Item master at `0x80D17B70`, 16 bytes each: +0 price (`0x80A08F7C`), +6 shop rank, +8 text, +12 flags (`0x80A08FC8`; 0x4 practice item); there is no pitcher/batter field: the split is in code by id groups, and practice items and manuals ask `0x80A2F88C` (returns `0x80A3F8B4` and `0x80A3FE00`). The stock is a block list of u32 ids: +4 count, +8 blocks, +16 its node (+20 next, +24 previous; itself with one block), +28 the ids, 64 per block, 288 bytes. `0x809BCB48` makes one icon per item (`0x809BD510`; icons at `scene + 15636`, the i-th with `0x809BE1BC`, its item with `0x80A092F0`), the grid at `scene + 16736` is sized with `0x805F76D0`(grid, count, 7, 1, 0) and `0x809BD278` (return `0x809BC8A8`) fills the tab; `0x809BE1C0` redoes cursor, description and scroll bar. The list asks for A at `0x805EF2F8` returning to `0x809BD994` with the scene in `r31`; a node's visibility is its virtual +0x10. For a two-way player both lists are built (33 pitcher and 34 batter items in the test), the longer one's icons are made, it opens with the day's role and X switches lists (sound 4100), with "X Change" on the help bar. Sold-out state is not in the stock: a bought item stays "SOLD OUT" after switching away and back. **Verified:** bought the Tube (pitcher, $2,500) from the switched list. **Who may be two-way (fix of November 19, 2026):** a pitcher bats with a field aptitude ≥ 3, or contact ≥ 4 or power ≥ 60 read from the 0xB0-byte packed record `0x80862314`(id) gives (id-range tables; 9001… the MLB Life ones) with the game's readers: contact `0x8057BDC0` (`(+0x68 >> 5) & 15`), power `0x8057BDB4` (`+0x6C >> 24`); `0x8082A02C`(dest, record) turns them into the unpacked format of a game's players (`+0xC`: contact `+0x72`, power `+0x73`). Before, `+0x72`/`+0x73` were read in the packed record, where they are other bits, so almost every MLB Life pitcher counted as two-way. **A player who is not two-way** (checked with S. Ohtani, a pitcher with no field position, contact 1 and power 16 set in memory): the shop opens with the original list and X does nothing; Practice Alone does not ask and practises as a pitcher.
- **MLB Life History with a season pack** (October 23, 2026; patch `wiicompiled-life-history-year`): MLB Life's History screen (`0x809AD06C`) reads the career history entries (12-byte records from `[0x8104B5C0]` + `0x1294`, `0x80A18268`; first word: bits 31..24 year − 1900, 23..20 month, 19..15 day) and picks a column by year − 2007 (`addi r19, r3, -0x6B` at `0x809AD3AC`), over a table of only two text objects at `[screen + 0x2BCC]`. With a pack the entries are in its years (the career starts 11/8/2024 with `start_year = 2025`), so the column came out as 17 and the virtual call through that slot jumped to 0 (crash). It is now an immediate site (`rl8e54.yml`) that also subtracts the start-year shift. Verified by the user: History opens without a crash in a career with the 2025 pack.
- **Roster year and MLB Life's family** (October 21, 2026; patch `wiicompiled-season-roster-year`): `roster_year` in `mod.toml` makes the players born `roster_year` − 2008 years later (default `start_year`): with `roster_year = 2025` and `start_year = 2026`, Ohtani (30 in the roster) shows 31. MLB Life's family (wife and children) are records of `0x20` bytes from `[0x8104B59C]` + `0x678C`; the first word holds the birth date: bits 31..24 year − 1900, 23..20 month, 19..15 day. It is created with 2007 dates (the wife born 7/29/1983, age 24; the children from 2003 to 2007): the pack moves them by the start year's shift. Found by comparing dumps before and after the «Family Settings» screen. Verified: «MLB Life: 6 family birth dates moved 18 years», the wife born in 2001 in memory.
- **Other MLB Life dates** (October 21, 2026; patch `wiicompiled-season-studio`): the code was searched for dates in the family format (year − 1900 in the top byte) and for compares with 2007–2009. Result:
  - **Career history** (`[0x8104B5C0]` + `0x1290`: u16 entry count; 12-byte entries from `+0x1294`, the first word is the date): a new MLB Career or Created Player career stores "draft" with the fixed date 6/7/2007 (`0x80A02F40`, `li 107`), written when it is made (`0x80A247C4`), before the year offset is set. It now follows the pack's start year: with `start_year = 2026`, 6/7/2025. The other entries use the shown year (`0x80A02C60` and similar, with `0x80B4A888`).
  - **MLB Life paydays** (`0x80980348`, from the daily menu): they compare the shown year with 2008 (the first, at `0x809803B0` and `0x80980634`) for the first year's special payment; now with 2008 + the offset.
  - **MLB Career's birth-date picker** (`0x80979E88`, vtable `0x80E6BB00`): years 1968 to 1989 (as year − 1900), default 1/1/1989 (`0x80A1811C` when the player is made, `0x8097A170` when reset). It draws the century "19" apart (`[screen + 0x340]`) and a two-digit spinner (`[screen + 0x34C]`, default range 0..99: the game sets the value before the range). The player being made is at `0x81048B00` (`0x80A180A8`); when the career begins it joins the player table and is shifted with everyone. With a pack, the picker offers the career's years (1968 + shift to 1989 + shift; default 1989 + shift): native replacements of `0x8082B544` (read the year: shifted for the spinner, `0x80979EAC`, and the profile, `0x809B54F0` / `0x809B5ECC`), `0x8082D6D0` (store it: unshifted, from `0x80979F8C` / `0x8097A024`) and `0x80AF15EC` (the spinner: "20" and two digits from 2000, and the year `0x80979F3C` sets before its range is not clamped). So the stored date stays in the game's years and the career shifts it once. Checked: with `start_year = 2026` the spinner goes from 1986 to 2007, steps from 1999 to 2000 and the profile says "1/1/2000"; born 1/1/2000, age 25 on 11/8/2025; without a pack, 1/1/1989 as the original. Created Player Mode uses players already made in Arrange, with their own date.
  - **Table of 6 dates at `[0x8104B5C0]` + `0x58C4`** (8 bytes: flag, two bytes, date): filled and emptied by `0x80A18830` / `0x80A18898` during play with the day's dates; no fixed dates.
  - **Girlfriends, friends and other story characters:** no birth dates of theirs were found; in the save they are events and counters. A wedding or a child's birth in a shifted career was not tested.
  - **Success players** (October 21, 2026): Success's "Create Player" screen asks for no date or age. The player starts born in 1988 (`0x80731A00`) and when saved its year becomes 2007 − its age (`0x8074A3B8`, age 19 to 50, 22 by default), always in the game's years. **Player passwords** (My Data › Password Input): 156 characters (8 rows of 18 and one of 12) in a u16 buffer at `0x811169B8`, with their count at `0x811169B6` (empty = `0xFFFF`). Each character is its palette code, a table of 84 u16 at `0x80DAC500` in the screen's order (A–Z `0xDC`–`0xF5`, a–z `0x20FC`–`0x2115`, 1–9 `0x40CC`–`0x40D4`, then + − % ± ÷ = ≠ < > ◎ $ △ # & ◇ ♪ ? ! □ ▽ ☆ ⇒ ⇔). Writing the buffer with the probe and pressing OK, the game takes the password: one from a photo of a player gives "S. Ohtani" (Dodgers, P, 102 mph), saved in the main data. Picked in MLB Life › Created Player Mode: age 23 on 11/8/2007 without a pack and 23 on 11/8/2025 with `start_year = 2026`, so the career's shift covers Success players too. **Copy and paste** (patch `wiicompiled-player-passwords`, `player_password.h`): the Password Input screen has vtable `0x80DAC73C` (its update, slot 14, is `0x8083F9E4`: by the state at `+0x2938` it calls one of 14 functions; 1 = typing, `0x8083FCC8`); the characters at `+0x3FB8` (u16), their count at `+0x3FB4` (u32) and each slot's text object at `+0x3B10` + slot × 4, redrawn by its virtual `+0x3C` (object, &code, 1). A native replacement of `0x8083F9E4` puts the pasted text there (Ctrl+V) before step 1. The Password Display grid is made by `0x8067A764` (grid, player): it copies the player with `0x80677CB8` and encodes it at `grid + 0x1E0` (u16, the palette code without the colour bits: `& 0x1FFF`, `0xFFFF` after the last). A native replacement of `0x80677CB8` keeps the grid so Ctrl+C reads that password, and in `r31` the calling screen: the players screen (vtable `0x80DAC8F0`) has its page at `+0x5620` (10 = Password Display) and the grid at `+0x3230`. With that the COPY / PASTE / IMPORT / EXPORT buttons only show while that screen is open. The second argument of `0x8067A764` / `0x80677CB8` is the player record (`0x8058CCD0` copies it field by field to `obj + 0x548`); its first field is the name: up to 10 u16 with the same font codes as the password (no colour bits), `0` = space, `4` = dot, `0xFFFF` after the last ("S. Ohtani" = `EE 04 00 EA 103 10F FC 109 104`). Export uses it for the file name. The controller's X / Y are read in `PADRead` (`0x800B76BC`) before the game, which does not use them on these screens. Checked: copying S. Ohtani's password, pasting it into Password Input and OK gives the same player.

- **15 and 15 leagues as an enhancement, and a schedule for odd leagues** (October 21, 2026; patch `wiicompiled-season-modern-leagues`): the `[season] modern_leagues` option moves Houston to the AL West in new games (when no pack brings `[divisions]`). With leagues of 15, the game's generator (`0x80B98320`) gives uneven schedules: in a test, 2,286 games and 142 to 162 a team, while with 14 and 16 it gives exactly 162 (2,430). So when there is no `schedule/<year>.csv` and the leagues have 15 teams, the runtime puts its own schedule (`GenerateOddLeagues`) with the major leagues' format since 2023: 13 games against each division rival, 6 or 7 against the rest of the league, 3 against each team of the other league and 4 against the natural rival (162). The series (of 2, 3 and 4) are laid out in rounds where every team plays, by depth-first search with the most constrained team first; with odd leagues some rounds carry a shorter series. Home and away are evened by flipping whole pairs. From 3/25 to late September, an off day every 4 rounds and the All-Star break. Verified in tests (20 years) and in the game: 2,430 games, 162 a team, home between 80 and 83, Astros–Rangers 13, Yankees–Mets 4; the Yankees' calendar with division series and interleague marked; simulated to 4/18 with no hangs.

- **12-team postseason** (November 4, 2026; patch `wiicompiled-modern-postseason`, details in `docs/en/postseason-research.md`): `[state + 9]` (u8, written by `0x80B74C38`, read by `0x80B74C48`) is how many postseason games are on today: the day step sets it through `0x80BA1FD4` (counts the day's kind-1 games with `0x80B72A84`). The bracket screen's simulator (`0x80BA40F4`, a 0x74-byte object, vtable `0x80E8F1A8`, states at `0x80E8F160`) only simulates when that count is not 0. `0x80B985DC` writes postseason games with `0x80B72928` (home, away, time 0x708 = 18:00, kind 1 in bits 17–19 of `+0xC`) and `0x80BA0E00`. The stored round is `[P + 640]` (`0x80B88880`); after a game `0x80B8B514` calls `0x80B8AC38`, which animates each of the day's games (`0x80B8AD28`, also from `0x80B8AF30`) as series "round's first + slot" and looks for its teams among the bracket's eight with `0x80B898FC` (−1 when missing; `0x80B89A84` then uses `[obj + 292 − 4]` and jumps to garbage). **Verified** in Season mode from qualification to the World Series, save/load and the step to 2009. **Bracket:** `0x80B8A250` (the screen; constructor `0x80B89E58` with the mode at `+2044`: 0 bracket, 1 simulation) makes the widget `0x80B89368` at `+0x7B8` (the 8 slots' teams at `+0x164`, `0x80B898FC` finds a slot) and fills it through `0x80B8A584`, which per series calls `0x80B899B8` (scores) and `0x80B897F0` (tiles), both (widget, series, side 0, side 1) with side 1 on the left; on round 3 the fill is skipped. MLB DATA's title is picked by `0x80B52240` through `0x80B88880`. These are small leaves the translator inlines: a new native needs a new translation. **Calendar and standings** (same patch): `0x80B9C4C0` builds a month of 37 cells (`[[screen + 0x44] + 0xE0 + 4k]`, Sunday first); `0x80B9C938` marks the event days of `0x80D2A7F0` through `0x80B9B5F8(cell, label, rival, yellow)`; labels `[cell + 0xF4 + 4i]` (0 EXHIBITION, 1 DRAFT, 2 ALL-STAR, 3 DIVISION, 4 LEAGUE, 5 WORLD, 6 WIN, 7 LOSE, 8 DRAW, 9 RETIREMENT), picture at `[node + 0xDC]` (changing it shows at once); a SURF points at `+0x18` to a rectangle {0, 0, shown width·height, u0·v0, u1·v1, −1, 0} and at `+0x1C` to {1, → texture header}. Standings decide their badges through `0x80B8D69C`/`0x80B8D6F4` (positions `league·4 + division` and `league·4 + 3`, via `0x80B8CE9C`) and `0x80B7C62C` paints them (panels `+0x110` wild card, `+0x114` division). **September rosters:** on the night of 9/1 (`0x80B5C46C`, the eve of event 58) `0x80B8CBD8` marks every player not in AAA (bit `0x02` of record `+0x16`, `0x80BA029C`); event 55 (day 277), from the day start `0x80B5C4D4`, calls `0x80B8CC80`, which for all 30 teams moves marked players in AAA up to MLB and unmarked MLB players down to AAA (status 1 MLB, 2 AAA, `0x80B06D90`); `0x80B8CB44` clears the marks on 10/31. Rosters: header at `0x8103CFB8`, slot word = id << 16 | status in bits 14-15.

### Per-year data

- **Season mode per-year data** (P = `[0x8104B5AC]`, X = `[0x8104B5A0]`, Q = `[0x8104B59C]` + 1344; confirmed in memory dumps):

  | Data | Where | Per year | Room |
  |---|---|---|---|
  | Postseason qualifiers (8 teams; 44 = empty) | P + year × 32 | 32 bytes | 20 years |
  | Postseason series (8 series of 20 bytes) | P + 648 + year × 160 | 160 bytes | 20 years |
  | League standings | X + 0x11CD0 + year × 336 | 336 bytes | 21 years |
  | One team per year, drawn when the save is created | X + 0x159A0 + year × 2 | 2 bytes | 20 years |
  | Yearly finance value | Q + 4 + year × 4 | 4 bytes | **10 years** |
  | Yearly finance summary (10 items and balance) | Q + 44 + year × 44 | 44 bytes | **10 years** (the monthly table follows) |
  | Team records (8 × 16 bytes) | `[0x8104B59C]` + 60 + year × 128 | 128 bytes | **10 years** (the finances follow) |

  Almost everything has room for 20 years; only the finances and the team records have 10. With the index at 10, `0x80C0D658` writes into the first month's balance. The exact meaning of some fields is a guess: the tested saves have no played results.
- **Team records per year, another 10-year table** (October 20, 2026): `[0x8104B59C]` + 60 + year × 128 + k × 16 (8 records of 16 bytes of bit fields per year), right before the finances (`+ 1344`). `0x80C41BA8` (year, k) gives the address; `0x80C417A8` writes (called by `0x80C342B4`, from `0x80BB4A40`, with the index) and twelve functions read (`0x80C41800` to `0x80C41B5C`, integers or times the `float` at `0x80D2F7D0`), used by the year-picker screen `0x80ADC620`. A new game has all 10 years filled. With 20 seasons, from season 11 on it wrote over the finances: years 11 to 20 now live apart, like the finances. `0x80BB4A40` did not run with the date jumps tried (10/31, 12/25, February–March).
- **Luxury tax, a fixed 10-year table** (October 20, 2026): `0x80C4764C` works out the month's tax: (payroll, `0x80C475A4`) − (the year's threshold), times a rate from `0x80D2F9E0` (0.225, 0.30 or 0.40 by `0x80C41CFC`, 0 to 2; it looks like the years in a row over the threshold); `0x80C47720` books it as expense 9 ("Luxury Tax"). The threshold comes from the leaf `0x80C4762C`, with today's season (`0x80B4A7DC`), out of a table of 10 in the executable, `0x80D2F9B8`: 155,000, 162,000, 170,000, then +8,000 a year up to 226,000 (2017). Past 2017 the game reads what follows the table (the rates as integers, then other data): no tax in 2018–2020 and, from 2021, a threshold of 0 or below. Tested: the 2/1/2029 report took 480,304,640 P of tax. With more than 10 seasons the threshold goes on by the table's last step (+8,000 a year); with 10, as in the original. `0x80BC3C3C` and `0x80C4113C` (twice) read it too. A sweep of fixed-table reads with the season index (`0x80B74BCC`, `0x80B4A7DC`, `0x80B4A888`, `0x80B74C00`) found no other.
- **"Annual Results" (Management):** built by `0x80BECE70`, with 10 pages (`[screen + 11184]`, one per year) and each year's title as a picture (a table of 10 at `0x80E98850`, 2008 to 2017, set by `0x80C10424`). `0x80BECF40` fills the past years and puts the cursor on the index's page, which after season 10 falls past the 10 (the game crashed). `0x80BECFD0` changes page. "Monthly Results" (`0x80BCEF7C`) also sets the index's year picture.
- **Not Season mode:** the 428-byte-per-year table at `[0x8104B5C4]` and the 176-byte one belong to MLB Life (their pointers are 0 in Season mode). (year + 1) × 10 + 390 in `0x80B3C99C` and (year + 1) × 3 in `0x80BF54BC` are calculations, not tables.
- **Not found yet:** a per-year history of awards or player stats.

### Season save file

- **The Season save** (`pm3usse<slot>.dat`, 1,179,648 bytes) is a copy of a memory block; a file offset is the position inside the block + 0x8C. The year index is at file offset 0x47E8C. Changing the day in memory and saving moves the save's date.
- **Free room in the file, not in memory:** the save data is 0x119910 bytes; the file is padded with zeros up to 0x120000 (26,352 free bytes). On load the game reads the file into a separate buffer and copies only that data, so whatever is in the file's tail never reaches memory and does not stop the load (tested with a marker at 0x11F000). The memory right after the data is used by something else.
- **Loading and saving a Season save:** a load reads the file in 16 KB chunks up to the chunk past the end of the data (0x11C000), short of the end of the file. Saving reads the slot's old file whole, writes the new one and reads it back whole to check it. So the runtime reads the tail itself when a read reaches the end of the data, and drops it if the reads go on past it.

Sources: `wiicompiled-season-probe.patch`, `tools/season_save.py`, dumps in `local/tmp/season/`, `docs/en/superpowers/specs/2026-10-19-season-archive-findings.md`.

## 10. Graphics (GX and VI)

- **Native widescreen:** the game queries `SCGetAspectRatio` (`0x800D3374`) from `0x8004D994`, `0x80055928`, `0x80062D24` and, in the REL, `0x807AB5D4` and `0x80CCAE3C`, and adapts the image to 16:9 (round objects stay round). Translated code and observation, `RL8E54`. **Until October 17, 2026 the recomp did not turn it on:** Wiicompiled's own answer to `SCGetAspectRatio` carries Mario Kart Wii's address and was not bound, and the original function reads `IPL.AR` from a SYSCONF the install does not have, so it returned 4:3 and "Force 16:9" only stretched a 4:3 image (a player noticed). Fix: the native `hle/mlb/sc_aspect_ratio.cpp` at `0x800D3374` (patch `wiicompiled-mlb-widescreen`), which answers from the video settings. Checked in the test match: the game logs `SCGetAspectRatio -> 16:9`, the ball is round and the HUD text keeps its proportions.
- **Black border around the image:** the game sets up the VI at 640x480 (`VIConfigure` `0x800B37FC`, `viXOrigin` 40, `viYOrigin` 0) and its display copy takes all 480 lines, but it draws inside a black border 16 lines tall at the top and at the bottom (448 useful lines, menus too); the line next to it is half dark. Measured on captures of the test match and the stadium menu, `RL8E54`. On a TV the overscan hid it; on a monitor it was two black strips (a player asked about it). The "Fill screen" option (`[video] crop_black_borders`, on by default): the display copy leaves 17 lines out at the top and at the bottom (`aurora_set_display_crop_lines`, patch `wiicompiled-mlb-fill-screen`) and the image fills the window; on 16:9 it ends up 8% taller (480/446). Checked: no strips, no dark edge, and the HUD stays whole.
- `GXInit` `0x800C25CC`, `GXCopyDisp` `0x800C61F8`.
- GX global variables:
  - `FifoObj` `0x802D2AC0`
  - `gxData` `0x802D2B40` (the `__GXData` pointer is at `0x8031C398`)
  - GPU FIFO `0x802D3140`, CPU FIFO `0x802D3164`, display list FIFO `0x802D3188`
  - `GXDrawDone` queue `0x8031B6F8`
- VI global variables:
  - initialized `0x8031B400`
  - TV format `0x8031B470`
  - post/pre retrace callbacks `0x8031B47C` / `0x8031B480`
  - `VIWaitForRetrace` queue `0x8031B488`
  - retrace counter `0x8031B4AC`
  - `HorVer` `0x802BD070` (`+0x30` = next framebuffer)
- **How it draws:**
  - All 3D goes through display lists; the interface writes directly to the FIFO.
  - Skinned models use direct `GX_VA_PNMTXIDX`, with POS/NRM/CLR0/TEX0 in `GX_INDEX16` (9-byte vertices).
- **Per-frame load:**
  - Menus: 200-450 draws.
  - Match: from 208 to 1,012.
  - Fielding view: 650-990.
  - About 35 EFB copies per frame in a match; about 17 go to textures already read in the same frame.
- **Strap screen:** it composes the image, copies it with `GXCopyTex` to `0x90000840` at 512×480 and draws it as a 512×512 texture on a full-screen quad. The hardware does not check the size, so the copy fills the top rows.
- **TLUT:** the game reinitializes the same TLUT object on every draw, without destroying it.
- **Environment map on the CPU:** `0x8000D770(model)` (only caller `0x8000CD0C`) computes sphere-map coordinates per vertex. It is the game function that costs the most CPU in a match (~4.1% of the main thread on the Switch, plus ~0.8% in the square root it calls per vertex). Measured with the Switch profiler and read in the executable, `RL8E54`.
  - Input: `r3` = model; `[model+0x18]` = shape (nothing happens when it is 0), `[model+0x20]` = table of pointers to the per-mesh matrix index streams (skinned models).
  - First it flips the UV buffer: `0x80058B98(shape)` sets `[shape+0x18] = [shape+0x18] + 1`, or 0 once it reaches `[shape+0x1C]` (double buffering).
  - Matrix M = camera matrix `gfx+0x1F5C` × a copy of the model matrix `gfx+0x1FCC` (`0x8005FA84` = `PSMTXConcat` with rotated arguments), on the stack (`gfx` = `[r13-0x759C]`). R = M with its translation column set to the constant `r2-0x7F90` (0.0).
  - `0x80046610(gfx, &palette, &other)`: when byte `gfx+0x2030` is nonzero it returns the skinning matrix palette (`gfx+0x2034`) and `gfx+0x2038`; otherwise zeros. With a palette every vertex uses matrix `palette + 48·index` (one byte per vertex) for its position (`PSMTXMultVec`) and normal (`PSMTXMultVecSR`); without one, M for the position and R for the normal.
  - Meshes: `[shape+0x24]` meshes (`0x80059278`); mesh i's entry is `[shape+0x20] + ([shape+0x18]·[shape+0x24] + i)·0x1C`; `+8` positions (`0x800592CC`), `+0xC` normals (`0x800592F0`), vertices = (`[+0xC]` − `[+8]`)/12 (`0x80059314`: normals follow positions), UV buffer = `[[entry]+0x18]` when bit 3 of byte `+0x18` is set, else 0 (`0x80059290`).
  - Per vertex: p = M·pos, n = R·nrm, p normalized (`PSVECNormalize` `0x800635B4`: `frsqrte` and one Newton step with 0.5 and 3.0; unchanged when |p|² is 0), r = p − 2(p·n)n, r.z += 1, s = 0.5/√(r·r) (root `0x80128FD0` → `__ieee754_sqrt` `0x80126AE8`; a zero root is replaced by 1e-7, `r2-0x7F88`), u = su·(0.5 − r.x·s), v = sv·(0.5 − r.y·s) with su and sv set to 1.0 on the stack; two floats per vertex into the UV buffer.
  - At the end `0x80059350(shape)` flushes the UV buffers from the data cache (`DCFlushRange`) and calls `GXInvalidateVtxCache`.
  - In the Switch port it is a native (`runtime/src/hle/mlb/envmap_natives.cpp`): the same arithmetic in host single precision, bit-identical to the translation (checked in qemu-aarch64), with the stack writes made once per mesh.
- `PSMTXConcat` is at `0x800A890C`; `0x80053174` clears a `0x1E00`-byte table and sets up 64 records.
- **Float colour to `GXColor`:** `0x8005643C(rgba)` turns 4 floats into a `GXColor` (`(int)(c·255 + 0.5)` per channel, `fmuls`/`fadds`/`fctiwz`, constants at `r2-0x7988` and `r2-0x798C`) and returns the 4 bytes in `r3`. 19 functions of the light and material setup call it (e.g. `0x80045BCC` before `GXInitLightColor`); ~0.9% of the main thread on the Switch.
- **Masked jumps:** the game uses jump tables bounded with `rlwinm` instead of `cmplwi` (e.g. `0x80031218`).

Sources: `config/wiicompiled/rl8e54-data.csv`, `docs/en/wiicompiled-feasibility.md`, `wiicompiled-aurora-partial-efb-copy.patch`, `wiicompiled-tlut-reinit-cache.patch`.

### Switch fielding spikes: models, GX and disc I/O

**GX-F1 console probe (October 28, 2026, RL8E54/P18b, before HLE offload):** 90.0128 s seeded benchmark with paired GX sampling and a 20 ms spike threshold; handheld/deko3d, CPU1020/GPU307/EMC1331 verified at both ends. 59.4027 fps, host p95 18.4216 and p99 21.7355 ms; 124 spikes, one >30 ms. `wait_processed` appears in 247/2,670 spike samples across 90 frames; nearby W samples show decoder/state/memory work without identifying a single cause. Last deko3d window: GPU p99 20 ms, 73 frames >16 ms; its IDs/windows differ from the host sampler's. Releasing the main thread remains relevant, while GPU work can also exceed the budget: HLE offload alone does not guarantee stable 60 fps. Instrumented diagnosis, not a speedup measurement or identical replay. Private evidence: `nxlink-MLBPowerPros2008-20261028-170606.log`, `elf-syms-P18b.txt`, `local/tmp/cpu/GX-F1-console-report.md`.

**GX separation feasibility (October 28, 2026, RL8E54; static port inspection):** guest SDK RAM, `g_hleGxState`, and Aurora's private `__gx` are separate states. `GXGetViewportv` has two direct translated callers and returns six guest floats; display-list scanning also queries Aurora VCD. `GXInitTexObj*`/LOD writes the 32 guest bytes immediately; the `GXInitTlutObj` wrapper maintains metadata/a host object without writing a guest TLUT structure. Objects retain pointers to texels/palettes read later; DC flush/DMA notifies changes without capturing those bytes or waiting for the decoder. G7 requires a single thread to own the maps. Separation therefore requires synchronous guest effects/shadow, explicit ownership and ordering, rather than a pointer queue. `UNBOUND` wrappers retaining MKW names do not establish that an MLB getter is absent. The P18b log after 60 s has three spikes with no observed `wait_processed` samples, no W samples and no clocks: it does not establish the cause of current fielding drops. Evidence, paths and limits: [GX feasibility report (Spanish)](../gx-offload-feasibility.md). No runtime changes or new speedup measurements.

Investigation dated October 28, 2026, `RL8E54`. Private sources: `nxlink-run23.txt` and matching symbols (frames > 5000 only), `nxlink-run12.txt`, runtime code and translation; reproducible analysis in `local/tmp/cpu/P11-profile*`.

- **The largest wait is GX:** across 39 captured spikes (30.2–48.7 ms), 333 of 1,270 samples (26.2%) include `wait_processed` in the GX end-frame drain. These are wall-time samples, not CPU utilization. Producer GX accounts for another 20.9% of self samples and translated code 26.5%. Neither capture counts players, bones or vertices, so ms/player cannot be established. Run23 also lacks clock telemetry; run12 confirms CPU1020/GPU307 MHz at both ends.
- **What the producer waits for:** `shared.processed >= target` in `aurora-main/lib/gx/fifo_async.inc`. Previously the worker locked and notified after every segment while the producer waited, even with many segments left before its target. Phase 56 publishes that target and notifies when it is reached, retaining the sequentially consistent handshake, mutex and 1 ms timer-service timeout. The actual-source concurrency check covers data ordering/visibility, sleep/wake races and nested callback waits; console benefit still needs measurement.
- **Decode time is not CPU time:** run12's 11.026 ms/frame `gx_fifo_decode_ms` includes worker waits and blocking. `end_frame` waits for the presentation worker to finish before the observed drain; the main-thread profile cannot identify why GX work remained queued. Inclusive views of the same wait must not be added together.
- **Vertex publication:** once `GXSetVtxDescRun` has forced VCD publication (bit 8), remaining entries need neither old-state comparisons nor decoder probes. Phase 57 keeps attribute changes and computes the final normal bits once at the end. Actual code versus individual calls: 200,000 ordinary sequences and 500,000 including empty lists/repeated attributes, with identical state, ordered probes and counters. Existing G6/A3 switches remain applicable.
- **A small native's ceiling:** `0x806EEDF4` multiplies the four-float quaternion at `r3` in place by the one at `r4`; `0x806E8760`, `0x806E8DC4`, `0x806EE574` and `0x806EE99C` call it when composing skeletal transforms. A private prototype passed 200,000 qemu comparisons of the complete context, memory and accesses, but its whole run12 self budget is only ~0.077 ms/frame. It was left out: fewer instructions per call do not establish sufficient improvement to the spikes.
- **Disc I/O:** run23 totals 36.73 ms of main-thread opens/reads in 14 of those 39 spikes; some sampled IPC belongs to nxlink logging. Run14 voice files show groups of 4 reads/66 KiB. Installed `newlib` confirms that buffered `fseeko` can refill 1 KiB and `fread` can split the final read. Phase 58 uses unbuffered stdio for `ReadExact`'s existing eight handles; physical reads stay synchronous and DMA/callback order is preserved. All 1,067 range/error/handle-eviction/truncation checks pass. Audio is unchanged and no voice-byte cache is added.

Phases 56–58 are reproduced by the Switch patches, with changes to earlier generated text folded into phases 22, 45 and 41 respectively. Local correctness checks do not replace a console comparison from the same saved state at stock clocks.

**P11 console probe:** two seeded benchmark starts, 90 s each, handheld, CPU1020/GPU307/EMC1331 MHz confirmed at both ends. Previous NRO: 59.3913 FPS, p95 18.6312 ms, p99 22.5669 ms, producer FIFO wait 0.309 ms/frame. P11: 59.8245 FPS, p95 17.1506 ms, p99 19.6526 ms, wait 0.187 ms/frame; zero GX errors in either. Autoplay is not an identical replay: the previous build entered different gameplay phases near the end, with 73 GPU>16 ms frames in its final window versus 1 for P11. These differences alone therefore do not establish a patch speedup. The same benchmark frame4115 spike remains: 33.1 ms before and 32.5 ms with P11, both with 19 samples including the GX wait; neither spike had I/O or shader compilation. Decoder-side evidence is still needed. Sources: `nxlink-P11-baseline-20261028-113902.log`, `nxlink-MLBPowerPros2008-20261028-113447.log`, matching symbols and `local/tmp/cpu/P11-console*` analysis.

**GX worker sampling (phase 59):** `WIICOMPILED_SWITCH_PROFILE_GX=1` with spike capture adds `[spike] W` PC/LR rows with their own timestamp. Main resumes before GX pauses; frame changes discard the association. It does not scan the GX stack or add another sampling thread, and separately counts pause/read/resume failures. Disabled by default. All 18 extracted-source checks cover errors and frame changes; the actual source compiles for AArch64. This is diagnostic: extra SVCs perturb timing, and generic-wait PC/LR may not identify the mutex or its owner.

**Textures re-created mid-match (P13, phases 60–61):** the GX worker spent about half of the main thread's waits in `auto_mips::build_chain`, `convert_texture_palette` and XXH3. Cause: aurora's static texture cache is keyed by guest **address** (`StaticTextureKey`: pointer, size, mips, format, version); the hash only validates. MLB re-inits its palettes (TLUT) and texture objects constantly; `tlutDataVersion` only grows, so a palette that returns to earlier bytes is a new key and re-converts every CI texture using it (plus its mip chain, since they come out as RGBA8 without mips). At 512/256 entries every unreferenced entry is erased and the per-object memo is pruned after ~20 idle frames, so an off-camera player loses its textures and they are all created again when it reappears. Phase 60: `build_chain` 2–3× faster with byte-identical output (408,832 cases). Phase 61 (Switch only): content-keyed cache (XXH3 of texels and palette + size/format) and an LRU pool of retired textures (96 MiB / 768; `WIICOMPILED_SWITCH_TEXRETAIN_MB`, `_ENTRIES`, `WIICOMPILED_SWITCH_TEXCONTENT=0`), with `WIICOMPILED_SWITCH_TEXSTATS=1`. Console, 90 s stock benchmark: 292 creations, 103 avoided by content, mips 62 ms total; 0 spikes >30 ms (baseline 4) and 193 late frames vs 231 in the same final scene, which is GPU-bound (73 frames >16 ms). Log `nxlink-MLBPowerPros2008-20261028-121420.log`.

**GPU-bound opening shot (P14):** with `WIICOMPILED_DK_PASS_TIMES` the shot showing every player costs ~21 ms of GPU at 307 MHz over 60 passes on the 939×528 EFB: pass 0 (244 draws, 5.6 ms), 28 pairs of small per-player passes (2–11 draws + a 188×128 or 94×32 conversion; ~5 ms total), the main scene (275 draws, 5.8 ms) and a full-screen effect (2.3 ms). A console A/B of barriers (skipping tiled-cache flushes, lean barriers, and a probe with no pass-end barriers) gave ≤0.25 ms: the cost is real drawing, not synchronisation. Changes rejected; diff in `local/tmp/cpu/P14-deko-barriers-rejected.diff`. Log `nxlink-MLBPowerPros2008-20261028-124207.log`.

**THP video (P16, phase 63):** the game plays THP (Dolphin SDK THPDec). `0x80084A30`/`0x8008559C`/`0x800857EC` are `__THPDecompressiMCURow` (512×448, 640×480…): per MCU six Huffman decodes (`0x80085A48` ×4 Y, `0x800860A4` U, `0x8008672C` V; bit reader at `ctx+0x69C/0x6A0/0x6A4`) and six 8×8 IDCTs: `0x80084C7C` `__THPInverseDCTNoYPos(s16 coef[64], u32 xPos)` ×4 and `0x80085108` `__THPInverseDCTY8` ×2 (8 rows lower). They dequantize with 64 singles at `*(r13-28672)`, transform rows into a 64-float workspace at `0x802B6860`, then column pairs, and store u8 through GQR6 `0x3D043D04` (x/8, 0..255) at `*(r13-28608)` with stride `*(r13-28640)`. Bit-identical NEON natives (`thp_natives.cpp`, `WIICOMPILED_NATIVE_THPIDCT=0` disables); 300,000 qemu cases, no differences. Console: intro movie IDCT 10.8 → 2.25 ms/frame. **Not the fielding cost:** it only shows in the intro.

**Main thread in play (P15/P16, windowed profile):** in gameplay windows the main thread has 0.2–0.7 ms free per frame: translated code ~6 ms, GX HLE + aurora ~5, runtime/calls/memory ~2.2, audio ~0.9, natives ~0.5. No dominant function; with more players on camera, game code and GX grow together.

### Match camera

Found on 18 October 2026 for the stadium preview (`runtime/src/hle/mlb/game_camera.cpp`, patch `wiicompiled-stadium-viewer`). Methods: MEM1 dumps every 3 s (`WIICOMPILED_DEBUG_MEM1`) searched for plausible eye/target pairs; a write watchpoint on the eye (`WIICOMPILED_DEBUG_WATCH`) resolved with `llvm-nm`; temporary wrappers in the shards.

- **Camera object** (DOL class, vtable `0x801568AC`, `0x2C0`-byte blocks in the MEM1 heap; its address changes between runs):

| Offset | Field |
|---|---|
| `+0x40` | eye (x, y, z, 1), in decimetres, Y up, second base towards −Z |
| `+0x60` | target (x, y, z, 1) |
| `+0x70` | up vector (0, 1, 0, 1) |
| `+0x8C` | pointer to its view function (`0x80055D24`) |
| `+0x90` | pointer to its projection function (`0x80054B1C`) |
| `+0x94` | cot of half the projection's **horizontal** angle: 2.206 in the batter view (48.8° wide; 28.6° tall at 16:9). Checked by drawing the collision in the viewer: read as the vertical angle, everything came out 16/9 times closer to the centre of the picture |
| `+0x154` | 3×4 view matrix |
| `+0x184` | viewing direction |

- **`0x80055D24`** rebuilds the view every frame: the game's own `LookAt` (`0x80055620`, signature like `C_MTXLookAt`: matrix, eye, up, target) into `+0x154`; then `target − eye` (`0x8006327C`) stored through `0x80060588` into `+0x184`. The match does **not** use the SDK's `C_MTXLookAt` (`0x800A8DC4`); the Mii renderer does (`0x80090AF8`).
- **Match camera director:** object pointed to from `0x81050810` (BSS). `0x80C779D4(director, source)` copies a source camera into the main one with `0x80055300` (camera copy, 633 bytes from `+0x40`); the main camera comes from `0x80061CF8([[director+60]+732], 0)`; it then sets bit 1 of byte `+128`, calls the camera's virtual `+24`, `0x80C6217C([director+60]+64)` and the virtual `+116` of `[director+60]`. It only acts when `[director+64] == 5`.
- **Shots** (source cameras, one per shot, each with its own controller; seen in 2 minutes of an automatic match):

| Caller of the director | Shot | Sample eye → target |
|---|---|---|
| `0x80CC5BE8` | behind the batter (switches side with the batter's hand) | (±2.1, 15.5, 59.6) → (∓9, −1.7, −229) |
| `0x808F1CD8` | play, high and to the side after contact (cot 3.51 ≈ 31.8°) | (±328.6, 184.8, 102.7) → (0, 0, −120.1) |
| `0x80AA0BA4` | wide; varies: (−570.5, 200, −560.5) → (−4.8, 5, −189.1) or (0, 51.3, 154) | — |
| `0x808962AC` | introduction (at the start) | (0, 50, 0) → (0, 699, −1200) |

  No separate pitching camera showed up: with the AI, pitches are seen from the batter's.
  At the start, an opening fly-over moves the main camera around the stadium without going through the director (writing its eye and target before the `LookAt` does not stop it). Applying a shot with `0x80C779D4` ends it.
- **What does not follow this camera:** players, ball and the strike zone cursor are drawn with the source cameras' view matrix (`+0x154`), not the main camera's; the HUD is orthographic. The stadium, crowd and flags do follow the main one.
- **Per-frame match update:** `0x808816C8(match)` calls `0x8088175C(match)` (its own state machine through `0x80882E84`) and then `0x808661BC(match)`, which jumps to `0x80866EA4`: the match's state tree. It is a hierarchical state machine: `0x8086C980(node, ptmf, event)` pushes the state (`[node+16]` is the depth; `+4`, `+20`, `+32` and `+44` per level) and calls the handler through `0x80129758` (pointer-to-member call). Pitching, batting, fielding and the camera director hang from the tree: the stack of a batter shot is `0x80CC5BE8` ← `0x80CAD398` ← `0x80867A74` ← `0x8086C980` ← … ← `0x80866EA4` ← `0x808816C8` ← `0x80022438`. The stadium's animated crowd and flags update outside that tree: without it they keep moving (checked in the original stadium).
  Slot `+0x18` (`0x808816FC`) of vtable `0x80E5E350` was not called even in 60 s of a normal match: it is not this update.
- **The recomp** replaces `0x80055D24` and `0x80C779D4` with identical native versions. With the preview on, the first writes the free camera's eye and target into the main camera before the `LookAt`, and the second learns each source camera by its caller, to show those shots. Normal match checked unchanged: same shots in the same order.
  With the free camera, the source cameras look away (from 10 km under the field) to take players, ball and cursor off screen; their eye, target and up vector are saved and put back when a shot is chosen. `0x808816C8` is native too: in the preview, once the stadium is on screen, `0x808661BC` is skipped and the match stands still (2 minutes without out-of-memory accesses; the normal match keeps playing).
- **Per-frame motion of the play shot** (8 Dec 2026, `MLBPP_CAMLOG=1`, 90 s of an automatic match): every frame `0x80055D24` rebuilds the main camera **three** times (previous frame's target; new target; new `cot`) and the shot's source camera once, with the same target and its `cot` one frame behind. The target changes once per frame, at 60 Hz, with no repeated frames (1,339 of 1,351 intervals at 16–17 ms). The pan ramps up and down evenly (0, 1, 2… 34 px per frame at 1920 px and back down). During the play `cot` goes from 3.5 to 14.6 (about 8° wide with `fielding_fov = 80`). The path needs no smoothing; the judder seen on hits comes from presentation (see `docs/en/pitfalls.md`, pacing against the monitor).

## 11. Controllers

- **GameCube controller:**
  - `PADRead` `0x800B76BC`; the game's calls to `PADInit`/`PADRead` are at `0x80040B14` / `0x80040BC8`.
  - The game divides the main stick by **88** and the C-stick by **64**. The real stick gates reach ~87 and ~74, so a full ±127 saturates at ~69% of the travel.
- **Fielder movement (checked in the game, October 15):**
  - Each port's input packet is at `common+992+port·368` (`common = *(0x8103D118)`); `+12`/`+14` are the stick axes as s16.
  - The fielding decoder `0x8088540C` (called from `0x80884FE4`) only accepts input while a human moves a fielder. It copies those axes to `field+656`/`+658` (`field = *(0x8103E708)`) and returns `field`; early exits return the packet.
  - `0x8096A690` reads that vector: it stores the angle in `field+676` and sets `field+672 = 1` when either axis is above 8 (stick tilted).
  - A full diagonal of a round stick, `(60, 61)` after the GameCube gate, makes the fielder walk; the keyboard, `(87, 87)`, makes him run. Widening only `+12`/`+14` during the decoder, and restoring them afterwards, was not enough: the fielder kept walking.
  - **Fix:** the runtime marks the port when the decoder accepts the input, and on the next `PADRead` it turns that port's main stick into a square: same direction and the radius on each axis. So an unscaled `(90, 90)` becomes `(127, 127)`, like the keyboard. With captures every 1.5 s in a test match with manual fielding, the mark only turns on in the fielding view; it stays off while pitching and batting.

- **Input objects:** they are C++ classes with a vtable. With `base` = `PADRead` buffer − 1648: GC controller at `base+1104`, KPAD at `base+560`, combined input at `base+16`. Each keeps a ring of samples.
- **Integer to floating point:** `0x80040268` converts with the CodeWarrior trick. It uses the constant `0x4330000080000000` from `r2-31664` (`0x8031BD90`); if that constant gets corrupted, all signed conversions fail.
- **KPAD/WPAD:** linked the same as in Mario Kart Wii.
  - `KPADRead` `0x80104C4C`, `KPADInitEx` `0x80105378`
  - sampling callback `0x801056A4`
  - `WPADiInitSub` `0x80108ABC`, `WPADInit` `0x80108CCC`
- **Bits:** Wii Remote A = `0x800`; Nunchuk C = `0x4000`, Z = `0x2000`; GC A = `0x100`, A+Start = `0x1100`.

Sources: `wiicompiled-mlb-pad-stick-range.patch`, `config/wiicompiled/rl8e54-data.csv`, `docs/en/wiicompiled-feasibility.md`.

### Buttons in a match (2026-12-25)

From decompiled code (`0x80CA3C1C`, `0x80962EBC` at 100%) and the assembly of `0x80CBDF88`, `0x80885074` and `0x8088540C`; GameCube controller buttons:

- **Defence, throw to a base** (`0x8088540C`, `field+0x294`): X 1st, Y 2nd, B 3rd, A home. With `common+0x6C1` set, A plus a direction.
- **Pickoff** (`0x80CBDF88` builds the signals `big+0x377F8`: `0x100` / `0x200` / `0x400` = 1st / 2nd / 3rd; `0x807D5EBC` picks the base if there is a runner): X, Y and B. With the pitcher's other setting, B plus a direction.
- **Runners with the ball in play** (`0x80885074` -> `field+0x288`): Y all advance (`0x80962EBC`), X all go back (`0x80962F90`), B plus a direction sends one, A plus a direction brings one back.
- **Bases by position:** the runtime swaps B and X on modern pads in a match, in the scene of every mode (409, 411, 412, 413, 415; up to v0.2.0 only 409).

## 12. Save data, NAND, SYSCONF and ES

- **Title:** `00010000/524c3845` (disc title). The save is `title/00010000/524c3845/data/pm3usma.dat`.
- **IOS:** the disc TMD asks for IOS33 (`tmd.bin` `+0x184` = `0x0000000100000021`). The game prints the version in its boot `OSReport` ("Firmware: 33.14.24").
- **Disc header in low memory:** `0x80000000` = `RL8E`, `0x80000004` = `0x35340001` (maker "54", disc 0, version 1). The runtime used to write Mario Kart Wii's maker "01" and disc 1, and used "RMCP" as the fallback code; since the patch `wiicompiled-mlb-disc-identity` it uses MLB's.
- MLB Life, Season and League write save data.
- **NAND:** the game uses the SDK's NAND/ISFS libraries on top of IOS.
  - `NANDInit` `0x800D0640`, `libState` `0x8031B778`.
  - It asks `ESP_GetDataDir` (`0x80064044`) for its own directory (`0x802D3AE0`).
- **ES requests (`/dev/es`):**
  - ioctlv 22 `ES_GetConsumption`: a disc title has no entries.
  - ioctlv 29 `ES_GetTitleDir`: `"/title/%08x/%08x/data"`.
  - ioctlv 27 `ES_DIGetTicketView`: `0xD8` bytes. `+0x0C` console ID, `+0x10`/`+0x14` title ID, `+0x18` access mask `0xFFFF`.
- **SYSCONF:** section 2.
- **Season mode save** (`pm3usse<slot>.dat`): format, free space, loading and saving in [Season mode › Season save file](#season-save-file).
Section sources: `wiicompiled-mlb-nand-es.patch`, `hle/mlb/sc_check_status.cpp`, `docs/en/mods.md`.

## 13. Identified libraries and functions

**Build dates of the SDK modules** (tags in the binary):

| Modules | Date |
|---|---|
| THP, EXI, SI, DVD, VI, AI, AX, DSP, SC, ENC, KPAD | Aug 8, 2007 |
| RFL | Sep 5, 2007 |
| PAD | Oct 3, 2007 |
| GX, NAND | Dec 11, 2007 |
| OS | Jan 30, 2008 |
| HBM (HOME Menu) | Feb 7, 2008 |

- **Compiler:** Metrowerks CodeWarrior (there are identifiers from its runtime and from MetroTRK); the exact version is not identified.
- **Libraries present:**
  - Nintendo's JSystem: J3D, J2D, JAudio2/JAS, JStudio, JMessage, JGadget
  - HOME Menu (`homebutton::*` from `0x80064248`, `nw4hbm`)
  - Broadcom Bluetooth stack
  - MetroTRK
  - RVL SDK
- **Absent:** there is no NHTTP, DWC/GameSpy or sockets (their strings were not found), nor AXFX reverb.
- **How the 1,794 functions were named** (`config/wiicompiled/rl8e54-functions.map`, format `<address> <name>`):
  1. Signatures from the Dolphin database (`totaldb.dsy`), accepting only unique matches: 1,375 functions, among them `gx.a` 108, `os.a` 105 and `dvd.a` 63.
  2. Alignment of the link order with the Mario Kart Wii map between common anchors: 118 more (≈97% accuracy in hold-out tests).
  3. Names from dtk.
- **Equivalences with Mario Kart Wii** (useful for porting MKW code or hooks): `InsertAlarm` `0x8009B448`, `OSSaveContext` `0x8009CCD8`, `__OSThreadInit` `0x800A3C0C`, `__OSTimeToSystemTime` `0x800A53A4`, `OSLoadContext` `0x8009CD58`. `config/wiicompiled/rl8e54-data.csv` translates 65 data addresses from MKW to MLB, each with the instruction that proves it.
- **No address yet:** `VIInit`/`VIConfigure`, `PADInit`, `OSInitAudioSystem`, `__OSInterruptInit`, `OSGetCurrentThread` and a few more. Some may not exist because the linker stripped them.

## 14. Game quirks that matter when porting

| Quirk | Consequence |
|---|---|
| Sound measures time in 5 ms loops | If the timer is late, the commentator gets cut off and clicks are heard (section 4) |
| The main thread does not yield during long computations nor in "NOW LOADING" | With cooperative threads, the others get no turn; switch points are needed |
| The heap takes the whole arena almost to the byte | The arena top has to be `0x817FFD40`, and the REL BSS has to end up at `0x8102B0C0` |
| The game erases the game code from low memory | It cannot be used to tell which game is running after boot |
| 512×480 copy onto a 512×512 texture | A partial copy is valid; the emulator must not reject it |
| Jump tables without a prior comparison | A static translator must recognize the index bounded with `rlwinm` |
| Getters inside other functions, called through a vtable (`0x80664C20`-`0x80664C38`) | They have to be added to the function map or the indirect jump fails |
| GC stick divided by 88/64 | A modern controller needs its travel scaled |
| `OSInit` waits for the SYSCONF and `RFLWaitAsync` spins in a loop | IOS callbacks must arrive while the game waits |
| The frame loop only waits for VI when it is early | Below 60 fps the main thread does not block and lower-priority threads, such as the loader, get no turn (section 3) |
| `__AXOutInitDSP` waits for the DSP in an empty loop | The DSP HLE has to call the task's init callback; on x86 the compiler removed the loop and hid that it was missing (section 3) |

## 15. How to keep investigating

- **Function map:** `config/wiicompiled/rl8e54-functions.map`. Adding a name to the map carries it into the translated code the next time it is translated.
- **SDK data from MKW to MLB:** `config/wiicompiled/rl8e54-data.csv`, with the proof for each row.
- **Tools** (`docs/en/reverse-engineering-tools.md`):
  - `tools/identify_sdk_functions.py`
  - `tools/align_sdk_by_anchors.py`
  - `tools/function_data_refs.py`
  - `tools/projectbin.py` (reads and rebuilds `project.bin`)
  - `tools/packwii.py` (exports and imports the textures of a `.pack`)
  - `tools/stadium_re.py` (checks the stadiums: `PJ7M` models and `tbl` table) and the Blender add-on `tools/blender/powerpros_stadium`
  - `tools/roster/` (converts rosters)
- **Watchpoints in the recompiled game:** `WIICOMPILED_DEBUG_WATCH=<address>` reports every write to that address, with the call stack. That is how the phrase clock was found.
- **Audio diagnostics:** `WIICOMPILED_AUDIO_DUMP=<file>` saves the final mix to measure clicks.
- **Still to investigate:**
  - `.pack` objects other than textures and stadiums: player models, `SURF`/`SURG` layers and motions
  - what is pending for the stadiums (placement flags, plane trees, effect of each surface)
  - text of the `PCD`/`TCD`/`SID` `.dat` files
  - structure of the teams and lineups beyond what is mapped
  - MLB Life logic
  - the ~450 getter candidates in the middle of functions
  - names of the REL functions (43,088 unnamed)

When adding something to this document, state where it comes from (disassembly, runtime or observation) and the version `RL8E54`.

## 16. Translator GX bursts (RL8E54, source audit 2026-10-29)

The current generated tree contains 51 calls to `GX_HLE_FIFO_WriteBurst` in 33
functions. Inspecting their buffer construction identifies five pure BP sites:
`0x800C7114` (2 registers), `0x800C7DC0` (3), and three paths in `0x800C745C`
(16 each). A length divisible by five is insufficient: other sites contain draw
attributes. This is static evidence. Q75 attempted to batch `0x61` packets, but
was removed: Switch dispatch selects HLE natives for those three targets before
their generated bodies. Across 17 complete intervals of the Q76 run there were
zero BP candidates and submitted blocks. Sources: `native_cpu_calls.inc`,
`abi_bridge.h`, `hle_stubs.h`, and the private Q76 capture.

The runtime audit found ordinary RAM stores that do not notify the
`GxGuestWrite` epoch; DCFlush/DMA alone do not cover every writer. That epoch
cannot establish that a guest list stays immutable during a concurrent read.
Sources: `runtime/include/memory_access.h`, `memory.cpp`, `gx_guest_write.h`,
and `gx_dl.cpp` in the pinned Switch tree; private report
`local/tmp/cpu/GX-Q74-guest-epoch.md`.

## 17. Material presets and GX descriptors (RL8E54, HLE1, 2026-10-29)

Sources: inspection of translated `800452E4`, `80044B7C`, `80053464` and the
pinned runtime/Aurora sources; private differential host tests under
`local/tmp/cpu/HLE1-test/`. These are source and host-test observations, not GPU
image validation.

The textured `800452E4` preset applies `GXSetTevOp(GX_MODULATE)` to one stage
and sets another stage's inputs and operations individually. Aurora's
`GXSetTevOp` emits four BP registers in color/alpha/color/alpha order. If the
live `tevc` and `teva` registers already match that preset's result, each
intermediate value equals its final value. Reusing the result and combining the
four writes preserves every FIFO byte and `bpSent=1`. Remembering only the last
argument is insufficient: intervening setters can modify those registers.
Display-list recording retains the original path and its partial writes on
overflow. Combined `COLOR0A0/1A1` channels emit two identical XF control words;
computing the word once preserves both writes and `bpSent=0`.

Guest `GXTexObj` decoding depends only on its 32 bytes. The user-data word at
`+16` can be excluded from the descriptor key and returned separately using its
current value; invalid metadata still returns zero. HLE1 compares all remaining
descriptor bytes, without relying on generations to establish equality. Direct
snapshots require a fully writable RAM page; page crossings and other mappings
retain the original scalar accesses. No texel contents, host-object identities
or load results are reused: P19/G7, upload flags and DCFlush/DMA invalidation
still govern those operations.

Aurora's TLUT identity depends on data pointer, format and entry count; its
version changes with the digest. A3 permits skipping the digest under a matching
tracked generation. Initial HLE1 remembered the last answer by value; the
revision retains 128 identities to support alternating palettes under that same
contract. It keeps no pointers into the relocating Abseil map. At 4096 identities
the original path clears the map even if the next key already exists; this must
also defeat the shortcut. Non-A3 calls invalidate the memo because they can
update versions without a generation notification. `GXInitTlutObj`, replacement
registration and `GXLoadTlut` still execute.

The revision also captures descriptor shadows directly from fully writable flat
RAM pages, returning the same four big-endian words from the 32-byte snapshot.
The decode-cache hash mixes the data address before shifting to select a bucket;
the first formula discarded its address bits before they could affect bucket
selection. Evidence: phases 69/72 and host differentials. Initial measurements
and limitations are recorded in the [Spanish HLE1 report](../hle-model-round1.md).

P21 map corrections confirmed by P23: `80044B7C` increments the texcoord count
at `gfx+8592`; `80044B54` resets it, and `GXSetNumTexGens` receives its low eight
bits. `800613BC` also clears `gfx+8588`. In `80053464`, `gfx+8283 != 0` selects
linear filtering; zero selects nearest. The preload field at `slot+124` overlaps
the following slot's `+4`; only its sign is tested.

## 18. Geometry FIFO and cached lists (RL8E54, 2026-10-29)

Sources: `gx_fifo.cpp`, `gx_stream_common.h`, `gx_dl.cpp`, the translated
quad/matrix routines described in P21, and host differentials under
`local/tmp/cpu/GX-batch2-test/`. F32 conversion copies bits without applying
`frac`. Components are consumed before `SubmitAttribute`, leaving the last word
in ring scratch; vertex completion updates flags before `GXEnd`. Shortcuts must
preserve those call-boundary states as well as final values.

XF dispatch waits for `5 + 4*(countWords+1)` bytes. The final word must preserve
the order of `GXCallDisplayList`, `GXMarkFrameWork`, then consumption. Simple-list
scan records already hold the index bounds and formats required for array
preparation. The synchronous path without CP writes or flattening can read these
tables directly; the HLE worker retains the copy-based path because its waits
can service callbacks. See the [Spanish GX batch2 report](../gx-batch2.md).

## 19. Array preparation and VAT rows (RL8E54, 2026-10-29)

Sources: `gx_dl.cpp`, `gx_stream_common.h`, `memory_access.h`, and table setup
in `memory.cpp`. A nonzero writable coarse bias proves a full RAM page without
executable bytes. If the span stays inside that page, `(bias-1)+base` matches
Contains/GetPointer resolution. Read the current bias on every call and retain
general resolution otherwise, especially for crossed and partial pages. Vertex
and XF arrays retain their different span calculations and stride handling.

Vertex-state generation also changes for descriptor-only writes, while VAT
rows may remain equal. The existing G6/A3 mirror tracks each row's hash and
validity. Only a valid row with a clean, matching HLE hash can bypass comparisons
without changing setter calls. Partial publication invalidates the row bit even
though an older hash remains stored. See the [Spanish preparation report](../gx-preparation.md)
for local evidence and limitations. No new console measurement has been made.

### Render-target memory compression (P30, 2026-10-29)

`dk_objects.cpp` now allows hardware compression directly for color and depth
render targets, with no environment switches. Formats, resolution, shaders and
draw regions remain unchanged. This targets EFB memory traffic across the
opening shot's roughly 60 passes. In the pinned deko3d source,
`dkImageLayoutInitialize` selects the memory kind and rounds size/alignment to
large pages; the existing allocator honors both, and `dkImageInitialize` sets
the corresponding mapping. This is storage compression with no extra texel
quantization. Two clean handheld runs, with matching configuration and teams/stadium
confirmed by the user, recorded GPU p50/p95/p99 of 17.0/21.0/21.25 ms (control)
versus 16.0/20.0/20.0 ms (compression) in the heavy windows. Presents/s:
52.6 → 53.0; late: 592/1579 → 541/1591. This suggests roughly 1 ms less GPU
time, but is not an identical-frame comparison: the windows mix scenes and
have different pass counts; clocks were not logged. The user saw no graphical
differences. Pixel equality and sustained 60 fps have not been demonstrated.
Private logs: `nxlink-P30-before-compression-20261029-230826.log` and
`nxlink-P30-compression-20261029-225915.log`; details in `docs/traspaso.md`.

### Alpha conversion and XF FIFO entry (P31–P32, 2026-10-29)

P31 reuses `tev_byte_f32` for deko3d GX shader alpha comparison, preserving the
clamp and resulting byte while replacing the separate round/conversion path.
`kTevFastSeed` changes so cached modules cannot hide the rewrite. The host test
extracts the real rewrite function and checks all 1,065,353,217 positive floats
from 0 to 1, clamp edges, fallback and idempotence. The combined P32 console
probe, without extra diagnostics, does not establish a gain over P30: the heavy
window recorded 52.9 fps and GPU p95 20.75 ms. Two gameplay windows recorded
59.7/59.2 fps and GPU p95 14.25/14.50 ms, with no failed or skipped shaders.
A matched control and image comparison remain outstanding; details in `docs/traspaso.md`.

P32 targets `HleFifoWriteGeneral` (~2–4% of P29 late-frame samples). Its existing
incomplete-XF word append now runs in the small `HleFifoWrite` entry, avoiding
the large parser's entry/exit for intermediate matrix words. The last word,
display-list recording, short writes and rejected cases retain the previous
parser. Phase 83 records folds into phases 75/82 of the Switch patch. Tests
passed 4,875,000 differential operations and 3,000 alias cases with FIFO/VTXF32
enabled/disabled, plus a regression checking that intermediate words bypass
the general parser. P11 confirmed identical reconstructed runtime/Aurora trees.
No new switches or instrumentation; no CPU frame-time or fps gain is claimed yet.

### Partial vertex changes through plans (P33–P34, 2026-10-30)

P28 plans accelerated forced or unchanged publications but fell back to
`GXSetVtxAttrFmtRun`/`GXSetVtxDescRun` when one entry changed. P33/P34 locate the
first change, queue only the preceding unchanged probe prefix, and apply the
forced tail through precomputed masks. Logical probe order, counters, dirty
bits and intermediate NRM/NBT effects remain intact, including intermediate
changes whose final value matches. Unsafe inputs and non-A3 modes retain the
fallback. Phase 82 folds are recorded as phases 84/85; no new switches or
instrumentation.

Paired host routine benchmarks with a mocked FIFO went from 72–86 to 21–45
ns/call for partial VAT and 38–64 to 15–22 for partial VCD. Unchanged/forced
cases stayed nearly equal. These are not Switch or per-frame timings.
Tests passed 160,121 differential publications, 24,064 directed mask/normal/flag
cases and six negative controls; P11 confirmed identical reconstructed trees.
The P34 console probe, without extra diagnostics and with a warm cache,
recorded 53.3 fps in the heavy window (GPU p50/p95/p99 13.25/20.75/21.00 ms;
584/1600 late frames, 581 with GPU >16 ms). Five gameplay windows recorded
58.8–59.6 fps and 457/8896 late frames, 25 with GPU >16 ms. No failed/skipped
shaders or deko3d messages. A causal CPU frame-time or fps gain remains
unproven without a matched control and replay. Capture ended normally and
P34 remains installed. Full table and limitations are in `docs/traspaso.md`.

### Vertex colors outside the general FIFO parser (P36, 2026-10-30)

Immediate FIFO float attributes already had a fast path, but every color write
still entered `HleFifoWriteGeneral`. P36 uses the same color decoder and
attribute completion through a separate router; the previous body becomes
`HleFifoWriteGeneralSlow`, keeping the float entry's stack small. It handles complete words and
one/two-byte fragments that do not cross the color boundary, preserving
scratch bytes, offsets and state observed at each callback. Crossings,
insufficient room, recording and rejected cases retain the general parser.
No new state, counters, logs or switches.

Tests passed 4,875,000 differential operations, 3,000 aliases and 168,237
directed states across three configurations. The regression fails on P34's
general-parser entry and passes on P36; alpha/completion/recording mutants
were caught. Host medians with mocked Aurora went from 123.731 to 106.604
ns/packed color and 135.610 to 115.934 ns/color written byte by byte. These
are PC routine timings, not Switch frame-time or fps gains.
P11 and the Horizon build passed; final assembly retains the float entry's
32-byte stack frame. P36 has not yet been sent to the console.

**Bat contact and the ball:** the play-camera application route was inspected
(`0x808F1C5C` → `0x80C779D4`, returning at `0x808F1CD8`). This does not identify
ball physics. Previous late Q samples include model preparation/FIFO work,
but only sample beyond 17 ms; physics earlier in the same frame cannot be
excluded. Mixed windows have no contact/flight markers. The ball's
contribution versus fielding/camera/rendering remains unresolved;
trajectories, collisions and simulation frequency are unchanged.

## 20. Lighter graphics options (GFXOPT, phase 1, 2026-10-30)

`RL8E54`; static analysis (dtk asm and the translation). REA does not open PowerPC. Profile: `nxlink-MLBPowerPros2008-20261029-223358.log` with `elf-syms-P29.txt`; scripts in `local/tmp/cpu/GFXOPT/`.

- **Cost per draw (measured, correlation):** over 9 match spans of 30 s, 165 to 425 display-list calls per frame against 6.4–14.4 ms of main thread: 28.7 µs per call (game 12.3, GX 13.7, rest 2.8). This is the all-in cost per drawn mesh, not only the draw itself.
- **Player shadows:** real projected shadows.
  - The character (constructor `0x806D83F0`, vtable `0x80D5EFF8`) has its body at `+0x3E0` (`0x806E2704`), 13 parts at `+0x550`..`+0x13D0`, a round shadow at `+0x14F0` and three shadow projectors at `+0x1600`, `+0x17D0` and `+0x19A0` (class `0x80146308`, constructor `0x8000EC70`).
  - The projector stores the light direction at `+0x150` (default (0, −1, 0)) and the flattening matrix at `+0x194`, rows (1, −Lx/Ly, 0, 0), (0, 0, 0, 0), (0, −Lz/Ly, 1, 0). It follows the skeleton of the model at `+0x160`, draws with `0x8000F400` and loads matrices with `0x8000F574` → `0x80046198`.
- **Shadow mode:** `0x806DA22C(character, mode)` detaches the four shadows and stores the mode at `+0x3A8`: 0 none; 1 round shadow (`PWM_mdl_main_Common.pack` `+0x38`, 4 triangles); 2 and 3 projected body shadow (`+0x4E8`, 690 triangles, skinned) plus two items (`+0x52D4`/`+0x6514` or `+0x5BF4`/`+0x6ED4`, 72–80 triangles); 3 also sets bit 7 of `+0x148` (`0x8000EB54`). Only `0x806DA4E8` (visibility) and `0x806DAF80` (shadow placement) read `+0x3A8`. No caller uses the return value.
- **The 28 small per-player passes are not shadows:** `0x806CE608` (object at body `+0x148`) composes each character's textures in 2D with `0x806CC2EC`/`0x806CC9DC` and copies them at 128 × 128 (RGBA8, then RGB565).
- **Crowd:** `0x80C5DA4C(scene, level)` does not depend on attendance.
  - The level is kept at `+0x7B8`; it is 2 when scene `+0x6B0` is 0. Level 0 hides types `0x14`/`0x16` (F); level 1 hides `0x13`/`0x17` (S); level 2 hides all crowd; 3 or more shows everything.
  - With `config+0xD == 3` (`0x8080B548`), `0x80C5EC94` sets level 2: empty stadium.
  - Every frame `0x80C60A94` decides each placement: tree A (`0x80C86068`), table `+0x6B8` and frustum sphere test (`0x80CCB2F4`), applied through the node's virtual `+0x10` (`+0x5F0`). Other functions write fixed table entries (`0x80C5D520`, `0x80C60D2C`, `0x80C782D8`…).
  - In the 40 stadiums with a table: 28 to 45 crowd meshes per stadium (S 469, F 421 and C 246 in total). The stadium's own shadow pieces (`0x06`) are 68 meshes in total.
- **Effects:** `game_effect.pack` (record `0x461`, loaded by `0x80877D98`) holds 6 single-mesh models. Effect class `0x80145F08` (`0x8000B040`, allocation `0x8000AD2C`, setup `0x8000AF28`). The 21 effect spawners (`0x8088FBF8`..`0x80892CB0`) first ask `0x8088FBC0`, which returns 0 when `common+0x22` is set and `config+0xD != 3`. `common+0x22` is a general match flag (about 70 readers). `0x80AA4650` clears it briefly to force `0x80891A50`. `0x80891520` does not ask.
- **Camera:** `0x80054BEC(camera, degrees)` sets the field of view (`+0x1D8`, focal `+0x1C4`, bit `+0x80 |= 2`). The play shot `0x808F1C5C` computes it once per shot from `[0x8103E708]+0x6C`, and the copy `0x80055300` carries it to the main camera. Still unknown: which shot is used for fouls and fly balls behind the catcher.
- **Engine:** `0x80022840` queues nodes by priority (`0x8031ABD8`) and `0x80023188` draws them (virtual `+0x1C`). Generic model draw: `0x80015C10`; per mesh: `0x800614A8` → `0x80061150`. Per-mesh colours: `0x80061220`, with the flag `0x8031AFD0` from `0x80060C60`. `0x8001EAE0` draws the 2D/sprite class (`0x80146A88`; orthographic in `0x80048D74`).
- **Randomness:** LCG `0x41C64E6D` in `0x8001926C`..`0x800195E4` and `0x8012466C`; not reachable (direct calls, 4 levels) from the shadow, crowd or effect code.

### Bat and ball shadows (GFXOPT3, 2026-10-30)

- **Bat** (constructor `0x806E4BC0`, vtable `0x80D5F8B0`, `0x654` bytes): models at `+0x40`/`+0x150` from `PWM_mdl_main_Common.pack` (`0x6A1`): `pM_bat_R`/`pM_bat_L`, cracked (`pM_bat_crack_*`) or broken in two (`pM_breakbat_root_*` and `pM_breakbat_ahead_*`), by the type at `+0x284` (0, 2, 1) and the side at `+0x288`. It has its own shadow projectors (`0x80146308`) at `+0x2A0` (`pM_bat_shadow`, 128 triangles, or `breakbat_root_shadow`, 110) and `+0x470` (`breakbat_ahead_shadow`, 90).
  - The batter's is at character `+0x1C20` (subclasses `0x806E4248`, `0x806E2938`) or `+0x1C30` (`0x806E5810`); another at `+0x70` of the match player set (`0x80894694`), attached by `0x80895194` to the character in position 9. It follows hand bone `0x12` (`0x806E43A8`, `0x80894BEC`).
- **Bat shadow switch:** byte `+0x640` (1 at construction). `0x806E5070(bat, v)` stores it and calls the visibility `0x806E4DBC` (slot `+0x10`, only through the vtable), which shows the projectors only while `+0x640` is set. The game clears it in `0x806E29F0` and `0x807A1608`. The character-with-item visibility (`0x806E45A4`, `0x806E2C64`, `0x806E5AB8`) also changes it and then calls `0x806DCB24`, which stores shadow visibility at `+0x1BC8`.

- **Player bat type** (December 3, 2026, static analysis; starting point: PROMAKER95's AR codes, `0105CEE7 0000000x` and on every `0xE4`): byte `+0x57` of the unpacked record (`0xE4` bytes; getter `0x80582574`). Values 0–`C`; per those codes, 7 silver metal, 8 red metal, 9 blue metal, `A` black metal, `B` pink wood, `C` fielding-practice wood (0–6 unnamed, wood).
  - **Look:** `0x806E4F24(bat, type)` stores the type at `+0x28C`, finds the texture in `PWM_mdl_main_Common.pack` (`0x6A1`) through the 13-entry table `0x80D5F878` and, for types 7–10, gives both bat models (`+0x644`, `+0x648`, fields `+0x10`/`+0x14`) another material pair (`0x400576A0`/`0x400576C4` instead of `0x40058EE0`/`0x40058F04`): metal has its own material. Called by `0x806F0B30` and `0x80C159A8` (through `0x806C0504`, identity table `0x80D56A88`).
  - **Hit sound:** `0x80C937D4` (on contact) plays effect `8211` (`0x808A04B0`) for types 7–10 and `8210` otherwise: metal bats sound different.
  - **Bat breaking:** `0x80C94210` (called from `0x80C90DA8`) computes the chance of breaking the bat: `0.001 + 2e-6 × (speed − 80)²` (pitch speed), plus a term from `0x80776694`, `− 0.0005 × (contact − …)` (record `+0x72`) and `+0.005` when the teams' `+0x803` difference is below −4. With mode `[0x8104E1D8] + 13` == 4 it is scaled by table `0x80D31A2C` / 100 (per type: 0, 105, 104, 103, 102, 101, 100, and 0 from 7 on). For types ≥ 7 the chance becomes 0 unless `0x80CBACB4` (mode 11 or `0x80A2FF50`) says otherwise: metal bats (and `B`, `C`) don't break. `0x807D567C` rolls it.
  - **Hitting:** no other read of the type in the match engine; no effect found on contact, power or ball flight. Other reads: edit/create menus (`0x80820080`, `0x80823CB0`, `0x80589098`, `0x805863A8`), packing (`0x8082B818`) and MLB Life (`0x80A722F0`, `0x80A730A0`, `0x80A8659C`, the last one writes `+0x149` depending on whether the type is 6).
  - **In-game test** (December 4, 2026, Arrange, writing `+0x57` = 7–10 into the 40 records of each team from `0x8105AAC8` and `0x8105CE90` through the live channel): the match starts, the bats show up as colored metal and the hit sounds different.
- **Match weather:** byte `0x8106D5AD` (PROMAKER95's AR code `0106D5AD 000000xx`): `0x69` rain, `0x61` fair. Written before an Arrange match starts, the match is played in rain (tested December 4, 2026).
- **Hand and glove shadows:** the character's projectors `+0x17D0`/`+0x19A0` (`pM_U_hand_R/L_shadow`, `pM_U_glove_R/L_shadow`), by `+0x60`/`+0x64` (0, 6, 7, `0xB`, `0xD` = hand). The helmet has no shadow of its own.
- **Ball shadow:** not a projector but a plain model (`0x80015940`, draw `0x80015C10`) from `model_game.pack` (`0xC`) `+0x3400`: 1 mesh, 74 vertices, 144 triangles, the ball mesh flattened (scale x = z = 0.94, or 1.72 with `config+0xD == 8`; y = 0). The ball in play and its shadow are created by `0x808EEE44` with `0x808F0200` (shadow at `[obj+0x98]`, ball `+0x45E0`). The same shadow is used in `0x80AA5464` (`+0x114`), `0x80895FCC` (`+0x1A50`, match start scene) and `0x80823238`. Cost: one draw per frame (about 15–29 µs).
- **`0x806DBF20`:** ball from `PWM_season.pack` (`pM_ball`) with projector `pM_ball_shadow` at `+0x110`; Season mode only (`0x807D05E8`, `0x80C1575C`).
- **`shadows` option:** with `off` or `simple`, a native of `0x806E4DBC` runs the original with `+0x640` = 0 and restores it afterwards; the ball shadow is unchanged. It is a new native address: re-translate (otherwise the generated indirect dispatch table still holds the translation and the runtime refuses to start: "Stale generated indirect dispatch winner").

### Per-frame visual costs (GFXOPT4, 2026-10-31)

`RL8E54`; static analysis and existing logs (P29 profile, Switch per-pass timings of 2026-10-27). Scripts in `local/tmp/cpu/GFXOPT4/`.

- **Character texture compositor:** the body node `+0x148` (constructor `0x806CE458`, vtable `0x80D5E960`) hangs on the model's texture set (class `0x80016378`, vtable `0x801467D8`). `0x80016654` binds textures on every draw: it calls each node's virtual `+0xC` (`0x806CE608`) with the tables `+0x2C`/`+0x30`, then `0x8005326C`, then virtual `+0x10` (`0x806CEBB4`). The type is at node `+0x10`, set by `0x806CE5F4`: `0x806E27B8` gives 0 to the body and `0x806E2DE8` gives 1 to `0xE` to the parts of `0x806DA6D8`.
  - Type 0: `0x806CC2EC` composes 128×128 RGB565 (uniform and back number, digits at `+0xA8`/`+0xAC`/`+0xB0`, style at `+0xB4`). Type 1 (part `+0x550`): `0x806CC9DC` composes 64×32. Types 7 and 8 (`+0xBF0`/`+0xD10`): `0x806CD0B0` only points at texobj `0x81033AF0`. Other types only choose textures.
  - **Shared buffers:** the singleton `0x81033468` holds the rectangle tables (`0x806CDB94`), a reference count at `+0x680`, the 64 KiB save buffer (`+0x684`), the 128×128 texobj (`+0x688`, image at `+0x6AC`) and the 64×32 one (`+0x6B0`, image at `+0x6D4`). Allocated by `0x806CC1B8`, freed by `0x806CC0E4`. No CPU code reads them. Since every character shares the destination, the game recomposes on every draw of every character, every frame.
  - **Sequence:** copy the 128×128 EFB corner as RGBA8 with clear (Z update off: depth is not cleared); draw the parts (base without blending `0x806CD120`, digits `0x806CD258`, `0x806CD764`); output copy RGB565; `0x806CD8D8` draws the saved corner back and the context is restored. Left changed: the material cache (`0x80053174`), blending, alpha update and byte `ctx+0x205B`.
  - **Cost:** 4 passes per character; in the pitching view with 7 characters, 1.54 ms of GPU in the composition passes plus ~0.25 ms of copies (Switch, handheld). CPU (P29): 0.17–0.54 ms per frame. `0x8004ABA4` is used only by the compositor and `0x8004BB54`.
- **Environment map (reflections):** handler `0x8000C8E0` (vtable `0x80146018`, `0x28` bytes) has 2 passes: `0x8000DC70` returns 2. The current pass is at `0x8031AFC0` (`0x80060DD0`/`0x80060DDC`). `0x8000C968` draws normally in pass 0 (`0x80060B68`); in pass 1 it calls `0x8000CD0C`: UVs from `0x8000D770` and a second additive draw (blend 1, 4, 1).
  - Created by `0x806DB730` for part `+0x550` when character `+0x50` is 0, 3, 4 or `0x10`, for `+0xBF0` when `+0x68 == 0` and for `+0xD10` when `+0x6C == 0` (textures from `PWM_mdl_main_Common.pack`, `0x6A1`), and by `0x806E529C` for the bat. Other parts use `0x80060ABC`. Cost: 0 to 0.6 ms per frame.
- **End of frame:** `0x800472B4`/`0x800477F8` call `0x8004BB54`, which copies 512×480 of the EFB to `ctx+0x1E80` with clear and draws it back as a 512×512 quad. On Switch these are passes 29 and 30: 0.44 ms copy and 2.1 ms pass, 1.4 ms of it a single quad.
- **Animated stadium:** its code costs ~0 ms. Meshes per stadium (mean of 40): flags 6.4, light towers 13, lamps 2.1, lamp shades 1.8, fountains 1.9, video board 0.8, scoreboard 7.
- **2D class (`0x8001EAE0`):** per sprite it saves the context, sets the orthographic projection (`0x80048D74`), resets the material cache (`0x80053174`, `0x1E00`-byte memset), draws the quad (`0x8004A0B0`/`0x8004A554`) and restores the context. Cost: 0.3–1.3 ms per frame.
- **Per-mesh light colours:** `0x80061220` only acts with `0x8031AFD0` set; it reads the ambient (bytes `+4..+6`) and two light colours (`+8..+B`) and calls `0x800459DC` and `0x80045BCC`, which compare with the cache at `ctx+0x20C0` (`0x80056328`) before calling `GXInitLightColor`/`GXLoadLightObjImm`.

## 21. Ball or strike, count and the window after the call (ABS, phase 1, 2026-10-31)

Static analysis; no console runs. `common = *(0x8103D118)`, `big = *(0x81050A68)`. Notes and scripts in `local/tmp/cpu/ABS/`.

- **Count:** `common+0x1A` strikes, `+0x1B` balls, `+0x1C` outs. `+0x18` is the batter's side (0 right, 1 left): switch hitters change it with buttons 8 and 9 in `0x80869DA4`, and the batter camera mirrors x in `0x80CC5C00`. `+0x3B` holds the runner event after the pitch (3/6 wild pitch or passed ball, 5/7 uncaught third strike).
- **Ball:** the 3D ball is at `big+0x375E8/EC/F0` (velocity at `+0x375F4…`), integrated by `0x807D5714`; `0x37644` is the frames to the plate. The 2D point on the zone plane is `0x37750` (x) / `0x37754` (y), velocity `0x37758/5C`, acceleration `0x37760/64`; it only moves in the last `0x3764C` frames (the break). At the plate the 3D ball's x/y are copied to `0x37C40/44`.
- **The call is `0x80CA9A14`.** Called by the ball-in-flight state `0x80CAEFF4` (when z > 14.09), `0x80C9B38C` and `0x807FC3B8`: the same function in Exhibition, Season and MLB Life. It only compares the 2D point with a rectangle: x between `0x80CBEDAC()` and `0x80CBEDD8()` (right-handed [−5.25, +6.27674], left-handed [−6.27674, +5.25]); y between 4.31739 and 16.21739 (`0x80D32838`/`0x80D3283C`); the edge counts as a strike. Inside: strike (`0x80CA94E4`); outside: strike if swung at (`0x3767A` ≠ 0), else ball (`0x80CA9548`).
- **The umpire never errs at random.** No randomness, difficulty, umpire or setting. The randomness in `0x80CA9A14` only decides runner events: `0x80CA96C0` (`random(1000)`, wild pitch / passed ball) and the uncaught third strike.
- **Uneven edges:** the outside edge has a 1.02674 margin; inside, top and bottom have none. Table `0x80D32F9C` holds the box and the box plus margin (±5.25/±6.27674, 4.31739/3.29065, 16.21739/17.24413). The margin is probably the ball radius (unconfirmed).
- **Location class `0x37714`:** 1 = strike within 0.6 of an edge (counter at `common+0x1A116`, `0x80CBAA18`); 3 = ball within 0.5; 2 = ball more than 1.5 outside; 0 = the rest. Classes 1 and 3 trigger "close call" reactions (`0x806F2E00` → `0x806BA040`, `0x80CAB79C(7)`, `0x80CAAC98(0x19)`). Together with the hidden margin this is the likely source of the feeling that the umpire misses the lines.
- **Same rule without side effects:** `0x80CA93E4` (pure predicate; also a ball if the pitch bounced before the plate, bit 0 of `0x37715`). Other functions use a symmetric ±5.25 without margin: `0x807DE3C0`/`3FC`/`390`/`3A8`, used by the 465-condition evaluator `0x80703A74` (probably commentary).
- **No check swing.** A swing is bit 0 of `0x3767A`; 4 is a bunt shown over the plate; `0x20`/`0x40`/`0x80` are hit by pitch (`0x80CA9DC0`).
- **Simulated at-bats have no location:** `0x80C95980` picks ball (`0x80C95E7C`) or strike (`0x80C96394`) with `random(850)` against a threshold.
- **Add strike / ball:** `0x80CA94E4` (strikes++, voice `0x80CBD430`, gesture `0x80CC51A4(3)`, history `0x80CAA6EC(1)`); `0x80CA9548` (balls++, the pitcher's ball counter in halfword `+6` of `*(common+0x19FAC)`, voices `0x2021`/`23`/`25` and ball four `0x2095`/`0x20B0`, gesture `0x80CC51A4(2)`). Umpire gestures: `0x807A5454` on `*(0x81050A70)+0x108`; 2 ball, 3 strike, 4 strikeout, 6 hit by pitch, 7 walk.
- **At-bat states:** `0x80CB0FC0`, table `0x80EA1330`; state at `big+0x37568`, frames at `0x3756A`. The state is changed by `0x80CBED20(n)`, `0x80CBED50(n)` (only when `0x37569` is set) and `0x80CBECA4` (n+1). States: 0x0D ball to the plate, 0x0E call, 0x11 after the call (`0x80CAFAA4`), 0x14 hit by pitch, 0x17 walk, 0x1F call with runners moving.
- **Window after the call:** in state 0x11 the strikeout (outs++, count reset, event 0x6D/0x6E, voice 0x2028) and the walk (gesture 7, voice 0x202A, event 0x1F/0x23) **are only applied after frame 0x40** (~1.07 s); before that only the count bytes have changed. Entered through `0x80CB2748` when `+0x3B` has no runner event; those go to state 0x1F.
- **Pitch log:** `0x80CB86F4` (x, y−10.267, type, slot), entries at +0x4FE0 of each team's block; the result code at +0x4FE6 is set by `0x80CB8668` (0x89 called strike, 0x8A swinging, 0x8B ball).
- **Display:** the count is read through virtual getters (`0x80626A64`/`A88`/`AAC`; inferred). `0x8063ABCC` only refreshes when balls + strikes + outs changes, and then uses the random generator. `0x8060AADC` places a marker at `0x37C40/44` × 0.5139 and blinks it in state 5.
- **Randomness:** one global generator, state `0x8031A078` (SDA), seeded from the clock in `0x8001926C`. `0x8080B214(n)` returns 0..n.

## 22. Main-thread cost on PC and the Switch natives on x86 (2026-11-01)

Measured with the match benchmark (Yankees–Colorado, CPU vs CPU, scale 1, D3D12) on a Ryzen 5 5500, private tree `local/wiicompiled-pcopt`. Main-thread sampling with `tools/sample_host_thread.cpp`; per-call times with the x86 harnesses in `local/pc-opt/tests` (TSC, warm cache).

- **Main-thread split (baseline):** busy ~36% of the time (~6 ms of CPU per 16.7 ms frame; the rest waits for VI). Of the busy time: translated game code ~34%, Aurora (FIFO decode, pipelines, uniforms) ~23%, call dispatch/ABI ~10%, HLE audio ~5%.
- **Most expensive game functions on PC** (share of all main-thread samples): `0x800BB218` 1.5% and its callee `0x800BACC8` 1.0% (AX library, called by `__AXOutNewFrame` `0x800BA0D4`; ~0.05 ms on the Switch, more here: no native on any platform), reverb `0x800BC3AC` 1.1%, `__ieee754_sqrt` `0x80126AE8` 0.7%, sphere-map pass `0x8000D770` 0.5%, `memcpy` `0x8000626C` 0.4%, `__fill_mem` `0x80006508` 0.35%, light colours `0x80061220` 0.25%, `MIXUpdateSettings` `0x800BFB24` 0.2%, `PSMTXConcat` `0x800A890C` 0.2%.
- **Per-call cost on x86 (translation → native):** `__ieee754_sqrt` 268 → 93 cycles; `__fill_mem` 1,883 → 562 (mixed sizes); reverb 134,000 → 94,000 (mixed cases, including those the native hands back to the translation). `MIXUpdateSettings`: 6,100 → 7,500, **the native is slower on x86** (the idle-voice skip pays on ARM, not here), so it was not ported.
- **Desktop translation arithmetic:** paired-single ops (`ps_mul`, `ps_sum0`, `ps_muls0`) are packed SSE under FTZ, without FPSCR[NI]'s pre-rounding flush; scalar ones (`fmuls`, `fadds`…) apply it (`PpcForceSingleValueInline`). They can only differ on a ±FLT_MIN result coming from an exact subnormal value with NI on. `ps_madd` is a single-precision FMA with one rounding.
- **Translation with dirty write-back (Switch phase 87 on PC):** 30,288 of 48,223 functions change, and the only change is the removal of 1,321,171 register write-back lines. 48,150 functions are byte-identical to the Switch build's translation; the other 73 call natives that exist only on the Switch.

## 23. CPU pickoffs (2026-12-17)

Static analysis of the REL's assembly (`ovl_main.rel`, text at `0x80575654`, rodata at `0x80CEAED0`); not tested in game. `big = *(0x81050A68)`, `common` = the `lbl_1_bss_12058` block.

- **Where it decides:** `0x80CA397C` (called by `0x80CA3B1C` and `0x80CA86EC`) readies each CPU pitch: the frames to wait before pitching in `big+0x37858` (`random(n)` through `0x80658238` plus a base; with runners on and level ≥ 2, 25 + `random(0x9C)`) and the base it throws to in `big+0x378B6` (0 none, 1–3). `0x80CA3C1C` turns that number into buttons (table `0x80D323C8`) and adds them to the pitcher's input (`big+0x377F8`/`0x377FC`). In the at-bat's state 0x0A (`0x80CAE354`) those buttons with `big+0x37733` lead to the throw (`0x80CB25D8` → state 0x18, `0x80CB2628` → 0x19) and add 1 to `big+0x375CF` (pickoffs in this plate appearance) and to the runner's counter (`+0x37BB6` / `BDE` / `C06` for 1st, 2nd and 3rd). `0x80CB0C04` and `0x80961908` reset `0x375CF` to 0.
- **The decision, `0x80CA3DB4`** (returns the base; constants table at `0x80D323A0`): (1) with the probability at `0x80D323E0`[`common+0x6CF`] = {0.95, 0.8, 0.5, 0.2, 0} it does not throw (probably the CPU level; the highest never skips this step); (2) it checks a per-team permission at `[lbl_1_bss_23118] + 0x2B8`; (3) with a lead of more than 4 runs (`0x80CBDEA4`, difference of both teams' `+0x803`) it may not throw (`0x8080B3A0(difference + 90)`); (4) from the runners (`0x80CA34C0`, cases 1–6), outs (`common+0x1C`) and count (`+0x1A` / `+0x1B`) it picks a base and a weight `n`: to 3rd n = 10 (close game, fewer than 2 outs, with `big+0x3768C` < 70); to 2nd n = 5 when the sum of four of the runner's abilities is over 13; to 1st n = 2 × (that sum + a table by count at `0x80D323F4` / `0x80D32400`).
- **The probability, `0x80CA3CC0(n)`:** p = n × 0.84^k %, k = `big+0x375CF`, never under 1% (`0x807D567C(p)` is "true with probability p"). **There is no cap:** with a fast runner n can exceed 100, so the first throws are certain and then fall slowly (×0.84 each). That explains streaks of 10 throws in a row to 1st at the high level. MLB's 2023 rule (two disengagements per plate appearance) would fit a native for `0x80CA3DB4` that returns 0 when `big+0x375CF` ≥ 2.

## 24. The player model: head, pieces and skeleton (2026-12-18)

Decompiled to 100% in the decomp (helpers `codex-gpt-6.3-astra-high`); source in the decomp database (`local/decomp`), not tested in game.

- **The head, `0x806DEB34`** (the player object in `r3`): puts the face in slot `+0x1B0` and the hair or cap in `+0x1C0`, each as (pack, offset inside the pack) through `0x806F0620` and `0x806EB734`. The face comes from a table by face number (`+0x1BBC`, `0x806C347C`): {pack, 8 expression offsets, default hair piece}; the expression is `+0x1BB4` (0–13): 0–6 and 13 are models of the face itself; 7–12 use, for normal faces, common pieces of `PWM_mdl_main_Common` (`0x6A1`, offsets `0x40007880` … `0x4000ABC0`). The hair (`+0x1BB8`, −1 = the face's own) comes from its own table (offset `0x806C3498`, pack `0x806C3490`), or another one for Arrange (`+0x1BD4`, `0x806EB3AC` / `0x806EB3A4`). Success's special characters (`+0x1BCC` ≤ 14) take their head from `PWM_success` (`0xC19`) through their descriptor (`+0x84`, or variants at `+0x8C`/`+0x90`); faces 225–244 get no hair piece. **A new face** would be a pack with the head and its expressions plus one more table entry (the face field is 8 bits: 226 faces in use).
- **Body and equipment pieces, `0x806EBADC`:** loads a fixed list (slot in the object and offset in the pack written in the code) from `Up` (`0x681`), `Middle` (`0x685`), `Long` (`0x684`), `Extra` (`0xBF8`), `PWM_mylife` (`0xF7B`) and `PWM_success` (`0xC19`, 16 of them from a table). `0x806EC6D4` sets each one's variant (about 100 calls on `+0x280`). New equipment pieces would need that list extended through a native, not just a table.
- **The skeleton:** `0xE0`-byte bones in the model object (`[+8]`), rotation (quaternion) at `+0x90` and position at `+0xD0`. `0x806ED2DC` turns two 5-bone chains (from `+0x620` and `+0xA80`) toward a direction (inverse kinematics: the angle between the before/after vectors, rotated about their cross product), and `0x806EE574` turns two bone pairs (`+0xE0`/`+0x1C0` and `+0x2A0`/`+0x380`) about the vertical axis by a turn value. Pieces hang from those bones: a new model has to keep the hierarchy.
- **The appearance screen** (2026-12-18, decompiled to 100%): one editor for Success (constructor called from `0x80730C04`), MLB Life (`0x809B3960`) and a third mode (`0x80A710E8`, unidentified). Constructor `0x80584E20` (vtable `0x80D3AF30`), setup `0x80584FCC`, update `0x805863A8` (page in `m->page`, row in `m->row`). Ten rows on the player record: 0 the face (`+0xE0`, a list of 208 in a 6-column grid; row 3 picks the grid row), 1 and 2 lists of 22 and 29, 4 and 5 lists of 14 and 4, 6–9 the bytes `+0x57` (cap 12), `+0x58` (cap 6; another list by player type), `+0x59` and `+0x5A` (cap 10). Each change updates the preview (`0x806DC920` and neighbours, on the model). On save, `0x8082B818` packs the record: the face in a 12-bit field of word `+0x54` (`0x8082C720`) and the rest in 1–4-bit fields (`0x8082C7E4` … `0x8082C870`). More options run into those widths; the face allows up to 4096 values. The rows' names (their texts) are still unread.

### Head model and draw path (2026-12-18)

Static check against the RL8E54 code, relocated tables and packs. `C` is the character, `S = [C+0x40]` the shared set and `H = C+0x550` the head drawable. Indices below are decimal.

- **Correction to the first paragraph.** The expressions at `C+0x1B0` are textures (`0x806F0620` → `0x8000C330`). The «hair» slot at `C+0x1C0` is a palette (`0x806EB734` → `0x8000C3E0`). The resolved pointers are at `+0x1BC` and `+0x1CC`. The Common palettes selected by `0x806C3498` from `0x80D5CD38` / `0x80D5CD78` have 256 RGB5A3 colours each. `0x806DEB34` clears both slots for faces 225–244 on the ordinary path. Changing the colour adds no geometry.
- **Model per character.** `0x806DC638` → `0x806D86AC` sets `[C+0x48] = S+0x280`. `0x806DA6D8` initializes H through `0x806E2DE8` and selects 6 inline at `0x806DABEC`. `0x806D8800(C, i)` skips an unchanged index, stores the new one at `C+0x50` and hides H for −1. For a valid index, `0x806E34E4` returns `S+0x2FC+0x14×i`. Each model entry (`0x806E1C9C`) has pack, ID, resolved PJ7M and render-state index at `+4/+8/+0xC/+0x10`. `0x800156C4` stores the PJ7M pointer at **`H+0xF0 = C+0x640`**. The model data remain shared.
- **Cap or helmet.** `0x806DC6AC` sets the LOD at `+0x1B70`, `0x806DC6BC` the role at `+0x1B74`. Both set byte `+0x1BC4`. `0x806DCFB4` calls `0x806DD140` for ordinary characters (role table `0x80D5F230`). In Up / Middle / Long / Long2 order, roles 0, 1 and 4 select **helmet 0/5/10/10**, roles 2, 5, 7, 8, 11 and 12 **cap 1/6/11/15** (15 is the generic `pM_L2_head`). Roles 3 and 6 go through `0x806DE6B4` by catcher type at `+0x1B84`. Roles 9 and 10 use the cameraman head 2 or 15 at Long2.
  - **Match.** `0x80895194` → `0x8089513C` (table `0x80E5E830`) maps position 9, the batter, to role 1. At `0x80895294`, virtual `+0x58` of `0x80E5E670` → `0x8088F324` → virtual `+0x64` → `0x8088F370` → `0x806DC6BC`, then `0x8088F324` calls `0x806DD140`.
  - **Preview.** `0x8067B8B8` selects the character at preview `+0x25A0` or `+0x4830` and calls `0x806E4470` with role 1 or 2. The active pointer at `+0x6AC0` is at `+0x14190` on the appearance screen. `0x806DC920` updates the colour selection and marks `+0x1BC5` for refresh.
  - **Other builders in `0x806DCFB4`.** With `[C+0x248]` nonzero, `0x806E05A8` can hide H or select Mii mask 25. For special Success characters, `0x806DF138` takes indices 16/17/18 (helmet01/cap/helmet02) from descriptor `+0x70/74/78` and selects a separate head at `C+0x670` via `0x806D88B8`. With `[C+0x1BD0] != −1` on the remaining path, `0x806E0168` takes the first word of the MLB Life descriptor (`0x806EB390`).
- **Matrix.** `0x806DCFB4` → `0x806DAED4` → `0x806DAF80`. At `0x806DB0E8/F4` the body matrix is multiplied by joint 17 (`[C+0x250]+0x330`, stride `0x30`) and the correction at `0x81033D28` built by `0x806DB9EC`. With byte `C+0x345` set, H also takes the transform at `C+0x348`. `0x80014B38` writes the result at `H+0x90`. The draw uses `H+0xC0` after scene traversal (`0x80014F30` → matrix preparation, `0x80015D60` → `0x800155CC` → `0x80046030`).
- **Draw.** H hangs under `S+0x100`. Its vtable `0x80D5F708` gives `0x80014E38` for traversal. After queuing (`0x80022840`), `0x80023188` → virtual `+0x1C` → `0x80012F3C` → normal `+0x30` → **`0x80015C10`**. The callback at `H+0x104` has type 1 at `H+0x114` and points to `C+0x44` at `H+0x11C`. `0x80016654` → `0x806CE608` installs the face texture and palette at the index from `0x806E4088` (Middle helmet 1, Middle cap 2, other ordinary cap/helmet heads 0) before `0x806CC9DC`.
- **Outline and reflections.** `0x80060B68` → `0x800614A8` → `0x80061150` draws the meshes including the black outline hulls (materials counted from zero, Up cap 1/4, helmet 3/4, Middle cap 2/3, helmet 0/1). Long and Long2 omit them. `0x806DB730` selects the two-pass handler from `0x8000C8E0` for indices 0, 3, 4 and 16. Its second pass (`0x8000C968` → `0x8000CD0C`) draws reflections. The default handler from `0x80060ABC` has one pass.
- **Shadow.** `0x806DA22C` uses a round shadow or the body and hand/glove projectors (`0x8000F400`). The second submesh of the Common body shadow (`0x400004E8`) uses joint 17. H has no separate projector. Drawing another PJ7M with the head matrix and palette remains untested in game.

### The look record and the swappable pieces (2026-12-22)

Decompiled to 100% (unless noted) with names read from the packs; not tested in game.

- **The record, `0x806DCB98`** (character, pointer to 21 integers): applies the whole look at once. Order: role, side, catcher's gear, `+0x1B88`, `+0x1B8C`, `+0x1B90`, hair colour, beard colour, glasses colour, earring side, earring colour, hairstyle, beard, glasses, a palette (`+0x1BB8`, probably skin and eyes), face, uniform, three integers of the number (`+0xEC`..`+0xF4`) and the Mii. `0x806DCD60` does the opposite: it reads the record from the character.
- **Hairstyle (`+0x1BA8`):** 21 models (`pM_hair01`..`21`, −1 = none) by 4 shapes: free, helmet with a right ear guard (`_earR`), left (`_earL`) and catcher's mask (`_hockey`). Only 07, 08, 09 and 12 have shapes of their own; the rest repeat the same model. `0x806DE784` picks the shape by role and batting side. **Beard (`+0x1BAC`):** 28 models (`pM_beard01`..`28`). Hair and beard have 14 colours each (texture and palette).
- **Glasses (`+0x1BB0`):** 14 (`pM_eyepaint01`..`02` and `pM_glasses01`..`12`), with 15 palettes. **Earrings:** one per ear (`pM_earring_R`/`L`), side at `+0x1BA0` (0 none, 1 right, 2 left, 3 both) and 10 colours; when batting, `0x806DE8DC` only shows the one the helmet does not cover.
- **The shared piece set (`S+0x280`)**, `0x14`-byte entries: 6 bodies (`+0x04`), 26 heads (`+0x7C`), 16 Success heads (`+0x284`), 1 Success mask (`+0x3C4`), 14 right hands (`+0x3D8`) and 14 left (`+0x4F0`), 3 ear guards per side (`+0x608`, `+0x644`), 8 chest pieces (`+0x680`), hair [21][4] (`+0x720`), beard (`+0xDB0`), glasses (`+0xFE0`) and earrings (`+0x10F8`, `+0x110C`). A new hairstyle needs one more row in the tables of the loader `0x806EBADC` and in this object, whose size is fixed.
- **Refresh, `0x806DCFB4`:** applies only what changed (`+0x1BC4` pieces, `+0x1BC5` face, `+0x1BC6` uniform) and picks who dresses the character: Mii (`0x806E05A8`), Success (`0x806DF138`), MLB Life (`0x806E0168`, with per-character permissions for hair, beard, glasses and earrings) or ordinary (`0x806DD140`).
- **Shine:** `0x806DB730` gives the reflecting style to helmets (heads 0, 3, 4 and 16) and to the near ear guards; caps and hair do not shine.
- **Placing, `0x806DAF80`:** from the body matrix and the bones (`+0x250`, `0x30` bytes each) it finds the head (17), right hand (11), left hand (16) and hips (6), and hangs helmet, ear guards, hair, beard, glasses and earrings from the head. In Success the cap and mask also have their own offset (`+0x348`, `+0x378`); on a Mii the face is separate (`+0x790`).
- **The uniform, `0x806CC2EC`:** saves the whole drawing state, paints the shirt (`0x806CD120`), the number and an extra, probably the patch (one of four places, `+0x128` of the look) on a 128 × 128 canvas, copies the result to a texture in memory of its own and puts the state back. `0x806CC9DC` does the same with the cap or helmet, at 64 × 32, with its own patch. There is **one** working shirt texture and one cap texture, used again for every character. The memory (three 64 KB blocks) is taken by `0x806CC1B8` and freed by the last user (`0x806CC0E4`).
- **Textured rectangle, `0x8004ABA4`:** (drawer, place, depth, part of the texture, colour, flag).
- **The number, `0x806CD258`:** paints the digits on the uniform texture (ones `+0xA8`, tens `+0xAC`, hundreds `+0xB0`), with different places for one, two or three digits; the chest one uses the place at `+0xB4` (−2 no number, negative back only).
- **Bat:** `0x806E529C` readies it and `0x806E55B4` swaps the model by state (`+0x284`: 0 whole, 1 broken in two, 2 cracked) and hand (`+0x288`).
- **Note:** `fn_1_169060` and `fn_1_16912C` are one function; dtk cut off the final `blr`.

### The character's animation control and its viewer (2026-12-22)

Decompiled to 100% unless noted; not tested in game.

- **The control** (`0xE8` bytes, constructor `0x806E5ECC`) has four channels, each with two animations: `[1]` hips and legs (bones 0–4) and `[0]` trunk, arms and head (5–18). Each keeps file, index, data, frame and the mirror flag. `0x806E6464` sets an animation (part 0 upper body, 1 legs, 2 both) and the first time turns the offsets of the file into addresses.
- **Advance:** `0x806E78E0` adds the frames, goes round or stops, and tells whether it ended; `0x806E779C` puts it at a frame. `0x806E6C88` runs the fade between the previous animation (channel 1) and the new one (channel 0): weight `1 − elapsed / total`.
- **Pose, `0x806E8760`:** reads the bones of every active channel, mixes them (`0x806EA210`), adds a tilt (`+0xC4`) and a turn (`+0xD0`) to bone 17 (the head) and leaves the 19 matrices.
- **Left-handers, `0x806EA3C8`:** there are no separate animations; the pose is mirrored. It swaps the bones of both sides (1–3 and 2–4 in the legs; 7–12, 8–13, 9–14, 10–15 and 11–16 in arms and hands) and turns each one the other way.
- **Hierarchy (`0x806E8DC4`):** parent of each bone: −1, 0, 1, 0, 3, 0, 5, 6, 7, 7, 9, 9, 6, 12, 12, 14, 14, 6, 0. The head (17) hangs from 6.
- **Packed turns (`0x806EA888`, one load out of order):** 32 bits: 10 and 10 for two parts of the axis, 10 for the angle and 2 for the signs.
- **Viewer of a single character** (set up by `0x806C21B4`): camera 100 units away and 10 high with a 22 degree view, two lights read from a pack (`0xBFF`), the model and five drawing layers. `0x806C2480` fits it in its frame. `0x806C2E04` lets go of the bat and `0x806C3120` makes it fly, spinning and falling, until it is past 100 units.

### Mii teams (2026-12-22)

- **The manager** (`0x806510F8`) uses the sources of the RFL library: 0 the console (up to 100 Miis), 2 and 3 Wii Remotes 1 and 2 (up to 10 each), 6 the default ones and 7 the ones made at random, these in three groups (up to 40, 40 and 20) by RFL's origin parameter. It has 40 places.
- **Building:** two teams (`+0x38` and `+0xD4`, `0x9C` bytes) of **12 Miis** each. `0x806CF0D4` picks where they come from: 1 console, 2 Wii Remote 1, 3 Wii Remote 2, 4 at random. With the console's, `0x806CF5AC` puts the ones marked as favourite on one list and the rest on another, and shuffles both; `0x806CF6F8` shuffles the random ones.
- **Process:** `0x806D03C4` is a 39-step machine; `0x806D27DC` and `0x806D3228` fill each team from the other one's list, and `0x806D4040`, `0x806D4C20`, `0x806D5800` and `0x806D63E0` from the Miis kept in the Wii Remotes.

### Rigid attachment after the head (2026-12-18)

- When the pack is available, `0x806EBADC` loads the right ear guard at `S+0x888` (Up, pack `0x681`, ID `0x400806D0`), `S+0x89C` (Middle, `0x685`, `0x4002F010`) or `S+0x8B0` (Long, `0x684`, `0x40023850`). Up has two meshes, one C8 texture and a 256-colour palette. Bit `0x40` of byte `H+0x24` enables traversal in `0x80014E38`. Bit `0x80` selects the alternate path in `0x80012F3C`.
- Initializer `0x80015A98` gets the single-pass handler from `0x80060ABC` (pointer at `r13−0x70AC`, vtable `0x80168A08`) and the default material context from `0x8005EFE4` (`r13−0x70D8`, vtable `0x80168960`). `0x8005F0BC` uses the model root's texture and palette tables at `+8/+0xC`. `0x8005F110` clears the context's temporary root. A standalone PJ7M also needs the file format codes converted to runtime values, as in `0x8000BE08`.
- **Isolated test of `wiicompiled-head-extra`.** With simulated characters in roles 1, 2 and 5, the translated functions submitted the five Up head lists followed by the two ear-guard lists. The helmet reached its reflection call once. With the hook off, the call sequence and return registers matched the original. All 63 converter PJ7Ms submitted their expected lists with the matrix at `H+0xC0`. The test used counters at the graphics boundary. Visible placement, colours, performance and stability still need in-game verification.

### The players around the plate (2026-12-22)

Almost fully decompiled (`0x806F07F4`–`0x806F7334`, a single file of the game; 127 of 130 functions exact); names deduced from the code, not tested in the game. The object holds the batter (`+0`, control `+0x7730`), the pitcher (`+0x22A0`, control `+0x77D8`), the catcher (`+0x3ED0`, control `+0x783C`) and the umpire (`+0x5B00`, control `+0x78A4`). Units: 10.26739 per metre (the mound is at −189.33 = 18.44 m, the catcher at 20.53 and the umpire at 30.53).

- **One frame of the batter, `0x806F1108`; of the pitcher, `0x806F1900`; of the catcher, `0x806F1C98`.** The messages of the play are handed out in `0x806F2B3C` (pitcher and the others) and `0x806F2E00` (umpire).
- **Hands:** `0x806F21EC` (batter, by their animation and side) and `0x806F264C` (pitcher; when throwing it picks the grip by pitch type, hands 12 to 15).
- **Swing timing:** `0x806F3AFC` gives the speed (1.125 to 1.75 times) when `big+0x376A8` is negative, down to −0.1 s; `0x806F3C0C` gives the frames to skip (1 to 6) when it is positive. Outside ±0.1 s nothing is adjusted.
- **The catcher's glove:** `0x806F5814` picks one of ten zones from where the ball goes, `0x806F5A5C` and `0x806F5C98` say how far into it (0 to 1, sideways and up or down) and `0x806F620C` moves the glove, only if the zone changed or by more than 0.02. The points of the reach are three tables of nine in `lbl_1_bss_90F0` (middle, low and stretched out). `0x806F5FF8` picks where they set up before the pitch.
- **The pitcher looks at a runner, `0x806F53E4`:** a random number (400) minus twice one of the runner's abilities (`+0x74`) against a limit that depends on the bases taken and the outs.
- **Home run celebration, `0x806F6BE4`:** by `common+0x3AE` (1 to 4), inning, score and runners; it tells apart the one that wins the game, the one that ties or takes the lead, and the rest.
- **The loose bat:** `0x806F30B0` takes it off the hands and `0x806F3250` moves it every frame with the play (`big+0x37C18`, `+0x37C24`, `+0x37C30`, turn `+0x37C3C`).
- **Warning:** `fn_1_17D7AC` and `fn_1_17D878` are a single function; dtk cut off the last `blr` (there are about 25 such pairs in the game).
