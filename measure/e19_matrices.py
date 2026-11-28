"""E19 stage 2b: direct scores for ANY in-scope pair (needed by the direct-dissimilarity contradiction rule). Rows = the port's instrumented-scope functions (joined store fids), columns = the 230
chocolate-doom functions of the screened files, in store-fid order. Saved as <out>/<port>_matrices.npz with arrays: port_fids, ref_fids, G2 (coupling, higher = closer), F0 and F1c (distance, lower = closer;
NaN if either function is under 6 lines), C (mean L1, NaN unless both reached in >= 5 co-replayed demos), L (lesion D, NaN unless both usable). Usage (e11 venv): python e19_matrices.py <port> <out>"""
import sys, argparse, json
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_ids as I, e19_channels as G, e19_channel_c as Cc
import e12_ladder as L
def sub_rows(table_rows, join):  # store fid -> scan row
    fids = sorted(join); return np.array(fids), np.array([join[f] for f in fids])
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("out"); a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    tp, _, _ = L.tables(a.port, "P"); tl, _, _ = L.tables("chocolate-doom", "P")
    pj, _ = I.join(a.port, tp); cj, _ = I.join("chocolate-doom", tl); pf, prow = sub_rows(None, pj); cf, crow = sub_rows(None, cj)
    t, pv, rv, _, _ = G.coupling(a.port); pi = {int(r): k for k, r in enumerate(pv.rows)}; ri = {int(r): k for k, r in enumerate(rv.rows)}
    G2 = np.full((len(pf), len(cf)), np.nan)
    for x, r in enumerate(prow):
        if int(r) not in pi: continue
        for y, c in enumerate(crow):
            if int(c) in ri: G2[x, y] = t[pi[int(r)], ri[int(c)]]
    mats = {}
    for preset in ("F0", "F1c"):
        a_, _, _ = L.tables(a.port, preset); b_, _, _ = L.tables("chocolate-doom", preset); scale = np.sqrt(a_.vectors.shape[1]); M = np.full((len(pf), len(cf)), np.nan)
        ok_p = [x for x, r in enumerate(prow) if a_.loc[r] >= 6]; ok_c = [y for y, c in enumerate(crow) if b_.loc[c] >= 6]
        if ok_p and ok_c:
            Vp = a_.vectors[prow[ok_p]].astype(np.float64); Vc = b_.vectors[crow[ok_c]].astype(np.float64)
            D = np.sqrt(np.maximum((Vp ** 2).sum(1)[:, None] + (Vc ** 2).sum(1)[None, :] - 2 * Vp @ Vc.T, 0)) / scale
            for xi, x in enumerate(ok_p):
                M[x, ok_c] = D[xi]
        mats[preset] = M
    # C
    cfn, cR, cd = Cc.load(Cc.STORE["chocolate-doom"]); pfn, pR, pd_ = Cc.load(Cc.STORE[a.port]); demos = sorted(cd & pd_)
    vec = lambda r: np.log1p(np.array([r.get(d, 0) for d in demos], float)); reach = lambda r: sum(1 for d in demos if r.get(d, 0) > 0)
    C = np.full((len(pf), len(cf)), np.nan)
    for x, f in enumerate(pf):
        if reach(pR.get(int(f), {})) < 5: continue
        vp = vec(pR[int(f)])
        for y, g in enumerate(cf):
            if reach(cR.get(int(g), {})) >= 5: C[x, y] = np.abs(vp - vec(cR[int(g)])).mean()
    np.savez_compressed(out / f"{a.port}_matrices.npz", port_fids=pf, ref_fids=cf, G2=G2, F0=mats["F0"], F1c=mats["F1c"], C=C)
    print("done", a.port, "port", len(pf), "ref", len(cf), "G2 finite", int(np.isfinite(G2).sum()), "C finite", int(np.isfinite(C).sum()), flush=True)
if __name__ == "__main__": main()
