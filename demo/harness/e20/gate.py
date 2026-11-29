"""E20 switch-off gate (our code): the build with every switch off must replay all 77 demos byte-identically to the clean host digests.
Usage: python gate.py <binary> <out.json> [workers=6]"""
import json, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
W = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study"); E14 = W / "e14"
binary = Path(sys.argv[1]); workers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
def wadpath(d): return E14 / "wads" / f"{d}.WAD" if (E14 / "wads" / f"{d}.WAD").exists() else E14 / "wads" / d / "freedoom2.wad"
names = sorted(p.stem for p in (E14 / "wads").glob("*.WAD")) + sorted(p.parent.name for p in (E14 / "wads").glob("*/freedoom2.wad")); names = sorted(set(names))
def run(d):
    while float(open("/proc/loadavg").read().split()[0]) > 14: time.sleep(15)
    home = tempfile.mkdtemp(prefix="e20g_", dir=str(E14)); dig = Path(home) / "dig.txt"; cnt = Path(home) / "cnt.txt"
    env = dict(os.environ, HOME=home, XDG_DATA_HOME=home, XDG_CONFIG_HOME=home, LD_LIBRARY_PATH=str(W / "prefix/lib"), SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", E13_DIGEST=str(dig), E20_COUNTERS=str(cnt))
    t0 = time.time()
    try: rc = subprocess.run(["nice", "-n", "10", str(binary), "-iwad", str(wadpath(d)), "-timedemo", "demo1", "-nodraw", "-nosound", "-nomusic", "-nogui"], cwd=home, env=env, timeout=120, capture_output=True).returncode
    except subprocess.TimeoutExpired: rc = -9
    same = dig.exists() and dig.read_bytes() == (E14 / "clean/ch" / f"{d}.txt").read_bytes(); shutil.rmtree(home, ignore_errors=True); return d, rc, same, round(time.time() - t0, 2)
with ThreadPoolExecutor(workers) as ex: res = list(ex.map(run, names))
bad = [r for r in res if not r[2]]; out = dict(n=len(res), identical=len(res) - len(bad), bad=bad, secs=sum(r[3] for r in res)); json.dump(out, open(sys.argv[2], "w"), indent=1); print(out["identical"], "of", out["n"], "byte-identical; bad:", bad[:5])
