"""E20 feasibility PASS 2 summary (our code): labels per alternate, gates, per-kind decoy rates with exact bounds, panel, Tier-2, binding rates, cost. Counts and rates only.
Usage: python summarise_pass2.py <build_dir> <plan_pass2.json> <pools_pass2.json> <run.jsonl> <feasibility_functions.json> <gate.json> <out.json>"""
import collections, json, math, re, statistics, sys
from pathlib import Path
build, planf, poolf, runf, fxf, gatef, outf = sys.argv[1:8]
man = json.load(open(Path(build) / "manifest.json")); plan = json.load(open(planf)); pools = json.load(open(poolf))["candidates"]; fx = json.load(open(fxf)); alts = {a["id"]: a for a in man["alts"]}
rows = collections.defaultdict(list)
for l in open(runf): r = json.loads(l); rows[r["alt"]].append(r)
def label(a):
    r = rows.get(a)
    if not r: return None
    if any(x["outcome"] in ("div", "crash", "hang", "length") for x in r): return "FAIL"
    if any(x["outcome"] == "void" for x in r): return "VOID"
    return "PASS"
def failkind(a): return next((x["outcome"] for x in rows[a] if x["outcome"] in ("div", "crash", "hang", "length")), None)
lab = {a: label(a) for a in alts}; X = [d["name"] for d in fx["draw"]]
# ---- exact binomial bounds
def cdf(k, n, p): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))
def upper(k, n, alpha):
    if n == 0: return None
    if k >= n: return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if cdf(k, n, mid) > alpha: lo = mid
        else: hi = mid
    return round(hi, 4)
def lower(k, n, alpha):
    if n == 0 or k == 0: return 0.0 if n else None
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if 1 - cdf(k - 1, n, mid) < alpha: lo = mid
        else: hi = mid
    return round(lo, 4)
def rate(k, n): return dict(k=k, n=n, rate=round(k / n, 4) if n else None, upper95_one_sided=upper(k, n, 0.05), cp95_two_sided=[lower(k, n, 0.025), upper(k, n, 0.025)] if n else None)
def icc_deff(groups):
    """ANOVA ICC of 0/1 outcomes by cluster and design effect 1 + (mean cluster size - 1) * icc, icc clipped to [0, 1]; 0 when there are no passes or fewer than 2 clusters"""
    vals = [v for g in groups for v in g]; n = len(vals); m = len([g for g in groups if g])
    if not n or m < 2 or sum(vals) == 0: return 0.0, 1.0
    gm = sum(vals) / n; ssb = sum(len(g) * (sum(g) / len(g) - gm) ** 2 for g in groups if g); ssw = sum(sum((v - sum(g) / len(g)) ** 2 for v in g) for g in groups if g)
    msb = ssb / (m - 1); msw = ssw / (n - m) if n > m else 0.0; n0 = (n - sum(len(g) ** 2 for g in groups if g) / n) / (m - 1)
    icc = max(0.0, min(1.0, (msb - msw) / (msb + (n0 - 1) * msw))) if (msb + (n0 - 1) * msw) > 0 else 0.0
    return round(icc, 4), round(1 + (n / m - 1) * icc, 4)
S = collections.OrderedDict(); byX = collections.defaultdict(lambda: collections.defaultdict(list))
for a in alts.values(): byX[a["X"]][a["role"]].append(a["id"])
ident = {x: lab[byX[x]["identity"][0]] for x in X}; stub = {x: lab[byX[x]["stub"][0]] for x in X}
ident_pass = [x for x in X if ident[x] == "PASS"]; observable = [x for x in ident_pass if stub[x] == "FAIL"]; unobs = [x for x in ident_pass if stub[x] == "PASS"]
S["switch_off_gate"] = json.load(open(gatef))["identical"], json.load(open(gatef))["n"]
S["identity"] = dict(pass_=len(ident_pass), n=len(X), failed=[x for x in X if ident[x] != "PASS"]); S["observable_X"] = len(observable); S["unobservable_X"] = unobs
def cnt(role_ids):
    c = collections.Counter(lab[i] for i in role_ids if i in alts and alts[i]["status"] == "OK"); return dict(PASS=c["PASS"], FAIL=c["FAIL"], VOID=c["VOID"], UNSCORABLE=sum(1 for i in role_ids if alts[i]["status"] != "OK"), n=len(role_ids), fail_kinds=dict(collections.Counter(failkind(i) for i in role_ids if lab[i] == "FAIL")))
roles = sorted({a["role"] for a in alts.values()}); S["per_role"] = {r: cnt([a["id"] for a in alts.values() if a["role"] == r]) for r in roles}
S["stub_fail"] = dict(fail=sum(1 for x in ident_pass if stub[x] == "FAIL"), n=len(ident_pass)); S["rewrite"] = S["per_role"]["rewrite"]
# ---- decoys (gate set = prboom-plus Tier-1 strict + relaxed on observable X; VOID excluded from n and reported)
def decoy_rows(rl, xs): return [(alts[i]["X"], lab[i]) for x in xs for r in rl for i in byX[x].get(r, []) if lab.get(i) in ("PASS", "FAIL", "VOID")]
def dec(rl, xs):
    rr = decoy_rows(rl, xs); sc = [(x, l) for x, l in rr if l in ("PASS", "FAIL")]; k = sum(1 for _, l in sc if l == "PASS")
    d = rate(k, len(sc)); d["void"] = sum(1 for _, l in rr if l == "VOID"); d["X_with_decoy"] = len({x for x, _ in sc})
    groups = collections.defaultdict(list)
    for x, l in sc: groups[x].append(1 if l == "PASS" else 0)
    icc, deff = icc_deff(list(groups.values())); d["icc"] = icc; d["deff"] = deff
    if sc: ne = len(sc) / deff; d["upper95_cluster_adjusted"] = upper(int(math.ceil(k / deff)), int(round(ne)), 0.05) if k else upper(0, int(round(ne)), 0.05)
    m = len(groups); kc = sum(1 for g in groups.values() if any(g)); d["cluster_any_pass"] = dict(clusters=m, with_pass=kc, upper95_one_sided=upper(kc, m, 0.05))
    d["per_cluster_n"] = dict(sorted(((x, len(g)) for x, g in groups.items()), key=lambda t: -t[1])[:8]); return d
S["decoy"] = dict(gate_set_observable=dec(["decoy_strict", "decoy_relaxed"], observable), gate_set_all_identity_pass=dec(["decoy_strict", "decoy_relaxed"], ident_pass),
                  strict=dec(["decoy_strict"], observable), relaxed=dec(["decoy_relaxed"], observable), wrong_body=dec(["decoy_wrong"], observable), within_engine=dec(["decoy_within"], observable),
                  tier2_strict=dec(["t2_decoy_strict"], observable), tier2_relaxed=dec(["t2_decoy_relaxed"], observable), all_kinds_observable=dec(["decoy_strict", "decoy_relaxed", "decoy_wrong", "decoy_within"], observable))
g = S["decoy"]["gate_set_observable"]; S["decoy_gate"] = dict(n=g["n"], n_ge_40=g["n"] >= 40, observed_le_10pct=(g["rate"] is not None and g["rate"] <= 0.10), upper95_le_15pct=(g["upper95_one_sided"] is not None and g["upper95_one_sided"] <= 0.15),
          upper95_cluster_adjusted_le_15pct=(g.get("upper95_cluster_adjusted") is not None and g["upper95_cluster_adjusted"] <= 0.15))
S["decoy_gate"]["met"] = bool(S["decoy_gate"]["n_ge_40"] and S["decoy_gate"]["observed_le_10pct"] and S["decoy_gate"]["upper95_le_15pct"] and S["decoy_gate"]["upper95_cluster_adjusted_le_15pct"])
# ---- panel
def panel(role):
    ids = [a["id"] for a in alts.values() if a["role"] == role]; c = cnt(ids); pl = [p for p in plan["panel"] if p["role"] == role]
    scored = c["PASS"] + c["FAIL"] + c["VOID"]; c["list_n"] = len(pl); c["not_in_host_scope_or_unreached"] = [p["name"] for p in pl if not (p["in_host_scope"] and p["reach"] >= 1)]
    c["pass_rate_scorable"] = rate(c["PASS"], scored); c["itt_pass_over_list"] = rate(c["PASS"], len(pl)); c["failed"] = [alts[i]["X"] for i in ids if lab.get(i) == "FAIL"]
    c["unscorable_reasons"] = dict(collections.Counter(re.sub(r"[‘’']\w+[‘’']|\d+", "Q", alts[i]["reason"])[-70:] for i in ids if alts[i]["status"] != "OK")); return c
S["panel_identical"] = panel("panel_identical"); S["panel_near"] = panel("panel_near")
pi = S["panel_identical"]; S["panel_gate"] = dict(n_scorable=pi["PASS"] + pi["FAIL"] + pi["VOID"], pass_=pi["PASS"], rate=pi["pass_rate_scorable"]["rate"], met=bool(pi["PASS"] + pi["FAIL"] + pi["VOID"] and pi["PASS"] / (pi["PASS"] + pi["FAIL"] + pi["VOID"]) >= 0.95))
S["extra_positives"] = {r: cnt([a["id"] for a in alts.values() if a["role"] == r]) for r in ("pos_cr", "pos_dg")}
for r, d in S["extra_positives"].items(): d["failed"] = [alts[i]["X"] for i in alts if alts[i]["role"] == r and lab.get(i) == "FAIL"]; d["identical_text_all"] = plan["extra_positives"][r[-2:]]["identical_text_all"]
# ---- Tier 2
def sh_sum(ids):
    t = collections.Counter()
    for i in ids:
        for r in rows.get(i, []):
            if r.get("shadow"): t["gets"] += r["shadow"][0]; t["created"] += r["shadow"][1]; t["freed"] += r["shadow"][2]; t["nonzero_at_free"] += r["shadow"][3]; t["demo_runs_with_store"] += 1
    return dict(t)
t2 = {}
for k in (1, 2):
    ids = [a["id"] for a in alts.values() if a["role"] == "t2_identity" and a.get("n_shadow_planned") == k]; c = cnt(ids); c["shadow"] = sh_sum(ids); c["crashes"] = sum(1 for i in ids if failkind(i) == "crash"); t2[f"identity_forced_k{k}"] = c
ids = [a["id"] for a in alts.values() if a["role"] == "t2_stub"]; c = cnt(ids); c["shadow"] = sh_sum(ids); t2["stub"] = c
dd = {}
for a in alts.values():
    if a["role"].startswith("t2_decoy"): dd.setdefault(a["stats"]["n_shadow_fields"] if "stats" in a else -1, []).append(a["id"])
t2["decoys_by_n_shadow_fields"] = {str(k): dict(cnt(v), shadow=sh_sum(v), fields=[alts[i]["stats"]["shadow_fields"] for i in v], opaque=[alts[i]["stats"]["opaque_types"] for i in v]) for k, v in sorted(dd.items())}
S["tier2"] = t2
# ---- binding and pools
cat = lambda r: ("missing field/type" if re.search(r"has no member|unknown type", r) else "callee without host counterpart" if "unbound callee" in r else "callee inactive in host" if "not active" in r else "helper depth/count" if re.search(r"helper depth|more than 5", r) else "callee arity/type mismatch" if re.search(r"too many arguments|too few arguments|conflicting types|incompatible", r) else "undeclared identifier" if "undeclared" in r else "tier2 not applicable (no field to shadow)" if "no field to shadow" in r else "other")
bind = {}
for sigt in ("strict", "relaxed"):
    c = [d for d in pools if d["sig"] == sigt]; t1 = sum(1 for d in c if d["tier"] == 1); tt2 = sum(1 for d in c if d["tier"] == 2); un = [d for d in c if d["tier"] is None]
    bind[sigt] = dict(candidates=len(c), tier1=rate(t1, len(c)), tier2=rate(tt2, len(c)), unscorable=rate(len(un), len(c)), unscorable_reasons=dict(collections.Counter(cat(d["reason"]) for d in un)), tier2_by_nfields=dict(collections.Counter(str(d["nfields"]) for d in c if d["tier"] == 2)))
S["binding"] = bind; keys = ["sig_strict", "sig_relaxed_only", "donor_eligible_strict", "donor_eligible_relaxed", "size_matched_strict", "size_matched_relaxed", "wrong_pool", "within_pool"]
S["pre_binding_pools"] = {k: sum(plan["summary"][x][k] for x in X) for k in keys}; S["X_with_pool"] = {k: sum(1 for x in X if plan["summary"][x][k] > 0) for k in keys}
S["decoy_draw"] = dict(cap_history=plan["cap_history"], final_cap=plan["final_cap"], tier1_prboom_decoys_planned=sum(1 for a in alts.values() if a["role"] in ("decoy_strict", "decoy_relaxed")))
allv = [x for a in alts for x in rows.get(a, [])]; S["demo_runs"] = len(allv); S["run_secs_total"] = round(sum(x["secs"] for x in allv), 1); S["build_secs"] = man["build_secs"]
S["void_swaps"] = sum(1 for a in alts if lab[a] == "VOID"); S["swaps_run"] = sum(1 for a in alts if lab[a]); S["calls_vs_clean_entries_mismatch_on_same"] = sum(1 for x in allv if x["outcome"] == "same" and x["calls"] != x["clean_entries"])
S["crash_hang_by_role"] = {r: dict(crash=sum(1 for i in alts if alts[i]["role"] == r and failkind(i) == "crash"), hang=sum(1 for i in alts if alts[i]["role"] == r and failkind(i) == "hang")) for r in roles}
S["glue_lines"] = {r: (lambda v: [round(statistics.mean(v), 1), max(v)] if v else None)([alts[i]["stats"]["glue_total"] for i in alts if alts[i]["role"] == r and alts[i]["status"] == "OK" and "stats" in alts[i]]) for r in roles}
json.dump(S, open(outf, "w"), indent=1, default=str); print(json.dumps({k: S[k] for k in ("switch_off_gate", "identity", "stub_fail", "rewrite", "decoy_gate", "panel_gate")}, default=str)[:2500])
