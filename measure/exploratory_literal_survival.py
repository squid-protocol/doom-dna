"""Exploratory (not registered): survival of linuxdoom's string literals and numeric constants in each program.
Strings: double-quoted literals outside comments, lowercased, whitespace collapsed, at least 4 characters with a letter.
Numbers: integer/hex/float literals outside comments and strings, value-normalised, at least 3 significant digits
(drops 0..99 and other small counters). Survival = share of linuxdoom's distinct items present in the program.
usage: python3 -I literal_survival.py REPOS OUT
"""
import csv, os, re, sys
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e22-layer-monitor/measure")
sys.argv_saved = list(sys.argv); sys.argv = ["x"]
import e22_comments as E
from e22_audit_sample import strip_comments
sys.argv = sys.argv_saved
REPOS, OUT = sys.argv[1], sys.argv[2]
EXTS = E.CLIKE | E.HASH | E.SEMI | E.DASH | E.FSHARP | E.FORTRAN
STR = re.compile(r'"((?:\\.|[^"\\\n])*)"')
NUM = re.compile(r'(?<![\w.])(0[xX][0-9a-fA-F]+|\d+\.\d+|\d+)(?![\w.])')
SKIP = {".git", "node_modules", "third_party", "thirdparty", "vendor", "external", "extern", "deps"}


def collect(root):
    strs, nums = set(), set()
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP and not d.startswith(".")]
        for fn in fns:
            ext = fn.rsplit(".", 1)[-1] if "." in fn else ""
            if ext not in EXTS: continue
            p = os.path.join(dp, fn)
            try:
                if os.path.getsize(p) > 2_000_000: continue
                t = strip_comments(open(p, encoding="utf-8", errors="replace").read(), ext)
            except OSError: continue
            for m in STR.finditer(t):
                s = " ".join(m.group(1).lower().split())
                if len(s) >= 4 and re.search(r"[a-z]", s): strs.add(s)
            nostr = STR.sub('""', t)
            for m in NUM.finditer(nostr):
                x = m.group(1)
                try: v = int(x, 16) if x.lower().startswith("0x") else (float(x) if "." in x else int(x))
                except ValueError: continue
                if abs(v) >= 100: nums.add(str(v))
    return strs, nums


ref_s, ref_n = collect(os.path.join(REPOS, "linuxdoom", "linuxdoom-1.10"))
rows = []
for prog in sorted(os.listdir(REPOS)):
    if prog == "linuxdoom" or not os.path.isdir(os.path.join(REPOS, prog)): continue
    s, n = collect(os.path.join(REPOS, prog))
    rows.append(dict(program=prog, cls=E.CLASS.get(prog, "other"), strings=len(s), numbers=len(n),
                     string_survival=round(len(ref_s & s) / len(ref_s), 4), number_survival=round(len(ref_n & n) / len(ref_n), 4)))
    print(prog, rows[-1]["string_survival"], rows[-1]["number_survival"], flush=True)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "literal_summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("linuxdoom distinct strings", len(ref_s), "numbers", len(ref_n))
