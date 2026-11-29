"""E20 step (iii), part 1: the CONFIRMATORY HOST LIST, defined deterministically (our code; no outcome of any kind, no partner proposal is read).
Amendment 2 v2, step (iii) + E20 v2 owner rule. Chain, with counts at each step:
  A. chocolate-doom screened scope (230 functions in the 16 simulation files)
  B. minus E15-inert, minus reached by < 5 of the 77 demos, minus any instrumented callee not entered by >= 1 demo  -> the 'eligible' set frozen by draw_feasibility.py
     (read from results/e20/feasibility_functions.json['eligible'], which that script wrote before any build; hot functions allowed)
  C. minus the 20 feasibility hosts (feasibility_functions.json['draw'])
  D. minus hosts that have an identical-text prboom-plus function (the E15 A3 'identical' list, screen/pb_identical_functions.json; the 48 near-identical are NOT excluded)
Usage: python confirmatory_hosts.py <feasibility_functions.json> <out.json>"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e20lib as L
fx = json.load(open(sys.argv[1])); ident = json.load(open(L.W / "screen/pb_identical_functions.json"))
elig = fx["eligible"]; feas = {d["name"] for d in fx["draw"]}; identical = set(ident["identical"])
c = elig; counts = dict(scope=fx["scope_n"], inert=fx["inert_n"], eligible_after_B=len(elig), dropped_in_B=fx["dropped"])
c = [r for r in c if r["name"] not in feas]; counts["after_minus_feasibility_20"] = len(c)
removed_ident = [r for r in c if r["name"] in identical]; c = [r for r in c if r["name"] not in identical]
counts["identical_text_hosts_removed"] = len(removed_ident); counts["confirmatory_hosts"] = len(c)
counts["near_identical_hosts_kept"] = sum(1 for r in c if r["name"] in set(ident["near_identical"]))
counts["feasibility_hosts_also_identical"] = len([r for r in elig if r["name"] in feas and r["name"] in identical])
counts["files"] = len({r["file"] for r in c}); counts["hot"] = sum(1 for r in c if r["hot"]); counts["usable_e15"] = sum(1 for r in c if r["usable"])
out = dict(script="demo/harness/e20/confirmatory_hosts.py", rule=__doc__.split("Usage")[0].strip(), counts=counts, hosts=sorted((dict(name=r["name"], file=r["file"], size=r["size"], reach=r["reach"], hot=r["hot"], usable=r["usable"]) for r in c), key=lambda r: r["name"]))
json.dump(out, open(sys.argv[2], "w"), indent=1); print(counts)
