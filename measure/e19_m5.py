"""E19 M5 (registered section G): independence of the evidence families. Over the frame {every in-scope port function's candidate pairs: the union of each channel's top five and emitted partners}, the association of the
agree indicators of every pair of channels and of families, conditioned on strata: 5 size quintiles x 5 reach quintiles among reached functions (reached = at least 5 demos), plus one unreached stratum; for pairs involving
structure (G2) the strata also carry a tertile of the port function's call-graph degree. Strata with fewer than 10 pairs are dropped. Reported: the sample-size-weighted mean within-stratum phi, the Cochran-Mantel-Haenszel
odds ratio, the unstratified phi, and the counts, over (a) all scorable frame pairs and (b) the selected pairs (i, j*(i)); each family-level association is reported with and without the name channel (the text family as F alone).
Also the 'strictest-confirmed' count: functions where fingerprints (text, not names), structure and behaviour all agree on j*. Descriptive; no thresholds. Usage (e11 venv): python e19_m5.py <out> <port> <variant>  (full evidence)"""
import sys, json, itertools
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD, e19_variants as V, e19_ids as I
import e12_ladder as L
def assoc(x, y, strata, minn=10):
    x = np.asarray(x, bool); y = np.asarray(y, bool); n = len(x)
    def phi(a, b, c, d):
        den = np.sqrt(float(a + b) * (c + d) * (a + c) * (b + d)); return (a * d - b * c) / den if den > 0 else np.nan
    a = int((x & y).sum()); b = int((x & ~y).sum()); c = int((~x & y).sum()); d = int((~x & ~y).sum())
    out = dict(n=n, both=a, only_x=b, only_y=c, neither=d, phi_unstratified=phi(a, b, c, d)); ph, wt, num, den_ = [], [], 0.0, 0.0; used = 0
    for s in set(strata):
        m = np.array([t == s for t in strata]);
        if m.sum() < minn: continue
        aa = int((x[m] & y[m]).sum()); bb = int((x[m] & ~y[m]).sum()); cc = int((~x[m] & y[m]).sum()); dd = int((~x[m] & ~y[m]).sum()); p = phi(aa, bb, cc, dd); used += int(m.sum())
        if not np.isnan(p): ph.append(p); wt.append(m.sum())
        N = m.sum(); num += aa * dd / N; den_ += bb * cc / N
    out["phi_within_strata_mean"] = float(np.average(ph, weights=wt)) if ph else None; out["cmh_odds_ratio"] = float(num / den_) if den_ > 0 else None; out["pairs_in_strata"] = used
    return out
def main():
    out = Path(sys.argv[1]); port, variant = sys.argv[2], sys.argv[3]; out.mkdir(parents=True, exist_ok=True)
    b = DD.PortData(port); v = V.Variants(b, DD.D / f"{port}_pairnull_G2_inscope.csv"); chs = v.channels("full", variant); pick = v.pick(variant)
    tp, _, _ = L.tables(port, "P"); pj, _ = I.join(port, tp); deg = {}
    if tp.edges is not None and len(tp.edges):
        for a_, c_ in np.asarray(tp.edges).tolist(): deg.setdefault(int(a_), set()).add(int(c_)); deg.setdefault(int(c_), set()).add(int(a_))
    dg = {f: len(deg.get(pj[f], ())) for f in b.pf}; db = np.percentile(list(dg.values()), [33.3, 66.6]); sz = np.array([b.size[f] for f in b.pf]); szb = np.percentile(sz, [20, 40, 60, 80])
    reached = [f for f in b.pf if b.reach[f] >= 5]; rb = np.percentile([b.reach[f] for f in reached], [20, 40, 60, 80]) if reached else [0] * 4
    q = lambda x, bnds: int(sum(x > t for t in bnds))
    stratum = lambda f, g: ("unreached", q(b.size[f], szb)) + ((q(dg[f], db[:2]),) if g else ()) if b.reach[f] < 5 else (q(b.size[f], szb), q(b.reach[f], rb)) + ((q(dg[f], db[:2]),) if g else ())
    names = [c.name for c in chs]; fam = {c.name: c.family for c in chs}
    frame = []; sel = []
    for f in b.pf:
        for j in sorted(ST.candidates(chs, f)):
            if j < 0 and variant in ("S3", "S5", "S6"): continue
            frame.append((f, j, {c.name: ST.channel_state(c, f, j) for c in chs}))
        ev = pick(chs, f)
        if ev is not None: sel.append((f, ev.j, ev.channel_states))
    def table(rows, label):
        res = {}
        for a_, b_ in itertools.combinations(names, 2):
            sc = [(r[2][a_] == ST.AGREE, r[2][b_] == ST.AGREE, r[0]) for r in rows if r[2][a_] != ST.UNSCORABLE and r[2][b_] != ST.UNSCORABLE]
            if len(sc) < 30: res[f"{a_}~{b_}"] = dict(n=len(sc)); continue
            g = "G2" in (a_, b_); res[f"{a_}~{b_}"] = assoc([s[0] for s in sc], [s[1] for s in sc], [stratum(s[2], g) for s in sc])
        famres = {}
        def famag(r, fm, drop_N): return any(r[2][c] == ST.AGREE for c in names if fam[c] == fm and not (drop_N and c == "N"))
        def famsc(r, fm, drop_N): return any(r[2][c] != ST.UNSCORABLE for c in names if fam[c] == fm and not (drop_N and c == "N"))
        for drop in (False, True):
            for fa, fb in itertools.combinations(("text", "structure", "behaviour"), 2):
                sc = [(famag(r, fa, drop), famag(r, fb, drop), r[0]) for r in rows if famsc(r, fa, drop) and famsc(r, fb, drop)]
                if len(sc) < 30: famres[f"{fa}~{fb}|{'without N' if drop else 'with N'}"] = dict(n=len(sc)); continue
                g = "structure" in (fa, fb); famres[f"{fa}~{fb}|{'without N' if drop else 'with N'}"] = assoc([s[0] for s in sc], [s[1] for s in sc], [stratum(s[2], g) for s in sc])
        return dict(channels=res, families=famres, n_pairs=len(rows))
    strict = sum(1 for f, j, cs in sel if cs.get("F") == ST.AGREE and cs.get("G2") == ST.AGREE and (cs.get("C") == ST.AGREE or cs.get("L") == ST.AGREE))
    names_agree = sum(1 for f, j, cs in sel if cs.get("N") == ST.AGREE)
    res = dict(port=port, variant=variant, functions=len(b.pf), frame=table(frame, "frame"), selected=table(sel, "selected"), strictest_confirmed_without_N=strict, names_agree_on_selected=names_agree)
    json.dump(res, open(out / f"{port}_{variant}_m5.json", "w"), indent=1, default=float); print(port, variant, "frame pairs", len(frame), "selected", len(sel), "strictest (F + G2 + behaviour agree)", strict, flush=True)
if __name__ == "__main__": main()
