"""DOOM-E24 descriptive lineages (section F 'Descriptive'): presentation code written after the registered analysis.
Lists each descriptive port's retention curves (bound A) and, for controls, nominees per 1,000 eligible port functions
per snapshot against the registered tolerance (<= 1 per 1,000 in >= 90% of control snapshots). No test is run.
usage: python3 -I e24_descriptive.py
"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "results" / "e24"
PORTS = ["eternity", "edge-classic", "crispy-doom", "nugget-doom", "dsda-doom", "mochadoom", "kocoa-doom", "managed-doom"]
CONTROLS = {"helion": "rewrite", "rust-doom": "rewrite", "curl": "unrelated", "nginx": "unrelated", "libuv": "unrelated"}
LAYERS = ["N", "T", "B", "C", "V", "F"]
L = ["# E24 descriptive lineages (bound A retention; presentation only)\n",
     "fastdoom has no kept snapshot after the registered exclusions (language shift and duplicates) and is not run.\n"]
for p in PORTS:
    f = R / "runs" / f"{p}.json"
    if not f.exists(): L.append(f"\n**{p}**: not run"); continue
    r = json.load(open(f))
    L.append(f"\n**{p}** (ages " + ", ".join(f"{s['age']:.1f}" for s in r["snapshots"]) + ")")
    for lay in LAYERS:
        v = r["layers"][lay]
        L.append(f"* {lay} (cohort {v['cohort']}): " + (", ".join("-" if s.get("retention_A") is None else f"{s['retention_A']:.2f}" for s in v["snapshots"]) if v["cohort"] else "no cohort"))
L.append("\n## Controls: emitted partners per 1,000 eligible port functions, per snapshot\n")
L.append("| control | class | snapshots | worst snapshot (layer: per 1,000) | snapshots within tolerance |\n|---|---|---|---|---|")
tot = ok = 0
for p, cls in CONTROLS.items():
    f = R / "runs" / f"{p}.json"
    if not f.exists(): L.append(f"| {p} | {cls} | not run | | |"); continue
    r = json.load(open(f)); good = 0; worst = (0, "")
    for s in r["snapshots"]:
        n = max(s.get("port_eligible_nontest", s["eligible"]), 1)
        rates = {lay: 1000 * c / n for lay, c in s.get("nominees", {}).items()}
        m = max(rates.values()) if rates else 0
        if m > worst[0]: worst = (m, max(rates, key=rates.get))
        good += m <= 1; tot += 1; ok += m <= 1
    L.append(f"| {p} | {cls} | {len(r['snapshots'])} | {worst[1]}: {worst[0]:.2f} | {good}/{len(r['snapshots'])} |")
L.append(f"\nControl snapshots within the registered tolerance (<= 1 per 1,000 on every layer): {ok}/{tot} (registered bar: at least 90%).")
(R / "E24_SCORES_DESCRIPTIVE.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
