"""E19 per-channel candidate scores (preregistration/E19_TWIN_ASSEMBLY.md section D0 and Amendment 1 section F). Reference: chocolate-doom.
This file implements the STRUCTURE (G2) and NAME (N) channels. For each port function: the top-5 reference candidates with scores, and nulls.
Null implementation (clarification of Amendment 1 section B): permuting reference labels cannot change the rank-r scores of a fixed score matrix, so the
structure null is the registered degree-preserving rewired call graph (E12's rewiring, DRAWS draws, observed range reported), per port function and rank.
Usage (e11 venv): python e19_channels.py <port> <out_dir> [--draws 10]
Writes <out_dir>/<port>_G2_top5.csv (port_row, port_name, port_loc, rank, ref_row, ref_name, score) and <port>_G2_null.csv (draw, port_row, rank, score),
and <port>_N.csv (port_row, port_name, ref_row, ref_name) for unique prefix-stripped name equality."""
import sys, re, argparse, csv
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/gene-view/measure")
sys.path.insert(0, "/srv/storage_16tb/projects/structural-fingerprint-scanner/src"); sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e7-three-trees/measure")
import e12_ladder as L
from structural_fingerprint import blind as BL
bp = L.bp
REF = "chocolate-doom"; TOPK = 5

def coupling(port, rewire=False, rng=None):
    tp, ref, sc = L.tables(port, "P"); tl, _, scl = L.tables(REF, "P"); pv = BL.blind_view(tp); rv = BL.blind_view(tl)
    if rewire: pv = BL.rewired(pv, rng)
    na = len(ref.archetype_names); hp = BL.hop_matrix(pv, bp.hop_cap); hr = BL.hop_matrix(rv, bp.hop_cap)
    xp = BL.descriptors(pv, na, True, True, None, bp.geometry_only); xr = BL.descriptors(rv, na, True, True, None, bp.geometry_only)
    m = BL._sqdist(xp, xr); m = m / (m.max() or 1.0)
    return BL.fused_gw(m, hp, hr, bp.alpha, bp.epsilon, bp.outer), pv, rv, tp, tl

def topk_rows(t, k=TOPK):
    idx = np.argsort(-t, axis=1)[:, :k]; return idx, np.take_along_axis(t, idx, axis=1)

def strip(n): return re.sub(r"^[A-Za-z]{1,3}_", "", n.split(".")[-1]).lower()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("out"); ap.add_argument("--draws", type=int, default=10); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    t, pv, rv, tp, tl = coupling(a.port)
    idx, val = topk_rows(t)
    with open(out / f"{a.port}_G2_top5.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_row", "port_name", "port_loc", "rank", "ref_row", "ref_name", "score"])
        for i in range(pv.n):
            pr = int(pv.rows[i])
            for r in range(TOPK): rr = int(rv.rows[idx[i, r]]); w.writerow([pr, tp.name[pr], int(tp.loc[pr]), r + 1, rr, tl.name[rr], float(val[i, r])])
    with open(out / f"{a.port}_G2_null.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["draw", "port_row", "rank", "score"])
        for d in range(a.draws):
            td, pvd, _, _, _ = coupling(a.port, rewire=True, rng=np.random.default_rng(1000 + d)); _, vd = topk_rows(td)
            for i in range(pvd.n):
                for r in range(TOPK): w.writerow([d, int(pvd.rows[i]), r + 1, float(vd[i, r])])
            print("null draw", d, flush=True)
    keys = {}
    for j in range(len(tl.name)): keys.setdefault(strip(tl.name[j]), []).append(j)
    pk = {}
    for i in range(len(tp.name)): pk.setdefault(strip(tp.name[i]), []).append(i)
    with open(out / f"{a.port}_N.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_row", "port_name", "ref_row", "ref_name"])
        for k, ii in pk.items():
            if len(ii) == 1 and len(keys.get(k, [])) == 1 and len(k) > 3: w.writerow([ii[0], tp.name[ii[0]], keys[k][0], tl.name[keys[k][0]]])
    print("done", a.port, "blind-view rows", pv.n, "ref rows", rv.n)
if __name__ == "__main__": main()
