"""E17 gore wrapper (descriptive, per the registration's 'Gore stratification' paragraph). Reuses the frozen analysis/e17.py functions unchanged.
Choices fixed before any gore outcome was read (not in the registration; disclosed):
  * demos kept: gore's clean digest identical to chocolate-doom's, or first divergence at tic >= 2 (drops tic-0/1 start-state artifacts); demos with a missing clean digest dropped.
  * faithfulness strata: match (identical), early (first divergence tic 2..99), late (>= 100). Cutoff 100 chosen now.
  * demo-family strata: by the first letter of the demo id; the letter -> registered family mapping is NOT confirmed, so it is reported as letters only.
  * no E12 pairs for gore against chocolate-doom exist yet, so only the name-agree (loose) set and the descriptive sections run; strict sets are empty by construction.
  * gore function names have lowercase prefixes (p_Name); the frozen key function strips uppercase C prefixes, so a temporary manifest copy STRIPS the prefix entirely, as Mocha names are bare (results/e17/gore/go_manifest_prefix_stripped.json; first an uppercase-only attempt changed nothing). First run (no copy) found only 4 name-agree pairs: an artifact, discarded.
  * optional second argument: an E12 pairs CSV against chocolate-doom with the port names prefix-stripped (results/e17/e12_choc_pairs/gore_choc_e12_pairs_stripped.csv); without it the strict sets are empty.
  * managed-doom comparison skipped (--no-md)."""
import sys, argparse, json, copy
from pathlib import Path
ANALYSIS = str(Path(__file__).resolve().parent)
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, ANALYSIS); sys.path.insert(0, str(Path(ANALYSIS).parent))
import e17
S = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/screen")
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
a = argparse.Namespace(store=str(S/"go_phenotypes.sqlite"), manifest=str(REPO / "results/e17/gore/go_manifest_prefix_stripped.json"), clean_dir=str(S/"go_v2/clean"), out_dir=str(out), B=10000,
    pairs=(sys.argv[2] if len(sys.argv) > 2 else "/nonexistent_no_gore_e12_pairs.csv"), arbiter=None, sfs=str(REPO / "results/e17/sfs_frozen.json"), choc_clean=str(e17.prep.W/"e14/clean/ch"), choc_db=None, choc_man=None, md_db=None, md_man=None, no_md=True, skip="hb2,hb5")
ctx = e17.load_ctx(a)
dig = ctx.digest
def stratum(d):
    ident, tic, field = dig[d]
    if field == "missing": return None
    if ident: return "match"
    if tic is None or tic < 2: return None
    return "early" if tic < 100 else "late"
keep = {d: stratum(d) for d in ctx.M.demos}
print("demos in store", len(keep), "kept", sum(v is not None for v in keep.values()), {k: sum(1 for v in keep.values() if v == k) for k in ("match", "early", "late")})
def run(demos, tag):
    try: return _run(demos, tag)
    except Exception as e: print("stratum", tag, "FAILED:", type(e).__name__, e); return None
def _run(demos, tag):
    c = copy.copy(ctx); c.M = ctx.M.subset(demos=sorted(demos)); o = out / tag
    res = e17.analyze(c, B=a.B, skip={"hb2", "hb5"}, outdir=str(o)); e17.write(res, str(o)); return res
allk = [d for d, v in keep.items() if v]
run(allk, "all_kept")
for s in ("match", "early", "late"):
    ds = [d for d, v in keep.items() if v == s]
    if len(ds) >= 8: run(ds, "stratum_" + s)
    else: print("stratum", s, "has only", len(ds), "demos: not run")
for L in sorted({d[0] for d in allk}):
    ds = [d for d in allk if d[0] == L]
    if len(ds) >= 8: run(ds, "letter_" + L)
    else: print("letter", L, "has only", len(ds), "demos: not run")
