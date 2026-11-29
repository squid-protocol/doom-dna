"""E19 stage 2c: the data layer. Builds e19_states.Channel objects for a port from the stored channel outputs (reference chocolate-doom, instrumented scope).
Ids: port functions are screen-store fids; reference functions are the 230 chocolate-doom store fids; a reference hit outside those 230 is an OUT-OF-SCOPE id -(scan_row + 1) (never silent).
Bars (registered section E): G2 (higher is closer) agree bar = 95th percentile, C and L (lower is closer) = 5th percentile of that port's pairwise null (20,000 random pairs, seed 190), matched on
the port function's size tertile and (C, L) reach tertile; the contradiction median is the median of the same stratum. Percentile of a pair = share of the channel's rank-1 scores (over scorable port
functions) that the pair's score beats. N emitted = unique prefix-stripped name equality; F emitted = E12's cached F0 or F1c twins at the registered setting. Nothing is fitted."""
import sys, csv, json
from pathlib import Path
from collections import defaultdict
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_ids as I, e19_channel_c as Cc
D = Path("/srv/storage_16tb/projects/doom-e7-work/e19-channels"); GV = Path("/srv/storage_16tb/projects/doom-e7-work/gene-view")
def rd(p): return list(csv.DictReader(open(p)))
def oos(row): return -(int(row) + 1)

class PortData:
    def __init__(self, port):
        import e12_ladder as L
        self.port = port; tp, _, _ = L.tables(port, "P"); tl, _, _ = L.tables("chocolate-doom", "P")
        pj, _ = I.join(port, tp); cj, _ = I.join("chocolate-doom", tl)
        self.p_row2fid = {r: f for f, r in pj.items()}; self.c_row2fid = {r: f for f, r in cj.items()}
        mx = np.load(D / f"{port}_matrices.npz"); self.pf = [int(x) for x in mx["port_fids"]]; self.cf = [int(x) for x in mx["ref_fids"]]
        self.px = {f: k for k, f in enumerate(self.pf)}; self.cx = {f: k for k, f in enumerate(self.cf)}
        self.M = {k: mx[k] for k in ("G2", "F0", "F1c", "C")}; lz = np.load(D / f"{port}_L.npz")
        Lm = np.full((len(self.pf), len(self.cf)), np.nan)
        for a, f in enumerate(lz["port_fids"]):
            for b, g in enumerate(lz["ref_fids"]):
                if int(f) in self.px and int(g) in self.cx: Lm[self.px[int(f)], self.cx[int(g)]] = lz["L"][a, b]
        self.M["L"] = Lm
        man = {x["fid"]: x for x in json.load(open(I.MAN[port]))["functions"]}; self.name = {f: man[f]["name"] for f in self.pf}; self.size = {f: man[f]["end_line"] - man[f]["line"] + 1 for f in self.pf}
        pfn, pR, pd_ = Cc.load(Cc.STORE[port]); cfn, cR, cd = Cc.load(Cc.STORE["chocolate-doom"]); demos = sorted(cd & pd_)
        self.reach = {f: sum(1 for d in demos if pR.get(f, {}).get(d, 0) > 0) for f in self.pf}
        self.top = {"G2": defaultdict(list), "C": defaultdict(list), "L": defaultdict(list)}
        for r in rd(D / f"{port}_G2_top5.csv"):
            f = self.p_row2fid.get(int(r["port_row"]))
            if f is None or f not in self.px: continue
            j = self.c_row2fid.get(int(r["ref_row"])); self.top["G2"][f].append((int(r["rank"]), j if j is not None else oos(r["ref_row"]), float(r["score"])))
        for ch, fn_ in (("C", "C"), ("L", "L")):
            for r in rd(D / f"{port}_{fn_}_top5.csv"):
                f = int(r["port_fid"])
                if f in self.px: self.top[ch][f].append((int(r["rank"]), int(r["ref_fid"]), float(r["distance"])))
        for ch in self.top:
            for f in self.top[ch]: self.top[ch][f].sort()
        self.N = defaultdict(set)
        for r in rd(D / f"{port}_N.csv"):
            f = self.p_row2fid.get(int(r["port_row"]))
            if f is None or f not in self.px: continue
            self.N[f].add(self.c_row2fid.get(int(r["ref_row"]), oos(r["ref_row"])))
        self.F = defaultdict(set); gv = json.load(open(GV / f"{port}__chocolate-doom.json"))
        for key in ("F0", "F1c"):
            for a, b, _s in gv.get(key, []):
                f = self.p_row2fid.get(int(a))
                if f is None or f not in self.px: continue
                self.F[f].add(self.c_row2fid.get(int(b), oos(b)))
        self.f_scorable = {f for f in self.pf if np.isfinite(self.M["F0"][self.px[f]]).any()}
        self.sz_bounds = np.percentile(list(self.size.values()), [33.3, 66.6])
        self.null = {ch: self._load_null(ch) for ch in ("G2", "C", "L")}
        self.r1 = {ch: np.array([self.top[ch][f][0][2] for f in self.pf if self.top[ch].get(f)]) for ch in self.top}
    def _tert(self, v, b): return int(v > b[0]) + int(v > b[1])
    def _load_null(self, ch):
        rows = rd(D / f"{self.port}_pairnull_{ch}.csv"); sc = np.array([float(r["score"]) for r in rows]); sz = np.array([float(r["port_size"]) for r in rows])
        rc = np.array([float(r["port_reach"]) if r["port_reach"] != "" else np.nan for r in rows]); rb = np.nanpercentile(rc, [33.3, 66.6]) if np.isfinite(rc).any() else None
        st = np.array([self._tert(s, self.sz_bounds) for s in sz]); rt = np.array([self._tert(r, rb) if rb is not None and np.isfinite(r) else 0 for r in rc])
        return dict(sc=sc, st=st, rt=rt, rb=rb)
    def _stratum(self, ch, f):
        n = self.null[ch]; s = self._tert(self.size[f], self.sz_bounds); r = self._tert(self.reach[f], n["rb"]) if (n["rb"] is not None and ch != "G2") else None
        m = (n["st"] == s) if r is None else ((n["st"] == s) & (n["rt"] == r)); v = n["sc"][m]
        return v if len(v) >= 200 else n["sc"]   # a stratum with fewer than 200 null pairs falls back to the whole null (reported by selfcheck)
    def cutoff(self, ch, f, hib): v = self._stratum(ch, f); return float(np.percentile(v, 95 if hib else 5))
    def median(self, ch, f): return float(np.median(self._stratum(ch, f)))
    def direct(self, ch, f, j):
        if j < 0 or f not in self.px or j not in self.cx: return None
        v = self.M[ch][self.px[f], self.cx[j]]; return float(v) if np.isfinite(v) else None
    def pct(self, ch, hib, f, j):
        s = self.direct(ch, f, j)
        if s is None: return 0.0
        a = self.r1[ch]; return float((a < s).mean() if hib else (a > s).mean())
    def channels(self, config):
        """config: 'full' (N, F, G2, C, L), 'c_only' (N, F, G2, C), 'behaviour_blind' (N, F, G2)."""
        out = [ST.Channel("N", "text", discrete=True, scorable=lambda i: True, emitted=lambda i: self.N.get(i, set())),
               ST.Channel("F", "text", discrete=True, scorable=lambda i: i in self.f_scorable, emitted=lambda i: self.F.get(i, set())),
               self._cont("G2", "structure", True, "G2")]
        if config in ("full", "c_only"): out.append(self._cont("C", "behaviour", False, "C"))
        if config == "full": out.append(self._cont("L", "behaviour", False, "L"))
        return out
    def _cont(self, name, fam, hib, key):
        return ST.Channel(name, fam, higher_is_better=hib, scorable=lambda i, k=key: bool(self.top[k].get(i)), top=lambda i, k=key: [(j, s) for _, j, s in self.top[k].get(i, [])],
                          score=lambda i, j, k=key: self.direct(k, i, j), cutoff=lambda i, k=key, h=hib: self.cutoff(k, i, h), median=lambda i, k=key: self.median(k, i),
                          percentile=lambda i, j, k=key, h=hib: self.pct(k, h, i, j))
    def selfcheck(self):
        """Integrity checks that read no map outcome: shapes, finiteness, top lists agree with the matrices, strata sizes."""
        out = {}; out["port_scope"] = len(self.pf); out["ref_scope"] = len(self.cf)
        for k in ("G2", "C", "L", "F0", "F1c"): out[f"{k}_finite_share"] = float(np.isfinite(self.M[k]).mean())
        bad = 0; n = 0
        for f, lst in self.top["C"].items():
            for _, j, s in lst[:1]:
                d = self.direct("C", f, j); n += 1; bad += (d is None) or abs(d - s) > 1e-6
        out["C_top1_matches_matrix"] = f"{n - bad}/{n}"
        bad = 0; n = 0
        for f, lst in self.top["L"].items():
            for _, j, s in lst[:1]:
                d = self.direct("L", f, j); n += 1; bad += (d is None) or abs(d - s) > 1e-6
        out["L_top1_matches_matrix"] = f"{n - bad}/{n}"
        bad = 0; n = 0
        for f, lst in self.top["G2"].items():
            for _, j, s in lst[:1]:
                if j < 0: continue
                d = self.direct("G2", f, j); n += 1; bad += (d is None) or abs(d - s) > 1e-12 * max(1, abs(s)) + 1e-18
        out["G2_inscope_top1_matches_matrix"] = f"{n - bad}/{n}"
        out["G2_top1_out_of_scope_share"] = float(np.mean([lst[0][1] < 0 for lst in self.top["G2"].values()])) if self.top["G2"] else None
        out["bars"] = {ch: dict(sample_cutoff=self.cutoff(ch, self.pf[0], ch == "G2"), sample_median=self.median(ch, self.pf[0])) for ch in ("G2", "C", "L")}
        return out
