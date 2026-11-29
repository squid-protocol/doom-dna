"""E19 M6 blinding (plan results/e19/M6_AUDIT_PLAN.md): user-defined identifiers renamed to positional tokens (v1, v2, ... by first appearance), comments dropped, string literals emptied; language keywords, built-in types and
a short library list kept; numeric and character constants kept (stated leak). strict=True renames every other identifier kind; strict=False keeps field and member names (the pilot's sensitivity). Uses tree-sitter
(selfscan venv). Usage: blind(code, lang, strict) with lang in c, c_sharp, java, go."""
import re
from tree_sitter_language_pack import get_parser
KEEP = {
 "c": set("printf sprintf snprintf fprintf puts malloc calloc realloc free memcpy memset memmove strlen strcmp strncmp strcpy strncpy abs sqrt sin cos atan2 fabs floor ceil exit NULL EOF size_t ssize_t uint8_t int8_t uint16_t int16_t uint32_t int32_t uint64_t int64_t intptr_t uintptr_t bool FILE va_list main".split()),
 "c_sharp": set("Math Console String Int32 Int64 Boolean Object Array List Dictionary Convert Environment Exception ArgumentException Length Count Add Remove Contains ToString Equals Min Max Abs Floor Ceiling Sqrt Sin Cos Atan2 nameof".split()),
 "java": set("Math System String Integer Long Boolean Object Array Arrays List ArrayList Map HashMap Exception RuntimeException length size add remove get put contains equals toString min max abs floor ceil sqrt sin cos atan2 out println".split()),
 "go": set("fmt math os int int8 int16 int32 int64 uint uint8 uint16 uint32 uint64 uintptr float32 float64 bool string byte rune error nil true false len cap append make new panic copy delete Println Printf Sprintf Abs Sqrt Floor Ceil Min Max".split()),
}
IDENT = {"identifier", "field_identifier", "type_identifier", "property_identifier", "namespace_identifier", "statement_identifier", "label_name", "package_identifier"}
COMMENT = {"comment", "line_comment", "block_comment"}
STRING = {"string_literal", "interpreted_string_literal", "raw_string_literal", "string", "verbatim_string_literal", "interpolated_string_expression", "string_content", "character_literal_x"}
MEMBER_PARENTS = {"field_access", "member_access_expression", "selector_expression", "field_expression", "member_expression", "member_binding_expression"}
def _wrap(code, lang):
    if lang in ("java", "c_sharp"): pre = "class __W { "; return pre, code, " }"
    if lang == "go": return "package __m\n", code, ""
    return "", code, ""
def blind(code, lang, strict=True):
    pre, body, post = _wrap(code, lang); src = (pre + body + post).encode(); tree = get_parser(lang).parse(src); lo, hi = len(pre.encode()), len(pre.encode()) + len(body.encode()); edits = []; names = {}
    def new(n):
        if n not in names: names[n] = "v%d" % (len(names) + 1)
        return names[n]
    def walk(node):
        t = node.type
        if node.start_byte >= hi or node.end_byte <= lo: 
            for c in node.children: walk(c)
            return
        if t in COMMENT: edits.append((node.start_byte, node.end_byte, "")); return
        if t in STRING and t != "string_content": edits.append((node.start_byte, node.end_byte, '""')); return
        if t in IDENT and node.child_count == 0:
            text = src[node.start_byte:node.end_byte].decode(errors="replace")
            if text in KEEP[lang] or text.startswith("__"): return
            if not strict and node.parent is not None and node.parent.type in MEMBER_PARENTS and node.parent.named_children and node.parent.named_children[-1].id == node.id: return
            edits.append((node.start_byte, node.end_byte, new(text))); return
        for c in node.children: walk(c)
    walk(tree.root_node); out = bytearray(src)
    for s, e, r in sorted(edits, reverse=True): out[s:e] = r.encode()
    res = out.decode(errors="replace"); res = res[len(pre):len(res) - len(post)] if post else res[len(pre):]
    return re.sub(r"[ \t]+\n", "\n", re.sub(r"\n{3,}", "\n\n", res)).strip()
if __name__ == "__main__":
    tests = {"c": "static void P_Move(mobj_t *mo) { // move it\n  int x = mo->x + FixedMul(mo->momx, 3); /* c */\n  if (x > 5) printf(\"hello %d\", x);\n  mo->x = x;\n}",
             "java": "public void move(MObj mo) { int x = mo.x + fixedMul(mo.momx, 3); if (x > 5) System.out.println(\"hi\"); mo.x = x; }",
             "c_sharp": "public void Move(MObj mo) { int x = mo.X + Fixed.Mul(mo.MomX, 3); if (x > 5) Console.WriteLine(\"hi\"); mo.X = x; }",
             "go": "func pMove(mo *mobjT) { x := mo.x + fixedMul(mo.momx, 3); if x > 5 { fmt.Println(\"hi\") }; mo.x = x }"}
    for lang, code in tests.items():
        print("---", lang, "strict"); print(blind(code, lang, True)); print("--- loose"); print(blind(code, lang, False))
