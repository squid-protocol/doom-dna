"""DOOM-E22 comment arm scoring (registered: preregistration/E22_LAYER_MONITOR.md sections D, F, I). Frozen with
e22_comments.py before any run. Reads results/e22/comment_arm/ and the WORK docs (row ids only), writes
results/e22/comment_arm/E22_COMMENT_SCORES.md and scores.csv. P1 needs the audit and is reported as pending here.

Deviations recorded at freeze:
* S-1 P2 comparator: E12 committed full lists only for G2, S and E3c. For F0 and F1c the recall is bounded from above by
  E12's committed true-pair count divided by the E22 denominator (conservative for P2).
* S-2 Name key exactly as E12 scored translations: e7_names.name_key equal and not in the E7 stoplist.
* S-3 (2026-11-29, after the first scoring run was read): E9's engine_row and E12's list rows index the scanner table
  built with min_loc=3 (scan rows with loc >= 3, in scan order), not all scan rows. The frozen scorer joined them to the
  comment arm's all-row index, so the text-arbiter precision and the P2 comparators were computed on the wrong
  functions. Fixed by converting rows with to_trow / from_trow (verified: names line up exactly on linuxdoom,
  kocoa-doom, gore, managed-doom). The wrong output is kept as E22_COMMENT_SCORES_superseded_S3.md. Nothing else changed.
usage: python3 -I e22_comment_score.py
"""
import csv, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e22_comments as E
import e7_names as N

REPO = HERE.parent
ARM = REPO / "results" / "e22" / "comment_arm"
T9 = Path("/srv/storage_16tb/projects/doom-e7-work/e9/results/truth")
E12 = REPO / "results" / "e12"
STOP = frozenset(l.strip() for l in open("/srv/storage_16tb/projects/doom-dna-worktrees/e7-three-trees/manifest/name_stoplist.txt")
                 if l.strip() and not l.startswith("#"))
SL = E.VF + E.BF + E.RA


def to_trow(funcs):
    m, k = {}, 0
    for f in funcs:
        if f["loc"] >= 3:
            m[f["row"]] = k; k += 1
    return m


def wilson(k, n, z=1.959964):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def nk(a, b):
    x, y = N.name_key(a), N.name_key(b)
    return bool(x and y and x == y and x not in STOP)


def read_pairs(prog, variant):
    p = ARM / f"pairs_{prog}_{variant}.csv"
    return list(csv.DictReader(open(p))) if p.exists() else None


def text_truth():
    import pandas as pd
    fn = pd.read_csv(T9 / "functions.csv", dtype=str); pr = pd.read_csv(T9 / "pairs.csv", dtype=str)
    fn = fn[fn.engine_row.notna() & (fn.engine_row != "")]; fn["row"] = fn.engine_row.astype(float).astype(int)
    h = {(r.program, r.func_id): r.body_hash for r in fn.itertuples()}
    pr = pr[(pr.prog_a == "linuxdoom") | (pr.prog_b == "linuxdoom")].copy(); pr["jaccard"] = pr.jaccard.astype(float)
    a = pr.prog_a == "linuxdoom"; pr["port"] = np.where(a, pr.prog_b, pr.prog_a)
    pr["pf"] = np.where(a, pr.func_b, pr.func_a); pr["rf"] = np.where(a, pr.func_a, pr.func_b)
    pr["ph"] = [h.get((p, f)) for p, f in zip(pr.port, pr.pf)]; pr["rh"] = [h.get(("linuxdoom", f)) for f in pr.rf]
    pr = pr.dropna(subset=["ph", "rh"])
    hash_of = defaultdict(dict)
    for r in fn.itertuples(): hash_of[r.program][r.row] = r.body_hash
    j06 = defaultdict(set)
    for r in pr[pr.jaccard >= 0.6].itertuples(): j06[r.port].add((r.ph, r.rh))
    return hash_of, j06


def doc_rows(prog):
    d = json.load(open(E.WORK / "docs" / f"{prog}_primary.json"))
    return {int(k) for k in d["ref"]}, {int(k) for k in d["port"]}


def name_denominator(prog, rf, pf, ref_obs, port_obs):
    """ref rows with at least one name-key partner, both sides observable; returns set of (r, p) true pairs and ref set."""
    by = defaultdict(list)
    for f in pf:
        if f["row"] in port_obs:
            k = N.name_key(f["name"])
            if k and k not in STOP: by[k].append(f["row"])
    pairs, refs = set(), set()
    for f in rf:
        if f["row"] not in ref_obs: continue
        k = N.name_key(f["name"])
        if k and k not in STOP and by.get(k):
            refs.add(f["row"]); pairs.update((f["row"], p) for p in by[k])
    return pairs, refs


def cluster_boot(flags, clusters, B=10000, seed=224):
    if not flags: return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed); cl = defaultdict(list)
    for f, c in zip(flags, clusters): cl[c].append(f)
    keys = list(cl); sums = np.array([sum(cl[k]) for k in keys]); ns = np.array([len(cl[k]) for k in keys])
    idx = rng.integers(0, len(keys), size=(B, len(keys)))
    est = sums[idx].sum(1) / np.maximum(ns[idx].sum(1), 1)
    return (float(np.percentile(est, 2.5)), float(np.percentile(est, 97.5)))


def e12_comparator(prog, denom_pairs, denom_refs, rf, pf):
    out = {}
    lp = E12 / f"lists_{prog}.json"
    rback = {v: k for k, v in to_trow(rf).items()}; pback = {v: k for k, v in to_trow(pf).items()}
    rloc = {f["row"]: f["loc"] for f in rf}; ploc = {f["row"]: f["loc"] for f in pf}
    rname = {f["row"]: f["name"] for f in rf}; pname = {f["row"]: f["name"] for f in pf}
    if lp.exists():
        L = json.load(open(lp))
        for rung, lst in L.items():
            lst = [(pback.get(a, -1), rback.get(b, -1)) for a, b, _ in lst]
            lst = [(a, b) for a, b in lst if ploc.get(a, 0) >= 6 and rloc.get(b, 0) >= 6]
            tr = sum(nk(rname.get(b, ""), pname.get(a, "")) for a, b in lst)
            got = {b for a, b in lst if (b, a) in denom_pairs}
            out[rung] = dict(emitted=len(lst), precision=tr / len(lst) if lst else float("nan"),
                             recall=len(got) / len(denom_refs) if denom_refs else float("nan"), bound=False)
    tp = E12 / "e12_table.csv"
    for row in csv.DictReader(open(tp)):
        if row["program"] == prog and row["N"] == "full" and row.get("truth") == "name" and row["rung"] in ("F0|0.01|0.8", "F1c|0.01|0.8"):
            t, f = int(float(row["true"] or 0)), int(float(row["false"] or 0))
            out[row["rung"].split("|")[0]] = dict(emitted=t + f, precision=t / (t + f) if t + f else float("nan"),
                                                  recall=min(1.0, t / len(denom_refs)) if denom_refs else float("nan"), bound=True)
    return out


def e12_room4doom():
    f0 = gate = None
    for row in csv.DictReader(open(E12 / "e12_table.csv")):
        if row["program"] == "room4doom":
            if row["rung"] == "F0|0.01|0.8" and row["N"] == "full": f0 = int(float(row["emitted"] or 0))
            if row["rung"] == "GATE": gate = row.get("passes")
    return f0, gate


def main():
    hash_of, j06 = text_truth()
    rows, S = [], {}
    for prog in E.PROGRAMS:
        sp = ARM / f"summary_{prog}.json"
        if not sp.exists(): continue
        summ = json.load(open(sp)); rf = E.load_functions(E.REF); pf = E.load_functions(prog)
        rmap = {f["row"]: f for f in rf}; pmap = {f["row"]: f for f in pf}
        ref_obs, port_obs = doc_rows(prog)
        dpairs, drefs = name_denominator(prog, rf, pf, ref_obs, port_obs)
        rec = dict(program=prog, cls=E.CLASS[prog], eligible=summ["eligible"], ref_docs=summ["primary"]["ref_docs"],
                   port_docs=summ["primary"]["port_docs"], ambiguous=summ["primary"]["ambiguous"],
                   cutoff=summ["primary"]["cutoff"], name_denominator=len(drefs))
        variants = {}
        for v in ("primary", "unmasked", "strict", "codekept", "fullgap", "dedup", "entrapment"):
            pr = read_pairs(prog, v)
            if pr is None: continue
            lin = [p for p in pr if p["ref_program"] == E.REF]
            flags = [nk(p["ref_name"], p["port_name"]) for p in lin]
            variants[v] = dict(emitted=len(pr), true=sum(flags), pairs={(int(p["ref_row"]), int(p["port_row"])) for p in lin})
            if v == "primary":
                k = sum(flags); n = len(lin)
                rec.update(emitted=n, name_true=k, name_precision=k / n if n else float("nan"))
                lo, hi = wilson(k, n); rec.update(name_prec_lo=lo, name_prec_hi=hi)
                blo, bhi = cluster_boot(flags, [p["port_file"] for p in lin]); rec.update(boot_lo=blo, boot_hi=bhi)
                got = {int(p["ref_row"]) for p in lin if (int(p["ref_row"]), int(p["port_row"])) in dpairs}
                rec["name_recall"] = len(got) / len(drefs) if drefs else float("nan")
                rec["per1000_eligible"] = 1000 * n / max(summ["eligible"], 1)
                rec["per1000_linuxdoom"] = 1000 * n / 689
                byleak = defaultdict(lambda: [0, 0])
                for p, fl in zip(lin, flags):
                    byleak[p["ref_leak"]][0] += fl; byleak[p["ref_leak"]][1] += 1
                rec["by_leak"] = {k2: f"{a}/{b}" for k2, (a, b) in byleak.items()}
                if prog in SL:
                    lab = tr = 0; pt = to_trow(pf); rt = to_trow(rf)
                    for p in lin:
                        ph = hash_of.get(prog, {}).get(pt.get(int(p["port_row"]), -1)); rh = hash_of.get("linuxdoom", {}).get(rt.get(int(p["ref_row"]), -1))
                        if ph is None or rh is None: continue
                        lab += 1; tr += (ph, rh) in j06.get(prog, set())
                    rec.update(text_labelled=lab, text_true=tr, text_precision=tr / lab if lab else float("nan"))
            if v == "entrapment":
                q = sum(1 for p in pr if p["ref_program"] in E.SA)
                rec.update(entrap_emitted=len(pr), entrap_quake=q, entrap_rate=q / len(pr) if pr else 0.0)
        if "unmasked" in variants and "primary" in variants:
            um = variants["unmasked"]; pm = variants["primary"]
            rec["unmasked_precision"] = um["true"] / um["emitted"] if um["emitted"] else float("nan")
            rec["mask_retention"] = len(pm["pairs"] & um["pairs"]) / len(um["pairs"]) if um["pairs"] else float("nan")
        for v in ("strict", "codekept", "fullgap", "dedup"):
            if v in variants:
                x = variants[v]; rec[f"{v}_emitted"] = x["emitted"]; rec[f"{v}_precision"] = x["true"] / x["emitted"] if x["emitted"] else float("nan")
        if prog in ("kocoa-doom", "managed-doom"):
            rec["comparator"] = e12_comparator(prog, dpairs, drefs, rf, pf)
        rows.append(rec); S[prog] = rec
        print(prog, {k: rec.get(k) for k in ("emitted", "name_precision", "name_recall")}, flush=True)

    # ---------------------------------------------------------------- predictions
    P = []
    def g(p, k): return S.get(p, {}).get(k, float("nan"))
    k1 = [(p, g(p, "name_precision")) for p in E.VF if g(p, "emitted") >= 50]
    P.append(("K1 (check)", "VF name-key precision >= 0.90 where >= 50 emitted", ", ".join(f"{p} {v:.3f}" for p, v in k1),
              "PASSED" if k1 and all(v >= 0.90 for _, v in k1) else "FAILED"))
    k2 = [(p, g(p, "per1000_eligible")) for p in E.UN]
    P.append(("K2 (check)", "UN false pairs <= 1 per 1,000 eligible", ", ".join(f"{p} {v:.2f}" for p, v in k2),
              "PASSED" if all(v <= 1 for _, v in k2) else "FAILED"))
    f0, gate = e12_room4doom()
    P.append(("K3 (check)", "room4doom >= 20 comment pairs; F0 and gated E3c attach none",
              f"emitted {g('room4doom', 'emitted')}; E12 F0 emitted {f0}; gate passes {gate}",
              "PASSED" if g("room4doom", "emitted") >= 20 and (f0 == 0) and str(gate) in ("False", "0", "false") else "FAILED"))
    p1 = [(p, g(p, "emitted"), g(p, "name_precision")) for p in ("mochadoom", "kocoa-doom", "gore")]
    P.append(("P1 (primary)", "audited precision >= 0.85 on each of mochadoom, kocoa-doom, gore with >= 30 emitted",
              "; ".join(f"{p}: emitted {e}, name-key precision {v:.3f}" for p, e, v in p1) + " (audit pending)",
              "PENDING AUDIT" if sum(e >= 30 for _, e, _ in p1) >= 2 else "FAILED (fewer than 2 scorable)"))
    p2 = []
    for p in ("kocoa-doom", "managed-doom"):
        den = g(p, "name_denominator"); r = g(p, "name_recall"); comp = S.get(p, {}).get("comparator", {})
        ok_rungs = {k: v for k, v in comp.items() if v["precision"] == v["precision"] and v["precision"] >= 0.5}
        best = max([v["recall"] for v in ok_rungs.values()], default=0.0)
        p2.append((p, den, r, best, ",".join(ok_rungs) or "none"))
    p2ok = all(den >= 20 for _, den, _, _, _ in p2)
    P.append(("P2 (primary)", "comment recall exceeds best code rung (precision >= 0.5) by >= 0.20 on kocoa-doom and managed-doom",
              "; ".join(f"{p}: denominator {d}, comment recall {r:.3f}, best rung {b:.3f} ({n})" for p, d, r, b, n in p2),
              ("UNSCORABLE" if not p2ok else ("PASSED" if all(r - b >= 0.20 for _, _, r, b, _ in p2) else "FAILED"))))
    p3a = [(p, g(p, "per1000_eligible")) for p in E.UN + ["helion", "rust-doom"]]
    p3b = [(p, g(p, "per1000_eligible")) for p in E.SA]
    p3c = [(p, g(p, "entrap_rate")) for p in SL + E.TR if p in S]
    ok3 = all(v <= 1 for _, v in p3a) and all(v <= 5 for _, v in p3b) and all(v <= 0.01 for _, v in p3c)
    P.append(("P3 (primary)", "UN, helion, rust-doom <= 1 per 1,000; quake <= 5; entrapment <= 1% on SL and TR",
              "; ".join(f"{p} {v:.2f}" for p, v in p3a + p3b) + "; max entrapment " + (f"{max(v for _, v in p3c):.4f}" if p3c else "n/a"),
              "PASSED" if ok3 else "FAILED"))
    p4 = []
    for p in E.VF + ["mochadoom", "kocoa-doom", "gore"]:
        if p not in S or not (S[p].get("unmasked_precision") == S[p].get("unmasked_precision")): continue
        drop = S[p]["unmasked_precision"] - S[p]["name_precision"]; ret = S[p]["mask_retention"]
        p4.append((p, drop, ret, drop <= 0.05 and ret >= 0.70))
    P.append(("P4 (primary)", "masking: precision drop <= 0.05 and retention >= 0.70 on >= 80% of VF + mochadoom, kocoa-doom, gore",
              "; ".join(f"{p} drop {d:+.3f} ret {r:.2f}" for p, d, r, _ in p4),
              "PASSED" if p4 and sum(ok for *_, ok in p4) / len(p4) >= 0.8 else "FAILED"))

    # ---------------------------------------------------------------- write
    keys = sorted({k for r in rows for k in r if k not in ("comparator", "by_leak")})
    with open(ARM / "scores.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    with open(ARM / "E22_COMMENT_SCORES.md", "w") as fh:
        fh.write("# E22 comment arm: generated scores (registered analysis; frozen code)\n\n")
        fh.write("| program | class | eligible | ref docs | port docs | cutoff | emitted | name-key precision (95% Wilson; file bootstrap) | text precision (SL) | name recall | per 1,000 | masked vs unmasked precision, retention | entrapment |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            cut = f"{r['cutoff']:.3f}" if r.get("cutoff") is not None else "none"
            np_ = f"{r['name_precision']:.3f} ({r['name_prec_lo']:.2f}-{r['name_prec_hi']:.2f}; {r['boot_lo']:.2f}-{r['boot_hi']:.2f})" if r.get("emitted") else "-"
            tp = f"{r['text_precision']:.3f} ({r['text_true']}/{r['text_labelled']})" if r.get("text_labelled") else "-"
            mk = f"{r.get('unmasked_precision', float('nan')):.3f} -> {r.get('name_precision', float('nan')):.3f}, {r.get('mask_retention', float('nan')):.2f}"
            en = f"{r.get('entrap_quake', '-')}/{r.get('entrap_emitted', '-')}"
            fh.write(f"| {r['program']} | {r['cls']} | {r['eligible']} | {r['ref_docs']} | {r['port_docs']} | {cut} | {r.get('emitted', 0)} | {np_} | {tp} | {r.get('name_recall', float('nan')):.3f} | {r.get('per1000_eligible', 0):.2f} | {mk} | {en} |\n")
        fh.write("\n## Predictions\n\n| prediction | registered | observed | result |\n|---|---|---|---|\n")
        for a, b, c, d in P:
            fh.write(f"| {a} | {b} | {c} | {d} |\n")
        fh.write("\n## Sensitivities (emitted, name-key precision)\n\n| program | strict | code kept | full-gap header | de-duplicated |\n|---|---|---|---|---|\n")
        for r in rows:
            cell = lambda v: f"{r.get(v + '_emitted', '-')}, {r.get(v + '_precision', float('nan')):.3f}" if (v + "_emitted") in r else "-"
            fh.write(f"| {r['program']} | {cell('strict')} | {cell('codekept')} | {cell('fullgap')} | {cell('dedup')} |\n")
        fh.write("\n## Precision by leak class of the linuxdoom document (primary)\n\n")
        for r in rows:
            if r.get("by_leak"): fh.write(f"* {r['program']}: {r['by_leak']}\n")
        fh.write("\n## P2 comparators\n\n")
        for p in ("kocoa-doom", "managed-doom"):
            for k, v in S.get(p, {}).get("comparator", {}).items():
                fh.write(f"* {p} {k}: emitted {v['emitted']}, name-key precision {v['precision']:.3f}, recall {v['recall']:.3f}{' (upper bound)' if v['bound'] else ''}\n")
    print("wrote", ARM / "E22_COMMENT_SCORES.md")


if __name__ == "__main__":
    main()
