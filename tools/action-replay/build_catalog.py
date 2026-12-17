"""Build the AR Codes catalog (runtime/include/ar_catalog.h) from the code sheet.

Inputs are the sheet's "AR Codes" and "Value Lists" tabs exported as CSV (File > Download > CSV):
  ar_codes.csv     Category, Code, Line, Location (address), AR code, Byte size, Right side (min-max),
                   Description[, ...] (the Right side column is optional; columns are found by header)
  value_lists.csv  List, Value (hex), Meaning

Each code becomes one entry of the F10 "AR Codes" window, grouped by Category in sheet order:
  - a code whose lines are all fixed values is an on/off toggle;
  - a code with x digits in a value (01036B89 0000000x) is edited: each line becomes a field, labelled
    from its Description, and the x digits are the value the player picks.
A line's "Right side (min-max)" cell is shown at the right of its value box (empty: the range the x
digits allow), and a range at the end of its label is dropped.
A line description "(see Value Lists: Items)" gives that code's fields a drop-down from the Value
Lists tab; a description such as "Day = 0, Night = 1." gives the line its own drop-down (values are
hex digits, as in the code).

Only the sheet's codes are built in (LINE_FIXES corrects lines the sheet has wrong). Run with --patch to rewrite the ar_catalog.h block of
tools/patches/wiicompiled-action-replay.patch in place:
  python -I tools/action-replay/build_catalog.py --patch tools/patches/wiicompiled-action-replay.patch
"""
import argparse
import csv
import re
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER_PATH = "runtime/include/ar_catalog.h"

# Only the sheet's codes are built in. Fixes for lines the sheet has wrong:
LINE_FIXES = {
    # The sheet's "Stretch Only" writes the original `li r4, 0` (38800000), which changes nothing;
    # 38800001 puts the pitcher in the set position (hle/mlb/pitcher_delivery.cpp honours it on PC).
    ("Stretch Only", 1): "046F0A4C 38800001",
    ("Stretch Only", 2): "046F1964 38800001",
    ("Stretch Only", 3): "046F2B78 38800001",
}
DESCRIPTION_FIXES = {
    "Abilities": "Tick the ratings to set and pick their values.",
    "Original Pitch": "Pick the pitch, then set its speed and movement.",
    "Stretch Only": "Every pitch is thrown from the set position.",
    "Pitcher Batting in Success": "Your player bats every at-bat and pitches only with runners on base.",
    "Custom Arm Strength (only at 15)": "Arm 15 throws at 250 km/h (the game's top is 131).",
    "Custom Run Speed (only at 15)": "Run 15 moves at 0.24 per frame (normally 0.147).",
}
LABEL_FIXES = {
    ("Abilities", 1): "Trajectory, 0-3",
    ("Money", 1): "Byte 1 (high)",
    ("Money", 2): "Byte 2 (low)",
}

SEE_LIST = re.compile(r"\s*\(see Value Lists: ([^)]+)\)\.?")
TRAILING_RANGE = re.compile(r"[,.]?\s*\(?\b[0-9A-Fa-f]+\s*(?:-|to)\s*[0-9A-Fa-f]+\)?\.?\s*$")
INLINE_OPTION = re.compile(r"([A-Za-z0-9][A-Za-z0-9 ]*?) = ([0-9A-Fa-f]+)")


def c_string(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t") + '"'


def read_value_lists(path):
    lists = OrderedDict()
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        for row in reader:
            if len(row) < 3 or not row[0].strip():
                continue
            lists.setdefault(row[0].strip(), []).append((int(row[1].strip().lstrip("'"), 16), row[2].strip()))
    return lists


def parse_line(text):
    words = text.split()
    if len(words) != 2 or len(words[0]) != 8 or len(words[1]) != 8:
        raise ValueError(f"bad AR line: {text!r}")
    command = int(words[0], 16)
    value_text = words[1].lower()
    digits = len(value_text) - len(value_text.rstrip("x"))
    if "x" in value_text.rstrip("x"):
        raise ValueError(f"x digits must be the last ones: {text!r}")
    value = int(value_text.rstrip("x") + "0" * digits, 16)
    size = command >> 25
    if command == 0 or size > 2:
        raise ValueError(f"unsupported AR command: {text!r}")
    width = 1 << size
    address = 0x80000000 | (command & 0x01FFFFFF)
    if address % width or address >= 0x81800000:
        raise ValueError(f"misaligned or outside MEM1: {text!r}")
    if digits * 4 > width * 8:
        raise ValueError(f"more x digits than the write holds: {text!r}")
    return command, value, digits


def split_note(description):
    """'Trajectory. Replace x with...' -> ('Trajectory', 'Replace x with...')."""
    parts = description.split(". ", 1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return description.strip().rstrip("."), ""


def read_codes(path, value_lists):
    codes = OrderedDict()
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = [cell.strip().lower() for cell in next(reader, [])]
        # The sheet's "Right side (min-max)" column (G): shown at the right of the line's value box.
        range_col = next((i for i, cell in enumerate(header) if cell.startswith("right side")), None)
        desc_col = next((i for i, cell in enumerate(header) if cell == "description"), 6)
        for row in reader:
            row += [""] * (max(desc_col, range_col or 0) + 1 - len(row))
            category, name, line_no, _, ar = (cell.strip() for cell in row[:5])
            description = row[desc_col].strip()
            right = row[range_col].strip() if range_col is not None else ""
            if not category or not name or not ar:
                continue
            line_no = int(line_no) if line_no.isdigit() else len(codes.get((category, name), {}).get("lines", [])) + 1
            ar = LINE_FIXES.get((name, line_no), ar)
            code = codes.setdefault((category, name), {"category": category, "name": name, "lines": [], "notes": []})
            code["lines"].append({"no": line_no, "ar": ar, "description": description, "right": right})

    result = []
    for code in codes.values():
        code["lines"].sort(key=lambda line: line["no"])
        lines = []
        list_name = None
        for line in code["lines"]:
            match = SEE_LIST.search(line["description"])
            if match:
                list_name = match.group(1).strip()
        editable = any(parse_line(line["ar"])[2] for line in code["lines"])
        first = SEE_LIST.sub("", code["lines"][0]["description"]).strip()
        per_slot = "per slot" in first.lower()
        description = ""
        if not editable:
            texts = [line["description"].strip() for line in code["lines"] if line["description"].strip()]
            if len(texts) > 1:
                description = "Sets " + ", ".join(t.rstrip(".") for t in texts) + "."
            elif texts:
                description = texts[0]
        for line in code["lines"]:
            command, value, digits = parse_line(line["ar"])
            text = SEE_LIST.sub("", line["description"]).strip()
            options = []
            label = ""
            if editable:
                inline = INLINE_OPTION.findall(text)
                if inline and len(code["lines"]) == 1:
                    options = [(int(v, 16), k.strip()) for k, v in inline]
                    description = description or text
                elif len(code["lines"]) == 1:
                    description = description or text
                else:
                    label, note = split_note(text) if text else ("", "")
                    if note:
                        found = INLINE_OPTION.findall(note)
                        if found and not list_name:
                            code.setdefault("shared", [(int(v, 16), k.strip()) for k, v in found])
                        description = description or note
                if per_slot:
                    label = f"Slot {line['no']}"
                    description = description if description and "per slot" not in label else description
                list_here = SEE_LIST.search(line["description"]) or per_slot or not text
                if not options and list_name and list_here:
                    if list_name not in value_lists:
                        raise ValueError(f"{code['name']}: unknown value list {list_name!r}")
                    options = value_lists[list_name]
                label = LABEL_FIXES.get((code["name"], line["no"]), label) or (
                    code["name"] if len(code["lines"]) == 1 else f"Line {line['no']}")
                if digits and line["right"]:
                    # Column G replaces any range written in the label; the editor shows it at the right.
                    label = TRAILING_RANGE.sub("", label).strip() or label
                    label = f"{label}\t{line['right']}"
            lines.append({"command": command, "value": value, "digits": digits, "label": label, "options": options})
        if editable and code.get("shared"):
            for line in lines:
                if line["digits"] and not line["options"]:
                    line["options"] = code["shared"]
        if per_slot:
            description = first.split(". ", 1)[-1].rstrip(".") + "."
        if editable and list_name and not description:
            description = f"Pick a value from {list_name}."
        description = DESCRIPTION_FIXES.get(code["name"], description)
        result.append({"category": code["category"], "name": code["name"], "description": description,
                       "lines": lines, "editable": editable})
    return result


def render(codes):
    out = [
        "#pragma once",
        "",
        "// Generated by tools/action-replay/build_catalog.py from the AR code sheet. Do not edit by hand.",
        "#include <cstddef>",
        "#include <cstdint>",
        "",
        "namespace ActionReplay::Catalog {",
        "",
        "struct Option {",
        "    uint32_t value;",
        "    const char* label;",
        "};",
        "",
        "// One AR line. digits: how many of the value's last hex digits the player sets (0: fixed line).",
        "struct Line {",
        "    uint32_t command;",
        "    uint32_t value;",
        "    uint8_t digits;",
        "    const char* label;",
        "    const Option* options;",
        "    uint16_t optionCount;",
        "};",
        "",
        "struct Code {",
        "    const char* category;",
        "    const char* name;",
        "    const char* description;",
        "    const Line* lines;",
        "    uint16_t lineCount;",
        "    bool editable;",
        "};",
        "",
    ]
    option_tables = OrderedDict()
    for code in codes:
        for line in code["lines"]:
            key = tuple(line["options"])
            if key and key not in option_tables:
                option_tables[key] = f"kOptions{len(option_tables)}"
    for options, ident in option_tables.items():
        out.append(f"inline constexpr Option {ident}[] = {{")
        for value, label in options:
            out.append(f"    {{0x{value:X}u, {c_string(label)}}},")
        out.append("};")
    if option_tables:
        out.append("")
    for index, code in enumerate(codes):
        out.append(f"inline constexpr Line kLines{index}[] = {{")
        for line in code["lines"]:
            options = tuple(line["options"])
            table = option_tables.get(options)
            out.append(f"    {{0x{line['command']:08X}u, 0x{line['value']:08X}u, {line['digits']}, "
                       f"{c_string(line['label'])}, {table or 'nullptr'}, {len(options)}}},")
        out.append("};")
    out.append("")
    out.append("inline constexpr Code kCodes[] = {")
    for index, code in enumerate(codes):
        out.append(f"    {{{c_string(code['category'])}, {c_string(code['name'])}, {c_string(code['description'])}, "
                   f"kLines{index}, {len(code['lines'])}, {'true' if code['editable'] else 'false'}}},")
    out.append("};")
    out.append("inline constexpr size_t kCodeCount = sizeof(kCodes) / sizeof(kCodes[0]);")
    out.append("")
    out.append("}  // namespace ActionReplay::Catalog")
    return "\n".join(out) + "\n"


def new_file_section(path, text):
    lines = text.splitlines()
    body = "".join(f"+{line}\n" for line in lines)
    return (f"diff --git a/{path} b/{path}\nnew file mode 100644\nindex 0000000..0000000\n--- /dev/null\n"
            f"+++ b/{path}\n@@ -0,0 +1,{len(lines)} @@\n{body}")


def split_sections(patch):
    starts = [m.start() for m in re.finditer(r"^diff --git ", patch, re.M)]
    return [patch[a:b] for a, b in zip(starts, starts[1:] + [len(patch)])]


def replace_section(patch, path, section):
    sections = split_sections(patch)
    header = f"diff --git a/{path} b/{path}\n"
    for i, existing in enumerate(sections):
        if existing.startswith(header):
            sections[i] = section
            return "".join(sections)
    # Keep the runtime/include headers together, in path order.
    index = next((i for i, existing in enumerate(sections)
                  if existing.split("\n", 1)[0].split(" b/")[-1] > path), len(sections))
    sections.insert(index, section)
    return "".join(sections)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--codes", default=HERE / "ar_codes.csv", type=Path)
    parser.add_argument("--lists", default=HERE / "value_lists.csv", type=Path)
    parser.add_argument("--out", type=Path, help="write the header to this file")
    parser.add_argument("--patch", type=Path, help="rewrite the ar_catalog.h block of this patch")
    args = parser.parse_args()

    codes = read_codes(args.codes, read_value_lists(args.lists))
    header = render(codes)
    if args.out:
        args.out.write_text(header, encoding="utf-8", newline="\n")
    if args.patch:
        patch = args.patch.read_text(encoding="utf-8")
        args.patch.write_text(replace_section(patch, HEADER_PATH, new_file_section(HEADER_PATH, header)),
                              encoding="utf-8", newline="\n")
    categories = OrderedDict()
    for code in codes:
        categories.setdefault(code["category"], []).append(code)
    for category, items in categories.items():
        print(f"{category}: {len(items)} codes ({sum(c['editable'] for c in items)} with values)")
    if not args.out and not args.patch:
        print(header)


if __name__ == "__main__":
    main()
