# Roadmap

*Español: [ROADMAP.es.md](ROADMAP.es.md)*

**This file is the source of truth** for what is done, in progress and planned. Each line of work has a plan in [`docs/en/roadmap/`](docs/en/roadmap/) with its phases, how it is verified and a checklist. Bugs live in [Issues](https://github.com/HopeAero/MLBPowerPros2008Recomp/issues); ideas and questions in [Discussions](https://github.com/HopeAero/MLBPowerPros2008Recomp/discussions). When something is finished it moves to **Done** with the release that shipped it.

Talk about it: [roadmap discussion](https://github.com/HopeAero/MLBPowerPros2008Recomp/discussions/7).

Updated: November 11, 2026 · latest release [v0.1.7](https://github.com/HopeAero/MLBPowerPros2008Recomp/releases/tag/v0.1.7) (PC) and [Switch v0.1.1](https://github.com/HopeAero/MLBPR2008-NX/releases/tag/v0.1.1).

Two rules hold for everything below: the game stays **faithful to the Wii original by default** (anything that changes gameplay is opt-in from the launcher), and **no game files are ever distributed**: on PC every player builds the game from their own disc; on Switch the NRO is published and players bring their own disc (see [decisions](docs/en/decisions.md)).

## Now

| Line of work | What | Status |
|---|---|---|
| [Bug fixes](docs/en/roadmap/bugs.md) | Reports from players, triaged and fixed in hotfix releases | Ongoing |
| [Performance on modest PCs](docs/en/roadmap/performance.md) | Measure and lower the CPU and GPU cost so the game holds 60 FPS on integrated graphics and older CPUs | In progress: v0.1.6 brought the Switch optimizations to PC (13% less game-thread CPU) and lighter graphics options |
| [OpenGL](docs/en/roadmap/opengl.md) | An OpenGL / OpenGL ES graphics backend for GPUs without Vulkan or Direct3D 12 | Done: OpenGL ES on Linux and Direct3D 11 on Windows play a match and can be picked in the launcher; left to check on native Linux and on a Direct3D 11-only GPU |
| [Minor leagues: AA and A](docs/en/roadmap/minor-leagues.md) | AA and A teams of 30 players per organization in Season and MLB Life, in a native store that uses no game ids, with their own in-game UI | In progress: draft to A, roster screen with L/R levels, growth, office counters and texts done on PC; left: a full season cycle, MLB Life and the Switch |

## Next

| Line of work | What | Status |
|---|---|---|
| [ABS: ball-strike challenges](docs/en/roadmap/abs.md) | MLB's 2026 challenge system (2 per team, automated umpire), opt-in in every mode | Planned: research done |
| [Modding tools](docs/en/roadmap/modding-tools.md) | Better Texture Studio, Season Studio, roster and stadium tools; custom stadiums in Season and MLB Life | Ongoing |

## Research

| Line of work | What | Status |
|---|---|---|
| [Code mods](docs/en/roadmap/code-mods.md) | Mods that change the game's logic (tournaments, gameplay rules, new screens) through a documented mod API, not only data | Research |

## Done

| Release | Highlights |
|---|---|
| [v0.1.7](https://github.com/HopeAero/MLBPowerPros2008Recomp/releases/tag/v0.1.7) | [12-team postseason](docs/en/roadmap/postseason.md) (Wild Card round) in Season and MLB Life; custom PNG marks and logos for Arrange teams; imported uniforms for Arrange teams with the new Uniform Studio |
| [Switch v0.1.1](https://github.com/HopeAero/MLBPR2008-NX/releases/tag/v0.1.1) | Callname mods on the Switch; MLB Life two-way creation fix |
| [Switch v0.1.0](https://github.com/HopeAero/MLBPR2008-NX/releases/tag/v0.1.0) | [Nintendo Switch](docs/en/roadmap/switch.md): native homebrew at 60 fps handheld without overclock, launcher with graphics presets, mods, direct ISO ([releases repo](https://github.com/HopeAero/MLBPR2008-NX)) |
| [v0.1.6](https://github.com/HopeAero/MLBPowerPros2008Recomp/releases/tag/v0.1.6) | New player names (callnames) for the commentators with mods and the Callname Editor; Switch optimizations ported to PC (13% less main-thread CPU); lighter graphics options in VIDEO; Setup no longer flagged by Defender heuristics |
| [v0.1.5](https://github.com/HopeAero/MLBPowerPros2008Recomp/releases/tag/v0.1.5) | Two-way players (Ohtani rule) in every mode; MLB Life role talk with the manager; Texture Studio AI upscaling and Dolphin packs |
| [v0.1.4.1](https://github.com/HopeAero/MLBPowerPros2008Recomp/releases/tag/v0.1.4.1) | Controller hotfix |
| [v0.1.4](https://github.com/HopeAero/MLBPowerPros2008Recomp/releases/tag/v0.1.4) | Real MLB schedules (2002–2026), start year, DH in both leagues, 15/15 leagues, Season Editor, player passwords as text |
| [v0.1.3](https://github.com/HopeAero/MLBPowerPros2008Recomp/releases/tag/v0.1.3) | Season mode past 10 seasons; Linux and Steam Deck kits |
| [v0.1.2](https://github.com/HopeAero/MLBPowerPros2008Recomp/releases/tag/v0.1.2) | Commentary fix, saves in use, stadiums from scratch in Blender |
| v0.1.0–v0.1.1 | First public builds: native PC port, launcher, mods, 2026 rosters, widescreen, Texture Studio |

Decisions behind all of this, with the reason and when to revisit them: [docs/en/decisions.md](docs/en/decisions.md).
