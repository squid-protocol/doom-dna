"""E20 feasibility summary (our code): labels per alternate, per-control counts, observability strata, S5 gates, glue and cost. Counts and rates only.
Usage: python summarise.py <build_dir> <plan.json> <run.jsonl> <feasibility_functions.json> <out.json> [<run2 jsonl for a repeat>]"""
import collections, json, statistics, sys
from pathlib import Path
build, planf, runf, fxf, outf = sys.argv[1:6]
man = json.load(open(Path(build) / "manifest.json")); plan = json.load(open(planf)); fx = json.load(open(fxf)); alts = {a["id"]: a for a in man["alts"]}
rows = collections.defaultdict(list)
for l in open(runf): r = json.loads(l); rows[r["alt"]].append(r)
def label(a):
    r = rows.get(a)
    if not r: return None
    if any(x["outcome"] in ("div", "crash", "hang", "length") for x in r): return "FAIL"
    if any(x["outcome"] == "void" for x in r): return "VOID"
    return "PASS"
def failkind(a): return next((x["outcome"] for x in rows[a] if x["outcome"] in ("div", "crash", "hang", "length")), None)
lab = {a: label(a) for a in alts}; X = [d["name"] for d in fx["draw"]]; xinfo = {d["name"]: d for d in fx["draw"]}
byX = collections.defaultdict(dict)
for a in alts.values(): byX[a["X"]].setdefault(a["role"], []).append(a["id"])
ident = {x: lab[byX[x]["identity"][0]] for x in X}; stub = {x: lab[byX[x]["stub"][0]] for x in X}
attempted = len(X); ident_pass = [x for x in X if ident[x] == "PASS"]; observable = [x for x in ident_pass if stub[x] == "FAIL"]; unobservable = [x for x in ident_pass if stub[x] == "PASS"]
S = collections.OrderedDict()
S["functions"] = X; S["identity_by_X"] = ident; S["stub_by_X"] = stub; S["observable_X"] = observable; S["unobservable_X"] = unobservable; S["identity_failed_X"] = [x for x in X if ident[x] != "PASS"]
def cnt(ids, unsc=0):
    c = collections.Counter(lab[i] for i in ids); return dict(PASS=c["PASS"], FAIL=c["FAIL"], VOID=c["VOID"], UNSCORABLE=unsc + sum(1 for i in ids if alts[i]["status"] != "OK"), n=len(ids))
roles = ["identity", "stub", "const", "shimbody", "positive_identical", "positive_near_identical", "decoy_size", "decoy_wrong", "decoy_within"]
skipped = collections.Counter(); taken = collections.Counter(); nocand = collections.Counter()
for r in plan["summary"]:
    for role in ("decoy_size", "decoy_wrong"):
        skipped[role] += r[role]["skipped_unbindable"]; taken[role] += r[role]["taken"]
        if r["sig_candidates"] == 0: nocand[role] += 1
S["per_control"] = {}
for role in roles:
    ids = [a["id"] for a in alts.values() if a["role"] == role]
    d = cnt(ids, skipped[role] if role in ("decoy_size", "decoy_wrong") else 0); d["unscorable_candidates_skipped"] = skipped[role] if role in ("decoy_size", "decoy_wrong") else 0
    d["fail_kinds"] = dict(collections.Counter(failkind(i) for i in ids if lab[i] == "FAIL"))
    shim = [alts[i]["stats"]["glue_total"] for i in ids if "stats" in alts[i] and alts[i]["status"] == "OK"]; d["glue_lines_mean_max"] = [round(statistics.mean(shim), 1), max(shim)] if shim else None
    d["run_secs_total"] = round(sum(r["secs"] for i in ids for r in rows.get(i, [])), 1); d["run_jobs"] = sum(len(rows.get(i, [])) for i in ids)
    S["per_control"][role] = d
S["identity_pass_rate"] = [len(ident_pass), attempted]; S["stub_fail_rate_among_identity_pass"] = [len(observable), len(ident_pass)]
pos = [a["id"] for a in alts.values() if a["role"].startswith("positive")]; S["positive"] = dict(n=len(pos), pass_=sum(lab[i] == "PASS" for i in pos), X=[alts[i]["X"] for i in pos], none_for=[x for x in X if not any(alts[i]["role"].startswith("positive") for i in byX[x].get("positive_identical", []) + byX[x].get("positive_near_identical", []))])
def dec(xs, rl):
    ids = [i for x in xs for r in rl for i in byX[x].get(r, [])]; sc = [i for i in ids if lab[i] in ("PASS", "FAIL")]; return dict(n_scored=len(sc), pass_=sum(lab[i] == "PASS" for i in sc), void=sum(lab[i] == "VOID" for i in ids), n_decoys=len(ids), X_with_decoy=len({alts[i]["X"] for i in ids}))
S["decoy"] = dict(observable_all=dec(observable, ["decoy_size", "decoy_wrong", "decoy_within"]), observable_donor_only=dec(observable, ["decoy_size", "decoy_wrong"]), observable_within_only=dec(observable, ["decoy_within"]),
                  observable_size=dec(observable, ["decoy_size"]), observable_wrong=dec(observable, ["decoy_wrong"]), unobservable_all=dec(unobservable, ["decoy_size", "decoy_wrong", "decoy_within"]), all_identity_pass=dec(ident_pass, ["decoy_size", "decoy_wrong", "decoy_within"]))
def strat(key):
    out = collections.OrderedDict()
    for x in X:
        k = key(xinfo[x]); o = out.setdefault(k, dict(n=0, identity_pass=0, observable=0)); o["n"] += 1; o["identity_pass"] += x in ident_pass; o["observable"] += x in observable
    return out
S["by_tercile"] = strat(lambda d: ["small", "middle", "large"][d["tercile"]]); S["by_hot"] = strat(lambda d: "hot" if d["hot"] else "not hot"); S["by_usable"] = strat(lambda d: "E15 usable" if d["usable"] else "not usable")
S["no_signature_compatible_donor_X"] = nocand["decoy_size"]; S["decoy_X_coverage"] = {r["X"]: dict(sig=r["sig_candidates"], size=r["decoy_size"]["taken"], wrong=r["decoy_wrong"]["taken"], within=1 if "decoy_within" in byX[r["X"]] else 0) for r in plan["summary"]}
allv = [x for a in alts for x in rows.get(a, [])]; S["void_swaps"] = sum(1 for a in alts if lab[a] == "VOID"); S["swaps_run"] = sum(1 for a in alts if lab[a]); S["demo_runs"] = len(allv); S["run_secs_total"] = round(sum(x["secs"] for x in allv), 1)
S["build_secs"] = man["build_secs"]; S["calls_vs_clean_entries_mismatch_on_same"] = sum(1 for x in allv if x["outcome"] == "same" and x["calls"] != x["clean_entries"])
S["unscorable_reasons"] = dict(collections.Counter((a["reason"][:70] if a["status"] != "OK" else "OK") for a in alts.values()))
json.dump(S, open(outf, "w"), indent=1); print(json.dumps({k: S[k] for k in ("identity_pass_rate", "stub_fail_rate_among_identity_pass", "positive", "decoy", "per_control")}, indent=0)[:4000])
