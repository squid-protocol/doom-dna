"""E20 EXPLORATORY analysis (our code; FROZEN BEFORE THE SWAPS RUN). Every output of preregistration/E20_EXPLORATORY_PHASE.md, descriptive only; nothing here is a confirmatory test.
Inputs: the swap plan json (exploratory_plan.py), the build manifest (build_e20.py output: per-alternate bind/compile status), the runner rows (run_exploratory.py), optionally the audit verdicts by alternate id.
Labels: PASS / FAIL / VOID (executed-counter zero) / UNSCORABLE (does not bind, or compile/link fails in the real build) / HOSTDROP (the identity swap of that host did not PASS: host dropped, reported separately).
Observability: observable host = identity PASS and no-op stub FAIL; unobservable = stub PASS. Intervals: Wilson and exact Clopper-Pearson (pair level), cluster bootstrap by host, by source file, by donor function and the
two-way (file x donor function) crossed resample (10,000 resamples, seed 20260430); the HEADLINE interval is the widest of all of them (conservative). Unscorable counts as FAIL / as PASS in the intent-to-treat (ITT) table;
a row is labelled 'binding-limited' when the worst-case (UNSCORABLE as FAIL) headline interval includes 0.
Usage: python analyse_exploratory.py <plan.json> <manifest.json> <rows.jsonl> <out_prefix> [--verdicts verdicts_by_alt.json] [--boot 10000]"""
import collections, json, math, sys
from pathlib import Path
import numpy as np
from scipy.stats import beta as _beta
SEED = 20260430; STRONG = ("exact", "twin", "xtwin", "seed"); EXT = ("ext1", "ext2", "ext3")
COLS = {1: "leveltime", 2: "prnd", 3: "rnd", 4: "x", 5: "y", 6: "z", 7: "angle", 8: "health", 9: "armor", 10: "readyweapon", 11: "ammo0", 12: "ammo1", 13: "ammo2", 14: "ammo3", 15: "nmobjs", 16: "mobjhash", 17: "sectorhash", 18: "keymask"}
# ------------------------------------------------------------------ intervals
def wilson(k, n, z=1.959964):
    if n == 0: return None
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return [max(0.0, c - h), min(1.0, c + h)]
def cp(k, n, a=0.05):
    if n == 0: return None
    return [0.0 if k == 0 else float(_beta.ppf(a / 2, k, n - k + 1)), 1.0 if k == n else float(_beta.ppf(1 - a / 2, k + 1, n - k))]
def cp_upper(k, n, a=0.05):
    if n == 0: return None
    return 1.0 if k == n else float(_beta.ppf(1 - a, k + 1, n - k))
def weights(items, mode, B, rng):
    """B x n matrix of resample multiplicities (cluster bootstrap); mode host | file | donor | twoway"""
    n = len(items)
    def mult(key):
        cl = sorted({i[key] for i in items}); idx = {c: j for j, c in enumerate(cl)}; C = rng.multinomial(len(cl), [1 / len(cl)] * len(cl), size=B); return C[:, [idx[i[key]] for i in items]], len(cl)
    if mode == "twoway":
        a, na = mult("file"); b, nb = mult("donor"); return a * b, min(na, nb)
    return mult(mode)
def boot_rates(items, y, B, rng):
    out = {}
    if not items: return out
    for mode in ("host", "file", "donor", "twoway"):
        W, nc = weights(items, mode, B, rng)
        if nc < 2: out[mode] = None; continue
        den = W.sum(1); num = (W * y[None, :]).sum(1)
        with np.errstate(invalid="ignore", divide="ignore"): r = np.where(den > 0, num / den, np.nan)
        out[mode] = [float(np.nanpercentile(r, 2.5)), float(np.nanpercentile(r, 97.5))]
    return out
def widest(ints):
    ints = [i for i in ints if i]; return [min(i[0] for i in ints), max(i[1] for i in ints)] if ints else None
def rate_row(name, items, ys, B, rng, extra=None):
    """items: list of dicts with host/file/donor; ys: 0/1 list"""
    n = len(items); k = int(sum(ys)); r = dict(name=name, k=k, n=n, rate=(k / n if n else None), hosts=len({i["host"] for i in items}), files=len({i["file"] for i in items}), donors=len({i["donor"] for i in items}))
    if n:
        r["wilson"] = wilson(k, n); r["exact"] = cp(k, n); r["boot"] = boot_rates(items, np.array(ys, float), B, rng); r["headline"] = widest([r["wilson"], r["exact"]] + list(r["boot"].values()))
    if extra: r.update(extra)
    return r
# ------------------------------------------------------------------ labels
def load(plan, manifest, rows, verdicts=None):
    man = {a["id"]: a for a in manifest["alts"]}; pal = {a["id"]: a for a in plan["alts"]}; byalt = collections.defaultdict(list)
    for r in rows: byalt[r["alt"]].append(r)
    hfile = {h["name"]: h["file"] for h in plan["hosts"]}
    def lab(a):
        m = man.get(a["id"]); rs = byalt.get(a["id"])
        if m is None or m.get("status") != "OK": return "UNSCORABLE"
        if not rs: return "NOTRUN"
        if any(r["outcome"] in ("div", "crash", "hang", "length") for r in rs): return "FAIL"
        if any(r["outcome"] == "void" for r in rs): return "VOID"
        if any(r["outcome"] == "noreach" for r in rs): return "NOREACH"
        return "PASS"
    L = {i: lab(a) for i, a in pal.items()}
    ident = {a["X"]: L[a["id"]] for a in plan["alts"] if "identity" in a["roles"]}; stub = {a["X"]: L[a["id"]] for a in plan["alts"] if a["kind"] == "stub"}
    dropped = {X for X, l in ident.items() if l not in ("PASS", "UNSCORABLE")}; tooling = {X for X, l in ident.items() if l == "UNSCORABLE"}
    obs = {X: ("dropped" if X in dropped else "tooling-excluded" if X in tooling else "observable" if stub.get(X) == "FAIL" else "unobservable" if stub.get(X) == "PASS" else "unknown") for X in hfile}
    items = {}
    for a in plan["alts"]:
        if a["kind"] != "donor" or "identity" in a["roles"] and len(a["roles"]) == 1: continue
        l = L[a["id"]]
        if a["X"] in dropped: l = "HOSTDROP"
        rs = byalt.get(a["id"], []); fr = next((r for r in rs if r["outcome"] in ("div", "crash", "hang", "length")), None)
        it = dict(a, label=l, host=a["X"], file=hfile[a["X"]], donor=f"{a['donor']['tree']}:{a['Y']}", obs=obs[a["X"]], fail_kind=(fr or {}).get("outcome"), tic=(fr or {}).get("tic"), mask=(fr or {}).get("mask"), demos_run=len(rs))
        if verdicts and str(a["id"]) in verdicts: it["audit"] = verdicts[str(a["id"])]
        items[a["id"]] = it
    return dict(L=L, ident=ident, stub=stub, dropped=dropped, obs=obs, items=items, byalt=byalt, man=man, hfile=hfile)
def y_of(it): return 1 if it["label"] == "PASS" else 0
def scored(items): return [i for i in items if i["label"] in ("PASS", "FAIL")]
# ------------------------------------------------------------------ AUC
def auc(score, y):
    s = np.asarray(score, float); y = np.asarray(y, int); m = np.isfinite(s); s, y = s[m], y[m]; p = int(y.sum()); q = len(y) - p
    if p == 0 or q == 0: return None
    order = np.argsort(s, kind="mergesort"); ranks = np.empty(len(s)); ss = s[order]; i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and ss[j + 1] == ss[i]: j += 1
        ranks[order[i: j + 1]] = (i + j) / 2 + 1; i = j + 1
    return float((ranks[y == 1].sum() - p * (p + 1) / 2) / (p * q))
def auc_row(name, items, score_fn, B, rng, label=""):
    its = [i for i in items if np.isfinite(score_fn(i) if score_fn(i) is not None else np.nan)]; y = np.array([y_of(i) for i in its]); s = np.array([float(score_fn(i)) for i in its])
    r = dict(name=name, n=len(its), passes=int(y.sum()), hosts=len({i["host"] for i in its}), note=label)
    r["auc"] = auc(s, y) if len(its) else None
    if r["auc"] is not None and len({i["host"] for i in its}) >= 2:
        hs = sorted({i["host"] for i in its}); idx = {h: [k for k, i in enumerate(its) if i["host"] == h] for h in hs}; vals = []
        for _ in range(min(B, 2000)):
            pick = rng.integers(0, len(hs), len(hs)); sel = [k for p in pick for k in idx[hs[p]]]; a_ = auc(s[sel], y[sel])
            if a_ is not None: vals.append(a_)
        r["auc_host_boot95"] = [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if len(vals) > 20 else None
    return r
def logit(X, y, l2=1.0, it=50):
    Xb = np.column_stack([np.ones(len(X)), X]); w = np.zeros(Xb.shape[1])
    for _ in range(it):
        z = np.clip(Xb @ w, -30, 30); p = 1 / (1 + np.exp(-z)); g = Xb.T @ (p - y) + l2 * np.r_[0, w[1:]]; H = (Xb * (p * (1 - p))[:, None]).T @ Xb + l2 * np.diag(np.r_[0, np.ones(len(w) - 1)])
        w = w - np.linalg.solve(H + 1e-9 * np.eye(len(w)), g)
    return w
def loho_auc(items, feats, B, rng):
    its = [i for i in items if all(f(i) is not None and np.isfinite(f(i)) for f in feats)]; y = np.array([y_of(i) for i in its]); X = np.array([[f(i) for f in feats] for i in its], float)
    if len(its) < 20 or y.sum() < 3 or y.sum() > len(y) - 3: return dict(n=len(its), auc=None)
    X = (X - X.mean(0)) / np.where(X.std(0) > 0, X.std(0), 1); hosts = np.array([i["host"] for i in its]); pred = np.zeros(len(its))
    for h in sorted(set(hosts)):
        te = hosts == h; tr = ~te
        if y[tr].sum() == 0 or y[tr].sum() == tr.sum(): pred[te] = y[tr].mean(); continue
        w = logit(X[tr], y[tr]); pred[te] = np.column_stack([np.ones(te.sum()), X[te]]) @ w
    return dict(n=len(its), passes=int(y.sum()), auc=auc(pred, y))
# ------------------------------------------------------------------ main analysis
def decode_mask(m):
    return [COLS[c] for c in range(1, 19) if m is not None and (m >> c) & 1]
def mask_class(m):
    if m is None: return "no mask"
    cs = {c for c in range(1, 19) if (m >> c) & 1}
    if not cs: return "no mask"
    if cs <= {2, 3}: return "RNG index only"
    if cs <= {15, 16, 17}: return "world state only (mobj count/hash, sectors)"
    if cs <= {4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18}: return "player state only"
    if cs & {2, 3} and cs & {15, 16, 17}: return "RNG and world"
    return "mixed"
def analyse(plan, manifest, rows, verdicts=None, B=10000):
    rng = np.random.default_rng(SEED); D = load(plan, manifest, rows, verdicts); items = D["items"]; res = {}
    its = list(items.values()); pb = lambda i: i["donor"].startswith("pb:")
    # ---- controls and run size
    ctr = {}
    idl = collections.Counter(D["ident"].values()); stl = collections.Counter(D["stub"].values())
    attempted = [X for X, l in D["ident"].items() if l not in ("NOTRUN", "UNSCORABLE")]
    ctr["identity"] = dict(hosts=len(D["ident"]), attempted=len(attempted), pass_=sum(D["ident"][X] == "PASS" for X in attempted), unscorable=idl.get("UNSCORABLE", 0), labels=dict(idl),
                           pass_rate_attempted=(sum(D["ident"][X] == "PASS" for X in attempted) / len(attempted) if attempted else None), wilson=wilson(sum(D["ident"][X] == "PASS" for X in attempted), len(attempted)),
                           failed_hosts=sorted(X for X in attempted if D["ident"][X] != "PASS"))
    st_att = [X for X in attempted if D["ident"][X] == "PASS" and D["stub"].get(X) in ("PASS", "FAIL")]
    ctr["stub"] = dict(hosts_with_identity_pass=len(st_att), stub_fail=sum(D["stub"][X] == "FAIL" for X in st_att), stub_pass_unobservable=sum(D["stub"][X] == "PASS" for X in st_att), labels=dict(stl),
                       observable_share=(sum(D["stub"][X] == "FAIL" for X in st_att) / len(st_att) if st_att else None))
    ctr["gate_identity_ge_95"] = (ctr["identity"]["pass_rate_attempted"] or 0) >= 0.95; ctr["gate_stub_fails_on_majority"] = (ctr["stub"]["stub_pass_unobservable"] <= 0.5 * max(1, len(st_att)))
    ctr["hosts_dropped"] = len(D["dropped"]); ctr["hosts_tooling_excluded"] = sum(1 for l in D["ident"].values() if l == "UNSCORABLE"); ctr["observability_by_host"] = dict(collections.Counter(D["obs"].values()))
    roles = collections.defaultdict(collections.Counter)
    for a in plan["alts"]:
        for r in a["roles"]: roles[r][D["L"][a["id"]]] += 1
    ctr["labels_by_role"] = {r: dict(c) for r, c in roles.items()}
    allrows = [r for r in rows]; ctr["demo_runs"] = len(allrows); ctr["cpu_seconds"] = round(sum(r.get("secs") or 0 for r in allrows), 1)
    ctr["outcomes"] = dict(collections.Counter(r["outcome"] for r in allrows)); ctr["alternates_total"] = len(plan["alts"])
    bad = [r for r in allrows if r["outcome"] in ("crash", "hang")]; ctr["crash_hang_runs"] = len(bad); ctr["crash_hang_alternates_nonstub"] = sum(1 for a in plan["alts"] if a["kind"] != "stub" and any(r["outcome"] in ("crash", "hang") for r in D["byalt"].get(a["id"], [])))
    res["controls"] = ctr
    # ---- method proposals (pair table = binding denominators), keyed by (X, Y)
    altkey = {(i["X"], i["Y"]): i for i in its if pb(i)}
    prop = []
    for p in plan["pairs"]:
        if not p["channels"] or not p["eligible"]: continue
        a = altkey.get((p["X"], p["Y"])); host = p["X"]
        if host in D["dropped"]: continue
        if a is not None and a["label"] in ("PASS", "FAIL"): lab = a["label"]
        elif a is not None and a["label"] == "VOID": lab = "VOID"
        else: lab = "UNSCORABLE"
        prop.append(dict(host=host, file=p["host_file"], donor=f"pb:{p['Y']}", X=host, Y=p["Y"], channels=p["channels"], label=lab, near_identical=bool(p.get("near_identical")), name_agree=p["name_agree"], obs=D["obs"][host], bound=p["bound"], overlap=p.get("overlap"),
                         fail_kind=(a or {}).get("fail_kind"), mask=(a or {}).get("mask"), id=(a or {}).get("id")))
    res["proposal_frame"] = dict(eligible_proposals=len(prop), ineligible_donor_not_reached=sum(1 for p in plan["pairs"] if p["channels"] and not p["eligible"]), bound=sum(p["bound"] for p in prop), scorable=sum(p["label"] in ("PASS", "FAIL") for p in prop))
    groups = collections.OrderedDict()
    def has(p, pred): return any(pred(c) for c in p["channels"])
    for t in STRONG + ("strong",) + EXT + ("ext",):
        if t == "strong": groups["E12 strong (any strong tier)"] = lambda p: has(p, lambda c: c[4:] in STRONG if c.startswith("e12:") else False)
        elif t == "ext": groups["E12 extension (any ext tier)"] = lambda p: has(p, lambda c: c[4:] in EXT if c.startswith("e12:") else False)
        else: groups[f"E12 {t}"] = lambda p, t=t: ("e12:" + t) in p["channels"]
    groups["name-agree"] = lambda p: "name" in p["channels"]
    for l_, nm in (("F0", "fingerprint F0 top-1"), ("F1c", "fingerprint F1c top-1"), ("C", "call-count NN top-1"), ("L", "lesion D NN top-1")): groups[nm] = lambda p, l_=l_: ("top1:" + l_) in p["channels"]
    groups["any method proposal (union)"] = lambda p: True
    def table(sel, strata=True):
        tab = []
        for nm, f in groups.items():
            ps = [p for p in prop if f(p)]
            if not ps: tab.append(dict(name=nm, n_proposed_eligible=0)); continue
            sc = [p for p in ps if p["label"] in ("PASS", "FAIL")]; ys = [1 if p["label"] == "PASS" else 0 for p in sc]
            row = rate_row(nm, sc, ys, B, rng, dict(n_proposed_eligible=len(ps), bound=sum(p["bound"] for p in ps), scorable=len(sc), void=sum(p["label"] == "VOID" for p in ps), unscorable=sum(p["label"] == "UNSCORABLE" for p in ps),
                                                    binding_rate=len(sc) / len(ps)))
            # ITT: unscorable and void counted as FAIL (worst) / as PASS (best); the clusters of the unscorable pairs are their own
            worst = rate_row(nm + " (ITT worst)", ps, [1 if p["label"] == "PASS" else 0 for p in ps], B, rng); best = rate_row(nm + " (ITT best)", ps, [0 if p["label"] == "FAIL" else 1 for p in ps], B, rng)
            row["itt_worst"] = {k: worst.get(k) for k in ("k", "n", "rate", "headline", "wilson")}; row["itt_best"] = {k: best.get(k) for k in ("k", "n", "rate", "headline", "wilson")}
            row["binding_limited"] = bool(worst["headline"] and worst["headline"][0] <= 1e-9)
            if strata:
                sub = {}
                for sn, sf in (("near-identical (>=0.90)", lambda p: p["near_identical"]), ("not near-identical", lambda p: not p["near_identical"]), ("name-agree", lambda p: p["name_agree"]), ("name-disagree", lambda p: not p["name_agree"]),
                               ("observable hosts", lambda p: p["obs"] == "observable"), ("unobservable hosts", lambda p: p["obs"] == "unobservable")):
                    s2 = [p for p in sc if sf(p)]; sub[sn] = rate_row(sn, s2, [1 if p["label"] == "PASS" else 0 for p in s2], B, rng) if s2 else dict(name=sn, n=0)
                row["strata"] = sub
            tab.append(row)
        return tab
    res["channel_table"] = table(None)
    # ---- S2 extras: rank-limited top-3 of the ranking channels, among bound alternates only (labelled)
    top3 = []
    for l_ in ("F0", "F1c", "C", "L"):
        sc = [i for i in its if pb(i) and i["label"] in ("PASS", "FAIL") and ("top3:" + l_) in i["tags"] and i["host"] not in D["dropped"]]
        top3.append(rate_row(f"{l_} top-3 (bound alternates only)", sc, [y_of(i) for i in sc], B, rng))
    res["top3_ranking_bound_only"] = top3
    # ---- strong versus decoy
    def sel(role, extra=lambda i: True): return [i for i in scored(its) if role in i["roles"] and extra(i) and i["host"] not in D["dropped"]]
    strong = [p for p in prop if groups["E12 strong (any strong tier)"](p) and p["label"] in ("PASS", "FAIL")]; strong_prim = [p for p in strong if not p["near_identical"]]
    dec = {k: sel(k) for k in ("decoy_strict", "decoy_wrong", "decoy_within")}; dec_all = dec["decoy_strict"] + dec["decoy_wrong"] + dec["decoy_within"]
    def dd(name, A, Bs):
        if not A or not Bs: return dict(name=name, nA=len(A), nB=len(Bs))
        items = [dict(i, grp="A") for i in A] + [dict(i, grp="B") for i in Bs]; y = np.array([1 if i["label"] == "PASS" else 0 for i in items], float); isA = np.array([i["grp"] == "A" for i in items])
        out = dict(name=name, nA=len(A), nB=len(Bs), rateA=float(y[isA].mean()), rateB=float(y[~isA].mean()), diff=float(y[isA].mean() - y[~isA].mean()), boot={})
        for mode in ("host", "file", "donor", "twoway"):
            W, nc = weights(items, mode, B, rng)
            if nc < 2: out["boot"][mode] = None; continue
            nA = (W * isA).sum(1); nB = (W * ~isA).sum(1); pA = (W * isA * y).sum(1); pB = (W * (~isA) * y).sum(1)
            with np.errstate(invalid="ignore", divide="ignore"): d = np.where((nA > 0) & (nB > 0), pA / nA - pB / nB, np.nan)
            out["boot"][mode] = [float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))]
        out["headline"] = widest(list(out["boot"].values())); out["decoy_cp_upper95_one_sided"] = cp_upper(int(y[~isA].sum()), int((~isA).sum())); out["diff_minus_decoy_upper_bound"] = out["rateA"] - out["decoy_cp_upper95_one_sided"]
        return out
    res["contrast"] = dict(note="descriptive pooled contrast (Amendment 2 v2 item 1), threshold 0.25 is NOT tested here; decoys are interface-compatible and twin-like",
        strong_all_vs_strict_decoy=dd("E12 strong (all) vs strict decoys", strong, dec["decoy_strict"]), strong_primary_vs_strict_decoy=dd("E12 strong, not near-identical, vs strict decoys", strong_prim, dec["decoy_strict"]),
        strong_all_vs_all_decoys=dd("E12 strong (all) vs all decoy kinds", strong, dec_all), strong_primary_vs_all_decoys=dd("E12 strong, not near-identical, vs all decoy kinds", strong_prim, dec_all))
    # ITT for the contrast: strong unscorable as FAIL and as PASS against the observed decoy rate
    sp = [p for p in prop if groups["E12 strong (any strong tier)"](p)]
    res["contrast"]["itt_strong"] = dict(strong_n_proposed_eligible=len(sp), scorable=len(strong), worst_rate=(sum(p["label"] == "PASS" for p in sp) / len(sp) if sp else None), best_rate=(sum(p["label"] != "FAIL" for p in sp) / len(sp) if sp else None),
                                         decoy_strict_rate=(sum(y_of(i) for i in dec["decoy_strict"]) / len(dec["decoy_strict"]) if dec["decoy_strict"] else None))
    kinds = []
    for k, lst in dec.items():
        kp = sum(y_of(i) for i in lst); hosts_any = collections.defaultdict(int)
        for i in lst: hosts_any[i["host"]] += y_of(i)
        r = rate_row(k, lst, [y_of(i) for i in lst], B, rng, dict(upper95_one_sided=cp_upper(kp, len(lst)), hosts_with_decoy=len(hosts_any), hosts_with_any_pass=sum(1 for v in hosts_any.values() if v > 0),
                      host_level_upper95_one_sided=cp_upper(sum(1 for v in hosts_any.values() if v > 0), len(hosts_any)), void=sum(1 for i in its if k in i["roles"] and i["label"] == "VOID"), unscorable_build=sum(1 for i in its if k in i["roles"] and i["label"] == "UNSCORABLE")))
        kinds.append(r)
    kinds.append(rate_row("all decoy kinds", dec_all, [y_of(i) for i in dec_all], B, rng, dict(upper95_one_sided=cp_upper(sum(y_of(i) for i in dec_all), len(dec_all)))))
    res["decoy_kinds"] = kinds
    res["decoy_gate_style_counts"] = dict(strict_decoys=len(dec["decoy_strict"]), hosts=len({i["host"] for i in dec["decoy_strict"]}), files=len({i["file"] for i in dec["decoy_strict"]}), donor_functions=len({i["donor"] for i in dec["decoy_strict"]}),
                                          observed_rate=(sum(y_of(i) for i in dec["decoy_strict"]) / len(dec["decoy_strict"]) if dec["decoy_strict"] else None), note="Amendment 2 v2 gate is 40/20/10/20; reported for orientation only, S1 is exploratory")
    # ---- passing decoys (for the audit) and the audit sensitivity
    pdec = [i for i in dec_all if i["label"] == "PASS"]; res["passing_decoys"] = dict(n=len(pdec), by_kind=dict(collections.Counter(next(r for r in i["roles"] if r.startswith("decoy")) for i in pdec)),
                                                                                   pairs=[dict(id=i["id"], X=i["X"], Y=i["Y"], roles=i["roles"], near_identical=i["near_identical"], token_similarity=i["token_similarity"]) for i in pdec])
    if verdicts:
        eq = {i["id"] for i in pdec if str(i["id"]) in verdicts and verdicts[str(i["id"])].get("verdict") == "equivalent"}
        keep = [i for i in dec["decoy_strict"] if i["id"] not in eq]; keepall = [i for i in dec_all if i["id"] not in eq]
        res["audit_sensitivity"] = dict(reclassified_equivalent=sorted(eq), strict_decoy_rate_raw=res["decoy_gate_style_counts"]["observed_rate"], strict_decoy_rate_reclassified=(sum(y_of(i) for i in keep) / len(keep) if keep else None),
                                        contrast_primary_vs_strict_reclassified=dd("E12 strong, not near-identical, vs strict decoys (audited-equivalent decoys removed)", strong_prim, keep), contrast_all_vs_all_reclassified=dd("strong all vs all decoys, reclassified", strong, keepall))
    # ---- recall (S3)
    rec_hosts = [h for h in plan["recall"]["hosts"] if h not in D["dropped"]]; rec = [i for i in its if "recall" in i["roles"] and i["host"] in rec_hosts]
    rs = [i for i in rec if i["label"] in ("PASS", "FAIL")]; passers = [i for i in rs if i["label"] == "PASS"]
    def found_by(i): return sorted(t for t in i["proposers"])
    def chan_found(i, ch):
        t = i["tags"]
        return {"E12 strong": "e12:strong" in t, "E12 extension": "e12:ext" in t, "name-agree": "name" in t, "F0 top-3": "top3:F0" in t, "F1c top-3": "top3:F1c" in t, "C top-3": "top3:C" in t, "L top-3": "top3:L" in t}[ch]
    chans = ["E12 strong", "E12 extension", "name-agree", "F0 top-3", "F1c top-3", "C top-3", "L top-3"]
    recall_tab = {ch: rate_row(ch, passers, [1 if chan_found(i, ch) else 0 for i in passers], B, rng) for ch in chans} if passers else {}
    anyf = [1 if any(chan_found(i, ch) for ch in chans) else 0 for i in passers]
    unfound = [i for i, f in zip(passers, anyf) if not f]
    bysize = {}
    for s in ("small", "medium", "large"):
        hs = [h for h in rec_hosts if plan["recall"]["stratum"][h] == s]; ss = [i for i in rs if i["host"] in hs]; bysize[s] = rate_row(f"host body size: {s}", ss, [y_of(i) for i in ss], B, rng, dict(hosts=len(hs)))
    byratio = {}
    for nm, lo, hi in (("donor/host body < 0.5", 0, .5), ("0.5 to 2", .5, 2.0000001), ("> 2", 2.0000001, 1e9)):
        ss = [i for i in rs if lo <= i["body_ratio"] < hi]; byratio[nm] = rate_row(nm, ss, [y_of(i) for i in ss], B, rng)
    res["recall"] = dict(hosts=len(rec_hosts), hosts_planned=len(plan["recall"]["hosts"]), hosts_dropped=len(plan["recall"]["hosts"]) - len(rec_hosts), bound_candidates=len(rec), scorable=len(rs), passers=len(passers), unscorable_or_void=len(rec) - len(rs),
                         overall_pass=rate_row("all bound strict-signature donors of the recall hosts", rs, [y_of(i) for i in rs], B, rng), hosts_with_a_passer=len({i["host"] for i in passers}),
                         passers_found_by_channel=recall_tab, passers_found_by_any_channel=rate_row("passers found by at least one channel", passers, anyf, B, rng), passers_found_by_no_channel=len(unfound),
                         unfound_passers=[dict(id=i["id"], X=i["X"], Y=i["Y"], near_identical=i["near_identical"], token_similarity=i["token_similarity"]) for i in unfound], pass_by_host_size=bysize, pass_by_body_ratio=byratio,
                         passers_near_identical=sum(i["near_identical"] for i in passers), note="recall is among bound signature-compatible passers of 20 hosts; channels' top-3 are over each channel's own full ranking")
    # ---- S4 AUCs (prboom-plus is the only donor: SFS rows are IN-SAMPLE for SFS; D, C, F0, F1c, name were not fitted to swap labels)
    pbs = [i for i in scored(its) if pb(i) and i["host"] not in D["dropped"]]
    def dsc(l_): return lambda i: (-i["dist"][l_] if i["dist"].get(l_) is not None else np.nan)
    feats = dict(sfs=lambda i: i["sfs_score"] if i["sfs_score"] is not None else np.nan, minusD=dsc("L"), minusC=dsc("C"), minusF0=dsc("F0"), minusF1c=dsc("F1c"), name_agree=lambda i: 1.0 if i["name_agree"] else 0.0)
    s4 = []
    frames = collections.OrderedDict([("union of picks (selected frame)", pbs), ("recall hosts exhaustive (unselected frame)", [i for i in pbs if "recall" in i["roles"]]), ("excluding near-identical pairs", [i for i in pbs if not i["near_identical"]])])
    for fn, fr in frames.items():
        for nm, f in feats.items():
            lab = "IN-SAMPLE for SFS (frozen score fitted on prboom-plus pairs)" if nm == "sfs" else "not fitted on swap labels"
            s4.append(dict(frame=fn, tier="all", **auc_row(nm, fr, f, B, rng, lab)))
        for tier, tf in (("strong tier", lambda i: "e12:strong" in i["tags"]), ("extension tier", lambda i: "e12:ext" in i["tags"])):
            for nm in ("sfs", "minusD", "minusC"):
                s4.append(dict(frame=fn, tier=tier, **auc_row(nm, [i for i in fr if tf(i)], feats[nm], B, rng, "IN-SAMPLE for SFS" if nm == "sfs" else "within tier")))
    res["s4_auc"] = s4
    fr = frames["union of picks (selected frame)"]
    res["s4_logistic_loho"] = dict(without_D=loho_auc(fr, [feats["name_agree"], feats["minusC"]], B, rng), with_D=loho_auc(fr, [feats["name_agree"], feats["minusC"], feats["minusD"]], B, rng), note="leave-one-host-out ridge logistic, rows with finite C and D")
    # ---- FAIL diagnosis (column-diff protocol): labels are never changed
    fails = [p for p in prop if p["label"] == "FAIL"]; diag = collections.Counter(); kinds_ = collections.Counter(); cols = collections.Counter(); ni_fails = []
    for p in fails:
        kinds_[p["fail_kind"]] += 1
        if p["fail_kind"] == "div": diag[mask_class(p["mask"])] += 1
        for c in decode_mask(p["mask"]): cols[c] += 1
        if p["near_identical"]: ni_fails.append(dict(X=p["X"], Y=p["Y"], fail_kind=p["fail_kind"], columns=decode_mask(p["mask"])))
    allf = [i for i in scored(its) if i["label"] == "FAIL"]; ak = collections.Counter(i["fail_kind"] for i in allf)
    tics = [i["tic"] for i in allf if i["tic"] is not None]
    res["fail_diagnosis"] = dict(method_fails=len(fails), method_fail_kinds=dict(kinds_), method_div_first_divergence_class=dict(diag), method_div_columns_at_first_divergence=dict(cols), near_identical_method_fails=ni_fails,
                                 all_fail_kinds=dict(ak), first_divergence_tic_quantiles=(dict(zip(("min", "q25", "median", "q75", "max"), [float(v) for v in np.percentile(tics, [0, 25, 50, 75, 100])])) if tics else None),
                                 note="registered column-diff protocol: classes by the digest columns that differ at the first divergent tic; no label is changed")
    # ---- by-kind pass counts of every role for the record
    res["pass_by_role"] = {r: dict(collections.Counter(i["label"] for i in its if r in i["roles"])) for r in ("method", "decoy_strict", "decoy_wrong", "decoy_within", "recall")}
    res["method_pairs_scored"] = dict(n=len([i for i in its if "method" in i["roles"]]), hosts=len({i["host"] for i in its if "method" in i["roles"]}))
    return res
def md_rate(r):
    if not r or r.get("n", 0) == 0: return "n/a"
    f = lambda x: "n/a" if x is None else f"{100 * x:.0f}%"
    h = r.get("headline"); return f"{r['k']}/{r['n']} = {f(r['rate'])}" + (f" (Wilson {f(r['wilson'][0])}-{f(r['wilson'][1])}; headline {f(h[0])}-{f(h[1])})" if h else "")
def tables_md(res):
    f = lambda x: "n/a" if x is None else f"{100 * x:.0f}%"; ci = lambda h: "n/a" if not h else f"{100 * h[0]:.0f}-{100 * h[1]:.0f}%"; o = []; c = res["controls"]
    o += ["### Controls and run size", "", f"* Identity swaps: {c['identity']['pass_']} of {c['identity']['attempted']} attempted hosts PASS ({f(c['identity']['pass_rate_attempted'])}; Wilson {ci(c['identity']['wilson'])}); hosts dropped for a failed identity swap: {c['hosts_dropped']}.",
          f"* No-op stub: FAILS on {c['stub']['stub_fail']} of {c['stub']['hosts_with_identity_pass']} identity-passing hosts (observable share {f(c['stub']['observable_share'])}); PASSES (unobservable) on {c['stub']['stub_pass_unobservable']}.",
          f"* Alternates {c['alternates_total']}; demo runs {c['demo_runs']}; summed run seconds {c['cpu_seconds']}; run outcomes {c['outcomes']}; crash or hang alternates (non-stub) {c['crash_hang_alternates_nonstub']}.", f"* Labels by role: {c['labels_by_role']}", ""]
    pf = res["proposal_frame"]; o += ["### Pass rate by channel and tier (scorable bound pairs; ITT = unscorable and void as FAIL / as PASS)", "", f"Proposal frame: {pf['eligible_proposals']} donor-eligible proposed pairs (proposals whose donor is not reached by 5 conformant demos: {pf['ineligible_donor_not_reached']}), bound {pf['bound']}, scorable {pf['scorable']}.", "",
                                                                                                                  "| channel / tier | proposed (eligible) | binding rate | scorable pass | ITT worst | ITT best | binding-limited |", "|---|---|---|---|---|---|---|"]
    for r in res["channel_table"]:
        if r.get("n_proposed_eligible", 0) == 0: o.append(f"| {r['name']} | 0 | | | | | |"); continue
        o.append(f"| {r['name']} | {r['n_proposed_eligible']} | {f(r['binding_rate'])} | {md_rate(r)} | {md_rate(dict(r['itt_worst'], name=''))} | {md_rate(dict(r['itt_best'], name=''))} | {'YES' if r['binding_limited'] else 'no'} |")
    o += ["", "Strata (scorable pairs; k/n, Wilson):", "", "| channel | near-identical | not near-identical | name-agree | name-disagree | observable | unobservable |", "|---|---|---|---|---|---|---|"]
    for r in res["channel_table"]:
        if r.get("strata"): o.append(f"| {r['name']} | " + " | ".join(md_rate(r["strata"][s]).split(" (")[0] + (" (" + ci(r["strata"][s]["wilson"]) + ")" if r["strata"][s].get("n") else "") for s in ("near-identical (>=0.90)", "not near-identical", "name-agree", "name-disagree", "observable hosts", "unobservable hosts")) + " |")
    o += ["", "Ranking channels, top-3 among bound alternates only:", ""] + [f"* {md_rate(r)}" for r in res["top3_ranking_bound_only"]]
    o += ["", "### Strong tier versus decoys (descriptive pooled contrast)", ""]
    for k in ("strong_all_vs_strict_decoy", "strong_primary_vs_strict_decoy", "strong_all_vs_all_decoys", "strong_primary_vs_all_decoys"):
        d = res["contrast"][k]
        o.append(f"* {d['name']}: " + ("n/a" if "diff" not in d else f"strong {f(d['rateA'])} (n={d['nA']}) vs decoy {f(d['rateB'])} (n={d['nB']}); difference {100 * d['diff']:.0f} points, headline interval {100 * d['headline'][0]:.0f} to {100 * d['headline'][1]:.0f} points (host {d['boot']['host']}, file {d['boot']['file']}, two-way {d['boot']['twoway']}); difference minus the decoy one-sided 95% upper bound {100 * d['diff_minus_decoy_upper_bound']:.0f} points") if d.get("headline") else "n/a (a group is empty or too few clusters)")
    it = res["contrast"]["itt_strong"]; o.append(f"* ITT for the strong tier: {it['strong_n_proposed_eligible']} eligible strong proposals, scorable {it['scorable']}; pass rate {f(it['worst_rate'])} (unscorable as FAIL) to {f(it['best_rate'])} (unscorable as PASS) against the strict-decoy rate {f(it['decoy_strict_rate'])}.")
    o += ["", "Decoy pass rate per kind (exact bounds; caveat: decoys are interface-compatible and twin-like):", "", "| kind | pass / n | exact two-sided 95% | one-sided 95% upper | hosts with decoy / with any pass | host-level upper bound | clusters (hosts, files, donors) |", "|---|---|---|---|---|---|---|"]
    for r in res["decoy_kinds"]:
        o.append(f"| {r['name']} | {r['k']}/{r['n']} ({f(r['rate'])}) | {ci(r.get('exact'))} | {f(r.get('upper95_one_sided'))} | {r.get('hosts_with_decoy', '')} / {r.get('hosts_with_any_pass', '')} | {f(r.get('host_level_upper95_one_sided'))} | {r['hosts']}, {r['files']}, {r['donors']} |")
    g = res["decoy_gate_style_counts"]; o += ["", f"Strict decoys: {g['strict_decoys']} on {g['hosts']} hosts, {g['files']} files, {g['donor_functions']} donor functions (Amendment 2 v2 gate numbers 40/20/10/20 shown for orientation only).", f"Passing decoys: {res['passing_decoys']['n']} {res['passing_decoys']['by_kind']}.", ""]
    if "audit_sensitivity" in res:
        a = res["audit_sensitivity"]; o += [f"Audit sensitivity: decoys judged equivalent by the text audit {a['reclassified_equivalent']}; strict-decoy rate raw {f(a['strict_decoy_rate_raw'])}, reclassified {f(a['strict_decoy_rate_reclassified'])}.", ""]
    r = res["recall"]; o += ["### Recall (exhaustive subset)", "", f"* Recall hosts {r['hosts']} of {r['hosts_planned']} planned (dropped {r['hosts_dropped']}); bound strict-signature donors {r['bound_candidates']}, scorable {r['scorable']}, passers {r['passers']} on {r['hosts_with_a_passer']} hosts; near-identical passers {r['passers_near_identical']}.", f"* Overall pass: {md_rate(r['overall_pass'])}.", "* Share of passers each channel puts in its proposals / top 3:"]
    for ch, v in r["passers_found_by_channel"].items(): o.append(f"  * {ch}: {md_rate(v)}")
    o += [f"* Found by at least one channel: {md_rate(r['passers_found_by_any_channel'])}; **found by no channel: {r['passers_found_by_no_channel']}**.", "* Pass rate by host body size: " + "; ".join(md_rate(v) + f" [{k}]" for k, v in r["pass_by_host_size"].items()), "* Pass rate by donor/host body ratio: " + "; ".join(md_rate(v) + f" [{k}]" for k, v in r["pass_by_body_ratio"].items()), ""]
    o += ["### S4 AUCs (higher = separates PASS from FAIL; SFS rows are in-sample)", "", "| frame | tier | score | n (passes) | AUC | host-bootstrap 95% | note |", "|---|---|---|---|---|---|---|"]
    for a in res["s4_auc"]: o.append(f"| {a['frame']} | {a['tier']} | {a['name']} | {a['n']} ({a['passes']}) | {'n/a' if a['auc'] is None else format(a['auc'], '.2f')} | {'' if not a.get('auc_host_boot95') else format(a['auc_host_boot95'][0], '.2f') + '-' + format(a['auc_host_boot95'][1], '.2f')} | {a['note']} |")
    l = res["s4_logistic_loho"]; o += ["", f"Leave-one-host-out logistic AUC: names + call counts {l['without_D']}; with lesion D {l['with_D']}.", ""]
    d = res["fail_diagnosis"]; o += ["### FAIL diagnosis (column-diff protocol; labels unchanged)", "", f"Method-chosen FAILs {d['method_fails']}: kinds {d['method_fail_kinds']}; first-divergence class {d['method_div_first_divergence_class']}; columns at first divergence {d['method_div_columns_at_first_divergence']}.", f"Near-identical method pairs that FAIL (glue-suspect list): {d['near_identical_method_fails']}.", f"All FAIL kinds {d['all_fail_kinds']}; first-divergence tic quantiles {d['first_divergence_tic_quantiles']}.", ""]
    return "\n".join(o)
if __name__ == "__main__":
    args = sys.argv[1:]; B = 10000; verd = None
    if "--boot" in args: B = int(args[args.index("--boot") + 1])
    if "--verdicts" in args: verd = json.load(open(args[args.index("--verdicts") + 1]))
    plan = json.load(open(args[0])); man = json.load(open(args[1])); rows = [json.loads(l) for l in open(args[2]) if l.strip()]
    res = analyse(plan, man, rows, verd, B); json.dump(res, open(args[3] + ".json", "w"), indent=1, default=float); Path(args[3] + "_tables.md").write_text(tables_md(res)); print("analysis written", args[3])
