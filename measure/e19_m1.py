"""E19 M1 (registered section G, Amendment 1 item 4): the agreement curve and its null, registered ordering (strongest agreeing single-channel within-port percentile at j*(i); functions with no agreeing
channel last, ties by id). Along the ordering, in a sliding window of 10% of the list: corroboration rate (share of functions whose j* has a second independent family agreeing, a >= 2) and contradiction share
(c >= 1). Null: 200 draws (seed 197); in each draw every channel's reference ids are permuted INDEPENDENTLY within strata of reference size tertile x reach tertile (cross-family agreement from identity is
broken, size and reach structure kept), partner choice and ordering re-run from scratch. Band = 2.5th to 97.5th percentile of the null curves per window position. Breakdown rank = the first rank after which the
observed corroboration stays inside the band for the rest of the list (outcomes: breakdown at rank k / above the null throughout / never above the null). Neighbourhood consistency (M4b) is not computed here.
Usage (e11 venv): python e19_m1.py <out> <port> <config> <variant> [draws]"""
import sys, csv, json
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD, e19_variants as V, e19_channel_c as Cc, e19_ids as I
def ref_strata(b):
    man = {x["fid"]: x["end_line"] - x["line"] + 1 for x in json.load(open(I.MAN["chocolate-doom"]))["functions"]}
    cfn, cR, cd = Cc.load(Cc.STORE["chocolate-doom"]); reach = {f: sum(1 for d in cR.get(f, {}) if cR[f][d] > 0) for f in b.cf}
    sz = np.array([man[f] for f in b.cf]); rc = np.array([reach[f] for f in b.cf]); sb = np.percentile(sz, [33.3, 66.6]); rb = np.percentile(rc, [33.3, 66.6])
    key = [(int(s > sb[0]) + int(s > sb[1]), int(r > rb[0]) + int(r > rb[1])) for s, r in zip(sz, rc)]; groups = {}
    for idx, k in enumerate(key): groups.setdefault(k, []).append(idx)
    return groups
def permuted(ch, perm, inv):
    P = lambda j: perm.get(j, j); Q = lambda j: inv.get(j, j)
    return ST.Channel(ch.name, ch.family, discrete=ch.discrete, higher_is_better=ch.higher_is_better, scorable=ch.scorable, top=lambda i, c=ch: [(P(j), s) for j, s in c.top(i)],
                      emitted=lambda i, c=ch: {P(j) for j in c.emitted(i)}, score=lambda i, j, c=ch: c.score(i, Q(j)), cutoff=ch.cutoff, median=ch.median, percentile=lambda i, j, c=ch: c.percentile(i, Q(j)))
def order_and_flags(chs, pick, pf):
    rows = []
    for i in pf:
        ev = pick(chs, i)
        if ev is None: rows.append((-1.0, i, 0, 0)); continue
        pc = [1.0 if ch.discrete else ch.percentile(i, ev.j) for ch in chs if ev.channel_states.get(ch.name) == ST.AGREE]
        rows.append((max(pc) if pc else -1.0, i, int(ev.a >= 2), int(ev.c >= 1)))
    rows.sort(key=lambda r: (-r[0], r[1])); return np.array([r[2] for r in rows]), np.array([r[3] for r in rows])
def window(x, w): c = np.concatenate([[0], np.cumsum(x)]); return (c[w:] - c[:-w]) / w
def main():
    out = Path(sys.argv[1]); port, config, variant = sys.argv[2:5]; draws = int(sys.argv[5]) if len(sys.argv) > 5 else 200; out.mkdir(parents=True, exist_ok=True)
    b = DD.PortData(port); v = V.Variants(b, DD.D / f"{port}_pairnull_G2_inscope.csv"); chs = v.channels(config, variant); pick = v.pick(variant)
    n = len(b.pf); w = max(5, int(round(0.10 * n))); co, ct = order_and_flags(chs, pick, b.pf); obs_c, obs_k = window(co, w), window(ct, w)
    groups = ref_strata(b); rng = np.random.default_rng(197); nulls_c, nulls_k = [], []
    for d in range(draws):
        pchs = []
        for ch in chs:
            perm = {}
            for idxs in groups.values():
                ids = [b.cf[k] for k in idxs]; sh = list(ids); rng.shuffle(sh); perm.update(dict(zip(ids, sh)))
            pchs.append(permuted(ch, perm, {y: x for x, y in perm.items()}))
        c_, k_ = order_and_flags(pchs, pick, b.pf); nulls_c.append(window(c_, w)); nulls_k.append(window(k_, w))
        if d % 20 == 0: print("draw", d, flush=True)
    Nc, Nk = np.array(nulls_c), np.array(nulls_k); lo, hi = np.percentile(Nc, 2.5, axis=0), np.percentile(Nc, 97.5, axis=0); klo, khi = np.percentile(Nk, 2.5, axis=0), np.percentile(Nk, 97.5, axis=0)
    inside = (obs_c >= lo) & (obs_c <= hi); above = obs_c > hi
    if above.all(): outcome = "above the null throughout"
    elif not above.any(): outcome = "never above the null"
    else:
        last_above = np.where(above)[0].max(); outcome = f"breakdown at rank {last_above + w} of {n} ({(last_above + w) / n:.0%} of the list)"
    with open(out / f"{port}_{config}_{variant}_m1.csv", "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["window_end_rank", "corroboration_obs", "null_lo", "null_hi", "contradiction_obs", "contr_null_lo", "contr_null_hi"])
        for k in range(len(obs_c)): wr.writerow([k + w, round(obs_c[k], 4), round(lo[k], 4), round(hi[k], 4), round(obs_k[k], 4), round(klo[k], 4), round(khi[k], 4)])
    json.dump(dict(port=port, config=config, variant=variant, functions=n, window=w, draws=draws, outcome=outcome, corroboration_overall=float(co.mean()), contradiction_overall=float(ct.mean()), null_corroboration_overall=float(Nc.mean())), open(out / f"{port}_{config}_{variant}_m1.json", "w"), indent=1)
    print(port, config, variant, outcome, "overall corroboration %.2f null %.2f" % (co.mean(), Nc.mean()), flush=True)
if __name__ == "__main__": main()
