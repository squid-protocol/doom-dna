"""Shared helpers for the E20 donor-engine lesion screens (our code): demo list, how to run each engine on a demo, per-engine ninja commands."""
import os, re, subprocess
from pathlib import Path
W = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study"); E14 = W / "e14"; NINJA = str(W / "venv/bin/ninja")
BASE = {"crispy-doom": W / "build/crispy-scr", "woof": W / "build/woof-scr", "dsda-doom": W / "build/dsda-scr", "doomgeneric": W / "build/dg-scr"}
EXE = {"crispy-doom": "crispy-doom", "woof": "woof", "dsda-doom": "dsda-doom", "doomgeneric": "doomgeneric"}
ARGS = {e: ["-timedemo", "demo1", "-nodraw", "-nosound", "-nomusic", "-nogui"] for e in BASE}   # the argument list runner.py uses for every engine
def demos():
    return sorted({p.stem for p in (E14 / "wads").glob("*.WAD")} | {p.parent.name for p in (E14 / "wads").glob("*/freedoom2.wad")})
def wadpath(d): return (E14 / "wads" / f"{d}.WAD") if (E14 / "wads" / f"{d}.WAD").exists() else (E14 / "wads" / d / "freedoom2.wad")
def env_for(home, **extra):
    return dict(os.environ, HOME=home, XDG_DATA_HOME=home, XDG_CONFIG_HOME=home, LD_LIBRARY_PATH=str(W / "prefix/lib"), SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", DOOMWADDIR=str(W / "wads"), **{k: str(v) for k, v in extra.items()})
def command(eng, binary, demo): return [str(binary), "-iwad", str(wadpath(demo))] + ARGS[eng]
def ninja_commands(eng, target):
    if eng == "doomgeneric": b = BASE[eng]; cmds = [l for l in subprocess.run(["make", "-n", "-B", "-f", "Makefile.e13"], cwd=b, capture_output=True, text=True).stdout.split("\n") if l.startswith("gcc")]
    else: b = BASE[eng] / "build"; cmds = subprocess.run([NINJA, "-C", str(b), "-t", "commands", target], capture_output=True, text=True).stdout.strip().split("\n")
    comp = {}
    for c in cmds:
        m = re.search(r" -c (\S+?/(\w+)\.c)$", c)
        if m: comp[m.group(2)] = (c, Path(m.group(1)))
    link = [c for c in cmds if " -o " in c and not re.search(r" -c \S+$", c) and "ar qc" not in c][-1]
    return b, comp, link
