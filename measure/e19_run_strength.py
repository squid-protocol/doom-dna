"""Runner for e19_strength: per port, configuration and variant; writes <out>/<port>_<config>_<variant>_strength.csv and strength_summary.json. Usage (e11 venv): python e19_run_strength.py <out> [port ...]"""
import sys, csv, json
from pathlib import Path
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_data as DD, e19_variants as V, e19_strength as SG
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); ports = sys.argv[2:] or ["gore", "mochadoom", "managed-doom", "prboom-plus"]; res = {}
for p in ports:
    base = DD.PortData(p); v = V.Variants(base, DD.D / f"{p}_pairnull_G2_inscope.csv")
    for var in V.VARIANTS:
        st = SG.Strength(v, var)
        for config in ("full", "behaviour_blind"):
            rows, summ = SG.analyse(v, config, var, st); res[f"{p}|{config}|{var}"] = summ
            with open(out / f"{p}_{config}_{var}_strength.csv", "w", newline="") as f:
                w = csv.writer(f); w.writerow(["port_fid", "name", "state_j*", "j*", "j_S+", "j_E", "S+(j*)", "D-(j*)", "E(j*)", "null_band_95", "tier"]); w.writerows(rows)
            print(p, config, var, summ["tiers"], flush=True)
json.dump(res, open(out / "strength_summary.json", "w"), indent=1)
