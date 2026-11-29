"""DOOM-E22 layer monitor (registered: preregistration/E22_LAYER_MONITOR.md section E, Amendment 1).
Per program P, for every eligible linuxdoom function f: each layer's own nominee (passing its own cutoff), the chosen
partner g*, every layer's state at g* (kept / changed / conflict / unobservable), kinds of pair, strict
leave-one-layer-out rows, the shuffled-anchor and harder nulls. Run under both name keys (hyb = Amendment 1 primary
together with e12 = registered key; verdicts need both).

Implementation choices fixed at freeze (before any run; recorded here):
* F-1 Layer B: F0 preset (structure lens, density), linuxdoom-to-P direction, TwinParams(min_loc=6, ratio=0.8, fdr=0.01),
  25 decoy seeds (0..24), E12 pooled q-value cutoff (+1). B's nominee = f's accepted twin. Distance at (f, g) =
  euclidean / sqrt(dim) on the F0 vectors, kept if <= cutoff or an exact-clone key match with f.loc >= 12.
  B unobservable for P if the accepted twins are < 5% of P's eligible functions.
* F-2 Layer T: e7_arbiter tokens and shingles; nominee = arbiter best match with sim >= 0.6; at (f, g) Jaccard >= 0.6.
  T unobservable for TR and RW programs and for functions with no tokens.
* F-3 Layer C: documents, cutoff and emitted pairs from the frozen comment arm (WORK/docs, summary, pairs CSVs);
  cosine at (f, g) recomputed with the same TF-IDF fit (IDF depends on the document set only). g without a document
  has cosine 0 (C changed).
* F-4 Layer W: call edges from fcall_data. Neighbour anchors (primary): B and C nominees agree, or T nominee with
  Jaccard >= 0.9; sensitivity W_N adds the N nominee. Statistic = conserved anchored callers + callees / anchored
  neighbours (>= 3 needed). Null: directed degree-preserving edge swaps (10 per edge), 100 draws if P has <= 3000
  functions else 25, seed 222+k; null values pooled per program within quartile bins of f's total degree; kept if the
  observed value is strictly above the bin's 95th percentile.
* F-5 States: kept if the layer passes at g*; else conflict if its nominee exists and differs from g*; else changed if
  observable; else unobservable. For kinds of pair, conflict counts as changed.
* F-6 Strict rows for layer L: g* nominated by at least 2 layers other than L.
* F-7 Feasibility stated before the run: in TR programs T is unobservable (cross-language), B is unobservable wherever
  F0 emits < 5% (all TR programs in E12), and W's primary anchors need B+C or T, so W is unobservable too. Strict rows
  for C therefore need two nominators other than C and only N can nominate: M1 (a) and (b) are UNSCORABLE by
  construction. Reported as unscorable. Descriptive TR table (defined now): at N's partner, the kept share of C and of
  W_N (wiring with name anchors), per key.
usage: python3 -I e22_monitor.py smoke | run [prog ...]
"""
import csv, json, math, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, "/srv/storage_16tb/projects/structural-fingerprint-scanner/src")
import e22_comments as E
import e22_names as NM
import e7_arbiter as AR
import e7_draws as D
from structural_fingerprint import twins as TW
from structural_fingerprint.fingerprint import build
from structural_fingerprint.reference import load_reference
from structural_fingerprint.scan_io import load_scan, resolve_scans
from structural_fingerprint.twins import TwinParams

OUT = HERE.parent / "results" / "e22" / "monitor"
SL = E.VF + E.BF + E.RA
CROSS = set(E.TR) | {"room4doom", "rust-doom"}
MONITOR_PROGS = ["chocolate-doom"] + SL + E.TR + ["room4doom", "rust-doom"] + E.UN + E.SA
LAYERS = ["N", "T", "B", "W", "C"]


def to_trow(funcs):
    m, k = {}, 0
    for f in funcs:
        if f["loc"] >= 3: m[f["row"]] = k; k += 1
    return m


# ------------------------------------------------------------------ layer B
def layer_B(prog, rf, pf):
    ref = load_reference("structure")
    def tab(p):
        sc = load_scan(resolve_scans([E.SCANS / p])[0], ref.signal_columns, name=p)
        return build(sc, ref, min_loc=3, keyword_mode="density").functions
    tl, tp = tab(E.REF), tab(prog)
    par = TwinParams(min_loc=6, ratio=0.8, fdr=0.01)
    rows, dec, real, s = D.pair_draws(tl, tp, list(range(25)), par)
    cut = D.pooled_cutoff(real, dec, 1)
    acc = TW.accept(s, cut)
    rt, pt = to_trow(rf), to_trow(pf)
    rback = {v: k for k, v in rt.items()}; pback = {v: k for k, v in pt.items()}
    nom = {}
    for qi, ti in zip(acc.q_index, acc.t_index):
        f, g = rback.get(int(qi)), pback.get(int(ti))
        if f is not None and g is not None: nom[f] = g
    elig_p = sum(1 for f in pf if f["loc"] >= 6)
    observable = len(nom) >= 0.05 * elig_p
    scale = math.sqrt(tl.vectors.shape[1])
    def kept(f, g):
        i, j = rt.get(f), pt.get(g)
        if i is None or j is None: return None
        if tl.key[i] == tp.key[j] and tl.loc[i] >= 12: return True
        return float(np.linalg.norm(tl.vectors[i] - tp.vectors[j]) / scale) <= cut
    return dict(nom=nom, observable=observable, kept=kept, cutoff=cut, accepted=len(nom), elig=elig_p)


# ------------------------------------------------------------------ layer T
def tokens(prog, funcs):
    cache, out = {}, {}
    for f in funcs:
        lines = AR.read_lines(E.SRC / prog, f["file"], cache)
        if lines is None or f["start"] < 1: continue
        t = AR.tokenize_body("\n".join(lines[f["start"] - 1: f["start"] - 1 + max(f["loc"], 1)]), f["file"], f["name"])
        if t: out[f["row"]] = t
    return out


def layer_T(prog, rf, pf):
    if prog in CROSS: return dict(observable=False, nom={}, kept=lambda f, g: None, nom90={})
    tr, tp = tokens(E.REF, rf), tokens(prog, pf)
    rrows = [f["row"] for f in rf if f["row"] in tr]; prows = [f["row"] for f in pf if f["row"] in tp]
    res = AR.match([AR.Func("", "", 0, tr[r]) for r in rrows], [AR.Func("", "", 0, tp[r]) for r in prows])
    nom, nom90 = {}, {}
    for r, x in zip(rrows, res):
        if x["j"] >= 0 and x["sim"] >= 0.6: nom[r] = prows[x["j"]]
        if x["j"] >= 0 and x["sim"] >= 0.9: nom90[r] = prows[x["j"]]
    sh_r = {r: AR.shingle_array(tr[r]) for r in rrows}; sh_cache = {}
    def kept(f, g):
        if f not in tr or g not in tp: return None
        if g not in sh_cache: sh_cache[g] = AR.shingle_array(tp[g])
        return AR.jaccard(sh_r[f], sh_cache[g]) >= 0.6
    return dict(observable=True, nom=nom, kept=kept, nom90=nom90)


# ------------------------------------------------------------------ layer C
def layer_C(prog):
    summ = json.load(open(E.OUT / f"summary_{prog}.json")); cut = summ["primary"]["cutoff"]
    docs = json.load(open(E.WORK / "docs" / f"{prog}_primary.json"))
    rd = {int(k): v[0] for k, v in docs["ref"].items()}; pd_ = {int(k): v[0] for k, v in docs["port"].items()}
    nom = {}
    for p in csv.DictReader(open(E.OUT / f"pairs_{prog}_primary.csv")):
        if p["ref_program"] == E.REF: nom[int(p["ref_row"])] = int(p["port_row"])
    rr, pr = sorted(rd), sorted(pd_)
    vocab, idf = E.fit_idf([[rd[r] for r in rr], [pd_[r] for r in pr]])
    A = E.vectorise([rd[r] for r in rr], vocab, idf); B = E.vectorise([pd_[r] for r in pr], vocab, idf)
    ri = {r: i for i, r in enumerate(rr)}; pi = {r: i for i, r in enumerate(pr)}
    def kept(f, g):
        if cut is None or f not in ri: return None
        if g not in pi: return False
        return float(A[ri[f]].multiply(B[pi[g]]).sum()) >= cut - 1e-12
    return dict(observable=cut is not None, nom=nom, kept=kept, cutoff=cut)


# ------------------------------------------------------------------ layer N
def layer_N(rf, pf, variant):
    ref = [(f["row"], f["name"]) for f in rf]; port = [(f["row"], f["name"]) for f in pf if f["loc"] >= 6]
    rl = {f["row"]: f["loc"] for f in rf}; pl = {f["row"]: f["loc"] for f in pf}
    part = NM.hyb_partners(ref, port, rl, pl)
    kc = Counter(NM.key_e12(n) for _, n in ref)
    usable = NM.build_index(ref)
    pname = {f["row"]: f["name"] for f in pf}; rname = dict(ref)
    has_exact = {f for f, (g, how) in part.items() if how in ("exact", "ambiguous") and NM.key_e12(rname[f])}
    nom, amb = {}, set()
    for f, (g, how) in part.items():
        if variant == "e12" and how not in ("exact",) and not (how == "ambiguous" and f in has_exact): continue
        if how == "ambiguous": amb.add(f)
        elif g is not None and how in ("exact", "stem"): nom[f] = g
    def observable(f):
        if f in amb: return False
        k = NM.key_e12(rname[f]); e12_ok = bool(k and kc[k] == 1)
        return e12_ok if variant == "e12" else (e12_ok or f in usable)
    def kept(f, g):
        if not observable(f): return None
        a, b = NM.key_e12(rname[f]), NM.key_e12(pname.get(g, ""))
        if a and b and a == b: return True
        if variant == "e12": return False
        if f in has_exact or f not in usable: return False
        pf_, pg = NM.split_prefix(rname[f])[0], NM.split_prefix(pname.get(g, ""))[0]
        return NM.stem(pname.get(g, "")) == usable[f] and not (pf_ and pg and pf_ != pg)
    return dict(nom=nom, kept=kept, observable=observable, ambiguous=len(amb))


# ------------------------------------------------------------------ layer W
def call_graph(prog, funcs):
    db = E.SCANS / prog / f"{prog}_galaxy_master.db"
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    edges = con.execute("SELECT src_func_id, dst_func_id FROM fcall_data WHERE src_func_id IS NOT NULL AND dst_func_id IS NOT NULL").fetchall()
    con.close()
    fid2row = {f["fid"]: f["row"] for f in funcs}
    E2 = {(fid2row[a], fid2row[b]) for a, b in edges if a in fid2row and b in fid2row and a != b}
    return sorted(E2)


def adj(edges):
    out, inn = defaultdict(set), defaultdict(set)
    for a, b in edges: out[a].add(b); inn[b].add(a)
    return out, inn


def rewire(edges, rng, swaps_per_edge=10):
    e = list(edges); S = set(e); n = len(e)
    if n < 2: return e
    for _ in range(swaps_per_edge * n):
        i, j = rng.integers(0, n, 2)
        (a, b), (c, d) = e[i], e[j]
        if a == d or c == b or (a, d) in S or (c, b) in S: continue
        S.discard((a, b)); S.discard((c, d)); S.add((a, d)); S.add((c, b)); e[i] = (a, d); e[j] = (c, b)
    return e


def w_stat(f, g, r_out, r_in, p_out, p_in, anchor):
    hits = tot = 0
    for h in r_in.get(f, ()):
        a = anchor.get(h)
        if a is not None: tot += 1; hits += a in p_in.get(g, ())
    for h in r_out.get(f, ()):
        a = anchor.get(h)
        if a is not None: tot += 1; hits += a in p_out.get(g, ())
    return (hits / tot if tot else None), tot


# ------------------------------------------------------------------ monitor
def monitor(prog, smoke=False):
    rf_all = E.load_functions(E.REF); pf = E.load_functions(prog)
    rf = [f for f in rf_all if f["loc"] >= 6]
    eligible_p = {f["row"] for f in pf if f["loc"] >= 6}
    Bl = layer_B(prog, rf_all, pf); Tl = layer_T(prog, rf, [f for f in pf if f["loc"] >= 6]); Cl = layer_C(prog)
    r_out, r_in = adj(call_graph(E.REF, rf_all)); p_edges = call_graph(prog, pf); p_out, p_in = adj(p_edges)
    nW = 100 if len(pf) <= 3000 else 25
    draws = [adj(rewire(p_edges, np.random.default_rng(222 + k))) for k in range(nW)]
    file_of = {f["row"]: f["file"] for f in pf}; ploc = {f["row"]: f["loc"] for f in pf}
    result = {}
    for variant in ("hyb", "e12"):
        Nl = layer_N(rf, pf, variant)
        noms = {"N": Nl["nom"], "T": Tl["nom"], "B": Bl["nom"] if Bl["observable"] else {}, "C": Cl["nom"] if Cl["observable"] else {}}
        anchorP = {h: Bl["nom"][h] for h in Bl["nom"] if Cl["nom"].get(h) == Bl["nom"][h]} if Bl["observable"] else {}
        for h, g in Tl.get("nom90", {}).items(): anchorP.setdefault(h, g)
        anchorN = dict(anchorP); [anchorN.setdefault(h, g) for h, g in Nl["nom"].items()]
        rows = []
        for f in rf:
            fr = f["row"]
            votes = Counter(); who = defaultdict(list)
            for L, m in noms.items():
                g = m.get(fr)
                if g is not None and g in eligible_p: votes[g] += 1; who[g].append(L)
            row = dict(program=prog, key=variant, ref_row=fr, ref_name=f["name"])
            if not votes:
                row["anchor"] = "unanchored"; rows.append(row); continue
            top = votes.most_common()
            if len(top) > 1 and top[0][1] == top[1][1]:
                row["anchor"] = "ambiguous"; rows.append(row); continue
            g = top[0][0]; row.update(anchor="ok", g=g, port_name=next(x["name"] for x in pf if x["row"] == g),
                                     nominators="+".join(sorted(who[g])), n_nom=len(who[g]),
                                     second=(top[1][0] if len(top) > 1 else None))
            for L, Lx in (("N", Nl), ("T", Tl), ("B", Bl), ("C", Cl)):
                obs = Lx["observable"] if L != "N" else Lx["observable"](fr)
                if L == "B" and not Bl["observable"]: obs = False
                k = Lx["kept"](fr, g) if obs else None
                nomL = noms[L].get(fr)
                if k: st = "kept"
                elif nomL is not None and nomL != g: st = "conflict"
                elif k is None: st = "unobservable"
                else: st = "changed"
                row[L] = st
            for tag, anc in (("W", anchorP), ("W_N", anchorN)):
                v, tot = w_stat(fr, g, r_out, r_in, p_out, p_in, anc)
                row[tag + "_obs"] = v; row[tag + "_tot"] = tot
                if tot >= 3:
                    row[tag + "_null"] = [w_stat(fr, g, r_out, r_in, o, i, anc)[0] for o, i in draws]
            rows.append(row)
        # W cutoff per degree quartile (pooled null)
        for tag in ("W", "W_N"):
            obs_rows = [r for r in rows if r.get(tag + "_tot", 0) >= 3]
            deg = {r["ref_row"]: len(r_out.get(r["ref_row"], ())) + len(r_in.get(r["ref_row"], ())) for r in obs_rows}
            qs = np.quantile(list(deg.values()), [0.25, 0.5, 0.75]) if deg else []
            def bin_of(fr): return int(np.searchsorted(qs, deg[fr], side="right")) if len(qs) else 0
            pooled = defaultdict(list)
            for r in obs_rows: pooled[bin_of(r["ref_row"])] += [x for x in r[tag + "_null"] if x is not None]
            p95 = {b: float(np.percentile(v, 95)) if v else 1.0 for b, v in pooled.items()}
            for r in rows:
                if r.get("anchor") != "ok": continue
                if r.get(tag + "_tot", 0) >= 3: r[tag] = "kept" if r[tag + "_obs"] > p95[bin_of(r["ref_row"])] else "changed"
                else: r[tag] = "unobservable"
                r.pop(tag + "_null", None)
        for r in rows:
            if r.get("anchor") == "ok": r["kind"] = kind_of(r, prog)
        result[variant] = dict(rows=rows, null=nulls(rows, Nl, Tl, Bl, Cl, file_of, ploc, eligible_p))
    meta = dict(program=prog, cls=E.CLASS[prog], B_observable=Bl["observable"], B_accepted=Bl["accepted"], B_cutoff=Bl["cutoff"],
                elig_p=Bl["elig"], T_observable=Tl["observable"], C_observable=Cl["observable"], C_cutoff=Cl["cutoff"],
                rewire_draws=nW, p_edges=len(p_edges))
    return meta, result


def kind_of(r, prog):
    s = {L: ("changed" if r.get(L) == "conflict" else r.get(L)) for L in LAYERS}
    obs = [L for L in LAYERS if s[L] in ("kept", "changed")]
    if len(obs) < 2: return "too_thin"
    if len(obs) >= 3 and all(s[L] == "kept" for L in obs): return "full_twin"
    others = lambda ex: [L for L in obs if L not in ex]
    if s["N"] == "kept" and s["C"] == "kept" and all(s[L] == "changed" for L in others(("N", "C"))) and any(s[L] == "changed" for L in ("T", "B", "W")):
        return "annotated_namesake"
    if s["N"] == "kept" and all(s[L] == "changed" for L in others(("N",))) and others(("N",)):
        return "namesake"
    if s["N"] == "changed" and (s["T"] == "kept" or s["B"] == "kept"): return "disguised_copy"
    if prog in E.TR and s["N"] == "kept" and s["W"] == "kept" and (s["B"] != "kept" or s["C"] != "kept"): return "translated_twin"
    if s["N"] == "kept" and s["B"] == "kept" and s["W"] == "changed": return "reshaped_twin"
    return "other"


def nulls(rows, Nl, Tl, Bl, Cl, file_of, ploc, eligible_p):
    ok = [r for r in rows if r.get("anchor") == "ok"]
    if not ok: return {}
    locs = sorted(ploc[r["g"]] for r in ok); dec = np.quantile(locs, np.linspace(0.1, 0.9, 9))
    band = lambda g: int(np.searchsorted(dec, ploc[g], side="right"))
    layers = {"N": Nl, "T": Tl, "B": Bl, "C": Cl}
    def kept_share(pairs):
        out = {}
        for L, Lx in layers.items():
            if L == "B" and not Bl["observable"]: continue
            v = [Lx["kept"](f, g) for f, g in pairs]
            if L == "N": v = [x if Nl["observable"](f) else None for x, (f, _) in zip(v, pairs)]
            v = [x for x in v if x is not None]
            out[L] = (sum(v) / len(v)) if v else None
        return out
    real = kept_share([(r["ref_row"], r["g"]) for r in ok])
    rng = np.random.default_rng(223); shuf = defaultdict(list)
    byband = defaultdict(list)
    for r in ok: byband[band(r["g"])].append(r)
    for _ in range(25):
        pairs = []
        for b, rs in byband.items():
            gs = [r["g"] for r in rs]; rng.shuffle(gs); pairs += [(r["ref_row"], g) for r, g in zip(rs, gs)]
        for L, v in kept_share(pairs).items(): shuf[L].append(v)
    byfile = defaultdict(list)
    for g in eligible_p: byfile[file_of[g]].append(g)
    hard = []
    for r in ok:
        alt = r.get("second")
        if alt is None:
            c = [x for x in byfile[file_of[r["g"]]] if x != r["g"]]
            alt = c[int(rng.integers(0, len(c)))] if c else None
        if alt is not None: hard.append((r["ref_row"], alt))
    return dict(real=real, shuffled_mean={L: (float(np.mean([x for x in v if x is not None])) if any(x is not None for x in v) else None) for L, v in shuf.items()},
                harder=kept_share(hard), n=len(ok))


def write(prog, meta, result):
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["program", "key", "ref_row", "ref_name", "anchor", "g", "port_name", "nominators", "n_nom", "N", "T", "B", "W", "W_N", "C", "kind", "W_obs", "W_tot", "W_N_obs", "W_N_tot"]
    with open(OUT / f"profile_{prog}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for v in result.values(): w.writerows(v["rows"])
    summ = dict(meta)
    for k, v in result.items():
        rows = v["rows"]; ok = [r for r in rows if r.get("anchor") == "ok"]
        summ[k] = dict(anchor=dict(Counter(r.get("anchor") for r in rows)), kinds=dict(Counter(r["kind"] for r in ok)),
                       states={L: dict(Counter(r.get(L) for r in ok)) for L in LAYERS + ["W_N"]},
                       sources=dict(Counter(r["nominators"] for r in ok)), null=v["null"])
    json.dump(summ, open(OUT / f"summary_{prog}.json", "w"), indent=1, default=str)
    return summ


def smoke():
    meta, result = monitor("chocolate-doom")
    s = write("chocolate-doom", meta, result)
    c = {k: dict(anchor=s[k]["anchor"], sources_top=dict(Counter(s[k]["sources"]).most_common(5))) for k in ("hyb", "e12")}
    print(json.dumps(dict(meta=meta, counts=c), indent=1, default=str))


if __name__ == "__main__":
    if sys.argv[1] == "smoke": smoke()
    else:
        for p in (sys.argv[2:] or MONITOR_PROGS):
            meta, res = monitor(p); s = write(p, meta, res); print(p, "done", s["hyb"]["anchor"], flush=True)
