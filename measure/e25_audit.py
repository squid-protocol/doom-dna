"""DOOM-E25 reader-verified double dissociation (registered: preregistration/E25_LAYER_DISSOCIATION.md).
usage: python3 -I e25_audit.py feasibility   # F state at g* per E22 row, D3 cell counts (counts only), written first
       python3 -I e25_audit.py sample        # draw rows (seed 252) + calibration items; packets to WORK, keys to results
       python3 -I e25_audit.py score         # registered scoring
Fixed at freeze: the packet shows each function's 15 lines above its start (to carry the header comment) plus its span,
cut at 120 lines; F conflict = F's own passing best partner differs from g*.
"""
import csv, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
_a, sys.argv = sys.argv, ["x"]
import e22_comments as E
import e23_layers as L
sys.argv = _a
R = HERE.parent / "results"; OUT = R / "e25"; WORK = Path("/srv/storage_16tb/projects/doom-e7-work/e25")
EXCL = {"mood", "puredoom", "chocolate-doom", "nginx", "leveldb", "curl", "libuv", "lua", "quake", "quake2", "rust-doom"}
LINEAGE = {**{p: "vanilla-generic" for p in ("doomgeneric", "sdl-doom", "doom-ascii", "doom-wasm")},
           **{p: "chocolate" for p in ("crispy-doom", "inter-doom")},
           **{p: "boom" for p in ("prboom-plus", "dsda-doom", "woof", "nugget-doom")},
           **{p: "mocha" for p in ("mochadoom", "kocoa-doom")}}
lin = lambda p: LINEAGE.get(p, p)
PAIRS = {"D1": ("C", "T"), "D3": ("F", "C")}
QNAME = {"C": "comment", "T": "code", "F": "fields"}


def rows_of(prog):
    p = R / "e22" / "monitor" / f"profile_{prog}.csv"
    return [r for r in csv.DictReader(open(p)) if r["key"] == "hyb" and r["anchor"] == "ok"] if p.exists() else []


def programs():
    return sorted(p.name[8:-4] for p in (R / "e22" / "monitor").glob("profile_*.csv") if p.name[8:-4] not in EXCL)


def f_states(prog, rows):
    s = json.load(open(R / "e23" / "arms" / f"summary_{prog}.json")); cut = s["F_primary"]["cutoff"]
    ref, _ = L.extract(E.REF); port, _ = L.extract(prog)
    m = L.match(ref, port, "F", 3)
    if m["A"] is None or cut is None: return {int(r["ref_row"]): "unobservable" for r in rows}
    ri = {r: i for i, r in enumerate(m["rrows"])}; pi = {g: j for j, g in enumerate(m["prows"])}
    best = {m["rrows"][i]: m["prows"][j] for i, j, c, sh in m["pairs"] if c >= cut - 1e-12}
    out = {}
    for r in rows:
        f, g = int(r["ref_row"]), int(r["g"])
        if f not in ri or g not in pi: out[f] = "unobservable"; continue
        c = float(m["A"][ri[f]].multiply(m["B"][pi[g]]).sum()); sh = len(ref[f]["F"] & port[g]["F"])
        if c >= cut - 1e-12 and sh >= 2: out[f] = "kept"
        elif f in best and best[f] != g: out[f] = "conflict"
        else: out[f] = "changed"
    return out


def cells(pair):
    A, B = PAIRS[pair]; res = defaultdict(list)
    for prog in programs():
        rows = rows_of(prog)
        fs = f_states(prog, rows) if "F" in (A, B) else {}
        for r in rows:
            st = dict(r); st["F"] = fs.get(int(r["ref_row"]), "unobservable")
            noms = set(r["nominators"].split("+"))
            if not (noms - {A, B}): continue
            a, b = st[A], st[B]
            if a not in ("kept", "changed") or b not in ("kept", "changed"): continue
            key = ("A>B" if a == "kept" and b == "changed" else "B>A" if b == "kept" and a == "changed" else "both_kept" if a == "kept" else "both_changed")
            res[key].append(dict(program=prog, lineage=lin(prog), ref_row=int(r["ref_row"]), ref_name=r["ref_name"], g=int(r["g"]),
                                 port_name=r["port_name"], nominators=r["nominators"], outside=len(noms - {A, B}), pair=pair, cell=key))
    return res


def feasibility():
    OUT.mkdir(parents=True, exist_ok=True); lines = ["# E25 feasibility (counts only, before sampling)\n", "| pair | cell | rows | programs | lineages | testable |", "|---|---|---|---|---|---|"]
    allc = {}
    for pair in PAIRS:
        c = cells(pair); allc[pair] = c
        for k in ("A>B", "B>A", "both_kept", "both_changed"):
            v = c.get(k, []); np_ = len({x["program"] for x in v}); nl = len({x["lineage"] for x in v})
            t = (len(v) >= 20 and nl >= 3) if k in ("A>B", "B>A") else ""
            lines.append(f"| {pair} {PAIRS[pair][0]} vs {PAIRS[pair][1]} | {k} | {len(v)} | {np_} | {nl} | {t} |")
    (OUT / "E25_FEASIBILITY.md").write_text("\n".join(lines) + "\n")
    WORK.mkdir(parents=True, exist_ok=True)
    json.dump({p: dict(c) for p, c in allc.items()}, open(WORK / "cells.json", "w"))
    print("\n".join(lines))


def snippet(prog, row):
    f = next(x for x in E.load_functions(prog) if x["row"] == row)
    text = open(E.SRC / prog / f["file"], encoding="utf-8", errors="replace").read().split("\n")
    a = max(0, f["start"] - 1 - 15); seg = text[a: f["start"] - 1 + f["loc"]]
    return "\n".join(seg[:120]), f["file"]


def sample():
    c = json.load(open(WORK / "cells.json")); rng = random.Random(252); items, key = [], []
    for pair, cellmap in c.items():
        for k, n in (("A>B", 40), ("B>A", 40), ("both_kept", 8), ("both_changed", 8)):
            pool = cellmap.get(k, [])
            if k in ("A>B", "B>A") and not (len(pool) >= 20 and len({x["lineage"] for x in pool}) >= 3): continue
            bylin = defaultdict(list)
            for x in pool: bylin[x["lineage"]].append(x)
            for v in bylin.values(): rng.shuffle(v)
            order = sorted(bylin); pick = []
            while len(pick) < n and any(bylin.values()):
                for l_ in order:
                    if bylin[l_] and len(pick) < n: pick.append(bylin[l_].pop())
            for x in pick: items.append(x)
    rng.shuffle(items)
    PK = WORK / "packets"; PK.mkdir(parents=True, exist_ok=True); blocks = defaultdict(list)
    for k, x in enumerate(items, 1):
        iid = f"{x['pair']}-{k:03d}"
        a, af = snippet(E.REF, x["ref_row"]); b, bf = snippet(x["program"], x["g"])
        q3 = "Q-fields" if x["pair"] == "D3" else "Q-code"
        blocks[x["pair"]].append(f"### ITEM {iid}\n\nFunction A ({af}):\n```\n{a}\n```\n\nFunction B ({bf}):\n```\n{b}\n```\n")
        key.append(dict(item=iid, **{k2: x[k2] for k2 in ("pair", "cell", "program", "lineage", "ref_row", "ref_name", "g", "port_name", "nominators", "outside")}))
    for pair, bl in blocks.items(): (PK / f"{pair}_packet.md").write_text("\n".join(bl))
    with open(OUT / "sample_key.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(key[0])); w.writeheader(); w.writerows(key)
    print(Counter((x["pair"], x["cell"]) for x in key))


def wilson(k, n, z=2.241403):  # 97.5% two-sided
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def score():
    key = list(csv.DictReader(open(OUT / "sample_key.csv")))
    def load(rd):
        out = {}
        for p in sorted(OUT.glob(f"ratings_{rd}_*.csv")):
            for r in csv.DictReader(open(p)): out[r["item"].strip()] = {k: v.strip().upper() for k, v in r.items()}
        return out
    A_, B_ = load("reader1"), load("reader2")
    L_ = ["# E25 scores (registered analysis)\n"]
    for pair, (A, B) in PAIRS.items():
        qa, qb = ("Q_" + QNAME[A]).upper(), ("Q_" + QNAME[B]).upper()
        res = {}
        for cell in ("A>B", "B>A", "both_kept", "both_changed"):
            its = [k for k in key if k["pair"] == pair and k["cell"] == cell]
            conf, lins, n = 0, set(), 0
            for k in its:
                r1, r2 = A_.get(k["item"]), B_.get(k["item"])
                if not r1 or not r2: continue
                n += 1
                same0 = r1.get("Q0") == "SAME" and r2.get("Q0") == "SAME"
                if cell == "A>B": ok = same0 and r1.get(qa) == r2.get(qa) == "SAME" and r1.get(qb) == r2.get(qb) == "CHANGED"
                elif cell == "B>A": ok = same0 and r1.get(qb) == r2.get(qb) == "SAME" and r1.get(qa) == r2.get(qa) == "CHANGED"
                elif cell == "both_kept": ok = r1.get(qa) == r2.get(qa) == "SAME" and r1.get(qb) == r2.get(qb) == "SAME"
                else: ok = r1.get(qa) == r2.get(qa) == "CHANGED" and r1.get(qb) == r2.get(qb) == "CHANGED"
                conf += ok
                if ok: lins.add(k["lineage"])
            lo, hi = wilson(conf, n)
            res[cell] = dict(n=n, conf=conf, share=conf / n if n else float("nan"), lo=lo, lineages=len(lins))
        def passes(c): return c["n"] > 0 and c["share"] >= 0.5 and c["lo"] >= 0.3 and c["conf"] >= 10 and c["lineages"] >= 3
        testable = res["A>B"]["n"] > 0 and res["B>A"]["n"] > 0
        verdict = "UNTESTABLE" if not testable else ("PASSED" if passes(res["A>B"]) and passes(res["B>A"]) else "FAILED")
        calib = (res["both_kept"]["share"] >= 0.7 if res["both_kept"]["n"] else None, res["both_changed"]["share"] >= 0.5 if res["both_changed"]["n"] else None)
        L_.append(f"\n## {pair}: {A} against {B}: **{verdict}**\n")
        L_.append("| cell | rated | confirmed | share | 97.5% Wilson lower | lineages with a confirmed row |\n|---|---|---|---|---|---|")
        for cell, v in res.items(): L_.append(f"| {cell} | {v['n']} | {v['conf']} | {v['share']:.3f} | {v['lo']:.3f} | {v['lineages']} |")
        L_.append(f"\nCalibration (both kept >= 0.70 SAME/SAME; both changed >= 0.50 CHANGED/CHANGED): {calib}")
    agree = defaultdict(lambda: [0, 0])
    for k in key:
        r1, r2 = A_.get(k["item"]), B_.get(k["item"])
        if not r1 or not r2: continue
        for q in ("Q0", "Q_CODE", "Q_COMMENT", "Q_FIELDS"):
            if q in r1 and q in r2 and r1[q] and r2[q]: agree[q][0] += r1[q] == r2[q]; agree[q][1] += 1
    L_.append("\n## Reader agreement (raw)\n" + "\n".join(f"* {q}: {a}/{n}" for q, (a, n) in agree.items()))
    (OUT / "E25_SCORES.md").write_text("\n".join(L_) + "\n"); print("\n".join(L_))


if __name__ == "__main__":
    {"feasibility": feasibility, "sample": sample, "score": score}[sys.argv[1]]()
