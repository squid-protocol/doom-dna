"""E20 EXPLORATORY PHASE: swap plan (our code). Governing text: preregistration/E20_EXPLORATORY_PHASE.md (+ E20 v2, Amendment 1 v2, Amendment 2 v2). Binder and glue rules FROZEN (build_e20.py, bb6c814): NOT edited.
Reads (a) the sealed coverage raw file (sha256 verified; S1 is exploratory, so the sealing purpose is spent) for the bound method-proposed pairs and the bound strict decoy candidates, (b) the frozen channel
sources (E12 pairs csv, E19 matrices) to rebuild the (host, donor function) EXCLUSION LIST by script, (c) the binder (generation + compilation only) for candidates that were not in the sealed file.
It reads NO swap outcome (none exists). Outputs: the plan json (alternates for build_e20.py + pair table + channel ranks + covariates) and the exclusion list.
Draws (all seeded, SEED = 20260430): decoys = ONE seeded single pass over the exclusion-adjusted bound strict pool with caps 2 per host and 2 per donor function; wrong-body and within-engine decoys (<= 1 per host, <= 2 per donor);
recall subset = 20 hosts stratified by host body size (terciles 7/7/6), exhaustive = every bound strict-signature donor-eligible donor function of those hosts.
Usage: python exploratory_plan.py <confirmatory_hosts.json> <sealed_raw.jsonl> <out_plan.json> <out_exclusions.json> <scratch_dir>"""
import collections, csv, difflib, hashlib, json, random, sqlite3, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "difflocalize"))
import e20lib as L, build_e20 as B, e20_t2 as T, mutate
REPO = Path(__file__).resolve().parents[3]; CH = Path("/srv/storage_16tb/projects/doom-e7-work/e19-channels")
SEED = 20260430; SEALED_SHA = "f3ad0bfe4c0650645dff6dd8961402cc30262e576fab5eb06fcc0fbe08e5dfc8"; TOPK = 5
CAP_HOST = 2; CAP_DONOR = 2; N_RECALL = 20; RECALL_ALLOC = (7, 7, 6); WRONG_TRIES = 6; WITHIN_TRIES = 6
STRONG = ("exact", "twin", "xtwin", "seed"); EXT = ("ext1", "ext2", "ext3"); TIER = {"exact": 6, "twin": 5, "xtwin": 4, "seed": 3, "ext1": 2, "ext2": 1, "ext3": 0}
hosts_doc = json.load(open(sys.argv[1])); sealed_path = Path(sys.argv[2]); raw = sealed_path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == SEALED_SHA, "sealed coverage file hash mismatch"
sealed = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
X_list = [h["name"] for h in hosts_doc["hosts"]]; hfile = {h["name"]: h["file"] for h in hosts_doc["hosts"]}; hsize = {h["name"]: h["size"] for h in hosts_doc["hosts"]}
conf = set(json.load(open(REPO / "results/e20/donor_conformance_prboom_plus.json"))["conformant"])
scope, act = B.load_scope(); ctx = B.Ctx(scope, act); I = ctx.t2()
pbman = json.load(open(L.W / "screen/pb_v2/manifest.json"))["functions"]; pbfid = {f["fid"]: f["name"] for f in pbman}; pbscope = {f["name"] for f in pbman}
pbreach = {}
for fid, d, n in sqlite3.connect(f"file:{L.W}/screen/pb_phenotypes.sqlite?mode=ro", uri=True).execute("select fid, demo, entries from reach"):
    if n > 0 and d in conf and fid in pbfid: pbreach.setdefault(pbfid[fid], set()).add(d)
def donor_ok(name):
    if name not in pbscope or len(pbreach.get(name, ())) < 5 or name not in ctx.dfun: return False
    return all(len(pbreach.get(c, ())) >= 1 for c in ctx.dfun[name][1]["callees"] if c in pbscope and c != name)
hman = {f["name"]: f for f in json.load(open(L.W / "screen/choc_v2/manifest.json"))["functions"]}; hman_fid_name = {f["fid"]: f["name"] for f in hman.values()}
hreach = {}
for fid, d, n in sqlite3.connect(f"file:{L.W}/screen/choc_phenotypes.sqlite?mode=ro", uri=True).execute("select fid, demo, entries from reach"):
    if n > 0: hreach.setdefault(fid, set()).add(d)
def host_ok(name):
    if name not in hman or name not in ctx.hfun or len(hreach.get(hman[name]["fid"], ())) < 5: return False
    return all(hman[c]["fid"] in hreach for c in ctx.hfun[name][1]["callees"] if c in hman and c != name)
# ---- channel proposals, rebuilt from the frozen sources (same definitions as coverage_check.py)
e12 = collections.defaultdict(set); excl = set()
for r in csv.DictReader(open(REPO / "results/e17/e12_choc_pairs/prboom-plus_choc_e12_pairs.csv")):
    X = r["ref_name"]; Y = r["port_name"]
    if X not in hfile or Path(r["ref_path"]).stem != hfile[X]: continue
    if Y not in ctx.dfun or Path(r["port_path"]).stem != ctx.dfun[Y][0]: continue
    e12[(X, Y)].add(r["tier"]); excl.add((X, Y))
names_agree = {(X, X) for X in X_list if X in pbscope and X in ctx.dfun}; excl |= names_agree
rankdict = {}; rankval = {}
for label, npz, key in (("F0", "prboom-plus_matrices.npz", "F0"), ("F1c", "prboom-plus_matrices.npz", "F1c"), ("C", "prboom-plus_matrices.npz", "C"), ("L", "prboom-plus_L.npz", "L")):
    z = np.load(CH / npz); M = z[key]; pf = [int(x) for x in z["port_fids"]]; rf = [int(x) for x in z["ref_fids"]]; pn = [pbfid.get(f) for f in pf]; rn = {hman_fid_name[f]: j for j, f in enumerate(rf) if f in hman_fid_name}
    for X in X_list:
        if X not in rn: continue
        col = M[:, rn[X]]; cand = sorted((round(float(col[i]), 12), pn[i]) for i in range(len(pn)) if pn[i] and np.isfinite(col[i]))
        rankdict[(label, X)] = {y: k + 1 for k, (_, y) in enumerate(cand)}; rankval[(label, X)] = {y: v for v, y in cand}
        for _, y in cand[:TOPK]:
            if y in ctx.dfun: excl.add((X, y))
# consistency of the rebuilt exclusion list with the flag stored in the sealed file
mism = [(r["X"], r["Y"]) for r in sealed if r["in_exclusion_scope"] != ((r["X"], r["Y"]) in excl)]
assert not mism, f"exclusion list inconsistent with the sealed file for {len(mism)} pairs"
json.dump(dict(rule="(host, donor function) pairs proposed by any E12 tier, the name-agree key, or the top 5 of F0, F1c, C, L (Amendment 2 v2 item 5); built by script from the frozen channel sources", seed_free=True,
               excluded_pairs=sorted([list(p) for p in excl]), n=len(excl), consistency_check_pairs_vs_sealed=len(sealed)), open(sys.argv[4], "w"))
# ---- covariates per pair
def _sim(ta, tb, capped=False):
    return round(difflib.SequenceMatcher(None, ta, tb, autojunk=False).ratio(), 4)
sfs_coef = json.load(open(REPO / "results/e17/sfs_frozen.json"))
def lines(f): return f["text"].count("\n") + 1
def covariates(X, Y, tree):
    xs, xf = ctx.hfun[X]; ys, yf = (ctx.hfun if tree == "host" else ctx.dfun)[Y]
    sim = _sim(T.tokens(xf["text"]), T.tokens(yf["text"])); tiers = sorted(e12.get((X, Y), ()), key=lambda t: -TIER[t]) if tree == "pb" else []
    sfs = None
    if tiers:
        sr = max(lines(xf), lines(yf)) / max(1, min(lines(xf), lines(yf))); sfs = round(sfs_coef["intercept"] + sfs_coef["b_tier"] * TIER[tiers[0]] + sfs_coef["b_logsize"] * float(np.log(max(sr, 1.0))), 6)
    rk = {l: rankdict.get((l, X), {}).get(Y) if tree == "pb" else None for l in ("F0", "F1c", "C", "L")}; rv = {l: rankval.get((l, X), {}).get(Y) if tree == "pb" else None for l in ("F0", "F1c", "C", "L")}
    tags = set()
    if tree == "pb":
        tags |= {"e12:" + t for t in tiers}
        if any(t in STRONG for t in tiers): tags.add("e12:strong")
        if any(t in EXT for t in tiers): tags.add("e12:ext")
        if (X, Y) in names_agree: tags.add("name")
        for l, r in rk.items():
            if r == 1: tags.add("top1:" + l)
            if r is not None and r <= 3: tags.add("top3:" + l)
    return dict(token_similarity=sim, near_identical=bool(sim >= 0.90 and (sim == 1.0 or abs(len(T.tokens(xf["text"])) - len(T.tokens(yf["text"]))) <= 0.2 * max(len(T.tokens(xf["text"])), len(T.tokens(yf["text"]))))),
                name_agree=L.strip_prefix(X) == L.strip_prefix(Y), body_ratio=round(yf["size"] / xf["size"], 4), host_size=xf["size"], donor_size=yf["size"], lines_host=lines(xf), lines_donor=lines(yf), e12_tiers=tiers, sfs_score=sfs,
                rank=rk, dist=rv, tags=sorted(tags), proposers=sorted(t for t in tags if t.startswith(("e12:", "name", "top3:"))))
# ---- alternates
comp, _l = mutate.commands(); SCR = Path(sys.argv[5]); (SCR / "alt").mkdir(parents=True, exist_ok=True)
(SCR / "e20_idx.h").write_text("".join(f"#define E20_IDX_{X} {i}\n" for i, X in enumerate(X_list)))
for p_ in {B.TREE_SHIM[k] for k in B.TREE_SHIM}: (SCR / p_.name).write_text(p_.read_text())
cnt = [0]
def bind_test(X, Y, tree):
    cnt[0] += 1; i = 800000 + cnt[0]
    r = B.make_alt(ctx, comp, SCR, dict(id=i, X=X, kind="donor", Y=Y, donor=dict(tree=tree), tier=1), mutate.BUILD)
    for f in (SCR / "alt").glob(f"alt_{i}.*"): f.unlink()
    return r["status"] == "OK"
sealed_by = {(r["X"], r["Y"]): r for r in sealed}
alts = collections.OrderedDict(); nid = [0]
def add(X, Y, tree, role, **kw):
    k = (X, Y, tree, "donor")
    if k not in alts:
        nid[0] += 1; alts[k] = dict(id=nid[0], X=X, kind="donor", Y=Y, donor=dict(tree=tree), tier=1, roles=[], **kw)
    if role not in alts[k]["roles"]: alts[k]["roles"].append(role)
    return alts[k]
stubs = {}
for X in X_list:
    add(X, X, "host", "identity")
    nid[0] += 1; stubs[X] = dict(id=nid[0], X=X, kind="stub", Y=None, donor=None, tier=1, roles=["stub"])
# method pairs: every bound method-proposed pair of the sealed file
method = [r for r in sealed if r["channels"] and r["eligible"] and r["bound"]]
for r in sorted(method, key=lambda r: (r["X"], r["Y"])): add(r["X"], r["Y"], "pb", "method")
# decoys: strict pool = bound, donor-eligible, decoy candidate, not in the exclusion list (rebuilt), not any channel proposal
pool = sorted((r["X"], r["Y"]) for r in sealed if r["decoy"] and r["eligible"] and r["bound"] and (r["X"], r["Y"]) not in excl and not r["channels"])
rng = random.Random(f"{SEED}|decoy_strict"); order = list(pool); rng.shuffle(order); hc = collections.Counter(); dc = collections.Counter(); drawn = []
for X, Y in order:
    if hc[X] < CAP_HOST and dc[Y] < CAP_DONOR: hc[X] += 1; dc[Y] += 1; drawn.append((X, Y))
for X, Y in sorted(drawn): add(X, Y, "pb", "decoy_strict")
# wrong-body decoys (strict signature, body ratio outside 0.5-2, other file, name-disagree, not excluded): <= 1 per host, <= 2 uses per donor function; within-engine: same-signature other host function
wdc = collections.Counter(); wrong_stats = dict(tried=0, bound=0, hosts_with_candidate=0)
for X in X_list:
    xs, xf = ctx.hfun[X]; key = L.sig_key(xf)
    cands = [n for n in sorted(ctx.dfun) if n != X and L.sig_key(ctx.dfun[n][1]) == key and L.strip_prefix(n) != L.strip_prefix(X) and (X, n) not in excl and donor_ok(n)
             and not (0.5 <= ctx.dfun[n][1]["size"] / xf["size"] <= 2) and ctx.dfun[n][0] != xs]
    random.Random(f"{SEED}|wrong|{X}").shuffle(cands); wrong_stats["hosts_with_candidate"] += bool(cands)
    for Y in [c for c in cands if wdc[c] < CAP_DONOR][:WRONG_TRIES]:
        wrong_stats["tried"] += 1
        if bind_test(X, Y, "pb"): wdc[Y] += 1; wrong_stats["bound"] += 1; add(X, Y, "pb", "decoy_wrong"); break
within_stats = dict(tried=0, bound=0, hosts_with_candidate=0)
for X in X_list:
    xs, xf = ctx.hfun[X]; key = L.sig_key(xf)
    cands = sorted(n for n, (s, f) in ctx.hfun.items() if n != X and L.sig_key(f) == key and host_ok(n)); random.Random(f"{SEED}|within|{X}").shuffle(cands); within_stats["hosts_with_candidate"] += bool(cands)
    for Y in cands[:WITHIN_TRIES]:
        within_stats["tried"] += 1
        if bind_test(X, Y, "host"): within_stats["bound"] += 1; add(X, Y, "host", "decoy_within"); break
# recall subset: 20 hosts stratified by host body size (terciles), exhaustive bound strict-signature donor-eligible donors
byz = sorted(X_list, key=lambda x: (hsize[x], x)); n = len(byz); terc = [byz[: n // 3], byz[n // 3: 2 * n // 3], byz[2 * n // 3:]]
recall_hosts = []; recall_stratum = {}
for k, (grp, m) in enumerate(zip(terc, RECALL_ALLOC)):
    pick = sorted(random.Random(f"{SEED}|recall|{k}").sample(grp, m)); recall_hosts += pick
    for x in pick: recall_stratum[x] = ["small", "medium", "large"][k]
recall_stats = {}
for X in recall_hosts:
    xs, xf = ctx.hfun[X]; key = L.sig_key(xf); cands = [n for n in sorted(ctx.dfun) if L.sig_key(ctx.dfun[n][1]) == key and donor_ok(n)]; nb = 0
    for Y in cands:
        r = sealed_by.get((X, Y)); ok = r["bound"] if (r is not None and r["eligible"]) else bind_test(X, Y, "pb")
        if ok: add(X, Y, "pb", "recall"); nb += 1
    recall_stats[X] = dict(strict_sig_donor_eligible=len(cands), bound=nb)
# covariates for every donor alternate; ids final
alist = []
for k, a in alts.items():
    a = dict(a); a.update(covariates(a["X"], a["Y"], a["donor"]["tree"])); a["role"] = a["roles"][0]; alist.append(a)
for X in X_list:
    s = dict(stubs[X]); s["role"] = "stub"; alist.append(s)
alist.sort(key=lambda a: a["id"])
# pair table (ITT / binding denominators): every method-proposed pair of the sealed file with its bind status (category only), and the strict decoy pool
pairs = [dict(X=r["X"], Y=r["Y"], channels=r["channels"], eligible=r["eligible"], bound=r["bound"], fail_cat=r["fail_cat"], near_identical=r.get("near_identical"), name_agree=r["name_agree"], overlap=r.get("overlap"), decoy_candidate=r["decoy"],
              in_exclusion=(r["X"], r["Y"]) in excl, host_file=r["host_file"]) for r in sealed]
plan = dict(script="demo/harness/e20/exploratory_plan.py", seed=SEED, sealed_sha256=SEALED_SHA, switched=X_list, alts=alist, pairs=pairs, hosts=[dict(name=x, file=hfile[x], size=hsize[x]) for x in X_list],
            recall=dict(hosts=recall_hosts, stratum=recall_stratum, per_host=recall_stats, alloc=list(RECALL_ALLOC), seed=SEED), caps=dict(per_host=CAP_HOST, per_donor=CAP_DONOR), exclusion_pairs=len(excl),
            decoy_pool=dict(bound_exclusion_adjusted=len(pool), hosts=len({x for x, _ in pool}), donors=len({y for _, y in pool}), drawn=len(drawn), drawn_hosts=len(hc), drawn_donors=len(dc), files=len({hfile[x] for x, _ in drawn})),
            wrong=wrong_stats, within=within_stats, role_counts=dict(collections.Counter(r for a in alist for r in a["roles"])), binder_frozen_commit="bb6c814")
# frozen-binder limitation (found at build time, before any swap): a host function with a function-pointer parameter gets a dispatcher prototype the frozen generator renders wrongly ('boolean *(*)()'), so the host
# file does not compile. Such hosts are HOST-LEVEL UNSCORABLE by tooling (not edited, not run); their method pairs count as UNSCORABLE in the ITT frame.
bad_hosts = sorted(X for X in X_list if any("(*)" in t for t, _ in ctx.hfun[X][1]["params"])); plan["build_excluded_hosts"] = bad_hosts
json.dump(plan, open(sys.argv[3], "w"), indent=0)
bp = dict(plan, switched=[x for x in X_list if x not in bad_hosts], alts=[a for a in alist if a["X"] not in bad_hosts]); json.dump(bp, open(sys.argv[3].replace(".json", "_build.json"), "w"), indent=0)
print(len(alist), "alternates;", plan["role_counts"], "decoy pool", plan["decoy_pool"], "wrong", wrong_stats, "within", within_stats, "bind tests", cnt[0])
