"""Exploratory robustness check of the lesion-family concordance (Gemini/Claude Amendment 2 reviews): (a) chocolate-only z-scoring (no pooling with the port); (b) classes fitted WITHOUT the per-demo-family
kill-rate columns (fam_*), i.e. intrinsic symptom features only; (c) gore on the 62 kept demos; (d) chance matched on REACH tertile of the true partner; (e) reported with and without hot functions."""
import sys, argparse, re
from pathlib import Path
import numpy as np, pandas as pd
A = "/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/demo/harness/mscreen/analysis"
sys.path.insert(0, A); sys.path.insert(0, str(Path(A).parent))
import e17, e17_hyp as H, lesion_classes as LC
from roles import phenotype
S = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/screen"); R = Path("/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/results/e17")
CFG = {"mochadoom": (S/"jv_v2/jv_phenotypes.sqlite", S/"jv_v2/manifest.json", S/"jv_v2/clean", R/"mocha/name_agree_pairs.csv", R/"e12_choc_pairs/mochadoom_choc_e12_pairs.csv"),
       "gore": (S/"go_phenotypes.sqlite", R/"gore/go_manifest_prefix_stripped.json", S/"go_v2/clean", R/"gore/with_e12_pairs/all_kept/name_agree_pairs.csv", R/"e12_choc_pairs/gore_choc_e12_pairs_stripped.csv")}
key = lambda n: re.sub(r"^[A-Za-z]{1,3}_", "", n).lower()
def wilson(k, n):
    if n == 0: return (float("nan"),) * 2
    p = k / n; z = 1.96; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return (c - h, c + h)
for port, (store, man, clean, pairs, e12p) in CFG.items():
    ns = argparse.Namespace(store=str(store), manifest=str(man), clean_dir=str(clean), out_dir="/tmp/x", B=1, pairs="/nonexistent", arbiter=None, sfs="/nonexistent", choc_clean=str(e17.prep.W/"e14/clean/ch"), choc_db=None, choc_man=None, md_db=None, md_man=None, no_md=True, skip="")
    ctx = e17.load_ctx(ns); M, C = ctx.M, ctx.C
    if port == "gore":
        dig = ctx.digest; keep = [d for d in M.demos if dig[d][2] != "missing" and (dig[d][0] or (dig[d][1] is not None and dig[d][1] >= 2))]; dem = [d for d in keep if d in set(C.demos)]
        M, C = M.subset(demos=dem), C.subset(demos=dem)
    reach = C.reach.groupby("fid").demo.nunique()
    hotc = set(int(f) for f, h in zip(phenotype(C).fids, phenotype(C).hot) if h); hotm = set(int(f) for f, h in zip(phenotype(M).fids, phenotype(M).hot) if h)
    Tc = H.lesion_table_port(C); Tm = H.lesion_table_port(M); dm0 = Tm[(Tm.n_kill >= 1) & (Tm.n_exec >= 3)].copy()
    for variant in ("with fam_ columns (as exploratory), chocolate-only z", "intrinsic features only (no fam_ columns), chocolate-only z"):
        drop = variant.startswith("intrinsic"); Tcc = Tc.drop(columns=[c for c in Tc.columns if c.startswith("fam_")]) if drop else Tc
        det, cols, k, sil = LC.classify(Tcc); dm = dm0.copy(); cols = [c for c in cols if c in dm.columns]
        mu, sd = det[cols].mean(), det[cols].std().replace(0, 1)
        cen = np.array([((det[det.cls == c][cols] - mu) / sd).fillna(0).mean().to_numpy() for c in sorted(det.cls.unique())]); ids = sorted(det.cls.unique())
        X = ((dm[cols] - mu) / sd).fillna(0).to_numpy(); dm["cls"] = [ids[int(np.argmin(((cen - x) ** 2).sum(1)))] for x in X]
        fam = lambda t: {int(f): int(g.cls.value_counts().index[0]) for f, g in t.groupby("fid") if len(g) >= 8}
        fc, fm = fam(det), fam(dm); P = pd.read_csv(pairs); P = P[P.cfid.isin(fc) & P.mfid.isin(fm)].copy(); P["same"] = [fm[int(m)] == fc[int(c)] for m, c in zip(P.mfid, P.cfid)]
        rc = pd.Series({f: reach.get(f, 0) for f in fc}); terc = pd.qcut(rc.rank(method="first"), 3, labels=False); rng = np.random.default_rng(5); chance = []
        pool = {t: [f for f in fc if terc[f] == t] for t in (0, 1, 2)}
        for _ in range(2000):
            m = [fm[int(a)] == fc[int(rng.choice(pool[terc[int(b)]]))] for a, b in zip(P.mfid, P.cfid) if int(b) in terc.index]; chance.append(np.mean(m))
        nh = P[~P.cfid.isin(hotc) & ~P.mfid.isin(hotm)]
        lo, hi = wilson(int(P.same.sum()), len(P))
        print(f"{port} | {variant} | classes {k} | labelled choc {len(fc)}, port {len(fm)}")
        print(f"   name-agree pairs {len(P)}: same family {P.same.mean():.2f} (95% {lo:.2f}-{hi:.2f}); reach-matched chance {np.mean(chance):.2f} (range {np.percentile(chance,2.5):.2f}-{np.percentile(chance,97.5):.2f}); excluding hot functions n={len(nh)} same {nh.same.mean():.2f}")
