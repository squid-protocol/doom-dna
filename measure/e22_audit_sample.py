"""DOOM-E22 audit sampler (registered: preregistration/E22_LAYER_MONITOR.md section D "Audit"; P1).
Committed before any rating. For each translation and room4doom, up to 40 items: 24 emitted comment pairs whose
registered name key disagrees (or has no partner), 8 emitted pairs that agree, 8 decoys (the emitted pair's linuxdoom
function against a random other eligible function in the same port file). Seed 225.

Readers see both functions' code with ALL comments removed and identifiers masked: every token of length >= 2 that is
not a language keyword is replaced by a placeholder numbered independently on each side (so shared names cannot link
the two). Bodies are cut at 80 lines (fixed now). Packets (third-party code) go to WORK/audit/ outside git; the answer
key (identifiers only) goes to results/e22/audit/.

Fixed now (not in the registration, decided before any rating):
* A-1 Audited precision for P1 = stratum-weighted: w_dis * confirmed(dis) + w_agr * confirmed(agr), weights = each
  stratum's share of the program's emitted pairs; undecidable items are excluded from their stratum's denominator.
* A-2 "Confirmed" = both readers say SAME. Decoys are a calibration check (their confirmed share is reported).
* A-3 80-line cut per function; identifier masking as above.
* A-4 (before any rating) tokens preceded by a digit or word character are not masked, so hex literals (0x70) stay intact.
usage: python3 -I e22_audit_sample.py
"""
import csv, json, random, re, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e22_comments as E
import e7_names as N

REPO = HERE.parent
ARM = REPO / "results" / "e22" / "comment_arm"
KEYDIR = REPO / "results" / "e22" / "audit"
PACK = E.WORK / "audit"
PROGS = ["gore", "doom-scheme", "dartdoom", "mochadoom", "kocoa-doom", "managed-doom", "room4doom"]
N_DIS, N_AGR, N_DEC, SEED, MAXL = 24, 8, 8, 225, 80
STOP = frozenset(l.strip() for l in open("/srv/storage_16tb/projects/doom-dna-worktrees/e7-three-trees/manifest/name_stoplist.txt")
                 if l.strip() and not l.startswith("#"))
KEYWORDS = set("""
auto break case char const continue default do double else enum extern float for goto if inline int long register
return short signed sizeof static struct switch typedef union unsigned void volatile while bool true false null nil
NULL boolean byte class extends final finally implements import instanceof interface native new package private
protected public super synchronized this throw throws transient try catch var val fun object when is in as out
override open abstract sealed data companion lateinit lazy internal string String let mut fn impl trait pub use mod
match loop crate self Self where async await dyn move ref type func go chan defer fallthrough map range select
struct package interface define lambda cond else begin set quote and or not let* letrec vector unless when do
using namespace readonly sbyte ushort uint ulong decimal delegate event operator params sealed checked unchecked
fixed stackalloc foreach goto lock base out virtual get set value yield dynamic library part show hide late required
extension with mixin on factory static covariant external typedef Function void int double num dynamic
""".split())
TOK = re.compile(r"(?<![0-9A-Za-z_])[A-Za-z_][A-Za-z0-9_\-!?*]*")


def strip_comments(text, ext):
    """Remove comments, keep strings and line structure."""
    if ext in E.CLIKE or ext in E.FSHARP:
        lm, bk = ("//", ("(*", "*)") if ext in E.FSHARP else ("/*", "*/"))
        out, i, n = [], 0, len(text)
        while i < n:
            c = text[i]
            if c == '"' or (c == "'" and ext != "rs"):
                j = i + 1
                while j < n and text[j] != c and text[j] != "\n":
                    j += 2 if text[j] == "\\" else 1
                out.append(text[i:j + 1]); i = j + 1; continue
            if text.startswith(bk[0], i):
                j = text.find(bk[1], i + 2); j = n if j < 0 else j
                out.append("\n" * text[i:j].count("\n")); i = j + len(bk[1]); continue
            if text.startswith(lm, i):
                j = text.find("\n", i); j = n if j < 0 else j; i = j; continue
            out.append(c); i += 1
        return "".join(out)
    marker = {**{e: "#" for e in E.HASH}, **{e: ";" for e in E.SEMI}, **{e: "--" for e in E.DASH}}.get(ext)
    if marker:
        lines = []
        for ln in text.split("\n"):
            instr, k, cut = False, 0, len(ln)
            while k < len(ln):
                if ln[k] == '"': instr = not instr
                elif not instr and ln.startswith(marker, k): cut = k; break
                k += 1
            lines.append(ln[:cut])
        return "\n".join(lines)
    return text


def body(prog, f):
    path = E.SRC / prog / f["file"]
    ext = f["file"].rsplit(".", 1)[-1] if "." in f["file"] else ""
    text = open(path, encoding="utf-8", errors="replace").read()
    clean = strip_comments(text, ext).split("\n")
    seg = clean[f["start"] - 1: f["start"] - 1 + f["loc"]]
    seg = [l.rstrip() for l in seg if l.strip()][:MAXL]
    m = {}

    def rep(mo):
        t = mo.group(0)
        if t in KEYWORDS or len(t) < 2: return t
        if t not in m: m[t] = f"id{len(m) + 1}"
        return m[t]
    return "\n".join(TOK.sub(rep, l) for l in seg), ext


def nk(a, b):
    x, y = N.name_key(a), N.name_key(b)
    return bool(x and y and x == y and x not in STOP)


def main():
    KEYDIR.mkdir(parents=True, exist_ok=True); PACK.mkdir(parents=True, exist_ok=True)
    rf = {f["row"]: f for f in E.load_functions(E.REF)}
    weights = {}
    for prog in PROGS:
        rng = random.Random(f"{SEED}-{prog}")
        pairs = list(csv.DictReader(open(ARM / f"pairs_{prog}_primary.csv")))
        pf = {f["row"]: f for f in E.load_functions(prog)}
        dis = [p for p in pairs if not nk(p["ref_name"], p["port_name"])]
        agr = [p for p in pairs if nk(p["ref_name"], p["port_name"])]
        weights[prog] = dict(emitted=len(pairs), dis=len(dis), agr=len(agr))
        sd = rng.sample(dis, min(N_DIS, len(dis))); sa = rng.sample(agr, min(N_AGR, len(agr)))
        byfile = defaultdict(list)
        for f in pf.values():
            if f["loc"] >= E.MIN_LOC: byfile[f["file"]].append(f["row"])
        decs, pool = [], rng.sample(pairs, len(pairs))
        for p in pool:
            if len(decs) >= N_DEC: break
            cands = [r for r in byfile[p["port_file"]] if r != int(p["port_row"])]
            if cands:
                decs.append(dict(p, port_row=str(rng.choice(cands))))
        items = [("dis", p) for p in sd] + [("agr", p) for p in sa] + [("decoy", p) for p in decs]
        rng.shuffle(items)
        key_rows, blocks = [], []
        for k, (stratum, p) in enumerate(items, 1):
            iid = f"{prog}-{k:02d}"
            a, ea = body(E.REF, rf[int(p["ref_row"])]); g = pf[int(p["port_row"])]; b, eb = body(prog, g)
            key_rows.append(dict(item=iid, program=prog, stratum=stratum, ref_row=p["ref_row"], ref_name=p["ref_name"],
                                 port_row=p["port_row"], port_name=g["name"], cosine=p["cosine"]))
            blocks.append(f"### ITEM {iid}\n\nFunction A (C):\n```\n{a}\n```\n\nFunction B ({eb}):\n```\n{b}\n```\n")
        with open(KEYDIR / f"{prog}_key.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(key_rows[0])); w.writeheader(); w.writerows(key_rows)
        open(PACK / f"{prog}_packet.md", "w").write("\n".join(blocks))
        print(prog, weights[prog], "items", len(items), flush=True)
    json.dump(weights, open(KEYDIR / "strata_weights.json", "w"), indent=1)


if __name__ == "__main__":
    main()
