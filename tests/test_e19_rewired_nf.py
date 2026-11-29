"""Synthetic checks for the E19 rewired-graph null and the names-free tools (no real data). Runs with plain python (asserts) or pytest.
  e11 venv:      python tests/test_e19_rewired_nf.py rewired      (rewiring, consistency, alignment)
  selfscan venv: python tests/test_e19_rewired_nf.py norm         (identifier normaliser)"""
import sys
from pathlib import Path
import numpy as np
M = Path(__file__).resolve().parents[1] / "measure"; sys.path.insert(0, str(M))

def test_rewire_keeps_degrees_and_changes_graph():
    import e19_rewired_m4 as R
    rng = np.random.default_rng(1); n = 60; e = set()
    while len(e) < 240:
        a, b = rng.integers(0, n, 2)
        if a != b: e.add((int(a), int(b)))
    e = np.array(sorted(e)); e2 = R.rewire_edges(e, np.random.default_rng([192, 0]))
    assert R.degree_check(e, e2); assert len(e2) == len(e); assert set(map(tuple, e2.tolist())) != set(map(tuple, e.tolist()))
    assert not np.array_equal(e2, R.rewire_edges(e, np.random.default_rng([192, 1])))
    assert np.array_equal(e2, R.rewire_edges(e, np.random.default_rng([192, 0])))   # deterministic per seed

def test_consistency_by_hand():
    import e19_rewired_m4 as R
    # port functions 0..3 (table rows 10..13), reference functions 100..103 (rows 20..23). port calls: 0 -> 1,2,3 ; reference calls: 100 -> 101,102
    pj = {0: 10, 1: 11, 2: 12, 3: 13}; cj = {100: 20, 101: 21, 102: 22, 103: 23}; prow = {v: k for k, v in pj.items()}
    cp = R.callee_sets(np.array([[10, 11], [10, 12], [10, 13]])); cr = R.callee_sets(np.array([[20, 21], [20, 22]]))
    mapping = {0: 100, 1: 101, 2: 102, 3: None}; state = {0: "confirmed", 1: "confirmed", 2: "suggested", 3: "unsupported"}
    A, B = R.consistency([0, 1, 2, 3], mapping, state, cp, cr, pj, prow, cj)
    assert abs(A[0] - 2 / 3) < 1e-12      # callees 1, 2 map into the reference callees, callee 3 unmapped and counted
    assert abs(B[0] - 1.0) < 1e-12        # among the two mapped callees both are consistent
    assert np.isnan(A[1]) and np.isnan(A[2]) and np.isnan(A[3])   # no callees / not eligible
    mapping2 = dict(mapping); mapping2[1] = 103   # wrong partner for callee 1
    A2, B2 = R.consistency([0, 1, 2, 3], mapping2, state, cp, cr, pj, prow, cj)
    assert abs(A2[0] - 1 / 3) < 1e-12 and abs(B2[0] - 0.5) < 1e-12

def test_rewired_null_is_below_observed_on_a_planted_map():
    import e19_rewired_m4 as R
    # a graph with a planted perfect map (port = reference up to relabelling): observed consistency 1, rewired null well below
    rng = np.random.default_rng(3); n = 80; e = set()
    while len(e) < 300:
        a, b = rng.integers(0, n, 2)
        if a != b: e.add((int(a), int(b)))
    e = np.array(sorted(e)); pj = {i: i for i in range(n)}; cj = {1000 + i: i for i in range(n)}; prow = {v: k for k, v in pj.items()}
    mapping = {i: 1000 + i for i in range(n)}; state = {i: "confirmed" for i in range(n)}; order = list(range(n))
    cp = R.callee_sets(e); A, B = R.consistency(order, mapping, state, cp, cp, pj, prow, cj); assert np.nanmean(A) == 1.0
    res = R.rewired_nulls(order, mapping, state, e, e, pj, prow, cj, 8, draws=3)
    for k in ("P", "R", "PR"): assert max(res[k]["A"]) < 0.3, (k, res[k]["A"])

def test_align():
    import e19_nf_f as F
    o = [("a.c", 1), ("a.c", 9), ("b.c", 1), ("b.c", 1)]; n = [("b.c", 1), ("a.c", 9), ("a.c", 1), ("c.c", 4)]
    assert F.align(o, n) == {1: 1, 2: 0}      # duplicate key and unknown key are not aligned

def test_normaliser():
    import e19_nf_norm as N
    src = b'#define SQ(x) ((x)*(x)) /* c */\n// note\nstatic int P_Move(mobj_t *mo, int dx) {\n  char *s = "P_Move bad";\n  if (mo->x > MAXH) printf("hi", SQ(dx));\n  return FixedMul(mo->momx, 3);\n}\n'
    out, names = N.normalise_source(src, "c")
    assert out.count(b"\n") == src.count(b"\n") and not N.audit_leak(out, names)
    for w in (b"P_Move", b"mobj_t", b"FixedMul", b"momx", b"MAXH", b"note", b"bad"): assert w not in out, w
    for w in (b"static", b"int", b"printf", b"char", b"return", b"if"): assert w in out, w
    import re; assert len(re.findall(rb"\b" + names["mo"].encode() + rb"\b", out)) == 3   # one name, one token (parameter and two uses): equality of names survives
    for lang, code in (("go", b'package m\nfunc pMove(mo *mobjT) int { return mo.x }\n'), ("java", b'class A { int mv(A a) { return a.x; } }\n'), ("c_sharp", b'class A { int Mv(A a) { return a.X; } }\n'), ("python", b'def mv(a):\n    return a.x\n')):
        o, nm = N.normalise_source(code, lang); assert o.count(b"\n") == code.count(b"\n") and not N.audit_leak(o, nm)

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "rewired"
    fs = {"rewired": [test_rewire_keeps_degrees_and_changes_graph, test_consistency_by_hand, test_rewired_null_is_below_observed_on_a_planted_map, test_align], "norm": [test_normaliser]}[which]
    for f in fs: f(); print("ok", f.__name__)
