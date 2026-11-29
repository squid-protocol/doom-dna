"""E19 M8 names-free data layer: e19_data.PortData with the name channel N removed and the fingerprint channel F read from the identifier-normalised re-scan (e19_nf_f.py output), mapped back to the
original row space. Everything else (G2, C, L, bars, nulls, scorable sets, the 230-function scope, the five views) is the frozen data layer, unchanged.
fmode: 'nf' (F from the normalised re-scan), 'ctl' (F from the unchanged re-scan, the pipeline control), 'orig' (the cached F every earlier E19 stage used).
names: True keeps N (only for the replication check against the stored full-run outputs)."""
import sys, json
from pathlib import Path
from collections import defaultdict
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e19_data as DD
NF = Path("/srv/storage_16tb/projects/doom-e7-work/e19-namesfree")

class NFPortData(DD.PortData):
    def __init__(self, port, fmode="nf", names=False):
        super().__init__(port); self.fmode = fmode; self.names = names
        if fmode != "orig":
            gv = json.load(open(NF / "f_emit" / fmode / f"{port}__chocolate-doom.json")); self.F = defaultdict(set)
            for key in ("F0", "F1c"):
                for a, b, _s in gv[key]:
                    f = self.p_row2fid.get(int(a))
                    if f is None or f not in self.px: continue
                    self.F[f].add(self.c_row2fid.get(int(b), DD.oos(b)))
    def channels(self, config):
        chs = super().channels(config)
        return chs if self.names else [c for c in chs if c.name != "N"]
