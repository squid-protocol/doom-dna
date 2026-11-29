"""E19 M6 pilot, stage A (e11 venv): sampling, candidate sets, calibration items, raw bodies. See e19_audit_build.py's plan and results/e19/M6_AUDIT_PLAN.md. Seed 194. Writes <out>/items_raw.json."""
import sys, json, random, sqlite3
from pathlib import Path
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD, e19_variants as V, e19_ids as I
import e12_ladder as L
REPOS = Path("/srv/storage_16tb/projects/doom-e7-work/repos"); LANG = {"chocolate-doom": "c", "prboom-plus": "c", "managed-doom": "c_sharp", "mochadoom": "java", "gore": "go"}
ALLOC = (("confirmed", 8), ("confirmed-with-dissent", 8), ("suggested", 7), ("split", 7)); PER_PORT = 30
def starts(prog):
    c = sqlite3.connect(f"file:{L.SC / prog}/{prog}_galaxy_master.db?mode=ro", uri=True)
    try: rows = c.execute("select f.path, fd.func_name, fd.start_line, fd.loc from function_data fd join file_data f on f.id = fd.file_id").fetchall()
    except Exception: rows = c.execute("select file_path, func_name, start_line, loc from function_data fd join file_data f on f.id=fd.file_id").fetchall()
    d = {}
    for p, n, s, l in rows: d.setdefault((p, n), (s, l))
    return d
def body(prog, path, name, idx, cut=80):
    sl = idx.get((str(path), str(name)))
    if not sl: return None
    try: lines = (REPOS / prog / str(path)).read_text(errors="replace").splitlines()
    except Exception: return None
    s, l = sl; return "\n".join(lines[max(s - 1, 0): s - 1 + min(int(l), cut)])
def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); rng = random.Random(194); items = []
    tl, _, _ = L.tables("chocolate-doom", "P"); cj, _ = I.join("chocolate-doom", tl); cidx = starts("chocolate-doom"); cman = {x["fid"]: x for x in json.load(open(I.MAN["chocolate-doom"]))["functions"]}
    csize = {f: cman[f]["end_line"] - cman[f]["line"] + 1 for f in cman}; ce = {}
    for a, c in np.asarray(tl.edges).tolist():
        if a != c: ce.setdefault(int(a), set()).add(int(c))
    cb = lambda f: body("chocolate-doom", tl.path[cj[f]], tl.name[cj[f]], cidx)
    cand_ok = [f for f in cj if cb(f)]
    for port in ("gore", "mochadoom", "managed-doom", "prboom-plus"):
        b = DD.PortData(port); v = V.Variants(b, DD.D / f"{port}_pairnull_G2_inscope.csv"); chs = v.channels("full", "S0"); chmap = {c.name: c for c in chs}; chs_, per = v.run("full", "S0")
        tp, _, _ = L.tables(port, "P"); pj, _ = I.join(port, tp); pidx = starts(port); pb = lambda f: body(port, tp.path[pj[f]], tp.name[pj[f]], pidx)
        by_state = {}
        for i, (ev, st) in per.items():
            if ev is not None and ev.j >= 0 and pb(i) and ev.j in cj and cb(ev.j): by_state.setdefault(st, []).append(i)
        picks = []
        for st, n in ALLOC: pool = sorted(by_state.get(st, [])); rng.shuffle(pool); picks += [(st, f, len(pool)) for f in pool[:n]]
        if len(picks) < PER_PORT:
            used = {f for _, f, _ in picks}; rest = [(st, f, len(by_state[st])) for st in by_state for f in by_state[st] if f not in used]; rng.shuffle(rest); picks += rest[:PER_PORT - len(picks)]
        for st, i, N in picks:
            ev = per[i][0]; j = ev.j
            best = None; ag = [(1.0 if c.discrete else c.percentile(i, j), c.name) for c in chs if ev.channel_states.get(c.name) == ST.AGREE and not c.discrete]
            order = [n for _, n in sorted(ag, reverse=True)] + ["G2", "C", "L"]; decoys = []
            for nm in order:
                if nm not in b.top: continue
                for _, jj, _s in b.top[nm].get(i, []):
                    if jj >= 0 and jj != j and jj not in decoys and jj in cj and cb(jj): decoys.append(jj)
            tert = lambda f: int(csize[f] > np.percentile(list(csize.values()), 33.3)) + int(csize[f] > np.percentile(list(csize.values()), 66.6))
            pool2 = [f for f in cand_ok if f != j and f not in decoys and tert(f) == tert(j)]; rng.shuffle(pool2)
            cand = [j] + decoys[:4]; cand += pool2[:5 - len(cand)]; rng.shuffle(cand)
            items.append(dict(kind="target", port=port, state=st, state_n=N, port_fid=i, port_name=b.name[i], lang=LANG[port], body=pb(i), partner=j, cands=[dict(fid=c, body=cb(c), is_partner=int(c == j)) for c in cand]))
        # near-miss calibration: no right answer in the set
        pool_t = [i for i in b.pf if i in per and per[i][0] is not None and pb(i)]; rng.shuffle(pool_t); got = 0
        for i in pool_t:
            if got >= 5: break
            ev = per[i][0]; sz = b.size[i]; cs = sorted(cand_ok, key=lambda f: abs(csize[f] - sz)); cs = [f for f in cs if f != ev.j and f not in {x for nm in b.top for _, x, _s in b.top[nm].get(i, [])} and abs(csize[f] - sz) <= 0.25 * sz]
            if len(cs) < 5: continue
            cand = cs[:5]; rng.shuffle(cand); got += 1
            items.append(dict(kind="near_miss", port=port, state="calibration", state_n=0, port_fid=i, port_name=b.name[i], lang=LANG[port], body=pb(i), partner=None, cands=[dict(fid=c, body=cb(c), is_partner=0) for c in cand]))
    # identical-text calibration (prboom-plus against chocolate-doom)
    b = DD.PortData("prboom-plus"); tp, _, _ = L.tables("prboom-plus", "P"); pj, _ = I.join("prboom-plus", tp); pidx = starts("prboom-plus"); gv = json.load(open(DD.GV / "prboom-plus__chocolate-doom.json")); got = 0
    for a, c, s in gv["F0"]:
        if got >= 5: break
        f = b.p_row2fid.get(int(a)); g = b.c_row2fid.get(int(c))
        if f is None or g is None or g not in cj: continue
        bp_, bc_ = body("prboom-plus", tp.path[int(a)], tp.name[int(a)], pidx), cb(g)
        if not bp_ or not bc_ or "".join(bp_.split()) != "".join(bc_.split()) or len(bp_.splitlines()) < 6: continue
        pool2 = [x for x in cand_ok if x != g]; rng.shuffle(pool2); cand = [g] + pool2[:4]; rng.shuffle(cand); got += 1
        items.append(dict(kind="identical", port="prboom-plus", state="calibration", state_n=0, port_fid=f, port_name=tp.name[int(a)], lang="c", body=bp_, partner=g, cands=[dict(fid=x, body=cb(x), is_partner=int(x == g)) for x in cand]))
    for k, it in enumerate(items): it["id"] = "I%03d" % (k + 1)
    rng.shuffle(items); json.dump(items, open(out / "items_raw.json", "w"), default=str)
    from collections import Counter; print("items", len(items), Counter((it["kind"], it["port"]) for it in items))
if __name__ == "__main__": main()
