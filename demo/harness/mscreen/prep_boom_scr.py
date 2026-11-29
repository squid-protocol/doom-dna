"""Prepare a Boom-family screen build tree (woof, dsda-doom; E20 donor screens; our code): copy the pinned clone, insert the E13 digest call after the leveltime increment in p_tick.c,
append the digest + early-abort function (the text already used for prboom-plus, taken from that build's p_tick.c), with the engine's armor field. The clone is never modified.
Usage: python prep_boom_scr.py <woof|dsda-doom> <clone_root> <out_dir>; then configure/build with cmake (prefix3 holds SDL3 etc.)."""
import re, shutil, sys
from pathlib import Path
W = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study"); eng, clone, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
ARMOR = {"woof": "p->armorpoints", "dsda-doom": "p->armorpoints[0]"}[eng]; PT = {"woof": "src/p_tick.c", "dsda-doom": "prboom2/src/p_tick.c"}[eng]
if out.exists(): shutil.rmtree(out)
shutil.copytree(clone, out, ignore=shutil.ignore_patterns(".git", "*.wad", "*.WAD"))
tpl = (W / "build/prboom-plus/src/prboom2/src/p_tick.c").read_text(errors="replace"); tpl = tpl[tpl.index("/* ---- DOOM-E13 per-tic digest"):]
if "union actionf_u" in (out / PT).parent.joinpath("d_think.h").read_text(errors="replace"): tpl = tpl.replace("th->function == P_MobjThinker", "th->function.p1 == (actionf_p1)P_MobjThinker")   # woof: think_t is a union
tpl = '#include "r_state.h"\n' + tpl
p = out / PT; t = p.read_text(errors="replace")
m = re.search(r"\n([ \t]*)leveltime\+\+;[^\n]*\n", t); assert m
t = t[:m.end()] + f"{m.group(1)}E13_Digest();\n" + t[m.end():]
inc = re.search(r"\n#include[^\n]*\n", t); t = t[:inc.end()] + "void E13_Digest(void);\n" + t[inc.end():]
t += '\n#include "m_random.h"\n#define E13_PRND (rng.prndindex)\n#define E13_RND (rng.rndindex)\n#define E13_ARMOR (' + ARMOR + ')\n\n' + tpl; p.write_text(t); print("prepared", p)
