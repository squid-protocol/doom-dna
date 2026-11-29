"""E20 exploratory TEXT-AUDIT sheet generator and un-shuffler (our code; frozen before the swaps run). Protocol: results/e20/EXPLORATORY_PROTOCOLS.md.
make:  python audit_sheet.py make <plan.json> <manifest.json> <rows.jsonl> <out_dir> [--anchors 4]
   Items = every PASSING decoy (all kinds) + every PASSING method-chosen pair that is not near-identical + a seeded few near-identical passing method pairs as anchors + every UNFOUND PASSER of the recall subset
   (a recall passer proposed by no channel). Shuffled with seed 20260430; each item shows only the TWO FUNCTION TEXTS, in random order as FUNC_A / FUNC_B, with the two function names replaced by those tokens.
   NO channel, host name, file, outcome, role or similarity appears on the sheet; the key (sheet id -> alternate id, which side is host) is written to a separate file and is not opened until all verdicts are recorded.
apply: python audit_sheet.py apply <key.json> <verdicts_by_sheet_id.json> <out_verdicts_by_alt.json>   (verdict values: equivalent | different | unclear)"""
import json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "difflocalize"))
SEED = 20260430
def make(plan_f, man_f, rows_f, out_dir, anchors=4):
    import e20lib as L, build_e20 as B, analyse_exploratory as A
    plan = json.load(open(plan_f)); man = json.load(open(man_f)); rows = [json.loads(l) for l in open(rows_f) if l.strip()]
    D = A.load(plan, man, rows); its = [i for i in D["items"].values() if i["label"] == "PASS"]
    scope, act = B.load_scope(); ctx = B.Ctx(scope, act)
    pick = {}
    for i in its:
        if any(r.startswith("decoy") for r in i["roles"]): pick[i["id"]] = "passing decoy"
    prim = [i for i in its if "method" in i["roles"] and not i["near_identical"] and i["id"] not in pick]
    for i in prim: pick[i["id"]] = "passing method pair"
    ni = sorted((i for i in its if "method" in i["roles"] and i["near_identical"] and i["id"] not in pick), key=lambda i: i["id"]); random.Random(f"{SEED}|anchors").shuffle(ni)
    for i in ni[:anchors]: pick[i["id"]] = "anchor (near-identical passing method pair)"
    recall_hosts = set(plan["recall"]["hosts"])
    for i in its:
        if "recall" in i["roles"] and i["host"] in recall_hosts and not i["proposers"] and i["id"] not in pick: pick[i["id"]] = "unfound passer"
    ids = sorted(pick); random.Random(f"{SEED}|shuffle").shuffle(ids); out = Path(out_dir); out.mkdir(parents=True, exist_ok=True); key = {}; md = ["# Text audit sheet (function text only)", "",
        "For each item: are FUNC_A and FUNC_B interchangeable, i.e. do they compute the same thing for the same inputs and have the same effects (up to naming, layout and refactoring)? Verdict: equivalent / different / unclear, with one line of reason.", ""]
    for n, aid in enumerate(ids, 1):
        a = D["items"][aid]; tree = a["donor"].split(":")[0]; xs, xf = ctx.hfun[a["X"]]; ys, yf = (ctx.hfun if tree == "host" else ctx.dfun)[a["Y"]]; flip = random.Random(f"{SEED}|flip|{aid}").random() < 0.5
        tx, ty = xf["text"], yf["text"]; tx = re.sub(rf"\b{re.escape(a['X'])}\b", "FUNC_A" if not flip else "FUNC_B", tx); ty = re.sub(rf"\b{re.escape(a['Y'])}\b", "FUNC_B" if not flip else "FUNC_A", ty)
        first, second = (tx, ty) if not flip else (ty, tx); sid = f"S{n:03d}"; key[sid] = dict(alt=aid, kind=pick[aid], host_side="A" if not flip else "B")
        md += [f"## {sid}", "", "### FUNC_A", "```c", first.rstrip(), "```", "", "### FUNC_B", "```c", second.rstrip(), "```", ""]
    (out / "audit_sheet.md").write_text("\n".join(md)); (out / "audit_key.json").write_text(json.dumps(key, indent=1)); (out / "audit_verdicts_template.json").write_text(json.dumps({s: dict(verdict="", note="") for s in key}, indent=1))
    kinds = {}
    for v in key.values(): kinds[v["kind"]] = kinds.get(v["kind"], 0) + 1
    print("sheet items", len(key), kinds)
def apply(key_f, verd_f, out_f):
    key = json.load(open(key_f)); v = json.load(open(verd_f)); out = {}
    for sid, k in key.items():
        if sid in v and v[sid].get("verdict") in ("equivalent", "different", "unclear"): out[str(k["alt"])] = dict(v[sid], sheet=sid, kind=k["kind"])
    json.dump(out, open(out_f, "w"), indent=1); print(len(out), "verdicts mapped to alternates of", len(key))
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "make": make(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[sys.argv.index("--anchors") + 1]) if "--anchors" in sys.argv else 4)
    else: apply(sys.argv[2], sys.argv[3], sys.argv[4])
