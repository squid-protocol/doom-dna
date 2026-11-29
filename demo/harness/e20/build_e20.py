"""E20 swap harness builder (our code). One host build (chocolate-doom, the E13/E15 instrumented source) carries, for each switched host function X, a dispatcher
`X` -> {host body `X__e20host`, alternate bodies `X_swap_<id>`}; the alternates are compiled in SEPARATE translation units generated mechanically from (X, donor function Y):
host-file prelude (macros, types, extern host state, prototypes) + one frozen donor-level shim header + donor macro/type lines + donor helpers verbatim with prefixed names +
prefixed copies of donor statics that have no host counterpart + Y's body (renamed, noinline) + a wrapper `X_swap_<id>` that counts its execution and calls Y with X's parameters.
Binding is mechanical: exact or prefix-stripped name match to an ACTIVE host function, else the donor helper is compiled verbatim, else the pair is UNSCORABLE. No control-flow edits.
Usage: python build_e20.py <plan.json> <out_dir>   plan = {"switched": [X...], "alts": [{"id", "X", "kind": host|stub|const|shimbody|pb, "Y": name, "donor": {"tree": host|pb, "stem": file}}]}"""
import json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "difflocalize"))
import e20lib as L
H = Path(__file__).resolve().parent; SHIM = H / "e20_shim_pb.h"
# pass 2: donor trees (pb = prboom-plus, the primary donor; cr = crispy-doom; dg = doomgeneric); each has ONE frozen donor-level shim; the host tree (identity / rewritten controls) uses the pb shim as in pass 1
TREE_ROOT = {"pb": L.DONOR_SRC, "cr": L.W / "build/crispy-doom/src/src/doom", "dg": L.W / "build/doomgeneric"}
TREE_SHIM = {"host": SHIM, "pb": SHIM, "cr": H / "e20_shim_cr.h", "dg": H / "e20_shim_dg.h"}
Z_ZONE_HOOK = "e20_sh_free_range"
def txt(src, n): return src[n.start_byte:n.end_byte]
def toplevel(node):
    for c in node.children:
        if c.type in ("preproc_if", "preproc_ifdef", "preproc_else", "preproc_elif", "preproc_elifdef"): yield from toplevel(c)
        else: yield c
def static_edits(src, n, upto=None):
    """edits deleting storage-class `static` / `inline` among the specifier children of n (before offset upto)"""
    out = []
    for c in n.children:
        if c.type == "storage_class_specifier" and txt(src, c) in (b"static", b"inline") and (upto is None or c.end_byte <= upto): out.append((c.start_byte, c.end_byte, b""))
        elif c.type == "type_qualifier" and txt(src, c) == b"inline": out.append((c.start_byte, c.end_byte, b""))
    return out
def apply(src, edits):
    out = bytearray(); pos = 0
    for s, e, r in sorted(edits, key=lambda x: (x[0], x[1])):
        if s < pos: continue
        out += src[pos:s] + r; pos = e
    out += src[pos:]; return bytes(out)
def decl_info(src, n):
    """for a file-scope `declaration`: ('typedef'|'extern'|'proto'|'var'|'other', names, extern_text)"""
    texts = [txt(src, c) for c in n.children if c.type == "storage_class_specifier"]
    if b"typedef" in texts: return "typedef", [], None
    decls = [c for c in n.children if c.type in ("identifier", "init_declarator", "pointer_declarator", "array_declarator", "function_declarator", "parenthesized_declarator")]
    if not decls: return "other", [], None
    def has_fd(d):
        while d is not None:
            if d.type == "function_declarator": return True
            d = d.child_by_field_name("declarator")
        return False
    if any(has_fd(d) for d in decls): return "proto", [], None
    if b"extern" in texts: return "extern", [], None
    spec_end = decls[0].start_byte; spec = src[n.start_byte:spec_end]
    if b"{" in spec: return "other", [], None
    names = []; parts = []
    for d in decls:
        dd = d.child_by_field_name("declarator") if d.type == "init_declarator" else d
        name = L._decl_parts(src, dd)[0]
        if name: names.append(name)
        parts.append(txt(src, dd).decode("latin-1"))
    spec = re.sub(rb"\b(static|inline)\b", b"", spec).decode("latin-1").strip()
    return "var", names, "extern " + spec + " " + ", ".join(parts) + ";"
class HostFile:
    def __init__(self, stem, root):
        self.stem = stem; self.path = Path(root) / f"{stem}.c"; self.src = self.path.read_bytes(); self.tree = L.P.parse(self.src); self.funcs = L.parse_functions(self.path)
        self.vars = {}; self.defs = {}; self.types = set(); self.prelude_bytes = self._prelude()
    def _prelude(self):
        src = self.src; edits = []
        for n in toplevel(self.tree.root_node):
            if n.type == "function_definition":
                body = n.child_by_field_name("body"); head = apply(src[n.start_byte:body.start_byte], [(s - n.start_byte, e - n.start_byte, r) for s, e, r in static_edits(src, n, body.start_byte)])
                edits.append((n.start_byte, n.end_byte, head.rstrip() + b";"))
            elif n.type == "declaration":
                kind, names, ext = decl_info(src, n)
                if kind == "var":
                    edits.append((n.start_byte, n.end_byte, ext.encode("latin-1")))
                    for nm in names: self.vars[nm] = ext
                elif kind == "other" and any(c.type == "storage_class_specifier" and txt(src, c) == b"static" for c in n.children): edits.append((n.start_byte, n.end_byte, b"/* e20: dropped static aggregate */"))
                else: edits += static_edits(src, n)
            elif n.type == "type_definition":
                for c in n.children:
                    if c.type == "type_identifier": self.types.add(txt(src, c).decode())
        def enums(n):
            if n.type == "enumerator": self.types.add(txt(src, n.child_by_field_name("name")).decode())
            for c in n.children: enums(c)
        enums(self.tree.root_node)
        return apply(src, edits)
    def defines(self):
        out = {}
        for n in toplevel(self.tree.root_node):
            if n.type in ("preproc_def", "preproc_function_def"): out[txt(self.src, n.child_by_field_name("name")).decode()] = txt(self.src, n).decode("latin-1").rstrip()
        return out
    def typedefs(self):
        """name -> verbatim text for file-level typedefs / enums / struct definitions (donor side)"""
        out = {}
        for n in toplevel(self.tree.root_node):
            if n.type == "type_definition":
                names = [txt(self.src, c).decode() for c in n.children if c.type == "type_identifier"]
                for nm in names: out[nm] = txt(self.src, n).decode("latin-1")
            if n.type in ("type_definition", "declaration", "enum_specifier"):
                def en(x):
                    if x.type == "enumerator": out[txt(self.src, x.child_by_field_name("name")).decode()] = txt(self.src, n).decode("latin-1")
                    for c in x.children: en(c)
                en(n)
        return out
    def static_vars(self):
        """file-scope variable definitions (donor side): name -> verbatim definition text"""
        out = {}
        for n in toplevel(self.tree.root_node):
            if n.type == "declaration":
                kind, names, _ = decl_info(self.src, n)
                if kind == "var":
                    for nm in names: out[nm] = txt(self.src, n).decode("latin-1")
        return out
def rename(text, mapping):
    """token-level rename of identifiers (not fields) in a piece of C text"""
    b = text.encode("latin-1"); t = L.P.parse(b); edits = []
    def walk(n):
        if n.type == "identifier" and txt(b, n).decode() in mapping: edits.append((n.start_byte, n.end_byte, mapping[txt(b, n).decode()].encode()))
        for c in n.children: walk(c)
    walk(t.root_node); return apply(b, edits).decode("latin-1")
def strip_storage(text):
    """drop leading static/inline of a function definition text"""
    return re.sub(r"^\s*((static|inline)\s+)+", "", text)
class Ctx:
    def __init__(self, scope, active_host):
        self.scope = set(scope); self.hosts = {s: HostFile(s, L.HOST_SRC) for s in L.FILES}; self.donors = {s: HostFile(s, L.DONOR_SRC) for s in L.FILES}; self.active = active_host
        self.hfun = {}; self.hvar = {}
        for s, hf in self.hosts.items():
            for f in hf.funcs: self.hfun.setdefault(f["name"], (s, f))
            for v in hf.vars: self.hvar.setdefault(v, []).append(s)
        self.hstrip = {}
        for n in self.hfun: self.hstrip.setdefault(L.strip_prefix(n), n)
        self.dfun = {}
        for s, df in self.donors.items():
            for f in df.funcs: self.dfun.setdefault(f["name"], (s, f))
        self.donors_by = {"pb": self.donors}; self.dfun_by = {"pb": self.dfun}
        for tr in ("cr", "dg"):
            self.donors_by[tr] = {s: HostFile(s, TREE_ROOT[tr]) for s in L.FILES if (TREE_ROOT[tr] / f"{s}.c").exists()}; self.dfun_by[tr] = {}
            for s, df in self.donors_by[tr].items():
                for f in df.funcs: self.dfun_by[tr].setdefault(f["name"], (s, f))
        self._t2 = None
        B = L.W / "build/choc-mut-base/build/src"; syms = subprocess.run(["nm", "-g", "--defined-only", str(B / "doom/libdoom.a")] + [str(p) for p in (B / "CMakeFiles/chocolate-doom.dir").glob("*.o")], capture_output=True, text=True).stdout
        self.libsyms = {l.split()[-1] for l in syms.splitlines() if len(l.split()) == 3 and l.split()[1] in "TDBR"}
        self.hmacros = set()
        for p in list(L.HOST_SRC.glob('*.h')) + list(L.HOST_SRC.glob('../*.h')) + [h.path for h in self.hosts.values()]:
            self.hmacros |= set(re.findall(r'^\s*#\s*define\s+(\w+)', Path(p).read_text(errors='ignore'), re.M))
        self.hdr_names = set()
        for p in list(L.HOST_SRC.glob('*.h')): self.hdr_names |= set(re.findall(r'\b\w+\b', Path(p).read_text(errors='ignore')))
        self.shim = [l for l in SHIM.read_text().splitlines() if l.startswith("#define") or l.startswith("extern")]
        self.shim_by = {t: [l for l in p.read_text().splitlines() if l.startswith("#define") or l.startswith("extern")] for t, p in TREE_SHIM.items()}
    def t2(self):
        """Tier-2 indexes (built on first use): host and donor struct fields / typedefs"""
        if self._t2 is None:
            import e20_t2 as T
            hroots = [L.HOST_SRC, L.HOST_SRC.parent]; self._t2 = dict(T=T, host=T.Index(hroots, L.FILES), pb=T.Index([L.DONOR_SRC], L.FILES), cr=T.Index([TREE_ROOT["cr"]], L.FILES), dg=T.Index([TREE_ROOT["dg"]], L.FILES))
        return self._t2
def shim_name(l): return l.split()[1].split("(")[0] if l.startswith("#define") else re.findall(r"(\w+)\[", l)[0]
class Unscorable(Exception): pass
DONOR_HEADER_MACROS = set('abs labs memset memcpy memmove memcmp strcmp strncmp strlen strcpy strncpy strcat sprintf snprintf printf fprintf strcasecmp atoi exit malloc calloc free rand srand qsort toupper tolower sizeof'.split())
def sigtxt(f): return f"{f['ret']} {f['name']}({', '.join(t for t, _ in f['params']) or 'void'});"
def closure(names, table_):
    got = {}; todo = list(names)
    while todo:
        n = todo.pop()
        if n in table_ and n not in got: got[n] = table_[n]; todo += re.findall(r"[A-Za-z_]\w*", table_[n])
    return got
def gen_alt(ctx, alt):
    """generate the translation unit of one alternate body; returns (text, stats) or raises Unscorable(reason)"""
    X = alt["X"]; xs, xf = ctx.hfun[X]; host = ctx.hosts[xs]; kind = alt["kind"]; ident = f"X_swap_{alt['id']}"
    params = xf["params"]; decl_params = ", ".join(f"{t} a{i}" for i, (t, _) in enumerate(params)) or "void"; args = ", ".join(f"a{i}" for i in range(len(params)))
    ret = xf["ret"]; void = ret.strip() == "void"; head = f"{ret} {ident}({decl_params})"; ret_kw = "" if void else "return "; kidx = f"E20_IDX_{X}"
    tree = alt["donor"]["tree"] if alt.get("donor") else "pb"; shimname = TREE_SHIM[tree].name; tier2 = alt.get("tier") == 2
    lines = [f"/* E20 alternate {alt['id']}: host {X} ({xs}.c), kind {kind}, donor {alt.get('Y')} */", '#include "e20_idx.h"', host.prelude_bytes.decode("latin-1"), "/* ---- generated glue ---- */", f'#include "{shimname}"', "extern unsigned e20_exec[];"]
    st = dict(shim_used=0, glue_lines=2, verbatim_lines=0, helpers=[], bound=[], donor_vars=[])
    if kind in ("stub", "const"):
        body = "" if void else (f"return ({ret})0;" if kind == "stub" else (f"return ({ret})(e20_scratch);" if "*" in ret else f"return ({ret})1;"))
        if kind == "const": lines.append("static char e20_scratch[8192];")
        touch = ""
        if tier2 and kind == "stub":   # Tier-2 stub: no-op body that also touches the shadow store once per call (exercises the store lifecycle at run time)
            pi = next((i for i, (t, _) in enumerate(params) if "*" in t), None)
            if pi is not None: lines.append("extern void *e20_sh_get(int, void *, unsigned long);"); touch = f"if (a{pi}) (void)e20_sh_get({alt['id']}, (void *)a{pi}, 16); "
        lines.append(f"{head} {{ e20_exec[{kidx}]++; {touch}{body} }}"); st["glue_lines"] += 1; st["glue_total"] = st["glue_lines"]; return "\n".join(lines) + "\n", st
    if kind == "shimbody":
        lines += [sigtxt(dict(ret=ret, name=X + "__e20host", params=params)), f"{head} {{ e20_exec[{kidx}]++; {ret_kw}{X}__e20host({args}); }}"]; st["glue_lines"] += 2; st["glue_total"] = st["glue_lines"]; return "\n".join(lines) + "\n", st
    Y = alt["Y"]; table = ctx.hosts if tree == "host" else ctx.donors_by[tree]; funs = ctx.hfun if tree == "host" else ctx.dfun_by[tree]; dfun = ctx.dfun_by.get(tree, {}); shim_lines = ctx.shim_by[tree]
    if Y not in funs: raise Unscorable("donor function not found")
    if alt.get("rewrite"):
        import e20_t2 as T2
        funs = dict(funs); s0, f0 = funs[Y]; txt2, renamed = T2.rewrite_equivalent(f0["text"]); b2 = txt2.encode("latin-1"); t2_ = L.P.parse(b2)
        f1 = dict(f0, text=txt2, idents=sorted(L.idents(b2, t2_.root_node)), callees=sorted(L.calls(b2, t2_.root_node))); funs[Y] = (s0, f1); st_rewrite = renamed
    dstem, yf = funs[Y]; dfile = table[dstem]; pref = f"e20d{alt['id']}_"
    maps = {}; bound_protos = {}; defines = []; tlines = []; vlines = []; seen = set(); order = []
    def active(g): return g in ctx.active or g not in ctx.scope
    def bind(c):
        if tree == "host":
            if c in ctx.hfun:
                if not active(c): raise Unscorable(f"callee {c} not active in host")
                bound_protos[c] = ctx.hfun[c][1]; st["bound"].append(c); return "exact"
            if c in ctx.libsyms: st["bound"].append(c); return "exact"
            return "none"
        if c in ctx.hfun:
            if not active(c): raise Unscorable(f"callee {c} not active in host")
            bound_protos[c] = ctx.hfun[c][1]; st["bound"].append(c); return "exact"
        g = ctx.hstrip.get(L.strip_prefix(c))
        if c in dfun and g and g != c:
            if not active(g): raise Unscorable(f"callee {g} not active in host")
            maps[c] = g; bound_protos[g] = ctx.hfun[g][1]; st["bound"].append(f"{c}->{g}"); return "strip"
        if c in dfun: return "helper"
        if c in ctx.libsyms: st["bound"].append(c); return "exact"
        return "none"
    def macro_ok(c): return c in ctx.hmacros or c in {shim_name(l) for l in shim_lines} or c in dfile.defines() or c in DONOR_HEADER_MACROS
    def visit(fn, depth):
        if fn in seen: return
        seen.add(fn); order.append(fn); f = funs[fn][1]
        for c in sorted((set(f["callees"]) | set(f["idents"])) & (set(funs) | set(ctx.hfun) | ctx.libsyms)):
            if c == fn: continue
            how = bind(c)
            if how == "helper":
                if depth >= 3: raise Unscorable("helper depth > 3")
                visit(c, depth + 1)
        for c in sorted(set(f["callees"]) - set(funs) - set(ctx.hfun) - ctx.libsyms):
            if not macro_ok(c): raise Unscorable(f"unbound callee {c}")
    visit(Y, 0)
    pm = {fn: pref + fn for fn in order}; maps.update(pm)
    if len(order) > 6: raise Unscorable("more than 5 helpers")
    ids = set(); toks = set()
    for fn in order: ids |= set(funs[fn][1]["idents"]); toks |= set(re.findall(r"[A-Za-z_]\w*", funs[fn][1]["text"]))
    cross = not (tree == "host" and dstem == xs)
    if cross:
        hdef = host.defines()
        for nm, t_ in closure(toks, dfile.defines()).items():
            if nm in hdef: continue
            defines.append(f"#ifndef {nm}\n{t_}\n#endif")
        for nm, t_ in closure(toks, dfile.typedefs()).items():
            if nm in host.types or t_ in tlines: continue
            tlines.append(t_)
    dv = dfile.static_vars(); vmap = {}
    for v in sorted(ids & set(dv)):
        if v in host.vars: st["donor_vars"].append(v + ":host-same-file"); continue
        cands = ctx.hvar.get(v, []) if tree != "host" else ([dstem] if v in ctx.hosts[dstem].vars else [])
        if cands:
            s = xs if xs in cands else (dstem if dstem in cands else (cands[0] if len(cands) == 1 else None))
            if s is None: raise Unscorable(f"ambiguous host state {v}")
            vlines.append(ctx.hosts[s].vars[v]); st["donor_vars"].append(v + ":host")
        else: vmap[v] = pref + v; vlines.append(("COPY", v)); st["donor_vars"].append(v + ":copy")
    maps.update(vmap)
    vlines = [rename(dv[x[1]], {x[1]: vmap[x[1]]}) if isinstance(x, tuple) else x for x in vlines]
    st["shim_used"] = sum(1 for l in shim_lines if shim_name(l) in toks)
    bodies = []
    for fn in order:
        t = rename(strip_storage(funs[fn][1]["text"]), maps)
        bodies.append("__attribute__((noinline)) " + t if fn == Y else t)
    pro = [sigtxt(dict(ret=funs[fn][1]["ret"], name=pref + fn, params=funs[fn][1]["params"])) for fn in order]
    t2lines = []
    if tier2:
        bodies, t2lines = tier2_transform(ctx, alt, tree, bodies, pro, tlines + defines + vlines, st)
    if alt.get("rewrite"): st["renamed_locals"] = st_rewrite
    gdef = [f"#define {c} {g}" for c, g in sorted(maps.items()) if c not in pm and c not in vmap]
    extp = [sigtxt(f) for c, f in sorted(bound_protos.items()) if ctx.hfun[c][0] != xs and (f["static"] or c not in ctx.hdr_names)]
    lines += gdef + defines + tlines + t2lines + vlines + extp + pro + bodies + [f"{head} {{ e20_exec[{kidx}]++; {ret_kw}{pref + Y}({args}); }}"]
    st["glue_lines"] += len(gdef) + len(extp) + len([v for v in st["donor_vars"] if v.endswith(":host")]) + 1 + (len(t2lines) if tier2 else 0)
    st["glue_total"] = st["glue_lines"] + st["shim_used"]; st["helpers"] = [fn for fn in order if fn != Y]
    st["verbatim_lines"] = sum(t.count("\n") + 1 for t in bodies + defines + tlines + vlines)
    if st["glue_total"] > 60: raise Unscorable(f"glue {st['glue_total']} lines > 60")
    return "\n".join(lines) + "\n", st
def tier2_transform(ctx, alt, tree, bodies, pro, verbatim, st):
    """Tier-2 rule (E20 Amendment 1 v2): shadow every struct field the swapped body (with its verbatim helpers) uses that no host struct (and no verbatim-copied donor type) declares; bind missing struct types as opaque
    zero-filled records sized from the donor header; copy missing scalar/enum typedefs verbatim. Returns (rewritten bodies, glue lines). Raises Unscorable when no shadow field is needed (not Tier 2) or a type/field cannot be resolved."""
    I = ctx.t2(); T = I["T"]; hidx = I["host"]; didx = I["host"] if tree == "host" else I[tree]; aid = alt["id"]; tag = f"e20sh_{aid}"
    uses = set()
    for t in bodies: uses |= T.field_uses(t)
    if alt.get("force_shadow"): shadow = sorted(alt["force_shadow"])
    else:
        known = set(hidx.fields)
        known |= T.declared_fields("\n".join(verbatim))   # fields of verbatim-copied donor types are declared, so they are not shadowed
        shadow = sorted(f for f in uses if f not in known)
    if not shadow: raise Unscorable("tier2: no field to shadow")
    decl = []
    for f in shadow:
        c = sorted(set(didx.fields.get(f, [])))
        if not c: raise Unscorable(f"tier2: field {f} not declared in the donor tree")
        if len(c) > 1 and not alt.get("force_shadow"): raise Unscorable(f"tier2: field {f} has {len(c)} different declarations")
        decl.append(c[0])
    known_t = set(hidx.typedefs) | T.LIBC_TYPES | hidx.struct_tags | set(re.findall(r"\b\w+\b", "\n".join(verbatim)))
    want = set()
    for t in list(bodies) + list(pro) + decl: want |= T.type_uses(t)
    out = []; opaque = []; seen = set()
    def need(nm, depth=0):
        if nm in known_t or nm in seen or nm in {"int", "char", "short", "long", "void"}: return
        seen.add(nm)
        if depth > 3: raise Unscorable(f"tier2: type nesting at {nm}")
        d = didx.typedefs.get(nm)
        if d is None:
            if nm in didx.struct_tags:
                n_ = T.probe_size(*ctx_probe(tree, didx.tag_path.get(nm)), f"struct {nm}")
                if not n_: raise Unscorable(f"tier2: cannot size struct {nm}")
                out.append(f"struct {nm} {{ unsigned char e20_opaque[{n_}]; }};"); opaque.append("struct " + nm); return
            raise Unscorable(f"tier2: unknown type {nm}")
        if d["kind"] == "struct":
            n_ = T.probe_size(*ctx_probe(tree, d["path"]), nm)
            if not n_: raise Unscorable(f"tier2: cannot size {nm}")
            tg = d["tag"]
            if tg and tg not in hidx.struct_tags: out.append(f"struct {tg} {{ unsigned char e20_opaque[{n_}]; }};"); out.append(f"typedef struct {tg} {nm};")
            elif tg: raise Unscorable(f"tier2: struct tag {tg} exists in host, typedef {nm} differs")
            else: out.append(f"typedef struct {{ unsigned char e20_opaque[{n_}]; }} {nm};")
            opaque.append(nm); return
        for dep in T.type_uses(d["text"]): need(dep, depth + 1)
        out.append(d["text"])
    for nm in sorted(want): need(nm)
    out.append(f"struct {tag} {{ " + " ".join(decl) + " };"); out.append("extern void *e20_sh_get(int, void *, unsigned long);")
    nb = [T.rewrite_shadow(t, set(shadow), tag, aid) for t in bodies]
    st["tier"] = 2; st["shadow_fields"] = shadow; st["n_shadow_fields"] = len(shadow); st["opaque_types"] = opaque
    return nb, out
def ctx_probe(tree, path=None):
    """(donor build dir with config.h, donor source dir, headers to include) for the opaque-size probe"""
    root = TREE_ROOT[tree] if tree != "host" else L.HOST_SRC
    bd = {"pb": L.W / "build/prboom-plus/build"}.get(tree)
    hdrs = ["config.h"] if bd else []
    if path and str(path).endswith(".h"): hdrs.append(Path(path).name)
    elif not hdrs: hdrs = ["doomtype.h"]
    return bd, root, hdrs
def host_file_text(ctx, stem, switched, alts_of):
    """transformed host file: statics exported; each switched X renamed to X__e20host (noinline) behind a counting dispatcher"""
    hf = ctx.hosts[stem]; src = hf.src; edits = []
    for n in toplevel(hf.tree.root_node):
        if n.type == "function_definition":
            edits += static_edits(src, n, n.child_by_field_name("body").start_byte)
            f = next(f for f in hf.funcs if f["start"] == n.start_byte)
            if f["name"] in switched:
                nm = f["name_start"]; edits.append((nm, nm + len(f["name"]), (f["name"] + "__e20host").encode()))
                proto = f"{f['ret']} {f['name']}({', '.join(t for t, _ in f['params']) or 'void'});\n"
                edits.append((n.start_byte, n.start_byte, (proto + "__attribute__((noinline)) ").encode()))
        elif n.type == "declaration":
            kind, names, ext = decl_info(src, n); edits += static_edits(src, n)
    out = apply(src, edits).decode("latin-1")
    disp = "\n/* ---- E20 dispatchers ---- */\nextern int e20_sel[]; extern unsigned e20_calls[]; extern unsigned e20_exec[];\n"
    for X in switched:
        if ctx.hfun[X][0] != stem: continue
        f = ctx.hfun[X][1]; ps = ", ".join(f"{t} a{i}" for i, (t, _) in enumerate(f["params"])) or "void"; args = ", ".join(f"a{i}" for i in range(len(f["params"]))); void = f["ret"].strip() == "void"
        disp += f"{f['ret']} {X}__e20host({', '.join(t for t, _ in f['params']) or 'void'});\n"
        for a in alts_of.get(X, []): disp += f"{f['ret']} X_swap_{a}({', '.join(t for t, _ in f['params']) or 'void'});\n"
        disp += f"{f['ret']} {X}({ps}) {{ e20_calls[E20_IDX_{X}]++; switch (e20_sel[E20_IDX_{X}]) {{\n"
        for a in alts_of.get(X, []): disp += f"  case {a}: {'' if void else 'return '}X_swap_{a}({args}){'; break' if void else ''};\n"
        disp += f"  default: {'' if void else 'return '}{X}__e20host({args}){'; break' if void else ''};\n }} }}\n"
        # (void functions fall out of the switch; non-void always return)
    return "#include \"e20_idx.h\"\n" + out + disp

def load_scope():
    import sqlite3
    man = json.load(open(L.W / "screen/choc_v2/manifest.json"))["functions"]; db = sqlite3.connect(f"file:{L.W}/screen/choc_phenotypes.sqlite?mode=ro", uri=True)
    fid = {f["fid"]: f["name"] for f in man}; act = {fid[r[0]] for r in db.execute("select distinct fid from reach where entries > 0") if r[0] in fid}
    return [f["name"] for f in man], act
def compile_cmd(comp, stem, srcfile, obj, extra=""):
    c = re.sub(r"-MD -MT \S+ -MF \S+", "", comp[stem]); c = re.sub(r" -o \S+\.o ", f" -o {obj} ", c); return re.sub(r" -c \S+$", f" {extra} -I{L.HOST_SRC} -I{H} -c {srcfile}", c)
def make_alt(ctx, comp, out, alt, builddir):
    """generate + compile one alternate; returns the manifest row (status OK / UNSCORABLE with reason)"""
    r = dict(alt); a = alt["id"]
    try: text, st = gen_alt(ctx, alt)
    except Unscorable as e: r.update(status="UNSCORABLE", reason="bind: " + str(e)); return r
    except Exception as e: r.update(status="UNSCORABLE", reason="generator: " + repr(e)[:200]); return r
    src = Path(out) / "alt" / f"alt_{a}.c"; src.write_text(text, encoding="latin-1"); r["stats"] = st
    cmd = compile_cmd(comp, ctx.hfun[alt["X"]][0], src, Path(out) / "alt" / f"alt_{a}.o", f"-w -I{out} -Werror=implicit-function-declaration -Werror=incompatible-pointer-types -Werror=int-conversion -Werror=implicit-int")
    p = subprocess.run(cmd, shell=True, cwd=builddir, capture_output=True, text=True)
    if p.returncode: r.update(status="UNSCORABLE", reason="compile: " + (next((l for l in p.stderr.splitlines() if "error" in l), p.stderr[:200])[-240:]))
    else: r["status"] = "OK"
    return r
def build(plan, out):
    import mutate
    from concurrent.futures import ThreadPoolExecutor
    out = Path(out); (out / "alt").mkdir(parents=True, exist_ok=True); (out / "host").mkdir(exist_ok=True); comp, link = mutate.commands()
    scope, act = load_scope(); ctx = Ctx(scope, act); switched = list(plan["switched"]); stats = {}; t0 = time.time()
    (out / "e20_idx.h").write_text("".join(f"#define E20_IDX_{X} {i}\n" for i, X in enumerate(switched)))
    (out / "e20_tab.c").write_text("const char *e20_names[] = {" + ", ".join(f'"{X}"' for X in switched) + "};\nconst int e20_nfun = %d;\n" % len(switched))
    for p_ in {TREE_SHIM[k] for k in TREE_SHIM}: (out / p_.name).write_text(p_.read_text())
    res = {}
    def one(alt): return make_alt(ctx, comp, out, alt, mutate.BUILD)
    with ThreadPoolExecutor(6) as ex: results = list(ex.map(one, plan["alts"]))
    ok = {r["id"]: r for r in results if r["status"] == "OK"}
    ptick = (L.HOST_SRC / "p_tick.c").read_text(encoding="latin-1"); assert "static const int cols[] = { 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 }" in ptick
    ptick = ptick.replace("static const int cols[] = { 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 }", "static const int cols[] = { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 }").replace("for (j = 0; j < 17; j++) { int c = cols[j];", "for (j = 0; j < 18; j++) { int c = cols[j];")
    assert "j < 18" in ptick; (out / "host" / "p_tick.c").write_text(ptick, encoding="latin-1")
    zz = (L.HOST_SRC.parent / "z_zone.c").read_text(encoding="latin-1"); a_ = "    // mark as free\n    block->tag = PU_FREE;"; assert zz.count(a_) == 1
    zz = zz.replace(a_, "    e20_sh_free_range(ptr, block->size - sizeof(memblock_t));\n" + a_)
    zz, nsub = re.subn(r"(Z_FreeTags\s*\(\s*int\s+lowtag,\s*int\s+hightag\s*\)\s*\{)", r"\1\n    if (lowtag <= PU_LEVEL && hightag >= PU_LEVEL) e20_sh_clear_all();", zz); assert nsub == 1
    (out / "host" / "z_zone.c").write_text("void e20_sh_free_range(void *, unsigned long); void e20_sh_clear_all(void);\n" + zz, encoding="latin-1")
    for it in range(8):
        alts_of = {}
        for a, r in ok.items(): alts_of.setdefault(r["X"], []).append(a)
        cmds = []
        for stem in L.FILES:
            (out / "host" / f"{stem}.c").write_text(host_file_text(ctx, stem, switched, alts_of), encoding="latin-1"); cmds.append(compile_cmd(comp, stem, out / "host" / f"{stem}.c", out / "host" / f"{stem}.o", f"-I{out}"))
        cmds.append(compile_cmd(comp, "p_tick", out / "host" / "p_tick.c", out / "host" / "p_tick.o", f"-I{out}"))
        cmds.append(compile_cmd(comp, "p_map", out / "host" / "z_zone.c", out / "host" / "z_zone.o", f"-I{out} -I{L.HOST_SRC.parent}"))
        cmds.append(compile_cmd(comp, "p_map", out / "e20_rt.c", out / "e20_rt.o", "").replace(f"-c {out / 'e20_rt.c'}", f"-c {H / 'e20_rt.c'}")); cmds.append(compile_cmd(comp, "p_map", out / "e20_tab.c", out / "e20_tab.o", ""))
        def run(c): p = subprocess.run(c, shell=True, cwd=mutate.BUILD, capture_output=True, text=True); return p
        with ThreadPoolExecutor(6) as ex: ps = list(ex.map(run, cmds))
        for c, p in zip(cmds, ps):
            if p.returncode: raise SystemExit("host compile failed:\n" + c[-200:] + "\n" + p.stderr[-1500:])
        objs = [out / "host" / f"{s}.o" for s in L.FILES] + [out / "host" / "p_tick.o", out / "host" / "z_zone.o", out / "e20_rt.o", out / "e20_tab.o"] + [out / "alt" / f"alt_{a}.o" for a in sorted(ok)]
        marker = " src/CMakeFiles/chocolate-doom.dir/i_main.c.o "; binp = out / "chocolate-doom"
        l = link.replace(marker, marker + " " + " ".join(map(str, objs)) + " ", 1); assert " src/CMakeFiles/chocolate-doom.dir/z_zone.c.o " in l; l = l.replace(" src/CMakeFiles/chocolate-doom.dir/z_zone.c.o ", " ", 1)   # replaced by the hooked z_zone.o
        l = re.sub(r"-Wl,--dependency-file=\S+", "", l); l = l.replace(" -o src/chocolate-doom ", f" -o {binp} ")
        p = subprocess.run(l, shell=True, cwd=mutate.BUILD, capture_output=True, text=True)
        if p.returncode == 0: break
        bad = {int(m) for m in re.findall(r"alt_(\d+)\.o: in function", p.stderr)}
        if not bad: raise SystemExit("link failed, not attributable to an alternate:\n" + p.stderr[-2500:])
        for a in bad:
            ok.pop(a, None); r = next(r for r in results if r["id"] == a); m = re.search(r"alt_%d\.o: in function[^\n]*\n[^\n]*undefined reference to `([^']+)'" % a, p.stderr)
            r.update(status="UNSCORABLE", reason="link: " + (("undefined " + m.group(1)) if m else p.stderr[:120]))
    else: raise SystemExit("link loop did not converge")
    man = dict(switched=switched, alts=results, build_secs=round(time.time() - t0, 1), binary=str(binp)); json.dump(man, open(out / "manifest.json", "w"), indent=1)
    print("built", binp, {k: sum(1 for r in results if r["status"] == k) for k in ("OK", "UNSCORABLE")}, man["build_secs"], "s")
    return man
if __name__ == "__main__": build(json.load(open(sys.argv[1])), sys.argv[2])
