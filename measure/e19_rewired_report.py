"""Presentation only (written after the run, computes no new statistic beyond min/max/ordering over the stored cell files): tables for MAP_V2_REWIRED.md from results/e19/map_v2_rewired/*.json.
Usage: python e19_rewired_report.py"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "results" / "e19" / "map_v2_rewired"
PORTS = ["gore", "prboom-plus", "mochadoom", "managed-doom"]; VIEWS = ["S0", "S1", "S3", "S5", "S6"]; CONFIGS = [("full", "Full evidence"), ("behaviour_blind", "Behaviour-blind (names, fingerprints, structure)")]
def load(p, c, v): return json.load(open(R / f"{p}_{c}_{v}_rewired.json"))
def rng(x): return f"{x[0]:.3f} to {x[1]:.3f}"
for c, title in CONFIGS:
    print(f"\n## {title}\n")
    print("**Form A (registered; all callees in the denominator): observed (previous value) vs rewired-null envelope maximum, with the previous label-shuffle null mean in brackets**\n")
    print("| port | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    for p in PORTS:
        row = []
        for v in VIEWS:
            r = load(p, c, v); row.append(f"{r['form_A_obs']:.2f} ({r['prev_form_A_obs']:.2f}) vs {r['null_envelope_A_max']:.3f} ({r['prev_label_shuffle_null_A']:.3f})" + ("" if r["observed_exceeds_envelope_A"] else " **NOT ABOVE**"))
        print(f"| {p} | " + " | ".join(row) + " |")
    print("\n**Form B (in-scope callees that have a partner): observed vs rewired-null envelope maximum**\n")
    print("| port | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    for p in PORTS:
        row = []
        for v in VIEWS:
            r = load(p, c, v); row.append(f"{r['form_B_obs']:.2f} vs {r['null_envelope_B_max']:.3f}" + ("" if r["observed_exceeds_envelope_B"] else " **NOT ABOVE**"))
        print(f"| {p} | " + " | ".join(row) + " |")
    print("\n**Rewired null range of Form A by kind (min to max of the 10 draw means), over the five views**\n")
    print("| port | P (port graph) | R (reference graph) | PR (both) | observed Form A over the views | eligible pairs |\n|---|---|---|---|---|---|")
    for p in PORTS:
        rs = [load(p, c, v) for v in VIEWS]; g = lambda k: (min(r[k][0] for r in rs), max(r[k][1] for r in rs))
        print(f"| {p} | {rng(g('null_P_A_range'))} | {rng(g('null_R_A_range'))} | {rng(g('null_PR_A_range'))} | {min(r['form_A_obs'] for r in rs):.2f} to {max(r['form_A_obs'] for r in rs):.2f} | {min(r['eligible_pairs'] for r in rs)} to {max(r['eligible_pairs'] for r in rs)} |")
    print("\n**Share of the M1-ordered windows where Form A is above the per-window rewired envelope maximum; combined breakdown (corroboration or consistency above null) under the rewired envelope, with the label-shuffle version of MAP_V2_M4 in brackets**\n")
    print("| port | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    for p in PORTS:
        row = []
        for v in VIEWS:
            r = load(p, c, v); old = json.load(open(R.parent / "map_v2_m4" / f"{p}_{c}_{v}_m4.json"))["combined_outcome"]
            sh = lambda s: "throughout" if "throughout" in s else s.split("(")[1].split(" of")[0] if "(" in s else s
            row.append(f"{r['share_windows_above_envelope_max']:.0%} windows; {sh(r['combined_outcome_envelope'])} ({sh(old)})")
        print(f"| {p} | " + " | ".join(row) + " |")
    allr = [load(p, c, v) for p in PORTS for v in VIEWS]
    print(f"\ncells where observed Form A is above the envelope: {sum(r['observed_exceeds_envelope_A'] for r in allr)} of {len(allr)}; Form B: {sum(r['observed_exceeds_envelope_B'] for r in allr)} of {len(allr)}; observed reproduces the stored value: {sum(bool(r['observed_reproduces_prev']) for r in allr)} of {len(allr)}")
