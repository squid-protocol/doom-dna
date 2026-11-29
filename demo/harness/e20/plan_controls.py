"""E20 feasibility control plan (our code; sees only host function names, signatures, sizes and clean coverage; NO method partner of any kind).
Controls per host function X: identity (X's own body through the donor pipeline), stub, const, shimbody, positive (identical-text prboom-plus function, when in the E15 A3 identical / near-identical list),
decoys: 2 size-matched signature-compatible prboom-plus functions that are not name-agree with X, 1 'semantically wrong' signature-compatible function (other file, body size outside [0.5, 2]x), 1 within-engine decoy (random same-signature host function).
Donor eligibility (v2 owner rule): in the prboom-plus screened scope, entered by >= 5 donor-conformant demos, every instrumented callee entered by >= 1 demo, every callee binds mechanically; here the binding test is the mechanical generation AND compilation of the pair under the frozen shim (compile only, nothing is run). Candidates that fail it are skipped and counted (skipped_unbindable).
Draws: random.Random(f"20260428|{X}|{role}") over the candidate list sorted by name; the first candidates that pass the binding test are taken.
Usage: python plan_controls.py <feasibility_functions.json> <conformance.json> <out_plan.json>"""
import json, random, sqlite3, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "difflocalize"))
import e20lib as L, build_e20 as B
fx = json.load(open(sys.argv[1])); conf = set(json.load(open(sys.argv[2]))["conformant"]); X_list = [d["name"] for d in fx["draw"]]
scope, act = B.load_scope(); ctx = B.Ctx(scope, act)
pbman = json.load(open(L.W / "screen/pb_v2/manifest.json"))["functions"]; db = sqlite3.connect(f"file:{L.W}/screen/pb_phenotypes.sqlite?mode=ro", uri=True)
pbfid = {f["fid"]: f["name"] for f in pbman}; pbreach = {}
for fid, d, n in db.execute("select fid, demo, entries from reach"):
    if n > 0 and d in conf and fid in pbfid: pbreach.setdefault(pbfid[fid], set()).add(d)
pbscope = {f["name"] for f in pbman}
ident = json.load(open(L.W / "screen/pb_identical_functions.json")); identical, near = set(ident["identical"]), set(ident["near_identical"])
# host reach
hreach = {}
for fid, d, n in sqlite3.connect(f"file:{L.W}/screen/choc_phenotypes.sqlite?mode=ro", uri=True).execute("select fid, demo, entries from reach"): hreach.setdefault(fid, set()).add(d) if n > 0 else None
hman = {f["name"]: f for f in json.load(open(L.W / "screen/choc_v2/manifest.json"))["functions"]}
def donor_ok(name):
    if name not in pbscope or len(pbreach.get(name, ())) < 5 or name not in ctx.dfun: return False
    f = ctx.dfun[name][1]
    return all(len(pbreach.get(c, ())) >= 1 for c in f["callees"] if c in pbscope and c != name)
def host_ok(name):
    if name not in hman or name not in ctx.hfun or len(hreach.get(hman[name]["fid"], ())) < 5: return False
    f = ctx.hfun[name][1]; return all(hman[c]["fid"] in hreach for c in f["callees"] if c in hman and c != name)
alts = []; nid = [0]; rows = []
def add(X, kind, role, Y=None, tree=None, **kw):
    nid[0] += 1; a = dict(id=nid[0], X=X, kind=kind, role=role, Y=Y, donor=dict(tree=tree, stem=(ctx.hfun if tree == "host" else ctx.dfun)[Y][0]) if Y else None, **kw); alts.append(a); return a
import mutate, tempfile
comp, _link = mutate.commands(); SCR = L.E20 / "plan_scratch"; (SCR / "alt").mkdir(parents=True, exist_ok=True); (SCR / "e20_idx.h").write_text("".join(f"#define E20_IDX_{X} {i}\n" for i, X in enumerate(X_list))); (SCR / "e20_shim_pb.h").write_text(B.SHIM.read_text())
def bindable(X, Y, tree):
    """binding test = mechanical generation AND compilation of the pair under the frozen shim (no run, no outcome)"""
    r = B.make_alt(ctx, comp, SCR, dict(id=900000 + len(alts), X=X, kind="donor", Y=Y, donor=dict(tree=tree)), mutate.BUILD); return r["status"] == "OK", r.get("reason")
log = []
for X in X_list:
    xs, xf = ctx.hfun[X]; key = L.sig_key(xf); void = xf["ret"].strip() == "void"
    add(X, "donor", "identity", X, "host"); add(X, "stub", "stub"); add(X, "shimbody", "shimbody")
    if not void: add(X, "const", "const")
    pos = "identical" if X in identical else ("near_identical" if X in near else None)
    if pos: add(X, "donor", "positive_" + pos, X, "pb")
    cands = sorted(n for n, (s, f) in ctx.dfun.items() if n != X and L.sig_key(f) == key and L.strip_prefix(n) != L.strip_prefix(X) and donor_ok(n))
    ratio = lambda n: ctx.dfun[n][1]["size"] / xf["size"]
    matched = [n for n in cands if 0.5 <= ratio(n) <= 2]; wrong = [n for n in cands if (ratio(n) > 2 or ratio(n) < 0.5) and ctx.dfun[n][0] != xs]
    info = dict(X=X, sig_candidates=len(cands), size_matched=len(matched), wrong_pool=len(wrong))
    for role, pool, k in (("decoy_size", matched, 2), ("decoy_wrong", wrong, 1)):
        order = list(pool); random.Random(f"{L.SEED}|{X}|{role}").shuffle(order); taken = 0; skipped = []
        for Y in order:
            ok, why = bindable(X, Y, "pb")
            if ok: add(X, "donor", role, Y, "pb"); taken += 1
            else: skipped.append((Y, why))
            if taken == k: break
        info[role] = dict(taken=taken, skipped_unbindable=len(skipped), skipped=[(y, w[-160:]) for y, w in skipped])
    hc = sorted(n for n, (s, f) in ctx.hfun.items() if n != X and L.sig_key(f) == key and host_ok(n)); order = list(hc); random.Random(f"{L.SEED}|{X}|decoy_within").shuffle(order)
    info["within_pool"] = len(hc)
    for Y in order:
        ok, why = bindable(X, Y, "host")
        if ok: add(X, "donor", "decoy_within", Y, "host"); break
    rows.append(info)
json.dump(dict(switched=X_list, alts=alts, summary=rows), open(sys.argv[3], "w"), indent=1)
print(len(alts), "alts"); [print(r) for r in rows]
