"""Prepare the doomgeneric screen build tree (E20 donor screens; our code): copy the pinned clone, insert the E13 digest call and digest function into p_tick.c (same text as
build_sdl_engine.py), apply the early-abort patch (patch_abort.py), add our headless platform layer, and write a Makefile.e13 whose compile lines build_c_donor.py reads.
Usage: python prep_dg_scr.py <clone doomgeneric/ dir> <out_dir>; then `make -f Makefile.e13` in out_dir."""
import re, shutil, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; clone, out = Path(sys.argv[1]), Path(sys.argv[2])
if out.exists(): shutil.rmtree(out)
shutil.copytree(clone, out, ignore=shutil.ignore_patterns(".git"))
sdl = (H.parent / "build_sdl_engine.py").read_text(); digest = sdl[sdl.index("t += r'''") + len("t += r'''"):]; digest = digest[:digest.index("'''")]
p = out / "p_tick.c"; t = p.read_text(errors="replace")
m = re.search(r"\n([ \t]*)leveltime\+\+;[^\n]*\n", t); assert m
t = t[:m.end()] + f"{m.group(1)}E13_Digest();\n" + t[m.end():]
inc = re.search(r"\n#include[^\n]*\n", t); t = t[:inc.end()] + "void E13_Digest(void);\n" + t[inc.end():]
t += "extern int prndindex, rndindex;\n#define E13_PRND (prndindex)\n#define E13_RND (rndindex)\n#define E13_ARMOR (p->armorpoints)\n" + digest; p.write_text(t)
subprocess.run([sys.executable, str(H / "patch_abort.py"), str(p)], check=True)
shutil.copy(H / "e13_dg_main.c", out / "e13_dg_main.c")
mk = (clone / "Makefile").read_text(); objs = re.search(r"SRC_DOOM\s*=\s*(.*)", mk).group(1).split()
srcs = [o[:-2] for o in objs if o not in ("doomgeneric_xlib.o", "doomgeneric_sdl.o")] + ["e13_dg_main"]
fl = "-O2 -w -DNORMALUNIX -DLINUX -D_DEFAULT_SOURCE -fcommon"
lines = ["all: doomgeneric", "doomgeneric: " + " ".join(f"{out}/{s}.o" for s in srcs), f"\tgcc {fl} -o {out}/doomgeneric " + " ".join(f"{out}/{s}.o" for s in srcs) + " -lm"]
for s in srcs: lines += [f"{out}/{s}.o: {out}/{s}.c", f"\tgcc {fl} -I{out} -o {out}/{s}.o -c {out}/{s}.c"]
(out / "Makefile.e13").write_text("\n".join(lines) + "\n")
