"""DOOM-E24 analysis (registered section F; frozen with e24_runner.py before the smoke test).
Reads results/e24/runs/<lineage>.json, writes results/e24/E24_SCORES.md.
* D_L = -(Theil-Sen slope of retention on age) * (span of the snapshots used); for a pair (X, Y) both are computed on the
  snapshots where both are observable (>= 4 required).
* P1: D_T - D_C > 0; P2: D_C - D_N > 0; one-sided exact Wilcoxon over lineages; Holm over P1, P2 within each bound;
  pass needs >= 8 lineages and Holm p < 0.05 under bound A and bound B.
* Bootstrap: 2,000 draws of linuxdoom source files with replacement (seed 241); each layer's cohort functions in the drawn
  files are taken, retention recomputed per snapshot, the paired difference recomputed; percentile 95% interval.
* S1 relative (D / fitted retention at the first common snapshot) and log-odds (logit fit first - logit fit last).
* S2 collinearity r(age, log eligible), downsampling (mean over 10 draws), lineage fixed-effects model per layer.
* S3 Kendall tau between the observed order of median D and the cross-port order B, T, V, F, C, N (most lost first).
usage: python3 -I e24_analysis.py
"""
import json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "results" / "e24" / "runs"
SCORED = ["chocolate-doom", "woof", "prboom-plus", "doomretro", "odamex", "gzdoom", "srb2", "inter-doom"]
LAYERS = ["N", "T", "B", "C", "V", "F"]
ORDER = ["B", "T", "V", "F", "C", "N"]


def series(snaps, bound):
    k = "retention_A" if bound == "A" else "retention_B"
    return [(s["age"], s.get(k)) for s in snaps]


def dstat(pts):
    pts = [(a, r) for a, r in pts if r is not None]
    if len(pts) < 4: return None
    a = np.array([p[0] for p in pts]); r = np.array([p[1] for p in pts])
    sl = stats.theilslopes(r, a).slope
    return -sl * (a.max() - a.min()), sl, a, r


def paired(lx, ly, bound):
    sx, sy = series(lx["snapshots"], bound), series(ly["snapshots"], bound)
    common = [(i, a) for i, ((a, x), (_, y)) in enumerate(zip(sx, sy)) if x is not None and y is not None]
    if len(common) < 4: return None
    idx = [i for i, _ in common]
    dx = dstat([sx[i] for i in idx]); dy = dstat([sy[i] for i in idx])
    return dx[0] - dy[0], dx, dy, idx


def retention_from_states(states, cohort_fs, i, bound):
    vals = [states[f][i] for f in cohort_fs]
    vals = [v for v in vals if v != -1]
    if not vals: return None
    kept = sum(1 for v in vals if v == 1)
    if bound == "A": return kept / len(vals)
    dec = [v for v in vals if v is not None]
    return kept / len(dec) if dec else None


def boot(run, X, Y, bound, idx, B=2000, seed=241):
    lx, ly = run["layers"][X], run["layers"][Y]
    files = sorted({v["file"] for v in list(lx["per_function"].values()) + list(ly["per_function"].values())})
    byfile = {L: defaultdict(list) for L in (X, Y)}
    for L, lay in ((X, lx), (Y, ly)):
        for f, v in lay["per_function"].items(): byfile[L][v["file"]].append(f)
    st = {X: {f: v["states"] for f, v in lx["per_function"].items()}, Y: {f: v["states"] for f, v in ly["per_function"].items()}}
    ages = [run["snapshots"][i]["age"] for i in idx]
    rng = np.random.default_rng(seed); out = []
    for _ in range(B):
        draw = rng.choice(files, size=len(files), replace=True)
        d = []
        for L in (X, Y):
            fs = [f for fl in draw for f in byfile[L].get(fl, [])]
            if not fs: d.append(None); break
            pts = [(ages[k], retention_from_states(st[L], fs, i, bound)) for k, i in enumerate(idx)]
            r = dstat(pts); d.append(r[0] if r else None)
        if None not in d: out.append(d[0] - d[1])
    return (float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))) if out else (float("nan"), float("nan"))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0] * len(ps); m = len(ps); run = 0
    for k, i in enumerate(order):
        run = max(run, min(1, (m - k) * ps[i])); adj[i] = run
    return adj


def logit(p):
    p = min(max(p, 1e-3), 1 - 1e-3); return math.log(p / (1 - p))


def main():
    runs = {l: json.load(open(RUNS / f"{l}.json")) for l in SCORED if (RUNS / f"{l}.json").exists()}
    L = ["# E24 layer half-life: generated scores (registered analysis)\n"]
    res = {}
    for bound in ("A", "B"):
        tests = {}
        for name, X, Y in (("P1", "T", "C"), ("P2", "C", "N")):
            rows = []
            for lin, run in runs.items():
                pr = paired(run["layers"][X], run["layers"][Y], bound)
                if pr is None: continue
                diff, dx, dy, idx = pr
                ci = boot(run, X, Y, bound, idx)
                fx = dx[1] * dx[2] + (np.median(dx[3]) - dx[1] * np.median(dx[2])); fy = dy[1] * dy[2] + (np.median(dy[3]) - dy[1] * np.median(dy[2]))
                rel = dx[0] / max(fx[0], 1e-6) - dy[0] / max(fy[0], 1e-6)
                lo = (logit(fx[0]) - logit(fx[-1])) - (logit(fy[0]) - logit(fy[-1]))
                rows.append(dict(lineage=lin, diff=diff, D_X=dx[0], D_Y=dy[0], ci=ci, n=len(idx), rel=rel, logodds=lo))
            ok = len(rows) >= 8
            p = stats.wilcoxon([r["diff"] for r in rows], alternative="greater", method="exact").pvalue if len(rows) >= 2 and any(r["diff"] != 0 for r in rows) else float("nan")
            prel = stats.wilcoxon([r["rel"] for r in rows], alternative="greater", method="exact").pvalue if len(rows) >= 2 else float("nan")
            plo = stats.wilcoxon([r["logodds"] for r in rows], alternative="greater", method="exact").pvalue if len(rows) >= 2 else float("nan")
            tests[name] = dict(rows=rows, testable=ok, p=p, p_rel=prel, p_logodds=plo)
        adj = holm([tests["P1"]["p"], tests["P2"]["p"]]) if all(not math.isnan(tests[k]["p"]) for k in ("P1", "P2")) else [float("nan")] * 2
        tests["P1"]["p_holm"], tests["P2"]["p_holm"] = adj
        res[bound] = tests
    for name, label in (("P1", "comments outlast code text: D_T - D_C > 0"), ("P2", "names outlast comments: D_C - D_N > 0")):
        A, B = res["A"][name], res["B"][name]
        testable = A["testable"] and B["testable"]
        passed = testable and A["p_holm"] < 0.05 and B["p_holm"] < 0.05
        L.append(f"\n## {name} ({label}): **{'UNTESTABLE' if not testable else ('PASSED' if passed else 'FAILED')}**\n")
        for bound in ("A", "B"):
            t = res[bound][name]
            L.append(f"\nBound {bound}: {len(t['rows'])} lineages; Wilcoxon one-sided p {t['p']:.4f}, Holm {t['p_holm']:.4f}; relative-scale p {t['p_rel']:.4f}; log-odds p {t['p_logodds']:.4f}\n")
            L.append("| lineage | snapshots used | D first layer | D second layer | difference | bootstrap 95% |\n|---|---|---|---|---|---|")
            for r in t["rows"]: L.append(f"| {r['lineage']} | {r['n']} | {r['D_X']:.3f} | {r['D_Y']:.3f} | {r['diff']:+.3f} | {r['ci'][0]:+.3f} to {r['ci'][1]:+.3f} |")
    # S2
    L.append("\n## S2 growth\n\n| lineage | r(age, log eligible) | identifiable |\n|---|---|---|")
    for lin, run in runs.items():
        a = [s["age"] for s in run["snapshots"]]; n = [math.log(max(s.get("port_eligible_nontest", s["eligible"]), 1)) for s in run["snapshots"]]
        r = float(np.corrcoef(a, n)[0, 1]) if len(a) > 2 else float("nan")
        L.append(f"| {lin} | {r:.3f} | {'no' if abs(r) > 0.9 else 'yes'} |")
    for name, X, Y in (("P1", "T", "C"), ("P2", "C", "N")):
        diffs = []
        for lin, run in runs.items():
            ds = run.get("downsample")
            if not ds: continue
            mx, my = {}, {}
            for draw in ds:
                for Lr, store in ((X, mx), (Y, my)):
                    for i, s in enumerate(draw[Lr]["snapshots"]):
                        store.setdefault(i, []).append(s["retention_A"])
            ages = [s["age"] for s in run["snapshots"]]
            sx = [(ages[i], (np.mean([v for v in mx[i] if v is not None]) if any(v is not None for v in mx[i]) else None)) for i in sorted(mx)]
            sy = [(ages[i], (np.mean([v for v in my[i] if v is not None]) if any(v is not None for v in my[i]) else None)) for i in sorted(my)]
            common = [i for i, ((_, x), (_, y)) in enumerate(zip(sx, sy)) if x is not None and y is not None]
            if len(common) < 4: continue
            dx, dy = dstat([sx[i] for i in common]), dstat([sy[i] for i in common])
            diffs.append(dx[0] - dy[0])
        p = stats.wilcoxon(diffs, alternative="greater", method="exact").pvalue if len(diffs) >= 2 else float("nan")
        L.append(f"\nS2 downsampling, {name} (bound A): {len(diffs)} lineages, median difference {np.median(diffs) if diffs else float('nan'):+.3f}, one-sided p {p:.4f}")
    L.append("\n### Fixed-effects model per layer (retention ~ age + log eligible + lineage; bound A)\n")
    for lay in LAYERS:
        Xs, ys, lab = [], [], []
        lins = list(runs)
        for li, (lin, run) in enumerate(runs.items()):
            for s, snap in zip(run["layers"][lay]["snapshots"], run["snapshots"]):
                if s.get("retention_A") is None: continue
                row = [s["age"], math.log(max(snap.get("port_eligible_nontest", snap["eligible"]), 1))] + [1.0 if j == li else 0.0 for j in range(len(lins))]
                Xs.append(row); ys.append(s["retention_A"])
        if len(ys) > len(lins) + 2:
            beta = np.linalg.lstsq(np.array(Xs), np.array(ys), rcond=None)[0]
            L.append(f"* {lay}: age coefficient {beta[0]:+.4f} per year, log-size coefficient {beta[1]:+.4f} ({len(ys)} points)")
        else:
            L.append(f"* {lay}: too few points")
    # S3
    med = {}
    for lay in LAYERS:
        ds = []
        for lin, run in runs.items():
            d = dstat(series(run["layers"][lay]["snapshots"], "A"))
            if d: ds.append(d[0])
        if len(ds) >= 8: med[lay] = float(np.median(ds))
    obs = sorted(med, key=lambda k: -med[k]); pred = [l for l in ORDER if l in med]
    tau = stats.kendalltau([pred.index(l) for l in med], [obs.index(l) for l in med]).statistic if len(med) >= 3 else float("nan")
    L.append(f"\n## S3 ordering (bound A, layers observable in >= 8 lineages)\n\nmedian D: " + ", ".join(f"{k} {v:.3f}" for k, v in sorted(med.items(), key=lambda kv: -kv[1])) + f"\n\nobserved order (most lost first): {obs}; cross-port order: {pred}; Kendall tau {tau:.3f}")
    # sensitivities
    L.append("\n## Sensitivities (bound A, descriptive)\n")
    for sens in ("N_e12", "C_per_snapshot", "C_strict_masking"):
        L.append(f"\n### {sens}\n")
        for lin, run in runs.items():
            sv = run.get("sens", {}).get(sens)
            if not sv: continue
            d = dstat([(s["age"], s.get("retention_A")) for s in sv["snapshots"]])
            L.append(f"* {lin}: cohort {sv['cohort']}, D {d[0]:.3f}" if d else f"* {lin}: cohort {sv['cohort']}, D n/a")
    L.append("\n### Drop the earliest kept snapshot (P1, P2 differences, bound A)\n")
    for name, X, Y in (("P1", "T", "C"), ("P2", "C", "N")):
        diffs = []
        for lin, run in runs.items():
            sx, sy = series(run["layers"][X]["snapshots"], "A")[1:], series(run["layers"][Y]["snapshots"], "A")[1:]
            common = [i for i, ((_, x), (_, y)) in enumerate(zip(sx, sy)) if x is not None and y is not None]
            if len(common) < 4: continue
            diffs.append(dstat([sx[i] for i in common])[0] - dstat([sy[i] for i in common])[0])
        p = stats.wilcoxon(diffs, alternative="greater", method="exact").pvalue if len(diffs) >= 2 else float("nan")
        L.append(f"* {name}: {len(diffs)} lineages, median {np.median(diffs) if diffs else float('nan'):+.3f}, p {p:.4f}")
    L.append("\n## Per-lineage retention curves (bound A)\n")
    for lin, run in runs.items():
        L.append(f"\n**{lin}** (ages " + ", ".join(f"{s['age']:.1f}" for s in run["snapshots"]) + ")")
        for lay in LAYERS:
            v = run["layers"][lay]
            L.append(f"* {lay} (cohort {v['cohort']}): " + ", ".join("-" if s.get("retention_A") is None else f"{s['retention_A']:.2f}" for s in v["snapshots"]))
    (HERE.parent / "results" / "e24" / "E24_SCORES.md").write_text("\n".join(L) + "\n")
    print("wrote E24_SCORES.md")


if __name__ == "__main__":
    main()
