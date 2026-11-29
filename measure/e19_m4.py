"""E19 M4(b) (registered section G): neighbourhood consistency, and its use in the breakdown rule with M1.
For a confirmed or suggested pair (i, j*): of the callees of the port function i (direct one-hop static callees, caller -> callee, from the scan table's edges), the share whose own partner is a callee of the
reference function j*. FORM A (registered): every callee of i is in the denominator, a callee outside the instrumented scope or without a partner counts as inconsistent ('unmapped callees counted in the denominator').
FORM B: only callees that are in scope and have a partner. Functions with no callees are excluded. Null: the reference labels are permuted within strata of reference size tertile x reach tertile (200 draws, seed 198)
applied to every partner at once, so the map's alignment with the reference graph is broken while sizes and reach stay; the partner choice and the ordering (the M1 ordering) are held at their observed values.
Rewired-graph null: not computed in this stage. Window: 10% of the list along the M1 ordering; the combined breakdown rank is the last window in which EITHER corroboration (M1) OR neighbourhood consistency
(Form A) is above its null band. Usage (e11 venv): python e19_m4.py <out> <port> <config> <variant> [draws]"""
import sys, csv, json
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD, e19_variants as V, e19_ids as I, e19_m1 as M1
import e12_ladder as L
def callees(t):
    out = {}
    if t.edges is not None and len(t.edges):
        for a, b in np.asarray(t.edges).tolist():
            if a != b: out.setdefault(int(a), set()).add(int(b))
    return out
def window_nan(x, w):
    x = np.asarray(x, float); ok = ~np.isnan(x); c = np.concatenate([[0], np.cumsum(np.where(ok, x, 0))]); k = np.concatenate([[0], np.cumsum(ok)])
    num, den = c[w:] - c[:-w], k[w:] - k[:-w]; return np.where(den > 0, num / np.maximum(den, 1), np.nan)
def main():
    out = Path(sys.argv[1]); port, config, variant = sys.argv[2:5]; draws = int(sys.argv[5]) if len(sys.argv) > 5 else 200; out.mkdir(parents=True, exist_ok=True)
    b = DD.PortData(port); v = V.Variants(b, DD.D / f"{port}_pairnull_G2_inscope.csv"); chs = v.channels(config, variant); pick = v.pick(variant)
    tp, _, _ = L.tables(port, "P"); tl, _, _ = L.tables("chocolate-doom", "P"); pj, _ = I.join(port, tp); cj, _ = I.join("chocolate-doom", tl)
    cp, cr = callees(tp), callees(tl); prow_to_fid = {r: f for f, r in pj.items()}; cfid_to_row = cj
    # partners and ordering (the M1 ordering), states
    recs = []
    for i in b.pf:
        ev = pick(chs, i)
        if ev is None: recs.append((-1.0, i, None, None)); continue
        pc = [1.0 if ch.discrete else ch.percentile(i, ev.j) for ch in chs if ev.channel_states.get(ch.name) == ST.AGREE]
        recs.append((max(pc) if pc else -1.0, i, ev.j, ST.state(chs, i, ev)))
    recs.sort(key=lambda r: (-r[0], r[1])); order = [r[1] for r in recs]; partner = {r[1]: r[2] for r in recs}; state = {r[1]: r[3] for r in recs}
    n = len(order); w = max(5, int(round(0.10 * n))); groups = M1.ref_strata(b)
    def consistency(mapping):
        A, B = [], []
        for i in order:
            j = mapping.get(i); st = state[i]
            if j is None or j < 0 or st not in ("confirmed", "suggested"): A.append(np.nan); B.append(np.nan); continue
            cs = cp.get(pj[i], set()); 
            if not cs: A.append(np.nan); B.append(np.nan); continue
            rj = cfid_to_row.get(j); rc = cr.get(rj, set()) if rj is not None else set(); hit = mapped = 0
            for c in cs:
                f = prow_to_fid.get(c)
                if f is None or f not in mapping or mapping[f] is None or mapping[f] < 0: continue
                mapped += 1; mr = cfid_to_row.get(mapping[f]); hit += int(mr is not None and mr in rc)
            A.append(hit / len(cs)); B.append(hit / mapped if mapped else np.nan)
        return np.array(A), np.array(B)
    oa, ob = consistency(partner); wa, wb = window_nan(oa, w), window_nan(ob, w)
    rng = np.random.default_rng(198); na, nb = [], []
    for d in range(draws):
        perm = {}
        for idxs in groups.values():
            ids = [b.cf[k] for k in idxs]; sh = list(ids); rng.shuffle(sh); perm.update(dict(zip(ids, sh)))
        mp = {i: (perm.get(j, j) if (j is not None and j >= 0) else j) for i, j in partner.items()}; a_, b_ = consistency(mp); na.append(window_nan(a_, w)); nb.append(window_nan(b_, w))
    NA, NB = np.array(na), np.array(nb); lo, hi = np.nanpercentile(NA, 2.5, axis=0), np.nanpercentile(NA, 97.5, axis=0); lob, hib = np.nanpercentile(NB, 2.5, axis=0), np.nanpercentile(NB, 97.5, axis=0)
    above_a = wa > hi; above_b = wb > hib
    m1 = list(csv.DictReader(open(Path(sys.argv[1]).parent / "map_v2_m1" / f"{port}_{config}_{variant}_m1.csv"))); cor_above = np.array([float(r["corroboration_obs"]) > float(r["null_hi"]) for r in m1])
    comb = cor_above | np.nan_to_num(above_a, nan=0).astype(bool) if len(cor_above) == len(above_a) else cor_above
    last = np.where(comb)[0].max() if comb.any() else -1; outcome = ("above the null throughout" if comb.all() else ("never above the null" if not comb.any() else f"combined breakdown at rank {last + w} of {n} ({(last + w) / n:.0%} of the list)"))
    el = ~np.isnan(oa)
    json.dump(dict(port=port, config=config, variant=variant, functions=n, eligible_pairs=int(el.sum()), form_A_mean=float(np.nanmean(oa)) if el.any() else None, form_B_mean=float(np.nanmean(ob)) if el.any() else None,
                   null_form_A_mean=float(np.nanmean(NA)), null_form_A_range=[float(np.nanmin(NA.mean(axis=1))), float(np.nanmax(NA.mean(axis=1)))], null_form_B_mean=float(np.nanmean(NB)),
                   share_windows_above_null_A=float(np.nanmean(above_a.astype(float))), combined_outcome=outcome, window=w, draws=draws), open(out / f"{port}_{config}_{variant}_m4.json", "w"), indent=1)
    print(port, config, variant, "eligible", int(el.sum()), "A obs %.3f null %.3f" % (np.nanmean(oa), np.nanmean(NA)), "|", outcome, flush=True)
if __name__ == "__main__": main()
