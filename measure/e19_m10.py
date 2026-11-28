"""E19 M10 (Amendment 2, reconciled): coarse lesion-family concordance of pairs formed by other evidence. Descriptive; not a vote and not ground truth; feeds nothing else.
Forms: 'full' (all states as registered), 'c_only' (L-blind: partners and states formed without lesions; call counts kept) and 'behaviour_blind' (names, fingerprints, structure only: the headline). Views S0 and S5
(Amendment 3). Rated pairs: port function i and its registered partner j* both labelled (>= 8 assigned classified lesions). Reported per port, form and view: same-family rate (top-1) and top-2 overlap, by registered state,
by forming evidence (agreeing channels at j*, with a names-differ row = structure agrees and names do not), by E12 structure tier, with and without hot functions; the null (chocolate labels permuted within reference
size tertile x reach tertile x source file strata, observed j* multiset kept, 2,000 draws, seed 195); the analytic expected rate; Wilson intervals; rows with fewer than 20 rated pairs or fewer than 8 source files are
marked inconclusive; the conflict list; the lesion split-half reference level (seed 6). Simplification, stated: M10 uses the registered partner and states, which do not depend on graded strengths or null bands, so the
'full rerun with regenerated nulls and new seeds' of Amendment 2 section C reduces to the c_only and behaviour_blind configurations of the frozen pipeline.
Usage (e11 venv): python e19_m10.py <out> <port>"""
import sys, json, re, argparse, csv
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
import e19_states as ST, e19_data as DD, e19_variants as V, e19_ids as I, e19_channel_c as Cc, e19_m10_labels as LB
import e17
from roles import phenotype
S = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/screen"); R17 = Path("/srv/storage_16tb/projects/doom-dna-worktrees/e13-demo-pilot/results/e17")
PAIRS = {"mochadoom": R17 / "e12_choc_pairs/mochadoom_choc_e12_pairs.csv", "gore": R17 / "e12_choc_pairs/gore_choc_e12_pairs_stripped.csv", "managed-doom": R17 / "e12_choc_pairs/managed-doom_choc_e12_pairs.csv", "prboom-plus": R17 / "e12_choc_pairs/prboom-plus_choc_e12_pairs.csv"}
key = lambda n: re.sub(r"^[A-Za-z]{1,3}_", "", str(n)).lower()
def wilson(k, n):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; z = 1.96; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return (float(c - h), float(c + h))
def main():
    out = Path(sys.argv[1]); port = sys.argv[2]; out.mkdir(parents=True, exist_ok=True)
    store, man, clean = {"mochadoom": (S / "jv_v2/jv_phenotypes.sqlite", S / "jv_v2/manifest.json", S / "jv_v2/clean"), "gore": (S / "go_phenotypes.sqlite", R17 / "gore/go_manifest_prefix_stripped.json", S / "go_v2/clean"),
                              "managed-doom": (S / "md_phenotypes.sqlite", S / "md_v2/manifest.json", S / "md_v2/clean"), "prboom-plus": (S / "pb_phenotypes.sqlite", S / "pb_v2/manifest.json", S / "pb_v2/clean")}[port]
    ns = argparse.Namespace(store=str(store), manifest=str(man), clean_dir=str(clean), out_dir=str(out), B=1, pairs="/nonexistent", arbiter=None, sfs="/nonexistent", choc_clean=str(e17.prep.W / "e14/clean/ch"), choc_db=None, choc_man=None, md_db=None, md_man=None, no_md=True, skip="")
    ctx = e17.load_ctx(ns); Mp, Cp = ctx.M, ctx.C
    if port == "gore": dig = ctx.digest; Mp = Mp.subset(demos=[d for d in Mp.demos if d in set(Cp.demos) and dig[d][2] != "missing" and (dig[d][0] or (dig[d][1] is not None and dig[d][1] >= 2))])
    lab_c, lab_p, meta = LB.build(Cp, Mp); hot_c = set(int(f) for f, h in zip(phenotype(Cp).fids, phenotype(Cp).hot) if h); hot_p = set(int(f) for f, h in zip(phenotype(Mp).fids, phenotype(Mp).hot) if h)
    b = DD.PortData(port); v = V.Variants(b, DD.D / f"{port}_pairnull_G2_inscope.csv")
    cman = {x["fid"]: x for x in json.load(open(I.MAN["chocolate-doom"]))["functions"]}; pman = {x["fid"]: x for x in json.load(open(I.MAN[port]))["functions"]}
    cfn, cR, cd = Cc.load(Cc.STORE["chocolate-doom"]); creach = {f: sum(1 for d in cR.get(f, {}) if cR[f][d] > 0) for f in cman}
    csz = np.array([cman[f]["end_line"] - cman[f]["line"] + 1 for f in cman]); cb = np.percentile(csz, [33.3, 66.6]); rb = np.percentile(list(creach.values()), [33.3, 66.6]); tq = lambda x, bn: int(x > bn[0]) + int(x > bn[1])
    cstrat = {f: (cman[f]["file"], tq(cman[f]["end_line"] - cman[f]["line"] + 1, cb), tq(creach[f], rb)) for f in cman}
    tiers = {}
    for r in csv.DictReader(open(PAIRS[port])): tiers[(key(r["port_name"]), key(r["ref_name"]))] = r["tier"]
    p_ref = Counter(lab_c[f]["family"] for f in lab_c); tot_c = sum(p_ref.values())
    rng0 = np.random.default_rng(195); res = dict(port=port, meta=meta, labelled_choc=len(lab_c), labelled_port=len(lab_p), port_functions=len(b.pf))
    # reference level: lesion split-half of chocolate functions (seed 6), same labelling rule at >= 4 per half
    import e17_hyp as H, lesion_classes as LC
    Tc = H.lesion_table_port(Cp); Tc = Tc.drop(columns=[c for c in Tc.columns if c.startswith("fam_")]); det, cols, k, sil = LC.classify(Tc); det["ratio"] = det.n_kill / det.n_exec; r6 = np.random.default_rng(6); agree = n6 = 0
    for f, g in det.groupby("fid"):
        if len(g) < 8: continue
        idx = r6.permutation(len(g)); a, c_ = g.iloc[idx[:len(g) // 2]], g.iloc[idx[len(g) // 2:]]
        if len(a) < 4 or len(c_) < 4: continue
        n6 += 1; agree += LB.dominant(list(a.cls), list(a.ratio))[0] == LB.dominant(list(c_.cls), list(c_.ratio))[0]
    res["reference_level_lesion_split_half"] = dict(functions=n6, same_family=agree / n6 if n6 else None)
    for config in ("full", "c_only", "behaviour_blind"):
        for var in ("S0", "S5"):
            chs, per = v.run(config, var); rows = []
            for i in b.pf:
                ev, st = per[i]
                if ev is None or ev.j < 0 or i not in lab_p or ev.j not in lab_c: continue
                agreeing = tuple(sorted(c for c, s in ev.channel_states.items() if s == ST.AGREE)); fp, fc = lab_p[i], lab_c[ev.j]
                tier = tiers.get((key(b.name[i]), key(cman[ev.j]["name"])), "")
                rows.append(dict(i=i, j=ev.j, state=st, agreeing=agreeing, same=int(fp["family"] == fc["family"]), top2=int(fp["family"] in fc["top2"] and (fc["share2"] >= 0.25 or fc["top2"][0] == fp["family"]) or fc["family"] in fp["top2"] and (fp["share2"] >= 0.25 or fp["top2"][0] == fc["family"])),
                                 hot=int(i in hot_p or ev.j in hot_c), file=pman[i]["file"], tier=tier, names_differ=int(("G2" in agreeing) and ("N" not in agreeing)), fam_p=fp["family"], fam_c=fc["family"], aS=ev.a, cS=ev.c))
            # null: permute chocolate labels within strata, keep the j* multiset
            groups = defaultdict(list)
            for f in lab_c: groups[cstrat[f]].append(f)
            nulls = []
            for _ in range(2000):
                perm = {}
                for st_, fs in groups.items():
                    sh = [lab_c[x]["family"] for x in fs]; rng0.shuffle(sh); perm.update(dict(zip(fs, sh)))
                nulls.append(np.array([int(r["fam_p"] == perm[r["j"]]) for r in rows]))
            N = np.array(nulls) if rows else np.zeros((1, 0))
            def stat(sel, name):
                idx = [k for k, r in enumerate(rows) if sel(r)]; n = len(idx); files = len({rows[k]["file"] for k in idx})
                if n == 0: return dict(name=name, n=0)
                kk = sum(rows[k]["same"] for k in idx); nr = N[:, idx].mean(axis=1); lo, hi = wilson(kk, n)
                pp = Counter(rows[k]["fam_p"] for k in idx); exp = sum((pp[c] / n) * (p_ref[c] / tot_c) for c in pp)
                return dict(name=name, n=n, files=files, same=kk / n, wilson=[lo, hi], null_mean=float(nr.mean()), null_range=[float(np.percentile(nr, 2.5)), float(np.percentile(nr, 97.5))], analytic_expected=float(exp),
                            top2=float(np.mean([rows[k]["top2"] for k in idx])), inconclusive=bool(n < 20 or files < 8))
            cell = dict(rated_pairs=len(rows), overall=stat(lambda r: True, "all"), without_hot=stat(lambda r: not r["hot"], "without hot"))
            cell["by_state"] = [stat(lambda r, s=s: r["state"] == s, s) for s in sorted({r["state"] for r in rows})]
            cell["by_forming"] = [stat(lambda r, a=a: r["agreeing"] == a, "+".join(a) or "none") for a in sorted({r["agreeing"] for r in rows}, key=lambda t: (len(t), t))]
            cell["names_differ_structure_agrees"] = stat(lambda r: r["names_differ"] == 1, "structure agrees, names do not")
            cell["names_agree"] = stat(lambda r: "N" in r["agreeing"], "names agree")
            cell["by_tier"] = [stat(lambda r, t=t: r["tier"] == t, t or "no E12 tier") for t in ("seed", "twin", "xtwin", "ext1", "ext2", "ext3", "")]
            cell["conflicts"] = [dict(port_fid=r["i"], name=b.name[r["i"]], partner=r["j"], fam_port=r["fam_p"], fam_choc=r["fam_c"], channels=list(r["agreeing"])) for r in rows if not r["same"] and any(c in r["agreeing"] for c in ("N", "F")) and "G2" in r["agreeing"]][:60]
            res[f"{config}|{var}"] = cell
    json.dump(res, open(out / f"{port}_m10.json", "w"), indent=1, default=float); print(port, "done; labelled", len(lab_c), len(lab_p), flush=True)
if __name__ == "__main__": main()
