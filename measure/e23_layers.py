"""DOOM-E23: call vocabulary (V) and fields touched (F) as identity layers (registered: preregistration/E23_VOCAB_FIELDS.md).
Extraction (section D), matching, decoys, cutoff and entrapment (E). Reuses E22's TF-IDF / reciprocal-best-hit / q-value code.

Choices fixed at freeze (before any run; recorded here):
* X-1 Section D's "not followed by `(`, `<`, `::` or `.`(`" is read as: not followed by `(`, `<` or `::` (the stray
  "`.`(`" is a typo for the method-reference form, covered by `::`). Chained accesses (`a.b.c`) keep `b` and `c`.
* X-2 `->` is a field operator only in C and C++ files (c h cc cpp cxx hpp hh hxx C H); `?.` only in Kotlin and C#.
* X-3 Innermost-span ownership for F: a function's body excludes the lines of any other scanned span nested inside it.
  V comes from the scanner's own per-function `calls_out_to` (the scanner's attribution).
* X-4 Decoy draws: distinct items sampled with probability proportional to pool frequency, without replacement;
  shortfall from the program-wide pool; a draw identical to the real set is redrawn (up to 50 tries, then kept and counted).
* X-6 Section D's Go sensitivity says "a leading F before an uppercase letter" but its own example is Fmomx (ccgo prefixes
  every field with F). The example governs: in Go files a leading F followed by any letter is stripped (sensitivity only).
* X-5 The >= 2 shared items rule is applied after reciprocal best hits, identically to real and decoy pairs.
usage: python3 -I e23_layers.py test | smoke | run [prog ...]
"""
import csv, json, math, os, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv, sys.argv = sys.argv, ["x"]
import e22_comments as E
import e22_names as NM
from e22_audit_sample import strip_comments
sys.argv = _argv

REPO = HERE.parent
OUT = REPO / "results" / "e23" / "arms"
WORK = Path("/srv/storage_16tb/projects/doom-e7-work/e23")
K, SEED0, FDR, MIN_LOC = 25, 230, 0.01, 6
CPP = {"c", "h", "cc", "cpp", "cxx", "hpp", "hh", "hxx", "C", "H"}
SAFE = {"kt", "kts", "cs"}
SQUOTE = CPP | {"java", "cs", "kt", "kts", "dart", "py", "js", "ts", "jsx", "tsx", "scala", "swift"}
BUILTINS = set("""int int8 int16 int32 int64 uint uint8 uint16 uint32 uint64 uintptr float32 float64 byte rune string len cap
make append new delete panic copy some none ok err unwrap clone into from tostring toint tolong tofloat todouble ordinal
valueof equals hashcode assert assertequal assertequals areequal asserteq should""".split())
SUBSYS = set("p r g m s i w z hu st am wi d f v".split())
ACCESS = re.compile(r"(?P<recv>[A-Za-z_][A-Za-z0-9_]*|\)|\])\s*(?P<op>->|\?\.|\.)\s*(?P<name>[A-Za-z][A-Za-z0-9_]*)")
ALLCAPS = re.compile(r"^[A-Z0-9_]{2,}$")
TESTPATH = re.compile(r"(^|/)(test|tests|spec|Test)(/|$)|Test|_test\.|(^|/)test_")


def ext_of(path):
    b = os.path.basename(path)
    return b.rsplit(".", 1)[-1] if "." in b else ""


def is_test(path):
    return bool(TESTPATH.search(path))


def strip_strings(text, ext):
    text = re.sub(r'"(?:\\.|[^"\\\n])*"', '""', text)
    if ext in SQUOTE:
        text = re.sub(r"'(?:\\.|[^'\\\n])*'", "''", text)
    if ext == "go":
        text = re.sub(r"`[^`]*`", "``", text)
    return text


def fields_of(code, ext, fstrip=False):
    out = set()
    for m in ACCESS.finditer(code):
        recv, op, name = m.group("recv"), m.group("op"), m.group("name")
        if op == "->" and ext not in CPP: continue
        if op == "?." and ext not in SAFE: continue
        if op == ".":
            s = m.start("op")
            if s > 0 and code[s - 1] == ".": continue
            if s + 1 < len(code) and code[s + 1] == ".": continue
        if recv not in (")", "]") and recv[0].isupper(): continue
        if ALLCAPS.match(name): continue
        rest = code[m.end("name"):m.end("name") + 3].lstrip()
        if rest.startswith("(") or rest.startswith("<") or rest.startswith("::"): continue
        if name in ("class", "java", "kotlin"): continue
        if fstrip and ext == "go" and len(name) > 1 and name[0] == "F" and name[1].isalpha(): name = name[1:]
        n = re.sub(r"[^0-9a-z]", "", name.lower())
        if n: out.add(n)
    return out


def calls_of(raw_json, own_name):
    try: lst = json.loads(raw_json or "[]")
    except Exception: lst = []
    own = NM.stem(own_name)
    out = set()
    for c in lst:
        s = NM.stem(c) if isinstance(c, str) else None
        if not s or len(s) < 2 or s == own or s in BUILTINS: continue
        out.add(s)
    return out


# ------------------------------------------------------------------ per-program extraction
def extract(prog, include_c_for_mocha=False, fstrip=False):
    """{row: dict(name, file, loc, V=set, F=set)} for eligible, non-test functions."""
    funcs = E.load_functions(prog)
    db = E.SCANS / prog / f"{prog}_galaxy_master.db"
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    calls = {r[0]: r[1] for r in con.execute("select id, calls_out_to from function_data")}
    con.close()
    byfile = defaultdict(list)
    for f in funcs:
        if f["start"] > 0 and f["loc"] > 0 and f["file"]: byfile[f["file"]].append(f)
    res, stats = {}, Counter()
    for rel, fl in byfile.items():
        if is_test(rel): stats["test_functions"] += sum(1 for f in fl if f["loc"] >= MIN_LOC); continue
        ext = ext_of(rel)
        if prog == "mochadoom" and not include_c_for_mocha and ext in ("c", "h"):
            stats["mocha_c_functions"] += sum(1 for f in fl if f["loc"] >= MIN_LOC); continue
        try: text = open(E.SRC / prog / rel, encoding="utf-8", errors="replace").read()
        except OSError: continue
        lines = strip_strings(strip_comments(text, ext), ext).split("\n")
        spans = [(f["start"], f["start"] + f["loc"] - 1, f) for f in fl]
        for s, e, f in spans:
            if f["loc"] < MIN_LOC: continue
            inner = [(s2, e2) for s2, e2, f2 in spans if f2 is not f and s <= s2 and e2 <= e and (s2, e2) != (s, e)]
            keep = [k for k in range(s, e + 1) if not any(a <= k <= b for a, b in inner)]
            body = "\n".join(lines[k - 1] for k in keep if 0 < k <= len(lines))
            res[f["row"]] = dict(name=f["name"], file=rel, loc=f["loc"], fid=f["fid"],
                                 V=calls_of(calls.get(f["fid"]), f["name"]), F=fields_of(body, ext, fstrip))
    return res, stats


# ------------------------------------------------------------------ decoys
def subsystem(path):
    b = os.path.basename(path).lower(); p = b.split("_", 1)[0] if "_" in b else ""
    return p if p in SUBSYS else "other"


def decoy_sets(ref_rows, ref, layer, seed):
    rng = np.random.default_rng(seed)
    pools = defaultdict(Counter); allp = Counter()
    for r in ref_rows:
        pools[subsystem(ref[r]["file"])].update(ref[r][layer]); allp.update(ref[r][layer])
    out, identical = [], 0
    for r in ref_rows:
        real = ref[r][layer]; n = len(real); pool = pools[subsystem(ref[r]["file"])]
        for attempt in range(50):
            chosen = []
            def draw(counter, need):
                items = [x for x in counter if x not in chosen]
                if not items or need <= 0: return
                w = np.array([counter[x] for x in items], float); w /= w.sum()
                k = min(need, len(items))
                chosen.extend(rng.choice(items, size=k, replace=False, p=w).tolist())
            draw(pool, n)
            if len(chosen) < n: draw(allp, n - len(chosen))
            if set(chosen) != real: break
        else:
            identical += 1
        out.append(set(chosen))
    return out, identical


# ------------------------------------------------------------------ matching
def docs(sets):
    for s in sets: assert isinstance(s, set)
    return [" ".join(sorted(s)) for s in sets]


def match(ref, port, layer, minsz, extra_ref=None):
    rrows = [r for r in sorted(ref) if len(ref[r][layer]) >= minsz]
    prows = [g for g in sorted(port) if len(port[g][layer]) >= minsz]
    rsets = [ref[r][layer] for r in rrows]; psets = [port[g][layer] for g in prows]
    rsrc = [("linuxdoom", r) for r in rrows]
    if extra_ref:
        for q, qd in extra_ref:
            for r in sorted(qd):
                if len(qd[r][layer]) >= minsz: rsrc.append((q, r)); rsets.append(qd[r][layer])
    if not rsets or not psets:
        return dict(rrows=rrows, prows=prows, rsrc=rsrc, pairs=[], A=None, B=None, vocab=None, idf=None, amb=0)
    vocab, idf = E.fit_idf([docs(rsets), docs(psets)])
    A = E.vectorise(docs(rsets), vocab, idf); B = E.vectorise(docs(psets), vocab, idf)
    pr, amb = E.rbh(A, B)
    pairs = [(i, j, c, len(rsets[i] & psets[j])) for i, j, c in pr if len(rsets[i] & psets[j]) >= 2]
    return dict(rrows=rrows, prows=prows, rsrc=rsrc, rsets=rsets, psets=psets, pairs=pairs, A=A, B=B, vocab=vocab, idf=idf, amb=amb)


def run_layer(prog, ref, port, layer, minsz, quake=None):
    m = match(ref, port, layer, minsz)
    res = dict(layer=layer, minsz=minsz, ref_obs=len(m["rrows"]), port_obs=len(m["prows"]), ambiguous=m["amb"])
    if not m["pairs"] and m["A"] is None:
        res.update(cutoff=None, emitted=[], identical_decoys=0); return res, m
    dec_scores, ident = [], 0
    for k in range(K):
        ds, idn = decoy_sets(m["rrows"], ref, layer, SEED0 + k); ident += idn
        D = E.vectorise(docs(ds), m["vocab"], m["idf"])
        dp, _ = E.rbh(D, m["B"])
        dec_scores.append([c for i, j, c in dp if len(ds[i] & m["psets"][j]) >= 2])
    real = [c for _, _, c, _ in m["pairs"]]
    cut = E.qvalue_cutoff(real, dec_scores, FDR)
    res.update(cutoff=cut, identical_decoys=ident, sweep={str(q): E.qvalue_cutoff(real, dec_scores, q) for q in (0.001, 0.05, 0.10)},
               decoy_emitted_mean=float(np.mean([sum(1 for c in d if cut is not None and c >= cut) for d in dec_scores])))
    em = []
    if cut is not None:
        for i, j, c, sh in m["pairs"]:
            if c < cut - 1e-12: continue
            r, g = m["rrows"][i], m["prows"][j]
            row = (m["A"][i] @ m["B"].T).toarray().ravel(); col = (m["B"][j] @ m["A"].T).toarray().ravel()
            r2 = np.partition(row, -2)[-2] if len(row) > 1 else 0.0; c2 = np.partition(col, -2)[-2] if len(col) > 1 else 0.0
            a, b = ref[r]["loc"], port[g]["loc"]
            em.append(dict(ref_row=r, ref_name=ref[r]["name"], port_row=g, port_name=port[g]["name"], port_file=port[g]["file"],
                           cosine=round(c, 6), shared=sh, ref_size=len(ref[r][layer]), port_size=len(port[g][layer]),
                           margin_ref=round(c - r2, 6), margin_port=round(c - c2, 6), ratio=min(a, b) / max(a, b, 1)))
        em.sort(key=lambda x: (-x["cosine"], -x["ratio"], x["port_row"]))
    res["emitted"] = em
    if quake is not None and cut is not None:
        mq = match(ref, port, layer, minsz, extra_ref=quake)
        qe = [(mq["rsrc"][i][0], c) for i, j, c, sh in mq["pairs"] if c >= cut - 1e-12]
        res["entrapment"] = dict(emitted=len(qe), quake=sum(1 for s, _ in qe if s in E.SA))
    return res, m


def write(prog, variant, res):
    OUT.mkdir(parents=True, exist_ok=True)
    em = res.pop("emitted")
    if em:
        with open(OUT / f"pairs_{prog}_{res['layer']}_{variant}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(em[0])); w.writeheader(); w.writerows(em)
    res["n_emitted"] = len(em)
    return res


def run_program(prog, ref_cache={}):
    if "ref" not in ref_cache:
        ref_cache["ref"], _ = E_ref = extract(E.REF)
        ref_cache["quake"] = [(q, extract(q)[0]) for q in E.SA]
    ref, quake = ref_cache["ref"], ref_cache["quake"]
    port, stats = extract(prog)
    summ = dict(program=prog, cls=E.CLASS[prog], eligible=len(port), **{f"stat_{k}": v for k, v in stats.items()})
    for layer in ("V", "F"):
        r, _ = run_layer(prog, ref, port, layer, 3, quake if prog not in E.SA else None)
        summ[f"{layer}_primary"] = write(prog, "primary", r)
        r, _ = run_layer(prog, ref, port, layer, 2)
        summ[f"{layer}_s2"] = write(prog, "s2", r)
    if prog == "mochadoom":
        p2, _ = extract(prog, include_c_for_mocha=True)
        for layer in ("V", "F"):
            r, _ = run_layer(prog, ref, p2, layer, 3); summ[f"{layer}_mocha_all"] = write(prog, "mocha_all", r)
    if prog == "gore":
        p2, _ = extract(prog, fstrip=True)
        r, _ = run_layer(prog, ref, p2, "F", 3); summ["F_go_fstrip"] = write(prog, "go_fstrip", r)
    if prog in ("mood", "puredoom"):
        seen, p2 = set(), {}
        for g in sorted(port):
            key = (frozenset(port[g]["V"]), frozenset(port[g]["F"]))
            if key in seen: continue
            seen.add(key); p2[g] = port[g]
        for layer in ("V", "F"):
            r, _ = run_layer(prog, ref, p2, layer, 3); summ[f"{layer}_dedup"] = write(prog, "dedup", r)
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(summ, open(OUT / f"summary_{prog}.json", "w"), indent=1, default=str)
    print(prog, {k: v["n_emitted"] for k, v in summ.items() if isinstance(v, dict) and "n_emitted" in v}, flush=True)


# ------------------------------------------------------------------ fixtures and smoke
FIX = [
    ("rs", "fn f(&self) -> bool { x }", set()), ("rs", "let a = self.momx;", {"momx"}), ("rs", "for i in a..len {}", set()),
    ("rs", "let v = it.collect::<Vec<_>>();", set()), ("kt", "when (x) { A -> b }", set()), ("kt", "val a = mo?.momx", {"momx"}),
    ("kt", "val t = MobjInfo.MT_TROOP", set()), ("java", "int a = Tables.finesine[i];", set()), ("java", "a = mo.momx;", {"momx"}),
    ("java", "int o = x.ordinal();", set()), ("cs", "var f = 0.15F;", set()), ("cs", "a = mobj.MomX;", {"momx"}),
    ("cs", "var z = Fixed.Zero;", set()), ("c", "a = mo->momx;", {"momx"}), ("c", "h = sec.floorheight;", {"floorheight"}),
    ("go", "a := mo.Fmomx", {"fmomx"}),
]


def test():
    bad = []
    for ext, code, want in FIX:
        got = fields_of(strip_strings(code, ext), ext)
        if got != want: bad.append((ext, code, got, want))
    if fields_of("a := mo.Fmomx", "go", fstrip=True) != {"momx"}: bad.append(("go fstrip", fields_of("a := mo.Fmomx", "go", fstrip=True)))
    if fields_of(strip_strings('s = "a.b"; t = x.y;', "c"), "c") != {"y"}: bad.append(("string strip", None))
    if calls_of('["P_CheckPosition","P_TryMove","int32","Some","I_Error"]', "P_TryMove") != {"checkposition", "error"}:
        bad.append(("calls", calls_of('["P_CheckPosition","P_TryMove","int32","Some","I_Error"]', "P_TryMove")))
    for b in bad: print("FAIL", b)
    print("fixtures:", "PASS" if not bad else f"{len(bad)} FAILED")
    return not bad


def smoke():
    out = {}
    for prog in (E.REF, "chocolate-doom"):
        d, st = extract(prog)
        out[prog] = dict(eligible=len(d), stats=dict(st),
                         V_obs3=sum(1 for v in d.values() if len(v["V"]) >= 3), V_obs2=sum(1 for v in d.values() if len(v["V"]) >= 2),
                         F_obs3=sum(1 for v in d.values() if len(v["F"]) >= 3), F_obs2=sum(1 for v in d.values() if len(v["F"]) >= 2),
                         top_callees=Counter(x for v in d.values() for x in v["V"]).most_common(15),
                         top_fields=Counter(x for v in d.values() for x in v["F"]).most_common(15))
    ref_funcs = E.load_functions(E.REF)
    groups = defaultdict(set)
    for f in ref_funcs:
        s = NM.stem(f["name"])
        if s: groups[s].add(f["name"])
    out["linuxdoom_merged_callee_groups"] = sum(1 for v in groups.values() if len(v) > 1)
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(OUT / "smoke_counts.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "test": sys.exit(0 if test() else 1)
    elif cmd == "smoke": smoke()
    else:
        for p in (sys.argv[2:] or E.PROGRAMS): run_program(p)
