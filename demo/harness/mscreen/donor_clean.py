"""Write an engine's own clean per-tic digests (the engine's own clean build, no lesion switch) for every demo, twice, and check repeat-run determinism.
Usage: python donor_clean.py <engine> <binary> <out_dir> [workers=4]   -> <out_dir>/<demo>.txt ; prints which demos ran (>=200 rows) and how many repeat runs are byte-identical."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import donor_common as D
eng, binary, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4; out.mkdir(parents=True, exist_ok=True)
def one(d):
    res = []
    for k in (0, 1):
        home = tempfile.mkdtemp(prefix="dcl_", dir=str(D.E14)); f = (out / f"{d}.txt") if k == 0 else Path(home) / "again.txt"
        try: rc = subprocess.run(["nice", "-n", "10", "timeout", "300"] + D.command(eng, binary, d), cwd=home, env=D.env_for(home, E13_DIGEST=f), capture_output=True).returncode
        except Exception: rc = -1
        res.append((rc, f.read_bytes() if f.exists() else b"")); shutil.rmtree(home, ignore_errors=True)
    return d, res[0][0], res[0][1].count(b"\n"), res[0][1] == res[1][1] and len(res[0][1]) > 0
with ThreadPoolExecutor(workers) as ex: res = list(ex.map(one, D.demos()))
ran = [r for r in res if r[2] >= 200]; det = [r for r in res if r[3]]
print(f"{eng}: {len(ran)}/{len(res)} demos ran (>=200 digest rows); repeat-run byte-identical on {len(det)}/{len(res)}")
print("did not run:", [(d, rc, n) for d, rc, n, _ in res if n < 200]); print("not deterministic:", [d for d, _, _, ok in res if not ok])
for d, rc, n, ok in res:
    if n < 200: (out / f"{d}.txt").unlink(missing_ok=True)
