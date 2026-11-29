"""E20 donor coverage check, Stage A helper (our code; outcome-free). Host-side top-1 fingerprint (F0, F1c) partner among a donor's functions in the 16 simulation files, for each confirmatory host.
Same distance as measure/e19_matrices.py (Euclid / sqrt(dim); NaN-free only if both functions have >= 6 lines; lower = closer; ties by donor name), but the donor rows are all functions of the donor scan whose file stem is one of the
16 simulation files (the new donors have no screen store, so no instrumented-scope join exists). Raw output goes to a sealed file; nothing is printed except counts.
Usage (e11 venv): python donor_fingerprints.py <confirmatory_hosts.json> <out.json> <donor> [<donor> ...]"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/measure")
import e12_ladder as L
FILES = "p_enemy p_map p_maputl p_sight p_mobj p_user p_pspr p_inter p_doors p_floor p_ceilng p_spec p_switch p_plats p_lights p_telept".split()
def main():
    hosts = json.load(open(sys.argv[1]))["hosts"]; hfile = {h["name"]: h["file"] for h in hosts}; out = {}
    for donor in sys.argv[3:]:
        out[donor] = {}
        for preset in ("F0", "F1c"):
            tp, _, _ = L.tables(donor, preset); tl, _, _ = L.tables("chocolate-doom", preset); scale = np.sqrt(tp.vectors.shape[1])
            hrow = {}
            for i in range(len(tl.name)):
                n = tl.name[i]
                if n in hfile and Path(tl.path[i]).stem == hfile[n] and tl.loc[i] >= 6 and n not in hrow: hrow[n] = i
            drow = [j for j in range(len(tp.name)) if Path(tp.path[j]).stem in FILES and tp.loc[j] >= 6 and str(tp.path[j]).endswith(".c")]
            Vp = tp.vectors[drow].astype(np.float64); res = {}
            for X, i in hrow.items():
                v = tl.vectors[i].astype(np.float64); d = np.sqrt(np.maximum(((Vp - v) ** 2).sum(1), 0)) / scale
                cand = sorted((round(float(d[k]), 12), tp.name[drow[k]], Path(tp.path[drow[k]]).stem) for k in range(len(drow)))
                res[X] = [cand[0][1], cand[0][2]] if cand else None
            out[donor][preset] = res
            print(donor, preset, "hosts scorable", len(res), "donor rows", len(drow), flush=True)
    json.dump(out, open(sys.argv[2], "w"))
if __name__ == "__main__": main()
