"""E19 Amendment 3: the five equally weighted views of the out-of-scope question, built over the frozen data layer (e19_data.PortData, e19_states unchanged).
  S0 registered; S1 out-of-scope structure best hit silent; S3 S1 + no out-of-scope partners; S5 structure best of the 230 in-scope pool, names and fingerprints ignore out-of-scope emissions, in-scope partners;
  S6 as S5 with structure's pool restricted to the reference functions visible to behaviour (reached in >= 5 co-replayed demos).
S5 and S6 re-derive structure's bar, contradiction median and within-port percentile on the restricted pool (in-scope pairwise null from the real sub-matrix, seed 204; rank-1 scores within the pool)."""
import sys, csv
from collections import Counter
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD
VARIANTS = ("S0", "S1", "S3", "S5", "S6")
class Variants:
    def __init__(self, base: "DD.PortData", inscope_null_csv):
        self.b = base; b = base
        rows = DD.rd(inscope_null_csv); self.nsc = np.array([float(r["score"]) for r in rows]); self.nsz = np.array([float(r["port_size"]) for r in rows])
        self.nst = np.array([b._tert(s, b.sz_bounds) for s in self.nsz])
        c = b.M["C"]; self.visible = np.array([bool(np.isfinite(c[:, y]).any()) for y in range(c.shape[1])])   # reference columns reached in >= 5 demos
        self.pool = {"S5": np.ones(len(b.cf), bool), "S6": self.visible}
        self.r1 = {k: self._rank1(p) for k, p in self.pool.items()}
    def _rank1(self, pool):
        out = []
        for f in self.b.pf:
            row = self.b.M["G2"][self.b.px[f]][pool]; row = row[np.isfinite(row)]
            if row.size: out.append(row.max())
        return np.array(out)
    def _strat(self, f):
        s = self.b._tert(self.b.size[f], self.b.sz_bounds); v = self.nsc[self.nst == s]; return v if len(v) >= 200 else self.nsc
    def g2_inscope(self, variant):
        b = self.b; pool = self.pool[variant]; r1 = self.r1[variant]
        def top(i):
            if i not in b.px: return []
            row = np.where(pool, b.M["G2"][b.px[i]], -np.inf); idx = np.argsort(-row)[:5]; return [(b.cf[k], float(row[k])) for k in idx if np.isfinite(row[k])]
        return ST.Channel("G2", "structure", higher_is_better=True, scorable=lambda i: i in b.px and np.isfinite(b.M["G2"][b.px[i]][pool]).any(), top=top, score=lambda i, j: b.direct("G2", i, j),
                          cutoff=lambda i: float(np.percentile(self._strat(i), 95)), median=lambda i: float(np.median(self._strat(i))), percentile=lambda i, j: (lambda s: 0.0 if s is None else float((r1 < s).mean()))(b.direct("G2", i, j)))
    def channels(self, config, variant):
        base = self.b.channels(config); out = []
        for ch in base:
            if ch.name == "G2":
                if variant == "S0": out.append(ch)
                elif variant in ("S1", "S3"):
                    bt = ch.top; out.append(ST.Channel("G2", ch.family, higher_is_better=True, scorable=ch.scorable, top=lambda i, bt=bt: ([] if (bt(i) and bt(i)[0][0] < 0) else bt(i)), score=ch.score, cutoff=ch.cutoff, median=ch.median, percentile=ch.percentile))
                else: out.append(self.g2_inscope(variant))
            elif ch.discrete and variant in ("S5", "S6"):
                out.append(ST.Channel(ch.name, ch.family, discrete=True, scorable=ch.scorable, emitted=lambda i, c=ch: {j for j in c.emitted(i) if j >= 0}))
            else: out.append(ch)
        return out
    def pick(self, variant):
        if variant in ("S0", "S1"): return ST.partner
        def p(channels, i):
            best = None
            for j in sorted(ST.candidates(channels, i)):
                if j < 0: continue
                ev = ST.evidence(channels, i, j); key = (-ev.a, -ev.mean_percentile, ev.j)
                if best is None or key < best[0]: best = (key, ev)
            return best[1] if best else None
        return p
    def run(self, config, variant):
        chs = self.channels(config, variant); pick = self.pick(variant); per = {}
        for i in self.b.pf:
            ev = pick(chs, i); per[i] = (ev, ST.state(chs, i, ev))
        return chs, per
