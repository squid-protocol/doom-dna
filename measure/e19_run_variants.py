"""E19 Amendment 3 runner: for each port and configuration ('full', 'behaviour_blind') and each variant S0, S1, S3, S5, S6: the state breakdown and the per-function table, plus the reports
Amendment 3 section D requires of this stage: out-of-scope claim shares for names, fingerprints and structure; the states inside and outside the 'has an out-of-scope static claim' stratum;
structure's in-scope agreements and contradictions split into globally-top-1 versus forced-fallback; structure contradictions split by whether the rival hit is visible to behaviour; unjoined counts.
Usage (e11 venv): python e19_run_variants.py <out_dir> <inscope_null_dir> [port ...]   (graded strengths, M1 to M10 are later stages)"""
import sys, csv, json
from pathlib import Path
from collections import Counter
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD, e19_variants as V, e19_ids as I
def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); nd = Path(sys.argv[2]); ports = sys.argv[3:] or ["gore", "mochadoom", "managed-doom", "prboom-plus"]; res = {}
    for p in ports:
        base = DD.PortData(p); v = V.Variants(base, nd / f"{p}_pairnull_G2_inscope.csv"); total = len(json.load(open(I.MAN[p]))["functions"])
        oos = lambda f: dict(N=any(j < 0 for j in base.N.get(f, ())), F=any(j < 0 for j in base.F.get(f, ())), G2=bool(base.top["G2"].get(f)) and base.top["G2"][f][0][1] < 0)
        flags = {f: oos(f) for f in base.pf}; has_oos = {f: any(flags[f].values()) for f in base.pf}
        rep = dict(port=p, instrumented_total=total, joined=len(base.pf), unjoined=total - len(base.pf), out_of_scope_share={k: float(sum(flags[f][k] for f in base.pf)) / len(base.pf) for k in ("N", "F", "G2")},
                   any_out_of_scope_claim=float(sum(has_oos.values())) / len(base.pf))
        for config in ("full", "behaviour_blind"):
            for var in V.VARIANTS:
                chs, per = v.run(config, var); sc = Counter(st for _, st in per.values())
                inside = Counter(st for f, (_, st) in per.items() if has_oos[f]); outside = Counter(st for f, (_, st) in per.items() if not has_oos[f])
                g2 = [c for c in chs if c.name == "G2"][0]; forced = Counter(); glob = Counter(); rival_vis = Counter()
                for f, (ev, st) in per.items():
                    if ev is None: continue
                    gs = ev.channel_states.get("G2")
                    top = base.top["G2"].get(f); out_top1 = bool(top) and top[0][1] < 0
                    (forced if out_top1 else glob)[gs] += 1
                    if gs == ST.CONTRADICT:
                        r = g2.top(f); rj = r[0][0] if r else None
                        vis = bool(rj is not None and rj >= 0 and rj in base.cx and v.visible[base.cx[rj]]); rival_vis["rival_visible_to_behaviour" if vis else "rival_not_visible_or_out_of_scope"] += 1
                res[f"{p}|{config}|{var}"] = dict(states=dict(sc), unjoined=rep["unjoined"], states_with_oos_claim=dict(inside), states_without_oos_claim=dict(outside), g2_when_global_top1_in_scope=dict(glob), g2_when_forced_fallback=dict(forced), g2_contradiction_rival=dict(rival_vis),
                                                  partners_out_of_scope=sum(1 for ev, _ in per.values() if ev is not None and ev.j < 0), no_partner=sum(1 for ev, _ in per.values() if ev is None))
                with open(out / f"{p}_{config}_{var}_functions.csv", "w", newline="") as f_:
                    w = csv.writer(f_); w.writerow(["port_fid", "name", "size", "reach", "partner", "a", "c", "state", "oos_N", "oos_F", "oos_G2", "channel_states"])
                    for i in base.pf:
                        ev, st = per[i]; w.writerow([i, base.name[i], base.size[i], base.reach[i], "" if ev is None else ev.j, "" if ev is None else ev.a, "" if ev is None else ev.c, st, int(flags[i]["N"]), int(flags[i]["F"]), int(flags[i]["G2"]), "" if ev is None else json.dumps(ev.channel_states, sort_keys=True)])
                print(p, config, var, dict(sc), flush=True)
        res[f"{p}|report"] = rep
    json.dump(res, open(out / "variants_summary.json", "w"), indent=1)
if __name__ == "__main__": main()
