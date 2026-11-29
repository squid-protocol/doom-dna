"""DOOM-E22 audit scoring (P1). Committed with the sampler, before any rating.
Inputs: results/e22/audit/{prog}_key.csv, strata_weights.json, ratings_{claude,gemini}_{prog}.csv (item,verdict with
verdict in SAME/DIFFERENT/UNDECIDABLE). Rules A-1, A-2 in e22_audit_sample.py.
An item is undecidable if either reader says UNDECIDABLE; confirmed if both say SAME.
Output: results/e22/audit/E22_AUDIT_RESULTS.md
"""
import csv, json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
D = REPO / "results" / "e22" / "audit"
PROGS = ["gore", "doom-scheme", "dartdoom", "mochadoom", "kocoa-doom", "managed-doom", "room4doom"]
READERS = ["claude", "gemini"]


def load(prog, reader):
    p = D / f"ratings_{reader}_{prog}.csv"
    if not p.exists(): return None
    return {r["item"].strip(): r["verdict"].strip().upper() for r in csv.DictReader(open(p))}


def kappa(a, b):
    n = len(a)
    if n == 0: return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa = sum(a) / n; pb = sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def main():
    W = json.load(open(D / "strata_weights.json"))
    out, allA, allB = [], [], []
    for prog in PROGS:
        key = list(csv.DictReader(open(D / f"{prog}_key.csv")))
        R = {r: load(prog, r) for r in READERS}
        if any(v is None for v in R.values()):
            out.append((prog, "ratings missing")); continue
        st = {s: dict(n=0, conf=0, und=0) for s in ("dis", "agr", "decoy")}
        miss = 0
        for k in key:
            va, vb = R["claude"].get(k["item"]), R["gemini"].get(k["item"])
            if va is None or vb is None: miss += 1; continue
            allA.append(va == "SAME"); allB.append(vb == "SAME")
            s = st[k["stratum"]]
            if "UNDECIDABLE" in (va, vb): s["und"] += 1; continue
            s["n"] += 1; s["conf"] += (va == "SAME" and vb == "SAME")
        w = W[prog]; tot = w["dis"] + w["agr"]
        rate = lambda s: s["conf"] / s["n"] if s["n"] else float("nan")
        parts = [(w[s] / tot, rate(st[s])) for s in ("dis", "agr") if w[s] and st[s]["n"]]
        prec = sum(a * b for a, b in parts) / sum(a for a, _ in parts) if parts else float("nan")
        out.append((prog, dict(audited_precision=prec, disagree=f"{st['dis']['conf']}/{st['dis']['n']} (und {st['dis']['und']})",
                               agree=f"{st['agr']['conf']}/{st['agr']['n']} (und {st['agr']['und']})",
                               decoy=f"{st['decoy']['conf']}/{st['decoy']['n']} (und {st['decoy']['und']})",
                               weights=f"dis {w['dis']} / agr {w['agr']}", missing=miss)))
    k = kappa(allA, allB)
    res = {p: v for p, v in out if isinstance(v, dict)}
    scorable = [p for p in ("mochadoom", "kocoa-doom", "gore") if p in res]
    p1 = "PASSED" if len(scorable) >= 2 and all(res[p]["audited_precision"] >= 0.85 for p in scorable) else "FAILED"
    with open(D / "E22_AUDIT_RESULTS.md", "w") as fh:
        fh.write("# E22 audit (P1): generated results\n\n")
        fh.write(f"Readers: Claude subagent and Gemini (agy), code only, comments removed, identifiers masked. Kappa (SAME vs not) over all rated items: {k:.3f} (n = {len(allA)}).\n\n")
        fh.write("| program | audited precision (stratum-weighted) | name-disagree confirmed | name-agree confirmed | decoys confirmed (calibration) | emitted strata | missing |\n|---|---|---|---|---|---|---|\n")
        for p, v in out:
            if isinstance(v, dict):
                fh.write(f"| {p} | {v['audited_precision']:.3f} | {v['disagree']} | {v['agree']} | {v['decoy']} | {v['weights']} | {v['missing']} |\n")
            else:
                fh.write(f"| {p} | {v} | | | | | |\n")
        fh.write(f"\n**P1 (audited precision >= 0.85 on each of mochadoom, kocoa-doom, gore): {p1}**\n")
    print(open(D / "E22_AUDIT_RESULTS.md").read())


if __name__ == "__main__":
    main()
