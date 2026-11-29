"""E19 M8 names-free, step 2: the fingerprint channel F recomputed on the identifier-normalised scans (and, as a pipeline control, on the unchanged re-scans).
F0 and F1c twins against chocolate-doom at E12's registered setting (FDR 0.01, ratio 0.8, pooled K = 25, both directions, strictly one-to-one), by calling gene-view's
build_subsystem_map_ladder.fingerprint_pairs, the function that produced the cached lists E19 reads, with the scan root switched to the re-scans.
The twin search runs in the re-scan's own row space; rows are mapped back to the ORIGINAL scan's table rows by (file path, start line), a key that normalisation cannot change (it preserves line numbers);
a pair with an unaligned row is dropped and counted. Output <NF>/f_emit/<mode>/<port>__chocolate-doom.json = {"F0": [[orig_port_row, orig_ref_row, score]], "F1c": [...], "stats": {...}} in the original row space.
Stats: alignment coverage of the port's and the reference's table rows, share of aligned rows whose portable-lens vector is bit-identical to the original scan's, median absolute vector change, and (for ctl) the
overlap with the cached gene-view lists. Usage (e11 venv): python e19_nf_f.py <mode: ctl|nf> <port>"""
import sys, json, sqlite3
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e19_ids as I   # puts gene-view/measure, the scanner and e7-three-trees on the path
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/gene-view/followups/seed-and-extend")
import build_subsystem_map_ladder as B
from structural_fingerprint.reference import load_reference
from structural_fingerprint.scan_io import load_scan
L = B.L; NF = Path("/srv/storage_16tb/projects/doom-e7-work/e19-namesfree"); ORIG = Path(L.SC); GV = Path("/srv/storage_16tb/projects/doom-e7-work/gene-view"); REF = "chocolate-doom"

def row_keys(db):
    """(file path, start line) of every row of the min_loc 3 function table, in table order (mirrors scan_io.load_scan + fingerprint.build)"""
    sc = load_scan(Path(db), load_reference("portable").signal_columns); keep = sc.loc >= 3; fid = sc.func_id[keep]; paths = np.asarray(sc.func_path, dtype=object)[keep]
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True); sl = dict(con.execute("SELECT id, start_line FROM function_data")); con.close()
    return [(str(p), sl.get(int(f))) for p, f in zip(paths, fid)]

def align(orig_keys, new_keys):
    """{new row: orig row} for keys that occur exactly once in each list"""
    from collections import Counter
    co, cn = Counter(orig_keys), Counter(new_keys); o = {k: r for r, k in enumerate(orig_keys) if co[k] == 1 and k[1] is not None}
    return {r: o[k] for r, k in enumerate(new_keys) if cn[k] == 1 and k in o}

def db_of(root, name): return next(Path(root / name).glob("*_galaxy_master.db"))

def tables_under(root, name, preset):
    L.SC = Path(root); L._REF.clear()
    try: return L.tables(name, preset)[0]
    finally: L.SC = ORIG; L._REF.clear()

def main():
    mode, port = sys.argv[1:3]; root = NF / "scans" / mode; out = NF / "f_emit" / mode; out.mkdir(parents=True, exist_ok=True)
    stats = dict(mode=mode, port=port)
    amap = {}
    for nm in (port, REF):
        ok = row_keys(db_of(ORIG, nm)); nk = row_keys(db_of(root, nm)); a = align(ok, nk); amap[nm] = a
        stats[f"{nm}_orig_rows"] = len(ok); stats[f"{nm}_new_rows"] = len(nk); stats[f"{nm}_aligned_rows"] = len(a); stats[f"{nm}_orig_rows_covered"] = len(set(a.values())) / max(len(ok), 1)
        t0 = tables_under(ORIG, nm, "P"); t1 = tables_under(root, nm, "P"); r_new = np.array(list(a.keys())); r_old = np.array([a[r] for r in r_new])
        d = np.abs(t0.vectors[r_old].astype(np.float64) - t1.vectors[r_new].astype(np.float64)).max(axis=1)
        stats[f"{nm}_share_vectors_identical"] = float((d == 0).mean()); stats[f"{nm}_median_max_abs_vector_change"] = float(np.median(d)); stats[f"{nm}_loc_changed"] = int((t0.loc[r_old] != t1.loc[r_new]).sum())
    res = {}
    # twin search in the re-scan's row space (scan root switched for the call)
    L.SC = Path(root); L._REF.clear()
    try:
        for preset in ("F0", "F1c"):
            pairs = B.fingerprint_pairs(port, REF, preset); keep = [(amap[port].get(a), amap[REF].get(b), s) for a, b, s in pairs]
            res[preset] = [[int(a), int(b), round(float(s), 4)] for a, b, s in keep if a is not None and b is not None]
            stats[f"{preset}_emitted_new_space"] = len(pairs); stats[f"{preset}_dropped_unaligned"] = sum(1 for a, b, _ in keep if a is None or b is None)
    finally: L.SC = ORIG; L._REF.clear()
    cached = json.load(open(GV / f"{port}__{REF}.json"))
    for preset in ("F0", "F1c"):
        c = {(a, b) for a, b, _ in cached[preset]}; n = {(a, b) for a, b, _ in res[preset]}
        stats[f"{preset}_cached"] = len(c); stats[f"{preset}_this_run"] = len(n); stats[f"{preset}_overlap_with_cached"] = len(c & n); stats[f"{preset}_only_cached"] = len(c - n); stats[f"{preset}_only_this_run"] = len(n - c)
    json.dump(dict(F0=res["F0"], F1c=res["F1c"], stats=stats), open(out / f"{port}__{REF}.json", "w"), separators=(",", ":"))
    print(json.dumps(stats), flush=True)
if __name__ == "__main__": main()
