"""DOOM-E26 wrapper (registered with preregistration/E26_HELDOUT_REPLICATION.md v2).

It sets module globals of the frozen E22/E23/E25 code (class entries, the cross-language set, output roots, E25's
tables) and holds E26's own sampling and scoring, built from E25's functions. It edits no measuring function.

Every run is re-executed with PYTHONHASHSEED=0: the frozen E23 decoy draw (and E22's float sums and tie order) depend
on set iteration order, so an unpinned hash seed makes outputs vary run to run. (-I is not used: it ignores that variable.)

usage: python3 -s e26_run.py parity <scratch_dir>  # wrapper == frozen modules with only output roots moved (byte for byte)
       python3 -s e26_run.py hashspread <scratch_dir>  # doomgeneric under hash seeds 0-4 against the stored outputs
       python3 -s e26_run.py comments [progs]      # E22 comment arm on E26 programs
       python3 -s e26_run.py layers [progs]        # E23 call vocabulary and fields
       python3 -s e26_run.py monitor [progs]       # E22 layer monitor (needs the comment arm first)
       python3 -s e26_run.py p12                   # P1 and P2 from arm outputs
       python3 -s e26_run.py feasibility           # P3 cell counts incl. strict-reverse (counts only)
       python3 -s e26_run.py sample                # seed 262; packets to WORK, key to results
       python3 -s e26_run.py score                 # P3 from ratings_reader{1,2}_D{1,3}.csv
"""
import csv, filecmp, json, math, os, random, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

if os.environ.get("PYTHONHASHSEED") != os.environ.get("E26_HASHSEED", "0"):
    env = dict(os.environ, PYTHONHASHSEED=os.environ.get("E26_HASHSEED", "0"))
    os.execve(sys.executable, [sys.executable, "-s", os.path.abspath(__file__)] + sys.argv[1:], env)
BASELINE = len(sys.argv) > 1 and sys.argv[1] == "_base"     # parity baseline: frozen modules, output roots moved only

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
REPO = HERE.parent
WROOT = Path("/srv/storage_16tb/projects/doom-e7-work/e26")

# ---- classes (section B)
VF26 = ["cpp-doom", "broom", "cydoomgeneric", "doom3-bfg", "derp"]
BF26 = ["d2k"]
RA26 = ["gzdoom", "doomsday"]
TR26 = ["doo-cr"]
RW26 = ["iron-doom", "sqldoom"]
LA26 = ["cssdoom", "doom-fx", "doome"]
UN26 = ["macroquad", "bubbletea"]
DS26 = ["doomf77", "agentic-cobol-doom-codex", "agentic-cobol-doom-cc", "fps-cob", "goom3d", "fsharp-doom",
        "DOOM-style-Game", "carddemo-cobol-ctrl", "c-raycasting", "c-raycasting2", "doomarkable", "doom3do"]
CLS26 = {**{p: "VF" for p in VF26}, **{p: "BF" for p in BF26}, **{p: "RA" for p in RA26}, **{p: "TR" for p in TR26},
         **{p: "RW" for p in RW26}, **{p: "LA" for p in LA26}, **{p: "UN" for p in UN26}, **{p: "DS" for p in DS26}}
C_FAMILY = set(VF26 + BF26 + RA26) | {"doom3do", "c-raycasting", "c-raycasting2"}
NOT_C = [p for p in CLS26 if p not in C_FAMILY]
ALL26 = list(CLS26)
NO_MONITOR = set(RA26)                               # over 10,000 functions: arms only
LIN26 = {"cpp-doom": "chocolate", "cydoomgeneric": "vanilla-generic", "d2k": "boom", "doo-cr": "puredoom"}
CONTROLS = LA26 + UN26

_a, sys.argv = sys.argv, ["x"]
import e22_comments as E
if not BASELINE:
    E.CLASS.update(CLS26)                            # E.UN is left unchanged: control_vocab() must stay E22's
    for p in TR26:
        if p not in E.TR: E.TR.append(p)             # before e22_monitor builds CROSS
import e22_monitor as M
import e23_layers as L
import e23_score as S
import e25_audit as A
import e7_arbiter as AR
sys.argv = _a
if not BASELINE:
    M.CROSS.update(NOT_C)
    assert all(p in M.CROSS for p in NOT_C)


def roots(base_results, base_work):
    E.OUT = base_results / "e22" / "comment_arm"; E.WORK = base_work / "e22"
    L.OUT = base_results / "e23" / "arms"; L.WORK = base_work / "e23"
    M.OUT = base_results / "e22" / "monitor"; S.ARMS = L.OUT
    A.R = base_results; A.OUT = base_results / "e25"; A.WORK = base_work / "e25"
    for d in (E.OUT, E.WORK, L.OUT, L.WORK, M.OUT, A.OUT, A.WORK): Path(d).mkdir(parents=True, exist_ok=True)
    (E.WORK / "docs").mkdir(parents=True, exist_ok=True)


R26 = REPO / "results" / "e26"
roots(R26, WROOT)
if not BASELINE:
    A.EXCL = set(A.EXCL) | set(DS26) | set(RA26)
    A.LINEAGE.update(LIN26)
OUT = R26 / "e26"; OUT.mkdir(parents=True, exist_ok=True)


# ---- runs
def run_comments(progs): [E.run_program(p) for p in progs]
def run_layers(progs): [L.run_program(p) for p in progs]


def run_monitor(progs):
    for p in progs:
        if p in NO_MONITOR: continue
        meta, res = M.monitor(p); s = M.write(p, meta, res); print(p, "done", s["hyb"]["anchor"], flush=True)


def _doomgeneric(scratch):
    scratch = Path(scratch); roots(scratch / "results", scratch / "work")
    E.run_program("doomgeneric"); L.run_program("doomgeneric"); meta, res = M.monitor("doomgeneric"); M.write("doomgeneric", meta, res)


SUBS = (("e22", "comment_arm"), ("e23", "arms"), ("e22", "monitor"))


def parity(scratch):
    scratch = Path(scratch); me = os.path.abspath(__file__)
    for mode, d in (("_base", scratch / "base"), ("_wrap", scratch / "wrap")):
        subprocess.run([sys.executable, "-s", me, mode, str(d)], check=True)
    lines, ok = ["# E26 parity check (PYTHONHASHSEED=0)\n",
                 "doomgeneric (an E22/E23 program) run twice in separate processes: through the full wrapper, and through the frozen",
                 "modules with only the output roots moved. Byte-for-byte comparison of every output file:\n"], True
    for sub in SUBS:
        a, b = scratch / "base" / "results" / Path(*sub), scratch / "wrap" / "results" / Path(*sub)
        for f in sorted(a.glob("*doomgeneric*")):
            same = (b / f.name).exists() and filecmp.cmp(f, b / f.name, shallow=False); ok &= same
            lines.append(f"* {'/'.join(sub)}/{f.name}: {'identical' if same else 'DIFFERENT'}")
    lines.append(f"\n**Parity: {'PASSED' if ok else 'FAILED'}**")
    R26.mkdir(parents=True, exist_ok=True); (R26 / "E26_PARITY.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))


def hashspread(scratch):
    scratch = Path(scratch); me = os.path.abspath(__file__); stored = REPO / "results"
    def stats(base):
        c = json.load(open(base / "e22" / "comment_arm" / "summary_doomgeneric.json"))["primary"]
        l_ = json.load(open(base / "e23" / "arms" / "summary_doomgeneric.json"))
        return dict(C_cut=c["cutoff"], C_n=c["emitted"], V_cut=l_["V_primary"]["cutoff"], V_n=l_["V_primary"]["n_emitted"],
                    F_cut=l_["F_primary"]["cutoff"], F_n=l_["F_primary"]["n_emitted"])
    rows = [("stored (E22/E23 runs, hash seed unrecorded)", stats(stored))]
    for hs in range(5):
        d = scratch / f"hs{hs}"
        subprocess.run([sys.executable, "-s", me, "_base", str(d)], check=True, env=dict(os.environ, E26_HASHSEED=str(hs), PYTHONHASHSEED=str(hs)))
        rows.append((f"hash seed {hs}", stats(d / "results")))
    lines = ["# E26: hash-seed sensitivity of the frozen arms on doomgeneric (disclosed limit)\n",
             "| run | comment cutoff | comment pairs | V cutoff | V pairs | F cutoff | F pairs |", "|---|---|---|---|---|---|---|"]
    f = lambda x: "none" if x is None else f"{x:.6f}"
    lines += [f"| {n} | {f(s['C_cut'])} | {s['C_n']} | {f(s['V_cut'])} | {s['V_n']} | {f(s['F_cut'])} | {s['F_n']} |" for n, s in rows]
    (R26 / "E26_HASHSPREAD.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))


# ---- P1, P2 (arm outputs)
def comment_pairs(prog):
    p = E.OUT / f"pairs_{prog}_primary.csv"
    return [r for r in csv.DictReader(open(p)) if r["ref_program"] == E.REF] if p.exists() else []


LIBC = set("""printf fprintf sprintf snprintf vsnprintf vsprintf vfprintf puts fputs putchar fputc fgets fgetc getc
fopen fclose fread fwrite fseek ftell rewind fflush feof ferror remove rename tmpfile malloc calloc realloc free memcpy
memmove memset memcmp strcpy strncpy strcat strncat strcmp strncmp strlen strchr strrchr strstr strdup strtol strtoul
strtod atoi atol atof abs labs exit abort atexit getenv system qsort bsearch rand srand time clock difftime mktime
localtime gmtime strftime va_start va_end va_arg va_copy isalpha isdigit isspace isupper islower toupper tolower
sqrt sin cos tan atan atan2 pow floor ceil fabs fmod exp log assert open close read write lseek stat fstat access
mkdir unlink perror errno setjmp longjmp signal raise sscanf scanf fscanf sizeof""".split())


def p12():
    out = ["# E26 P1 and P2 (registered scoring)\n"]
    def wl(k, n): return A.wilson(k, n) if n else (float("nan"), float("nan"))
    # P1
    ref, _ = L.extract(E.REF)
    cells, fails = [], []
    for prog in CONTROLS:
        elig = sum(f["loc"] >= E.MIN_LOC for f in E.load_functions(prog)); bound = math.floor(elig / 1000)
        cp = comment_pairs(prog)
        port, _ = L.extract(prog)
        for arm, rows in (("comments", cp), ("fields", S.pairs(prog, "F", "primary")), ("vocab", S.pairs(prog, "V", "primary"))):
            n = len(rows); libc = 0
            if arm == "vocab":
                for r in rows:
                    sh = ref.get(int(r["ref_row"]), {}).get("V", set()) & port.get(int(r["port_row"]), {}).get("V", set())
                    libc += bool(sh) and sh <= LIBC
            ok = n <= bound; cells.append((prog, arm, elig, n, bound, ok, libc))
    p1a = all(c[5] for c in cells if c[1] != "vocab"); p1b = all(c[5] for c in cells if c[1] == "vocab")
    out.append("## P1: controls stay clean\n\n| control | arm | eligible | emitted | bound | within | libc-only pairs |\n|---|---|---|---|---|---|---|")
    out += [f"| {a} | {b} | {c} | {d} | {e} | {f} | {g if b == 'vocab' else ''} |" for a, b, c, d, e, f, g in cells]
    out.append(f"\n**P1a (comments and fields): {'PASSED' if p1a else 'FAILED'}.  P1b (call vocabulary): {'PASSED' if p1b else 'FAILED'}**\n")
    # P2
    rows2 = []
    for prog in VF26:
        for arm, prs in (("comments", comment_pairs(prog)), ("fields", S.pairs(prog, "F", "primary"))):
            n = len(prs); k = sum(S.agree(r["ref_name"], r["port_name"], "hyb") for r in prs)
            lo, hi = wl(k, n); rows2.append((prog, arm, n, k, k / n if n else float("nan"), lo, hi, n >= 30))
    def verdict(rr):
        sc = [r for r in rr if r[7]]
        if len(sc) < 4: return f"UNTESTABLE ({len(sc)} scorable cells)"
        k = sum(r[4] >= 0.90 for r in sc); return f"{'PASSED' if k >= 0.8 * len(sc) else 'FAILED'} ({k} of {len(sc)} scorable cells at >= 0.90)"
    out.append("## P2: fork matches are precise (VF)\n\n| program | arm | emitted | name_hyb agree | precision | 97.5% Wilson | scorable |\n|---|---|---|---|---|---|---|")
    out += [f"| {a} | {b} | {c} | {d} | {e:.3f} | {f:.2f}-{g:.2f} | {h} |" for a, b, c, d, e, f, g, h in rows2]
    out.append(f"\n**P2: {verdict(rows2)}**; without derp: {verdict([r for r in rows2 if r[0] != 'derp'])}\n")
    # descriptive: d2k, call vocabulary, every other program
    out.append("## Descriptive: emitted pairs and name_hyb precision by program and arm\n\n| program | class | comments | fields | vocab | Quake entrapment (comments; V; F) |\n|---|---|---|---|---|---|")
    for prog in ALL26:
        def cell(prs):
            n = len(prs); k = sum(S.agree(r["ref_name"], r["port_name"], "hyb") for r in prs)
            return f"{n} ({k / n:.2f})" if n else "0"
        try:
            cs = json.load(open(E.OUT / f"summary_{prog}.json")).get("entrapment", {})
            ls_ = json.load(open(L.OUT / f"summary_{prog}.json"))
            ent = f"{cs.get('quake_ref', '')}; {ls_['V_primary'].get('entrapment', {}).get('quake', '')}; {ls_['F_primary'].get('entrapment', {}).get('quake', '')}"
        except FileNotFoundError: ent = "not run"
        out.append(f"| {prog} | {CLS26[prog]} | {cell(comment_pairs(prog))} | {cell(S.pairs(prog, 'F', 'primary'))} | {cell(S.pairs(prog, 'V', 'primary'))} | {ent} |")
    (OUT / "E26_P1_P2.md").write_text("\n".join(out) + "\n"); print("\n".join(out))


# ---- P3 (strict bar, sampling, scoring)
P3_PROGS = {"D1": VF26 + BF26, "D3": VF26 + BF26 + TR26 + RW26}


def strict_scores(prog, rows):
    """D1: code-text shingle Jaccard (as in layer_T); D3: comment cosine (as in layer_C). Frozen functions only."""
    out = {"T": {}, "C": {}}
    rf_all = E.load_functions(E.REF); pf = E.load_functions(prog)
    rf = [f for f in rf_all if f["loc"] >= 6]; pfx = [f for f in pf if f["loc"] >= 6]
    if prog not in M.CROSS:
        tr, tp = M.tokens(E.REF, rf), M.tokens(prog, pfx)
        for r in rows:
            f, g = int(r["ref_row"]), int(r["g"])
            if f in tr and g in tp: out["T"][f] = AR.jaccard(AR.shingle_array(tr[f]), AR.shingle_array(tp[g]))
    docs_p = E.WORK / "docs" / f"{prog}_primary.json"
    if docs_p.exists():
        docs = json.load(open(docs_p))
        rd = {int(k): v[0] for k, v in docs["ref"].items()}; pd_ = {int(k): v[0] for k, v in docs["port"].items()}
        rr, pr = sorted(rd), sorted(pd_)
        vocab, idf = E.fit_idf([[rd[r] for r in rr], [pd_[r] for r in pr]])
        Am = E.vectorise([rd[r] for r in rr], vocab, idf); Bm = E.vectorise([pd_[r] for r in pr], vocab, idf)
        ri = {r: i for i, r in enumerate(rr)}; pi = {r: i for i, r in enumerate(pr)}
        for r in rows:
            f, g = int(r["ref_row"]), int(r["g"])
            if f in ri and g in pi: out["C"][f] = float(Am[ri[f]].multiply(Bm[pi[g]]).sum())
    return out


STRICT_LAYER = {"D1": "T", "D3": "C"}   # the layer whose "kept" the strict bar re-tests, in B>A and strict both-kept
STRICT_Q = {"D1": "Q_CODE", "D3": "Q_COMMENT"}


def all_cells():
    res = {}
    for pair, progs in P3_PROGS.items():
        A.programs = (lambda ps=progs: [p for p in ps if (A.R / "e22" / "monitor" / f"profile_{p}.csv").exists()])
        c = A.cells(pair)
        lay = STRICT_LAYER[pair]
        by_prog = defaultdict(list)
        for k in ("B>A", "both_kept"):
            for x in c.get(k, []): by_prog[x["program"]].append(x)
        for prog, xs in by_prog.items():
            sc = strict_scores(prog, [dict(ref_row=x["ref_row"], g=x["g"]) for x in xs])[lay]
            for x in xs: x["strict"] = sc.get(x["ref_row"]); x["strict_ok"] = x["strict"] is not None and x["strict"] >= 0.9
        c["B>A_strict"] = [x for x in c.get("B>A", []) if x.get("strict_ok")]
        c["both_kept_strict"] = [x for x in c.get("both_kept", []) if x.get("strict_ok")]
        res[pair] = c
    return res


def feasibility():
    c = all_cells(); lines = ["# E26 feasibility (counts only, before sampling)\n", "| pair | cell | rows | programs | lineages |", "|---|---|---|---|---|"]
    for pair, cm in c.items():
        for k in ("A>B", "B>A", "B>A_strict", "both_kept", "both_kept_strict", "both_changed"):
            v = cm.get(k, []); lines.append(f"| {pair} | {k} | {len(v)} | {len({x['program'] for x in v})} | {len({x['lineage'] for x in v})} |")
    (OUT / "E26_FEASIBILITY.md").write_text("\n".join(lines) + "\n")
    json.dump({p: {k: v for k, v in cm.items()} for p, cm in c.items()}, open(A.WORK / "cells.json", "w"))
    print("\n".join(lines))


PLAN = (("A>B", 40), ("B>A_strict", 40), ("B>A", 16), ("both_kept", 8), ("both_kept_strict", 8), ("both_changed", 8), ("random", 24))


def sample():
    c = json.load(open(A.WORK / "cells.json")); rng = random.Random(262); items = []
    for pair, cm in c.items():
        cm["random"] = [x for k in ("A>B", "B>A", "both_kept", "both_changed") for x in cm.get(k, [])]
        taken = set()
        for k, n in PLAN:
            pool = [x for x in cm.get(k, []) if (x["program"], x["ref_row"]) not in taken]
            if k == "A>B" and not (len(cm.get(k, [])) >= 20 and len({x["lineage"] for x in cm.get(k, [])}) >= 3): continue
            if k == "B>A_strict" and len(cm.get(k, [])) < 10: continue
            bylin = defaultdict(list)
            for x in pool: bylin[x["lineage"]].append(x)
            for v in bylin.values(): rng.shuffle(v)
            pick = []
            if k == "random":
                pool2 = list(pool); rng.shuffle(pool2); pick = pool2[:n]
            else:
                while len(pick) < n and any(bylin.values()):
                    for l_ in sorted(bylin):
                        if bylin[l_] and len(pick) < n: pick.append(bylin[l_].pop())
            for x in pick:
                taken.add((x["program"], x["ref_row"])); items.append(dict(x, stratum=k))
    rng.shuffle(items)
    PK = A.WORK / "packets"; PK.mkdir(parents=True, exist_ok=True); blocks = defaultdict(list); key = []
    for i, x in enumerate(items, 1):
        iid = f"{x['pair']}-{i:03d}"
        a, af = A.snippet(E.REF, x["ref_row"]); b, bf = A.snippet(x["program"], x["g"])
        blocks[x["pair"]].append(f"### ITEM {iid}\n\nFunction A ({af}):\n```\n{a}\n```\n\nFunction B ({bf}):\n```\n{b}\n```\n")
        key.append(dict(item=iid, pair=x["pair"], stratum=x["stratum"], cell=x["cell"], program=x["program"], lineage=x["lineage"],
                        ref_row=x["ref_row"], ref_name=x["ref_name"], g=x["g"], port_name=x["port_name"], nominators=x["nominators"],
                        strict=x.get("strict", "")))
    for pair, bl in blocks.items(): (PK / f"{pair}_packet.md").write_text("\n".join(bl))
    with open(OUT / "sample_key.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(key[0])); w.writeheader(); w.writerows(key)
    print(Counter((x["pair"], x["stratum"]) for x in key))


def score():
    key = list(csv.DictReader(open(OUT / "sample_key.csv"))); feas = json.load(open(A.WORK / "cells.json"))
    def load(rd):
        o = {}
        for p in sorted(OUT.glob(f"ratings_{rd}_*.csv")):
            for r in csv.DictReader(open(p)): o[r["item"].strip()] = {k: (v or "").strip().upper() for k, v in r.items()}
        return o
    R1, R2 = load("reader1"), load("reader2"); out = ["# E26 P3 scores (registered analysis)\n"]; verdicts = {}
    for pair, (Al, Bl) in A.PAIRS.items():
        qa, qb = ("Q_" + A.QNAME[Al]).upper(), ("Q_" + A.QNAME[Bl]).upper(); sq = STRICT_Q[pair]
        def rated(stratum): return [(k, R1.get(k["item"]), R2.get(k["item"])) for k in key if k["pair"] == pair and k["stratum"] == stratum and R1.get(k["item"]) and R2.get(k["item"])]
        def conf(stratum, fwd):
            n = c = 0; lins = set()
            for k, r1, r2 in rated(stratum):
                n += 1; s0 = r1.get("Q0") == r2.get("Q0") == "SAME"
                ok = s0 and (r1.get(qa) == r2.get(qa) == "SAME" and r1.get(qb) == r2.get(qb) == "CHANGED" if fwd else
                             r1.get(qb) == r2.get(qb) == "SAME" and r1.get(qa) == r2.get(qa) == "CHANGED")
                c += ok
                if ok: lins.add(k["lineage"])
            lo, hi = A.wilson(c, n); return dict(n=n, conf=c, share=c / n if n else float("nan"), lo=lo, hi=hi, lineages=len(lins))
        fcell = feas[pair].get("A>B", []); rcell = feas[pair].get("B>A_strict", [])
        f_testable = len(fcell) >= 20 and len({x["lineage"] for x in fcell}) >= 3
        F = conf("A>B", True)
        f_pass = F["n"] > 0 and F["share"] >= 0.5 and F["lo"] >= 0.3 and F["conf"] >= 10 and F["lineages"] >= 3
        cal = rated("both_kept_strict"); g_n = len(cal); g_k = sum(r1.get(sq) == r2.get(sq) == "SAME" for _, r1, r2 in cal)
        gate = g_n > 0 and g_k >= math.ceil(0.75 * g_n)
        if len(rcell) >= 10:
            Rv = conf("B>A_strict", False); r_hold = Rv["share"] <= 0.25; rtxt = f"rated {Rv['n']}, confirmed {Rv['conf']} ({Rv['share']:.3f}; 97.5% Wilson {Rv['lo']:.2f}-{Rv['hi']:.2f})"
        else:
            Rv = None; r_hold = len(rcell) <= 0.25 * len(fcell); rtxt = f"instrument count {len(rcell)} against 0.25 x forward {len(fcell)}"
        if not f_testable: v = "UNTESTABLE (forward cell)"
        elif not gate: v = "UNTESTABLE (strict calibration gate)" if f_pass else "FAILED (forward); reverse UNTESTABLE (strict calibration gate)"
        else: v = "PASSED" if f_pass and r_hold else "FAILED"
        verdicts[pair] = v
        out.append(f"## {pair}: {Al} against {Bl}: **{v}**\n")
        out.append(f"* forward (A kept, B changed): rows {len(fcell)}; rated {F['n']}, confirmed {F['conf']} ({F['share']:.3f}; 97.5% Wilson lower {F['lo']:.3f}); lineages {F['lineages']}; pass {f_pass}")
        out.append(f"* strict reverse (B kept at the strict bar, A changed): rows {len(rcell)}; {rtxt}; holds {r_hold}")
        out.append(f"* strict calibration gate: {g_k} of {g_n} SAME/SAME on {sq}; gate {'met' if gate else 'not met'}")
        for st in ("B>A", "both_kept", "both_changed"):
            its = rated(st)
            if st == "B>A": d = conf(st, False); out.append(f"* ordinary reverse (descriptive): {d['conf']} of {d['n']} confirmed")
            else:
                want = "SAME" if st == "both_kept" else "CHANGED"
                k_ = sum(r1.get(qa) == r2.get(qa) == want and r1.get(qb) == r2.get(qb) == want for _, r1, r2 in its)
                out.append(f"* calibration {st}: {k_} of {len(its)}")
        rr = rated("random"); fw = rv = 0
        for _, r1, r2 in rr:
            if r1.get(qa) == r2.get(qa) == "SAME" and r1.get(qb) == r2.get(qb) == "CHANGED": fw += 1
            if r1.get(qb) == r2.get(qb) == "SAME" and r1.get(qa) == r2.get(qa) == "CHANGED": rv += 1
        out.append(f"* unstratified rows (descriptive, reader space): {fw} A same / B changed, {rv} the reverse, of {len(rr)}\n")
    allv = list(verdicts.values())
    p3 = "PASSED" if all(v == "PASSED" for v in allv) else ("UNTESTABLE" if any(v.startswith("UNTESTABLE") for v in allv) and not any(v.startswith("FAILED") for v in allv) else "FAILED")
    out.append(f"**P3: {p3}**\n")
    agree = defaultdict(lambda: [0, 0])
    for k in key:
        r1, r2 = R1.get(k["item"]), R2.get(k["item"])
        if not r1 or not r2: continue
        for q in ("Q0", "Q_CODE", "Q_COMMENT", "Q_FIELDS"):
            if r1.get(q) and r2.get(q): agree[q][0] += r1[q] == r2[q]; agree[q][1] += 1
    out.append("## Reader agreement (raw)\n" + "\n".join(f"* {q}: {a}/{n}" for q, (a, n) in agree.items()))
    (OUT / "E26_P3_SCORES.md").write_text("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd in ("_base", "_wrap"): _doomgeneric(rest[0])
    elif cmd == "parity": parity(rest[0])
    elif cmd == "hashspread": hashspread(rest[0])
    elif cmd == "comments": run_comments(rest or ALL26)
    elif cmd == "layers": run_layers(rest or ALL26)
    elif cmd == "monitor": run_monitor(rest or ALL26)
    else: {"p12": p12, "feasibility": feasibility, "sample": sample, "score": score}[cmd]()
