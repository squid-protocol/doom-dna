"""Presentation only (written after the run; computes only shares, min/max and strict orderings over the stored cell files): tables for MAP_V2_NAMES_FREE.md.
Usage: python e19_nf_report.py [mode]   mode nf (default) or nonly; reads results/e19/map_v2_names_free/<mode>/ and the earlier map_v2_* folders."""
import sys, json, csv, re
from pathlib import Path
from collections import Counter
E = Path(__file__).resolve().parents[1] / "results" / "e19"; MODE = sys.argv[1] if len(sys.argv) > 1 else "nf"; N = E / "map_v2_names_free" / MODE
PORTS = ["gore", "prboom-plus", "mochadoom", "managed-doom"]; VIEWS = ["S0", "S1", "S3", "S5", "S6"]; CONFIGS = [("full", "Full evidence"), ("behaviour_blind", "Behaviour-blind")]
J = lambda p: json.load(open(p))
def share(outcome):
    if "throughout" in outcome: return 1.0
    if "never" in outcome: return 0.0
    return float(re.search(r"\((\d+)%", outcome).group(1)) / 100
def txt(outcome): return "throughout" if "throughout" in outcome else ("never" if "never" in outcome else f"{share(outcome):.0%}")
def prev_states(p, c, v):
    st = Counter(r["state"] for r in csv.DictReader(open(E / "map_v2_variants" / f"{p}_{c}_{v}_functions.csv"))); n = sum(st.values()); return st, n
def prev_partners(p, c, v): return {r["port_fid"]: r["partner"] for r in csv.DictReader(open(E / "map_v2_variants" / f"{p}_{c}_{v}_functions.csv"))}
def new_partners(p, c, v): return {r["port_fid"]: r["partner"] for r in csv.DictReader(open(N / "m2" / f"{p}_{c}_{v}_functions.csv"))}
def order_ok(vals):  # vals: port -> number; strict gore > prboom-plus > mochadoom > managed-doom
    a = [vals[p] for p in PORTS]; return all(a[i] > a[i + 1] for i in range(3))
def order_str(vals): return " > ".join(p for p in sorted(PORTS, key=lambda p: -vals[p]))
print(f"# tables for mode {MODE}\n")
for c, title in CONFIGS:
    print(f"\n## {title}\n")
    print("**States (shares of in-scope functions): confirmed / conflicted (split + with dissent) / unsupported / unobservable, names-free run (full run in brackets)**\n")
    print("| port | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    for p in PORTS:
        row = []
        for v in VIEWS:
            r = J(N / "m2" / f"{p}_{c}_{v}_m2.json"); n = r["functions"]; s = r["states"]; ps, pn = prev_states(p, c, v)
            f = lambda st, k: sum(st.get(x, 0) for x in k) / sum(st.values())
            row.append(f"{f(s,['confirmed']):.0%} / {f(s,['split','confirmed-with-dissent']):.0%} / {f(s,['unsupported']):.0%} / {f(s,['unobservable']):.0%} ({f(ps,['confirmed']):.0%} / {f(ps,['split','confirmed-with-dissent']):.0%} / {f(ps,['unsupported']):.0%} / {f(ps,['unobservable']):.0%})")
        print(f"| {p} | " + " | ".join(row) + " |")
    print("\n**Share of functions whose partner j\\* changed against the full run (names present)**\n")
    print("| port | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    for p in PORTS:
        row = []
        for v in VIEWS:
            a, b = prev_partners(p, c, v), new_partners(p, c, v); row.append(f"{sum(1 for k in a if a[k] != b.get(k)) / len(a):.0%}")
        print(f"| {p} | " + " | ".join(row) + " |")
    print("\n**M1: where corroboration stays above the permutation null (share of the list), overall corroboration rate vs null mean; names-free (full run in brackets)**\n")
    print("| port | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    for p in PORTS:
        row = []
        for v in VIEWS:
            r = J(N / "m1" / f"{p}_{c}_{v}_m1.json"); o = J(E / "map_v2_m1" / f"{p}_{c}_{v}_m1.json"); row.append(f"{txt(r['outcome'])}; {r['corroboration_overall']:.0%} vs {r['null_corroboration_overall']:.0%} ({txt(o['outcome'])}; {o['corroboration_overall']:.0%})")
        print(f"| {p} | " + " | ".join(row) + " |")
    print("\n**M4: Form A / Form B mean consistency, names-free (full run in brackets); rewired envelope maximum (Form A, Form B); exceeds it?**\n")
    print("| port | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    for p in PORTS:
        row = []
        for v in VIEWS:
            r = J(N / "m4" / f"{p}_{c}_{v}_m4.json"); o = J(E / "map_v2_m4" / f"{p}_{c}_{v}_m4.json"); w = J(N / "rewired" / f"{p}_{c}_{v}_rewired.json")
            row.append(f"{r['form_A_mean']:.2f} / {r['form_B_mean']:.2f} ({o['form_A_mean']:.2f} / {o['form_B_mean']:.2f}); {w['null_envelope_A_max']:.3f}, {w['null_envelope_B_max']:.3f}; {'yes' if w['observed_exceeds_envelope_A'] and w['observed_exceeds_envelope_B'] else 'NO'}")
        print(f"| {p} | " + " | ".join(row) + " |")
    print("\n**Combined breakdown (corroboration or consistency above its null): label-shuffle null / rewired envelope, names-free (full run's label-shuffle value in brackets)**\n")
    print("| port | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    for p in PORTS:
        row = []
        for v in VIEWS:
            r = J(N / "m4" / f"{p}_{c}_{v}_m4.json"); o = J(E / "map_v2_m4" / f"{p}_{c}_{v}_m4.json"); w = J(N / "rewired" / f"{p}_{c}_{v}_rewired.json")
            row.append(f"{txt(r['combined_outcome'])} / {txt(w['combined_outcome_envelope'])} ({txt(o['combined_outcome'])})")
        print(f"| {p} | " + " | ".join(row) + " |")
    print("\n**Does gore > prboom-plus > Mocha > managed-doom hold (strict), per view, on three quantities; names-free [full run]**\n")
    print("| quantity | " + " | ".join(VIEWS) + " |\n|---|" + "---|" * len(VIEWS))
    qs = {"overall corroboration rate": lambda p, v, mode: (J(N / "m1" / f"{p}_{c}_{v}_m1.json") if mode == "n" else J(E / "map_v2_m1" / f"{p}_{c}_{v}_m1.json"))["corroboration_overall"],
          "combined breakdown share (label shuffle)": lambda p, v, mode: share((J(N / "m4" / f"{p}_{c}_{v}_m4.json") if mode == "n" else J(E / "map_v2_m4" / f"{p}_{c}_{v}_m4.json"))["combined_outcome"]),
          "mean Form A": lambda p, v, mode: (J(N / "m4" / f"{p}_{c}_{v}_m4.json") if mode == "n" else J(E / "map_v2_m4" / f"{p}_{c}_{v}_m4.json"))["form_A_mean"]}
    allok = {}
    for q, fn in qs.items():
        row = []; oks = []
        for v in VIEWS:
            nv = {p: fn(p, v, "n") for p in PORTS}; ov = {p: fn(p, v, "o") for p in PORTS}; oks.append(order_ok(nv))
            row.append(("holds" if order_ok(nv) else order_str(nv)) + (" [holds]" if order_ok(ov) else f" [{order_str(ov)}]"))
        allok[q] = all(oks); print(f"| {q} | " + " | ".join(row) + " |")
    print("\nholds in all five views: " + "; ".join(f"{q}: {'yes' if v else 'no'}" for q, v in allok.items()))
    if c == "full":
        print("\n**Strictest-confirmed: functions where the partner has fingerprints (not names), structure and behaviour all agreeing; names-free run (previous, MAP_V2_M5 full run)**\n")
        print("| port | functions | " + " | ".join(VIEWS) + " |\n|---|---|" + "---|" * len(VIEWS))
        for p in PORTS:
            n = J(N / "m2" / f"{p}_{c}_S0_m2.json")["functions"]
            print(f"| {p} | {n} | " + " | ".join(f"{J(N / 'm2' / f'{p}_{c}_{v}_m2.json')['strictest_F_G_behaviour']} ({J(E / 'map_v2_m5' / f'{p}_{v}_m5.json')['strictest_confirmed_without_N']})" for v in VIEWS) + " |")
