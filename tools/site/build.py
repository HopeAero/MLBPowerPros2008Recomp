"""Build the project's public page (GitHub Pages): roadmap, bugs (live from Issues) and decomp progress.

    python -I tools/site/build.py [--db local/decomp/.decomp/decomp.db] [--out local/site] [--publish]

--publish commits the built files to the gh-pages branch (worktree in local/gh-pages) and pushes it.
Only counts, sizes, function and unit names, match percentages and the public descriptions in
descriptions.json leave the decomp database: no code, no bytes, no agent notes.
"""
import argparse
import json
import shutil
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_no_game_data import problems  # noqa: E402  same guard as the pre-commit hook

CHUNK = 12000  # functions per fns-N.json: keeps each file under the guard's 512 KiB
MODULES = {"main": "main.dol", "ovl_main": "ovl_main.rel"}
GAME = "coalesce(aside_mark,'')=''"
# status codes the page knows: 0 exact, 1 partial, 2 not started, 3 no source, 4 Nintendo SDK (set aside)
EXACT, PARTIAL, NOT_STARTED, NO_SOURCE, SDK = range(5)


def percent(score, n_insns):
    """decompdecomp's score (lower is better, 0 = match) as its own percent: 1 - score / (100 per instruction)."""
    p = 100 * (1 - score / (max(1, n_insns or 1) * 100))
    return min(99.9, max(0.0, int(p * 10) / 10))


def status(row):
    st, score, n, aside = row
    if aside:
        return SDK, 0
    if st == "matched":
        return EXACT, 100
    if st == "nosource":
        return NO_SOURCE, 0
    if score is not None:
        return PARTIAL, percent(score, n)
    return NOT_STARTED, 0


def collect(db: Path):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    units, unit_ix, fns = [], {}, []
    for name, unit, size, st, score, n, aside in con.execute(
            "SELECT name, unit, size, status, best_score, n_insns, coalesce(aside_mark,'')!='' FROM functions "
            "ORDER BY unit, vram"):
        if unit not in unit_ix:
            unit_ix[unit] = len(units)
            mod, _, short = unit.partition("/")
            units.append([short.rsplit("/", 1)[-1], MODULES.get(mod, mod)])
        code, pct = status((st, score, n, aside))
        fns.append([name, unit_ix[unit], size, code, pct])
    history, f, b = [], 0, 0
    for day, n, s in con.execute(
            f"SELECT date(matched_at,'unixepoch','localtime') d, count(*), sum(size) FROM functions "
            f"WHERE status='matched' AND {GAME} GROUP BY d ORDER BY d IS NOT NULL, d"):
        f, b = f + n, b + s
        if day:
            history.append([day, f, b])
    return {"units": units, "fns": fns, "history": history}


def descriptions(names):
    """descriptions.json: {function name: {"es": ..., "en": ..., "area": ...}}; unknown names are an error."""
    d = json.loads((HERE / "descriptions.json").read_text(encoding="utf-8"))
    missing = sorted(set(d) - names)
    if missing:
        raise SystemExit(f"descriptions.json names not in the database: {', '.join(missing)}")
    return d


def git(*args, cwd=ROOT):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def publish(out: Path, label: str):
    wt = ROOT / "local/gh-pages"
    remote = bool(git("ls-remote", "--heads", "origin", "gh-pages").strip())
    if not (wt / ".git").exists():
        if remote:
            git("fetch", "origin", "gh-pages")
            git("worktree", "add", "-B", "gh-pages", str(wt), "origin/gh-pages")
        else:
            git("worktree", "add", "--orphan", "-b", "gh-pages", str(wt))
    elif remote:
        git("fetch", "origin", "gh-pages", cwd=wt)
        git("reset", "--hard", "origin/gh-pages", cwd=wt)
    for p in wt.iterdir():
        if p.name != ".git":
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    bad = []
    for p in out.iterdir():
        shutil.copyfile(p, wt / p.name)
        bad += [f"{p.name}: {x}" for x in problems(p.name, p.read_bytes())]
    if bad:
        raise SystemExit("not published, game-data guard: " + "; ".join(bad))
    git("add", "-A", cwd=wt)
    if not git("status", "--porcelain", cwd=wt).strip():
        print("gh-pages already up to date")
        return
    # ponytail: the guard ran above on every file; gh-pages has no tools/ for the hook to run from
    git("commit", "--no-verify", "-m", f"Site: roadmap and decomp progress ({label})", cwd=wt)
    git("push", "origin", "gh-pages", cwd=wt)
    print("pushed gh-pages")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path, default=ROOT / "local/decomp/.decomp/decomp.db")
    ap.add_argument("--out", type=Path, default=ROOT / "local/site")
    ap.add_argument("--publish", action="store_true")
    a = ap.parse_args()
    data = collect(a.db)
    data["exported"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    data["desc"] = descriptions({f[0] for f in data["fns"]})
    fns = data.pop("fns")
    data["parts"] = [f"fns-{i}.json" for i in range(0, len(fns) // CHUNK + 1)]
    a.out.mkdir(parents=True, exist_ok=True)
    for p in a.out.iterdir():  # contents only: a preview server may hold the folder itself open
        shutil.rmtree(p) if p.is_dir() else p.unlink()
    dump = lambda name, obj: (a.out / name).write_text(
        json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    dump("decomp.json", data)
    for i, name in enumerate(data["parts"]):
        dump(name, fns[i * CHUNK:(i + 1) * CHUNK])
    for f in ("index.html", "roadmap.json"):
        shutil.copyfile(HERE / f, a.out / f)
    (a.out / ".nojekyll").write_text("")
    game = [f for f in fns if f[3] != SDK]
    exact = sum(f[2] for f in game if f[3] == EXACT)
    print(f"{a.out}: {len(game)} game functions, {sum(f[3] == EXACT for f in game)} exact, "
          f"{100 * exact / sum(f[2] for f in game):.2f} % of game code, {len(data['desc'])} descriptions")
    if a.publish:
        publish(a.out, data["exported"])


if __name__ == "__main__":
    assert percent(0, 10) == 99.9 and percent(1000, 10) == 0 and percent(50, 10) == 95.0  # ponytail: self-check
    assert status(("matched", 0, 5, 0)) == (EXACT, 100) and status(("open", None, 5, 0)) == (NOT_STARTED, 0)
    assert status(("open", 50, 10, 1))[0] == SDK
    main()
