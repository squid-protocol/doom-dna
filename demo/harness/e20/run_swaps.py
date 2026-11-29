"""E20 swap runner (our code). For each alternate of a build manifest: run the swapped build on every demo that reaches X (clean call-count profile), compare with the host's own clean digest on ALL columns
(including both RNG indices; the player's angle is skipped only while the reference player is dead, as in E15) with the in-engine early abort, and read the execution counter.
Label per alternate: FAIL = divergence, crash, hang or length change on any reaching demo; VOID = no failure but the swapped body's execution counter is zero on some completed reaching demo; PASS = identical and counter > 0 on all reaching demos.
Hang timeout 6x the clean run time (15 s floor); jobs of one alternate run in demo order and stop at the first FAIL (the label is then decided). Load governor 14, nice 10.
Usage: python run_swaps.py <build_dir> <results.jsonl> [--ids 1,2,3 | --roles identity,stub] [--workers 6]"""
import argparse, json, os, shutil, sqlite3, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
W = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study"); E14 = W / "e14"
ap = argparse.ArgumentParser(); ap.add_argument("build"); ap.add_argument("out"); ap.add_argument("--ids"); ap.add_argument("--roles"); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--maxload", type=float, default=14.0); a = ap.parse_args()
build = Path(a.build); man = json.load(open(build / "manifest.json")); plan = {x["id"]: x for x in man["alts"]}; binary = build / "chocolate-doom"
db = sqlite3.connect(f"file:{W}/screen/choc_phenotypes.sqlite?mode=ro", uri=True); fid = {f["name"]: f["fid"] for f in json.load(open(W / "screen/choc_v2/manifest.json"))["functions"]}
reach = {}
for f, d, n in db.execute("select fid, demo, entries from reach"):
    if n > 0: reach.setdefault(f, {})[d] = n
ctime = dict(db.execute("select demo, secs from clean_time"))
def wadpath(d): return E14 / "wads" / f"{d}.WAD" if (E14 / "wads" / f"{d}.WAD").exists() else E14 / "wads" / d / "freedoom2.wad"
def refrows(d): return sum(1 for l in open(E14 / "clean/ch" / f"{d}.txt") if len(l.split()) == 19)
RR = {}
def one(alt, demo):
    while float(open("/proc/loadavg").read().split()[0]) > a.maxload: time.sleep(15)
    home = tempfile.mkdtemp(prefix="e20r_", dir=str(E14)); vf = Path(home) / "verd.txt"; cf = Path(home) / "cnt.txt"
    env = dict(os.environ, HOME=home, XDG_DATA_HOME=home, XDG_CONFIG_HOME=home, LD_LIBRARY_PATH=str(W / "prefix/lib"), SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", E13_NODIGEST="1",
               E13_REF=str(E14 / "clean/ch" / f"{demo}.txt"), E13_VERDICT=str(vf), E20_COUNTERS=str(cf), E20_SWAP=f"{alt['X']}={alt['id']}")
    t0 = time.time(); tmo = int(min(150, max(15, 6 * ctime.get(demo, 10))))
    try: rc = subprocess.run(["nice", "-n", "10", str(binary), "-iwad", str(wadpath(demo)), "-timedemo", "demo1", "-nodraw", "-nosound", "-nomusic", "-nogui"], cwd=home, env=env, timeout=tmo, capture_output=True).returncode
    except subprocess.TimeoutExpired: rc = -9
    secs = time.time() - t0; out, tic = "crash", None; calls = ex = None; sh = None
    if rc == -9: out = "hang"
    elif vf.exists():
        w = vf.read_text().split()
        if w[0] == "div": out, tic = "div", int(w[1])
        elif w[0] == "end": out = "same" if int(w[1]) == refrows(demo) else "length"; tic = None if out == "same" else int(w[1])
    if cf.exists():
        for l in cf.read_text().splitlines():
            p = l.split()
            if p[0] == alt["X"]: calls, ex = int(p[1]), int(p[2])
            if p[0] == "#shadow" and int(p[1]) == alt["id"]: sh = [int(v) for v in p[2:6]]   # Tier-2 store: gets, records created, records freed, records non-zero when freed
    shutil.rmtree(home, ignore_errors=True)
    if out == "same" and not ex: out = "void"
    return dict(alt=alt["id"], demo=demo, outcome=out, tic=tic, rc=rc, calls=calls, exec=ex, clean_entries=reach[fid[alt["X"]]][demo], secs=round(secs, 2), shadow=sh)
def job(alt):
    rows = []
    for d in sorted(reach[fid[alt["X"]]]):
        r = one(alt, d); rows.append(r)
        if r["outcome"] in ("div", "crash", "hang", "length"): break
    return rows
ids = {int(x) for x in a.ids.split(",")} if a.ids else None; roles = set(a.roles.split(",")) if a.roles else None
todo = [x for x in man["alts"] if x["status"] == "OK" and (ids is None or x["id"] in ids) and (roles is None or x["role"] in roles)]
done = set()
if Path(a.out).exists(): done = {json.loads(l)["alt"] for l in open(a.out)}
todo = [x for x in todo if x["id"] not in done]; print(len(todo), "alternates to run", flush=True); t0 = time.time(); n = 0
with ThreadPoolExecutor(a.workers) as ex_, open(a.out, "a") as fo:
    for rows in ex_.map(job, todo):
        for r in rows: fo.write(json.dumps(r) + "\n")
        fo.flush(); n += 1; print(n, "/", len(todo), plan[rows[0]["alt"]]["X"], plan[rows[0]["alt"]]["role"], rows[-1]["outcome"], flush=True)
print("done in", round(time.time() - t0), "s")
