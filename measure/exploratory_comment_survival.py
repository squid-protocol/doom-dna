"""Exploratory: how well do linuxdoom's comments survive in ports? (not registered)

Unit = comment paragraph (a comment block split at blank comment lines).
For each linuxdoom paragraph, find its best match in a program's paragraphs by
TF-IDF word cosine (vocabulary and IDF fitted on the pair), plus exact match
after normalisation and word containment (share of the original's words present
in the best match). Licence/boilerplate paragraphs are dropped.

usage: python3 -I comment_match.py REPOS_DIR OUT_DIR
"""
import csv, json, math, os, re, sys
from collections import Counter
import numpy as np
from scipy import sparse

REPOS, OUT = sys.argv[1], sys.argv[2]
REF = "linuxdoom"
REF_SUB = "linuxdoom-1.10"
CONTROLS_UNRELATED = {"nginx", "lua", "curl", "leveldb", "libuv", "bubbletea", "c-raycasting", "c-raycasting2",
                      "carddemo-cobol-ctrl", "macroquad"}
CONTROLS_SAME_AUTHORS = {"quake", "quake2", "doom3-bfg", "goom3d"}
FROM_SCRATCH = {"helion", "room4doom", "rust-doom", "fsharp-doom", "fps-cob", "doome", "DOOM-style-Game"}

CLIKE = {"c", "h", "cc", "cpp", "cxx", "hpp", "hh", "hxx", "java", "kt", "kts", "cs", "go", "dart", "rs", "js",
         "ts", "jsx", "tsx", "swift", "css", "scss", "m", "mm", "zig", "v", "scala", "C", "H"}
HASH = {"py", "cr", "rb", "sh", "nim"}
SEMI = {"scm", "ss", "sls", "sld", "rkt", "lisp", "el", "asm", "s", "S", "inc"}
DASH = {"lua", "hs", "sql", "adb", "ads"}
FORTRAN = {"f", "f77", "f90", "for", "F", "F90"}
COBOL = {"cbl", "cob", "cpy", "CBL", "COB"}
FSHARP = {"fs", "fsi", "fsx", "ml", "mli"}
MAX_BYTES = 2_000_000
SKIP_DIRS = {".git", "node_modules", "third_party", "thirdparty", "vendor", "external", "extern", "deps"}

BOILER = re.compile(r"licen[cs]e|copyright|warranty|general public|free software|\$id|\$log|emacs style|"
                    r"all rights reserved|merchantability|spdx|redistribut", re.I)
WORD = re.compile(r"[a-z0-9]+")


def paragraphs_from_lines(lines):
    out, cur = [], []
    for ln in lines:
        s = ln.strip().strip("*/=-#;!<>|~+").strip()
        if not s:
            if cur:
                out.append(" ".join(cur)); cur = []
        else:
            cur.append(s)
    if cur:
        out.append(" ".join(cur))
    return out


def extract_clike(text, line_marker="//", block=("/*", "*/")):
    paras, run = [], []
    i, n = 0, len(text)
    out_lines = []
    # simple scanner that skips string literals
    while i < n:
        c = text[i]
        if c in "\"'" :
            q = c; i += 1
            while i < n and text[i] != q and text[i] != "\n":
                i += 2 if text[i] == "\\" else 1
            i += 1
            continue
        if block and text.startswith(block[0], i):
            j = text.find(block[1], i + len(block[0]))
            j = n if j < 0 else j
            if run:
                paras += paragraphs_from_lines(run); run = []
            paras += paragraphs_from_lines(text[i + len(block[0]):j].split("\n"))
            i = j + len(block[1])
            continue
        if text.startswith(line_marker, i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            run.append(text[i + len(line_marker):j])
            i = j + 1
            # a run continues only if the next non-space thing is another line comment
            k = i
            while k < n and text[k] in " \t":
                k += 1
            if not text.startswith(line_marker, k):
                paras += paragraphs_from_lines(run); run = []
            continue
        i += 1
    if run:
        paras += paragraphs_from_lines(run)
    return paras


def extract_line_prefix(text, marker):
    paras, run = [], []
    for ln in text.split("\n"):
        idx = ln.find(marker)
        if idx >= 0 and ln[:idx].strip() == "":
            run.append(ln[idx + len(marker):])
        elif idx >= 0:
            if run:
                paras += paragraphs_from_lines(run); run = []
            paras += paragraphs_from_lines([ln[idx + len(marker):]])
        else:
            if run:
                paras += paragraphs_from_lines(run); run = []
    if run:
        paras += paragraphs_from_lines(run)
    return paras


def extract_fortran(text):
    lines = []
    paras = []
    for ln in text.split("\n"):
        if ln[:1] in ("c", "C", "*", "!"):
            lines.append(ln[1:])
        elif "!" in ln:
            paras += paragraphs_from_lines([ln.split("!", 1)[1]])
        else:
            if lines:
                paras += paragraphs_from_lines(lines); lines = []
    if lines:
        paras += paragraphs_from_lines(lines)
    return paras


def extract_cobol(text):
    lines = [ln[7:] for ln in text.split("\n") if len(ln) > 6 and ln[6] in "*/"]
    return paragraphs_from_lines(lines)


def extract(path):
    ext = path.rsplit(".", 1)[-1] if "." in os.path.basename(path) else ""
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return None
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None
    if ext in CLIKE:
        return extract_clike(text)
    if ext in FSHARP:
        return extract_clike(text, "//", ("(*", "*)"))
    if ext in HASH:
        return extract_line_prefix(text, "#")
    if ext in SEMI:
        return extract_line_prefix(text, ";")
    if ext in DASH:
        return extract_line_prefix(text, "--")
    if ext in FORTRAN:
        return extract_fortran(text)
    if ext in COBOL:
        return extract_cobol(text)
    return None


def norm(p):
    return " ".join(WORD.findall(p.lower()))


def collect(root):
    rows = []  # (file, raw, normalised)
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in fns:
            path = os.path.join(dp, fn)
            paras = extract(path)
            if not paras:
                continue
            rel = os.path.relpath(path, root)
            for p in paras:
                if BOILER.search(p):
                    continue
                q = norm(p)
                if len(q.split()) < 4:
                    continue
                rows.append((rel, p, q))
    return rows


def tfidf(docs_a, docs_b):
    vocab = {}
    def toks(d):
        return d.split()
    for d in docs_a + docs_b:
        for t in toks(d):
            vocab.setdefault(t, len(vocab))
    ndocs = len(docs_a) + len(docs_b)
    df = np.zeros(len(vocab))
    mats = []
    for docs in (docs_a, docs_b):
        rows, cols, vals = [], [], []
        for r, d in enumerate(docs):
            c = Counter(toks(d))
            for t, k in c.items():
                rows.append(r); cols.append(vocab[t]); vals.append(1 + math.log(k))
        m = sparse.csr_matrix((vals, (rows, cols)), shape=(len(docs), len(vocab)))
        mats.append(m)
        df += np.asarray((m > 0).sum(axis=0)).ravel()
    idf = np.log((1 + ndocs) / (1 + df)) + 1
    out = []
    for m in mats:
        m = m.multiply(idf).tocsr()
        nrm = np.sqrt(np.asarray(m.multiply(m).sum(axis=1)).ravel()); nrm[nrm == 0] = 1
        out.append(sparse.diags(1 / nrm) @ m)
    return out


def ref_function_names(root):
    names = set()
    pat = re.compile(r"^(?:[A-Za-z_][\w\s\*]*?\s\**)?([A-Za-z_]\w*)\s*\(", re.M)
    for dp, _, fns in os.walk(root):
        for fn in fns:
            if fn.endswith(".c"):
                txt = open(os.path.join(dp, fn), encoding="latin-1").read()
                for m in pat.finditer(txt):
                    nm = m.group(1)
                    if nm not in {"if", "while", "for", "switch", "return", "sizeof"} and ("_" in nm or any(ch.isupper() for ch in nm[1:])):
                        names.add(nm)
    return names


def main():
    os.makedirs(OUT, exist_ok=True)
    ref_root = os.path.join(REPOS, REF, REF_SUB)
    ref = collect(ref_root)
    # drop banners repeated across >= 3 reference files
    files_per = {}
    for f, _, q in ref:
        files_per.setdefault(q, set()).add(f)
    seen, ref_u = set(), []
    for f, p, q in ref:
        if len(files_per[q]) >= 3 or q in seen:
            continue
        seen.add(q); ref_u.append((f, p, q))
    names = ref_function_names(ref_root)
    mentions = np.array([any(n in p for n in names) for _, p, _ in ref_u])
    words = np.array([len(q.split()) for _, _, q in ref_u])
    json.dump({"ref_paragraphs": len(ref_u), "ref_mention_function_name": int(mentions.sum()),
               "ref_function_names": len(names)}, open(os.path.join(OUT, "ref_meta.json"), "w"), indent=1)
    with open(os.path.join(OUT, "ref_paragraphs.tsv"), "w") as fh:
        for i, (f, p, q) in enumerate(ref_u):
            fh.write(f"{i}\t{f}\t{int(mentions[i])}\t{q}\n")
    ref_q = [q for _, _, q in ref_u]
    ref_set = set(ref_q)

    summary = []
    progs = sorted(d for d in os.listdir(REPOS) if os.path.isdir(os.path.join(REPOS, d)) and d != REF)
    for prog in progs:
        rows = collect(os.path.join(REPOS, prog))
        kind = ("unrelated" if prog in CONTROLS_UNRELATED else "same_authors" if prog in CONTROLS_SAME_AUTHORS
                else "from_scratch" if prog in FROM_SCRATCH else "port")
        rec = {"program": prog, "kind": kind, "paragraphs": len(rows)}
        if not rows:
            summary.append(rec); print(prog, "no comments", flush=True); continue
        pq = list(dict.fromkeys(q for _, _, q in rows))
        A, B = tfidf(ref_q, pq)
        best = np.zeros(len(ref_q)); arg = np.zeros(len(ref_q), dtype=int)
        BT = B.T.tocsc()
        for s in range(0, len(ref_q), 256):
            S = (A[s:s + 256] @ BT).toarray()
            arg[s:s + 256] = S.argmax(axis=1); best[s:s + 256] = S.max(axis=1)
        pset = set(pq)
        exact = np.array([q in pset for q in ref_q])
        contain = np.array([len(set(ref_q[i].split()) & set(pq[arg[i]].split())) / len(set(ref_q[i].split()))
                            for i in range(len(ref_q))])
        n = len(ref_q)
        rec.update({
            "unique_paragraphs": len(pq),
            "exact": round(exact.mean(), 4),
            "cos_ge_0.9": round((best >= 0.9).mean(), 4),
            "cos_ge_0.7": round((best >= 0.7).mean(), 4),
            "cos_ge_0.5": round((best >= 0.5).mean(), 4),
            "median_best_cos": round(float(np.median(best)), 3),
            "contain_ge_0.8": round((contain >= 0.8).mean(), 4),
            "exact_long_ge10w": round(exact[words >= 10].mean(), 4),
            "cos_ge_0.9_no_name_mention": round((best[~mentions] >= 0.9).mean(), 4),
        })
        summary.append(rec)
        np.savez_compressed(os.path.join(OUT, f"{prog}.npz"), best=best, arg=arg, exact=exact, contain=contain)
        with open(os.path.join(OUT, f"{prog}_examples.tsv"), "w") as fh:
            order = np.argsort(-best)
            picks = list(order[:5]) + list(order[n // 2:n // 2 + 3]) + list(order[-2:])
            for i in picks:
                fh.write(f"{best[i]:.3f}\t{ref_q[i][:200]}\t{pq[arg[i]][:200]}\n")
        print(prog, kind, {k: rec[k] for k in ("paragraphs", "exact", "cos_ge_0.9", "cos_ge_0.5")}, flush=True)
    keys = sorted({k for r in summary for k in r}, key=lambda k: (k not in ("program", "kind"), k))
    with open(os.path.join(OUT, "summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(summary)


if __name__ == "__main__":
    main()
