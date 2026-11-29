"""E19 map v1 sensitivities (2026-11-28), a wrapper over the frozen code (6e509a2, unchanged). The registration leaves two decisions open; each is run beside the registered view:
  S1  an out-of-scope structure best hit is SILENT (it neither agrees with nor contradicts in-scope candidates)
  S2  out-of-scope ids are not eligible as partners j*(i) (structure may still contradict through them)
  S3  S1 and S2 together
  S4  structure restricted to the in-scope reference pool: G2's best hit and top five are the best of the 230 in-scope functions by the stored coupling sub-matrix (bar and median unchanged)
  S5  S4 and, for names and fingerprints, an emitted partner outside the in-scope pool is ignored (silent): all static channels judge the same 230 candidates
Usage (e11 venv): python e19_sensitivities.py <out_dir> [port ...]"""
import sys, json
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD
def with_g2(d, config, mode):
    chs = d.channels(config); out = []
    for ch in chs:
        if ch.name != "G2": out.append(ch); continue
        if mode == "silent_oos":
            base = ch.top; top = lambda i, b=base: ([] if (b(i) and b(i)[0][0] < 0) else b(i))
            out.append(ST.Channel(ch.name, ch.family, higher_is_better=ch.higher_is_better, scorable=ch.scorable, top=top, score=ch.score, cutoff=ch.cutoff, median=ch.median, percentile=ch.percentile))
        elif mode == "in_scope_only":
            def top(i, d=d):
                if i not in d.px: return []
                row = d.M["G2"][d.px[i]]; idx = np.argsort(-row)[:5]; return [(d.cf[k], float(row[k])) for k in idx if np.isfinite(row[k])]
            out.append(ST.Channel(ch.name, ch.family, higher_is_better=True, scorable=ch.scorable, top=top, score=ch.score, cutoff=ch.cutoff, median=ch.median, percentile=ch.percentile))
        else: out.append(ch)
    return out
def partner_in_scope(channels, i):
    best = None
    for j in sorted(ST.candidates(channels, i)):
        if j < 0: continue
        ev = ST.evidence(channels, i, j); key = (-ev.a, -ev.mean_percentile, ev.j)
        if best is None or key < best[0]: best = (key, ev)
    return best[1] if best else None
def run(d, config, variant):
    g2mode = {"S0": None, "S1": "silent_oos", "S2": None, "S3": "silent_oos", "S4": "in_scope_only", "S5": "in_scope_only"}[variant]; chs = with_g2(d, config, g2mode)
    if variant == "S5":
        chs = [ST.Channel(c.name, c.family, discrete=True, scorable=c.scorable, emitted=(lambda i, c=c: {j for j in c.emitted(i) if j >= 0})) if c.discrete else c for c in chs]
    pick = partner_in_scope if variant in ("S2", "S3") else ST.partner; per = {}; cs = {k: Counter() for k in ("N", "F", "G2", "C", "L")}
    for i in d.pf:
        ev = pick(chs, i); per[i] = (ev, ST.state(chs, i, ev))
        if ev:
            for k, v in ev.channel_states.items(): cs[k][v] += 1
    return per, cs
def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); ports = sys.argv[2:] or ["gore", "mochadoom", "managed-doom", "prboom-plus"]; res = {}
    for p in ports:
        d = DD.PortData(p)
        for config in ("full", "behaviour_blind"):
            for v in ("S0", "S1", "S2", "S3", "S4", "S5"):
                per, cs = run(d, config, v); sc = Counter(st for _, st in per.values())
                res[f"{p}|{config}|{v}"] = dict(states=dict(sc), partner_out_of_scope=sum(1 for ev, _ in per.values() if ev is not None and ev.j < 0), no_partner=sum(1 for ev, _ in per.values() if ev is None), g2={k: v_ for k, v_ in cs["G2"].items()})
                print(p, config, v, dict(sc), "g2", dict(cs["G2"]), flush=True)
    json.dump(res, open(out / "sensitivities.json", "w"), indent=1)
if __name__ == "__main__": main()
