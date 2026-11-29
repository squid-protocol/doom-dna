"""E19 M10 family labels (Amendment 2 section B). Vocabulary: chocolate-doom's lesion classes, k-means (lesion_classes.classify, seed 0) over the per-lesion effect table (e17_hyp.lesion_table_port, shift lesions
excluded) on INTRINSIC symptom features only (the fam_* per-demo-family kill-rate columns dropped); standardised on chocolate-doom's lesions only; a port lesion goes to the nearest chocolate centroid and is unassigned
beyond the 95th percentile of chocolate lesions' distance to their own centroid. A function's family = its most frequent class among its assigned classified lesions (killed on >= 1 demo, run on >= 3), labelled only with
>= 8 such lesions; ties: larger sum of (n_kill / n_exec) over that class's lesions, then lower class id. Also: dominant share, the top two classes, bootstrap-over-lesions stability (200 resamples here, seed 195)."""
import sys
import numpy as np, pandas as pd
A = "/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/demo/harness/mscreen/analysis"
sys.path.insert(0, A); sys.path.insert(0, A.rsplit("/", 1)[0])
def dominant(g_cls, g_ratio, ids_order=None):
    """g_cls: class per classified lesion; g_ratio: n_kill / n_exec per lesion. Returns (dominant class, share, top2, stability inputs)."""
    cnt = {}
    for c, r in zip(g_cls, g_ratio): n_, s_ = cnt.get(c, (0, 0.0)); cnt[c] = (n_ + 1, s_ + r)
    ranked = sorted(cnt.items(), key=lambda kv: (-kv[1][0], -kv[1][1], kv[0])); dom = ranked[0][0]; share = ranked[0][1][0] / len(g_cls)
    top2 = [c for c, _ in ranked[:2]]; share2 = (ranked[1][1][0] / len(g_cls)) if len(ranked) > 1 else 0.0; return dom, share, top2, share2
def build(C, M, minl=8, seed=195):
    import e17_hyp as H, lesion_classes as LC
    Tc = H.lesion_table_port(C); Tc = Tc.drop(columns=[c for c in Tc.columns if c.startswith("fam_")]); det, cols, k, sil = LC.classify(Tc)
    Tm = H.lesion_table_port(M); dm = Tm[(Tm.n_kill >= 1) & (Tm.n_exec >= 3)].copy(); cols = [c for c in cols if c in dm.columns]
    mu, sd = det[cols].mean(), det[cols].std().replace(0, 1); ids = sorted(det.cls.unique())
    Zc = ((det[cols] - mu) / sd).fillna(0).to_numpy(); cen = np.array([Zc[(det.cls == c).to_numpy()].mean(0) for c in ids])
    own = np.sqrt(((Zc - cen[[ids.index(c) for c in det.cls]]) ** 2).sum(1)); cap = float(np.percentile(own, 95))
    Zm = ((dm[cols] - mu) / sd).fillna(0).to_numpy(); d = np.sqrt(((Zm[:, None, :] - cen[None]) ** 2).sum(2)); idx = d.argmin(1); dm["cls"] = [ids[i] for i in idx]; dm["assigned"] = d.min(1) <= cap
    det["ratio"] = det.n_kill / det.n_exec; dm["ratio"] = dm.n_kill / dm.n_exec; rng = np.random.default_rng(seed)
    def labels(table, assigned_only):
        out = {}
        for f, g in table.groupby("fid"):
            if assigned_only: g = g[g.assigned]
            if len(g) < minl: continue
            dom, share, top2, share2 = dominant(list(g.cls), list(g.ratio)); cl, ra = np.array(g.cls), np.array(g.ratio)
            stab = np.mean([dominant(list(cl[i]), list(ra[i]))[0] == dom for i in (rng.integers(0, len(g), len(g)) for _ in range(200))])
            out[int(f)] = dict(family=int(dom), share=float(share), share2=float(share2), top2=[int(x) for x in top2], n=int(len(g)), stability=float(stab))
        return out
    det["assigned"] = True
    return labels(det, False), labels(dm, True), dict(classes=int(k), unassigned_share=float(1 - dm.assigned.mean()), port_lesions=int(len(dm)), cap=cap)
