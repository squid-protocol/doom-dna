"""E20 DONOR COVERAGE CHECK (our code; outcome-free). Plan and exact definitions: results/e20/DONOR_COVERAGE_PLAN.md (frozen before Stage B runs).
Which additional donor engines would add bindable NON-COPY (non-near-identical) host-donor pairs on the 118 confirmatory hosts (the S1 power problem).
GENERATION AND COMPILATION ONLY, through the FROZEN binder (build_e20.py, commit bb6c814, NOT edited; new donor trees and shims are registered at run time, no rule is changed). No swap is run, no digest is compared, no swap outcome is read.
BLINDING: only aggregates are printed or written to results/; raw per-pair rows go to sealed, checksummed files (mode 440) that are not opened by the authors.
Usage (screen-venv python, -I):  python donor_coverage.py A <out_dir>                      Stage A (shim-free) for all donors
                                  python donor_coverage.py B <out_dir> <donor,donor>        Stage B (binding) for the two chosen donors
                                  python donor_coverage.py report <out_dir>                 pooled projection and the final aggregates (results/e20/DONOR_COVERAGE.{md,json})"""
import collections, csv, difflib, hashlib, itertools, json, os, re, subprocess, sys, traceback
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "difflocalize"))
import e20lib as L, build_e20 as B, e20_t2 as T, mutate
REPO = Path(__file__).resolve().parents[3]; H = Path(__file__).resolve().parent; W = L.W
SEAL = Path("/srv/storage_16tb/projects/doom-e7-work/e20/donor_coverage_sealed")
SUPPRESS = 3; STRONG = ("exact", "twin", "xtwin", "seed"); EXT = ("ext1", "ext2", "ext3"); PRIMARY = ("woof", "dsda-doom", "nugget-doom", "crispy-doom", "doomretro"); CONTROLS = ("doomgeneric", "doom-ascii")
# donor -> (tree key, source root of its 16 simulation files, shim header or None)
DONORS = {"woof": ("wf", W / "build/woof/src/src", "e20_shim_wf.h"), "dsda-doom": ("ds", W / "build/dsda-doom/src/prboom2/src", "e20_shim_ds.h"), "nugget-doom": ("ng", W / "build/nugget-doom/src/src", "e20_shim_ng.h"),
          "crispy-doom": ("cr", W / "build/crispy-doom/src/src/doom", "e20_shim_cr.h"), "doomretro": ("dr", Path("/srv/storage_16tb/projects/doom-e7-work/repos/doomretro/src"), "e20_shim_dr.h"),
          "doomgeneric": ("dg", W / "build/doomgeneric", "e20_shim_dg.h"), "doom-ascii": ("da", W / "build/doom-ascii/src/src", None)}
NAME_PART = re.compile(r"callee .* not active in host|unbound callee|donor function not found|helper depth|more than 5 helpers")
G = {}   # per-process globals (fork-inherited by the similarity pool)
def sim_pair(xy):
    """token similarity of host X and donor Y (as identical_functions.py / the prboom-plus check): 1.0 if token-identical; SequenceMatcher ratio if token lengths are within 20%; else 0.0 (clearly different)"""
    X, Y, tree = xy; ta, tb = T.tokens(G["ctx"].hfun[X][1]["text"]), T.tokens(G["ctx"].dfun_by[tree][Y][1]["text"])
    if ta == tb: return 1.0
    if abs(len(ta) - len(tb)) > 0.2 * max(len(ta), len(tb)): return 0.0
    return round(difflib.SequenceMatcher(None, ta, tb, autojunk=False).ratio(), 4)
def setup(shim_for=()):
    scope, act = B.load_scope(); ctx = B.Ctx(scope, act); I = ctx.t2()
    for d, (tree, root, shim) in DONORS.items():
        if tree not in ("cr", "dg"):
            B.TREE_ROOT[tree] = root; ctx.donors_by[tree] = {s: B.HostFile(s, root) for s in L.FILES if (root / f"{s}.c").exists()}; ctx.dfun_by[tree] = {}
            for s, df in ctx.donors_by[tree].items():
                for f in df.funcs: ctx.dfun_by[tree].setdefault(f["name"], (s, f))
        if d in shim_for and shim:   # Stage B: the donor-level shim header (a NEW file, written once per donor)
            B.TREE_SHIM[tree] = H / shim; ctx.shim_by[tree] = [l for l in (H / shim).read_text().splitlines() if l.startswith("#define") or l.startswith("extern")]
        else:                         # Stage A is shim-free
            B.TREE_SHIM[tree] = H / "e20_shim_pb.h"; ctx.shim_by[tree] = []
    G["ctx"] = ctx; return ctx, I
def eligibility(ctx, X, Y, tree, i):
    """donor-eligible (pre-binding) = every callee is mappable by the frozen binding rule's NAME part (host function active in the host, prefix-stripped host function, verbatim donor helper within the depth/count limits, libc symbol, macro); no compile.
    Returns (eligible, reason-or-None). Failures of later binding steps (ambiguous host state, glue > 60, compile) do not make a pair ineligible here."""
    try: B.gen_alt(ctx, dict(id=i, X=X, kind="donor", Y=Y, donor=dict(tree=tree), tier=1)); return True, None
    except B.Unscorable as e:
        s = str(e); return (not NAME_PART.search(s)), s
    except Exception: return True, "generator-exception"
def reason_cat(s):
    if s is None: return None
    if "not active in host" in s: return "callee inactive in host"
    if s.startswith("unbound callee"): return "unbound callee (no host, library, helper or macro match)"
    if "helper depth" in s or "more than 5 helpers" in s: return "helper limits"
    if "donor function not found" in s: return "donor function not found"
    return "later-step failure (counted eligible)"
def stage_a_donor(ctx, I, donor, hosts, fp):
    tree, root, _ = DONORS[donor]; hfile = {h["name"]: h["file"] for h in hosts}; X_list = [h["name"] for h in hosts]; dfun = ctx.dfun_by[tree]; hostfields = set(I["host"].fields)
    prop = collections.defaultdict(set); excl = set()
    with open(SEAL / f"{donor}_choc_e12_pairs.csv") as f:
        for r in csv.DictReader(f):
            X = r["ref_name"]; Y = r["port_name"]
            if X not in hfile or Path(r["ref_path"]).stem != hfile[X] or not r["ref_path"].endswith(".c"): continue
            if Y not in dfun or Path(r["port_path"]).stem != dfun[Y][0] or not r["port_path"].endswith(".c"): continue
            prop[(X, Y)].add("e12:" + r["tier"]); excl.add((X, Y))
    for X in X_list:
        if X in dfun: prop[(X, X)].add("name"); excl.add((X, X))
        for Y in dfun:
            if Y != X and L.strip_prefix(Y) == L.strip_prefix(X): prop[(X, Y)].add("namestrip")
    for lab in ("F0", "F1c"):
        for X, v in (fp[donor][lab] or {}).items():
            if v and v[0] in dfun and dfun[v[0]][0] == v[1]: prop[(X, v[0])].add("top1:" + lab); excl.add((X, v[0]))
    decoy = {}
    for X in X_list:
        xf = ctx.hfun[X][1]; key = L.sig_key(xf)
        decoy[X] = [n for n in sorted(dfun) if n != X and L.sig_key(dfun[n][1]) == key and L.strip_prefix(n) != L.strip_prefix(X) and 0.5 <= dfun[n][1]["size"] / xf["size"] <= 2]
    pairs = {}
    for (X, Y), chs in prop.items(): pairs[(X, Y)] = dict(X=X, Y=Y, channels=sorted(chs), decoy=False)
    for X, ys in decoy.items():
        for Y in ys: pairs.setdefault((X, Y), dict(X=X, Y=Y, channels=[], decoy=False))["decoy"] = True
    i = 0
    for (X, Y), p in pairs.items():
        i += 1; xf = ctx.hfun[X][1]; yf = dfun[Y][1]
        p["host_file"] = hfile[X]; p["donor_file"] = dfun[Y][0]; p["name_agree_strip"] = L.strip_prefix(X) == L.strip_prefix(Y); p["in_exclusion_scope"] = (X, Y) in excl
        p["sig_strict"] = L.sig_key(xf) == L.sig_key(yf); p["arity_equal"] = len(xf["params"]) == len(yf["params"])
        p["eligible"], reason = eligibility(ctx, X, Y, tree, 700000 + i); p["elig_reason"] = reason_cat(reason)
        fu = T.field_uses(yf["text"]); p["overlap"] = "none" if not fu else ("all" if all(f in hostfields for f in fu) else "some_missing")
    need = [(p["X"], p["Y"], tree) for p in pairs.values() if p["channels"]]
    with Pool(6) as pool: sims = pool.map(sim_pair, need, chunksize=8)
    simd = {(x, y): s for (x, y, _), s in zip(need, sims)}
    for (X, Y), p in pairs.items():
        p["sim"] = simd.get((X, Y)); p["near"] = (p["sim"] is not None and p["sim"] >= 0.9)
    return pairs, len(dfun)
def write_sealed(path, rows):
    path = Path(path)
    if path.exists(): os.chmod(path, 0o640)
    with open(path, "w") as f:
        for r in rows: f.write(json.dumps(r, sort_keys=True) + "\n")
    os.chmod(path, 0o440); sha = hashlib.sha256(path.read_bytes()).hexdigest(); path.with_suffix(".sha256").write_text(sha + "  " + path.name + "\n"); return sha
def cell_ok(hs): return len(hs) >= SUPPRESS
CHAN = collections.OrderedDict()
for _t in STRONG: CHAN["E12 " + _t] = (lambda p, t=_t: ("e12:" + t) in p["channels"])
CHAN["E12 strong (any strong tier)"] = lambda p: any(("e12:" + t) in p["channels"] for t in STRONG)
for _t in EXT: CHAN["E12 " + _t] = (lambda p, t=_t: ("e12:" + t) in p["channels"])
CHAN["E12 extension (any ext tier)"] = lambda p: any(("e12:" + t) in p["channels"] for t in EXT)
CHAN["name-agree (exact name)"] = lambda p: "name" in p["channels"]
CHAN["name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_)"] = lambda p: "namestrip" in p["channels"] or "name" in p["channels"]
CHAN["fingerprint F0 top-1"] = lambda p: "top1:F0" in p["channels"]
CHAN["fingerprint F1c top-1"] = lambda p: "top1:F1c" in p["channels"]
def is_sn(p): return any(("e12:" + t) in p["channels"] for t in STRONG) or "name" in p["channels"]     # strong tier or exact-name agree (the headline stratum's channels)
def hf(pl): return dict(hosts=len({p["X"] for p in pl}), files=len({p["host_file"] for p in pl}), pairs=len(pl))
def sup(d): return d if d["hosts"] >= SUPPRESS else dict(hosts=None, files=None, pairs=None)
def agg_stage_a(pairs, n_donor_funcs, n_hosts):
    rows = {}
    for nm, f in CHAN.items():
        pl = [p for p in pairs.values() if f(p)]; hs = {p["X"] for p in pl}
        if not cell_ok(hs): rows[nm] = None; continue
        nn = [p for p in pl if not p["near"]]; el = [p for p in pl if p["eligible"]]; eln = [p for p in el if not p["near"]]
        rows[nm] = dict(hosts_proposed=len(hs), pairs=len(pl), pairs_near_identical=len(pl) - len(nn), pairs_not_near_identical=len(nn), hosts_with_not_near_identical=len({p["X"] for p in nn}),
                        near_identical_share=round((len(pl) - len(nn)) / len(pl), 3), strict_signature_pairs=sum(p["sig_strict"] for p in pl), arity_equal_pairs=sum(p["arity_equal"] for p in pl),
                        pairs_donor_eligible=len(el), pairs_donor_eligible_not_near=len(eln), hosts_donor_eligible_not_near=len({p["X"] for p in eln}), files_donor_eligible_not_near=len({p["host_file"] for p in eln}))
    def stratum(pl):
        a = [p for p in pl if p["eligible"] and not p["near"]]; return sup(hf(a))
    head = dict(strong_or_name_not_near_donor_eligible=stratum([p for p in pairs.values() if is_sn(p)]), strong_not_near_donor_eligible=stratum([p for p in pairs.values() if any(("e12:" + t) in p["channels"] for t in STRONG)]),
                name_agree_exact_not_near_donor_eligible=stratum([p for p in pairs.values() if "name" in p["channels"]]),
                strong_or_name_or_namestrip_not_near_donor_eligible=stratum([p for p in pairs.values() if is_sn(p) or "namestrip" in p["channels"]]),
                any_channel_not_near_donor_eligible=stratum([p for p in pairs.values() if p["channels"]]))
    # similarity cut alternatives (post-hoc, labelled) among donor-eligible strong-or-name pairs
    alt = {}
    for thr in (0.99, 0.95, 0.90):
        alt[f"sim<{thr}"] = sup(hf([p for p in pairs.values() if is_sn(p) and p["eligible"] and p["sim"] is not None and p["sim"] < thr]))
    alt["any strong pair, donor-eligible"] = sup(hf([p for p in pairs.values() if any(("e12:" + t) in p["channels"] for t in STRONG) and p["eligible"]]))
    reasons = collections.Counter(p["elig_reason"] for p in pairs.values() if p["channels"] and not p["eligible"])
    reasons_all = collections.Counter(p["elig_reason"] for p in pairs.values() if not p["eligible"])
    def decoy(adj):
        dp = [p for p in pairs.values() if p["decoy"] and p["eligible"] and not (adj and p["in_exclusion_scope"])]
        return dict(candidates_pre_binding=len(dp), hosts=len({p["X"] for p in dp}), files=len({p["host_file"] for p in dp}), distinct_donor_functions=len({p["Y"] for p in dp}))
    return dict(donor_functions_in_16_files=n_donor_funcs, confirmatory_hosts=n_hosts, channels=rows, headline=head, post_hoc_similarity_alternatives=alt, donor_ineligibility_reasons_channel_pairs=dict(reasons),
                donor_ineligibility_reasons_all_pairs=dict(reasons_all), decoy_candidates_pre_binding=dict(unadjusted=decoy(False), exclusion_adjusted_proposal_pairs_only=decoy(True)))
def stage_a(out):
    hosts = json.load(open(REPO / "results/e20/confirmatory_hosts.json"))["hosts"]; fp = json.load(open(SEAL / "fingerprint_top1.json")); ctx, I = setup(); res = {}; shas = {}
    for d in PRIMARY + CONTROLS:
        pairs, nf = stage_a_donor(ctx, I, d, hosts, fp); shas[d] = write_sealed(SEAL / f"stageA_pairs_{d}.jsonl", [dict(p) for p in pairs.values()])
        res[d] = agg_stage_a(pairs, nf, len(hosts)); h = res[d]["headline"]["strong_or_name_not_near_donor_eligible"]; print(d, "stage A done; strong-or-name not-near eligible hosts/files:", h["hosts"], h["files"], flush=True)
    sel = sorted(PRIMARY, key=lambda d: (-(res[d]["headline"]["strong_or_name_not_near_donor_eligible"]["hosts"] or 0), PRIMARY.index(d)))[:2]
    json.dump(dict(stageA=res, sealed_sha256=shas, stage_b_donors=sel), open(Path(out) / "stageA.json", "w"), indent=1); print("stage B donors:", sel)
def category(reason):
    s = reason or ""
    if re.search(r"no member named|has no member|not a member|dereferencing pointer to incomplete|incomplete type|unknown type name", s): return "missing struct field"
    if re.search(r"undeclared|undefined|implicit declaration", s): return "undeclared identifier"
    if re.search(r"too (many|few) arguments|incompatible|conflicting types|passing argument|makes (integer|pointer)|type mismatch|invalid operands", s): return "arity/type mismatch"
    if re.search(r"^bind: (callee|unbound callee|donor function not found)|unbound callee|not active in host", s): return "missing callee"
    return "other"
def stage_b(out, donors):
    hosts = json.load(open(REPO / "results/e20/confirmatory_hosts.json"))["hosts"]; X_list = [h["name"] for h in hosts]; ctx, I = setup(shim_for=donors); comp, _l = mutate.commands(); res = {}
    for d in donors:
        tree, root, shim = DONORS[d]
        assert (H / shim).exists(), "shim header missing: " + shim
        rows = [json.loads(l) for l in open(SEAL / f"stageA_pairs_{d}.jsonl")]
        SCR = L.E20 / f"donor_coverage_scratch_{tree}"; (SCR / "alt").mkdir(parents=True, exist_ok=True); (SCR / "e20_idx.h").write_text("".join(f"#define E20_IDX_{X} {i}\n" for i, X in enumerate(X_list)))
        for p_ in {B.TREE_SHIM[k] for k in B.TREE_SHIM}: (SCR / p_.name).write_text(p_.read_text())
        todo = [r for r in rows if r["eligible"]]
        def one(ir):
            i, r = ir
            try: a = B.make_alt(ctx, comp, SCR, dict(id=950000 + i, X=r["X"], kind="donor", Y=r["Y"], donor=dict(tree=tree), tier=1), mutate.BUILD)
            except Exception as e: a = dict(status="UNSCORABLE", reason="generator: " + repr(e)[:200])
            try:
                for f in (SCR / "alt").glob(f"alt_{950000 + i}.*"): f.unlink()
            except OSError: pass
            return a["status"], a.get("reason", "")
        with ThreadPoolExecutor(6) as ex: out_ = list(ex.map(one, enumerate(todo)))
        for r, (st, reason) in zip(todo, out_): r["bound"] = st == "OK"; r["fail_cat"] = None if st == "OK" else category(reason); r["fail_reason"] = None if st == "OK" else reason[-160:]
        for r in rows: r.setdefault("bound", False); r.setdefault("fail_cat", None); r.setdefault("fail_reason", None)
        sha = write_sealed(SEAL / f"stageB_pairs_{d}.jsonl", rows); res[d] = dict(sealed_sha256=sha, pairs_bind_tested=len(todo), shim=shim, shim_lines=sum(1 for l in (H / shim).read_text().splitlines() if l.strip()))
        print(d, "stage B done", len(todo), "bind-tested,", sum(r["bound"] for r in rows), "bound", flush=True)
    json.dump(res, open(Path(out) / "stageB_meta.json", "w"), indent=1)
def agg_stage_b(rows):
    bound = [r for r in rows if r["eligible"] and r["bound"]]; el = [r for r in rows if r["eligible"] and (r["channels"] or r["decoy"])]
    def bnn(f, thr=None): return [r for r in bound if f(r) and (r["sim"] is None or r["sim"] < (thr or 0.9))]
    out = {}
    for nm, f in CHAN.items():
        pl = [r for r in rows if f(r)]; hs = {r["X"] for r in pl}
        if not cell_ok(hs): out[nm] = None; continue
        e = [r for r in pl if r["eligible"]]; b = [r for r in e if r["bound"]]; bn = [r for r in b if not r["near"]]
        out[nm] = dict(hosts_proposed=len(hs), pairs_donor_eligible=len(e), pairs_bound=len(b), hosts_with_bound=len({r["X"] for r in b}), bind_rate=round(len(b) / len(e), 4) if e else None,
                       pairs_bound_not_near=len(bn), hosts_bound_not_near=len({r["X"] for r in bn}), files_bound_not_near=len({r["host_file"] for r in bn}))
    chan = [r for r in rows if r["channels"] and r["eligible"]]
    strata = {}
    for nm, f in (("fields none", lambda r: r["overlap"] == "none"), ("fields all in host", lambda r: r["overlap"] == "all"), ("fields some missing", lambda r: r["overlap"] == "some_missing")):
        sub = chan and [r for r in chan if f(r)]; hs = {r["X"] for r in sub}
        strata[nm] = None if not cell_ok(hs) else dict(hosts=len(hs), pairs=len(sub), bound=sum(r["bound"] for r in sub), rate=round(sum(r["bound"] for r in sub) / len(sub), 4))
    dstrata = {}
    dsub = [r for r in rows if r["decoy"] and r["eligible"]]
    for nm, f in (("fields none", lambda r: r["overlap"] == "none"), ("fields all in host", lambda r: r["overlap"] == "all"), ("fields some missing", lambda r: r["overlap"] == "some_missing")):
        sub = [r for r in dsub if f(r)]; hs = {r["X"] for r in sub}
        dstrata[nm] = None if not cell_ok(hs) else dict(hosts=len(hs), pairs=len(sub), bound=sum(r["bound"] for r in sub), rate=round(sum(r["bound"] for r in sub) / len(sub), 4))
    def decoy(adj):
        dp = [r for r in rows if r["decoy"] and r["eligible"] and not (adj and r["in_exclusion_scope"])]; bd = [r for r in dp if r["bound"]]
        return dict(candidates_pre_binding=len(dp), candidates_bound=len(bd), hosts_with_bound=len({r["X"] for r in bd}), files_with_bound=len({r["host_file"] for r in bd}), distinct_donor_functions_bound=len({r["Y"] for r in bd}),
                    bind_rate=round(len(bd) / len(dp), 4) if dp else None)
    fails = collections.Counter(r["fail_cat"] for r in rows if r["eligible"] and not r["bound"]); fch = collections.Counter(r["fail_cat"] for r in rows if r["eligible"] and not r["bound"] and r["channels"]); fd = collections.Counter(r["fail_cat"] for r in rows if r["eligible"] and not r["bound"] and r["decoy"] and not r["channels"])
    sn = [r for r in bound if is_sn(r)]
    sets = dict(strong_or_name_bound_not_near_0_90=sup(hf([r for r in sn if not r["near"]])),
                strong_or_name_bound_sim_lt_0_95=sup(hf([r for r in sn if r["sim"] is not None and r["sim"] < 0.95])), strong_or_name_bound_sim_lt_0_99=sup(hf([r for r in sn if r["sim"] is not None and r["sim"] < 0.99])),
                strong_bound_not_near_0_90=sup(hf([r for r in sn if any(("e12:" + t) in r["channels"] for t in STRONG) and not r["near"]])),
                any_bound_strong_pair=sup(hf([r for r in bound if any(("e12:" + t) in r["channels"] for t in STRONG)])), name_agree_bound_not_near_0_90=sup(hf([r for r in bound if "name" in r["channels"] and not r["near"]])))
    return dict(tiers_and_channels=out, bind_rate_by_donor_struct_field_use_channel_pairs=strata, bind_rate_by_donor_struct_field_use_decoy_candidates=dstrata, decoy_candidates=dict(unadjusted=decoy(False), exclusion_adjusted_proposal_pairs_only=decoy(True)),
                binder_failures_by_category=dict(all=dict(fails), channel_pairs=dict(fch), decoy_candidates_only=dict(fd)), headline_sets=sets)
def pb_sets(ctx):
    """prboom-plus (already checked; sealed raw file read in memory by script, sha verified, aggregates only): host sets under each stratum"""
    raw = Path("/srv/storage_16tb/projects/doom-e7-work/e20/coverage_sealed/coverage_raw_pairs.jsonl").read_bytes(); assert hashlib.sha256(raw).hexdigest() == "f3ad0bfe4c0650645dff6dd8961402cc30262e576fab5eb06fcc0fbe08e5dfc8"
    rows = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]; bd = [r for r in rows if r["eligible"] and r["bound"] and r["channels"]]
    strong = lambda r: any(c.startswith("e12:") and c[4:] in STRONG for c in r["channels"]); sn = lambda r: strong(r) or "name" in r["channels"]
    simmap = {}
    G["ctx"] = ctx
    for r in bd:
        if sn(r): simmap[(r["X"], r["Y"])] = sim_pair((r["X"], r["Y"], "pb")) if "pb" in ctx.dfun_by else None
    def s(f): return {(r["X"], r["host_file"]) for r in bd if f(r)}
    return dict(
        strong_or_name_bound_not_near_0_90=s(lambda r: sn(r) and not r["near_identical"]), strong_or_name_bound_sim_lt_0_95=s(lambda r: sn(r) and simmap[(r["X"], r["Y"])] < 0.95), strong_or_name_bound_sim_lt_0_99=s(lambda r: sn(r) and simmap[(r["X"], r["Y"])] < 0.99),
        strong_bound_not_near_0_90=s(lambda r: strong(r) and not r["near_identical"]), any_bound_strong_pair=s(lambda r: strong(r)), name_agree_bound_not_near_0_90=s(lambda r: "name" in r["channels"] and not r["near_identical"]))
def report(out):
    A = json.load(open(Path(out) / "stageA.json")); Bm = json.load(open(Path(out) / "stageB_meta.json")); donors = list(Bm); hosts = json.load(open(REPO / "results/e20/confirmatory_hosts.json"))["hosts"]
    ctx, I = setup(); G["ctx"] = ctx
    stageB = {}; sets = {}
    for d in donors:
        rows = [json.loads(l) for l in open(SEAL / f"stageB_pairs_{d}.jsonl")]; stageB[d] = agg_stage_b(rows); bound = [r for r in rows if r["eligible"] and r["bound"]]
        strong = lambda r: any(("e12:" + t) in r["channels"] for t in STRONG); sn = lambda r: strong(r) or "name" in r["channels"]; s = lambda f: {(r["X"], r["host_file"]) for r in bound if r["channels"] and f(r)}
        sets[d] = dict(strong_or_name_bound_not_near_0_90=s(lambda r: sn(r) and not r["near"]), strong_or_name_bound_sim_lt_0_95=s(lambda r: sn(r) and r["sim"] < 0.95), strong_or_name_bound_sim_lt_0_99=s(lambda r: sn(r) and r["sim"] < 0.99),
                       strong_bound_not_near_0_90=s(lambda r: strong(r) and not r["near"]), any_bound_strong_pair=s(lambda r: strong(r)), name_agree_bound_not_near_0_90=s(lambda r: "name" in r["channels"] and not r["near"]))
    sets["prboom-plus"] = pb_sets(ctx); names = ["prboom-plus"] + donors
    def hfset(S): return dict(hosts=len({x for x, _ in S}), files=len({f for _, f in S}))
    pooled = {}
    for key in sets["prboom-plus"]:
        per = {n: hfset(sets[n][key]) for n in names}; uni = set().union(*[sets[n][key] for n in names]); pooled[key] = dict(per_donor=per, pooled_union=hfset(uni), reaches_30_hosts_10_files=hfset(uni)["hosts"] >= 30 and hfset(uni)["files"] >= 10)
        # smallest subsets of the checked donors (always starting from prboom-plus alone and every subset) that reach 30 hosts in 10 files
        reach = []
        for k in range(1, len(names) + 1):
            for sub in itertools.combinations(names, k):
                u = set().union(*[sets[n][key] for n in sub])
                if hfset(u)["hosts"] >= 30 and hfset(u)["files"] >= 10: reach.append(list(sub))
            if reach: break
        pooled[key]["smallest_donor_subsets_reaching_30_hosts_10_files"] = reach or "none of the checked donor combinations"
        pooled[key]["hosts_available_in_total"] = len(hosts)
        acc = set(); seq = []
        for n in names: acc |= sets[n][key]; seq.append(dict(after_adding=n, **hfset(acc)))
        pooled[key]["sequential_union_in_order"] = seq
        # rough extrapolation (labelled): if each further donor covered a random 'mean per-donor hosts / 118' share of the hosts independently, donors needed for 30 hosts; the observed pairwise overlap makes this optimistic
        mean_p = sum(hfset(sets[n][key])["hosts"] for n in names) / len(names) / len(hosts)
        pooled[key]["rough_independence_extrapolation"] = dict(mean_per_donor_host_share=round(mean_p, 4), donors_for_30_hosts_if_independent=(None if mean_p <= 0 else round(__import__("math").log(1 - 30 / len(hosts)) / __import__("math").log(1 - mean_p), 1)),
                                                              observed_sum_of_donor_hosts=sum(hfset(sets[n][key])["hosts"] for n in names), observed_union_hosts=hfset(acc)["hosts"])
    conv = {}
    for d in donors:
        n_el = A["stageA"][d]["headline"]["strong_or_name_not_near_donor_eligible"]["hosts"]; n_b = hfset(sets[d]["strong_or_name_bound_not_near_0_90"])["hosts"]
        conv[d] = dict(stage_a_hosts_eligible_not_near=n_el, stage_b_hosts_bound_not_near=n_b, host_conversion=round(n_b / n_el, 3) if n_el else None)
    summary = dict(stage_a_to_bound_conversion=conv, script="demo/harness/e20/donor_coverage.py", binder_frozen_commit="bb6c814", confirmatory_hosts=len(hosts), hosts_files=len({h["file"] for h in hosts}), stage_a=A["stageA"], stage_b_donors=donors, stage_b_meta=Bm, stage_b=stageB, pooled_projection=pooled,
                   stage_a_sealed_sha256=A["sealed_sha256"], suppression="cells with fewer than 3 hosts are null; no per-pair, per-host or per-file lists")
    json.dump(summary, open(REPO / "results/e20/DONOR_COVERAGE.json", "w"), indent=1); print("DONOR_COVERAGE.json written")
if __name__ == "__main__":
    try:
        mode = sys.argv[1]; out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
        if mode == "A": stage_a(out)
        elif mode == "B": stage_b(out, sys.argv[3].split(","))
        elif mode == "report": report(out)
    except BaseException:
        Path("/srv/storage_16tb/projects/doom-e7-work/e20/donor_coverage_crash_traceback.txt").write_text(traceback.format_exc()); print("CRASH (traceback in e20/donor_coverage_crash_traceback.txt)"); sys.exit(1)
