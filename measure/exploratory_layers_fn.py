"""Exploratory (not registered): function-level matching on four candidate layers, linuxdoom vs each program.
Layers per eligible function (loc >= 6), comments stripped:
  free   = string literals not in the forced list;  forced = string literals in the forced list (WAD lump, sprite,
           sound, music, flat, texture, map names from DOOM1.WAD + Freedoom 1/2);
  fields = identifiers after '->' or '.' not followed by '(' (lowercased);
  calls  = scan calls_out_to callee names, name_stem'd;
  consts = numeric literals >= 100 never seen in the unrelated programs (rare constants).
Match: Jaccard, reciprocal best hit, ties skipped, min set size 1 (strings) / 2 (others), Jaccard >= 0.5.
Truth: names agree (E12 key equal, or stems equal). Controls: every emitted pair is false.
"""
import sys, os, re, csv, json, struct, glob
from collections import defaultdict, Counter
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e22-layer-monitor/measure")
sys.argv, _a = ["x"], sys.argv
import e22_comments as E, e22_names as NM
from e22_audit_sample import strip_comments
sys.argv = _a
OUT = sys.argv[1]

def wad_forced():
    S = set(); P = ["/srv/storage_16tb/projects/doom-e7-work/demo-study/run/DOOM1.WAD"] + glob.glob("/srv/storage_16tb/projects/doom-e7-work/demo-study/wads_ext/freedoom_0.13.0/*/*.wad")
    for p in P:
        d = open(p, "rb").read(); _, n, off = struct.unpack("<4sii", d[:12]); sec = None
        for i in range(n):
            lo, sz, nm = struct.unpack("<ii8s", d[off + 16 * i: off + 16 * i + 16]); nm = nm.rstrip(b"\0").decode("latin-1").lower()
            S.add(nm)
            if nm in ("s_start", "ss_start"): sec = "s"
            elif nm in ("s_end", "ss_end"): sec = None
            elif sec == "s" and len(nm) >= 4: S.add(nm[:4])
            if nm.startswith("ds"): S.add(nm[2:])
            if nm.startswith("d_"): S.add(nm[2:])
            if nm in ("texture1", "texture2"):
                cnt = struct.unpack("<i", d[lo:lo + 4])[0]
                for k in range(cnt):
                    o = struct.unpack("<i", d[lo + 4 + 4 * k: lo + 8 + 4 * k])[0]; S.add(d[lo + o: lo + o + 8].rstrip(b"\0").decode("latin-1").lower())
    return S
FORCED = wad_forced(); MAPRE = re.compile(r"^(e[1-4]m[1-9]|map[0-3][0-9])$")
STR = re.compile(r'"((?:\\.|[^"\\\n])*)"'); NUM = re.compile(r'(?<![\w.])(0[xX][0-9a-fA-F]+|\d+\.\d+|\d+)(?![\w.])')
FLD = re.compile(r'(?:->|\.)\s*([A-Za-z_]\w*)\b(?!\s*\()')

def nums(t):
    out = set()
    for m in NUM.finditer(t):
        x = m.group(1)
        try: v = int(x, 16) if x.lower().startswith("0x") else (float(x) if "." in x else int(x))
        except ValueError: continue
        if abs(v) >= 100: out.add(str(v))
    return out

def program_sets(prog):
    import sqlite3
    funcs = E.load_functions(prog); cache = {}
    db = E.SCANS / prog / f"{prog}_galaxy_master.db"; con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    calls = {r[0]: r[1] for r in con.execute("select id, calls_out_to from function_data")}; con.close()
    res = {}
    for f in funcs:
        if f["loc"] < 6 or not f["file"] or f["start"] < 1: continue
        ext = f["file"].rsplit(".", 1)[-1] if "." in f["file"] else ""
        if f["file"] not in cache:
            try: cache[f["file"]] = strip_comments(open(E.SRC / prog / f["file"], encoding="utf-8", errors="replace").read(), ext).split("\n")
            except OSError: cache[f["file"]] = None
        L = cache[f["file"]]
        if L is None: continue
        body = "\n".join(L[f["start"] - 1: f["start"] - 1 + f["loc"]])
        ss = {" ".join(m.group(1).lower().split()) for m in STR.finditer(body)}; ss = {s for s in ss if len(s) >= 2 and re.search(r"[a-z]", s)}
        forced = {s for s in ss if s in FORCED or MAPRE.match(s)}; free = {s for s in ss - forced if len(s) >= 4}
        nostr = STR.sub('""', body)
        fields = {re.sub(r"[^0-9a-z]", "", m.group(1).lower()) for m in FLD.finditer(nostr)} - {""}
        try: cl = {NM.stem(c) for c in json.loads(calls.get(f["fid"]) or "[]")} - {None}
        except Exception: cl = set()
        res[f["row"]] = dict(name=f["name"], free=free, forced=forced, fields=fields, calls=cl, consts=nums(nostr))
    return res

UNNUM = set()
for p in E.UN:
    for v in program_sets(p).values(): UNNUM |= v["consts"]
def rare(sets):
    for v in sets.values(): v["consts"] = v["consts"] - UNNUM

def agree(a, b):
    x, y = NM.key_e12(a), NM.key_e12(b)
    if x and y and x == y: return True
    s, t = NM.stem(a), NM.stem(b)
    return bool(s and t and s == t and len(s) >= 4)

def rbh(R, P, layer, minsz):
    inv = defaultdict(list)
    for g, v in P.items():
        if len(v[layer]) >= minsz:
            for x in v[layer]: inv[x].append(g)
    def best(src, tgt_inv, tgt):
        out = {}
        for f, v in src.items():
            if len(v[layer]) < minsz: continue
            c = Counter(g for x in v[layer] for g in tgt_inv.get(x, ()))
            if not c: continue
            sc = sorted(((k / len(v[layer] | tgt[g][layer]), g) for g, k in c.items()), reverse=True)
            if len(sc) > 1 and sc[0][0] == sc[1][0]: continue
            out[f] = sc[0]
        return out
    fw = best(R, inv, P)
    invR = defaultdict(list)
    for f, v in R.items():
        if len(v[layer]) >= minsz:
            for x in v[layer]: invR[x].append(f)
    bw = best({g: P[g] for g in {g for _, g in fw.values()}}, invR, R)
    return [(f, g, j) for f, (j, g) in fw.items() if j >= 0.5 and bw.get(g, (0, None))[1] == f]

R = program_sets(E.REF); rare(R)
rows = []
for prog in E.PROGRAMS:
    P = program_sets(prog); rare(P); elig = len(P)
    rec = dict(program=prog, cls=E.CLASS[prog], eligible=elig)
    for layer, mn in (("free", 1), ("forced", 1), ("fields", 2), ("calls", 2), ("consts", 2)):
        pr = rbh(R, P, layer, mn); t = sum(agree(R[f]["name"], P[g]["name"]) for f, g, _ in pr)
        rec[f"{layer}_n"] = len(pr); rec[f"{layer}_prec"] = round(t / len(pr), 3) if pr else None
        rec[f"{layer}_obs_ref"] = sum(1 for v in R.values() if len(v[layer]) >= mn)
    rows.append(rec); print(prog, {k: rec[k] for k in rec if k.endswith("_n") or k.endswith("_prec")}, flush=True)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "layers_fn_summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("forced list size", len(FORCED), "| linuxdoom functions observable per layer:", {k: rows[0][k] for k in rows[0] if k.endswith("_obs_ref")})
