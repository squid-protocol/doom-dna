"""E19 channel F (structure-lens and portable fingerprint distances), reference chocolate-doom (preregistration section E; Amendment 1 sections B and F).
Presets F0 (structure lens) and F1c (portable, composition, rank-normalised): the headline emission rule of E12 (FDR 0.01, ratio 0.8, pooled K=25) is NOT re-applied here;
this script records, for every eligible port function (>= 6 lines), its 5 nearest reference functions (>= 6 lines) by the twin search's distance (euclidean / sqrt(dim)), and the
decoy null at the same ranks: the target vectors with each feature shuffled independently within archetype strata (the engine's own decoy, seeds 0..24 as in E12 K=25).
Usage (e11 venv): python e19_channel_f.py <port> <out_dir> [--k 25]"""
import sys, csv, argparse, hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/gene-view/measure")
sys.path.insert(0, "/srv/storage_16tb/projects/structural-fingerprint-scanner/src"); sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e7-three-trees/measure")
import e12_ladder as L
from structural_fingerprint import twins as TW
REF = "chocolate-doom"; MIN_LOC = 6
def top5(q, t, block=1024):
    scale = np.sqrt(q.shape[1]); tf = t.astype(np.float32, copy=False); tn = (tf * tf).sum(1); idx = np.zeros((len(q), 5), np.int64); val = np.zeros((len(q), 5))
    for s in range(0, len(q), block):
        qb = q[s:s + block].astype(np.float32, copy=False); dd = (qb * qb).sum(1)[:, None] + tn[None, :] - 2.0 * (qb @ tf.T); np.maximum(dd, 0.0, out=dd)
        part = np.argpartition(dd, 4, axis=1)[:, :5]; pv = np.take_along_axis(dd, part, 1); o = np.argsort(pv, axis=1)
        idx[s:s + block] = np.take_along_axis(part, o, 1); val[s:s + block] = np.sqrt(np.take_along_axis(pv, o, 1)) / scale
    return idx, val
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("out"); ap.add_argument("--k", type=int, default=25); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for preset in ("F0", "F1c"):
        tp, _, _ = L.tables(a.port, preset); tl, _, _ = L.tables(REF, preset)
        qm = np.flatnonzero(tp.loc >= MIN_LOC); tm = np.flatnonzero(tl.loc >= MIN_LOC); qv, tv = tp.vectors[qm], tl.vectors[tm]
        idx, val = top5(qv, tv)
        with open(out / f"{a.port}_{preset}_top5.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["port_row", "port_name", "port_loc", "rank", "ref_row", "ref_name", "distance"])
            for i, qi in enumerate(qm):
                for r in range(5): ri = int(tm[idx[i, r]]); w.writerow([int(qi), tp.name[qi], int(tp.loc[qi]), r + 1, ri, tl.name[ri], float(val[i, r])])
        with open(out / f"{a.port}_{preset}_null.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["draw", "port_row", "rank", "distance"])
            for d in range(a.k):
                dec = TW._decoy(tv, tl.archetype[tm], f"{tp.repo}\0{tl.repo}\0{d}"); _, vd = top5(qv, dec)
                for i, qi in enumerate(qm):
                    for r in range(5): w.writerow([d, int(qi), r + 1, float(vd[i, r])])
        print(a.port, preset, "queries", len(qm), "targets", len(tm), flush=True)
if __name__ == "__main__": main()
