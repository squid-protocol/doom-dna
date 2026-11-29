"""Build the schemata binary of a donor engine (E20 lesion-channel screens): one binary, every lesion a runtime switch, the same 16 simulation files (matched by file name).
Parametrised version of build_c.py / build_c_pb.py (those stay frozen). Engines: crispy-doom, woof, dsda-doom, doomgeneric (see ENG).
Usage: python build_c_donor.py <engine> <out_dir>   (screen-venv python). Writes <out_dir>/<exe>, manifest.json (sites, functions, dropped, unmatched files).
Compile commands come from the engine's own ninja build (or, for doomgeneric, a make dry run); a file that is not found under the shared name is reported as unmatched."""
import json, re, shlex, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import schemata
W = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study"); NINJA = str(W / "venv/bin/ninja")
FILES = "p_enemy p_map p_maputl p_sight p_mobj p_user p_pspr p_inter p_doors p_floor p_ceilng p_spec p_switch p_plats p_lights p_telept".split()
# per engine: base = clean-digest build tree (E13 digest + early abort), target = ninja target, guard = schemata.GUARD_MISPARSE (on for Boom-family trees, as for prboom-plus; off for chocolate-family, as for chocolate-doom)
ENG = {
    "crispy-doom": dict(base=W / "build/crispy-scr", build="build", target="crispy-doom", exe="crispy-doom", guard=False),
    "woof": dict(base=W / "build/woof-scr", build="build", target="woof", exe="woof", guard=True),
    "dsda-doom": dict(base=W / "build/dsda-scr", build="build", target="dsda-doom", exe="dsda-doom", guard=True),
    "doomgeneric": dict(base=W / "build/dg-scr", build=".", target=None, exe="doomgeneric", guard=False),
}
eng = sys.argv[1]; cfg = ENG[eng]; out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); BUILD = cfg["base"] / cfg["build"]; schemata.GUARD_MISPARSE = cfg["guard"]
if cfg["target"]:
    cmds = subprocess.run([NINJA, "-C", str(BUILD), "-t", "commands", cfg["target"]], capture_output=True, text=True).stdout.strip().split("\n")
else:   # make-based (doomgeneric): `make -n -B` lists every compile and the link
    cmds = [l for l in subprocess.run(["make", "-n", "-B", "-f", "Makefile.e13"], cwd=BUILD, capture_output=True, text=True).stdout.split("\n") if l.startswith(("gcc", "cc", "/usr/bin/"))]
link = [c for c in cmds if " -o " in c and not re.search(r" -c \S+$", c) and "ar qc" not in c and " rm " not in c][-1]
comp = {}; srcpath = {}
for c in cmds:
    m = re.search(r" -c (\S+?/(\w+)\.c)$", c)
    if m and m.group(2) in FILES: comp[m.group(2)] = c; srcpath[m.group(2)] = Path(m.group(1))
unmatched = [f for f in FILES if f not in comp]
def compile_cmd(stem, srcfile, obj):
    c = re.sub(r"-MD -MT \S+ -MF \S+", "", comp[stem]).replace("-fdiagnostics-color=always", "-fdiagnostics-color=never").replace(" -c ", " -fdiagnostics-column-unit=byte -Wno-error=array-bounds -Wno-error=clobbered -c "); c = re.sub(r" -o \S+\.o ", f" -o {obj} ", c); c = re.sub(r" -c \S+$", f" -include {H / 'e13_screen.h'} -c {srcfile}", c); return c
def spans(text):
    """[(start, end, id)] of every '(E13_ON(id) ? ... )' schema, by balanced parentheses (quotes skipped)"""
    out_ = []
    for m in re.finditer(r"\(E13_ON\((\d+)\) \?", text):
        i = m.start(); depth = 0; q = None; j = i
        while j < len(text):
            ch = text[j]
            if q:
                if ch == "\\": j += 1
                elif ch == q: q = None
            elif ch in "\"'": q = ch
            elif ch == "(": depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0: break
            j += 1
        out_.append((i, j, int(m.group(1))))
    for m in re.finditer(r"\{ if \(!E13_ON\((\d+)\)\) \{", text):
        i = m.start(); depth = 0; q = None; j = i
        while j < len(text):
            ch = text[j]
            if q:
                if ch == "\\": j += 1
                elif ch == q: q = None
            elif ch in "\"'": q = ch
            elif ch == "{": depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0: break
            j += 1
        out_.append((i, j, int(m.group(1))))
    return out_
def attribute(text, line, col):
    lines = text.split("\n"); off = sum(len(x) + 1 for x in lines[:line - 1]) + col - 1
    inside = [(e - s0, i) for s0, e, i in spans(text) if s0 <= off <= e]
    return {min(inside)[1]} if inside else set()
rows_all, fns_all, dropped, objs, used = [], [], [], [], []; idb = fnb = 0; id2b = 10000
for stem in FILES:
    if stem in unmatched: continue
    sp = srcpath[stem]; src = sp.read_bytes(); drop = set(); tmp = sp.parent / f"_scr_{stem}.c"; obj = out / f"{stem}.o"
    for attempt in range(12):
        text, rows, fns, nid, nfn, nid2 = schemata.instrument(src, "c", idb, fnb, frozenset(drop), id2b); tmp.write_text(text, encoding="latin-1")
        r = subprocess.run(compile_cmd(stem, tmp, obj), shell=True, cwd=BUILD, capture_output=True, text=True)
        if r.returncode == 0: break
        newly = set()
        for m in re.finditer(r"_scr_\w+\.c:(\d+):(\d+): (?:error|warning: .*\[-Werror)", r.stderr): newly |= attribute(text, int(m.group(1)), int(m.group(2)))
        if not newly:   # an ill-typed lesion can surface as an error at the end of the enclosing expression (e.g. !ptr -> ptr inside a ?: chain): try each lesion in the preceding lines, drop the first whose removal clears the error
            em = re.search(r"_scr_\w+\.c:(\d+):(\d+): error", r.stderr)
            if em:
                el = int(em.group(1)); ln = text.split("\n"); lo = sum(len(x) + 1 for x in ln[:max(0, el - 9)]); hi = sum(len(x) + 1 for x in ln[:el + 8])
                def clears(ds):
                    tmp.write_text(schemata.instrument(src, "c", idb, fnb, frozenset(drop | set(ds)), id2b)[0], encoding="latin-1")
                    r2 = subprocess.run(compile_cmd(stem, tmp, obj), shell=True, cwd=BUILD, capture_output=True, text=True)
                    return r2.returncode == 0 or not re.search(rf"_scr_\w+\.c:{el}:\d+: error", r2.stderr)
                cands = sorted({i for s0, e0, i in spans(text) if lo <= s0 <= hi}); acc = []
                for cand in cands:   # grow the dropped set until the error clears, then give back every lesion that is not needed
                    acc.append(cand)
                    if clears(acc): break
                else: acc = []
                for c in list(acc):
                    if len(acc) > 1 and clears([x for x in acc if x != c]): acc.remove(c)
                newly = set(acc)
        if not newly: (out / f"_unattributed_{stem}.c").write_text(text, encoding="latin-1"); tmp.unlink(missing_ok=True); raise SystemExit(f"{stem}: compile error not attributable to a lesion:\n" + "\n".join(x for x in (r.stderr or r.stdout).split("\n") if "error" in x)[-1500:] + "\n" + (r.stderr or r.stdout)[-600:])
        drop |= newly
    else: raise SystemExit(f"{stem}: compile loop did not converge")
    tmp.unlink(missing_ok=True)
    for row in rows:
        row["file"] = stem
        if row["id"] in drop: dropped.append(dict(id=row["id"], file=stem, fn=row["fn"], line=row["line"], op=row["op"], kind=row["kind"]))
    for f in fns: f["file"] = stem
    rows_all += [x for x in rows if x["id"] not in drop]; fns_all += fns; idb, fnb, id2b = nid, nfn, nid2; objs.append(obj); used.append(stem); print(stem, len(rows) - len(drop), "sites kept,", len(drop), "dropped,", len(fns), "functions", flush=True)
scr = out / "e13_screen.o"; c0 = comp[used[0]]; c = re.sub(r"-MD -MT \S+ -MF \S+", "", c0); c = re.sub(r" -o \S+\.o ", f" -o {scr} ", c); c = re.sub(r" -c \S+$", f" -c {H / 'e13_screen.c'}", c)
r = subprocess.run(c, shell=True, cwd=BUILD, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-500:]
binp = out / cfg["exe"]; l = re.sub(r"-Wl,--dependency-file=\S+", "", link)
# replace the object of each instrumented file where the link line names it directly; otherwise (files live in a static library) put ours first, ahead of the archive
direct = 0
for stem, obj in zip(used, objs):
    mm = re.search(r"\S*[/ ]%s\.c\.o(?= )|\S*/%s\.o(?= )" % (stem, stem), l)
    if mm and not mm.group(0).startswith(str(out)): l = l.replace(mm.group(0), " " + str(obj), 1); direct += 1
rest = [o for s, o in zip(used, objs) if str(o) not in l]
add = " ".join(map(str, rest + [scr])) if rest else str(scr)
mo = re.search(r" -o (\S+) ", l); assert mo, l[:300]
l = l.replace(mo.group(0), f" {add} -o {binp} ", 1)   # objects ahead of the output option are linked before any archive that follows
r = subprocess.run(l, shell=True, cwd=BUILD, capture_output=True, text=True); assert r.returncode == 0 and binp.exists(), (r.stderr or r.stdout)[-1500:]
json.dump(dict(engine=eng, sites=rows_all, functions=fns_all, dropped=dropped, unmatched=unmatched, files=used), open(out / "manifest.json", "w"))
print("built", binp, "|", len(rows_all), "lesions in", len(fns_all), "functions;", len(dropped), "dropped; unmatched files:", unmatched, "; direct-replaced", direct)
