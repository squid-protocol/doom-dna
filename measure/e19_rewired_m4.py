"""E19 M4(b) with the REGISTERED rewired-graph null (E19_TWIN_ASSEMBLY.md section G M4(b) and M7(ii); plan results/e19/RUN_PLAN_REWIRED_NAMESFREE.md). New file; no frozen file is edited.

The statistic is e19_m4.py's, unchanged (Form A: all callees of the port function in the denominator; Form B: only callees that have a partner), over the SAME partner assignment
j*(i), states and M1 ordering of the cell. The null is DEGREE-PRESERVING CALL-GRAPH REWIRING: the directed double-edge swaps of structural_fingerprint.blind.rewired (E12's procedure,
10 swaps per edge, no self-loops or duplicate edges), applied to the table-level call graph that e19_m4 reads (distinct resolved caller->callee edges of the scan table), with the
partner assignment held fixed. 10 draws per kind; the OBSERVED RANGE (min to max of the draw means) is reported, not a 95% interval (as registered). Three kinds, all reported:
  P   the port's graph rewired (E12's convention; the headline null),
  R   the reference's graph rewired,
  PR  both rewired (draw d uses port draw d and reference draw d).
The null range stated as the null is the ENVELOPE over the three kinds (the more conservative reading, because the registration does not say which graph).
Seeds: numpy default_rng([192, d]) for the port, [192, 100 + d] for the reference (registered rewiring seed 192).
Windows: 10% of the M1 ordering, as in e19_m4; per window the null band is the min..max over the draws.
Usage (e11 venv): python e19_rewired_m4.py <out_dir> <port> [--m1dir DIR] [--prev DIR]"""
import sys, csv, json, argparse
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e19_states as ST, e19_data as DD, e19_variants as V, e19_ids as I, e19_m1 as M1, e19_m4 as M4
import e12_ladder as L
from structural_fingerprint import blind as BL
REPO = HERE.parent
DRAWS = 10; SEED = 192

def callee_sets(edges):
    out = {}
    for a, b in np.asarray(edges).reshape(-1, 2).tolist():
        if a != b: out.setdefault(int(a), set()).add(int(b))
    return out

def rewire_edges(edges, rng):
    """degree-preserving directed double-edge swaps (structural_fingerprint.blind.rewired) on a bare edge array"""
    e = np.asarray(edges, np.int64).reshape(-1, 2)
    if len(e) < 2: return e
    n = int(e.max()) + 1
    v = BL.BlindView("rewire", np.arange(n), np.zeros((n, 1)), np.zeros(n, np.int64), np.zeros(n), e)
    return BL.rewired(v, rng).edges

def cell_partners(b, v, config, variant):
    """partner, state and the M1 ordering of one cell, exactly as e19_m4.main builds them"""
    chs = v.channels(config, variant); pick = v.pick(variant); recs = []
    for i in b.pf:
        ev = pick(chs, i)
        if ev is None: recs.append((-1.0, i, None, None)); continue
        pc = [1.0 if ch.discrete else ch.percentile(i, ev.j) for ch in chs if ev.channel_states.get(ch.name) == ST.AGREE]
        recs.append((max(pc) if pc else -1.0, i, ev.j, ST.state(chs, i, ev)))
    recs.sort(key=lambda r: (-r[0], r[1]))
    return [r[1] for r in recs], {r[1]: r[2] for r in recs}, {r[1]: r[3] for r in recs}

def consistency(order, mapping, state, cp, cr, pj, prow_to_fid, cfid_to_row):
    """Form A and Form B per function in `order` (nan where not eligible): e19_m4's inner function, with the graphs passed in"""
    A, B = [], []
    for i in order:
        j = mapping.get(i); st = state[i]
        if j is None or j < 0 or st not in ("confirmed", "suggested"): A.append(np.nan); B.append(np.nan); continue
        cs = cp.get(pj[i], set())
        if not cs: A.append(np.nan); B.append(np.nan); continue
        rj = cfid_to_row.get(j); rc = cr.get(rj, set()) if rj is not None else set(); hit = mapped = 0
        for c in cs:
            f = prow_to_fid.get(c)
            if f is None or f not in mapping or mapping[f] is None or mapping[f] < 0: continue
            mapped += 1; mr = cfid_to_row.get(mapping[f]); hit += int(mr is not None and mr in rc)
        A.append(hit / len(cs)); B.append(hit / mapped if mapped else np.nan)
    return np.array(A), np.array(B)

def rewired_nulls(order, mapping, state, tp_edges, tl_edges, pj, prow_to_fid, cfid_to_row, w, draws=DRAWS, seed=SEED):
    """per kind (P, R, PR): per-draw mean Form A / B and per-draw windowed Form A (draws x windows)"""
    cp0, cr0 = callee_sets(tp_edges), callee_sets(tl_edges); res = {k: dict(A=[], B=[], WA=[]) for k in ("P", "R", "PR")}
    for d in range(draws):
        ep = rewire_edges(tp_edges, np.random.default_rng([seed, d])); er = rewire_edges(tl_edges, np.random.default_rng([seed, 100 + d]))
        for kind, (cp, cr) in (("P", (callee_sets(ep), cr0)), ("R", (cp0, callee_sets(er))), ("PR", (callee_sets(ep), callee_sets(er)))):
            a_, b_ = consistency(order, mapping, state, cp, cr, pj, prow_to_fid, cfid_to_row)
            res[kind]["A"].append(float(np.nanmean(a_)) if np.isfinite(a_).any() else float("nan")); res[kind]["B"].append(float(np.nanmean(b_)) if np.isfinite(b_).any() else float("nan"))
            res[kind]["WA"].append(M4.window_nan(a_, w))
    return res

def degree_check(e0, e1):
    """rewiring must keep every node's in- and out-degree, create no self-loop and no duplicate edge"""
    e0 = np.asarray(e0).reshape(-1, 2); e1 = np.asarray(e1).reshape(-1, 2); n = int(max(e0.max(), e1.max())) + 1
    same = (np.bincount(e0[:, 0], minlength=n) == np.bincount(e1[:, 0], minlength=n)).all() and (np.bincount(e0[:, 1], minlength=n) == np.bincount(e1[:, 1], minlength=n)).all()
    return bool(same and not (e1[:, 0] == e1[:, 1]).any() and len(set(map(tuple, e1.tolist()))) == len(e1))

def run_cell(b, v, config, variant, graphs, out, m1dir, prev_json=None, tag=""):
    tp_edges, tl_edges, pj, cj = graphs; prow_to_fid = {r: f for f, r in pj.items()}
    order, partner, state = cell_partners(b, v, config, variant); n = len(order); w = max(5, int(round(0.10 * n)))
    cp, cr = callee_sets(tp_edges), callee_sets(tl_edges)
    oa, ob = consistency(order, partner, state, cp, cr, pj, prow_to_fid, cj); wa = M4.window_nan(oa, w)
    nulls = rewired_nulls(order, partner, state, tp_edges, tl_edges, pj, prow_to_fid, cj, w)
    rec = dict(port=b.port, config=config, variant=variant, functions=n, eligible_pairs=int(np.isfinite(oa).sum()), form_A_obs=float(np.nanmean(oa)), form_B_obs=float(np.nanmean(ob)), window=w, draws=DRAWS)
    if prev_json is not None and Path(prev_json).exists():
        pv_ = json.load(open(prev_json)); rec["prev_form_A_obs"] = pv_["form_A_mean"]; rec["prev_form_B_obs"] = pv_["form_B_mean"]; rec["prev_label_shuffle_null_A"] = pv_["null_form_A_mean"]; rec["prev_eligible"] = pv_["eligible_pairs"]
        rec["observed_reproduces_prev"] = bool(abs(rec["form_A_obs"] - pv_["form_A_mean"]) < 1e-9 and abs(rec["form_B_obs"] - pv_["form_B_mean"]) < 1e-9 and rec["eligible_pairs"] == pv_["eligible_pairs"])
    env_hi = np.full(len(wa), -np.inf)
    for kind in ("P", "R", "PR"):
        A = np.array(nulls[kind]["A"]); B = np.array(nulls[kind]["B"]); WA = np.array(nulls[kind]["WA"])
        rec[f"null_{kind}_A_range"] = [float(np.nanmin(A)), float(np.nanmax(A))]; rec[f"null_{kind}_B_range"] = [float(np.nanmin(B)), float(np.nanmax(B))]
        env_hi = np.fmax(env_hi, np.nanmax(WA, axis=0))
        if kind == "P": p_hi = np.nanmax(WA, axis=0); p_lo = np.nanmin(WA, axis=0)
    rec["null_envelope_A_max"] = float(max(rec[f"null_{k}_A_range"][1] for k in ("P", "R", "PR"))); rec["null_envelope_B_max"] = float(max(rec[f"null_{k}_B_range"][1] for k in ("P", "R", "PR")))
    rec["observed_exceeds_envelope_A"] = bool(rec["form_A_obs"] > rec["null_envelope_A_max"]); rec["observed_exceeds_envelope_B"] = bool(rec["form_B_obs"] > rec["null_envelope_B_max"])
    ok = np.isfinite(wa)
    rec["share_windows_above_P_max"] = float(np.mean(wa[ok] > p_hi[ok])) if ok.any() else None; rec["share_windows_above_envelope_max"] = float(np.mean(wa[ok] > env_hi[ok])) if ok.any() else None
    m1f = Path(m1dir) / f"{b.port}_{config}_{variant}_m1.csv"
    if m1f.exists():
        m1 = list(csv.DictReader(open(m1f))); cor_above = np.array([float(r["corroboration_obs"]) > float(r["null_hi"]) for r in m1])
        for lab, hi_ in (("P", p_hi), ("envelope", env_hi)):
            ab = np.nan_to_num((wa > hi_).astype(float), nan=0).astype(bool)
            comb = (cor_above | ab) if len(cor_above) == len(ab) else cor_above
            last = np.where(comb)[0].max() if comb.any() else -1
            rec[f"combined_outcome_{lab}"] = ("above the null throughout" if comb.all() else ("never above the null" if not comb.any() else f"combined breakdown at rank {last + w} of {n} ({(last + w) / n:.0%} of the list)"))
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{b.port}_{config}_{variant}{tag}_rewired_windows.csv", "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["window_end_rank", "form_A_obs", "P_lo", "P_hi", "envelope_hi"])
        for k in range(len(wa)): wr.writerow([k + w, "" if np.isnan(wa[k]) else round(float(wa[k]), 4), "" if np.isnan(p_lo[k]) else round(float(p_lo[k]), 4), "" if np.isnan(p_hi[k]) else round(float(p_hi[k]), 4), round(float(env_hi[k]), 4)])
    json.dump(rec, open(out / f"{b.port}_{config}_{variant}{tag}_rewired.json", "w"), indent=1)
    print(b.port, config, variant, "A obs %.3f | null P %s R %s PR %s | exceeds envelope: A %s B %s | repro %s" % (rec["form_A_obs"], np.round(rec["null_P_A_range"], 3).tolist(), np.round(rec["null_R_A_range"], 3).tolist(),
          np.round(rec["null_PR_A_range"], 3).tolist(), rec["observed_exceeds_envelope_A"], rec["observed_exceeds_envelope_B"], rec.get("observed_reproduces_prev")), flush=True)
    return rec

def load_graphs(port):
    tp, _, _ = L.tables(port, "P"); tl, _, _ = L.tables("chocolate-doom", "P"); pj, _ = I.join(port, tp); cj, _ = I.join("chocolate-doom", tl)
    pe = tp.edges if tp.edges is not None else np.zeros((0, 2), np.int64); le = tl.edges if tl.edges is not None else np.zeros((0, 2), np.int64)
    return np.asarray(pe), np.asarray(le), pj, cj

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("port"); ap.add_argument("--m1dir", default=str(REPO / "results/e19/map_v2_m1")); ap.add_argument("--prev", default=str(REPO / "results/e19/map_v2_m4")); a = ap.parse_args()
    out = Path(a.out); b = DD.PortData(a.port); v = V.Variants(b, DD.D / f"{a.port}_pairnull_G2_inscope.csv"); graphs = load_graphs(a.port)
    for p_, e_ in (("port", graphs[0]), ("reference", graphs[1])):
        chk = degree_check(e_, rewire_edges(e_, np.random.default_rng([SEED, 999])))
        print("degree-preserving check", p_, chk, "edges", len(e_), flush=True)
        if not chk: raise SystemExit("rewiring failed its degree check")
    for config in ("full", "behaviour_blind"):
        for variant in V.VARIANTS:
            run_cell(b, v, config, variant, graphs, out, a.m1dir, Path(a.prev) / f"{a.port}_{config}_{variant}_m4.json")
if __name__ == "__main__": main()
