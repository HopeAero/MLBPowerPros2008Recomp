"""Catalogue of every game function the recomp replaces with native code, and every instruction constant it
changes at translation time, so that a future port built from the matching decomp knows what to re-apply.

Sources (read only):
- the runtime: REGISTER_NATIVE_FUNCTION(addr, fn) / REGISTER_NATIVE_FUNCTION_AS(addr, fn, name) under
  local/wiicompiled-mlb/src/runtime/src (the *_UNBOUND forms register nothing and are skipped);
- config/wiicompiled/rl8e54.yml: translation.immediate_overrides;
- the decomp's objdiff report (local/decomp/RL8E54/build/RL8E54/report.json), when present, for each function's
  match percentage.
A guest address maps to the decomp's name: below the REL's text (0x80575654) it is main.dol's fn_8XXXXXXX,
above it the REL overlay's fn_1_<address - 0x80575654>.

usage: python -I tools/native_catalog.py            writes docs/funciones-nativas.md and docs/en/native-functions.md
       python -I tools/native_catalog.py --check    exits 1 if the documents are out of date
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNTIME = ROOT / "local/wiicompiled-mlb/src/runtime/src"
CONFIG = ROOT / "config/wiicompiled/rl8e54.yml"
REPORT = ROOT / "local/decomp/RL8E54/build/RL8E54/report.json"
OUT_ES = ROOT / "docs/funciones-nativas.md"
OUT_EN = ROOT / "docs/en/native-functions.md"
REL_TEXT = 0x80575654

REGISTER = re.compile(r"^\s*REGISTER_NATIVE_FUNCTION(?:_AS)?\(\s*0x([0-9A-Fa-f]+)\s*,\s*([A-Za-z_]\w*)", re.M)
# hle_stubs.h: PPC_NATIVE_OVERRIDE(_VOID)(hex address without 0x, native, ...) registers through the same path.
# The native's name may carry another game's address as a suffix (the runtime came from a Mario Kart Wii
# recomp); the first argument is this game's address.
OVERRIDE = re.compile(r"^\s*PPC_NATIVE_OVERRIDE(?:_VOID)?\(\s*([0-9A-Fa-f]{8})\s*,\s*([A-Za-z_]\w*)", re.M)


def decomp_name(address):
    return f"fn_1_{address - REL_TEXT:X}" if address >= REL_TEXT else f"fn_{address:08X}"


# Game natives that keep the game's own logic and only run it natively (speed): a port from the decomp can use
# the original C for these. Every other hle/mlb file changes or extends what the game does.
SAME_LOGIC = {"envmap_natives.cpp", "light_natives.cpp", "msl_natives.cpp", "reverb_natives.cpp"}


def category(rel):
    parts = rel.split("/")
    if parts[:2] == ["hle", "mlb"]:
        return "same" if parts[-1] in SAME_LOGIC else "game"
    if parts[0] == "hle":
        return "platform"
    return "runtime"


def file_header(path):
    """The file's first comment block, without the project prefix (what the module is for)."""
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[:60]:
        s = line.strip()
        if s.startswith("//"):
            out.append(s[2:].strip())
        elif out:
            break
    text = " ".join(out).replace("MLB Power Pros 2008 (RL8E54): ", "")
    return text[:600] + ("..." if len(text) > 600 else "")


def comment_above(lines, index):
    """The // comment block right above line `index` (blank lines between are not allowed)."""
    out = []
    i = index - 1
    while i >= 0 and lines[i].strip().startswith("//"):
        out.append(lines[i].strip()[2:].strip())
        i -= 1
    return " ".join(reversed(out)).strip()


def describe(lines, fn, register_line):
    """The comment above the native's definition (not a call or a declaration), else above its registration."""
    pattern = re.compile(r"\b" + re.escape(fn) + r"\s*\(")
    for i, line in enumerate(lines):
        s = line.strip()
        if (pattern.search(line) and not s.startswith(("REGISTER", "PPC_NATIVE", "#", "//", "return", "RT_LOG"))
                and not s.endswith(";") and re.match(r"^(extern|static|inline|[A-Za-z_][\w:<>]*\s+[\w*&])", s)):
            text = comment_above(lines, i)
            if text:
                return text
    return comment_above(lines, register_line)


HEADERS = {}


def natives():
    found = []
    for path in sorted(RUNTIME.rglob("*.cpp")):
        rel = path.relative_to(RUNTIME).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        matches = list(REGISTER.finditer(text)) + list(OVERRIDE.finditer(text))
        if matches:
            HEADERS[rel] = file_header(path)
        for m in matches:
            line = text.count("\n", 0, m.start())
            address = int(m.group(1), 16)
            if address < 0x80000000 or address >= 0x81800000:
                continue
            found.append({"address": address, "name": decomp_name(address), "native": m.group(2), "file": rel,
                          "line": line + 1, "kind": category(rel), "about": describe(lines, m.group(2), line)})
    return sorted(found, key=lambda n: n["address"])


def immediates():
    text = CONFIG.read_text(encoding="utf-8")
    block = text.split("immediate_overrides:", 1)[1]
    out, comment = [], []
    for line in block.splitlines()[1:]:
        s = line.strip()
        if not s:
            continue
        if not line.startswith("    "):  # left the block
            break
        if s.startswith("#"):
            comment.append(s.lstrip("#").strip())
            continue
        m = re.search(r"address:\s*(0x[0-9A-Fa-f]+).*?expect:\s*(-?\w+)", s)
        if m:
            address = int(m.group(1), 16)
            out.append({"address": address, "name": decomp_name(address), "expect": m.group(2), "about": " ".join(comment)})
        comment = []
    return out


def match_percents():
    if not REPORT.exists():
        return {}
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    return {f.get("name"): f.get("fuzzy_match_percent") for u in report.get("units", []) for f in u.get("functions", []) or []}


def cell(text):
    return text.replace("|", "\\|")


def render(lang, nat, imm, pct):
    es = lang == "es"
    kinds = {"game": ("Juego: cambios y mejoras", "Game: changes and enhancements"),
             "same": ("Juego: misma lógica, ejecutada en nativo", "Game: same logic, run natively"),
             "platform": ("Plataforma: SDK y hardware de Wii", "Platform: Wii SDK and hardware"),
             "runtime": ("Runtime", "Runtime")}
    t = (lambda a, b: a if es else b)
    out = [t("# Funciones nativas del recomp", "# The recomp's native functions"), "",
           t("Generado por `tools/native_catalog.py` (no editar a mano). Cada fila es una función del juego que el "
             "recomp no ejecuta traducida sino con código nativo propio, y su nombre en el decomp, para que un port "
             "hecho desde el decomp al 100 % sepa qué volver a aplicar como capa propia (el decomp se queda fiel "
             "byte a byte; estos cambios nunca van en sus fuentes).",
             "Generated by `tools/native_catalog.py` (do not edit by hand). Each row is a game function the recomp "
             "does not run translated but as native code of its own, with its decomp name, so that a port built from "
             "a 100% decomp knows what to re-apply as its own layer (the decomp stays byte-faithful; these changes "
             "never go into its sources)."), "",
           t("- **Plataforma:** reemplazos del SDK y del hardware de Wii (sistema, gráficos, audio, disco, mandos); "
             "un port a PC los necesita igual, con otra implementación.",
             "- **Platform:** replacements for the Wii SDK and hardware (system, graphics, audio, disc, controllers); "
             "a PC port needs them too, with another implementation."),
           t("- **Misma lógica:** funciones del juego que hacen lo mismo que el original, solo que en nativo "
             "(velocidad); un port desde el decomp puede usar el C original.",
             "- **Same logic:** game functions that do what the original does, only natively (speed); a port from "
             "the decomp can use the original C."),
           t("- **Juego:** cambios de comportamiento y mejoras (temporadas largas, draft, Arrange, opciones...); en un "
             "port desde el decomp serían parches sobre el C.",
             "- **Game:** behaviour changes and enhancements (long seasons, draft, Arrange, options...); in a port "
             "from the decomp they would be patches over the C."),
           t("- **Decomp:** porcentaje del informe de objdiff (puede ir atrasado respecto de las fuentes).",
             "- **Decomp:** objdiff report percentage (may lag behind the sources)."), "",
           t(f"Total: {len(nat)} funciones nativas y {len(imm)} constantes cambiadas al traducir.",
             f"Total: {len(nat)} native functions and {len(imm)} constants changed at translation."), ""]
    for kind in ("game", "same", "platform", "runtime"):
        rows = [n for n in nat if n["kind"] == kind]
        if not rows:
            continue
        out += [f"## {t(*kinds[kind])} ({len(rows)})", ""]
        for file in sorted({n["file"] for n in rows}):
            group = [n for n in rows if n["file"] == file]
            out += [f"### `{file}` ({len(group)})", "", cell(HEADERS.get(file, "")), "",
                    t("| Dirección | Decomp | % | Nativa | Línea | Qué hace (comentario del código) |",
                      "| Address | Decomp | % | Native | Line | What it does (code comment) |"),
                    "|---|---|---|---|---|---|"]
            for n in group:
                p = pct.get(n["name"])
                out.append(f"| `0x{n['address']:08X}` | `{n['name']}` | {'' if p is None else f'{p:.1f}'} | "
                           f"`{n['native']}` | {n['line']} | {cell(n['about'])} |")
            out.append("")
    out += [t(f"## Constantes cambiadas al traducir ({len(imm)})", f"## Constants changed at translation ({len(imm)})"), "",
            t("`translation.immediate_overrides` en `config/wiicompiled/rl8e54.yml`: el valor inmediato de esa "
              "instrucción lo da el runtime (`WiicompiledImmediate`); `expect` es el valor original.",
              "`translation.immediate_overrides` in `config/wiicompiled/rl8e54.yml`: the runtime supplies that "
              "instruction's immediate (`WiicompiledImmediate`); `expect` is the original value."), "",
            t("| Dirección | Decomp (función) | Original | Para qué |", "| Address | Decomp (function) | Original | What for |"),
            "|---|---|---|---|"]
    for i in imm:
        out.append(f"| `0x{i['address']:08X}` | `{i['name']}` | {i['expect']} | {cell(i['about'])} |")
    return "\n".join(out) + "\n"


def demo():
    assert decomp_name(0x80575654 + 0x61FD00) == "fn_1_61FD00"
    assert decomp_name(0x800B84FC) == "fn_800B84FC"
    assert category("hle/mlb/season_draft.cpp") == "game" and category("hle/os/os_sleep.cpp") == "platform"
    assert category("hle/mlb/msl_natives.cpp") == "same"
    assert comment_above(["// a", "// b", "void f(CpuContext* ctx) {"], 2) == "a b"


def main():
    demo()
    nat, imm, pct = natives(), immediates(), match_percents()
    docs = {OUT_ES: render("es", nat, imm, pct), OUT_EN: render("en", nat, imm, pct)}
    if "--check" in sys.argv:
        stale = [str(p) for p, text in docs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        if stale:
            print("out of date:", ", ".join(stale))
            sys.exit(1)
        print("up to date")
        return
    for path, text in docs.items():
        path.write_text(text, encoding="utf-8", newline="\n")
    kinds = {k: sum(1 for n in nat if n["kind"] == k) for k in ("game", "same", "platform", "runtime")}
    print(f"{len(nat)} natives {kinds}, {len(imm)} immediates -> {OUT_ES.name}, {OUT_EN.name}")


if __name__ == "__main__":
    main()
