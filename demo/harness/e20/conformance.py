"""E20 donor conformance (our code; clean digests only, before any swap): prboom-plus clean digests vs chocolate-doom's. Columns: 0 gametic, 1 leveltime, 2/3 RNG indices, 4.. player and world state.
The two digests label the RNG indices differently: chocolate col 2 (gameplay P_Random index) equals prboom-plus col 3, and chocolate col 3 (the cosmetic M_Random index) corresponds to prboom-plus col 2.
A demo is CONFORMANT when every row agrees on all columns common to both (all except the cosmetic M_Random index, which prboom-plus tracks differently) INCLUDING the gameplay RNG index.
Usage: python conformance.py <out.json>"""
import json, sys
from pathlib import Path
E14 = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/e14"); names = sorted(p.stem for p in (E14 / "clean/ch").glob("*.txt")); out = {}
for n in names:
    a = [l.split() for l in open(E14 / f"clean/ch/{n}.txt")]; b = [l.split() for l in open(E14 / f"clean/pb/{n}.txt")]
    same_len = len(a) == len(b); m = min(len(a), len(b)); bad = {"state": 0, "gameplay_rng": 0, "menu_rng": 0}; first = None
    for i in range(m):
        ra, rb = a[i], b[i]
        st = any(ra[c] != rb[c] for c in range(19) if c not in (2, 3))
        if st: bad["state"] += 1
        if ra[2] != rb[3]: bad["gameplay_rng"] += 1
        if ra[3] != rb[2]: bad["menu_rng"] += 1
        if (st or ra[2] != rb[3]) and first is None: first = i
    out[n] = dict(rows_ch=len(a), rows_pb=len(b), same_len=same_len, conformant=bool(same_len and bad["state"] == 0 and bad["gameplay_rng"] == 0), mismatching_rows=bad, first_divergence=first)
conf = sorted(n for n, r in out.items() if r["conformant"])
json.dump(dict(rule="all columns common to both engines (all but the cosmetic M_Random index) incl. the gameplay RNG index, every row, equal length", n_demos=len(names), n_conformant=len(conf), conformant=conf, per_demo=out), open(sys.argv[1], "w"), indent=0)
print(len(conf), "of", len(names), "conformant;", "menu-rng-only differences in", sum(1 for r in out.values() if r["mismatching_rows"]["menu_rng"]), "demos")
