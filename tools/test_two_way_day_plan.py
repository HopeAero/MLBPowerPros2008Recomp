# SPDX-License-Identifier: GPL-3.0-or-later
"""The day's plan (0x80A3D0FC: 2 he plays, 3 simulated) of the two-way MLB Life player: the patched rule
with synthetic memory; no game data required. A rotation starter (Beckett) who is rested and out of his
turn plays as the DH, as on the rest days after a start; injured, in the minors or held out he does not.
The answer is the return value: a native's r14..r31 are restored when it returns, so writing the plan's r28
here does nothing in the game (MLB_IsPitcherById_80B06888 passes it on through the count of hitters)."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
patch = (ROOT / "tools/patches/wiicompiled-two-way-player.patch").read_text()
source = "\n".join(line[1:] for line in patch.splitlines() if line.startswith("+"))


def cut(first, last):
    start = source.index(first)
    return source[start:source.index(last, start)]


states = cut("constexpr uint32_t kStateInjured", "\n")
plan = cut("bool LifePlaysRestDay(CpuContext* ctx) {", "}  // namespace")
harness = r'''
#include <cstdint>
#include <cstdio>
struct CpuContext { uint32_t gpr[32]{}; uint32_t lr = 0; };
uint32_t word = 0;                 // his entry's state word (+12)
bool dh = true, held = false, majors = true;
constexpr uint32_t kEntryAt = 0x81000000u;
namespace Memory {
uint16_t Read16(uint32_t) { return 9001; }
uint32_t Read32(uint32_t) { return word; }
void Write32(uint32_t, uint32_t v) { word = v; }
bool Contains(uint32_t a, uint32_t) { return a == kEntryAt; }
}
template<uint32_t address> void InvokeDirectCpu(CpuContext* ctx) {
    if constexpr (address == 0x80B2D27C) ctx->gpr[3] = kEntryAt;
    if constexpr (address == 0x80A3D6A4) ctx->gpr[3] = held;
    if constexpr (address == 0x80A2F928) ctx->gpr[3] = majors;
}
void Call(CpuContext* ctx, uint32_t, void (*f)(CpuContext*)) { f(ctx); }
bool LifeDh() { return dh; }
uint16_t LifeId() { return 9001; }
int LifeDay() { return 72; }
'''
cases = r'''
int main() {
    int failures = 0;
    auto expect = [&](const char* what, uint32_t state, uint32_t planned, uint32_t want, uint32_t wantState) {
        CpuContext ctx;
        word = state << 28 | 0x123;
        ctx.gpr[28] = planned;
        const bool plays = LifePlaysRestDay(&ctx);
        if ((plays ? 2u : planned) != want || ctx.gpr[28] != planned || word != (wantState << 28 | 0x123))
            std::fprintf(stderr, "FAIL %s: plays %d, state %u\n", what, plays, word >> 28), ++failures;
    };
    expect("rested starter out of his turn plays", 0, 3, 2, 0);
    expect("resting after a start plays", 2, 3, 2, 0);
    expect("already playing", 0, 2, 2, 0);
    expect("injured stays out", 1, 3, 3, 1);
    held = true;
    expect("held out by the game: rested", 0, 3, 3, 0);
    expect("held out by the game: resting", 2, 3, 3, 2);
    held = false, majors = false;
    expect("minors: the game's plan", 0, 3, 3, 0);
    majors = true, dh = false;
    expect("pitcher only: the game's plan", 0, 3, 3, 0);
    std::puts(failures ? "FAIL" : "PASS: MLB Life two-way day plan");
    return failures != 0;
}
'''
compiler = shutil.which("clang++") or shutil.which("g++") or str(ROOT / "local/tools/llvm-mingw-20260616-ucrt-x86_64/bin/clang++.exe")
with tempfile.TemporaryDirectory() as tmp:
    cpp, exe = Path(tmp) / "t.cpp", Path(tmp) / "t.exe"
    cpp.write_text(harness + states + "\n" + plan + cases)
    subprocess.run([compiler, "-std=c++17", str(cpp), "-o", str(exe)], check=True)
    raise SystemExit(subprocess.run([str(exe)]).returncode)
