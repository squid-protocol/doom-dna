"""E19 M8 names-free, step 1: re-scan the pinned sources of the four ports and of chocolate-doom, exactly as E7 and E10's re-scan did (git archive of the pinned commit, scope pruning from manifest/scope.csv,
a scratch git repository with every file force-added, engine 704cb35f0 through heavy-run.sh), in two modes:
  ctl  the export unchanged (control: shows whether the re-scan pipeline reproduces the original scan),
  nf   the export after e19_nf_norm.normalise_tree (identifier normalisation; the audit of what was changed is written beside the scans).
Output: <NF>/scans/<mode>/<name>/<name>_galaxy_master.db and <NF>/audit/<name>_nf_audit.json. The exported (modified) source trees are deleted after the scan; nothing here is committed.
Run under the selfscan venv python: python e19_nf_scan.py [--jobs 3] [name ...]"""
import sys, os, csv, json, shutil, subprocess, time, argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO = HERE.parent
OLD = Path("/srv/storage_16tb/projects/doom-e7-work"); NF = OLD / "e19-namesfree"
ENGINE = Path("/srv/storage_16tb/projects/gitgalaxy-worktrees/e7-engine"); PY = "/srv/storage_16tb/projects/gitgalaxy/venvs/selfscan/bin/python"; HEAVY = ENGINE / "tests/tools/box/heavy-run.sh"
NAMES = ["gore", "mochadoom", "managed-doom", "prboom-plus", "chocolate-doom"]

def prune(root: Path, drop: str):
    done = []
    for d in drop.split():
        p = root / d
        if p.exists(): shutil.rmtree(p) if p.is_dir() else p.unlink(); done.append(d)
    return done

def one(args):
    name, mode, pins, scope = args; out = NF / "scans" / mode / name
    if list(out.glob("*_galaxy_master.db")): return name, mode, "cached", 0
    t0 = time.time(); sha = pins[name]; exp = NF / "work" / mode / name
    shutil.rmtree(exp, ignore_errors=True); exp.mkdir(parents=True)
    ar = subprocess.run(f"git -C '{OLD / 'repos' / name}' archive {sha} | tar -x -C '{exp}'", shell=True, capture_output=True, text=True)
    if ar.returncode: return name, mode, "export-failed " + ar.stderr[:100], 0
    prune(exp, scope.get(name, ""))
    if mode == "nf":
        import e19_nf_norm as N
        (NF / "audit").mkdir(parents=True, exist_ok=True); N.normalise_tree(exp, NF / "audit" / f"{name}_nf_audit.json")
    g = ["git", "-C", str(exp), "-c", "user.name=e19", "-c", "user.email=e19@example.invalid"]
    subprocess.run(g + ["init", "-q"], check=False); subprocess.run(g + ["add", "-f", "-A"], capture_output=True, check=False); subprocess.run(g + ["commit", "-q", "-m", "export"], capture_output=True, check=False)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=str(ENGINE), GITGALAXY_LICENSE_KEY="COMMUNITY_FREE_TIER", GG_HEAVY_SLOTS="3")
    with open(out / "scan.log", "w") as log:
        rc = subprocess.run([str(HEAVY), PY, "-m", "gitgalaxy.galaxyscope", str(exp), "--output", str(out) + "/"], cwd=out, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    (out / "rc.txt").write_text(f"{rc}\n"); shutil.rmtree(exp, ignore_errors=True)
    return name, mode, f"rc={rc}", round(time.time() - t0)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--jobs", type=int, default=3); ap.add_argument("names", nargs="*"); a = ap.parse_args()
    pins = {p["name"]: p["sha"] for p in json.load(open(REPO / "manifest/RUN_PINS.json"))["programs"]}
    scope = {r["name"]: r["drop"] for r in csv.DictReader(open(REPO / "manifest/scope.csv"))}
    jobs = [(n, m, pins, scope) for n in (a.names or NAMES) for m in ("ctl", "nf")]
    with ThreadPoolExecutor(a.jobs) as ex:
        for r in ex.map(one, jobs): print(*r, flush=True)
if __name__ == "__main__": main()
