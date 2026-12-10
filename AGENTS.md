# Working agreement

- Keep this recomp project on drive D in its dedicated directory. Preserve the original disc image and read-only synced references.
- User decision, 2026-10-08: prioritize recomp code, native replacements and measured performance work. Do not spend development turns manually playing each inning or repeatedly pitching merely to advance the score.
- User decision, 2026-10-09: use the reviewed recomp/decomp developer guidance to pursue larger measured improvements. Identify the major cost, compare preserved behavior and benchmark from the same saved state; do not equate small diagnostics changes with gameplay or completion progress.
- Use short, targeted integration probes from saved states. Automate control sequences when needed. A full match is a later integration check, not a prerequisite for each code improvement.
- Report linked/translated code separately from validated behavior. Match progress does not increase recomp coverage, and 100% experimental linking does not mean a complete native port.
- Preserve generated game code. Runtime fixes must remain reproducible patches against pinned dependencies; private binaries, assets, saves and traces stay under local/.
- Never commit or publish game content: no disc image, executable, assets (textures, models, audio, video, fonts), generated code, saves or byte dumps. User-facing features such as the launcher must not use game assets either. `tools/check_no_game_data.py` runs as the pre-commit hook; install it with `--install-hook` in a fresh clone.
- Handoff for the next session: `docs/traspaso.md`; environment pitfalls: `docs/trampas.md` (EN `docs/en/pitfalls.md`).
- User decision, 2026-12-10: keep the public page (https://hopeaero.github.io/MLBPowerPros2008Recomp/, sources in `tools/site/`) current. Before every commit or push of a user-visible change, and whenever the user asks for a roadmap update:
  - `tools/site/roadmap.json`: add the work as `doing` (next version) or move it to `done` with its `version` once released; titles and details in both `es` and `en`, written for players.
  - `tools/site/descriptions.json`: when a decomp or RE session learns what a function does, add `{"area", "es", "en"}` for it (one short sentence, no code, no agent match notes; areas: ui, memory, match, season, draft, roster, life).
  - Then publish with `python -I tools/site/build.py --publish` (needs the decomp DB in `local/decomp`; it rebuilds `local/site`, runs the game-data guard on every file and pushes `gh-pages`). Bugs and the latest release are read live from GitHub, so they need no update.

## What to run for a change

Python is 3.12, run isolated (`python -I`); runtime test targets build in `local\wiicompiled-mlb\build` and run from there.

| Change | Check |
|---|---|
| Anything to commit or publish | `python -I tools/check_no_game_data.py --all` |
| `tools/roster/*.py` (roster conversion, Dolphin tool) | `python -I tools/roster/test_dolphin_roster.py` and `test_voice_passthrough.py`; for the conversion, compare `game_data.pack` byte for byte with the runtime / PowerUp+ export |
| `tools/update_manifest.py`, the piece list, `Make-Payload.ps1` / `Make-Release.ps1` | `python -I tools/test_update_manifest.py` |
| `tools/setup/Update.ps1`, `LocalBuild.ps1`, `ProgramItems.ps1` | `python -I tools/test_update_ps1.py` |
| `tools/linux/update.sh`, `build.sh` (`--stage`, `--from-kit`), `make-kits.sh` | `bash tools/linux/test_update.sh` (Linux or WSL) |
| `runtime/src/launcher_update.cpp`, `runtime/include/launcher_update.h` | build and run `mkw_launcher_update_tests`, then build `WiiCompiled` |
| `runtime/src/launcher.cpp` (any launcher change) | `tools/test-launcher.ps1`, plus PrintWindow screenshots of what changed (`tools/probe/winshot.py`) |
| The update flow as a whole, before a release that changes it | the fake-release end-to-end run (`docs/traspaso.md`, «Actualizaciones desde el launcher»): Setup install, `update_manifest.py release` into a folder, launcher with `MLBPP_UPDATE_URL=file:///<folder>/` |
| `tools/site/*` (public page, roadmap, function descriptions) | `python -I tools/site/build.py` (self-checks, fails on a description for a function not in the DB), then look at `local/site/index.html` served locally (`python -I -m http.server -d local/site`) |
| A runtime patch | `git -C local\wiicompiled-mlb\src apply -R --check tools\patches\<patch>.patch` |
| A runtime native (`REGISTER_NATIVE_FUNCTION`, `PPC_NATIVE_OVERRIDE`) or `immediate_overrides` | `python -I tools/native_catalog.py` (regenerates `docs/funciones-nativas.md` and `docs/en/native-functions.md`; `--check` fails when they are stale) |
