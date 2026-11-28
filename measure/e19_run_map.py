"""E19 stage 3: the registered view, run per port and per configuration ('full' = N, F, G2, C, L; 'c_only' = N, F, G2, C; 'behaviour_blind' = N, F, G2), instrumented scope.
Writes <out>/<port>_<config>_functions.csv (one row per in-scope port function: partner, a, c, state, channel states, intra-family conflicts) and <out>/<port>_<config>_summary.json
(the a x c grid, the state counts, out-of-scope partner counts). Registered quantities only (E19_TWIN_ASSEMBLY.md sections E, F, G M2); no curve, no nulls, no Amendment layers in this stage.
Usage (e11 venv): python e19_run_map.py <out_dir> [port ...]"""
import sys, csv, json
from pathlib import Path
from collections import Counter
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD
def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); ports = sys.argv[2:] or ["gore", "mochadoom", "managed-doom", "prboom-plus"]
    for p in ports:
        d = DD.PortData(p)
        for config in ("full", "c_only", "behaviour_blind"):
            chs = d.channels(config); g, per = ST.grid(chs, d.pf)
            with open(out / f"{p}_{config}_functions.csv", "w", newline="") as f:
                w = csv.writer(f); w.writerow(["port_fid", "name", "size", "reach", "partner", "partner_in_scope", "a", "c", "state", "intra_family", "channel_states"])
                for i in d.pf:
                    ev, st = per[i]
                    w.writerow([i, d.name[i], d.size[i], d.reach[i], "" if ev is None else ev.j, "" if ev is None else int(ev.j >= 0), "" if ev is None else ev.a, "" if ev is None else ev.c, st,
                                "" if ev is None else "|".join(ev.intra_family), "" if ev is None else json.dumps(ev.channel_states, sort_keys=True)])
            sc = Counter(st for _, st in per.values())
            json.dump(dict(port=p, config=config, functions=len(d.pf), grid={f"{a},{c}": n for (a, c), n in sorted(g.items())}, states=dict(sc),
                           partner_out_of_scope=sum(1 for ev, _ in per.values() if ev is not None and ev.j < 0), no_partner=sum(1 for ev, _ in per.values() if ev is None)),
                      open(out / f"{p}_{config}_summary.json", "w"), indent=1)
            print(p, config, dict(sc), flush=True)
if __name__ == "__main__": main()
