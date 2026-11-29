"""E19 M8 names-free: the identifier normalisation applied to a source tree before it is re-scanned (plan results/e19/RUN_PLAN_REWIRED_NAMESFREE.md; clarification dated 2026-11-28 in COMMANDS.md).
Rule (fixed before any real run), applied file by file, LINE-PRESERVING (the number of newlines of every file is unchanged, so scan start lines stay aligned):
  1. every identifier-kind token (identifier, field_/type_/property_/namespace_/statement_identifier, label_name, package_identifier) that is not on the language's keep list (e19_blind.KEEP: built-in types
     and a short library list, the M6 blinding's precedent; for C-family also the C keywords inside macro bodies; for Python the builtins) is renamed to a positional token v1, v2, ... by first appearance IN THE FILE
     (alpha-renaming: the same name keeps one token, so equality of names survives, the spelling does not);
  2. comments are replaced by their newlines only; string literals are emptied to "" (their newlines kept);
  3. C-family macro bodies (tree-sitter does not parse `preproc_arg`) get the same renaming by word, with the same table;
  4. languages without a parser here (shell, yaml, html, makefile, m4, perl ...) are left untouched and their function rows are counted and reported.
Extensions: .c .h -> c; .cc .cpp .cxx .hpp .hh -> cpp; .m -> objc; .py -> python; .go -> go; .java -> java; .cs -> c_sharp.
Run under the selfscan venv (tree_sitter_language_pack). Library: normalise_source(bytes, lang) -> (bytes, dict(orig name -> token)); normalise_tree(root, audit_path)."""
import re, sys, json, builtins
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e19_blind as B
from tree_sitter_language_pack import get_parser
EXT = {".c": "c", ".h": "c", ".cc": "cpp", ".cpp": "cpp", ".cxx": "cpp", ".hpp": "cpp", ".hh": "cpp", ".m": "objc", ".py": "python", ".go": "go", ".java": "java", ".cs": "c_sharp"}
C_KW = set("auto break case char const continue default do double else enum extern float for goto if inline int long register restrict return short signed sizeof static struct switch typedef union unsigned void volatile while "
           "defined true false _Bool _Complex _Alignas _Alignof _Atomic _Noreturn _Static_assert _Thread_local class namespace template typename public private protected virtual new delete this operator "
           "bool wchar_t nullptr using try catch throw const_cast static_cast dynamic_cast reinterpret_cast id self nil YES NO BOOL SEL Class @interface @implementation".split())
KEEP = {k: set(v) for k, v in B.KEEP.items()}; KEEP["cpp"] = KEEP["c"] | {"std", "string", "vector", "cout", "cin", "endl"}; KEEP["objc"] = set(KEEP["c"]); KEEP["python"] = set(dir(builtins)) | {"self", "cls", "__init__", "__name__", "__main__"}
IDENT = set(B.IDENT)
COMMENT = {"comment", "line_comment", "block_comment"}
STRING = {"string_literal", "interpreted_string_literal", "raw_string_literal", "string", "verbatim_string_literal", "interpolated_string_expression", "concatenated_string", "raw_string"}
WORD = re.compile(rb"[A-Za-z_][A-Za-z0-9_]*")
_PARSERS = {}
def parser(lang):
    if lang not in _PARSERS: _PARSERS[lang] = get_parser(lang)
    return _PARSERS[lang]

def normalise_source(src: bytes, lang: str):
    names = {}; edits = []; keep = KEEP[lang]; cfam = lang in ("c", "cpp", "objc")
    def token(text):
        if text not in names: names[text] = "v%d" % (len(names) + 1)
        return names[text]
    def walk(node):
        t = node.type
        if t in COMMENT: edits.append((node.start_byte, node.end_byte, b"\n" * src[node.start_byte:node.end_byte].count(b"\n"))); return
        if t in STRING:
            edits.append((node.start_byte, node.end_byte, b'""' + b"\n" * src[node.start_byte:node.end_byte].count(b"\n"))); return
        if cfam and t == "preproc_arg":
            raw = src[node.start_byte:node.end_byte]
            def sub(m):
                w = m.group(0).decode(errors="replace")
                if w in keep or w in C_KW or w.startswith("__"): return m.group(0)
                return token(w).encode()
            edits.append((node.start_byte, node.end_byte, WORD.sub(sub, raw))); return
        if t in IDENT and node.child_count == 0:
            text = src[node.start_byte:node.end_byte].decode(errors="replace")
            if text in keep or text.startswith("__"): return
            edits.append((node.start_byte, node.end_byte, token(text).encode())); return
        for c in node.children: walk(c)
    tree = parser(lang).parse(src); walk(tree.root_node); out = bytearray(src)
    for s, e, r in sorted(edits, key=lambda x: -x[0]): out[s:e] = r
    return bytes(out), names

def audit_leak(out: bytes, names: dict):
    """distinct original names that still occur as whole words in the normalised file (should be none, apart from names that equal a kept word or coincide with a token)"""
    words = set(w.decode(errors="replace") for w in WORD.findall(out)); return sorted(n for n in names if n in words and not re.fullmatch(r"v\d+", n))

def normalise_tree(root, audit_path=None):
    root = Path(root); stats = dict(files=0, by_lang={}, skipped_ext={}, newline_mismatch=[], leaks=0, leak_examples=[], parse_errors=0)
    for p in sorted(root.rglob("*")):
        if not p.is_file() or ".git" in p.relative_to(root).parts: continue
        lang = EXT.get(p.suffix)
        if lang is None: stats["skipped_ext"][p.suffix] = stats["skipped_ext"].get(p.suffix, 0) + 1; continue
        src = p.read_bytes(); out, names = normalise_source(src, lang)
        if out.count(b"\n") != src.count(b"\n"): stats["newline_mismatch"].append(str(p.relative_to(root)))
        lk = audit_leak(out, names); stats["leaks"] += len(lk)
        if lk and len(stats["leak_examples"]) < 20: stats["leak_examples"].append([str(p.relative_to(root)), len(lk)])
        p.write_bytes(out); stats["files"] += 1; stats["by_lang"][lang] = stats["by_lang"].get(lang, 0) + 1
    if audit_path: json.dump(stats, open(audit_path, "w"), indent=1)
    return stats
