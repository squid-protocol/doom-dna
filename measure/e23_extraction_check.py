"""DOOM-E23 extraction-precision check (section D; reported, not a gate). Seed 231. Per language group, 50 extracted field
tokens and 50 callee stems, each shown with the source line it came from; one model reader labels each OK/WRONG.
Packet (third-party code lines) in WORK/extraction_check/, labels and key in results/e23/extraction_check/.
usage: python3 -I e23_extraction_check.py build | score
"""
import csv, json, random, re, sys
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
_a, sys.argv = sys.argv, ["x"]
import e23_layers as L, e22_comments as E
sys.argv = _a
OUTD = HERE.parent / "results" / "e23" / "extraction_check"; PK = L.WORK / "extraction_check"
GROUP = {"c": "c", "h": "c", "cc": "cpp", "cpp": "cpp", "cxx": "cpp", "hpp": "cpp", "java": "java", "kt": "kotlin", "cs": "csharp",
         "go": "go", "rs": "rust", "dart": "dart", "scm": "scheme", "ss": "scheme", "sls": "scheme"}
PROGS = ["chocolate-doom", "prboom-plus", "eternity", "odamex", "mochadoom", "kocoa-doom", "managed-doom", "gore", "room4doom", "dartdoom", "doom-scheme", "helion"]


def build():
    rng = random.Random(231); cand = defaultdict(lambda: {"F": [], "V": []})
    for prog in PROGS:
        d, _ = L.extract(prog); cache = {}
        for r, v in d.items():
            g = GROUP.get(L.ext_of(v["file"]))
            if not g: continue
            if v["file"] not in cache: cache[v["file"]] = open(E.SRC / prog / v["file"], encoding="utf-8", errors="replace").read().split("\n")
            lines = cache[v["file"]]
            f = next(x for x in E.load_functions(prog) if x["row"] == r) if False else None
            for tok in v["F"]: cand[g]["F"].append((prog, v["file"], v["name"], tok))
            for tok in v["V"]: cand[g]["V"].append((prog, v["file"], v["name"], tok))
    funcs = {p: {x["name"]: x for x in E.load_functions(p)} for p in PROGS}
    items, key = [], []
    for g, dd in sorted(cand.items()):
        for layer in ("F", "V"):
            pool = dd[layer]; pick = rng.sample(pool, min(50, len(pool)))
            for prog, file, fname, tok in pick:
                fn = funcs[prog].get(fname); lines = open(E.SRC / prog / file, encoding="utf-8", errors="replace").read().split("\n")
                body = lines[fn["start"] - 1: fn["start"] - 1 + fn["loc"]] if fn else []
                ext = L.ext_of(file)
                clean = L.strip_strings(L.strip_comments("\n".join(body), ext), ext).split("\n")
                if layer == "F":
                    pat = re.compile(r"(->|\?\.|\.)\s*F?" + re.escape(tok), re.I)
                    ctx = next((l.strip() for l in clean if pat.search(re.sub(r"_", "", l))), "(line not found)")
                else:
                    pat = re.compile(re.escape(tok) + r"\s*\(", re.I)
                    ctx = next((l.strip() for l in clean if pat.search(re.sub(r"[_\-]", "", l))), "(line not found)")
                iid = f"{g}-{layer}-{len([k for k in key if k['group'] == g and k['layer'] == layer]) + 1:02d}"
                key.append(dict(item=iid, group=g, layer=layer, program=prog, token=tok))
                items.append(f"{iid} | {'FIELD' if layer == 'F' else 'CALLEE'} `{tok}` | line: {ctx[:200]}")
    OUTD.mkdir(parents=True, exist_ok=True); PK.mkdir(parents=True, exist_ok=True)
    with open(OUTD / "key.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(key[0])); w.writeheader(); w.writerows(key)
    open(PK / "packet.txt", "w").write("\n".join(items) + "\n"); print(len(items), "items")


def score():
    key = {r["item"]: r for r in csv.DictReader(open(OUTD / "key.csv"))}
    lab = {r["item"]: r["label"].strip().upper() for r in csv.DictReader(open(OUTD / "labels.csv"))}
    agg = defaultdict(lambda: [0, 0])
    for i, k in key.items():
        if i in lab and lab[i] in ("OK", "WRONG"): agg[(k["group"], k["layer"])][0] += lab[i] == "WRONG"; agg[(k["group"], k["layer"])][1] += 1
    lines = ["# E23 extraction-precision check (one model reader; reported, not a gate)\n", "| language | layer | labelled wrong |", "|---|---|---|"]
    for (g, l), (w, n) in sorted(agg.items()): lines.append(f"| {g} | {'fields' if l == 'F' else 'call vocabulary'} | {w}/{n} ({w / n:.0%}) |")
    open(OUTD / "E23_EXTRACTION_CHECK.md", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))


if __name__ == "__main__":
    build() if sys.argv[1] == "build" else score()
