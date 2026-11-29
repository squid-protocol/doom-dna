"""E20 EXPLORATORY swap-run driver (our code; machinery of run_swaps.py of the pass-2 runner, extended). Binder, glue and label rules FROZEN (bb6c814).
Label per alternate (identical to E20 v2): FAIL = divergence, crash, hang or length change on any run demo; VOID = no failure but the execution counter of the swapped body is 0 on a completed demo; PASS = identical on
ALL run demos with counter > 0. Demos run = demos that reach the host function X in the clean profile AND are donor-conformant (the conformant list of the donor); jobs of one alternate stop at the first FAIL.
Hang timeout 6x clean run time (15 s floor, 150 s cap); load governor (default 14); nice 10; at most 6 workers; RESUMABLE (an alternate id present in the output file is not re-run).
The first-divergence verdict keeps the column bitmask (every mismatching digest column at the first divergent tic) for the column-diff FAIL diagnosis.
Stages: --stage controls (roles identity, stub), --stage main (every other role; hosts whose identity swap did not PASS are skipped, as 'X dropped'), --stage all.
In-flight rule: after the first 500 completed non-stub alternates of a stage, if crash + hang exceeds 15% of them the driver stops submitting, writes <out>.PAUSED and exits with code 3 (to be read and reported).
Never kill by pattern: the driver writes <out>.pid; stop it with kill <pid>.
Usage: python run_exploratory.py <build_dir> <out.jsonl> --stage controls|main|all [--workers 6] [--maxload 14]"""
import argparse, json, os, shutil, sqlite3, subprocess, sys, tempfile, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
W = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study"); E14 = W / "e14"; REPO = Path(__file__).resolve().parents[3]
ap = argparse.ArgumentParser(); ap.add_argument("build"); ap.add_argument("out"); ap.add_argument("--stage", default="all", choices=["controls", "main", "all"]); ap.add_argument("--workers", type=int, default=6)
ap.add_argument("--maxload", type=float, default=14.0); ap.add_argument("--limit", type=int, default=0); a = ap.parse_args(); a.workers = min(a.workers, 6)
build = Path(a.build); man = json.load(open(build / "manifest.json")); binary = build / "chocolate-doom"; plan = {x["id"]: x for x in man["alts"]}
conf = set(json.load(open(REPO / "results/e20/donor_conformance_prboom_plus.json"))["conformant"])
db = sqlite3.connect(f"file:{W}/screen/choc_phenotypes.sqlite?mode=ro", uri=True); fid = {f["name"]: f["fid"] for f in json.load(open(W / "screen/choc_v2/manifest.json"))["functions"]}
reach = {}
for f, d, n in db.execute("select fid, demo, entries from reach"):
    if n > 0 and d in conf: reach.setdefault(f, {})[d] = n
ctime = dict(db.execute("select demo, secs from clean_time"))
def wadpath(d): return E14 / "wads" / f"{d}.WAD" if (E14 / "wads" / f"{d}.WAD").exists() else E14 / "wads" / d / "freedoom2.wad"
def refrows(d): return sum(1 for l in open(E14 / "clean/ch" / f"{d}.txt") if len(l.split()) == 19)
RR = {}
def one(alt, demo):
    while float(open("/proc/loadavg").read().split()[0]) > a.maxload: time.sleep(15)
    home = tempfile.mkdtemp(prefix="e20x_", dir=str(E14)); vf = Path(home) / "verd.txt"; cf = Path(home) / "cnt.txt"
    env = dict(os.environ, HOME=home, XDG_DATA_HOME=home, XDG_CONFIG_HOME=home, LD_LIBRARY_PATH=str(W / "prefix/lib"), SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", E13_NODIGEST="1",
               E13_REF=str(E14 / "clean/ch" / f"{demo}.txt"), E13_VERDICT=str(vf), E20_COUNTERS=str(cf), E20_SWAP=f"{alt['X']}={alt['id']}")
    t0 = time.time(); tmo = int(min(150, max(15, 6 * ctime.get(demo, 10))))
    try: rc = subprocess.run(["nice", "-n", "10", str(binary), "-iwad", str(wadpath(demo)), "-timedemo", "demo1", "-nodraw", "-nosound", "-nomusic", "-nogui"], cwd=home, env=env, timeout=tmo, capture_output=True).returncode
    except subprocess.TimeoutExpired: rc = -9
    secs = time.time() - t0; out, tic, mask = "crash", None, None; calls = ex = None; sh = None
    if rc == -9: out = "hang"
    elif vf.exists():
        w = vf.read_text().split()
        if w[0] == "div": out, tic = "div", int(w[1]); mask = int(w[2]) if len(w) > 2 else None
        elif w[0] == "end": out = "same" if int(w[1]) == refrows(demo) else "length"; tic = None if out == "same" else int(w[1])
    if cf.exists():
        for l in cf.read_text().splitlines():
            p = l.split()
            if p[0] == alt["X"]: calls, ex = int(p[1]), int(p[2])
            if p[0] == "#shadow" and int(p[1]) == alt["id"]: sh = [int(v) for v in p[2:6]]
    shutil.rmtree(home, ignore_errors=True)
    if out == "same" and not ex: out = "void"
    return dict(alt=alt["id"], demo=demo, outcome=out, tic=tic, mask=mask, rc=rc, calls=calls, exec=ex, clean_entries=reach[fid[alt["X"]]][demo], secs=round(secs, 2), shadow=sh)
def job(alt):
    rows = []
    for d in sorted(reach.get(fid[alt["X"]], {})):
        r = one(alt, d); rows.append(r)
        if r["outcome"] in ("div", "crash", "hang", "length"): break
    if not rows: rows.append(dict(alt=alt["id"], demo=None, outcome="noreach", tic=None, mask=None, rc=None, calls=None, exec=None, clean_entries=0, secs=0, shadow=None))
    return rows
out = Path(a.out); done = {}; stop = threading.Event()
if out.exists():
    for l in open(out): r = json.loads(l); done.setdefault(r["alt"], []).append(r)
def label(rows):
    if any(r["outcome"] in ("div", "crash", "hang", "length") for r in rows): return "FAIL"
    if any(r["outcome"] == "void" for r in rows): return "VOID"
    if any(r["outcome"] == "noreach" for r in rows): return "NOREACH"
    return "PASS"
ident_fail = {plan[i]["X"] for i, rows in done.items() if plan[i]["role"] == "identity" and label(rows) != "PASS"}
role_of = lambda x: x["role"]
if a.stage == "controls": todo = [x for x in man["alts"] if x["status"] == "OK" and x["role"] in ("identity", "stub")]
else:
    if a.stage == "main":
        idn = {x["X"]: x["id"] for x in man["alts"] if x["role"] == "identity" and x["status"] == "OK"}; ident_unbuilt = {x["X"] for x in man["alts"] if x["role"] == "identity" and x["status"] != "OK"}
        missing = [X for X, i in idn.items() if i not in done]
        if missing: sys.exit(f"controls not run for {len(missing)} hosts; run --stage controls first")
        ident_fail = {plan[i]["X"] for i, rows in done.items() if plan[i]["role"] == "identity" and label(rows) != "PASS"} | ident_unbuilt
        todo = [x for x in man["alts"] if x["status"] == "OK" and x["role"] not in ("identity", "stub") and x["X"] not in ident_fail]
    else: todo = [x for x in man["alts"] if x["status"] == "OK"]
todo = [x for x in todo if x["id"] not in done]
todo.sort(key=lambda x: (0 if x["role"] in ("identity", "stub") else 1, x["id"]))
if a.limit: todo = todo[: a.limit]
out.with_suffix(".pid").write_text(str(os.getpid())); print(len(todo), "alternates to run;", len(ident_fail), "hosts dropped for failed identity", flush=True); t0 = time.time(); n = 0; nbad = 0; ncheck = 0; paused = False
def guarded(alt):
    if stop.is_set(): return None
    return job(alt)
with ThreadPoolExecutor(a.workers) as ex_, open(out, "a") as fo:
    for rows in ex_.map(guarded, todo):
        if rows is None: continue
        for r in rows: fo.write(json.dumps(r) + "\n")
        fo.flush(); n += 1; alt = plan[rows[0]["alt"]]
        if alt["role"] != "stub":
            ncheck += 1; nbad += rows[-1]["outcome"] in ("crash", "hang")
            if ncheck == 500 and nbad > 0.15 * 500 and not paused: paused = True; stop.set(); Path(str(out) + ".PAUSED").write_text(f"crash+hang {nbad} of first 500 non-stub alternates\n")
        if n % 25 == 0 or n == len(todo): print(n, "/", len(todo), flush=True)
if paused: print("PAUSED: crash + hang above 15% of the first 500 non-stub swaps"); sys.exit(3)
if ncheck and ncheck < 500 and nbad > 0.15 * ncheck: Path(str(out) + ".NOTE").write_text(f"crash+hang {nbad} of {ncheck} non-stub alternates this stage (< 500; informational)\n")
print("done in", round(time.time() - t0), "s;", n, "alternates")
