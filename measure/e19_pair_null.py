"""E19 pairwise null for the registered 'agrees' bar (preregistration section E): 20,000 random cross-port pairs per port and channel (seed 190), recorded with the information needed to match on
function size (lines) and, for behaviour, reach (demos reached). Channels: G2 (coupling of a random port row and random reference row), C (mean L1 of log1p profiles), L (lesion distance D).
Writes <out>/<port>_pairnull_<channel>.csv (port_id, ref_id, score, port_size, ref_size, port_reach, ref_reach). Usage (e11 venv): python e19_pair_null.py <port> <out>"""
import sys, csv, json, argparse
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
N = 20000; S = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/screen")
def sizes(manifest): return {x["fid"]: x["end_line"] - x["line"] + 1 for x in json.load(open(manifest))["functions"]}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("out"); a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(190)
    # G2: random (port row, ref row) pairs from the coupling matrix of the real graphs
    import e19_channels as G
    t, pv, rv, tp, tl = G.coupling(a.port); ii = rng.integers(0, pv.n, N); jj = rng.integers(0, rv.n, N)
    with open(out / f"{a.port}_pairnull_G2.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_id", "ref_id", "score", "port_size", "ref_size", "port_reach", "ref_reach"])
        for i, j in zip(ii, jj): w.writerow([int(pv.rows[i]), int(rv.rows[j]), float(t[i, j]), int(tp.loc[pv.rows[i]]), int(tl.loc[rv.rows[j]]), "", ""])
    # C: profile distances between random port and reference functions reached in >= 5 demos
    import e19_channel_c as Cc
    cfn, cR, cd = Cc.load(Cc.STORE["chocolate-doom"]); pfn, pR, pd_ = Cc.load(Cc.STORE[a.port]); demos = sorted(cd & pd_)
    vec = lambda r: np.log1p(np.array([r.get(d, 0) for d in demos], float)); reach = lambda r: sum(1 for d in demos if r.get(d, 0) > 0)
    cids = [f for f in cfn if reach(cR.get(f, {})) >= 5]; pids = [f for f in pfn if reach(pR.get(f, {})) >= 5]
    P = np.array([vec(cR[f]) for f in cids]); Q = np.array([vec(pR[f]) for f in pids])
    mp = {"mochadoong": None}
    man = {"mochadoom": S / "jv_v2/manifest.json", "gore": S / "go_v2/manifest.json", "managed-doom": S / "md_v2/manifest.json", "prboom-plus": S / "pb_v2/manifest.json"}[a.port]; sp, sc = sizes(man), sizes(S / "choc_v2/manifest.json")
    ii = rng.integers(0, len(pids), N); jj = rng.integers(0, len(cids), N)
    with open(out / f"{a.port}_pairnull_C.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_id", "ref_id", "score", "port_size", "ref_size", "port_reach", "ref_reach"])
        for i, j in zip(ii, jj): w.writerow([pids[i], cids[j], float(np.abs(Q[i] - P[j]).mean()), sp.get(pids[i], ""), sc.get(cids[j], ""), reach(pR[pids[i]]), reach(cR[cids[j]])])
    print("done", a.port)
if __name__ == "__main__" and not (len(sys.argv) > 3 and sys.argv[3] == "--lesion"): main()

def lesion_null(port, out, n=N):
    """L: lesion distance D between random usable port functions and random usable chocolate-doom functions (same construction as e19_channel_l.py); appends <port>_pairnull_L.csv."""
    import argparse as ap_, sys as sys_, json as js
    sys_.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
    import e19_channel_l as Ll
    from roles import phenotype, dist
    from tests import usable, tmax
    store, man, clean = Ll.CFG[port]
    ns = ap_.Namespace(store=str(store), manifest=str(man), clean_dir=str(clean), out_dir=str(out), B=1, pairs="/nonexistent", arbiter=None, sfs="/nonexistent", choc_clean=str(Ll.e17.prep.W / "e14/clean/ch"), choc_db=None, choc_man=None, md_db=None, md_man=None, no_md=True, skip="")
    ctx = Ll.e17.load_ctx(ns); M, C = ctx.M, ctx.C; demos = [d for d in M.demos if d in set(C.demos)]
    if port == "gore": dig = ctx.digest; demos = [d for d in demos if dig[d][2] != "missing" and (dig[d][0] or (dig[d][1] is not None and dig[d][1] >= 2))]
    M, C = M.subset(demos=demos), C.subset(demos=demos); phM, phC = phenotype(M), phenotype(C); pool = np.array(sorted(int(x) for x in ctx.pool)); T = tmax(phM, phC)
    iq = np.where(usable(phM))[0]; pm = {int(f): i for i, f in enumerate(phC.fids)}; ip = np.array([pm[f] for f in pool if f in pm]); sa, sb = phM.sub(iq), phC.sub(ip)
    D = dist(sa, sb, T); rng = np.random.default_rng(190); ii = rng.integers(0, sa.n, n); jj = rng.integers(0, sb.n, n)
    man_ = {"mochadoom": S / "jv_v2/manifest.json", "gore": S / "go_v2/manifest.json", "managed-doom": S / "md_v2/manifest.json", "prboom-plus": S / "pb_v2/manifest.json"}[port]; sp, sc = sizes(man_), sizes(S / "choc_v2/manifest.json")
    reach = lambda P_, f: int(P_.reach[P_.reach.fid == f].demo.nunique())
    with open(Path(out) / f"{port}_pairnull_L.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_id", "ref_id", "score", "port_size", "ref_size", "port_reach", "ref_reach"])
        for i, j in zip(ii, jj): pf, rf = int(sa.fids[i]), int(sb.fids[j]); w.writerow([pf, rf, float(D[i, j]), sp.get(pf, ""), sc.get(rf, ""), reach(M, pf), reach(C, rf)])
    print("done L", port)
if __name__ == "__main__" and len(sys.argv) > 3 and sys.argv[3] == "--lesion": lesion_null(sys.argv[1], sys.argv[2])
