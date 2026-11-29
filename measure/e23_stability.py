"""DOOM-E23 descriptive step (section G): where V and F sit in E22's stability order, at E22's chosen partner g*.
Written before it is run; run after the audit, as registered. Kept = cosine(f, g*) >= the program's E23 cutoff and >= 2
shared items; unobservable = f or g* has a set under 3 items, or the cutoff is empty. Rows: E22 profile rows with an
anchor; for SL programs the primary set is rows whose g* nominators exclude N, all rows as a sensitivity; TR and RW rows
are all name-nominated (E22 F-7) and are reported as such. Nulls: g* shuffled within P's loc deciles (25 draws, seed 233)
and a same-file neighbour of g*. Overlap: V/F emitted pairs that are also E22 comment pairs, and V pairs on rows E22
marked W_N kept. Writes results/e23/E23_STABILITY.md.
usage: python3 -I e23_stability.py
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
_a, sys.argv = sys.argv, ["x"]
import e23_layers as L, e22_comments as E
sys.argv = _a
R = HERE.parent / "results"
SL = E.VF + E.BF + E.RA


def cos_at(m, ref, port, layer):
    ri = {r: i for i, r in enumerate(m["rrows"])}; pi = {g: j for j, g in enumerate(m["prows"])}
    def f(fr, g):
        if fr not in ri or g not in pi: return None
        c = float(m["A"][ri[fr]].multiply(m["B"][pi[g]]).sum()); sh = len(ref[fr][layer] & port[g][layer])
        return c, sh
    return f


def main():
    ref, _ = L.extract(E.REF); out = ["# E23 descriptive: V and F at E22's chosen partners\n"]
    table = defaultdict(dict)
    for prog in ["chocolate-doom"] + SL + E.TR + ["room4doom"]:
        pp = R / "e22" / "monitor" / f"profile_{prog}.csv"
        if not pp.exists(): continue
        rows = [r for r in csv.DictReader(open(pp)) if r["anchor"] == "ok"]
        summ = json.load(open(R / "e23" / "arms" / f"summary_{prog}.json"))
        port, _ = L.extract(prog); ploc = {g: v["loc"] for g, v in port.items()}
        cpairs = set()
        cp = R / "e22" / "comment_arm" / f"pairs_{prog}_primary.csv"
        if cp.exists(): cpairs = {(int(x["ref_row"]), int(x["port_row"])) for x in csv.DictReader(open(cp)) if x["ref_program"] == E.REF}
        for layer in ("V", "F"):
            cut = summ[f"{layer}_primary"]["cutoff"]
            m = L.match(ref, port, layer, 3)
            if m["A"] is None or cut is None:
                for key in ("hyb", "e12"): table[(prog, key)][layer] = "unobservable (empty cutoff or no sets)"
                continue
            at = cos_at(m, ref, port, layer)
            def kept(fr, g):
                x = at(fr, g)
                if x is None: return None
                return x[0] >= cut - 1e-12 and x[1] >= 2
            for key in ("hyb", "e12"):
                rs = [r for r in rows if r["key"] == key]
                prim = [r for r in rs if "N" not in r["nominators"].split("+")] if prog in SL + ["chocolate-doom"] else rs
                def share(sub):
                    v = [kept(int(r["ref_row"]), int(r["g"])) for r in sub]; v = [x for x in v if x is not None]
                    return (sum(v), len(v))
                k, n = share(prim); ka, na = share(rs)
                gs = [int(r["g"]) for r in rs]
                if gs:
                    dec = np.quantile([ploc.get(g, 0) for g in gs], np.linspace(0.1, 0.9, 9)); rng = np.random.default_rng(233)
                    band = defaultdict(list)
                    for r in rs: band[int(np.searchsorted(dec, ploc.get(int(r["g"]), 0), side="right"))].append(r)
                    sh = []
                    for _ in range(25):
                        pairs = []
                        for b, sub in band.items():
                            g2 = [int(r["g"]) for r in sub]; rng.shuffle(g2); pairs += [(int(r["ref_row"]), g) for r, g in zip(sub, g2)]
                        v = [kept(f, g) for f, g in pairs]; v = [x for x in v if x is not None]
                        sh.append(sum(v) / len(v) if v else np.nan)
                    shuf = float(np.nanmean(sh))
                else: shuf = float("nan")
                em = list(csv.DictReader(open(R / "e23" / "arms" / f"pairs_{prog}_{layer}_primary.csv"))) if (R / "e23" / "arms" / f"pairs_{prog}_{layer}_primary.csv").exists() else []
                ov_c = sum((int(x["ref_row"]), int(x["port_row"])) in cpairs for x in em)
                wn = {(int(r["ref_row"]), int(r["g"])) for r in rs if r.get("W_N") == "kept"}
                ov_w = sum((int(x["ref_row"]), int(x["port_row"])) in wn for x in em) if layer == "V" else None
                table[(prog, key)][layer] = (f"{k}/{n}" + (f" ({k / n:.2f})" if n else "") + f"; all rows {ka}/{na}" + (f" ({ka / na:.2f})" if na else "")
                                             + f"; shuffled {shuf:.2f}; emitted {len(em)}, also comment pairs {ov_c}" + (f", on W_N-kept rows {ov_w}" if ov_w is not None else ""))
    for key in ("hyb", "e12"):
        out.append(f"\n## Key {key}\n\n| program | class | V kept at g* (primary rows; all rows; shuffled; overlap) | F kept at g* (same) |\n|---|---|---|---|")
        for (prog, k), d in table.items():
            if k == key: out.append(f"| {prog} | {E.CLASS[prog]} | {d.get('V', '-')} | {d.get('F', '-')} |")
    (R / "e23").mkdir(exist_ok=True)
    open(R / "e23" / "E23_STABILITY.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    main()
