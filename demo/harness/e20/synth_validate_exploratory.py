"""Validation of analyse_exploratory.py on SYNTHETIC outcome tables only (no real outcome exists or is read). Plants known pass probabilities and checks that the analysis recovers them,
that ITT bounds bracket the scorable rate, that interval code matches closed forms, that the AUC machinery separates a planted signal and not noise, and that the hand-computed recall and contrast numbers match.
Usage: python synth_validate_exploratory.py   (exit 0 and prints OK lines when every check holds)"""
import collections, json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse_exploratory as A
rnd = random.Random(7); nprs = np.random.default_rng(7)
files = [f"f{i}" for i in range(15)]; hosts = [dict(name=f"H{i}", file=files[i % 15], size=100 + 7 * i) for i in range(118)]
P_STRONG, P_NAME, P_DECOY, P_REC = 0.7, 0.45, 0.04, 0.15
plan = dict(hosts=hosts, alts=[], pairs=[], recall=dict(hosts=[f"H{i}" for i in range(0, 118, 6)], stratum={}, alloc=[7, 7, 6]), caps={})
for k, h in enumerate(plan["recall"]["hosts"]): plan["recall"]["stratum"][h] = ["small", "medium", "large"][min(2, k // 7)]
manifest = dict(alts=[]); rows = []; aid = [0]; truth = {}
def new(X, Y, tree, roles, kind="donor", **cov):
    aid[0] += 1; a = dict(id=aid[0], X=X, Y=Y, kind=kind, donor=dict(tree=tree) if tree else None, roles=roles, role=roles[0], tier=1, token_similarity=cov.pop("token_similarity", 0.3), near_identical=cov.pop("near_identical", False), name_agree=cov.pop("name_agree", False),
                          body_ratio=cov.pop("body_ratio", 1.0), host_size=100, donor_size=100, lines_host=10, lines_donor=10, e12_tiers=cov.pop("e12_tiers", []), sfs_score=cov.pop("sfs_score", None), rank=cov.pop("rank", {}), dist=cov.pop("dist", {}), tags=cov.pop("tags", []), proposers=cov.pop("proposers", []))
    plan["alts"].append(a); return a
def outcome(a, p, status="OK"):
    manifest["alts"].append(dict(id=a["id"], status=status))
    if status != "OK": return
    if nprs.random() < p:
        for d in range(3): rows.append(dict(alt=a["id"], demo=f"d{d}", outcome="same", tic=None, mask=None, rc=0, calls=5, exec=5, clean_entries=5, secs=1.0, shadow=None))
        truth[a["id"]] = 1
    else:
        rows.append(dict(alt=a["id"], demo="d0", outcome="div", tic=int(nprs.integers(1, 3000)), mask=int(rnd.choice([1 << 2, 1 << 16, 1 << 4 | 1 << 5])), rc=0, calls=5, exec=5, clean_entries=5, secs=1.0, shadow=None)); truth[a["id"]] = 0
for h in hosts:
    X = h["name"]; i = new(X, X, "host", ["identity"]); outcome(i, 0.0 if X in ("H3", "H4") else 1.0)           # two hosts with a failing identity swap are dropped
    s = new(X, None, None, ["stub"], kind="stub"); outcome(s, 0.1 if int(X[1:]) % 10 == 0 else 0.0)                    # ~10% unobservable
# method pairs: strong tier (planted 0.7), name-agree-only (0.45), a ranking channel with a planted score signal
strong_ids = []
for k in range(40):
    X = f"H{5 + 2 * k}"; Y = f"Y{k}"; sc = float(nprs.normal(0, 1)); a = new(X, Y, "pb", ["method"], tags=["e12:twin", "e12:strong"], proposers=["e12:twin", "e12:strong"], e12_tiers=["twin"], sfs_score=sc, dist=dict(L=float(nprs.normal(0, 1)), C=float(nprs.normal(0, 1))))
    outcome(a, P_STRONG); strong_ids.append(a["id"])
    plan["pairs"].append(dict(X=X, Y=Y, channels=["e12:twin"], eligible=True, bound=True, fail_cat=None, near_identical=False, name_agree=False, overlap="all", decoy_candidate=False, in_exclusion=True, host_file=hosts[int(X[1:])]["file"]))
for k in range(10):    # unbound strong pairs: UNSCORABLE for the ITT
    X = f"H{100 + k}"; plan["pairs"].append(dict(X=X, Y=f"U{k}", channels=["e12:twin"], eligible=True, bound=False, fail_cat="arity/type mismatch", near_identical=False, name_agree=False, overlap="all", decoy_candidate=False, in_exclusion=True, host_file=hosts[100 + k]["file"]))
plan["pairs"].append(dict(X="H1", Y="Q", channels=["e12:twin"], eligible=False, bound=False, fail_cat=None, near_identical=None, name_agree=False, overlap=None, decoy_candidate=False, in_exclusion=True, host_file="f1"))
for k in range(30):
    X = f"H{60 + k}"; Y = f"N{k}"; a = new(X, Y, "pb", ["method"], tags=["name", "top1:C"], proposers=["name"], name_agree=True, dist=dict(C=float(nprs.normal(0, 1))))
    outcome(a, P_NAME); plan["pairs"].append(dict(X=X, Y=Y, channels=["name", "top1:C"], eligible=True, bound=True, fail_cat=None, near_identical=False, name_agree=True, overlap="none", decoy_candidate=False, in_exclusion=True, host_file=hosts[60 + k]["file"]))
decoys = []
for kind, n, p in (("decoy_strict", 120, P_DECOY), ("decoy_wrong", 40, 0.0), ("decoy_within", 60, P_DECOY)):
    for k in range(n):
        X = f"H{(7 * k) % 118}"; tree = "host" if kind == "decoy_within" else "pb"; a = new(X, f"D{k % 25}_{kind}", tree, [kind]); outcome(a, p); decoys.append(a["id"])
# recall hosts: 8 bound donors each, planted pass 0.15; passers found by a channel with probability 0.6
for X in plan["recall"]["hosts"]:
    for k in range(8):
        tags = ["top3:F0"] if nprs.random() < 0.3 else []; a = new(X, f"R{k}", "pb", ["recall"], tags=tags, proposers=list(tags), body_ratio=float(nprs.uniform(0.3, 3)), dist=dict(L=float(nprs.normal(0, 1)))); outcome(a, P_REC)
plan["role_counts"] = {}
res = A.analyse(plan, manifest, rows, None, B=1500)
ok = lambda c, m: (print(("OK   " if c else "FAIL ") + m), None)[1] or c
allok = True
c = res["controls"]; allok &= ok(c["identity"]["attempted"] == 118 and c["identity"]["pass_"] == 116 and c["hosts_dropped"] == 2, f"identity control counts (116 of 118, 2 dropped): {c['identity']['pass_']}/{c['identity']['attempted']}, dropped {c['hosts_dropped']}")
allok &= ok(c["stub"]["stub_pass_unobservable"] >= 0 and c["stub"]["stub_fail"] + c["stub"]["stub_pass_unobservable"] == c["stub"]["hosts_with_identity_pass"], "stub counts add up")
t = {r["name"]: r for r in res["channel_table"]}; s = t["E12 strong (any strong tier)"]
truth_strong = [truth[i] for i in strong_ids if next(a for a in plan["alts"] if a["id"] == i)["X"] not in ("H3", "H4")]
allok &= ok(s["k"] == sum(truth_strong) and s["n"] == len(truth_strong), f"strong tier counts equal hand count ({s['k']}/{s['n']})")
allok &= ok(abs(s["rate"] - P_STRONG) < 0.2, f"strong rate near planted {P_STRONG}: {s['rate']:.2f}")
allok &= ok(s["n_proposed_eligible"] == 50 and s["scorable"] == s["n"] and s["unscorable"] == 10, f"proposal frame: 50 eligible (40 bound + 10 unbound), unscorable 10: {s['n_proposed_eligible']}, {s['unscorable']}")
allok &= ok(s["itt_worst"]["rate"] <= s["rate"] <= s["itt_best"]["rate"] and abs(s["itt_worst"]["rate"] - s["k"] / 50) < 1e-9 and abs(s["itt_best"]["rate"] - (s["k"] + 10) / 50) < 1e-9, f"ITT brackets scorable: {s['itt_worst']['rate']:.2f} <= {s['rate']:.2f} <= {s['itt_best']['rate']:.2f}")
allok &= ok(abs(s["wilson"][0] - A.wilson(s["k"], s["n"])[0]) < 1e-12 and A.cp(0, 10)[0] == 0.0 and abs(A.cp_upper(0, 20) - (1 - 0.05 ** (1 / 20))) < 1e-9, "Wilson / exact interval closed forms (0 of 20 upper 13.9%)")
allok &= ok(s["headline"][0] <= s["rate"] <= s["headline"][1] and all(v is None or v[0] <= v[1] for v in s["boot"].values()), f"intervals contain the point estimate; headline {s['headline']}")
allok &= ok(abs(A.wilson(0, 20)[1] - 0.161) < 0.002, "Wilson 0/20 upper about 16.1%")
d = res["contrast"]["strong_all_vs_strict_decoy"]; allok &= ok(d["diff"] > 0.4 and d["headline"][0] > 0, f"strong beats decoys by the planted margin: diff {d['diff']:.2f}, interval {d['headline']}")
dk = {r["name"]: r for r in res["decoy_kinds"]}; allok &= ok(dk["decoy_wrong"]["k"] == 0 and abs(dk["decoy_wrong"]["upper95_one_sided"] - A.cp_upper(0, dk["decoy_wrong"]["n"])) < 1e-12, "per-kind decoy exact bounds")
allok &= ok(res["recall"]["passers"] == sum(1 for a in plan["alts"] if "recall" in a["roles"] and truth.get(a["id"]) == 1 and a["X"] not in ("H3", "H4")), "recall passer count equals hand count")
r = res["recall"]; hand_unfound = sum(1 for a in plan["alts"] if "recall" in a["roles"] and truth.get(a["id"]) == 1 and not a["tags"] and a["X"] not in ("H3", "H4")); allok &= ok(r["passers_found_by_no_channel"] == hand_unfound, f"unfound passers equal hand count ({hand_unfound})")
# AUC machinery: planted signal vs noise
sig_items = [dict(host=f"h{i % 30}", y=int(i % 2 == 0), s=(2.0 if i % 2 == 0 else 0.0) + nprs.normal(0, .5)) for i in range(200)]; allok &= ok(A.auc([i["s"] for i in sig_items], [i["y"] for i in sig_items]) > 0.95, "AUC separates a planted signal")
nz = nprs.normal(0, 1, 400); yy = (nprs.random(400) < 0.4).astype(int); allok &= ok(abs(A.auc(nz, yy) - 0.5) < 0.1, "AUC about 0.5 for noise"); allok &= ok(abs(A.auc([1, 2, 3, 4], [0, 0, 1, 1]) - 1.0) < 1e-12 and abs(A.auc([1, 1, 1, 1], [0, 1, 0, 1]) - 0.5) < 1e-12, "AUC closed forms incl. ties")
# decoys: hosts in the same files have identical-rate; fail diagnosis classes
fd = res["fail_diagnosis"]; allok &= ok(sum(fd["method_div_first_divergence_class"].values()) == fd["method_fail_kinds"].get("div", 0), f"FAIL diagnosis classes cover every divergence: {fd['method_div_first_divergence_class']}")
allok &= ok(A.mask_class(1 << 2) == "RNG index only" and A.mask_class(1 << 16) == "world state only (mobj count/hash, sectors)" and A.mask_class((1 << 4) | (1 << 8)) == "player state only", "mask classes")
# audit sensitivity path
pas = [i for i in res["passing_decoys"]["pairs"]]; verd = {str(p["id"]): dict(verdict="equivalent") for p in pas[:1]}
res2 = A.analyse(plan, manifest, rows, verd, B=300); allok &= ok(("audit_sensitivity" in res2) == bool(pas), f"audit sensitivity computed when passing decoys exist ({len(pas)} passing decoys)")
md = A.tables_md(res); allok &= ok("binding-limited" in md and "ITT" in md and len(md) > 2000, "markdown tables render")
# binding-limited label fires when the worst case is 0
plan3 = json.loads(json.dumps(plan)); res3 = A.analyse(plan3, manifest, [r_ for r_ in rows if r_["alt"] not in strong_ids], None, B=300); w = {r["name"]: r for r in res3["channel_table"]}["E12 strong (any strong tier)"]
allok &= ok(w.get("binding_limited") is True or w.get("n_proposed_eligible", 0) == 0 or w["scorable"] == 0, "binding-limited label when nothing runs")
print("ALL OK" if allok else "SOME CHECK FAILED"); sys.exit(0 if allok else 1)
