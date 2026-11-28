"""E19 Amendment 3 section D: structure nulls re-derived on the in-scope pool by the same procedure as the data (global transport, then restrict).
Writes <out>/<port>_G2_rewired_sub.npz: port_fids, ref_fids, sub (draws x port x 230) coupling sub-matrices of DRAWS degree-preserving rewired call graphs (seed 205000 + draw), and
<out>/<port>_pairnull_G2_inscope.csv: 20,000 random (port, reference) pairs drawn from the REAL in-scope coupling sub-matrix (seed 204) with port size, for the in-scope bar and median.
Usage (e11 venv): python e19_g2_restricted.py <port> <out> [--draws 10]"""
import sys, csv, argparse
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_ids as I, e19_channels as G
import e12_ladder as L
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("out"); ap.add_argument("--draws", type=int, default=10); a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    mx = np.load("/srv/storage_16tb/projects/doom-e7-work/e19-channels/%s_matrices.npz" % a.port); pf = [int(x) for x in mx["port_fids"]]; cf = [int(x) for x in mx["ref_fids"]]; real = mx["G2"]
    sizes = I.json.load(open(I.MAN[a.port])); sz = {x["fid"]: x["end_line"] - x["line"] + 1 for x in sizes["functions"]}
    rng = np.random.default_rng(204); ii = rng.integers(0, len(pf), 20000); jj = rng.integers(0, len(cf), 20000)
    with open(out / f"{a.port}_pairnull_G2_inscope.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_id", "ref_id", "score", "port_size", "ref_size", "port_reach", "ref_reach"])
        for i, j in zip(ii, jj): w.writerow([pf[i], cf[j], float(real[i, j]), sz[pf[i]], "", "", ""])
    tp, _, _ = L.tables(a.port, "P"); tl, _, _ = L.tables("chocolate-doom", "P"); pj, _ = I.join(a.port, tp); cj, _ = I.join("chocolate-doom", tl)
    prow = np.array([pj[f] for f in pf]); crow = np.array([cj[f] for f in cf]); subs = []
    for d in range(a.draws):
        td, pvd, rvd, _, _ = G.coupling(a.port, rewire=True, rng=np.random.default_rng(205000 + d)); pi = {int(r): k for k, r in enumerate(pvd.rows)}; ri = {int(r): k for k, r in enumerate(rvd.rows)}
        S = np.full((len(pf), len(cf)), np.nan)
        for x, r in enumerate(prow):
            if int(r) not in pi: continue
            for y, c in enumerate(crow):
                if int(c) in ri: S[x, y] = td[pi[int(r)], ri[int(c)]]
        subs.append(S.astype(np.float32)); print("rewired draw", d, flush=True)
    np.savez_compressed(out / f"{a.port}_G2_rewired_sub.npz", port_fids=np.array(pf), ref_fids=np.array(cf), sub=np.stack(subs))
    print("done", a.port)
if __name__ == "__main__": main()
