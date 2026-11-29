"""E20 feasibility PASS 2 control plan (our code; CONTROLS ONLY: sees host/donor names, signatures, sizes, clean coverage and the decoy exclusion list; no method-chosen partner of any kind).
Reuses the same 20 host functions (results/e20/feasibility_functions.json). Roles per host function X:
  identity, stub, const (non-void), shimbody      : as pass 1 (re-run on the pass-2 frozen build)
  rewrite                                         : rewritten-but-equivalent control (comments, whitespace, renamed locals of X's own body) through the Tier-1 path
  decoy_strict / decoy_relaxed (prboom-plus, Tier 1), decoy_wrong (strict signature, body size outside 0.5x-2x, other file), decoy_within (random same-signature host function)
  t2_decoy_strict / t2_decoy_relaxed              : prboom-plus decoys that bind only through the Tier-2 shadow rule (disjoint stratum)
  t2_identity (k=1,2 forced shadow fields), t2_stub (stub that touches the shadow store)
  panel_identical / panel_near                    : prboom-plus positive panel (donor-for-its-own-host)
  pos_cr / pos_dg                                 : extra positive controls from crispy-doom and doomgeneric (identical token text; seeded sample of up to 20 per donor), ungated
Decoys: donor-eligible (v2 owner rule: >= 5 donor-conformant demos, callees active), NOT name-agree after prefix stripping, NOT in the exclusion list (empty for the controls), size ratio 0.5x-2x (strict and relaxed).
Every decoy candidate of every size-matched pool is bound-tested (generation + compilation, nothing run) so binding rates are measured on the whole pool; the draw is seeded over the bound ones.
Usage: python plan_pass2.py <feasibility_functions.json> <conformance.json> <decoy_exclusions.json> <out_plan.json> <out_pools.json>"""
import collections, json, random, re, sqlite3, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "difflocalize"))
import e20lib as L, build_e20 as B, e20_t2 as T, mutate
P2SEED = 20260429; CAP0 = 3; GATE_N = 40; WRONG_K = 3; WITHIN_K = 3; EXTRA_POS_K = 20; FORCE_KS = (1, 2)
fx = json.load(open(sys.argv[1])); conf = set(json.load(open(sys.argv[2]))["conformant"]); X_list = [d["name"] for d in fx["draw"]]
excl = json.load(open(sys.argv[3])); excl_pairs = {tuple(p) for p in excl.get("excluded_pairs", [])}
scope, act = B.load_scope(); ctx = B.Ctx(scope, act); I = ctx.t2()
pbman = json.load(open(L.W / "screen/pb_v2/manifest.json"))["functions"]; db = sqlite3.connect(f"file:{L.W}/screen/pb_phenotypes.sqlite?mode=ro", uri=True)
pbfid = {f["fid"]: f["name"] for f in pbman}; pbreach = {}
for fid, d, n in db.execute("select fid, demo, entries from reach"):
    if n > 0 and d in conf and fid in pbfid: pbreach.setdefault(pbfid[fid], set()).add(d)
pbscope = {f["name"] for f in pbman}
ident = json.load(open(L.W / "screen/pb_identical_functions.json")); identical, near = list(ident["identical"]), list(ident["near_identical"])
hman = {f["name"]: f for f in json.load(open(L.W / "screen/choc_v2/manifest.json"))["functions"]}; hreach = {}
for fid, d, n in sqlite3.connect(f"file:{L.W}/screen/choc_phenotypes.sqlite?mode=ro", uri=True).execute("select fid, demo, entries from reach"):
    if n > 0: hreach.setdefault(fid, set()).add(d)
def donor_ok(name):
    if name not in pbscope or len(pbreach.get(name, ())) < 5 or name not in ctx.dfun: return False
    return all(len(pbreach.get(c, ())) >= 1 for c in ctx.dfun[name][1]["callees"] if c in pbscope and c != name)
def host_ok(name):
    if name not in hman or name not in ctx.hfun or len(hreach.get(hman[name]["fid"], ())) < 5: return False
    return all(hman[c]["fid"] in hreach for c in ctx.hfun[name][1]["callees"] if c in hman and c != name)
tab = T.alias_table([I["host"], I["pb"]])
hrkey = lambda f: T.sig_relaxed(f, tab)
# ---- extra positives: identical token text between the host function and the same-named function of crispy-doom / doomgeneric (computed from source text only)
extra_pos = {}
for tr in ("cr", "dg"):
    idl = sorted(n for n, (s, f) in ctx.hfun.items() if n in ctx.dfun_by[tr] and T.tokens(f["text"]) == T.tokens(ctx.dfun_by[tr][n][1]["text"]))
    ok = [n for n in idl if host_ok(n)]; rr = random.Random(f"{P2SEED}|pos|{tr}"); smp = sorted(rr.sample(ok, min(EXTRA_POS_K, len(ok))))
    extra_pos[tr] = dict(identical_text_all=len(idl), host_eligible=len(ok), sampled=smp)
# ---- switched host functions
panel = []
for role, names in (("panel_identical", identical), ("panel_near", near)):
    for n in names:
        reach = len(hreach.get(hman[n]["fid"], ())) if n in hman else 0
        panel.append(dict(name=n, role=role, in_host_scope=n in ctx.hfun and n in hman, reach=reach))
switched = list(X_list)
for n in [p["name"] for p in panel if p["in_host_scope"] and p["reach"] >= 1] + [n for tr in extra_pos.values() for n in tr["sampled"]]:
    if n not in switched: switched.append(n)
comp, _link = mutate.commands(); SCR = L.E20 / "plan_scratch2"; (SCR / "alt").mkdir(parents=True, exist_ok=True)
(SCR / "e20_idx.h").write_text("".join(f"#define E20_IDX_{X} {i}\n" for i, X in enumerate(switched)))
for p_ in {B.TREE_SHIM[k] for k in B.TREE_SHIM}: (SCR / p_.name).write_text(p_.read_text())
cnt = [0]
def bind_test(X, Y, tree, tier=1, **extra):
    cnt[0] += 1; a = dict(id=900000 + cnt[0], X=X, kind="donor", Y=Y, donor=dict(tree=tree), tier=tier, **extra)
    r = B.make_alt(ctx, comp, SCR, a, mutate.BUILD); return r
def classify(X, Y, tree):
    """Tier 1 first; if it does not bind, the Tier-2 shadow rule; returns dict(tier=1|2|None, ...)"""
    r1 = bind_test(X, Y, tree, 1)
    if r1["status"] == "OK": return dict(Y=Y, tier=1, glue=r1["stats"]["glue_total"], reason=None)
    r2 = bind_test(X, Y, tree, 2)
    if r2["status"] == "OK": return dict(Y=Y, tier=2, nfields=r2["stats"]["n_shadow_fields"], fields=r2["stats"]["shadow_fields"], opaque=r2["stats"]["opaque_types"], glue=r2["stats"]["glue_total"], reason=r1["reason"][-200:])
    return dict(Y=Y, tier=None, reason=r1["reason"][-200:], reason2=r2["reason"][-200:])
alts = []; nid = [0]
def add(X, kind, role, Y=None, tree=None, **kw):
    nid[0] += 1; a = dict(id=nid[0], X=X, kind=kind, role=role, Y=Y, donor=dict(tree=tree, stem=(ctx.hfun if tree == "host" else ctx.dfun_by[tree])[Y][0]) if Y else None, **kw); alts.append(a); return a
# ---- pools and binding tests (whole size-matched pools, parallel)
pools = {}; jobs = []
for X in X_list:
    xs, xf = ctx.hfun[X]; key = L.sig_key(xf); rkey = hrkey(xf); ratio = lambda n: ctx.dfun[n][1]["size"] / xf["size"]
    allsig_s = [n for n in sorted(ctx.dfun) if n != X and L.sig_key(ctx.dfun[n][1]) == key]
    allsig_r = [n for n in sorted(ctx.dfun) if n != X and T.sig_relaxed(ctx.dfun[n][1], tab) == rkey and L.sig_key(ctx.dfun[n][1]) != key]
    ok_name = lambda n: L.strip_prefix(n) != L.strip_prefix(X) and (X, n) not in excl_pairs
    el_s = [n for n in allsig_s if ok_name(n) and donor_ok(n)]; el_r = [n for n in allsig_r if ok_name(n) and donor_ok(n)]
    ms = [n for n in el_s if 0.5 <= ratio(n) <= 2]; mr = [n for n in el_r if 0.5 <= ratio(n) <= 2]
    wrong = [n for n in el_s if (ratio(n) > 2 or ratio(n) < 0.5) and ctx.dfun[n][0] != xs]
    pools[X] = dict(sig_strict=len(allsig_s), sig_relaxed_only=len(allsig_r), name_agree_or_excluded_removed=len([n for n in allsig_s + allsig_r if not ok_name(n)]),
                    donor_eligible_strict=len(el_s), donor_eligible_relaxed=len(el_r), size_matched_strict=len(ms), size_matched_relaxed=len(mr), wrong_pool=len(wrong))
    for sigt, lst in (("strict", ms), ("relaxed", mr)):
        for Y in lst: jobs.append((X, sigt, Y))
    pools[X]["_wrong"] = wrong
def run_job(j): X, sigt, Y = j; return j, classify(X, Y, "pb")
with ThreadPoolExecutor(6) as ex: res = list(ex.map(run_job, jobs))
bound = collections.defaultdict(list)   # (X, sigtier) -> list of classify dicts
for (X, sigt, Y), c in res: bound[(X, sigt)].append(c)
for X in X_list:
    for sigt in ("strict", "relaxed"):
        c = bound[(X, sigt)]; pools[X][f"bind_{sigt}"] = dict(tested=len(c), tier1=sum(1 for d in c if d["tier"] == 1), tier2=sum(1 for d in c if d["tier"] == 2), unscorable=sum(1 for d in c if d["tier"] is None),
            tier2_by_nfields=dict(collections.Counter(d["nfields"] for d in c if d["tier"] == 2)))
# ---- draws (seeded over bound candidates; cap per host and per signature tier raised uniformly from 3 until >= 40 Tier-1 prboom-plus decoys or the pools are exhausted; binding only, no outcome)
def draw(cap, tier):
    out = {}
    for X in X_list:
        for sigt in ("strict", "relaxed"):
            cands = sorted((d["Y"] for d in bound[(X, sigt)] if d["tier"] == tier)); random.Random(f"{P2SEED}|{X}|{sigt}|T{tier}").shuffle(cands); out[(X, sigt)] = cands[:cap]
    return out
cap = CAP0; hist = []
while True:
    d1 = draw(cap, 1); n1 = sum(len(v) for v in d1.values()); hist.append((cap, n1))
    if n1 >= GATE_N or cap >= 12: break
    if all(len([d for d in bound[k] if d["tier"] == 1]) <= cap for k in bound): break
    cap += 1
d2 = draw(CAP0, 2)
# ---- alternates
for X in X_list:
    xs, xf = ctx.hfun[X]; void = xf["ret"].strip() == "void"
    add(X, "donor", "identity", X, "host"); add(X, "stub", "stub"); add(X, "shimbody", "shimbody")
    if not void: add(X, "const", "const")
    add(X, "donor", "rewrite", X, "host", rewrite=True)
    for sigt in ("strict", "relaxed"):
        for Y in d1[(X, sigt)]: add(X, "donor", "decoy_" + sigt, Y, "pb", tier=1)
        for Y in d2[(X, sigt)]:
            c = next(d for d in bound[(X, sigt)] if d["Y"] == Y); add(X, "donor", "t2_decoy_" + sigt, Y, "pb", tier=2, n_shadow_planned=c["nfields"])
    # wrong-body decoys: seeded order, Tier-1 bound, up to WRONG_K (candidates skipped are counted)
    order = list(pools[X]["_wrong"]); random.Random(f"{P2SEED}|{X}|wrong").shuffle(order); taken = 0; skipped = 0
    for Y in order:
        c = classify(X, Y, "pb")
        if c["tier"] == 1: add(X, "donor", "decoy_wrong", Y, "pb", tier=1); taken += 1
        else: skipped += 1
        if taken == WRONG_K: break
    pools[X]["wrong_drawn"] = dict(taken=taken, skipped_unbindable_tier1=skipped)
    hc = sorted(n for n, (s, f) in ctx.hfun.items() if n != X and L.sig_key(f) == L.sig_key(xf) and host_ok(n)); order = list(hc); random.Random(f"{P2SEED}|{X}|within").shuffle(order); taken = 0; skipped = 0
    pools[X]["within_pool"] = len(hc)
    for Y in order:
        r = bind_test(X, Y, "host", 1)
        if r["status"] == "OK": add(X, "donor", "decoy_within", Y, "host", tier=1); taken += 1
        else: skipped += 1
        if taken == WITHIN_K: break
    pools[X]["within_drawn"] = dict(taken=taken, skipped_unbindable=skipped)
    # Tier-2 identity (forced shadow fields from X's own accessed host fields) and Tier-2 stub
    acc = sorted(f for f in T.field_uses(xf["text"]) if len(set(I["host"].fields.get(f, []))) == 1)
    pools[X]["t2_identity_candidates"] = len(acc)
    for k in FORCE_KS:
        if len(acc) >= k:
            fs = sorted(random.Random(f"{P2SEED}|{X}|force{k}").sample(acc, k)); add(X, "donor", "t2_identity", X, "host", tier=2, force_shadow=fs, n_shadow_planned=k)
    add(X, "stub", "t2_stub", tier=2)
for p in panel:
    if p["in_host_scope"] and p["reach"] >= 1: add(p["name"], "donor", p["role"], p["name"], "pb", tier=1)
for tr, role in (("cr", "pos_cr"), ("dg", "pos_dg")):
    for n in extra_pos[tr]["sampled"]: add(n, "donor", role, n, tr, tier=1)
for X in X_list: pools[X].pop("_wrong", None)
json.dump(dict(switched=switched, alts=alts, p2seed=P2SEED, cap_history=hist, final_cap=cap, panel=panel, extra_positives=extra_pos, exclusions=dict(pairs=len(excl_pairs)), summary=pools,
               jobs_tested=len(res)), open(sys.argv[4], "w"), indent=1)
json.dump(dict(candidates=[dict(X=j[0], sig=j[1], **c) for j, c in res]), open(sys.argv[5], "w"), indent=0)
print(len(alts), "alts;", len(switched), "switched; cap history", hist); print(collections.Counter(a["role"] for a in alts))
