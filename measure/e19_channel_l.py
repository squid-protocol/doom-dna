"""E19 channel L (lesion phenotype distance D, E15 definition), reference chocolate-doom, instrumented scope (preregistration section E; Amendment 1 sections B and F).
Reuses the frozen E17 analysis loaders and distance (demo/harness/mscreen/analysis: roles.phenotype, roles.dist, tests.usable, tests.tmax) unchanged. Candidate pool: chocolate-doom
functions usable under the E15 masks; port functions: usable (eligible, not hot, not inert). Lower D = closer; the CSV 'distance' is D.
Demos: the demos common to the port and chocolate-doom; for gore, the 62 kept by the E17 wrapper (identical clean digest, or first divergence at tic >= 2).
Null (clarification of Amendment 1 section B): per draw, each port function keeps its own descriptor parts but they are scrambled apart: its kill-fraction row is permuted across demos
(observed mask permuted jointly), its median log-tick is replaced by that of a random other port function, its failure-class mix by that of another random port function (seed 192+draw).
That breaks the link between a function and its signature while keeping the marginals. Usage (e11 venv): python e19_channel_l.py <port> <out_dir> [--draws 100]"""
import sys, csv, argparse, copy, types
from pathlib import Path
import numpy as np
A = "/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/demo/harness/mscreen/analysis"
sys.path.insert(0, A); sys.path.insert(0, str(Path(A).parent))
import e17
from roles import phenotype, dist
from tests import usable, tmax
S = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/screen")
CFG = {"mochadoom": (S / "jv_v2/jv_phenotypes.sqlite", S / "jv_v2/manifest.json", S / "jv_v2/clean"),
       "gore": (S / "go_phenotypes.sqlite", Path("/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/results/e17/gore/go_manifest_prefix_stripped.json"), S / "go_v2/clean"),
       "managed-doom": (S / "md_phenotypes.sqlite", S / "md_v2/manifest.json", S / "md_v2/clean"),
       "prboom-plus": (S / "pb_phenotypes.sqlite", S / "pb_v2/manifest.json", S / "pb_v2/clean")}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("out"); ap.add_argument("--draws", type=int, default=100); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); store, man, clean = CFG[a.port]
    ns = argparse.Namespace(store=str(store), manifest=str(man), clean_dir=str(clean), out_dir=str(out), B=1, pairs="/nonexistent", arbiter=None, sfs="/nonexistent", choc_clean=str(e17.prep.W / "e14/clean/ch"), choc_db=None, choc_man=None, md_db=None, md_man=None, no_md=True, skip="")
    ctx = e17.load_ctx(ns); M, C = ctx.M, ctx.C
    demos = [d for d in M.demos if d in set(C.demos)]
    if a.port == "gore":
        dig = ctx.digest; demos = [d for d in demos if dig[d][2] != "missing" and (dig[d][0] or (dig[d][1] is not None and dig[d][1] >= 2))]
    M, C = M.subset(demos=demos), C.subset(demos=demos)
    phM, phC = phenotype(M), phenotype(C); pool = np.array(sorted(int(x) for x in ctx.pool)); T = tmax(phM, phC)
    iq = np.where(usable(phM))[0]; pm = {int(f): i for i, f in enumerate(phC.fids)}; ip = np.array([pm[f] for f in pool if f in pm])
    sa, sb = phM.sub(iq), phC.sub(ip)
    print(a.port, "demos", len(demos), "port usable", sa.n, "reference pool", sb.n, flush=True)
    names = lambda man_: {x["fid"]: x["name"] for x in __import__("json").load(open(man_))["functions"]}
    nm, nc = names(man), names(str(S / "choc_v2/manifest.json"))
    D = dist(sa, sb, T); idx = np.argsort(D, axis=1)[:, :5]; val = np.take_along_axis(D, idx, axis=1)
    with open(out / f"{a.port}_L_top5.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_fid", "port_name", "rank", "ref_fid", "ref_name", "distance"])
        for i in range(sa.n):
            for r in range(5): rf = int(sb.fids[idx[i, r]]); w.writerow([int(sa.fids[i]), nm.get(int(sa.fids[i]), ""), r + 1, rf, nc.get(rf, ""), float(val[i, r])])
    with open(out / f"{a.port}_L_null.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["draw", "port_fid", "rank", "distance"])
        for d in range(a.draws):
            rng = np.random.default_rng(192 + d); n = sa.n; Fp = sa.F.copy()
            for i in range(n): Fp[i] = Fp[i][rng.permutation(Fp.shape[1])]
            sc = type(sa)(sa.fids, Fp, sa.tic[rng.permutation(n)], sa.cls[rng.permutation(n)], sa.ninf)
            Dn = dist(sc, sb, T); vn = np.sort(Dn, axis=1)[:, :5]
            for i in range(n):
                for r in range(5): w.writerow([d, int(sa.fids[i]), r + 1, float(vn[i, r])])
    print("done", a.port)
if __name__ == "__main__": main()
