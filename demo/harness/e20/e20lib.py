"""E20 harness library (our code): C function parsing with tree-sitter, shared by the draw, the build and the runner."""
import re
from pathlib import Path
import tree_sitter_language_pack as tsp
W = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study"); E20 = Path("/srv/storage_16tb/projects/doom-e7-work/e20")
HOST_SRC = W / "build/choc-mut-base/src/src/doom"; DONOR_SRC = W / "build/prboom-plus/src/prboom2/src"
FILES = "p_enemy p_map p_maputl p_sight p_mobj p_user p_pspr p_inter p_doors p_floor p_ceilng p_spec p_switch p_plats p_lights p_telept".split()
SEED = 20260428
P = tsp.get_parser("c")
def _txt(src, n): return src[n.start_byte:n.end_byte].decode("latin-1")
def _norm(s): return re.sub(r"\s+", " ", s).strip()
def _decl_parts(src, d):
    """descend a declarator: returns (name, stars, function_declarator or None, array_suffix)"""
    stars = 0; fd = None; arr = ""
    while d is not None:
        if d.type == "pointer_declarator": stars += 1; d = d.child_by_field_name("declarator")
        elif d.type == "function_declarator":
            fd = fd or d; d = d.child_by_field_name("declarator")
        elif d.type in ("array_declarator",): arr += "[]"; d = d.child_by_field_name("declarator")
        elif d.type == "parenthesized_declarator": d = d.children[1] if len(d.children) > 1 else None
        elif d.type == "identifier": return _txt(src, d), stars, fd, arr
        else: return None, stars, fd, arr
    return None, stars, fd, arr
def _type_of(src, n):
    """type text of a function_definition / parameter_declaration without storage class words"""
    parts = []
    for c in n.children:
        if c.type in ("storage_class_specifier", "attribute_specifier", "ms_declspec_modifier"): continue
        if c.type == "type_qualifier" or c.type.endswith("type") or c.type in ("type_identifier", "primitive_type", "sized_type_specifier", "struct_specifier", "enum_specifier", "union_specifier"):
            if c.start_byte < (n.child_by_field_name("declarator").start_byte if n.child_by_field_name("declarator") else 10**9): parts.append(_txt(src, c))
    return _norm(" ".join(parts))
def calls(src, n, out=None):
    out = set() if out is None else out
    if n.type == "call_expression":
        f = n.child_by_field_name("function")
        if f is not None and f.type == "identifier": out.add(_txt(src, f))
    for c in n.children: calls(src, c, out)
    return out
def idents(src, n, out=None):
    out = set() if out is None else out
    if n.type == "identifier": out.add(_txt(src, n))
    for c in n.children: idents(src, c, out)
    return out
def parse_functions(path):
    """function definitions of one file: name, byte span, signature, static flag, callee names, body span"""
    src = Path(path).read_bytes(); t = P.parse(src); out = []
    def top(node):
        for c in node.children:
            if c.type in ("preproc_if", "preproc_ifdef", "preproc_else", "preproc_elif", "preproc_elifdef"): yield from top(c)
            else: yield c
    for n in top(t.root_node):
        if n.type != "function_definition": continue
        d = n.child_by_field_name("declarator"); name, stars, fd, _ = _decl_parts(src, d)
        if not name or fd is None: continue
        spec = [_txt(src, c) for c in n.children if c.type == "storage_class_specifier"] + (["inline"] if re.search(rb"\binline\b", src[n.start_byte:fd.start_byte]) else [])
        ret = (_type_of(src, n) + " " + "*" * stars).strip(); params = []
        pl = fd.child_by_field_name("parameters")
        if pl is not None:
            for pd in [c for c in pl.children if c.type == "parameter_declaration"]:
                pdd = pd.child_by_field_name("declarator"); pn, ps, pfd, parr = _decl_parts(src, pdd) if pdd is not None else (None, 0, None, "")
                pt = _norm(_type_of(src, pd) + " " + "*" * (ps + len(parr) // 2) + ("(*)()" if pfd is not None else ""))
                params.append((pt, pn))
            if len(params) == 1 and params[0][0] == "void" and params[0][1] is None: params = []
            variadic = any(c.type == "variadic_parameter" for c in pl.children)
        else: variadic = False
        body = n.child_by_field_name("body")
        out.append(dict(name=name, start=n.start_byte, end=n.end_byte, line=src.count(b"\n", 0, n.start_byte) + 1, static="static" in spec, inline="inline" in spec, ret=ret, params=params, variadic=variadic,
                        decl_start=d.start_byte, name_start=[c for c in fd.children if c.type == "identifier"][0].start_byte if any(c.type == "identifier" for c in fd.children) else None,
                        body_start=body.start_byte, body_end=body.end_byte, callees=sorted(calls(src, body)), idents=sorted(idents(src, body)), size=body.end_byte - body.start_byte,
                        text=src[n.start_byte:n.end_byte].decode("latin-1")))
    return out
def sig_key(f): return (re.sub(r"\bdboolean\b", "boolean", f["ret"]), tuple(re.sub(r"\bdboolean\b", "boolean", p[0]) for p in f["params"]), f["variadic"])
def strip_prefix(n): return re.sub(r"^(EV_|P_|A_|T_|PIT_|PTR_)", "", n)
