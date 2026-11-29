"""E20 pass-2 library (our code): Tier-2 shadow-field rewriting, relaxed signature normalisation, rewritten-but-equivalent control, token-identity of function text.
Everything here is mechanical and sees only (X, donor function Y) texts and headers; it never sees a proposing channel, a decoy status or any outcome.

Tier 2 (Amendment 1 v2, item 1): a donor body (with its verbatim helpers) that reads or writes a struct FIELD absent from every host struct is rewritten so that each such access goes to a per-object
shadow record, keyed by the object address, zero-initialised, one store per swapped body (the store id is the alternate's id; host callees never see it), cleared when the host object is freed
(Z_Free range hook) and at level load (Z_FreeTags that covers PU_LEVEL). Missing struct TYPES that the body or a shadow field needs are bound as opaque zero-filled records sized from the donor's own
header (size from a probe compile of the donor header); missing scalar/enum typedefs are copied verbatim. Missing pointer fields read NULL (zero fill). Tier 2 = at least one shadow field.
"""
import re, subprocess, tempfile
from pathlib import Path
import e20lib as L
TXT = lambda src, n: src[n.start_byte:n.end_byte].decode("latin-1")
LIBC_TYPES = set("size_t ssize_t ptrdiff_t uint8_t uint16_t uint32_t uint64_t int8_t int16_t int32_t int64_t intptr_t uintptr_t FILE va_list wchar_t time_t off_t byte boolean".split())
# ----- struct field and typedef index of a source tree (headers + the 16 simulation files)
class Index:
    def __init__(self, roots, files=None):
        self.fields = {}      # field name -> list of declaration texts (one declarator each)
        self.typedefs = {}    # typedef name -> dict(kind, text, tag)
        self.struct_tags = set(); self.tag_path = {}
        paths = []
        for r in roots:
            r = Path(r); paths += sorted(r.glob("*.h"))
            if files: paths += [r / f"{s}.c" for s in files if (r / f"{s}.c").exists()]
        self.paths = paths
        for p in paths: self._scan(p)
    def _scan(self, p):
        src = p.read_bytes(); t = L.P.parse(src)
        def walk(n):
            if n.type == "field_declaration":
                decls = [c for c in n.children if c.type not in (";", ",", "bitfield_clause") and n.children.index(c) > 0 and c.type in ("field_identifier", "pointer_declarator", "array_declarator", "function_declarator", "parenthesized_declarator")]
                if decls:
                    spec = TXT(src, n)[:decls[0].start_byte - n.start_byte]
                    for d in decls:
                        nm = self._fname(src, d)
                        if nm: self.fields.setdefault(nm, []).append(re.sub(r"\s+", " ", spec + " " + TXT(src, d)).strip() + ";")
            if n.type == "type_definition":
                names = [TXT(src, c) for c in n.children if c.type == "type_identifier"]
                ty = n.child_by_field_name("type"); kind = "scalar"; tag = None
                if ty is not None and ty.type == "struct_specifier":
                    kind = "struct"; tg = ty.child_by_field_name("name"); tag = TXT(src, tg) if tg is not None else None
                elif ty is not None and ty.type == "union_specifier": kind = "struct"
                elif ty is not None and ty.type == "enum_specifier": kind = "enum"
                for nm in names: self.typedefs.setdefault(nm, dict(kind=kind, text=TXT(src, n), tag=tag, path=str(p)))
            if n.type == "struct_specifier":
                tg = n.child_by_field_name("name")
                if tg is not None and n.child_by_field_name("body") is not None: self.struct_tags.add(TXT(src, tg)); self.tag_path.setdefault(TXT(src, tg), str(p))
            for c in n.children: walk(c)
        walk(t.root_node)
        txt = src.decode("latin-1")   # error-recovery fallbacks: macro-wrapped struct typedefs ("}) name;") and function-pointer typedefs
        for m in re.finditer(r"^\}\)?\s*(?:PACKEDATTR\s*)?(\w+)\s*;", txt, re.M): self.typedefs.setdefault(m.group(1), dict(kind="struct", text=m.group(0), tag=None, path=str(p)))
        for m in re.finditer(r"typedef[^;(){}]*\(\s*\*\s*(\w+)\s*\)\s*\([^;]*\)\s*;", txt): self.typedefs.setdefault(m.group(1), dict(kind="scalar", text=m.group(0), tag=None, path=str(p)))
    @staticmethod
    def _fname(src, d):
        while d is not None:
            if d.type == "field_identifier": return TXT(src, d)
            d = d.child_by_field_name("declarator") if d.type != "parenthesized_declarator" else (d.children[1] if len(d.children) > 1 else None)
        return None
def declared_fields(text):
    """names of the struct fields declared in a piece of C text (verbatim-copied donor types)"""
    b = text.encode("latin-1"); t = L.P.parse(b); out = set()
    def walk(n):
        if n.type == "field_declaration":
            for c in n.children:
                if c.type in ("field_identifier", "pointer_declarator", "array_declarator", "function_declarator", "parenthesized_declarator"):
                    nm = Index._fname(b, c)
                    if nm: out.add(nm)
        for c in n.children: walk(c)
    walk(t.root_node); return out
# ----- usage in a body
def field_uses(src_text):
    b = src_text.encode("latin-1"); t = L.P.parse(b); out = set()
    def walk(n):
        if n.type == "field_expression":
            f = n.child_by_field_name("field")
            if f is not None: out.add(TXT(b, f))
        for c in n.children: walk(c)
    walk(t.root_node); return out
def type_uses(src_text):
    b = src_text.encode("latin-1"); t = L.P.parse(b); out = set()
    def walk(n):
        if n.type == "type_identifier": out.add(TXT(b, n))
        for c in n.children: walk(c)
    walk(t.root_node); return out
def rewrite_shadow(src_text, shadow, tag, alt_id):
    """rewrite every access to a shadow field name into the zero-initialised per-object record (keyed by the object address; `.` accesses take the address of the object expression)"""
    b = src_text.encode("latin-1"); t = L.P.parse(b)
    def rw(n):
        if n.type == "field_expression":
            f = n.child_by_field_name("field"); arg = n.child_by_field_name("argument")
            if f is not None and TXT(b, f) in shadow and arg is not None:
                op = next((TXT(b, c) for c in n.children if c.type in ("->", ".")), "->"); a = rw(arg)
                addr = f"(void *)({a})" if op == "->" else f"(void *)&({a})"
                return f"(((struct {tag} *)e20_sh_get({alt_id}, {addr}, sizeof(struct {tag})))->{TXT(b, f)})"
        if not n.children: return TXT(b, n)
        out = []; pos = n.start_byte
        for c in n.children: out.append(b[pos:c.start_byte].decode("latin-1")); out.append(rw(c)); pos = c.end_byte
        out.append(b[pos:n.end_byte].decode("latin-1")); return "".join(out)
    return rw(t.root_node)
_SIZE = {}
def probe_size(donor_build, donor_src, headers, typename):
    """sizeof(typename) under the donor's own headers (probe compile, nothing is run; x86-64 like the host)"""
    key = (str(donor_src), typename)
    if key in _SIZE: return _SIZE[key]
    inc = "".join(f'#include "{h}"\n' for h in headers)
    code = f'{inc}\nconst unsigned long e20_probe_size = sizeof({typename});\n'
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "p.c").write_text(code)
        flags = ["-I" + str(donor_src)] + (["-I" + str(donor_build)] if donor_build else [])
        p = subprocess.run(["gcc", "-S", "-w", "-o", "-", str(Path(d) / "p.c")] + flags, capture_output=True, text=True)
    m = re.search(r"e20_probe_size:\s*\n(?:\s*\.[a-z]+[^\n]*\n)*?\s*\.quad\s+(\d+)", p.stdout) if p.returncode == 0 else None
    _SIZE[key] = int(m.group(1)) if m else None
    return _SIZE[key]
# ----- relaxed signature normalisation (typedef and const only; no struct pointer casts)
def alias_table(index_list):
    """typedef name -> underlying base text for simple (scalar / enum / struct-tag) typedefs; function-pointer typedefs map to 'fnptr'"""
    tab = {}
    for idx in index_list:
        for nm, d in idx.typedefs.items():
            if nm in tab: continue
            t = re.sub(r"\s+", " ", d["text"]); body = re.sub(r"^typedef\s+", "", t).rstrip("; ")
            if d["kind"] == "enum": tab[nm] = "int"
            elif d["kind"] == "struct": tab[nm] = "struct " + d["tag"] if d["tag"] else "struct " + nm
            elif "(*" in body: tab[nm] = "fnptr"
            else:
                base = re.sub(r"\s*\b" + re.escape(nm) + r"\b\s*;?$", "", body).strip()
                tab[nm] = base
    return tab
def relaxed_type(t, tab):
    t = re.sub(r"\bconst\b", "", t); t = re.sub(r"\s+", " ", t).strip()
    for _ in range(6):
        ids = re.findall(r"[A-Za-z_]\w*", t); ch = False
        for i in ids:
            if i in tab and tab[i] != i:
                t = re.sub(r"\b" + re.escape(i) + r"\b", tab[i], t, count=1); ch = True; break
        if not ch: break
    t = t.replace("unsigned int", "unsigned").replace("signed int", "int").replace("unsigned", "unsigned").replace("long int", "long")
    t = re.sub(r"\bsigned\b", "int", t) if t == "signed" else t
    return re.sub(r"\s+", " ", t).strip()
def sig_relaxed(f, tab):
    return (relaxed_type(f["ret"], tab), tuple(relaxed_type(p[0], tab) for p in f["params"]), f["variadic"])
# ----- token identity (function text, comments dropped)
def tokens(text):
    b = text.encode("latin-1"); t = L.P.parse(b); out = []
    def walk(n):
        if n.type == "comment": return
        if not n.children: out.append(TXT(b, n)); return
        for c in n.children: walk(c)
    walk(t.root_node); return out
# ----- rewritten-but-equivalent control: comment, whitespace and renamed-locals edits of the host body (Tier-1 path)
def rewrite_equivalent(text):
    """returns the function text with (1) comments inserted before every statement of the outer compound statement and at the head, (2) every newline widened (blank line plus tab; preprocessor lines untouched),
    (3) every local variable and parameter renamed to e20L_<name>; no other change"""
    b = text.encode("latin-1"); t = L.P.parse(b); root = t.root_node.children[0]
    body = root.child_by_field_name("body"); names = set()
    def decl_names(d):
        while d is not None:
            if d.type == "identifier": names.add(TXT(b, d)); return
            d = d.child_by_field_name("declarator") if d.type != "parenthesized_declarator" else (d.children[1] if len(d.children) > 1 else None)
    def collect(n):
        if n.type in ("declaration", "parameter_declaration"):
            for c in n.children:
                if c.type in ("identifier", "pointer_declarator", "array_declarator"): decl_names(c)
                elif c.type == "init_declarator": decl_names(c.child_by_field_name("declarator"))
        for c in n.children: collect(c)
    fd = root.child_by_field_name("declarator")
    def params(n):
        if n.type == "parameter_list":
            for pd in [c for c in n.children if c.type == "parameter_declaration"]:
                d = pd.child_by_field_name("declarator")
                if d is not None: decl_names(d)
            return
        for c in n.children: params(c)
    params(fd); collect(body)
    fname = TXT(b, [c for c in fd.children if c.type == "identifier"][0]) if any(c.type == "identifier" for c in fd.children) else None
    names.discard(fname)
    edits = []
    def ren(n):
        if n.type == "identifier" and TXT(b, n) in names: edits.append((n.start_byte, n.end_byte, ("e20L_" + TXT(b, n)).encode()))
        for c in n.children: ren(c)
    ren(root)
    for c in body.children:
        if c.type not in ("{", "}", "comment") and c.type != "preproc_if": edits.append((c.start_byte, c.start_byte, b"/* e20 rewritten control */ "))
    edits.append((body.start_byte, body.start_byte, b"/* e20 rewritten control: head */ "))
    out = bytearray(); pos = 0
    for s, e, r in sorted(edits, key=lambda x: (x[0], x[1])):
        out += b[pos:s] + r; pos = e
    out += b[pos:]; s = bytes(out).decode("latin-1")
    lines = s.split("\n"); res = []
    for i, ln in enumerate(lines):
        res.append(ln); 
        if ln.strip() and not ln.lstrip().startswith("#") and i + 1 < len(lines) and not lines[i + 1].lstrip().startswith("#") and not ln.rstrip().endswith("\\"): res.append("\t")
    return "\n".join(res), sorted(names)
