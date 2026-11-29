"""E20 step (iii): the OUTCOME-FREE COVERAGE CHECK (our code). Amendment 2 v2 step (iii); definitions in results/e20/COVERAGE_CHECK_PLAN.md (frozen before this runs).
GENERATION AND COMPILATION ONLY of mechanical Tier-1 swap alternates (frozen binder demo/harness/e20/build_e20.py, commit bb6c814, NOT edited). No swap is run, no digest is compared.
BLINDING: this script reads the proposal sources and the binder output internally and emits ONLY aggregates (results/e20/COVERAGE_CHECK.json and .md). Raw per-pair rows go to a sealed,
checksummed file that nobody opens. Nothing per host or per pair, and no compiler diagnostic, is printed or written outside the sealed file.
Usage (screen-venv python, PYTHONPATH=/tmp/e20stub unused here): python coverage_check.py <confirmatory_hosts.json> <sealed_dir> <out_prefix>"""
import collections, csv, hashlib, json, os, re, subprocess, sys, traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "difflocalize"))
import difflib, sqlite3
import e20lib as L, build_e20 as B, e20_t2 as T, mutate
REPO = Path(__file__).resolve().parents[3]; CH = Path("/srv/storage_16tb/projects/doom-e7-work/e19-channels")
SUPPRESS = 3; STRONG = ("exact", "twin", "xtwin", "seed"); EXT = ("ext1", "ext2", "ext3"); TOPK_EXCL = 5
def main():
    hosts_doc = json.load(open(sys.argv[1])); sealed = Path(sys.argv[2]); out_prefix = sys.argv[3]; sealed.mkdir(parents=True, exist_ok=True)
    X_list = [h["name"] for h in hosts_doc["hosts"]]; hfile = {h["name"]: h["file"] for h in hosts_doc["hosts"]}
    conf = set(json.load(open(REPO / "results/e20/donor_conformance_prboom_plus.json"))["conformant"])
    scope, act = B.load_scope(); ctx = B.Ctx(scope, act); I = ctx.t2()
    pbman = json.load(open(L.W / "screen/pb_v2/manifest.json"))["functions"]; pbfid = {f["fid"]: f["name"] for f in pbman}; pbscope = {f["name"] for f in pbman}
    pbreach = {}
    for fid, d, n in sqlite3.connect(f"file:{L.W}/screen/pb_phenotypes.sqlite?mode=ro", uri=True).execute("select fid, demo, entries from reach"):
        if n > 0 and d in conf and fid in pbfid: pbreach.setdefault(pbfid[fid], set()).add(d)
    def donor_ok(name):
        if name not in pbscope or len(pbreach.get(name, ())) < 5 or name not in ctx.dfun: return False
        return all(len(pbreach.get(c, ())) >= 1 for c in ctx.dfun[name][1]["callees"] if c in pbscope and c != name)
    hman = {f["name"]: f for f in json.load(open(L.W / "screen/choc_v2/manifest.json"))["functions"]}
    # ---- channel proposals per host: dict (X, Y) -> set(channel labels); top-5 sets for the exclusion rule
    prop = collections.defaultdict(set); excl = set(); chan_hosts = collections.defaultdict(set)
    # E12 pairs (ref = chocolate-doom, port = prboom-plus); a pair counts only if the ref function is the host in its file and the donor is the same-named function of the donor's file
    for r in csv.DictReader(open(REPO / "results/e17/e12_choc_pairs/prboom-plus_choc_e12_pairs.csv")):
        X = r["ref_name"]; Y = r["port_name"]
        if X not in hfile or Path(r["ref_path"]).stem != hfile[X]: continue
        if Y not in ctx.dfun or Path(r["port_path"]).stem != ctx.dfun[Y][0]: continue
        prop[(X, Y)].add("e12:" + r["tier"]); excl.add((X, Y))
    # name-agree key (exact name equality, the E19 N channel)
    for X in X_list:
        if X in pbscope and X in ctx.dfun: prop[(X, X)].add("name"); excl.add((X, X))
    # ranking channels: host-side top-1 (and top-5 for exclusions) from the stored full matrices (lower = closer; NaN = not scorable)
    def ranking(npz, key, rowname):
        z = np.load(CH / npz); M = z[key]; pf = [int(x) for x in z["port_fids"]]; rf = [int(x) for x in z["ref_fids"]]
        pn = [pbfid.get(f) for f in pf]; rn = {hman_fid_name[f]: j for j, f in enumerate(rf) if f in hman_fid_name}
        out = {}
        for X in X_list:
            if X not in rn: continue
            col = M[:, rn[X]]; cand = [(round(float(col[i]), 12), pn[i]) for i in range(len(pn)) if pn[i] and np.isfinite(col[i])]
            cand.sort(); out[X] = [y for _, y in cand[:TOPK_EXCL]]
        return out
    hman_fid_name = {f["fid"]: f["name"] for f in hman.values()}
    for label, npz, key in (("F0", "prboom-plus_matrices.npz", "F0"), ("F1c", "prboom-plus_matrices.npz", "F1c"), ("C", "prboom-plus_matrices.npz", "C"), ("L", "prboom-plus_L.npz", "L")):
        rk = ranking(npz, key, label)
        for X, ys in rk.items():
            chan_hosts[label].add(X)
            for j, Y in enumerate(ys):
                if Y not in ctx.dfun: continue
                excl.add((X, Y))
                if j == 0: prop[(X, Y)].add("top1:" + label)
    # ---- decoy candidates (pass-2 strict rule): strict signature, size 0.5x-2x, name-disagree after prefix stripping, donor-eligible
    decoy_cands = {}
    for X in X_list:
        xs, xf = ctx.hfun[X]; key = L.sig_key(xf)
        c = [n for n in sorted(ctx.dfun) if n != X and L.sig_key(ctx.dfun[n][1]) == key and L.strip_prefix(n) != L.strip_prefix(X) and donor_ok(n) and 0.5 <= ctx.dfun[n][1]["size"] / xf["size"] <= 2]
        decoy_cands[X] = c
    # ---- all pairs to bind-test: channel pairs (donor-eligible only) + decoy candidates
    pairs = {}
    def near_identical(X, Y):
        ta, tb = T.tokens(ctx.hfun[X][1]["text"]), T.tokens(ctx.dfun[Y][1]["text"])
        if ta == tb: return True
        return abs(len(ta) - len(tb)) <= 0.2 * max(len(ta), len(tb)) and difflib.SequenceMatcher(None, ta, tb, autojunk=False).ratio() >= 0.9
    hostfields = set(I["host"].fields)
    for (X, Y), chs in prop.items():
        pairs[(X, Y)] = dict(X=X, Y=Y, channels=sorted(chs), eligible=donor_ok(Y), decoy=False)
    for X, ys in decoy_cands.items():
        for Y in ys:
            p = pairs.setdefault((X, Y), dict(X=X, Y=Y, channels=[], eligible=True, decoy=True)); p["decoy"] = True
    for (X, Y), p in pairs.items():
        p["name_agree"] = L.strip_prefix(X) == L.strip_prefix(Y)
        p["in_exclusion_scope"] = (X, Y) in excl
        p["sig_strict"] = L.sig_key(ctx.hfun[X][1]) == L.sig_key(ctx.dfun[Y][1])
        if p["eligible"]:
            fu = T.field_uses(ctx.dfun[Y][1]["text"]); p["overlap"] = "none" if not fu else ("all" if all(f in hostfields for f in fu) else "some_missing")
            p["near_identical"] = near_identical(X, Y)
    # ---- the binder: Tier 1 generation + compilation only (nothing is run)
    comp, _l = mutate.commands(); SCR = L.E20 / "coverage_scratch"; (SCR / "alt").mkdir(parents=True, exist_ok=True)
    (SCR / "e20_idx.h").write_text("".join(f"#define E20_IDX_{X} {i}\n" for i, X in enumerate(X_list)))
    for p_ in {B.TREE_SHIM[k] for k in B.TREE_SHIM}: (SCR / p_.name).write_text(p_.read_text())
    todo = [k for k, p in pairs.items() if p["eligible"]]
    def one(ik):
        i, k = ik; X, Y = k
        try: r = B.make_alt(ctx, comp, SCR, dict(id=900000 + i, X=X, kind="donor", Y=Y, donor=dict(tree="pb"), tier=1), mutate.BUILD)
        except Exception as e: r = dict(status="UNSCORABLE", reason="generator: " + repr(e)[:200])
        try:
            for f in (SCR / "alt").glob(f"alt_{900000 + i}.*"): f.unlink()
        except OSError: pass
        return k, r["status"], r.get("reason", "")
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, enumerate(todo)))
    def category(reason):
        s = reason or ""
        if re.search(r"no member named|has no member|not a member|dereferencing pointer to incomplete|incomplete type|unknown type name", s): return "missing struct field"
        if re.search(r"undeclared|undefined|implicit declaration", s): return "undeclared identifier"
        if re.search(r"too (many|few) arguments|incompatible|conflicting types|passing argument|makes (integer|pointer)|type mismatch|invalid operands", s): return "arity/type mismatch"
        if re.search(r"^bind: (callee|unbound callee|donor function not found)|unbound callee|not active in host", s): return "missing callee"
        return "other"
    for k, st, reason in res:
        pairs[k]["bound"] = st == "OK"; pairs[k]["fail_cat"] = None if st == "OK" else category(reason); pairs[k]["fail_reason"] = None if st == "OK" else reason[-160:]
    for k, p in pairs.items():
        p.setdefault("bound", False); p.setdefault("fail_cat", None if not p["eligible"] else p.get("fail_cat"))
    # ---- SEALED raw file (never opened by the authors)
    raw = sealed / "coverage_raw_pairs.jsonl"
    with open(raw, "w") as f:
        for (X, Y), p in sorted(pairs.items()): f.write(json.dumps(dict(p, host_file=hfile[X])) + "\n")
    os.chmod(raw, 0o440); sha = hashlib.sha256(raw.read_bytes()).hexdigest(); (sealed / "coverage_raw_pairs.sha256").write_text(sha + "  coverage_raw_pairs.jsonl\n")
    # ---- aggregates
    def cell(host_set, pair_list, with_rate=True):
        """hosts, pairs, eligible, bound; suppressed (None) if fewer than 3 hosts carry the cell"""
        if len(host_set) < SUPPRESS: return None
        el = [p for p in pair_list if p["eligible"]]; bd = [p for p in el if p["bound"]]
        prim = [p for p in bd if not p.get("near_identical")]
        return dict(hosts_proposed=len(host_set), pairs_proposed=len(pair_list), pairs_donor_eligible=len(el), hosts_with_eligible=len({p["X"] for p in el}), pairs_bound_T1=len(bd), hosts_with_bound_T1=len({p["X"] for p in bd}),
                    bind_rate_of_eligible=(round(len(bd) / len(el), 4) if el else None), pairs_bound_not_near_identical=len(prim), hosts_with_bound_not_near_identical=len({p["X"] for p in prim}))
    def strata(plist):
        d = {}
        for nm, f in (("name_agree", lambda p: p["name_agree"]), ("name_disagree", lambda p: not p["name_agree"]), ("fields_none", lambda p: p.get("overlap") == "none"), ("fields_all_in_host", lambda p: p.get("overlap") == "all"), ("fields_some_missing", lambda p: p.get("overlap") == "some_missing")):
            sub = [p for p in plist if f(p)]; el = [p for p in sub if p["eligible"]]
            hs = {p["X"] for p in el}
            d[nm] = None if len(hs) < SUPPRESS else dict(hosts_eligible=len(hs), pairs_eligible=len(el), pairs_bound=sum(p["bound"] for p in el), bind_rate=round(sum(p["bound"] for p in el) / len(el), 4))
        return d
    chan_def = collections.OrderedDict()
    for t in STRONG: chan_def["E12 " + t] = lambda p, t=t: ("e12:" + t) in p["channels"]
    chan_def["E12 strong (any strong tier)"] = lambda p: any(("e12:" + t) in p["channels"] for t in STRONG)
    for t in EXT: chan_def["E12 " + t] = lambda p, t=t: ("e12:" + t) in p["channels"]
    chan_def["E12 extension (any ext tier)"] = lambda p: any(("e12:" + t) in p["channels"] for t in EXT)
    chan_def["name-agree (exact name)"] = lambda p: "name" in p["channels"]
    for l_ in ("F0", "F1c", "C", "L"): chan_def[{"F0": "fingerprint F0 top-1", "F1c": "fingerprint F1c top-1", "C": "call-count nearest neighbour (top-1)", "L": "lesion D nearest neighbour (top-1)"}[l_]] = lambda p, l_=l_: ("top1:" + l_) in p["channels"]
    rows = {}
    for nm, f in chan_def.items():
        pl = [p for p in pairs.values() if f(p)]; hs = {p["X"] for p in pl}; c = cell(hs, pl)
        rows[nm] = None if c is None else dict(c, strata=strata(pl))
    # hosts with a channel available at all (matrix coverage), reported as host counts
    chan_avail = {l_: len(chan_hosts[l_]) for l_ in ("F0", "F1c", "C", "L")}
    # decoys: unadjusted (pass-2 rules) and exclusion-adjusted (pair-scoped, any channel proposal excluded; in memory only)
    def decoy_view(adjust):
        dp = [p for p in pairs.values() if p["decoy"] and not (adjust and (p["X"], p["Y"]) in excl)]
        el = [p for p in dp if p["eligible"]]; bd = [p for p in el if p["bound"]]
        per_el = collections.Counter(p["X"] for p in el); per_bd = collections.Counter(p["X"] for p in bd)
        def hist(per):
            bins = collections.Counter()
            for X in X_list:
                n = per.get(X, 0); bins["0" if n == 0 else "1-2" if n <= 2 else "3-5" if n <= 5 else "6-10" if n <= 10 else "11+"] += 1
            return {k: (v if v >= SUPPRESS else None) for k, v in sorted(bins.items())}
        return dict(candidates_pre_binding=len(el), hosts_with_candidate=len(per_el), candidates_bound_T1=len(bd), hosts_with_bound=len(per_bd), bind_rate=(round(len(bd) / len(el), 4) if el else None),
                    files_with_bound=len({hfile[p["X"]] for p in bd}), distinct_donor_functions_bound=len({p["Y"] for p in bd}), distinct_donor_functions_pre_binding=len({p["Y"] for p in el}),
                    per_host_candidates_hist=hist(per_el), per_host_bound_hist=hist(per_bd), strata=strata(el if False else dp)), bd
    dec_un, bd_un = decoy_view(False); dec_adj, bd_adj = decoy_view(True)
    # ---- gate arithmetic: caps 2 per host, 2 per donor function; ILP (scipy HiGHS) over bound decoy candidates
    from scipy.optimize import milp, LinearConstraint, Bounds
    from scipy.sparse import lil_matrix
    def gate(bd):
        edges = sorted((p["X"], p["Y"]) for p in bd)
        if not edges: return dict(max_decoys_under_caps=0, gate_40_20_10_20_achievable=False)
        hs = sorted({e[0] for e in edges}); ds = sorted({e[1] for e in edges}); fs = sorted({hfile[h] for h in hs}); ne, nh, nd, nf = len(edges), len(hs), len(ds), len(fs)
        n = ne + nh + nd + nf; hi = {h: i for i, h in enumerate(hs)}; di = {d: i for i, d in enumerate(ds)}; fi = {f: i for i, f in enumerate(fs)}
        rows_, lo, up = [], [], []
        A = lil_matrix((2 * nh + 2 * nd + nf + 4, n)); r = 0
        for h in hs:    # sum_e x <= 2 ; u_h <= sum_e x
            for j, e in enumerate(edges):
                if e[0] == h: A[r, j] = 1; A[r + 1, j] = -1
            A[r + 1, ne + hi[h]] = 1; lo += [-np.inf, -np.inf]; up += [2, 0]; r += 2
        for d in ds:
            for j, e in enumerate(edges):
                if e[1] == d: A[r, j] = 1; A[r + 1, j] = -1
            A[r + 1, ne + nh + di[d]] = 1; lo += [-np.inf, -np.inf]; up += [2, 0]; r += 2
        for f in fs:    # w_f <= sum_{h in f} u_h
            A[r, ne + nh + nd + fi[f]] = 1
            for h in hs:
                if hfile[h] == f: A[r, ne + hi[h]] = -1
            lo += [-np.inf]; up += [0]; r += 1
        for off, cnt, k in ((0, ne, 40), (ne, nh, 20), (ne + nh, nd, 20), (ne + nh + nd, nf, 10)):
            for j in range(cnt): A[r, off + j] = 1
            lo += [k]; up += [np.inf]; r += 1
        cons = [LinearConstraint(A[: r - 4].tocsr(), lo[: r - 4], up[: r - 4])]
        c = np.zeros(n); c[:ne] = -1
        m1 = milp(c, constraints=cons, integrality=np.ones(n), bounds=Bounds(0, 1)); mx = int(round(-m1.fun)) if m1.status == 0 else None
        m2 = milp(np.zeros(n), constraints=[LinearConstraint(A.tocsr(), lo, up)], integrality=np.ones(n), bounds=Bounds(0, 1))
        # maximum distinct hosts / donors / files obtainable at all (caps respected)
        def maxcover(off, cnt):
            c2 = np.zeros(n); c2[off: off + cnt] = -1; m = milp(c2, constraints=cons, integrality=np.ones(n), bounds=Bounds(0, 1)); return int(round(-m.fun)) if m.status == 0 else None
        return dict(max_decoys_under_caps=mx, max_hosts_covered=maxcover(ne, nh), max_distinct_donors_usable=maxcover(ne + nh, nd), max_files_covered=maxcover(ne + nh + nd, nf),
                    gate_40_20_10_20_achievable=(m2.status == 0), bound_candidate_edges=ne)
    gate_un, gate_adj = gate(bd_un), gate(bd_adj)
    # ---- joint counts (a): hosts with a scorable Tier-1 strong-tier swap (bound)
    strong = [p for p in pairs.values() if any(("e12:" + t) in p["channels"] for t in STRONG)]
    sb = [p for p in strong if p["eligible"] and p["bound"]]; sbp = [p for p in sb if not p.get("near_identical")]
    def hf(pl): return dict(hosts=len({p["X"] for p in pl}), files=len({hfile[p["X"]] for p in pl}), pairs=len(pl))
    # top-1 strong partner per host (highest tier priority exact > twin > xtwin > seed; ties by name): bound?
    prio = {t: i for i, t in enumerate(STRONG)}; top1 = {}
    for p in strong:
        k = min(prio[t[4:]] for t in p["channels"] if t.startswith("e12:") and t[4:] in prio); cur = top1.get(p["X"])
        if cur is None or (k, p["Y"]) < (cur[0], cur[1]["Y"]): top1[p["X"]] = (k, p)
    t1b = [v[1] for v in top1.values() if v[1]["eligible"] and v[1]["bound"] and not v[1].get("near_identical")]
    joint = dict(a_scorable_strong_swap=dict(any_bound_strong_pair_all=hf(sb), any_bound_strong_pair_primary_stratum_not_near_identical=hf(sbp), top1_strong_partner_bound_primary=hf(t1b),
                    primary_name_disagree=hf([p for p in sbp if not p["name_agree"]]), primary_name_agree=hf([p for p in sbp if p["name_agree"]]),
                    hosts_with_any_strong_pair=len({p["X"] for p in strong}), strong_pairs=len(strong), strong_pairs_donor_eligible=sum(p["eligible"] for p in strong)),
                 b_bound_decoy_candidates=dict(unadjusted=dict(hosts=dec_un["hosts_with_bound"], files=dec_un["files_with_bound"], distinct_donors=dec_un["distinct_donor_functions_bound"]),
                    exclusion_adjusted=dict(hosts=dec_adj["hosts_with_bound"], files=dec_adj["files_with_bound"], distinct_donors=dec_adj["distinct_donor_functions_bound"])),
                 c_gate_arithmetic=dict(caps="2 decoys per host, 2 uses per donor function", unadjusted=gate_un, exclusion_adjusted=gate_adj))
    def rule(dec, a):
        s_ok = a["hosts"] >= 30 and a["files"] >= 10; d_ok = dec["hosts_with_bound"] >= 20 and dec["files_with_bound"] >= 10 and dec["distinct_donor_functions_bound"] >= 20
        return dict(strong_condition_met=s_ok, decoy_condition_met=d_ok, S1_feasible=s_ok and d_ok)
    a_prim = joint["a_scorable_strong_swap"]["any_bound_strong_pair_primary_stratum_not_near_identical"]
    decision = dict(rule="S1 feasible iff hosts with scorable strong swap >= 30 in >= 10 files AND hosts with >= 1 bound decoy candidate >= 20 in >= 10 files with >= 20 distinct donor functions; else S1 exploratory and the decoy-first stage is not run",
                    primary_decision_basis="strong: any bound Tier-1 strong-tier pair in the primary stratum (token similarity < 0.90); decoys: exclusion-adjusted counts", on_exclusion_adjusted=rule(dec_adj, a_prim), on_unadjusted=rule(dec_un, a_prim))
    decision["S1_feasible"] = decision["on_exclusion_adjusted"]["S1_feasible"]
    fails = collections.Counter(); fails_dec = collections.Counter(); fails_chan = collections.Counter()
    for p in pairs.values():
        if p["eligible"] and not p["bound"]: fails[p["fail_cat"]] += 1; (fails_dec if p["decoy"] else fails_chan)[p["fail_cat"]] += 1
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    summary = dict(script="demo/harness/e20/coverage_check.py", repo_head_at_run=commit, binder_frozen_commit="bb6c814", confirmatory_hosts=len(X_list), hosts_files=len(set(hfile.values())),
                   channel_host_availability=chan_avail, tiers_and_channels=rows, decoy_candidates=dict(unadjusted=dec_un, exclusion_adjusted=dec_adj), joint=joint, decision=decision,
                   binder_failures_by_category=dict(all=dict(fails), channel_pairs=dict(fails_chan), decoy_candidates=dict(fails_dec)), pairs_bind_tested=len(todo), pairs_not_donor_eligible_not_tested=sum(1 for p in pairs.values() if not p["eligible"]),
                   sealed_file="/srv/storage_16tb/projects/doom-e7-work/e20/coverage_sealed/coverage_raw_pairs.jsonl", sealed_sha256=sha, suppression="cells with fewer than 3 hosts are null")
    json.dump(summary, open(out_prefix + ".json", "w"), indent=1)
    def fmt(v): return "n/a" if v is None else str(v)
    md = ["# E20 coverage check (step iii): aggregate counts only", "", f"Generated by `demo/harness/e20/coverage_check.py` (run once). Binder: frozen commit bb6c814, Tier 1, generation and compilation only; **no swap run, no digest compared, no outcome exists**. Cells with fewer than 3 hosts are suppressed (n/a). No per-host, per-pair or per-file lists.", "",
          f"Confirmatory hosts: {len(X_list)} in {summary['hosts_files']} source files. Sealed raw file sha256: `{sha}`. Pairs bind-tested: {len(todo)}; proposed pairs whose donor is not donor-eligible (not tested): {summary['pairs_not_donor_eligible_not_tested']}.", "",
          "## Decision", "", f"**S1 feasible by the rule: {decision['S1_feasible']}** (basis: exclusion-adjusted decoy counts and primary-stratum strong swaps; unadjusted shown below).", "", "```", json.dumps(decision, indent=1), "```", "",
          "## Tiers and channels (Tier-1 bind rate of donor-eligible pairs)", "", "| tier / channel | hosts proposed | pairs | donor-eligible pairs | bound T1 | hosts with bound | bind rate | bound, not near-identical (pairs / hosts) |", "|---|---|---|---|---|---|---|---|"]
    for nm, r in rows.items():
        md.append(f"| {nm} | " + (" | ".join(["n/a"] * 7) if r is None else f"{r['hosts_proposed']} | {r['pairs_proposed']} | {r['pairs_donor_eligible']} | {r['pairs_bound_T1']} | {r['hosts_with_bound_T1']} | {fmt(r['bind_rate_of_eligible'])} | {r['pairs_bound_not_near_identical']} / {r['hosts_with_bound_not_near_identical']} |"))
    md += ["", "Hosts with the ranking channel available at all (host in the stored matrix with a scorable column): " + json.dumps(chan_avail), "", "## Bind rates by name-agree status and host-struct-field overlap (eligible pairs; hosts / pairs / bound / rate)", "", "| tier / channel | name-agree | name-disagree | fields none | fields all in host | fields some missing |", "|---|---|---|---|---|---|"]
    def sc(s): return "n/a" if s is None else f"{s['hosts_eligible']}h {s['pairs_eligible']}p {s['pairs_bound']}b {s['bind_rate']}"
    for nm, r in rows.items():
        if r: md.append(f"| {nm} | " + " | ".join(sc(r["strata"][k]) for k in ("name_agree", "name_disagree", "fields_none", "fields_all_in_host", "fields_some_missing")) + " |")
    for lab, d in (("unadjusted (pass-2 rules)", dec_un), ("exclusion-adjusted (pair-scoped, any channel proposal removed)", dec_adj)):
        md += ["", f"## Decoy candidates, {lab}", "", "```", json.dumps({k: v for k, v in d.items() if k != "strata"}, indent=1), "```", "", "Strata of eligible decoy pairs: " + json.dumps({k: sc(v) for k, v in d["strata"].items()})]
    md += ["", "## Joint counts and gate arithmetic", "", "```", json.dumps(joint, indent=1), "```", "", "## Binder failures by category (donor-eligible pairs that did not bind in Tier 1)", "", "```", json.dumps(summary["binder_failures_by_category"], indent=1), "```", ""]
    open(out_prefix + ".md", "w").write("\n".join(md)); print("coverage check written; sealed sha256", sha)
if __name__ == "__main__":
    try: main()
    except BaseException:
        Path("/srv/storage_16tb/projects/doom-e7-work/e20/coverage_crash_traceback.txt").write_text(traceback.format_exc()); print("CRASH (traceback in e20/coverage_crash_traceback.txt)"); sys.exit(1)
