"""E19 M8 names-free run, and the rewired-null M4(b), per (port, config): for each of the five views S0 S1 S3 S5 S6 it computes, with the channel set of e19_nf_data.NFPortData,
  M2  the states, the a x c grid, the strictest-confirmed count (F, structure and behaviour all agree on j*) and a per-function table;
  M1  the agreement curve and its permutation null: a line-for-line copy of e19_m1.main over the helper functions of e19_m1 (same seed 197, 200 draws, same window and breakdown rule);
  M4  neighbourhood consistency: a line-for-line copy of e19_m4.main (label-shuffle null, seed 198, 200 draws) PLUS the registered rewired-graph null of e19_rewired_m4 (10 draws, kinds P, R, PR).
Modes (--mode): nf = N removed, F from the identifier-normalised re-scan (the registered M8 configuration); nonly = N removed, F as cached (decomposition: what removing names alone does);
ctl = N removed, F from the unchanged re-scan (pipeline control, run only if the control's F differs materially from the cached F, see the plan); orig = unmodified frozen channel set with N and cached F, used only by --check to confirm that the copies of M1/M4 reproduce the stored outputs exactly.
Outputs <out>/<mode>/{m2,m1,m4,rewired}/. Usage (e11 venv): python e19_nf_run.py <out> <port> <config> --mode nf|nonly|orig [--views S0,S1,...] [--draws 200] [--no-rewired]"""
import sys, csv, json, argparse
from pathlib import Path
from collections import Counter
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e19_states as ST, e19_data as DD, e19_variants as V, e19_ids as I, e19_m1 as M1, e19_m4 as M4, e19_rewired_m4 as R, e19_nf_data as ND

def m2_cell(b, v, config, variant, out):
    chs, per = v.run(config, variant); sc = Counter(st for _, st in per.values()); grid = Counter((ev.a, ev.c) for ev, _ in per.values() if ev is not None)
    strict = sum(1 for ev, _ in per.values() if ev is not None and ev.channel_states.get("F") == ST.AGREE and ev.channel_states.get("G2") == ST.AGREE and (ev.channel_states.get("C") == ST.AGREE or ev.channel_states.get("L") == ST.AGREE))
    n = len(b.pf); rec = dict(port=b.port, config=config, variant=variant, functions=n, states=dict(sc), grid={f"{a},{c}": k for (a, c), k in sorted(grid.items())}, strictest_F_G_behaviour=strict,
                              partner_out_of_scope=sum(1 for ev, _ in per.values() if ev is not None and ev.j < 0), no_partner=sum(1 for ev, _ in per.values() if ev is None), channels=[c.name for c in chs])
    out.mkdir(parents=True, exist_ok=True); json.dump(rec, open(out / f"{b.port}_{config}_{variant}_m2.json", "w"), indent=1)
    with open(out / f"{b.port}_{config}_{variant}_functions.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["port_fid", "partner", "a", "c", "state", "channel_states"])
        for i in b.pf:
            ev, st = per[i]; w.writerow([i, "" if ev is None else ev.j, "" if ev is None else ev.a, "" if ev is None else ev.c, st, "" if ev is None else json.dumps(ev.channel_states, sort_keys=True)])
    return rec

def m1_cell(b, v, config, variant, draws, out):
    """line-for-line the body of e19_m1.main"""
    chs = v.channels(config, variant); pick = v.pick(variant); n = len(b.pf); w = max(5, int(round(0.10 * n))); co, ct = M1.order_and_flags(chs, pick, b.pf); obs_c, obs_k = M1.window(co, w), M1.window(ct, w)
    groups = M1.ref_strata(b); rng = np.random.default_rng(197); nulls_c, nulls_k = [], []
    for d in range(draws):
        pchs = []
        for ch in chs:
            perm = {}
            for idxs in groups.values():
                ids = [b.cf[k] for k in idxs]; sh = list(ids); rng.shuffle(sh); perm.update(dict(zip(ids, sh)))
            pchs.append(M1.permuted(ch, perm, {y: x for x, y in perm.items()}))
        c_, k_ = M1.order_and_flags(pchs, pick, b.pf); nulls_c.append(M1.window(c_, w)); nulls_k.append(M1.window(k_, w))
    Nc, Nk = np.array(nulls_c), np.array(nulls_k); lo, hi = np.percentile(Nc, 2.5, axis=0), np.percentile(Nc, 97.5, axis=0); klo, khi = np.percentile(Nk, 2.5, axis=0), np.percentile(Nk, 97.5, axis=0)
    above = obs_c > hi
    if above.all(): outcome = "above the null throughout"
    elif not above.any(): outcome = "never above the null"
    else: last_above = np.where(above)[0].max(); outcome = f"breakdown at rank {last_above + w} of {n} ({(last_above + w) / n:.0%} of the list)"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{b.port}_{config}_{variant}_m1.csv", "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["window_end_rank", "corroboration_obs", "null_lo", "null_hi", "contradiction_obs", "contr_null_lo", "contr_null_hi"])
        for k in range(len(obs_c)): wr.writerow([k + w, round(obs_c[k], 4), round(lo[k], 4), round(hi[k], 4), round(obs_k[k], 4), round(klo[k], 4), round(khi[k], 4)])
    rec = dict(port=b.port, config=config, variant=variant, functions=n, window=w, draws=draws, outcome=outcome, corroboration_overall=float(co.mean()), contradiction_overall=float(ct.mean()), null_corroboration_overall=float(Nc.mean()))
    json.dump(rec, open(out / f"{b.port}_{config}_{variant}_m1.json", "w"), indent=1); return rec

def m4_cell(b, v, config, variant, graphs, draws, out, m1dir):
    """line-for-line the body of e19_m4.main (label-shuffle null); the partner, state and order come from R.cell_partners (the same construction)"""
    tp_edges, tl_edges, pj, cj = graphs; prow_to_fid = {r: f for f, r in pj.items()}; cp, cr = R.callee_sets(tp_edges), R.callee_sets(tl_edges)
    order, partner, state = R.cell_partners(b, v, config, variant); n = len(order); w = max(5, int(round(0.10 * n))); groups = M1.ref_strata(b)
    oa, ob = R.consistency(order, partner, state, cp, cr, pj, prow_to_fid, cj); wa, wb = M4.window_nan(oa, w), M4.window_nan(ob, w)
    rng = np.random.default_rng(198); na, nb = [], []
    for d in range(draws):
        perm = {}
        for idxs in groups.values():
            ids = [b.cf[k] for k in idxs]; sh = list(ids); rng.shuffle(sh); perm.update(dict(zip(ids, sh)))
        mp = {i: (perm.get(j, j) if (j is not None and j >= 0) else j) for i, j in partner.items()}; a_, b_ = R.consistency(order, mp, state, cp, cr, pj, prow_to_fid, cj); na.append(M4.window_nan(a_, w)); nb.append(M4.window_nan(b_, w))
    NA, NB = np.array(na), np.array(nb); lo, hi = np.nanpercentile(NA, 2.5, axis=0), np.nanpercentile(NA, 97.5, axis=0); lob, hib = np.nanpercentile(NB, 2.5, axis=0), np.nanpercentile(NB, 97.5, axis=0)
    above_a = wa > hi; above_b = wb > hib
    m1 = list(csv.DictReader(open(Path(m1dir) / f"{b.port}_{config}_{variant}_m1.csv"))); cor_above = np.array([float(r["corroboration_obs"]) > float(r["null_hi"]) for r in m1])
    comb = cor_above | np.nan_to_num(above_a, nan=0).astype(bool) if len(cor_above) == len(above_a) else cor_above
    last = np.where(comb)[0].max() if comb.any() else -1; outcome = ("above the null throughout" if comb.all() else ("never above the null" if not comb.any() else f"combined breakdown at rank {last + w} of {n} ({(last + w) / n:.0%} of the list)"))
    el = ~np.isnan(oa); out.mkdir(parents=True, exist_ok=True)
    rec = dict(port=b.port, config=config, variant=variant, functions=n, eligible_pairs=int(el.sum()), form_A_mean=float(np.nanmean(oa)) if el.any() else None, form_B_mean=float(np.nanmean(ob)) if el.any() else None,
               null_form_A_mean=float(np.nanmean(NA)), null_form_A_range=[float(np.nanmin(NA.mean(axis=1))), float(np.nanmax(NA.mean(axis=1)))], null_form_B_mean=float(np.nanmean(NB)),
               share_windows_above_null_A=float(np.nanmean(above_a.astype(float))), combined_outcome=outcome, window=w, draws=draws)
    json.dump(rec, open(out / f"{b.port}_{config}_{variant}_m4.json", "w"), indent=1); return rec

STORED = HERE.parent / "results" / "e19"
def check(port, config, variant, r1, r4, r2, out):
    """mode orig only: do the copies of M1 and M4 reproduce the stored outputs of the frozen scripts exactly?"""
    s1 = json.load(open(STORED / "map_v2_m1" / f"{port}_{config}_{variant}_m1.json")); s4 = json.load(open(STORED / "map_v2_m4" / f"{port}_{config}_{variant}_m4.json"))
    st = Counter(r["state"] for r in csv.DictReader(open(STORED / "map_v2_variants" / f"{port}_{config}_{variant}_functions.csv")))
    res = dict(m1_outcome=s1["outcome"] == r1["outcome"], m1_overall=abs(s1["corroboration_overall"] - r1["corroboration_overall"]) < 1e-12, m1_null=abs(s1["null_corroboration_overall"] - r1["null_corroboration_overall"]) < 1e-12,
               m4_eligible=s4["eligible_pairs"] == r4["eligible_pairs"], m4_A=abs(s4["form_A_mean"] - r4["form_A_mean"]) < 1e-12, m4_null=abs(s4["null_form_A_mean"] - r4["null_form_A_mean"]) < 1e-12, m4_outcome=s4["combined_outcome"] == r4["combined_outcome"],
               states=dict(st) == {k: v_ for k, v_ in r2["states"].items() if v_})
    (out / "check").mkdir(parents=True, exist_ok=True); json.dump(res, open(out / "check" / f"{port}_{config}_{variant}_check.json", "w"), indent=1)
    print("REPLICATION", port, config, variant, "ALL IDENTICAL" if all(res.values()) else "DIFFERENCES " + str({k: x for k, x in res.items() if not x}), flush=True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("port"); ap.add_argument("config"); ap.add_argument("--mode", required=True, choices=["nf", "ctl", "nonly", "orig"]); ap.add_argument("--views", default=",".join(V.VARIANTS))
    ap.add_argument("--draws", type=int, default=200); ap.add_argument("--no-rewired", action="store_true"); a = ap.parse_args()
    out = Path(a.out) / a.mode
    b = ND.NFPortData(a.port, fmode={"nf": "nf", "ctl": "ctl", "nonly": "orig", "orig": "orig"}[a.mode], names=(a.mode == "orig")); v = V.Variants(b, DD.D / f"{a.port}_pairnull_G2_inscope.csv"); graphs = R.load_graphs(a.port)
    for variant in a.views.split(","):
        r2 = m2_cell(b, v, a.config, variant, out / "m2"); r1 = m1_cell(b, v, a.config, variant, a.draws, out / "m1"); r4 = m4_cell(b, v, a.config, variant, graphs, a.draws, out / "m4", out / "m1")
        print(a.port, a.config, variant, a.mode, dict(r2["states"]), "| M1", r1["outcome"], "corr %.3f" % r1["corroboration_overall"], "| M4 A %.3f B %.3f" % (r4["form_A_mean"], r4["form_B_mean"]), "|", r4["combined_outcome"], flush=True)
        if a.mode == "orig": check(a.port, a.config, variant, r1, r4, r2, out)
        if not a.no_rewired: R.run_cell(b, v, a.config, variant, graphs, out / "rewired", out / "m1", (STORED / "map_v2_m4" / f"{a.port}_{a.config}_{variant}_m4.json") if a.mode == "orig" else None)

if __name__ == "__main__": main()
