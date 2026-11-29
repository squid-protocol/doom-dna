"""DOOM-E24 snapshot runner (registered: preregistration/E24_LAYER_HALFLIFE.md, sections C to E).
Reuses the frozen E22/E23 code by pointing its SCANS/SRC roots at a link tree of E8 snapshot exports
(doom-e7-work/e24/links/{scans,src}/<tag>), so each snapshot is read exactly as a pinned program was.

Implementation choices fixed at freeze (before any run; recorded here):
* R-1 Nominators N, T, B, C (E22 rule); anchors per layer as section D. V and F never nominate.
* R-2 Frozen comment masker: linuxdoom function names + E22 regex rules + E22 control vocabulary (from the UN heads).
* R-3 Frozen IDF per lineage and layer (C, V, F): fitted on linuxdoom's documents + the head snapshot's documents.
  Pooled cutoff per lineage and layer: real reciprocal-best-hit scores and each decoy draw k pooled over the lineage's kept
  snapshots, E7 Amendment 2 q-value <= 0.01 (B: distances, D.pooled_cutoff with +1; C, V, F: E.qvalue_cutoff on cosines).
* R-4 Per-snapshot sensitivity: per-snapshot cutoff and pair-fitted IDF, scored at the same partners (stored per function).
* R-5 Strict-masking sensitivity for C uses the primary pooled cutoff (no separate decoy pool).
* R-6 Downsampling: port eligible functions subsampled to the earliest kept snapshot's eligible count (10 draws, seed
  240+d); every nominator (N, T, B twin search, C/V/F reciprocal best hits) is re-run on the subset with the lineage's
  fixed cutoffs and frozen IDF (no new decoys).
* R-9 Not run: the E23-unchanged V sensitivity (it needs a second decoy pool). Mocha's snapshots include its vendored C
  files (E23's Mocha exclusion keys on the program name, not the snapshot tag).
* R-10 A layer unobservable at one snapshot (B over 10,000 functions) is recorded as missing there (state -1), not lost;
  B's pooled cutoff uses the snapshots where B is observable, and the head check uses the latest such snapshot.
* R-8 Statistics: the registered mixed model (1 | lineage) is fitted as lineage fixed effects (statsmodels unavailable).
* R-7 Cohort partner at the earliest kept snapshot: a port function nominated by >= 2 of L's anchor layers (most votes;
  a tie between different functions excludes f). Later snapshots: plurality of L's anchors with >= 1 nominee (ties =
  unanchored). L observability depends on f (and the lineage-level cutoff); a missing document or set on the partner
  side is "changed".
usage: python3 -I e24_runner.py links | smoke | run <lineage> [...]
"""
import copy, csv, json, math, os, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
sys.path.insert(0, "/srv/storage_16tb/projects/structural-fingerprint-scanner/src")
_a, sys.argv = sys.argv, ["x"]
import e22_comments as E
import e22_names as NM
import e22_monitor as MON
import e23_layers as L23
import e7_draws as D
from structural_fingerprint import twins as TW
from structural_fingerprint.fingerprint import build
from structural_fingerprint.reference import load_reference
from structural_fingerprint.scan_io import load_scan, resolve_scans
from structural_fingerprint.twins import TwinParams
sys.argv = _a

HL = Path("/srv/storage_16tb/projects/doom-e7-work/halflife")
WORK = Path("/srv/storage_16tb/projects/doom-e7-work/e24"); LINKS = WORK / "links"
OUT = HERE.parent / "results" / "e24" / "runs"
ORIG_SCANS, ORIG_SRC = E.SCANS, E.SRC
SCORED = ["chocolate-doom", "woof", "prboom-plus", "doomretro", "odamex", "gzdoom", "srb2", "inter-doom"]
DESCRIPTIVE = ["eternity", "fastdoom", "edge-classic", "crispy-doom", "nugget-doom", "dsda-doom", "mochadoom", "kocoa-doom",
               "managed-doom", "helion", "rust-doom", "curl", "nginx", "libuv"]
LAYERS = ["N", "T", "B", "C", "V", "F"]
ANCHORS = {"N": ["T", "B", "C"], "T": ["N", "B", "C"], "B": ["N", "T", "C"], "C": ["N", "T", "B"], "V": ["T", "B", "C"], "F": ["N", "T", "B", "C"]}
LIBC = set("""printf fprintf sprintf snprintf vsprintf vsnprintf vfprintf puts fputs fopen fclose fread fwrite fseek ftell fflush
fgets fgetc feof ferror rewind remove rename malloc calloc realloc free memcpy memmove memset memcmp strcpy strncpy strcat
strncat strcmp strncmp strcasecmp strncasecmp strlen strchr strrchr strstr strdup strtol strtoul atoi atof exit abort qsort
bsearch vastart vaend vaarg vacopy assert""".split())
K = 25


# ------------------------------------------------------------------ snapshots and links
def tags():
    return {r["sha"]: r["tag"] for r in csv.DictReader(open(HL / "results" / "precondition.csv"))}


def snapshots(lineage):
    """Kept, distinct calendar snapshots (section C), oldest first: list of dict(tag, sha, age, eligible)."""
    t = tags(); rows = [x for x in csv.DictReader(open(HL / "results" / "snapshots.csv"))
                        if x["ref"] == "R1" and x["plan_kind"] == "calendar" and x["port"] == lineage and x["underpowered"] == "0"]
    head = [x for x in rows if x["fraction"] == "1"][0]; hc, hp = float(head["lang_c"]), float(head["lang_cpp"])
    seen = {}
    for x in sorted(rows, key=lambda x: float(x["age_years"])): seen.setdefault(x["sha"], x)
    out = []
    for x in seen.values():
        if float(x["dup_share"]) > 0.25: continue
        if abs(float(x["lang_c"]) - hc) >= 0.10 or abs(float(x["lang_cpp"]) - hp) >= 0.10: continue
        if x["sha"] not in t: continue
        out.append(dict(tag=t[x["sha"]], sha=x["sha"], age=float(x["age_years"]), eligible=int(x["eligible_snapshot"]), fraction=x["fraction"]))
    return out


def make_links():
    (LINKS / "scans").mkdir(parents=True, exist_ok=True); (LINKS / "src").mkdir(parents=True, exist_ok=True)
    for p in ["linuxdoom"] + E.UN + E.SA:
        for root, orig in (("scans", ORIG_SCANS), ("src", ORIG_SRC)):
            d = LINKS / root / p
            if not d.exists(): d.symlink_to(orig / p)
    for tag in tags().values():
        snap = HL / "snaps" / tag
        if not (snap / "_export_galaxy_master.db").exists(): continue
        sd = LINKS / "scans" / tag; sd.mkdir(exist_ok=True)
        for suf in ("", "-wal", "-shm"):
            src = snap / f"_export_galaxy_master.db{suf}"; dst = sd / f"{tag}_galaxy_master.db{suf}"
            if src.exists() and not dst.exists(): dst.symlink_to(src)
        rc = sd / "rc.txt"
        if not rc.exists(): rc.write_text("0\n")
        s2 = LINKS / "src" / tag
        if not s2.exists(): s2.symlink_to(snap / "_export")


def use_links():
    E.SCANS = LINKS / "scans"; E.SRC = LINKS / "src"
    E.CLASS.setdefault("linuxdoom", "REF")


# ------------------------------------------------------------------ per-snapshot layer state
_CV = {}
def control_vocab():
    if "v" not in _CV:
        E.SCANS, E.SRC = ORIG_SCANS, ORIG_SRC
        _CV["v"] = E.control_vocab()
        use_links()
    return _CV["v"]


def comment_docs(prog, masker, names_exact, variant="primary"):
    funcs, att, st, al = E.attach(prog)
    ban = E.banner_set(att, al)
    return {r: d[0] for r, d in E.build_docs(funcs, att, ban, masker, variant, names_exact).items()}, funcs


def vf_sets(prog):
    d, _ = L23.extract(prog)
    for v in d.values(): v["V_raw"] = set(v["V"]); v["V"] = v["V"] - LIBC
    return d


def b_tables(prog):
    ref = load_reference("structure")
    sc = load_scan(resolve_scans([E.SCANS / prog])[0], ref.signal_columns, name=prog)
    return build(sc, ref, min_loc=3, keyword_mode="density").functions


def subset_table(t, keep_rows):
    s = copy.copy(t); idx = np.array(sorted(keep_rows), dtype=int)
    for a in ("vectors", "loc", "key", "archetype", "name", "path", "language"):
        v = getattr(t, a, None)
        if v is not None and hasattr(v, "__len__") and len(v) == len(t.loc): setattr(s, a, np.asarray(v)[idx])
    return s, idx


class Snap:
    """All layer material for one snapshot of one lineage (port side)."""
    def __init__(self, tag, keep_rows=None):
        self.tag = tag; self.funcs = E.load_functions(tag)
        self.elig = [f for f in self.funcs if f["loc"] >= E.MIN_LOC and not L23.is_test(f["file"])]
        if keep_rows is not None: self.elig = [f for f in self.elig if f["row"] in keep_rows]
        self.rows = {f["row"] for f in self.elig}


def run_lineage(lineage, smoke=False):
    use_links(); cv = control_vocab()
    snaps = snapshots(lineage)
    if smoke: snaps = snaps[:2]
    ref_funcs = E.load_functions(E.REF); rf = [f for f in ref_funcs if f["loc"] >= E.MIN_LOC]
    names_ref = E.names_of(ref_funcs)
    masker = E.make_masker(names_ref, cv)
    rdocs, _ = comment_docs(E.REF, masker, names_ref)
    rdocs_strict, _ = comment_docs(E.REF, masker, names_ref, "strict")
    rsets = vf_sets(E.REF)
    tl = b_tables(E.REF); rt = MON.to_trow(ref_funcs); rback = {v: k for k, v in rt.items()}
    rtok = MON.tokens(E.REF, rf); _TL['t'] = tl; _TL['rtok'] = set(rtok)
    head_tag = snaps[-1]["tag"]
    # ---- frozen IDF from linuxdoom + head
    hdocs, _ = comment_docs(head_tag, masker, names_ref); hsets = vf_sets(head_tag)
    idf = {}
    rr = sorted(rdocs); idf["C"] = E.fit_idf([[rdocs[r] for r in rr], list(hdocs.values())])
    for lay in ("V", "F"):
        rs = [L23.docs([rsets[r][lay]])[0] for r in sorted(rsets) if len(rsets[r][lay]) >= 3]
        hs = [L23.docs([hsets[g][lay]])[0] for g in sorted(hsets) if len(hsets[g][lay]) >= 3]
        idf[lay] = E.fit_idf([rs, hs])
    par = TwinParams(min_loc=6, ratio=0.8, fdr=0.01)
    # ---- pass 1: per snapshot raw material, real and decoy scores for pooling
    S = []
    for sp in snaps:
        tag = sp["tag"]; snap = Snap(tag); pf = snap.elig; pfall = snap.funcs
        mat = dict(meta=sp, pf=pf, pfall=pfall)
        # N
        mat["N"] = MON.layer_N(rf, pfall, "hyb"); mat["N12"] = MON.layer_N(rf, pfall, "e12")
        # T
        mat["T"] = MON.layer_T(tag, rf, pf)
        # B
        big = len(pfall) > 10000
        if not big:
            tp = b_tables(tag); rows_, dec, real, s = D.pair_draws(tl, tp, list(range(K)), par)
            mat["B_raw"] = dict(tp=tp, s=s, real=list(real), dec=[list(d) for d in dec])
        else:
            mat["B_raw"] = None
        # C (frozen IDF) and per-snapshot IDF
        pdocs, _ = comment_docs(tag, masker, names_ref); pdocs_strict, _ = comment_docs(tag, masker, names_ref, "strict")
        mat["C_docs"] = pdocs; mat["C_docs_strict"] = pdocs_strict
        sp["comment_observable_share"] = round(sum(1 for g in snap.rows if g in pdocs) / max(len(snap.rows), 1), 4)
        sp["port_eligible_nontest"] = len(snap.rows)
        prow = sorted(r for r in pdocs if r in snap.rows)
        vocab, idfv = idf["C"]
        A = E.vectorise([rdocs[r] for r in rr], vocab, idfv); Bm = E.vectorise([pdocs[g] for g in prow], vocab, idfv)
        pr, _a = E.rbh(A, Bm)
        reff = {f["row"]: f["file"] for f in ref_funcs}
        decs = []
        for k in range(K):
            dd = E.decoy_docs(rr, [rdocs[r] for r in rr], reff, 220 + k)
            Dm = E.vectorise(dd, vocab, idfv); dp, _ = E.rbh(Dm, Bm); decs.append([c for _, _, c in dp])
        mat["C_raw"] = dict(A=A, B=Bm, prow=prow, pairs=pr, real=[c for _, _, c in pr], dec=decs)
        v2, i2 = E.fit_idf([[rdocs[r] for r in rr], [pdocs[g] for g in prow]])
        A2 = E.vectorise([rdocs[r] for r in rr], v2, i2); B2 = E.vectorise([pdocs[g] for g in prow], v2, i2)
        pr2, _ = E.rbh(A2, B2)
        dec2 = []
        for k in range(K):
            dd = E.decoy_docs(rr, [rdocs[r] for r in rr], reff, 220 + k); Dm = E.vectorise(dd, v2, i2); dp, _ = E.rbh(Dm, B2)
            dec2.append([c for _, _, c in dp])
        mat["C_snap"] = dict(A=A2, B=B2, cut=E.qvalue_cutoff([c for _, _, c in pr2], dec2, 0.01))
        # V, F
        psets = vf_sets(tag)
        for lay in ("V", "F"):
            vv, ii = idf[lay]
            rrows = [r for r in sorted(rsets) if len(rsets[r][lay]) >= 3]
            prows = [g for g in sorted(psets) if len(psets[g][lay]) >= 3 and g in snap.rows]
            A = E.vectorise(L23.docs([rsets[r][lay] for r in rrows]), vv, ii); Bm = E.vectorise(L23.docs([psets[g][lay] for g in prows]), vv, ii)
            pr, _ = E.rbh(A, Bm) if len(rrows) and len(prows) else ([], 0)
            pr = [(i, j, c) for i, j, c in pr if len(rsets[rrows[i]][lay] & psets[prows[j]][lay]) >= 2]
            decs = []
            for k in range(K):
                ds, _ = L23.decoy_sets(rrows, rsets, lay, 230 + k)
                Dm = E.vectorise(L23.docs(ds), vv, ii); dp, _ = E.rbh(Dm, Bm) if len(prows) else ([], 0)
                decs.append([c for i, j, c in dp if len(ds[i] & psets[prows[j]][lay]) >= 2])
            mat[f"{lay}_raw"] = dict(A=A, B=Bm, rrows=rrows, prows=prows, pairs=pr, real=[c for _, _, c in pr], dec=decs, sets=psets)
        S.append(mat)
        print(lineage, tag, "material ok", flush=True)
    # ---- pooled cutoffs
    cuts = {}
    SB = [m for m in S if m["B_raw"]]
    if len(SB) >= 2:
        real = [x for m in SB for x in m["B_raw"]["real"]]; dec = [[x for m in SB for x in m["B_raw"]["dec"][k]] for k in range(K)]
        cuts["B"] = D.pooled_cutoff(np.array(real), [np.array(d) for d in dec], 1)
    else: cuts["B"] = None
    for lay in ("C", "V", "F"):
        real = [x for m in S for x in m[f"{lay}_raw"]["real"]]; dec = [[x for m in S for x in m[f"{lay}_raw"]["dec"][k]] for k in range(K)]
        cuts[lay] = E.qvalue_cutoff(real, dec, 0.01)
    # B observability: pooled F0 at head emits >= 5% of head eligible
    bobs = False
    if cuts["B"] is not None and cuts["B"] > 0:
        last = SB[-1]; acc = TW.accept(last["B_raw"]["s"], cuts["B"]); bobs = len(acc.q_index) >= 0.05 * len(last["pf"])
    for m in S:
        m["unobs"] = {"B"} if not m["B_raw"] else set()
    # ---- per snapshot: nominees and kept functions for every layer
    for m in S:
        m["nom"], m["kept"], m["sim"] = layer_views(m, rf, ref_funcs, rt, rback, rdocs, rsets, cuts, bobs)
        m["meta"]["nominees"] = {lay: sum(1 for f, g in m["nom"][lay].items() if m["kept"][lay](f, g)) for lay in LAYERS}
    # ---- cohorts and retention
    res = dict(lineage=lineage, snapshots=[m["meta"] for m in S], cuts=cuts, B_observable=bobs, layers={})
    for lay in LAYERS:
        res["layers"][lay] = cohort_track(S, lay, rf, rdocs, rsets, cuts, bobs)
    # sensitivities: E12 key for N; per-snapshot cutoff/IDF for C; strict masking for C
    res["sens"] = sensitivities(S, rf, rdocs, rdocs_strict, cuts, idf, masker, names_ref)
    # downsampling control
    res["downsample"] = downsample(lineage, S, rf, ref_funcs, rt, rback, rdocs, rsets, cuts, bobs, idf, masker, names_ref, tl, par) if not smoke else None
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(OUT / (f"{lineage}{'_smoke' if smoke else ''}.json"), "w"), default=str)
    return res


def layer_views(m, rf, ref_funcs, rt, rback, rdocs, rsets, cuts, bobs, pf_rows=None):
    """Returns (nominees {L: {f: g}}, kept {L: fn(f, g) -> True/False/None}, sim {L: fn(f, g) -> float or None})."""
    nom, kept, sim = {}, {}, {}
    rows_ok = (lambda g: True) if pf_rows is None else (lambda g: g in pf_rows)
    N = m["N"]; nom["N"] = {f: g for f, g in N["nom"].items() if rows_ok(g)}; kept["N"] = N["kept"]; sim["N"] = lambda f, g: None
    T = m["T"]; nom["T"] = {f: g for f, g in T["nom"].items() if rows_ok(g)}; kept["T"] = T["kept"]
    sim["T"] = lambda f, g: None
    B = m["B_raw"]
    if B and bobs:
        acc = TW.accept(B["s"], cuts["B"]); pt = MON.to_trow(m["pfall"]); pback = {v: k for k, v in pt.items()}
        nb = {}
        sub = B.get("sub_idx")
        for qi, ti in zip(acc.q_index, acc.t_index):
            tj = int(sub[int(ti)]) if sub is not None else int(ti)
            f, g = rback.get(int(qi)), pback.get(tj)
            if f is not None and g is not None and rows_ok(g): nb[f] = g
        nom["B"] = nb; tl_vec = None
        tp = B["tp"]; scale = math.sqrt(tp.vectors.shape[1])
        def kb(f, g, tp=tp, pt=pt, scale=scale):
            i, j = rt.get(f), pt.get(g)
            if i is None or j is None: return None
            return bool(float(np.linalg.norm(_TL["t"].vectors[i] - tp.vectors[j]) / scale) <= cuts["B"])
        kept["B"] = kb
    else:
        nom["B"] = {}; kept["B"] = lambda f, g: None
    sim["B"] = lambda f, g: None
    C = m["C_raw"]; cut = cuts["C"]; rr = sorted(rdocs); ri = {r: i for i, r in enumerate(rr)}; pi = {g: j for j, g in enumerate(C["prow"])}
    nom["C"] = {rr[i]: C["prow"][j] for i, j, c in C["pairs"] if cut is not None and c >= cut - 1e-12 and rows_ok(C["prow"][j])}
    def cos_c(f, g, C=C, ri=ri, pi=pi):
        if f not in ri: return None
        if g not in pi: return 0.0
        return float(C["A"][ri[f]].multiply(C["B"][pi[g]]).sum())
    kept["C"] = (lambda f, g: None) if cut is None else (lambda f, g: (None if cos_c(f, g) is None else cos_c(f, g) >= cut - 1e-12))
    sim["C"] = cos_c
    for lay in ("V", "F"):
        X = m[f"{lay}_raw"]; cut = cuts[lay]; ri2 = {r: i for i, r in enumerate(X["rrows"])}; pi2 = {g: j for j, g in enumerate(X["prows"])}
        nom[lay] = {X["rrows"][i]: X["prows"][j] for i, j, c in X["pairs"] if cut is not None and c >= cut - 1e-12 and rows_ok(X["prows"][j])}
        def cs(f, g, X=X, ri2=ri2, pi2=pi2, lay=lay):
            if f not in ri2: return None
            if g not in pi2: return 0.0
            return float(X["A"][ri2[f]].multiply(X["B"][pi2[g]]).sum())
        def kv(f, g, X=X, cs=cs, cut=cut, lay=lay):
            c = cs(f, g)
            if c is None or cut is None: return None
            return c >= cut - 1e-12 and len(rsets[f][lay] & X["sets"].get(g, {lay: set()})[lay]) >= 2
        kept[lay] = kv; sim[lay] = cs
    return nom, kept, sim


_TL = {}


def observable(lay, f, rdocs, rsets, cuts, bobs, m):
    if lay == "N": return bool(m["N"]["observable"](f))
    if lay == "T": return bool(m["T"]["observable"]) and f in _TL.get("rtok", set())
    if lay == "B": return bool(bobs)
    if lay == "C": return cuts["C"] is not None and f in rdocs
    return cuts[lay] is not None and len(rsets.get(f, {lay: set()})[lay]) >= 3


def partner(m, lay, f, need):
    votes = Counter(); who = defaultdict(list)
    for a in ANCHORS[lay]:
        g = m["nom"][a].get(f)
        if g is not None: votes[g] += 1; who[g].append(a)
    if not votes: return None, []
    top = votes.most_common()
    if len(top) > 1 and top[0][1] == top[1][1]: return None, []
    if top[0][1] < need: return None, []
    return top[0][0], who[top[0][0]]


def cohort_track(S, lay, rf, rdocs, rsets, cuts, bobs):
    m0 = S[0]; cohort = {}
    for f in rf:
        fr = f["row"]
        if not observable(lay, fr, rdocs, rsets, cuts, bobs, m0): continue
        g, who = partner(m0, lay, fr, 2)
        if g is None: continue
        cohort[fr] = dict(file=f["file"], g0=g)
    out = dict(cohort=len(cohort), snapshots=[])
    prev = {f: v["g0"] for f, v in cohort.items()}
    per_f = {f: [] for f in cohort}
    for m in S:
        if lay in m.get("unobs", ()):
            for f in cohort: per_f[f].append(-1)
            out["snapshots"].append(dict(tag=m["meta"]["tag"], age=m["meta"]["age"], unobservable=True, retention_A=None, retention_B=None, cohort=len(cohort)))
            continue
        kept = unanch = 0; same = 0; anch_mix = Counter(); sims = []
        for f in cohort:
            g, who = partner(m, lay, f, 1)
            if g is None:
                unanch += 1; per_f[f].append(None); continue
            anch_mix["+".join(sorted(who))] += 1
            k = m["kept"][lay](f, g)
            k = bool(k) if k is not None else False
            kept += k; per_f[f].append(1 if k else 0)
            same += (prev.get(f) == g); prev[f] = g
            s = m["sim"][lay](f, g)
            if s is not None: sims.append(s)
        n = len(cohort)
        reach_obs = [f["row"] for f in rf if observable(lay, f["row"], rdocs, rsets, cuts, bobs, m)]
        reach = (sum(1 for f in reach_obs if f in m["nom"][lay] and m["kept"][lay](f, m["nom"][lay][f])) / len(reach_obs)) if reach_obs and lay in m["nom"] else None
        out["snapshots"].append(dict(tag=m["meta"]["tag"], age=m["meta"]["age"], kept=kept, unanchored=unanch, cohort=n,
                                     retention_A=(kept / n if n else None), retention_B=(kept / (n - unanch) if n - unanch else None),
                                     same_partner=(same / max(n - unanch, 1)), anchor_mix=dict(anch_mix),
                                     mean_similarity=(float(np.mean(sims)) if sims else None), reach=reach))
    out["per_function"] = {str(f): dict(file=cohort[f]["file"], states=per_f[f]) for f in cohort}
    return out


def sensitivities(S, rf, rdocs, rdocs_strict, cuts, idf, masker, names_ref):
    out = {}
    # N with the E12 key: re-track with N12 as the N layer
    for m in S: m["_N_backup"] = m["N"]; m["N"] = m["N12"]; m["nom"]["N"] = m["N12"]["nom"]; m["kept"]["N"] = m["N12"]["kept"]
    out["N_e12"] = summarise(cohort_track(S, "N", rf, rdocs, {}, cuts, False))
    for m in S: m["N"] = m["_N_backup"]; m["nom"]["N"] = m["N"]["nom"]; m["kept"]["N"] = m["N"]["kept"]
    # C with per-snapshot IDF and cutoff, at the same partners
    for m in S:
        C2 = m["C_snap"]; rr = sorted(rdocs); ri = {r: i for i, r in enumerate(rr)}; pi = {g: j for j, g in enumerate(m["C_raw"]["prow"])}
        m["_kc"] = m["kept"]["C"]
        def k2(f, g, C2=C2, ri=ri, pi=pi):
            if C2["cut"] is None or f not in ri: return None
            if g not in pi: return False
            return float(C2["A"][ri[f]].multiply(C2["B"][pi[g]]).sum()) >= C2["cut"] - 1e-12
        m["kept"]["C"] = k2
    out["C_per_snapshot"] = summarise(cohort_track(S, "C", rf, rdocs, {}, cuts, False))
    for m in S: m["kept"]["C"] = m["_kc"]
    # C with strict masking (own-name subwords dropped), frozen IDF, primary pooled cutoff, same partners (R-5)
    vocab, idfv = idf["C"]; rr = sorted(rdocs_strict); ri = {r: i for i, r in enumerate(rr)}
    As = E.vectorise([rdocs_strict[r] for r in rr], vocab, idfv)
    for m in S:
        ps = m["C_docs_strict"]; prow = sorted(ps); pi = {g: j for j, g in enumerate(prow)}
        Bs = E.vectorise([ps[g] for g in prow], vocab, idfv)
        m["_kc"] = m["kept"]["C"]
        def k3(f, g, Bs=Bs, pi=pi):
            if cuts["C"] is None or f not in ri: return None
            if g not in pi: return False
            return float(As[ri[f]].multiply(Bs[pi[g]]).sum()) >= cuts["C"] - 1e-12
        m["kept"]["C"] = k3
    out["C_strict_masking"] = summarise(cohort_track(S, "C", rf, rdocs, {}, cuts, False))
    for m in S: m["kept"]["C"] = m["_kc"]
    out["not_run"] = ["E23-unchanged V (needs a second decoy pool; see R-9)"]
    return out


def summarise(tr):
    return dict(cohort=tr["cohort"], snapshots=[{k: s[k] for k in ("tag", "age", "retention_A", "retention_B")} for s in tr["snapshots"]])


def subset_material(m, keep, rf, rdocs, rsets, cuts, bobs, par):
    """Re-run every nominator on the subsampled port functions, with the lineage's fixed cutoffs and frozen IDF."""
    mm = dict(m); tag = m["meta"]["tag"]
    pfall_k = [f for f in m["pfall"] if f["row"] in keep or f["loc"] < E.MIN_LOC]
    mm["N"] = MON.layer_N(rf, pfall_k, "hyb")
    mm["T"] = MON.layer_T(tag, rf, [f for f in m["pf"] if f["row"] in keep])
    B = m["B_raw"]
    if B and bobs:
        pt = MON.to_trow(m["pfall"]); trows = [pt[g] for g in keep if g in pt]
        tsub, idx = subset_table(B["tp"], trows)
        s, qv, tv, scale = D.real_state(_TL["t"], tsub, par)
        mm["B_raw"] = dict(B, s=s, sub_idx=idx)
    for lay in ("C", "V", "F"):
        X = dict(m[f"{lay}_raw"]); js = [j for j, g in enumerate(X["prow"] if lay == "C" else X["prows"]) if g in keep]
        if not js: X["pairs"] = []; mm[f"{lay}_raw"] = X; continue
        Bs = X["B"][js]; pr, _ = E.rbh(X["A"], Bs)
        if lay == "C":
            X["pairs"] = [(i, js[j], c) for i, j, c in pr]
        else:
            prows = X["prows"]; rrows = X["rrows"]
            X["pairs"] = [(i, js[j], c) for i, j, c in pr if len(rsets[rrows[i]][lay] & X["sets"][prows[js[j]]][lay]) >= 2]
        mm[f"{lay}_raw"] = X
    return mm


def downsample(lineage, S, rf, ref_funcs, rt, rback, rdocs, rsets, cuts, bobs, idf, masker, names_ref, tl, par):
    n0 = len(S[0]["pf"]); out = []
    for d in range(10):
        rng = np.random.default_rng(240 + d); draw = []
        for m in S:
            rows = [f["row"] for f in m["pf"]]
            keep = set(rng.choice(rows, size=n0, replace=False).tolist()) if len(rows) > n0 else set(rows)
            mm = subset_material(m, keep, rf, rdocs, rsets, cuts, bobs, par)
            mm["nom"], mm["kept"], mm["sim"] = layer_views(mm, rf, ref_funcs, rt, rback, rdocs, rsets, cuts, bobs)
            draw.append(mm)
        out.append({lay: summarise(cohort_track(draw, lay, rf, rdocs, rsets, cuts, bobs)) for lay in LAYERS})
        print(lineage, "downsample", d, flush=True)
    return out


def smoke():
    make_links(); use_links()
    res = run_lineage("chocolate-doom", smoke=True)
    c = {lay: dict(cohort=v["cohort"], anchor_mix=v["snapshots"][0]["anchor_mix"]) for lay, v in res["layers"].items()}
    out = dict(snapshots=[s["tag"] for s in res["snapshots"]], B_observable=res["B_observable"], cohorts=c,
               cuts_nonempty={k: v is not None for k, v in res["cuts"].items()})
    json.dump(out, open(OUT / "smoke_counts.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "links": make_links(); print("links ok")
    elif cmd == "smoke": smoke()
    else:
        make_links(); use_links()
        for lin in sys.argv[2:]: run_lineage(lin); print(lin, "done", flush=True)
