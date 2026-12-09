# SPDX-License-Identifier: GPL-3.0-or-later
"""Play a PowerUp / PowerUp+ roster in MLB Power Pros 2008 on Dolphin, with your own disc.

Builds the game's roster file (game_data.pack) with the roster, from your own disc, and writes a
Riivolution patch that puts it over the one inside project.bin, plus a Dolphin game mod (.json) that
boots the disc with that patch. The disc is not modified and nothing from the game ships with this
tool: everything is built from the disc you point it at. PowerUp+ (recomp build) does the same from
Export Roster > "MLB Power Pros 2008 for Dolphin".

usage:
  dolphin_roster.py <disc> <roster> [--out DIR] [--name NAME] [--dolphintool PATH] [--editor-flags]

  disc     MLB Power Pros 2008 (RL8E54) as a disc image Dolphin reads (.iso, .rvz, .wbfs, .nkit.iso...)
           or its project.bin already extracted. Images need DolphinTool (next to Dolphin.exe); it is
           looked for in the usual places or given with --dolphintool.
  roster   a PowerUp / PowerUp+ roster: the .dat save, the "MLB Power Pros 2008 Mod" .zip PowerUp+
           exports, or a mod folder (mod.toml + roster/*.dat).
  --out    output folder (default: "Dolphin roster - NAME" next to the current folder). Use Dolphin's
           Load\\Riivolution folder to also have the patch in the game's Properties > Riivolution list.
  --editor-flags  keep PowerUp+'s "Custom Player" switch; by default players enter unedited.

Output (OUT):
  NAME.json                          Dolphin game mod: add OUT to Dolphin's game folders (or open it
                                     with File > Open) and boot it; it uses the disc you gave
  riivolution/MLBPP2008-NAME.xml       Riivolution patch: writes game_data.pack inside /project.bin
  MLBPP2008Roster/NAME/game_data.pack  the roster, built on your disc's own game_data.pack
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import powerup_to_2008 as convert  # noqa: E402
from projectbin import Archive  # noqa: E402


def read_roster(path):
    """(name, .dat bytes, roster_ids is 2008) from a .dat, a PowerUp+ export zip or a mod folder."""
    if path.is_dir():
        dats = sorted((path / "roster").glob("*.dat")) or sorted(path.glob("*.dat"))
        if not dats:
            sys.exit(f"no roster .dat in {path}")
        manifest = path / "mod.toml"
        text = manifest.read_text("utf-8") if manifest.is_file() else ""
        return mod_name(text) or path.name, dats[0].read_bytes(), convert.ids_2008_manifest(text)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            dats = [n for n in names if n.lower().endswith(".dat")]
            if not dats:
                sys.exit(f"no roster .dat in {path}")
            manifests = [n for n in names if n.lower().endswith("mod.toml")]
            text = z.read(manifests[0]).decode("utf-8") if manifests else ""
            return mod_name(text) or path.stem, z.read(dats[0]), convert.ids_2008_manifest(text)
    manifest = path.parent.parent / "mod.toml"
    text = manifest.read_text("utf-8") if manifest.is_file() else ""
    return path.stem, path.read_bytes(), convert.ids_2008_manifest(text)


def mod_name(text):
    m = re.search(r'(?m)^name\s*=\s*"([^"]*)"', text)
    return m.group(1) if m else None


def find_dolphintool(given):
    candidates = [given] if given else []
    candidates += [shutil.which("DolphinTool"), shutil.which("dolphin-tool")]
    for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"), os.environ.get("LOCALAPPDATA")):
        if base:
            candidates += [Path(base) / "Dolphin" / "DolphinTool.exe", Path(base) / "Dolphin-x64" / "DolphinTool.exe"]
    candidates += [Path("C:/Dolphin-x64/DolphinTool.exe"), Path("D:/Dolphin-x64/DolphinTool.exe")]
    for c in candidates:
        if c and Path(c).is_file():
            return Path(c)
    sys.exit("DolphinTool not found: pass --dolphintool <path to DolphinTool.exe> (it comes with Dolphin)")


def extract_project_bin(disc, dolphintool, work):
    """project.bin from a disc image, with DolphinTool (Wii discs are encrypted)."""
    tool = find_dolphintool(dolphintool)
    result = subprocess.run([str(tool), "extract", "-i", str(disc), "-o", str(work), "-s", "project.bin", "-g", "-q"],
                            capture_output=True, text=True)
    found = list(Path(work).rglob("project.bin"))
    if result.returncode != 0 or not found:
        sys.exit(f"DolphinTool could not extract project.bin from {disc}: {result.stderr.strip() or result.stdout.strip()}")
    return found[0]


def safe(name):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .") or "roster"


def riivolution_xml(name, folder, offset):
    """The same patch PowerUp+ writes (PowerPros2008Dolphin.RiivolutionXml)."""
    def esc(s):
        return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<wiidisc version="1">\n'
            f'  <id game="RL8E"/>\n'
            f'  <options>\n'
            f'    <section name="MLB Power Pros 2008 roster">\n'
            f'      <option name="{esc(name)}">\n'
            f'        <choice name="On"><patch id="{esc(folder)}"/></choice>\n'
            f'      </option>\n'
            f'    </section>\n'
            f'  </options>\n'
            f'  <patch id="{esc(folder)}" root="/MLBPP2008Roster/{esc(folder)}">\n'
            f'    <file disc="/project.bin" external="game_data.pack" offset="0x{offset:X}" resize="false"/>\n'
            f'  </patch>\n'
            f'</wiidisc>\n')


def main(argv=None):
    parser = argparse.ArgumentParser(description="PowerUp roster -> Riivolution patch for MLB Power Pros 2008 on Dolphin")
    parser.add_argument("disc", type=Path)
    parser.add_argument("roster", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--name")
    parser.add_argument("--dolphintool", type=Path)
    parser.add_argument("--editor-flags", action="store_true")
    args = parser.parse_args(argv)

    name, save, ids_2008 = read_roster(args.roster)
    name = args.name or name
    folder = safe(name)
    out = (args.out or Path.cwd() / f"Dolphin roster - {folder}").resolve()
    disc = args.disc.resolve()

    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        is_project_bin = disc.name.lower() == "project.bin"
        project_bin = disc if is_project_bin else extract_project_bin(disc, args.dolphintool, work)
        archive = Archive(project_bin)
        place = [offset for path, _, offset, _ in archive.entries() if path.lower() == "/game_data.pack"]
        if not place:
            sys.exit(f"{project_bin} is not MLB Power Pros 2008's project.bin")
        offset = place[0]
        original = archive.read("game_data.pack")
        try:
            pack = convert.convert_save(save, original, ids_2008, native=not args.editor_flags)
        except ValueError as error:
            sys.exit(str(error))
        # Same size as the original, so Riivolution writes it in place (resize="false").
        target = out / "MLBPP2008Roster" / folder
        target.mkdir(parents=True, exist_ok=True)
        (target / "game_data.pack").write_bytes(pack)

    xml = out / "riivolution" / f"MLBPP2008-{folder}.xml"
    xml.parent.mkdir(parents=True, exist_ok=True)
    xml.write_bytes(riivolution_xml(name, folder, offset).encode("utf-8"))
    written = [target / "game_data.pack", xml]
    if not is_project_bin:
        descriptor = {
            "type": "dolphin-game-mod-descriptor",
            "version": 1,
            "base-file": disc.as_posix(),
            "display-name": f"MLB Power Pros 2008 - {name}",
            "riivolution": {"patches": [{
                "xml": xml.as_posix(), "root": out.as_posix(),
                "options": [{"section-name": "MLB Power Pros 2008 roster", "option-name": name, "choice": 1}],
            }]},
        }
        (out / f"{folder}.json").write_text(json.dumps(descriptor, indent=2, ensure_ascii=False), encoding="utf-8")
        written.insert(0, out / f"{folder}.json")
    for path in written:
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
