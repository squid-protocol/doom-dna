"""Validate a donor-engine schemata build before any screen (E20 lesion channels). Blind: only equivalence and counter checks, never a lesion outcome tally.
(1) no lesion active: digest of every demo byte-identical to the engine's own clean digest (full 19 columns), and the early-abort verdict is 'end <rows>';
(2) profile counters: F (function entry) and S (site) lines are produced and non-empty;
(3) N random lesions (spread over the lesion kinds) run through the switch equal the same lesion rebuilt classically (compile the edited source, relink), compared by the early-abort verdict ('div <row> <mask>' / 'end <rows>' / hang / crash) on every demo.
Usage: python validate_donor.py <engine> <screen_dir> [N=20] [seed=1] [workers=6]"""
import json, random, shutil, subprocess, sys, tempfile, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import donor_common as D, schemata
TSP = schemata.tsp.get_parser("c"); BINKINDS = {"relational", "equality", "arithmetic", "logical", "shift", "arith2", "bitwise"}
def walk(n):
    yield n
    for c in n.children: yield from walk(c)
eng, screen = sys.argv[1], Path(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 20; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1; workers = int(sys.argv[5]) if len(sys.argv) > 5 else 6
names = D.demos(); clean = screen / "clean"; sb = screen / D.EXE[eng]; man = json.load(open(screen / "manifest.json")); tmpd = D.E14 / "msvd"; tmpd.mkdir(exist_ok=True)
def run(binary, demo, timeout=15, **env):
    home = tempfile.mkdtemp(prefix="msvd_", dir=str(D.E14))
    try: rc = subprocess.run(["nice", "-n", "10"] + D.command(eng, binary, demo), cwd=home, env=D.env_for(home, **env), timeout=timeout, capture_output=True).returncode
    except subprocess.TimeoutExpired: rc = -9
    shutil.rmtree(home, ignore_errors=True); return rc
def rows(d): return sum(1 for l in open(clean / f"{d}.txt") if len(l.split()) == 19)
def verdict(binary, demo, mut=None):
    vf = tmpd / f"v_{binary.parent.name}_{binary.name}_{demo}_{mut}.txt"; vf.unlink(missing_ok=True); env = dict(E13_REF=clean / f"{demo}.txt", E13_VERDICT=vf, E13_NODIGEST=1)
    if mut is not None: env["E13_MUT"] = mut
    rc = run(binary, demo, **env)
    if rc == -9: return "hang"
    if vf.exists(): v = vf.read_text().split(); vf.unlink(); return " ".join(v)
    return "crash"
# (1) zero lesion: full digests and early-abort verdicts
def zero(d):
    f = tmpd / f"z_{d}.txt"; rc = run(sb, d, timeout=120, E13_DIGEST=f); same = f.exists() and f.read_bytes() == (clean / f"{d}.txt").read_bytes(); f.unlink(missing_ok=True)
    return same and verdict(sb, d) == f"end {rows(d)}"
with ThreadPoolExecutor(workers) as ex: z = list(ex.map(zero, names))
print(f"(1) no lesion active: {sum(z)}/{len(names)} demos byte-identical to the engine's own clean digest and verdict 'end <rows>'", [n for n, ok in zip(names, z) if not ok][:5], flush=True)
# (2) profile counters
pf = tmpd / "prof.txt"; run(sb, names[0], E13_PROFILE=pf, E13_NODIGEST=1); pl = [l.split() for l in open(pf)]; print("(2) profile lines in", names[0], ": F", sum(1 for x in pl if x[0] == "F"), "S", sum(1 for x in pl if x[0] == "S"), flush=True)
# (3) classical rebuild equivalence
b, comp, link = D.ninja_commands(eng, D.EXE[eng] if eng != "doomgeneric" else None)
rng = random.Random(seed); sites = man["sites"]; kinds = sorted({s["kind"] for s in sites}); pick = []
for k in range(N):   # round-robin over kinds so every lesion kind is exercised (shift lesions included: they are build-dependent, recorded separately)
    pool = [s for s in sites if s["kind"] == kinds[k % len(kinds)] and s not in pick]; pick.append(rng.choice(pool))
fails = 0
for k, s in enumerate(pick):
    c0, sp = comp[s["file"]]; src = sp.read_bytes()
    if "edit" in s: a, e, r = s["edit"]
    else: a, e, r = s["byte"], s["byte"] + len(s["op"]), s["new"]
    assert s["kind"] in ("sdl", "negate", "not", "incdec") or src[a:e] == s["op"].encode(), (s["id"], src[a:e], s["op"])
    if s["kind"] in BINKINDS:   # a textual operator edit can change the parse (precedence: a && b && c with the first && swapped); the lesion is "this node's operator", so the classical rebuild parenthesises the node
        n = next(n for n in walk(TSP.parse(src).root_node) if n.type == "binary_expression" and any(c.start_byte == a and c.end_byte == e for c in n.children))
        text = src[:n.start_byte] + b"(" + src[n.start_byte:a] + r.encode() + src[e:n.end_byte] + b")" + src[n.end_byte:]
    else: text = src[:a] + r.encode() + src[e:]
    tmp = sp.parent / f"_vld_{k}.c"; tmp.write_bytes(text); obj = tmpd / f"v{k}.o"; binp = tmpd / f"v{k}_{D.EXE[eng]}"
    cc = re.sub(r"-MD -MT \S+ -MF \S+", "", c0); cc = re.sub(r" -o \S+\.o ", f" -o {obj} ", cc); cc = re.sub(r" -c \S+$", f" -c {tmp}", cc)
    r1 = subprocess.run(cc, shell=True, cwd=b, capture_output=True, text=True); tmp.unlink(missing_ok=True)
    if r1.returncode: print(f"lesion {s['id']} {s['fn']} {s['kind']}: classical rebuild failed to compile ({(r1.stderr or '')[-150:]!r}) although the schema build accepted it"); fails += 1; continue
    mo = re.search(r" -o (\S+) ", link); l = re.sub(r"-Wl,--dependency-file=\S+", "", link).replace(mo.group(0), f" {obj} -o {binp} ", 1)
    r2 = subprocess.run(l, shell=True, cwd=b, capture_output=True, text=True)
    if not binp.exists(): print(f"lesion {s['id']}: classical link failed", (r2.stderr or r2.stdout)[-200:]); fails += 1; continue
    with ThreadPoolExecutor(workers) as ex: va = list(ex.map(lambda n: verdict(sb, n, s["id"]), names)); vb = list(ex.map(lambda n: verdict(binp, n), names))
    diff = [(n, x, y) for n, x, y in zip(names, va, vb) if x != y]; obj.unlink(missing_ok=True); binp.unlink(missing_ok=True)
    print(f"lesion {s['id']:6d} {s['file']:9s} {s['fn'][:22]:22s} {s['kind']:10s}: {'IDENTICAL on all %d demos' % len(names) if not diff else 'DIFFERENT ' + str(diff[:2])}", flush=True); fails += bool(diff)
print(f"(3) {N - fails}/{N} lesions identical between the switch and a classical rebuild")
