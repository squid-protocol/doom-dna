"""E19 stage 2a: the function-ID join between the two ID systems. Structure, name and fingerprint outputs are keyed by scan-table row (port_row / ref_row); call-count and lesion outputs by screen-store fid.
Join rule (fixed): a store function (name, file stem) joins the scan row with the same exact name whose path stem (basename without extension) equals the store's file stem; if that is not unique,
the unique scan row with the same exact name within the port; otherwise unjoined (reported, never guessed). Reports coverage and ambiguity per port."""
import sys, json, re
from pathlib import Path
from collections import defaultdict
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/gene-view/measure"); sys.path.insert(0, "/srv/storage_16tb/projects/structural-fingerprint-scanner/src"); sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e7-three-trees/measure")
S = Path("/srv/storage_16tb/projects/doom-e7-work/demo-study/screen")
MAN = {"chocolate-doom": S / "choc_v2/manifest.json", "mochadoom": S / "jv_v2/manifest.json", "gore": S / "go_v2/manifest.json", "managed-doom": S / "md_v2/manifest.json", "prboom-plus": S / "pb_v2/manifest.json"}
stem = lambda p: re.sub(r"\.[A-Za-z0-9]+$", "", str(p).replace("\\", "/").rsplit("/", 1)[-1])
def join(port, tbl=None):
    """returns ({store fid: scan row}, stats). tbl: the scan FunctionTable (loaded here if None)."""
    if tbl is None:
        import e12_ladder as L; tbl, _, _ = L.tables(port, "P")
    by_name = defaultdict(list); by_ns = defaultdict(list)
    for r in range(len(tbl.name)): n = str(tbl.name[r]); by_name[n].append(r); by_ns[(n, stem(tbl.path[r]))].append(r)
    out, stats = {}, dict(total=0, by_stem=0, by_name=0, ambiguous=0, missing=0)
    for f in json.load(open(MAN[port]))["functions"]:
        stats["total"] += 1; n, fs = f["name"], f.get("file", "")
        c = by_ns.get((n, fs), [])
        if len(c) == 1: out[f["fid"]] = c[0]; stats["by_stem"] += 1; continue
        c = by_name.get(n, [])
        if len(c) == 1: out[f["fid"]] = c[0]; stats["by_name"] += 1
        elif len(c) > 1: stats["ambiguous"] += 1
        else: stats["missing"] += 1
    return out, stats
if __name__ == "__main__":
    for p in MAN:
        m, st = join(p); print(p, st, "joined", len(m), "of", st["total"], f"({len(m)/st['total']:.0%})", flush=True)
