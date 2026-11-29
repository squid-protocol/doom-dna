"""E19 stage 2b (lesions): D for every usable port function x usable chocolate-doom function in the instrumented scope; <out>/<port>_L.npz with port_fids, ref_fids, L (NaN unless both usable). Same construction as e19_channel_l.py."""
import sys, argparse
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_channel_l as Ll
from roles import phenotype, dist
from tests import usable, tmax
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("port"); ap.add_argument("out"); a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    store, man, clean = Ll.CFG[a.port]
    ns = argparse.Namespace(store=str(store), manifest=str(man), clean_dir=str(clean), out_dir=str(out), B=1, pairs="/nonexistent", arbiter=None, sfs="/nonexistent", choc_clean=str(Ll.e17.prep.W / "e14/clean/ch"), choc_db=None, choc_man=None, md_db=None, md_man=None, no_md=True, skip="")
    ctx = Ll.e17.load_ctx(ns); M, C = ctx.M, ctx.C; demos = [d for d in M.demos if d in set(C.demos)]
    if a.port == "gore": dig = ctx.digest; demos = [d for d in demos if dig[d][2] != "missing" and (dig[d][0] or (dig[d][1] is not None and dig[d][1] >= 2))]
    M, C = M.subset(demos=demos), C.subset(demos=demos); phM, phC = phenotype(M), phenotype(C); pool = np.array(sorted(int(x) for x in ctx.pool)); T = tmax(phM, phC)
    iq = np.where(usable(phM))[0]; pm = {int(f): i for i, f in enumerate(phC.fids)}; ip = np.array([pm[f] for f in pool if f in pm]); sa, sb = phM.sub(iq), phC.sub(ip)
    D = dist(sa, sb, T); np.savez_compressed(out / f"{a.port}_L.npz", port_fids=sa.fids.astype(int), ref_fids=sb.fids.astype(int), L=D)
    print("done", a.port, D.shape)
if __name__ == "__main__": main()
