"""Exploratory: do name-agree and structure-tier pairs sit in the same lesion family? Family of a function = the dominant class among its classified lesions (>= 8), classes = chocolate-doom's
k-means classes (lesion_classes.classify, seed 0); port lesions are assigned to the nearest chocolate class centroid in the shared z-scored space. Null: partner shuffled within the same
chocolate-class base rates (random pairs among labelled functions), 2000 draws. Descriptive; not registered."""
import sys, argparse, json
from pathlib import Path
import numpy as np, pandas as pd
A = "/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/demo/harness/mscreen/analysis"
sys.path.insert(0, A); sys.path.insert(0, str(Path(A).parent))
import e17, e17_hyp as H, lesion_classes as LC
S = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/screen"); R = Path("/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/results/e17")
CFG = {"mochadoom": (S/"jv_v2/jv_phenotypes.sqlite", S/"jv_v2/manifest.json", S/"jv_v2/clean", R/"mocha/name_agree_pairs.csv"),
       "gore": (S/"go_phenotypes.sqlite", R/"gore/go_manifest_prefix_stripped.json", S/"go_v2/clean", R/"gore/with_e12_pairs/all_kept/name_agree_pairs.csv")}
rng = np.random.default_rng(5)
for port, (store, man, clean, pairs) in CFG.items():
    ns = argparse.Namespace(store=str(store), manifest=str(man), clean_dir=str(clean), out_dir="/tmp/x", B=1, pairs="/nonexistent", arbiter=None, sfs="/nonexistent", choc_clean=str(e17.prep.W/"e14/clean/ch"), choc_db=None, choc_man=None, md_db=None, md_man=None, no_md=True, skip="")
    ctx = e17.load_ctx(ns); M, C = ctx.M, ctx.C
    Tc = H.lesion_table_port(C); det, cols, k, sil = LC.classify(Tc); Tm = H.lesion_table_port(M); dm = Tm[(Tm.n_kill >= 1) & (Tm.n_exec >= 3)].copy()
    cols = [c for c in cols if c in dm.columns]; both = pd.concat([det[cols], dm[cols]]); mu, sd = both.mean(), both.std().replace(0, 1)
    cen = np.array([((det[det.cls == c][cols] - mu) / sd).fillna(0).mean().to_numpy() for c in sorted(det.cls.unique())]); ids = sorted(det.cls.unique())
    X = ((dm[cols] - mu) / sd).fillna(0).to_numpy(); dm["cls"] = [ids[int(np.argmin(((cen - x) ** 2).sum(1)))] for x in X]
    def fam(table):
        out = {}
        for f, g in table.groupby("fid"):
            if len(g) >= 8: out[int(f)] = int(g.cls.value_counts().index[0])
        return out
    fc, fm = fam(det), fam(dm)
    P = pd.read_csv(pairs); P = P[P.cfid.isin(fc) & P.mfid.isin(fm)].copy(); P["tier"] = P.tier.fillna("")
    same = lambda d: np.mean([fm[int(m)] == fc[int(c)] for m, c in zip(d.mfid, d.cfid)]) if len(d) else float("nan")
    cl = np.array(list(fc.values())); ml = np.array([fm[int(m)] for m in P.mfid])
    null = np.mean([np.mean(ml == rng.permutation(cl)[:len(ml)]) for _ in range(2000)]) if len(ml) else float("nan")
    withtier = P[P.tier != ""]; notier = P[P.tier == ""]
    print(f"{port}: chocolate classes {k}; labelled functions: choc {len(fc)}, {port} {len(fm)}; name-agree pairs with both labelled {len(P)}")
    print(f"   same dominant family: all name-agree {same(P):.2f} (chance {null:.2f}); name-agree AND an E12 structure tier {same(withtier):.2f} (n={len(withtier)}); name-agree with no tier {same(notier):.2f} (n={len(notier)})")

    # structure tiers regardless of names
    pf = Path("/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/results/e17/e12_choc_pairs") / ("mochadoom_choc_e12_pairs.csv" if port == "mochadoom" else "gore_choc_e12_pairs_stripped.csv")
    E = pd.read_csv(pf); nm = lambda f: {r["name"]: int(r["fid"]) for _, r in f.iterrows() if (f["name"] == r["name"]).sum() == 1}
    pm, cm = nm(ctx.fM), nm(ctx.fC); import re
    key = lambda n: re.sub(r"^[A-Za-z]{1,3}_", "", n).lower()
    E["m"] = E.port_name.map(pm); E["c"] = E.ref_name.map(cm); E = E.dropna(subset=["m", "c"]); E = E[E.m.astype(int).isin(fm) & E.c.astype(int).isin(fc)]
    E["same"] = [fm[int(m)] == fc[int(c)] for m, c in zip(E.m, E.c)]; E["namesame"] = [key(a) == key(b) for a, b in zip(E.port_name, E.ref_name)]
    print(f"   structure-tier pairs with both labelled: {len(E)} (chance {null:.2f})")
    for t, g in E.groupby("tier"): print(f"      tier {t:6} n={len(g):3} same family {g.same.mean():.2f}   | names equal: n={int(g.namesame.sum())} {g[g.namesame].same.mean() if g.namesame.any() else float('nan'):.2f}; names differ: n={int((~g.namesame).sum())} {g[~g.namesame].same.mean() if (~g.namesame).any() else float('nan'):.2f}")
    g = E[~E.namesame]; print(f"   ALL structure pairs where the names DIFFER: n={len(g)}, same family {g.same.mean() if len(g) else float('nan'):.2f}")
