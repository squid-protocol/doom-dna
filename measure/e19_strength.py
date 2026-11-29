"""E19 Amendment 1 (graded evidence view) over the five variants of Amendment 3. Descriptive; not a probability or accuracy; nothing fitted.
Strength s of a candidate = -log10((1 + k) / (M + 1)), k = number of null values at least as good as the observed score at the SAME RANK in the same stratum, M the null size; capped at the common cap
(log10(smallest channel M + 1)). Support u = max(0, s - 0.301). Dissent d: continuous channel, rival best hit j' != j: max(margin tail strength, direct-dissimilarity strength - 0.301 floored at 0);
names/fingerprints: the strength of the other partner the channel emitted. Family: U_f = max u, D_f = max d, e_f = U_f - D_f; S+ = sum U_f; D- = sum D_f; E = S+ - D-.
Null clarifications (dated 2026-11-28, no result read): names' pair-level rate -log10((K + 1) / (Np x Nr + 1)), K = equal-name pairs in the variant's pool; fingerprint strength from the pair's own F0/F1c distance against
the decoy rank-1 distances (size tertile), the larger of the two presets; margin null = (null rank-1 value minus a random pair score) over 5,000 combinations (seed 206); the 'above null' band of best E is a Monte Carlo
independence null (200 draws per function, seed 207): each scorable channel draws a rank-1 null value, family support is the max, the null best E is the largest family support (cross-family coincidences are rare and ignored)."""
import sys, csv, json
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD, e19_variants as V
D = DD.D; MED = 0.301
def tail(sorted_arr, x, hib):
    M = len(sorted_arr)
    if M == 0: return 1.0
    k = (M - np.searchsorted(sorted_arr, x, side="left")) if hib else np.searchsorted(sorted_arr, x, side="right")
    return (1 + k) / (M + 1)
class Strength:
    def __init__(self, v, variant):
        b = v.b; self.v, self.b, self.var = v, b, variant
        self.rb = np.percentile([b.reach[f] for f in b.pf], [33.3, 66.6])
        self.strat = lambda f: (b._tert(b.size[f], b.sz_bounds), b._tert(b.reach[f], self.rb))
        self.sz = lambda f: b._tert(b.size[f], b.sz_bounds)
        self.null = {}                                  # (channel, rank) -> {stratum: sorted array}
        for ch, key in (("C", "distance"), ("L", "distance")):
            tmp = defaultdict(list)
            for r in DD.rd(D / f"{b.port}_{ch}_null.csv"):
                f = int(r["port_fid"])
                if f in b.px: tmp[(ch, int(r["rank"]), self.strat(f))].append(float(r[key]))
            for k_, a in tmp.items(): self.null.setdefault(k_[:2], {})[k_[2]] = np.sort(a)
        if variant in ("S0", "S1", "S3"):
            tmp = defaultdict(list)
            for r in DD.rd(D / f"{b.port}_G2_null.csv"):
                f = b.p_row2fid.get(int(r["port_row"]))
                if f is not None and f in b.px: tmp[("G2", int(r["rank"]), (self.sz(f),))].append(float(r["score"]))
        else:
            z = np.load(D / f"{b.port}_G2_rewired_sub.npz"); sub = z["sub"].astype(float); pool = v.pool[variant]; tmp = defaultdict(list)
            for d_ in range(sub.shape[0]):
                for x, f in enumerate(z["port_fids"]):
                    row = np.where(pool, sub[d_, x], -np.inf); row = np.sort(row[np.isfinite(row)])[::-1][:5]
                    for r_, s_ in enumerate(row, 1): tmp[("G2", r_, (self.sz(int(f)),))].append(float(s_))
        for k_, a in tmp.items(): self.null.setdefault(k_[:2], {})[k_[2]] = np.sort(a)
        self.fnull = {}
        for pre in ("F0", "F1c"):
            tmp = defaultdict(list)
            for r in DD.rd(D / f"{b.port}_{pre}_null.csv"):
                if r["rank"] != "1": continue
                f = b.p_row2fid.get(int(r["port_row"]))
                if f is not None and f in b.px: tmp[(self.sz(f),)].append(float(r["distance"]))
            self.fnull[pre] = {k_: np.sort(a) for k_, a in tmp.items()}
        pn = {"C": "C", "L": "L", "G2": "G2" if variant in ("S0", "S1", "S3") else "G2_inscope"}; self.pairnull = {}
        for ch, name in pn.items():
            tmp = defaultdict(list)
            for r in DD.rd(D / f"{b.port}_pairnull_{name}.csv"):
                f = int(r["port_id"]) if name != "G2" else b.p_row2fid.get(int(r["port_id"]))
                if f is not None and f in b.px: tmp[self.sz(f) if ch == "G2" or name == "G2_inscope" else self.strat(f)].append(float(r["score"]))
            self.pairnull[ch] = {k_: np.sort(a) for k_, a in tmp.items()}
        rng = np.random.default_rng(206); self.margin = {}
        for ch in ("C", "L", "G2"):
            hib = ch == "G2"; self.margin[ch] = {}
            for st, r1 in self.null.get((ch, 1), {}).items():
                pk = st if (ch == "G2") else st
                pa = self.pairnull[ch].get(pk) if pk in self.pairnull[ch] else np.concatenate(list(self.pairnull[ch].values()))
                a = rng.choice(r1, 5000); p = rng.choice(pa, 5000); self.margin[ch][st] = np.sort((a - p) if hib else (p - a))
        pool = v.pool.get(variant, np.ones(len(b.cf), bool)) if variant in ("S5", "S6") else np.ones(len(b.cf), bool)
        Nr = int(pool.sum()) if variant in ("S5", "S6") else len(b.cf); K = sum(1 for f in b.pf for j in b.N.get(f, ()) if (j >= 0) or variant in ("S0", "S1", "S3"))
        self.sN = -np.log10((K + 1) / (len(b.pf) * Nr + 1))
        Ms = [np.median([len(a) for a in self.null[(c, 1)].values()]) for c in ("C", "L", "G2") if (c, 1) in self.null] + [len(b.pf) * Nr]
        Ms += [np.median([len(a) for a in self.fnull["F0"].values()])]; self.cap = float(np.log10(min(Ms) + 1)); self.M = dict(zip(("C", "L", "G2", "N", "F")[:len(Ms)], [int(m) for m in Ms]))
    def _st(self, ch, f): return (self.sz(f),) if ch == "G2" else self.strat(f)
    def _arr(self, d, st): return d.get(st) if st in d else (np.concatenate(list(d.values())) if d else np.array([]))
    def s_cont(self, ch, f, rank, score, hib):
        a = self._arr(self.null.get((ch, rank), {}), self._st(ch, f)); return min(self.cap, -np.log10(tail(a, score, hib)))
    def s_F(self, f, j):
        best = 0.0
        for pre in ("F0", "F1c"):
            d = self.b.direct(pre, f, j)
            if d is None: continue
            a = self._arr(self.fnull[pre], (self.sz(f),)); best = max(best, min(self.cap, -np.log10(tail(a, d, False))))
        return best
    def pair(self, chs, f, j):
        """per-channel (u, d) and family net for pair (f, j) under the variant's channels."""
        u, dd = {}, {}
        for ch in chs:
            if not ch.scorable(f): continue
            if ch.discrete:
                em = ch.emitted(f)
                sfn = (lambda jj: self.sN) if ch.name == "N" else (lambda jj: self.s_F(f, jj) if jj >= 0 else MED)
                u[ch.name] = max(0.0, sfn(j) - MED) if j in em else 0.0
                dd[ch.name] = max([sfn(x) for x in em if x != j], default=0.0) if (em and j not in em) else 0.0
            else:
                top = ch.top(f); hib = ch.higher_is_better; key = "G2" if ch.name == "G2" else ch.name; ids = [x for x, _ in top]
                u[ch.name] = max(0.0, self.s_cont(key, f, ids.index(j) + 1, dict(top)[j], hib) - MED) if j in ids else 0.0
                d1 = d2 = 0.0; sj = ch.score(f, j)
                if top and top[0][0] != j and sj is not None:
                    mo = (top[0][1] - sj) if hib else (sj - top[0][1]); a = self._arr(self.margin[key], self._st(key, f)); d1 = min(self.cap, -np.log10(tail(a, mo, True)))
                if sj is not None:
                    pa = self._arr(self.pairnull[key], self._st(key, f)); share = tail(pa, sj, not hib); d2 = max(0.0, min(self.cap, -np.log10(share)) - MED)  # share of random pairs at least as dissimilar
                dd[ch.name] = max(d1, d2) if not (top and top[0][0] == j) else 0.0
        fam = defaultdict(lambda: [0.0, 0.0])
        for ch in chs:
            if ch.name in u: fam[ch.family][0] = max(fam[ch.family][0], u[ch.name]); fam[ch.family][1] = max(fam[ch.family][1], dd[ch.name])
        Sp = sum(x[0] for x in fam.values()); Dm = sum(x[1] for x in fam.values())
        return dict(u=u, d=dd, S=Sp, D=Dm, E=Sp - Dm, Ech=sum(u[k] - dd[k] for k in u))
    def null_band(self, chs, f, draws=200):
        rng = np.random.default_rng(207 + f); fam = defaultdict(list)
        for ch in chs:
            if not ch.scorable(f): continue
            if ch.discrete: fam[ch.family].append(("d", self.sN if ch.name == "N" else None))
            else: fam[ch.family].append(("c", ch))
        if not fam: return float("nan")
        out = []
        for _ in range(draws):
            best = 0.0
            for fm, items in fam.items():
                Uf = 0.0
                for kind, x in items:
                    if kind == "c":
                        a = self._arr(self.null.get(("G2" if x.name == "G2" else x.name, 1), {}), self._st("G2" if x.name == "G2" else x.name, f))
                        if a.size: s = min(self.cap, -np.log10(tail(a, rng.choice(a), x.higher_is_better))); Uf = max(Uf, max(0.0, s - MED))
                    elif x is not None:
                        Uf = max(Uf, max(0.0, self.sN - MED) * (rng.random() < 1.0 / max(2, len(self.b.cf))))   # a random reference function equals the name by chance with probability about 1/Nr
                best = max(best, Uf)
            out.append(best)
        return float(np.percentile(out, 95))
def analyse(v, config, variant, st):
    chs = v.channels(config, variant); pick = v.pick(variant); rows = []; ct = Counter(); dis = Counter(); wd = Counter(); tiers = Counter()
    for f in v.b.pf:
        ev = pick(chs, f); state = ST.state(chs, f, ev)
        cand = sorted(ST.candidates(chs, f)); cand = [j for j in cand if j >= 0 or variant in ("S0", "S1")]
        if ev is not None and ev.j not in cand: cand.append(ev.j)
        if not cand: continue
        P = {j: st.pair(chs, f, j) for j in cand}
        jS = min(cand, key=lambda j: (-P[j]["S"], -P[j]["E"], j)); jE = min(cand, key=lambda j: (-P[j]["E"], -P[j]["S"], j)); js = ev.j if ev is not None else jS
        band = st.null_band(chs, f); Estar = P[js]["E"]; tier = "net negative" if Estar < 0 else ("above null" if Estar > band else "inside null")
        tiers[tier] += 1; ct[(state, tier)] += 1
        if P[jS]["S"] > P[js]["S"] + 1e-12: dis["j*_vs_jS+"] += 1
        if P[jE]["E"] > P[jS]["E"] + 1e-12: dis["jS+_vs_jE"] += 1
        if ev is not None and ev.a >= 2:
            sub = sum(max([P[js]["d"][ch.name] for ch in chs if ch.family == fam and ch.name in P[js]["d"] and ev.channel_states.get(ch.name) != ST.CONTRADICT] or [0.0]) for fam in ST.FAMILIES)
            wd["a>=2"] += 1; wd["subbar_dissent_exceeds_positive"] += int(sub > P[js]["S"])
        rows.append([f, v.b.name[f], state, js, jS, jE, round(P[js]["S"], 3), round(P[js]["D"], 3), round(P[js]["E"], 3), round(band, 3), tier])
    return rows, dict(tiers=dict(tiers), cross={f"{a}|{b}": n for (a, b), n in ct.items()}, partner_disagreement=dict(dis), weak_dissent=dict(wd), functions=len(rows), cap=st.cap, M=st.M)
