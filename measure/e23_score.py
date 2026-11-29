"""DOOM-E23 scoring of the two arms (sections F, G; frozen with e23_layers.py before any run).
Writes results/e23/arms/E23_ARM_SCORES.md. V1, F1, R1 need the audit (scored by e23_audit_score.py); here they get their
scorability inputs (emitted >= 30, port observable >= 100, cutoff non-empty) and name precision only.
Name agreement for a pair (a, b): the E12 keys are equal and not stoplisted (e12), or that, or stems equal with >= 4
characters, not stoplisted, and no different explicit prefixes (hyb). This is the name_hyb match rule applied to a
given pair (the fallback-only and uniqueness conditions are about nominating a partner, not about scoring one).
usage: python3 -I e23_score.py
"""
import csv, json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_a, sys.argv = sys.argv, ["x"]
import e22_comments as E
import e22_names as NM
sys.argv = _a
ARMS = HERE.parent / "results" / "e23" / "arms"
SL = E.VF + E.BF + E.RA


def wilson(k, n, z=1.959964):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def agree(a, b, key):
    x, y = NM.key_e12(a), NM.key_e12(b)
    if x and y and x == y: return True
    if key == "e12": return False
    s, t = NM.stem(a), NM.stem(b)
    if not (s and t and s == t and len(s) >= 4 and s not in NM.STOP): return False
    pa, pb = NM.split_prefix(a)[0], NM.split_prefix(b)[0]
    return not (pa and pb and pa != pb)


def pairs(prog, layer, variant):
    p = ARMS / f"pairs_{prog}_{layer}_{variant}.csv"
    return list(csv.DictReader(open(p))) if p.exists() else []


def main():
    rows, L = [], []
    for prog in E.PROGRAMS:
        sp = ARMS / f"summary_{prog}.json"
        if not sp.exists(): continue
        s = json.load(open(sp))
        for layer in ("V", "F"):
            for variant in ("primary", "s2", "mocha_all", "go_fstrip", "dedup"):
                key = f"{layer}_{variant}"
                if key not in s: continue
                m = s[key]; pr = pairs(prog, layer, variant)
                rec = dict(program=prog, cls=s["cls"], layer=layer, variant=variant, eligible=s["eligible"], port_obs=m["port_obs"],
                           ref_obs=m["ref_obs"], cutoff=m.get("cutoff"), emitted=len(pr), ambiguous=m.get("ambiguous"),
                           identical_decoys=m.get("identical_decoys"))
                for k in ("hyb", "e12"):
                    t = sum(agree(p["ref_name"], p["port_name"], k) for p in pr)
                    rec[f"prec_{k}"] = t / len(pr) if pr else float("nan")
                lo, hi = wilson(sum(agree(p["ref_name"], p["port_name"], "hyb") for p in pr), len(pr)); rec["hyb_lo"], rec["hyb_hi"] = lo, hi
                rec["per1000"] = 1000 * len(pr) / max(s["eligible"], 1)
                for lab, a, b in (("3", 3, 3), ("4-5", 4, 5), ("6+", 6, 10 ** 9), ("2", 2, 2)):
                    sub = [p for p in pr if a <= int(p["ref_size"]) <= b]
                    rec[f"n_size{lab}"] = len(sub)
                    rec[f"prec_size{lab}"] = (sum(agree(p["ref_name"], p["port_name"], "hyb") for p in sub) / len(sub)) if sub else float("nan")
                ent = m.get("entrapment")
                if ent: rec.update(entrap_emitted=ent["emitted"], entrap_quake=ent["quake"])
                rec["scorable_for_audit"] = bool(len(pr) >= 30 and m["port_obs"] >= 100 and m.get("cutoff") is not None)
                rows.append(rec)
    P = lambda prog, layer, var="primary": next((r for r in rows if r["program"] == prog and r["layer"] == layer and r["variant"] == var), None)
    preds = []
    for layer in ("V", "F"):
        k1 = [(p, P(p, layer)) for p in E.VF if P(p, layer) and P(p, layer)["emitted"] >= 50]
        preds.append((f"K1 ({layer})", "VF name_hyb precision >= 0.90 where >= 50 emitted", ", ".join(f"{p} {r['prec_hyb']:.3f}" for p, r in k1),
                      "PASSED" if k1 and all(r["prec_hyb"] >= 0.90 for _, r in k1) else "FAILED"))
        k2 = [(p, P(p, layer)) for p in E.UN if P(p, layer)]
        preds.append((f"K2 ({layer})", "UN <= 1 false pair per 1,000 eligible", ", ".join(f"{p} {r['per1000']:.2f}" for p, r in k2),
                      "PASSED" if all(r["per1000"] <= 1 for _, r in k2) else "FAILED"))
    k3 = [(p, P(p, "F")) for p in ("gore", "doom-scheme")]
    preds.append(("K3", "F unscorable or < 30 emitted on gore and doom-scheme", ", ".join(f"{p} {r['emitted'] if r else 'n/a'}" for p, r in k3),
                  "PASSED" if all((r is None) or r["emitted"] < 30 or not r["scorable_for_audit"] for _, r in k3) else "FAILED"))
    c1 = []
    for layer in ("V", "F"):
        for p in E.UN:
            r = P(p, layer)
            if r: c1.append((f"{p}/{layer}", r["per1000"], 1))
        for p in E.SA:
            r = P(p, layer)
            if r: c1.append((f"{p}/{layer}", r["per1000"], 5))
    ent = []
    for layer in ("V", "F"):
        for p in SL + E.TR:
            r = P(p, layer)
            if r and r["emitted"] >= 30 and p != "doom-ios" and "entrap_emitted" in r and r["entrap_emitted"]:
                ent.append((f"{p}/{layer}", r["entrap_quake"] / r["entrap_emitted"]))
    ok = all(v <= lim for _, v, lim in c1) and all(v <= 0.01 for _, v in ent)
    ios = [(l, P("doom-ios", l)) for l in ("V", "F")]
    preds.append(("C1 (primary)", "UN <= 1/1,000; Quake <= 5/1,000; entrapment <= 1% on SL+TR with >= 30 emitted, doom-ios excepted",
                  "; ".join(f"{a} {v:.2f}" for a, v, _ in c1 if v > 0) + f" | max entrapment {max([v for _, v in ent], default=0):.4f}"
                  + " | doom-ios: " + ", ".join(f"{l} {r['entrap_quake']}/{r['entrap_emitted']}" for l, r in ios if r and 'entrap_emitted' in r),
                  "PASSED" if ok else "FAILED"))
    scor = {l: [p for p in E.TR if P(p, l) and P(p, l)["scorable_for_audit"]] for l in ("V", "F")}
    preds.append(("V1 (primary)", "audited >= 0.85 on every scorable TR, >= 3 scorable", f"scorable for audit: {scor['V']}", "PENDING AUDIT" if len(scor["V"]) >= 3 else "FAILED (fewer than 3 scorable)"))
    preds.append(("F1 (primary)", "audited >= 0.85 on every scorable TR, >= 2 scorable", f"scorable for audit: {scor['F']}", "PENDING AUDIT" if len(scor["F"]) >= 2 else "FAILED (fewer than 2 scorable)"))
    r4 = P("room4doom", "F")
    preds.append(("R1 (primary)", "room4doom F >= 30 emitted and audited >= 0.50", f"emitted {r4['emitted'] if r4 else 'n/a'}, port observable {r4['port_obs'] if r4 else 'n/a'}",
                  "PENDING AUDIT" if r4 and r4["scorable_for_audit"] else "FAILED (fewer than 30 emitted or unscorable)"))
    with open(ARMS / "scores.csv", "w", newline="") as fh:
        keys = sorted({k for r in rows for k in r}); w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
    L.append("# E23 arms: generated scores (frozen code)\n")
    for layer in ("V", "F"):
        L.append(f"\n## Layer {layer} ({'call vocabulary' if layer == 'V' else 'fields touched'}), primary\n")
        L.append("| program | class | port observable | cutoff | emitted | name_hyb precision (95% Wilson) | E12-key precision | per 1,000 | by ref set size 3 / 4-5 / 6+ (n, hyb prec) | entrapment |\n|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            if r["layer"] != layer or r["variant"] != "primary": continue
            cut = f"{r['cutoff']:.3f}" if r["cutoff"] is not None else "none"
            sz = " / ".join(f"{r['n_size' + k]}, {r['prec_size' + k]:.2f}" for k in ("3", "4-5", "6+"))
            en = f"{r.get('entrap_quake', '-')}/{r.get('entrap_emitted', '-')}"
            L.append(f"| {r['program']} | {r['cls']} | {r['port_obs']} | {cut} | {r['emitted']} | {r['prec_hyb']:.3f} ({r['hyb_lo']:.2f}-{r['hyb_hi']:.2f}) | {r['prec_e12']:.3f} | {r['per1000']:.2f} | {sz} | {en} |")
    L.append("\n## Sensitivities (emitted, name_hyb precision)\n")
    for r in rows:
        if r["variant"] != "primary": L.append(f"* {r['program']} {r['layer']} {r['variant']}: {r['emitted']}, {r['prec_hyb']:.3f}")
    L.append("\n## Predictions\n\n| prediction | registered | observed | result |\n|---|---|---|---|")
    for a, b, c, d in preds: L.append(f"| {a} | {b} | {c} | {d} |")
    open(ARMS / "E23_ARM_SCORES.md", "w").write("\n".join(L) + "\n")
    print("wrote", ARMS / "E23_ARM_SCORES.md")


if __name__ == "__main__":
    main()
