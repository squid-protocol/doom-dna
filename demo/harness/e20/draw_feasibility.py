"""E20 feasibility draw (our code; run BEFORE any build): 20 host functions drawn at random, seed 20260428, stratified by body-size tercile, from the registered eligible set.
Eligible (E20 v2): chocolate-doom screened scope (230 functions in the 16 simulation files), not E15-inert (hot allowed), entered by >= 5 of the 77 demos (clean call-count profile),
and every instrumented callee in its static call-out list is entered by >= 1 demo (clean coverage). No lesion outcome other than the E15 inert flag, and no partner proposal of any method, is used.
Strata: tercile of body size (bytes of the function body, host source) over the eligible set; draw 7 / 6 / 7 (small / middle / large) with random.Random(20260428).sample on the name-sorted stratum.
Usage: PYTHONPATH=<sklearn stub for the E15 import> python draw_feasibility.py <out.json>"""
import json, random, sqlite3, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mscreen/diagnosis"))
import e20lib as L, prep
A, phA, fa, ua = prep.load()
inert = {int(f) for f in phA.fids[phA.inert]}; hot = {int(f) for f in phA.fids[phA.hot]}; usable = {int(f) for f in ua}
man = json.load(open(L.W / "screen/choc_v2/manifest.json"))["functions"]
db = sqlite3.connect(f"file:{L.W}/screen/choc_phenotypes.sqlite?mode=ro", uri=True)
reach = {}
for fid, d, n in db.execute("select fid, demo, entries from reach"):
    if n > 0: reach.setdefault(fid, set()).add(d)
byname = {f["name"]: f for f in man}; parsed = {}
for stem in L.FILES:
    for f in L.parse_functions(L.HOST_SRC / f"{stem}.c"): parsed[(stem, f["name"])] = f
scope = {f["name"]: f["fid"] for f in man}; rows = []; drop = {"not_parsed": 0, "inert": 0, "reach_lt5": 0, "callee_inactive": 0}
for f in sorted(man, key=lambda f: f["name"]):
    p = parsed.get((f["file"], f["name"]))
    if p is None: drop["not_parsed"] += 1; continue
    if f["fid"] in inert: drop["inert"] += 1; continue
    if len(reach.get(f["fid"], ())) < 5: drop["reach_lt5"] += 1; continue
    inst = [c for c in p["callees"] if c in scope and c != f["name"]]
    if any(not reach.get(scope[c]) for c in inst): drop["callee_inactive"] += 1; continue
    rows.append(dict(name=f["name"], file=f["file"], fid=f["fid"], size=p["size"], reach=len(reach[f["fid"]]), hot=f["fid"] in hot, usable=f["fid"] in usable, static=p["static"], instrumented_callees=inst))
rows.sort(key=lambda r: (r["size"], r["name"])); n = len(rows); cut = [n // 3, 2 * n // 3]
for i, r in enumerate(rows): r["tercile"] = 0 if i < cut[0] else (1 if i < cut[1] else 2)
rng = random.Random(20260428); chosen = []
for t, k in zip((0, 1, 2), (7, 6, 7)):
    pool = sorted([r["name"] for r in rows if r["tercile"] == t]); chosen += rng.sample(pool, k)
by = {r["name"]: r for r in rows}
out = dict(seed=20260428, script="demo/harness/e20/draw_feasibility.py", eligible_n=n, dropped=drop, tercile_sizes=[sum(r["tercile"] == t for r in rows) for t in (0, 1, 2)], tercile_cuts_bytes=[rows[cut[0]]["size"], rows[cut[1]]["size"]],
           scope_n=len(man), inert_n=len(inert), draw=[by[c] for c in chosen], eligible=[dict(name=r["name"], file=r["file"], size=r["size"], reach=r["reach"], tercile=r["tercile"], hot=r["hot"], usable=r["usable"]) for r in rows],
           note="These 20 functions are excluded from confirmatory S1. Frozen before any build.")
json.dump(out, open(sys.argv[1], "w"), indent=1); print(n, "eligible;", drop, "; terciles", out["tercile_sizes"]); print([ (c, by[c]["size"], by[c]["reach"]) for c in chosen])
