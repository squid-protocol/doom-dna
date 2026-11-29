"""DOOM-E22 comment arm (registered design: preregistration/E22_LAYER_MONITOR.md, section D).

Extraction, attachment, masking, documents, TF-IDF cosine reciprocal best hits, same-file word-redistribution decoys
(K = 25, seeds 220-244), pooled q-value cutoff (E7 Amendment 2 formula, as in E12's pooled_cutoff_fdr), Quake entrapment,
and the registered sensitivities. Writes per-program outputs; comment TEXT stays in WORK (third-party, outside git),
only identifiers, counts and scores go to results/e22/.

Deviations recorded at freeze (before any run):
* D-1 Masking rule 3 uses function names only: the scans hold no struct-field table (Claude review finding 5).
* D-2 Strict-masking sensitivity drops subwords of each document's OWN function name (the candidate partner's name is
  not known before matching; for name-key partners the two coincide).
* D-3 Entrapment uses the program's main-run cutoff on a reference of linuxdoom + quake + quake2 documents.
* D-4 Decoys redistribute words within a linuxdoom source file; files with one observable document give a decoy equal to
  the real document (conservative: it raises the cutoff). Their count is reported.

usage: python3 -I e22_comments.py smoke            # chocolate-doom counts only (no matching, no score)
       python3 -I e22_comments.py run [prog ...]   # comment arm, all registered programs by default
"""
import csv, json, math, os, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy import sparse

REPO = Path(__file__).resolve().parents[1]
SCANS = Path("/srv/storage_16tb/projects/doom-e7-work/scans/704cb35f0")
SRC = Path("/srv/storage_16tb/projects/doom-e7-work/repos")
WORK = Path("/srv/storage_16tb/projects/doom-e7-work/e22")
OUT = REPO / "results" / "e22" / "comment_arm"
REF = "linuxdoom"
MIN_LOC, MIN_WORDS, K, SEED0, FDR = 6, 4, 25, 220, 0.01
SWEEP = (0.001, 0.05, 0.10)

VF = ["doomgeneric", "sdl-doom", "doom-ascii", "doom-wasm", "puredoom", "mood", "fastdoom", "doom-ios", "crispy-doom", "inter-doom"]
BF = ["prboom-plus", "woof", "nugget-doom", "dsda-doom"]
RA = ["doomretro", "eternity", "odamex", "edge-classic", "srb2"]
TR = ["gore", "doom-scheme", "dartdoom", "mochadoom", "kocoa-doom", "managed-doom"]
RW = ["room4doom", "rust-doom", "helion"]
UN = ["nginx", "leveldb", "curl", "libuv", "lua"]
SA = ["quake", "quake2"]
DEV = ["chocolate-doom"]
CLASS = {**{p: "VF" for p in VF}, **{p: "BF" for p in BF}, **{p: "RA" for p in RA}, **{p: "TR" for p in TR},
         **{p: "RW" for p in RW}, **{p: "UN" for p in UN}, **{p: "SA" for p in SA}, **{p: "DEV" for p in DEV}}
PROGRAMS = DEV + VF + BF + RA + TR + RW + UN + SA
DEDUP = {"mood", "puredoom"}

CLIKE = {"c", "h", "cc", "cpp", "cxx", "hpp", "hh", "hxx", "java", "kt", "kts", "cs", "go", "dart", "rs", "js", "ts",
         "jsx", "tsx", "swift", "m", "mm", "zig", "scala", "C", "H", "cr_c"}
HASH = {"py", "cr", "rb", "sh", "nim"}
SEMI = {"scm", "ss", "sls", "sld", "rkt", "lisp", "el", "asm", "s", "S", "inc"}
LISP = {"scm", "ss", "sls", "sld", "rkt", "lisp", "el"}
DASH = {"lua", "hs", "sql", "adb", "ads"}
FORTRAN = {"f", "f77", "f90", "for", "F", "F90"}
COBOL = {"cbl", "cob", "cpy", "CBL", "COB"}
FSHARP = {"fs", "fsi", "fsx", "ml", "mli"}
BOILER = re.compile(r"licen[cs]e|copyright|warranty|general public|free software|\$id|\$log|emacs style|"
                    r"all rights reserved|merchantability|spdx|redistribut", re.I)
TOKEN = re.compile(r"[A-Za-z0-9_]+(?:-[A-Za-z0-9_]+)*")
WORD = re.compile(r"[a-z0-9]+")
CAMEL = re.compile(r"[a-z][A-Z]")
ALLCAPS = re.compile(r"^(?=.*[A-Z])[A-Z0-9]{3,}$")
CODE_MARKS = (";", "{", "}", "=", "#define")


# ------------------------------------------------------------------ extraction (per-line records with block ids)
def _clike(text, ext, line_marker="//", block=("/*", "*/")):
    """Returns list of (lineno, raw_comment_text, block_id, full_line). Strings skipped; Rust lifetimes not strings."""
    recs, i, n, line, bid = [], 0, len(text), 1, 0
    last_line_comment_line = -10
    while i < n:
        c = text[i]
        if c == "\n":
            line += 1; i += 1; continue
        if c == '"' or (c == "'" and not (ext == "rs" and not (i + 2 < n and (text[i + 2] == "'" or text[i + 1] == "\\")))):
            q = c; i += 1
            while i < n and text[i] != q and text[i] != "\n":
                i += 2 if text[i] == "\\" else 1
            i += 1; continue
        if block and text.startswith(block[0], i):
            j = text.find(block[1], i + len(block[0])); j = n if j < 0 else j
            bid += 1
            body = text[i + len(block[0]):j]
            start_of_line = text.rfind("\n", 0, i) + 1
            full = text[start_of_line:i].strip() == ""
            for k, seg in enumerate(body.split("\n")):
                recs.append((line + k, seg, bid, full))
            line += body.count("\n"); i = j + len(block[1]); continue
        if text.startswith(line_marker, i):
            j = text.find("\n", i); j = n if j < 0 else j
            start_of_line = text.rfind("\n", 0, i) + 1
            full = text[start_of_line:i].strip() == ""
            if not (full and last_line_comment_line == line - 1):
                bid += 1
            recs.append((line, text[i + len(line_marker):j], bid, full))
            last_line_comment_line = line if full else -10
            i = j; continue
        i += 1
    return recs


def _prefix(text, marker, lisp=False):
    recs, bid, prev_full = [], 0, False
    for ln, raw in enumerate(text.split("\n"), 1):
        instr, k, pos = False, 0, -1
        while k < len(raw):
            ch = raw[k]
            if lisp and raw.startswith("#\\", k):
                k += 3; continue
            if ch == "\\" and instr:
                k += 2; continue
            if ch == '"':
                instr = not instr
            elif not instr and raw.startswith(marker, k):
                pos = k; break
            k += 1
        if pos < 0:
            prev_full = False; continue
        full = raw[:pos].strip() == ""
        if not (full and prev_full):
            bid += 1
        recs.append((ln, raw[pos + len(marker):], bid, full)); prev_full = full
    return recs


def _fortran(text):
    recs, bid, prev = [], 0, False
    for ln, raw in enumerate(text.split("\n"), 1):
        if raw[:1] in ("c", "C", "*", "!"):
            if not prev: bid += 1
            recs.append((ln, raw[1:], bid, True)); prev = True
        elif "!" in raw:
            bid += 1; recs.append((ln, raw.split("!", 1)[1], bid, False)); prev = False
        else:
            prev = False
    return recs


def _cobol(text):
    recs, bid, prev = [], 0, False
    for ln, raw in enumerate(text.split("\n"), 1):
        if len(raw) > 6 and raw[6] in "*/":
            if not prev: bid += 1
            recs.append((ln, raw[7:], bid, True)); prev = True
        else:
            prev = False
    return recs


def extract(path):
    name = os.path.basename(path)
    ext = name.rsplit(".", 1)[-1] if "." in name else ""
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None, ext
    if ext in CLIKE: return _clike(text, ext), ext
    if ext in FSHARP: return _clike(text, ext, "//", ("(*", "*)")), ext
    if ext in HASH: return _prefix(text, "#"), ext
    if ext in SEMI: return _prefix(text, ";", lisp=ext in LISP), ext
    if ext in DASH: return _prefix(text, "--"), ext
    if ext in FORTRAN: return _fortran(text), ext
    if ext in COBOL: return _cobol(text), ext
    return None, ext


def clean(s):
    return s.strip().strip("*/=-#;!<>|~+").strip()


def norm_words(s):
    return " ".join(WORD.findall(s.lower()))


def code_like(s, ext):
    marks = list(CODE_MARKS) + ([] if ext in LISP else ["(", ")"])
    if sum(1 for m in marks if m in s) < 2:
        return False
    nonsp = [ch for ch in s if not ch.isspace()]
    return bool(nonsp) and sum(ch.isalpha() for ch in nonsp) / len(nonsp) <= 0.5


# ------------------------------------------------------------------ functions from the scan
def load_functions(prog):
    db = SCANS / prog / f"{prog}_galaxy_master.db"
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    rows = con.execute("SELECT f.id, COALESCE(f.func_name,''), COALESCE(f.loc,0), COALESCE(f.start_line,0), "
                       "COALESCE(fi.file_path, fi.file_name, '') FROM function_data f LEFT JOIN file_data fi "
                       "ON fi.id = f.file_id ORDER BY f.id").fetchall()
    con.close()
    return [dict(row=r, fid=a, name=b, loc=int(c), start=int(d), file=e) for r, (a, b, c, d, e) in enumerate(rows)]


def src_root(prog):
    return SRC / prog


def short_name(n):
    return re.split(r"::|\.", n.strip())[-1] if n else ""


# ------------------------------------------------------------------ attachment
def attach(prog, full_gap=False):
    """Returns (funcs, per-function attached lines, stats, all comment lines by file for banner/vocab).
    attached[row] = list of (raw_clean_text, code_like_flag)."""
    funcs = load_functions(prog)
    byfile = defaultdict(list)
    for f in funcs:
        if f["start"] > 0 and f["loc"] > 0 and f["file"]:
            byfile[f["file"]].append(f)
    attached = defaultdict(list)
    st = Counter()
    all_lines = []  # (file, normalised) for banner counts
    for rel, fl in byfile.items():
        path = src_root(prog) / rel
        recs, ext = extract(str(path))
        if not recs:
            continue
        lines_of_file = open(path, encoding="utf-8", errors="replace").read().split("\n")
        blocks = defaultdict(list)
        for ln, txt, b, full in recs:
            blocks[b].append((ln, txt, full))
        keep = {}
        for b, items in blocks.items():
            joined = " ".join(t for _, t, _ in items)
            if BOILER.search(joined):
                st["blocks_boiler"] += 1; continue
            if items[0][0] <= 3:
                st["blocks_file_level"] += 1; continue
            keep[b] = items
        spans = [(f["start"], f["start"] + f["loc"] - 1, f) for f in fl]
        line_to_block = {}
        for b, items in keep.items():
            for ln, txt, full in items:
                c = clean(txt)
                if c:
                    line_to_block[ln] = (b, c)
                    all_lines.append((rel, norm_words(c)))
        assigned = set()
        # headers first
        for s, e, f in sorted(spans, key=lambda x: x[0]):
            if full_gap:
                prev_end = max([e2 for s2, e2, _ in spans if e2 < s], default=0)
                cand = [ln for ln in line_to_block if prev_end < ln < s]
                for ln in cand:
                    if ln not in assigned:
                        attached[f["row"]].append((line_to_block[ln][1], code_like(line_to_block[ln][1], ext), "h"))
                        assigned.add(ln)
                continue
            best = None
            for b, items in keep.items():
                L = items[-1][0]
                if not (s - 2 <= L <= s - 1):
                    continue
                if not all(full for _, _, full in items):
                    continue
                if any(lines_of_file[k - 1].strip() for k in range(L + 1, s)):
                    continue
                first = items[0][0]
                overl = any((s2 <= first <= e2 or s2 <= L <= e2) and not (s2 <= s and e >= 0 and e2 >= e and s2 < s)
                            for s2, e2, f2 in spans if f2 is not f)
                if overl:
                    continue
                best = b
            if best is not None:
                for ln, txt, full in keep[best]:
                    if ln in line_to_block and ln not in assigned:
                        attached[f["row"]].append((line_to_block[ln][1], code_like(line_to_block[ln][1], ext), "h"))
                        assigned.add(ln)
                st["headers"] += 1
        # body: innermost span
        for ln, (b, c) in line_to_block.items():
            if ln in assigned:
                continue
            inner = [(e - s, f) for s, e, f in spans if s <= ln <= e]
            if not inner:
                st["lines_unattached"] += 1; continue
            f = min(inner, key=lambda x: x[0])[1]
            attached[f["row"]].append((c, code_like(c, ext), "b")); assigned.add(ln)
    for f in funcs:
        if f["loc"] < MIN_LOC and f["row"] in attached:
            st["lines_on_ineligible"] += len(attached.pop(f["row"]))
    return funcs, attached, st, all_lines


def banner_set(attached, all_lines):
    files_of, funcs_of = defaultdict(set), defaultdict(set)
    for rel, q in all_lines:
        if q: files_of[q].add(rel)
    for row, items in attached.items():
        for c, _, _ in items:
            q = norm_words(c)
            if q: funcs_of[q].add(row)
    return {q for q in set(files_of) | set(funcs_of) if len(files_of.get(q, ())) >= 3 or len(funcs_of.get(q, ())) >= 3}


# ------------------------------------------------------------------ masking and documents
def subwords(name):
    parts = re.split(r"_|(?<=[a-z])(?=[A-Z])", short_name(name))
    return {p.lower() for p in parts if len(p) >= 3}


def make_masker(names, control_vocab):
    names_exact = set(names)
    names_lower = {n.lower() for n in names if len(n) >= 4}

    def mask_line(s):
        out = []
        for t in TOKEN.findall(s):
            if t in names_exact: continue
            if "_" in t and re.search(r"[A-Za-z]", t): continue
            if CAMEL.search(t): continue
            if "-" in t: continue
            if ALLCAPS.match(t): continue
            if t == t.lower() and t.lower() in names_lower and t.lower() not in control_vocab: continue
            out.append(t)
        return " ".join(out)
    return mask_line


def mentions_name(s, names_exact):
    return any(t in names_exact for t in TOKEN.findall(s))


def build_docs(funcs, attached, banners, mask_line, variant, names_exact):
    """variant in {'primary','unmasked','strict','codekept'}. Returns {row: (doc_string, leak)}; leak in prose/name/code."""
    docs = {}
    for f in funcs:
        if f["loc"] < MIN_LOC or f["row"] not in attached:
            continue
        parts, leak = [], "prose"
        own = subwords(f["name"]) if variant == "strict" else set()
        has_code = False
        for c, is_code, _ in attached[f["row"]]:
            if norm_words(c) in banners:
                continue
            if is_code:
                has_code = True
                if variant != "codekept":
                    continue
            if mentions_name(c, names_exact):
                leak = "name" if leak == "prose" else leak
            m = c if variant == "unmasked" else mask_line(c)
            ws = WORD.findall(m.lower())
            if own:
                ws = [w for w in ws if w not in own]
            parts += ws
        if variant == "codekept" and has_code:
            leak = "code"
        if len(parts) >= MIN_WORDS:
            docs[f["row"]] = (" ".join(parts), leak)
    return docs


# ------------------------------------------------------------------ TF-IDF and reciprocal best hits
def fit_idf(doc_lists):
    vocab, df, n = {}, Counter(), 0
    for docs in doc_lists:
        for d in docs:
            n += 1
            for t in set(d.split()):
                df[t] += 1; vocab.setdefault(t, len(vocab))
    idf = np.zeros(len(vocab))
    for t, j in vocab.items():
        idf[j] = math.log((1 + n) / (1 + df[t])) + 1
    return vocab, idf


def vectorise(docs, vocab, idf):
    rows, cols, vals = [], [], []
    for r, d in enumerate(docs):
        for t, k in Counter(d.split()).items():
            j = vocab.get(t)
            if j is not None:
                rows.append(r); cols.append(j); vals.append((1 + math.log(k)) * idf[j])
    m = sparse.csr_matrix((vals, (rows, cols)), shape=(len(docs), len(vocab)), dtype=np.float64)
    nrm = np.sqrt(np.asarray(m.multiply(m).sum(axis=1)).ravel()); nrm[nrm == 0] = 1
    return sparse.diags(1 / nrm) @ m


TIE = 1e-9


def rbh(A, B, chunk=4000):
    """A: ref (m x V), B: port (n x V), both L2-normalised. Returns list of (i, j, cos) reciprocal best hits with unique
    (non-tied) bests on both sides, and the count of ambiguous (tied) ref rows."""
    m, n = A.shape[0], B.shape[0]
    if m == 0 or n == 0:
        return [], 0
    rbest = np.full(m, -1.0); rarg = np.full(m, -1); rtie = np.zeros(m, bool)
    cbest = np.full(n, -1.0); carg = np.full(n, -1); ctie = np.zeros(n, bool)
    BT = B.T.tocsc()
    for s in range(0, n, chunk):
        S = (A @ BT[:, s:s + chunk]).toarray()
        cb = S.max(axis=0); ca = S.argmax(axis=0)
        cnt = (S >= cb[None, :] - TIE).sum(axis=0)
        cbest[s:s + chunk] = cb; carg[s:s + chunk] = ca; ctie[s:s + chunk] = cnt > 1
        rb = S.max(axis=1); ra = S.argmax(axis=1) + s
        rc = (S >= rb[:, None] - TIE).sum(axis=1)
        better = rb > rbest + TIE; same = np.abs(rb - rbest) <= TIE
        rtie = np.where(better, rc > 1, np.where(same, True, rtie))
        rarg = np.where(better, ra, rarg); rbest = np.where(better, rb, rbest)
    out, amb = [], 0
    for i in range(m):
        j = rarg[i]
        if rbest[i] <= 0:
            continue
        if rtie[i]:
            amb += 1; continue
        if carg[j] == i and not ctie[j]:
            out.append((i, int(j), float(rbest[i])))
    return out, amb


def qvalue_cutoff(real, decoys, fdr):
    """E12 pooled_cutoff_fdr on distance = 1 - cosine. Returns cosine cutoff, or None if none qualifies."""
    if len(real) == 0:
        return None
    Kd = len(decoys); ts = np.sort(1 - np.asarray(real)); n_t = np.arange(1, len(ts) + 1)
    nd = np.sum([np.searchsorted(np.sort(1 - np.asarray(d)), ts, side="right") for d in decoys], axis=0)
    est = (nd + 1) / (Kd * n_t); q = np.minimum.accumulate(est[::-1])[::-1]; ok = np.flatnonzero(q <= fdr)
    return float(1 - ts[ok[-1]]) if len(ok) else None


def decoy_docs(ref_rows, ref_docs, ref_file, seed):
    rng = np.random.default_rng(seed)
    byf = defaultdict(list)
    for k, r in enumerate(ref_rows):
        byf[ref_file[r]].append(k)
    out = [None] * len(ref_rows)
    for fl, ks in byf.items():
        toks = [t for k in ks for t in ref_docs[k].split()]
        rng.shuffle(toks); p = 0
        for k in ks:
            L = len(ref_docs[k].split()); out[k] = " ".join(toks[p:p + L]); p += L
    return out


# ------------------------------------------------------------------ per-program run
_CACHE = {}


def prepared(prog, full_gap=False):
    key = (prog, full_gap)
    if key not in _CACHE:
        funcs, att, st, al = attach(prog, full_gap)
        _CACHE[key] = (funcs, att, st, banner_set(att, al), al)
    return _CACHE[key]


def control_vocab():
    if "vocab" not in _CACHE:
        v = set()
        for p in UN:
            _, _, _, _, al = prepared(p)
            for _, q in al:
                v.update(q.split())
        _CACHE["vocab"] = v
    return _CACHE["vocab"]


def names_of(funcs):
    return {short_name(f["name"]) for f in funcs if short_name(f["name"])}


def match_variant(prog, variant, full_gap=False, dedup=False, entrap=False):
    rf, ra, _, rban, _ = prepared(REF, full_gap)
    pf, pa, _, pban, _ = prepared(prog, full_gap)
    names = names_of(rf) | names_of(pf)
    extra = []
    if entrap:
        for q in SA:
            qf, qa, _, qban, _ = prepared(q)
            names |= names_of(qf); extra.append((q, qf, qa, qban))
    masker = make_masker(names, control_vocab())
    rdocs = build_docs(rf, ra, rban, masker, variant, names)
    pdocs = build_docs(pf, pa, pban, masker, variant, names)
    if dedup:
        seen, keep = set(), {}
        for r in sorted(pdocs):
            if pdocs[r][0] in seen: continue
            seen.add(pdocs[r][0]); keep[r] = pdocs[r]
        pdocs = keep
    ref_rows = sorted(rdocs); port_rows = sorted(pdocs)
    ref_src = [("linuxdoom", r) for r in ref_rows]
    ref_text = [rdocs[r][0] for r in ref_rows]
    for q, qf, qa, qban in extra:
        qd = build_docs(qf, qa, qban, masker, variant, names)
        for r in sorted(qd):
            ref_src.append((q, r)); ref_text.append(qd[r][0])
    port_text = [pdocs[r][0] for r in port_rows]
    vocab, idf = fit_idf([ref_text, port_text])
    A = vectorise(ref_text, vocab, idf); B = vectorise(port_text, vocab, idf)
    pairs, amb = rbh(A, B)
    res = dict(ref_docs=len(ref_rows), port_docs=len(port_rows), ambiguous=amb, ref_rows=ref_rows, port_rows=port_rows,
               ref_src=ref_src, pairs=pairs, rdocs=rdocs, pdocs=pdocs, rf=rf, pf=pf)
    if entrap:
        return res
    ref_file = {f["row"]: f["file"] for f in rf}
    lin_rows = ref_rows
    dec_scores, single = [], 0
    byf = Counter(ref_file[r] for r in lin_rows); single = sum(1 for v in byf.values() if v == 1)
    for k in range(K):
        dd = decoy_docs(lin_rows, ref_text[:len(lin_rows)], ref_file, SEED0 + k)
        D = vectorise(dd, vocab, idf)
        dp, _ = rbh(D, B)
        dec_scores.append([s for _, _, s in dp])
    real = [s for _, _, s in pairs]
    res.update(decoy_scores=dec_scores, single_doc_files=single,
               cutoff=qvalue_cutoff(real, dec_scores, FDR),
               sweep={str(fd): qvalue_cutoff(real, dec_scores, fd) for fd in SWEEP})
    return res


def emitted(res, cutoff):
    if cutoff is None:
        return []
    rf = {f["row"]: f for f in res["rf"]}; pf = {f["row"]: f for f in res["pf"]}
    out = []
    for i, j, s in res["pairs"]:
        if s < cutoff - 1e-12:
            continue
        src, rrow = res["ref_src"][i]
        prow = res["port_rows"][j]
        out.append((s, src, rrow, prow))

    def ratio(x):
        a = rf.get(x[2], {"loc": 1})["loc"] if x[1] == REF else 1
        b = pf[x[3]]["loc"]
        return min(a, b) / max(a, b, 1)
    out.sort(key=lambda x: (-x[0], -ratio(x), x[3]))
    return out


def write_pairs(prog, variant, res, em):
    OUT.mkdir(parents=True, exist_ok=True)
    rf = {f["row"]: f for f in res["rf"]}; pf = {f["row"]: f for f in res["pf"]}
    with open(OUT / f"pairs_{prog}_{variant}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["rank", "cosine", "ref_program", "ref_row", "ref_fid", "ref_name", "ref_loc", "ref_leak",
                    "port_row", "port_fid", "port_name", "port_loc", "port_file"])
        for k, (s, src, rrow, prow) in enumerate(em, 1):
            r = rf.get(rrow) if src == REF else None
            p = pf[prow]
            w.writerow([k, f"{s:.6f}", src, rrow, r["fid"] if r else "", r["name"] if r else "", r["loc"] if r else "",
                        res["rdocs"][rrow][1] if src == REF else "", prow, p["fid"], p["name"], p["loc"], p["file"]])


def save_docs(prog, variant, res):
    d = WORK / "docs"; d.mkdir(parents=True, exist_ok=True)
    json.dump({"ref": {str(k): v for k, v in res["rdocs"].items()}, "port": {str(k): v for k, v in res["pdocs"].items()}},
              open(d / f"{prog}_{variant}.json", "w"))


def run_program(prog):
    summary = {"program": prog, "class": CLASS[prog]}
    funcs, att, st, ban, _ = prepared(prog)
    summary.update(functions=len(funcs), eligible=sum(f["loc"] >= MIN_LOC for f in funcs),
                   functions_with_lines=len(att), banners=len(ban), **{f"stat_{k}": v for k, v in st.items()})
    variants = ["primary", "unmasked", "strict", "codekept", "fullgap"] + (["dedup"] if prog in DEDUP else [])
    for v in variants:
        res = match_variant(prog, "primary" if v in ("fullgap", "dedup") else v, full_gap=(v == "fullgap"), dedup=(v == "dedup"))
        em = emitted(res, res["cutoff"])
        write_pairs(prog, v, res, em)
        if v == "primary":
            save_docs(prog, v, res)
            summary["leak_ref_docs"] = dict(Counter(x[1] for x in res["rdocs"].values()))
        summary[v] = dict(ref_docs=res["ref_docs"], port_docs=res["port_docs"], ambiguous=res["ambiguous"],
                          rbh=len(res["pairs"]), cutoff=res["cutoff"], emitted=len(em), sweep=res["sweep"],
                          single_doc_files=res["single_doc_files"],
                          decoy_emitted_mean=float(np.mean([sum(1 for s in d if res["cutoff"] is not None and s >= res["cutoff"]) for d in res["decoy_scores"]])))
        if v == "primary" and prog not in SA:
            ent = match_variant(prog, "primary", entrap=True)
            eem = emitted(ent, res["cutoff"])
            write_pairs(prog, "entrapment", ent, eem)
            summary["entrapment"] = dict(emitted=len(eem), quake_ref=sum(1 for x in eem if x[1] in SA))
    json.dump(summary, open(OUT / f"summary_{prog}.json", "w"), indent=1, default=str)
    print(prog, "done", {k: summary[k]["emitted"] for k in variants}, flush=True)
    return summary


def smoke():
    prog = "chocolate-doom"
    funcs, att, st, ban, _ = prepared(prog)
    names = names_of(funcs) | names_of(prepared(REF)[0])
    masker = make_masker(names, control_vocab())
    elig = [f for f in funcs if f["loc"] >= MIN_LOC]
    out = {"program": prog, "functions": len(funcs), "eligible": len(elig), "functions_with_lines": len(att),
           "banners": len(ban), **{f"stat_{k}": v for k, v in st.items()}}
    lines = [(c, code) for items in att.values() for c, code, _ in items]
    out["line_classes"] = dict(Counter("code" if code else ("name" if mentions_name(c, names) else "prose") for c, code in lines))
    for v in ("primary", "unmasked", "codekept"):
        d = build_docs(funcs, att, ban, masker, v, names)
        out[f"observable_docs_{v}"] = len(d)
        out[f"unobservable_share_{v}"] = round(1 - len(d) / max(len(elig), 1), 4)
    rf, ra, _, rban, _ = prepared(REF)
    d = build_docs(rf, ra, rban, masker, "primary", names)
    out["linuxdoom_eligible"] = sum(f["loc"] >= MIN_LOC for f in rf); out["linuxdoom_observable_docs"] = len(d)
    out["linuxdoom_doc_leak"] = dict(Counter(x[1] for x in d.values()))
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(OUT / "smoke_chocolate-doom.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "smoke":
        smoke()
    else:
        progs = sys.argv[2:] or [p for p in PROGRAMS]
        for p in progs:
            run_program(p)
