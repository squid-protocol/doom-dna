"""DOOM-E22 Amendment 1: the exact-first name key `name_hyb` and the stem rule (preregistration/E22_AMENDMENT_1.md).
usage: python3 -I e22_names.py test        # fixture tests (must pass before the monitor freeze)
       python3 -I e22_names.py inventory   # per-program inventory, both keys -> results/e22/names/
"""
import csv, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e7_names as N

PREFIXES = ("a am cht d ev f g hu hulib i m p pit ptr r s st stlib t v w wi wipe z").split()
_PFX = sorted(PREFIXES, key=len, reverse=True)
STOP = frozenset(l.strip() for l in open("/srv/storage_16tb/projects/doom-dna-worktrees/e7-three-trees/manifest/name_stoplist.txt")
                 if l.strip() and not l.startswith("#"))
_WORDS = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+[0-9]*|[A-Z]+[0-9]*|[0-9]+")


def last_component(name):
    if not name: return None
    last = re.split(r"::|\.", name.strip())[-1]
    if last.startswith("~") or last.lower().startswith("operator"): return None
    return last


def split_prefix(name):
    """Returns (prefix or None, remainder) for the last component."""
    last = last_component(name)
    if last is None: return None, None
    for p in _PFX:
        L = len(p)
        if len(last) > L + 1 and last[:L].lower() == p and last[L] in "_-":
            return p, last[L + 1:]
    for p in _PFX:
        L = len(p)
        if len(last) > L and last[:L] == p and last[L].isupper():
            return p, last[L:]
    return None, last


def stem(name):
    p, rest = split_prefix(name)
    if rest is None: return None
    words = []
    for chunk in re.split(r"[_\-]+", rest):
        if chunk: words += _WORDS.findall(chunk)
    s = re.sub(r"[^0-9a-z]", "", "".join(w.lower() for w in words))
    return s or None


def key_e12(name):
    k = N.name_key(name)
    return k if k and k not in STOP else None


def build_index(ref_names):
    """ref_names: list of (row, name) for eligible linuxdoom functions. Returns stems usable for fallback (unique, >=4, not stoplisted)."""
    c = Counter(stem(n) for _, n in ref_names)
    return {r: stem(n) for r, n in ref_names if stem(n) and c[stem(n)] == 1 and len(stem(n)) >= 4 and stem(n) not in STOP}


def hyb_partners(ref, port, ref_loc=None, port_loc=None):
    """ref, port: lists of (row, name). Returns {ref_row: (port_row or None, how)} with how in exact/stem/ambiguous.
    Exact first; stem only where f has no E12-key partner; no cross-prefix matches; size-ratio tie-break, exact tie = ambiguous."""
    ref_loc = ref_loc or {}; port_loc = port_loc or {}
    by_key, by_stem = defaultdict(list), defaultdict(list)
    for r, n in port:
        k = key_e12(n)
        if k: by_key[k].append(r)
        s = stem(n)
        if s: by_stem[s].append((r, split_prefix(n)[0]))
    usable = build_index(ref)
    out = {}

    def pick(f, cands):
        if len(cands) == 1: return cands[0], False
        lf = ref_loc.get(f, 1)
        sc = sorted(((min(lf, port_loc.get(g, 1)) / max(lf, port_loc.get(g, 1), 1), g) for g in cands), reverse=True)
        if abs(sc[0][0] - sc[1][0]) < 1e-12: return None, True
        return sc[0][1], False
    for f, n in ref:
        k = key_e12(n)
        if k and by_key.get(k):
            g, amb = pick(f, by_key[k]); out[f] = (g, "ambiguous" if amb else "exact"); continue
        s = usable.get(f)
        if not s: continue
        pf = split_prefix(n)[0]
        cands = [g for g, pg in by_stem.get(s, []) if not (pf and pg and pf != pg)]
        rejected = len(by_stem.get(s, [])) - len(cands)
        if cands:
            g, amb = pick(f, cands); out[f] = (g, "ambiguous" if amb else "stem")
        elif rejected:
            out[f] = (None, "cross_prefix_rejected")
    return out


FIXTURES = [
    ("P_NewChaseDir", "newchasedir"), ("new_chase_dir", "newchasedir"), ("pNewChaseDir", "newchasedir"),
    ("p-new-chase-dir", "newchasedir"), ("NetUpdate", "netupdate"), ("T_MoveFloor", "movefloor"),
    ("HUlib_drawTextLine", "drawtextline"), ("_castTicker", "castticker"), ("XYMovement", "xymovement"),
    ("Doom.World.ThingMovement.XYMovement", "xymovement"), ("RemoveMobj", "removemobj"), ("P_RemoveMobj", "removemobj"),
    ("a_scream", "scream"), ("A_Scream", "scream"), ("~Foo", None),
]


def test():
    bad = [(n, stem(n), want) for n, want in FIXTURES if stem(n) != want]
    m = hyb_partners([(0, "M_LoadGame")], [(0, "G_LoadGame")])
    if m.get(0, (None, ""))[0] is not None: bad.append(("M_LoadGame vs G_LoadGame", m, "no match"))
    m2 = hyb_partners([(0, "P_RemoveMobj"), (1, "P_TryMove")], [(5, "RemoveMobj"), (6, "TryMove")])
    if m2 != {0: (5, "stem"), 1: (6, "stem")}: bad.append(("RemoveMobj/TryMove", m2, "stem matches"))
    m3 = hyb_partners([(0, "P_TryMove")], [(5, "P_TryMove"), (6, "TryMove")])
    if m3 != {0: (5, "exact")}: bad.append(("exact first", m3, "exact"))
    for b in bad: print("FAIL", b)
    print("fixtures:", "PASS" if not bad else f"{len(bad)} FAILED")
    return not bad


def inventory():
    import e22_comments as E
    out = REPO_OUT = HERE.parent / "results" / "e22" / "names"; out.mkdir(parents=True, exist_ok=True)
    rf = [f for f in E.load_functions(E.REF) if f["loc"] >= E.MIN_LOC]
    ref = [(f["row"], f["name"]) for f in rf]; rl = {f["row"]: f["loc"] for f in rf}
    rows = []
    for prog in [p for p in E.PROGRAMS]:
        pf = [f for f in E.load_functions(prog) if f["loc"] >= E.MIN_LOC]
        port = [(f["row"], f["name"]) for f in pf]; pl = {f["row"]: f["loc"] for f in pf}
        h = hyb_partners(ref, port, rl, pl)
        c = Counter(how for _, how in h.values())
        sc = Counter(stem(n) for _, n in port if stem(n))
        rows.append(dict(program=prog, cls=E.CLASS[prog], eligible=len(pf), exact=c["exact"], stem_gain=c["stem"],
                         ambiguous=c["ambiguous"], cross_prefix_rejected=c["cross_prefix_rejected"],
                         port_shared_stems=sum(1 for v in sc.values() if v > 1)))
    usable = build_index(ref)
    meta = dict(linuxdoom_eligible=len(ref), e12_usable=sum(1 for _, n in ref if key_e12(n)), stem_usable=len(usable),
                prefixes=PREFIXES)
    with open(out / "inventory.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    json.dump(meta, open(out / "inventory_meta.json", "w"), indent=1)
    print(json.dumps(meta)); [print(r) for r in rows]


if __name__ == "__main__":
    if sys.argv[1] == "test": sys.exit(0 if test() else 1)
    inventory()
