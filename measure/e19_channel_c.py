"""E19 channel C (clean call-count profile), reference chocolate-doom, instrumented scope (preregistration section E; Amendment 1 sections B and F).
Score = mean over co-replayed demos of |log1p(entries_port) - log1p(entries_ref)| (the registered raw L1); a function needs entries > 0 in at least 5 co-replayed demos
to be scorable; the candidate pool is the reference functions that are likewise reached in at least 5 demos. Lower distance = closer; the CSV 'score' is the distance.
Null (clarification of Amendment 1 section B): the port function's demo profile is permuted across demos independently per function (DRAWS draws, seed 191), which keeps its
counts and breaks the alignment with the demos; rank 1..5 distances are recorded per function per draw.
Usage (e11 venv): python e19_channel_c.py <port> <out_dir> [--draws 200]   port in {mochadoom, gore, managed-doom, prboom-plus}"""
import sys, csv, argparse, sqlite3
from pathlib import Path
import numpy as np
S = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/screen")
STORE = {"mochadoom": S / "jv_v2/jv_phenotypes.sqlite", "gore": S / "go_phenotypes.sqlite", "managed-doom": S / "md_phenotypes.sqlite", "prboom-plus": S / "pb_phenotypes.sqlite", "chocolate-doom": S / "choc_phenotypes.sqlite"}
def load(path):
    c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    fn = {f: (n, file) for f, n, file in c.execute("select fid, name, file from functions")}; R = {}
    for d, f, e in c.execute("select demo, fid, entries from reach"): R.setdefault(f, {})[d] = e
    return fn, R, {d for (d,) in c.execute("select distinct demo from reach")}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("out"); ap.add_argument("--draws", type=int, default=200); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cfn, cR, cd = load(STORE["chocolate-doom"]); pfn, pR, pd_ = load(STORE[a.port]); demos = sorted(cd & pd_)
    vec = lambda r: np.log1p(np.array([r.get(d, 0) for d in demos], float)); reach = lambda r: sum(1 for d in demos if r.get(d, 0) > 0)
    cids = [f for f in cfn if reach(cR.get(f, {})) >= 5]; P = np.array([vec(cR[f]) for f in cids])
    pids = [f for f in pfn if reach(pR.get(f, {})) >= 5]; Q = np.array([vec(pR[f]) for f in pids])
    print(a.port, "demos", len(demos), "port scorable", len(pids), "of", len(pfn), "| reference pool", len(cids), "of", len(cfn))
    dist = lambda X: np.abs(X[:, None, :] - P[None, :, :]).mean(2)
    def top5(Dm): idx = np.argsort(Dm, axis=1)[:, :5]; return idx, np.take_along_axis(Dm, idx, axis=1)
    idx, val = top5(dist(Q))
    with open(out / f"{a.port}_C_top5.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_fid", "port_name", "rank", "ref_fid", "ref_name", "distance"])
        for i, pf in enumerate(pids):
            for r in range(5): w.writerow([pf, pfn[pf][0], r + 1, cids[idx[i, r]], cfn[cids[idx[i, r]]][0], float(val[i, r])])
    rng = np.random.default_rng(191)
    with open(out / f"{a.port}_C_null.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["draw", "port_fid", "rank", "distance"])
        for d in range(a.draws):
            Qd = rng.permuted(Q, axis=1); _, vd = top5(dist(Qd))
            for i, pf in enumerate(pids):
                for r in range(5): w.writerow([d, pf, r + 1, float(vd[i, r])])
    print("done", a.port)
if __name__ == "__main__": main()
