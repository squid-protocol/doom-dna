"""Layer atlas data: per port and layer, the share of linuxdoom functions whose layer was kept at E22's chosen partner g*.
Row set: E22 layer-monitor rows with an anchor, name_hyb key. Share = kept / (kept + changed + conflict); unobservable
cells (fewer than 10 observable rows) are left empty. N, T, B, C, W_N from results/e22/monitor/summary_*.json; V and F
from results/e23/E23_STABILITY.md (all rows, name_hyb). Shuffled = mean kept share when g* is shuffled within the port's
size deciles (E22 and E23 nulls; none computed for W_N). The partner g* is chosen partly by the layers themselves, so a
share is an upper bound for that layer. Writes results/e23/atlas/atlas.json as {rows, meta}.
usage: python3 -I e23_atlas_data.py
"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
_a, sys.argv = sys.argv, ["x"]
import e22_comments as E
sys.argv = _a
R = HERE.parent / "results"
CLASS_LABEL = {"DEV": "Development port", "VF": "Vanilla forks", "BF": "Boom family", "RA": "Re-architected engines",
               "TR": "Translations", "RW": "From-scratch rewrites"}
LAYERS = [("N", "Name", "Human language"), ("C", "Comments", "Human language"), ("V", "Call vocabulary", "Human language"),
          ("F", "Fields touched", "Data model"), ("T", "Code text", "Code"), ("B", "Body shape", "Code"), ("W_N", "Wiring (via names)", "Code")]
LANG = {"gore": "Go", "doom-scheme": "Scheme", "dartdoom": "Dart", "mochadoom": "Java", "kocoa-doom": "Kotlin", "managed-doom": "C#", "room4doom": "Rust"}
PROGS = ["chocolate-doom"] + E.VF + E.BF + E.RA + E.TR + ["room4doom"]


def stability():
    txt = (R / "e23" / "E23_STABILITY.md").read_text().split("## Key e12")[0]
    out = {}
    for line in txt.splitlines():
        m = re.match(r"\| (\S+) \| \w+ \| (.*) \| (.*) \|$", line)
        if not m or m.group(1) == "program": continue
        for layer, cell in (("V", m.group(2)), ("F", m.group(3))):
            a = re.search(r"all rows (\d+)/(\d+)", cell); s = re.search(r"shuffled ([0-9.]+|nan)", cell)
            out[(m.group(1), layer)] = (int(a.group(1)), int(a.group(2)), float(s.group(1)) if s and s.group(1) != "nan" else None) if a else None
    return out


def main():
    st = stability(); rows = []
    for order, prog in enumerate(PROGS):
        sp = R / "e22" / "monitor" / f"summary_{prog}.json"
        if not sp.exists(): continue
        s = json.load(open(sp)); h = s["hyb"]; anchored = h["anchor"].get("ok", 0)
        for lo, (code, label, family) in enumerate(LAYERS):
            if code in ("V", "F"):
                v = st.get((prog, code))
                kept, n, shuf = (v if v else (0, 0, None))
            else:
                c = h["states"].get(code, {})
                kept = c.get("kept", 0); n = kept + c.get("changed", 0) + c.get("conflict", 0)
                shuf = (h.get("null") or {}).get("shuffled_mean", {}).get(code)
            share = round(kept / n, 3) if n >= 10 else None
            rows.append(dict(port=prog, language=LANG.get(prog, "C/C++"), port_class=s["cls"], class_label=CLASS_LABEL[s["cls"]],
                             port_order=order, layer=label, layer_code=code, family=family, layer_order=lo,
                             kept=kept, observed=n, share=share, shuffled=(round(shuf, 3) if isinstance(shuf, float) else None),
                             anchored=anchored))
    meta = [dict(label="e23_atlas_data.py", value=Path(__file__).read_text(), type="code", lang="python"),
            dict(label="Inputs", value="results/e22/monitor/summary_*.json (E22 layer monitor, frozen 0208770); results/e23/E23_STABILITY.md (E23, code 9cfe233)"),
            dict(label="Row set", value="E22 rows with a chosen partner, name_hyb key; share = kept / observed; empty when fewer than 10 observed")]
    out = R / "e23" / "atlas"; out.mkdir(parents=True, exist_ok=True)
    json.dump(dict(rows=rows, meta=meta), open(out / "atlas.json", "w"), indent=1)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
