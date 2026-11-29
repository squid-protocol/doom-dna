"""DOOM-E23 blind audit (section F): sampler and scoring, committed before any rating.
For each layer (V, F) and each TR program plus room4doom whose primary arm is scorable (>= 30 emitted, >= 100 port
observable, cutoff non-empty): 40 items = 32 emitted pairs split between the name-disagree and name-agree strata
(name_hyb rule of e23_score.agree) in proportion to their shares of emitted pairs, floor min(8, stratum size), plus 8
same-file decoys (the emitted pair's linuxdoom function against another eligible, non-test function of the port file).
Seed 232. Masking: comments and strings removed; every identifier of >= 2 characters replaced by per-side placeholders;
`->` is its own token; '-' inside identifiers only for Lisp/Scheme; bodies cut at 80 lines.
Scoring: confirmed = both readers SAME; undecidable excluded; stratum-weighted audited precision (E22 rule A-1) with
Wilson intervals per stratum; scorable only with >= 25 rated emitted items; invalid if > 2 of the 8 decoys are confirmed.
usage: python3 -I e23_audit.py build | score
"""
import csv, json, math, random, re, sys
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
_a, sys.argv = sys.argv, ["x"]
import e23_layers as L, e23_score as S, e22_comments as E
from e22_audit_sample import KEYWORDS
sys.argv = _a
D = HERE.parent / "results" / "e23" / "audit"; PK = L.WORK / "audit"
PROGS = E.TR + ["room4doom"]; MAXL = 80; SEED = 232
TOK = re.compile(r"(?<![0-9A-Za-z_])[A-Za-z_][A-Za-z0-9_]*")
TOK_LISP = re.compile(r"(?<![0-9A-Za-z_])[A-Za-z_][A-Za-z0-9_\-!?*]*")


def body(prog, f):
    ext = L.ext_of(f["file"])
    text = open(E.SRC / prog / f["file"], encoding="utf-8", errors="replace").read()
    clean = L.strip_strings(L.strip_comments(text, ext), ext).split("\n")
    seg = [l.rstrip() for l in clean[f["start"] - 1: f["start"] - 1 + f["loc"]] if l.strip()][:MAXL]
    m = {}; tok = TOK_LISP if ext in E.LISP else TOK
    def rep(mo):
        t = mo.group(0)
        if t in KEYWORDS or len(t) < 2: return t
        if t not in m: m[t] = f"id{len(m) + 1}"
        return m[t]
    return "\n".join(tok.sub(rep, l) for l in seg), ext


def build():
    D.mkdir(parents=True, exist_ok=True); PK.mkdir(parents=True, exist_ok=True)
    sc = {(r["program"], r["layer"]): r for r in csv.DictReader(open(S.ARMS / "scores.csv")) if r["variant"] == "primary"}
    rf = {f["row"]: f for f in E.load_functions(E.REF)}
    weights = {}
    for layer in ("V", "F"):
        for prog in PROGS:
            r = sc.get((prog, layer))
            if not r or r["scorable_for_audit"] != "True": continue
            rng = random.Random(f"{SEED}-{layer}-{prog}")
            pairs = list(csv.DictReader(open(S.ARMS / f"pairs_{prog}_{layer}_primary.csv")))
            pf = {f["row"]: f for f in E.load_functions(prog)}
            dis = [p for p in pairs if not S.agree(p["ref_name"], p["port_name"], "hyb")]
            agr = [p for p in pairs if S.agree(p["ref_name"], p["port_name"], "hyb")]
            n = len(pairs); nd = round(32 * len(dis) / n); na = 32 - nd
            nd = max(nd, min(8, len(dis))); na = max(na, min(8, len(agr)))
            if nd + na > 32:
                if nd > na: nd = 32 - na
                else: na = 32 - nd
            nd, na = min(nd, len(dis)), min(na, len(agr))
            weights[f"{layer}:{prog}"] = dict(emitted=n, dis=len(dis), agr=len(agr), sampled_dis=nd, sampled_agr=na)
            sd = rng.sample(dis, nd); sa = rng.sample(agr, na)
            byfile = defaultdict(list)
            for f in pf.values():
                if f["loc"] >= E.MIN_LOC and not L.is_test(f["file"]): byfile[f["file"]].append(f["row"])
            decs = []
            for p in rng.sample(pairs, len(pairs)):
                if len(decs) >= 8: break
                c = [x for x in byfile[p["port_file"]] if x != int(p["port_row"])]
                if c: decs.append(dict(p, port_row=str(rng.choice(c))))
            items = [("dis", p) for p in sd] + [("agr", p) for p in sa] + [("decoy", p) for p in decs]
            rng.shuffle(items)
            key, blocks = [], []
            for k, (st, p) in enumerate(items, 1):
                iid = f"{layer}-{prog}-{k:02d}"
                a, _ = body(E.REF, rf[int(p["ref_row"])]); g = pf[int(p["port_row"])]; b, eb = body(prog, g)
                key.append(dict(item=iid, layer=layer, program=prog, stratum=st, ref_row=p["ref_row"], ref_name=p["ref_name"], port_row=p["port_row"], port_name=g["name"]))
                blocks.append(f"### ITEM {iid}\n\nFunction A (C):\n```\n{a}\n```\n\nFunction B ({eb}):\n```\n{b}\n```\n")
            with open(D / f"{layer}_{prog}_key.csv", "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(key[0])); w.writeheader(); w.writerows(key)
            open(PK / f"{layer}_{prog}_packet.md", "w").write("\n".join(blocks))
            print(layer, prog, weights[f"{layer}:{prog}"], len(items), "items", flush=True)
    json.dump(weights, open(D / "strata_weights.json", "w"), indent=1)


def wilson(k, n, z=1.959964):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def score():
    W = json.load(open(D / "strata_weights.json")); out = []; allA, allB = [], []
    def load(reader, layer, prog):
        p = D / f"ratings_{reader}_{layer}_{prog}.csv"
        return {r["item"].strip(): r["verdict"].strip().upper() for r in csv.DictReader(open(p))} if p.exists() else None
    res = {}
    for wk, w in W.items():
        layer, prog = wk.split(":")
        key = list(csv.DictReader(open(D / f"{layer}_{prog}_key.csv")))
        A, B = load("claude", layer, prog), load("gemini", layer, prog)
        if A is None or B is None: out.append(f"| {layer} | {prog} | ratings missing |||||"); continue
        st = {s: dict(n=0, c=0, u=0) for s in ("dis", "agr", "decoy")}
        for k in key:
            a, b = A.get(k["item"]), B.get(k["item"])
            if a is None or b is None: continue
            allA.append(a == "SAME"); allB.append(b == "SAME")
            s = st[k["stratum"]]
            if "UNDECIDABLE" in (a, b): s["u"] += 1; continue
            s["n"] += 1; s["c"] += (a == "SAME" and b == "SAME")
        tot = w["dis"] + w["agr"]
        parts = [(w[s] / tot, st[s]["c"] / st[s]["n"]) for s in ("dis", "agr") if w[s] and st[s]["n"]]
        prec = sum(x * y for x, y in parts) / sum(x for x, _ in parts) if parts else float("nan")
        rated = st["dis"]["n"] + st["agr"]["n"]; invalid = st["decoy"]["c"] > 2
        scorable = rated >= 25 and not invalid
        res[(layer, prog)] = (prec, scorable, invalid)
        wi = lambda s: "%d/%d (%.2f-%.2f)" % (st[s]["c"], st[s]["n"], *wilson(st[s]["c"], st[s]["n"]))
        out.append(f"| {layer} | {prog} | {prec:.3f} | {wi('dis')} | {wi('agr')} | {st['decoy']['c']}/{st['decoy']['n']} | {'scorable' if scorable else ('INVALID (decoys)' if invalid else 'unscorable (< 25 rated)')} |")
    po = sum(x == y for x, y in zip(allA, allB)) / len(allA) if allA else float("nan")
    pa = sum(allA) / len(allA) if allA else 0; pb = sum(allB) / len(allB) if allB else 0; pe = pa * pb + (1 - pa) * (1 - pb)
    kap = (po - pe) / (1 - pe) if allA and pe < 1 else float("nan")
    def verdict(layer, need):
        sc = [(p, v) for (l, p), v in res.items() if l == layer and p in E.TR and v[1]]
        if len(sc) < need: return f"FAILED (fewer than {need} scorable: {[p for p, _ in sc]})"
        return "PASSED" if all(v[0] >= 0.85 for _, v in sc) else "FAILED (" + ", ".join(f"{p} {v[0]:.2f}" for p, v in sc if v[0] < 0.85) + ")"
    r1 = res.get(("F", "room4doom"))
    lines = ["# E23 audit: generated results\n", f"Readers: Claude subagent and Gemini; kappa (SAME vs not) {kap:.3f} over {len(allA)} items.\n",
             "| layer | program | audited precision | name-disagree confirmed (Wilson) | name-agree confirmed (Wilson) | decoys confirmed | status |", "|---|---|---|---|---|---|---|"] + out
    lines += ["", f"**V1:** {verdict('V', 3)}", f"**F1:** {verdict('F', 2)}",
              f"**R1:** " + ("FAILED (room4doom F not audited: unscorable arm)" if r1 is None else ("PASSED" if r1[1] and r1[0] >= 0.50 else f"FAILED ({r1[0]:.2f}, {'scorable' if r1[1] else 'unscorable'})"))]
    open(D / "E23_AUDIT_RESULTS.md", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))


if __name__ == "__main__":
    build() if sys.argv[1] == "build" else score()
