"""E19 M6 pilot analysis (stdlib only). Reads rater outputs (long CSV 'ITEM,LETTER,LABEL' and 'ITEM,BEST,X', or compact 'ITEM,labelstring,BEST' with S SAME, I SIMILAR, D DIFFERENT, C CANNOT_TELL) and key.json.
Reports per rater and for the pair: calibration (near-miss: no right answer; identical-text: partner is right), and for target items per port and registered state: the share where the rater's BEST is the claimed partner, the
claimed partner rated SAME, and SAME or SIMILAR; the share of items where the rater finds no candidate; both-rater consensus; Cohen's kappa over all candidate labels and on BEST. Wilson 95% intervals; cells under 20
items are marked inconclusive (a pilot of 30 per port is below that by design). Weighted estimates use the state weights N/n. 'Rater agreement with the state', never accuracy.
Usage: python e19_audit_analyze.py <key.json> <out.json> <rater_name>:<file_or_glob> ..."""
import sys, json, glob, math
from collections import Counter, defaultdict
FULL = {"S": "SAME", "I": "SIMILAR", "D": "DIFFERENT", "C": "CANNOT_TELL"}
def parse(files):
    R = defaultdict(lambda: dict(labels={}, best=None))
    for f in files:
        for ln in open(f):
            p = [x.strip() for x in ln.strip().split(",")]
            if len(p) != 3 or not p[0].startswith("I"): continue
            it, a, b = p
            if a == "BEST": R[it]["best"] = b.upper(); continue
            if a in "ABCDE" and len(a) == 1: R[it]["labels"][a] = b.upper(); continue
            if len(a) == 5 and set(a) <= set("SIDC"):
                for L, c in zip("ABCDE", a): R[it]["labels"][L] = FULL[c]
                R[it]["best"] = b.upper()
    return R
def wilson(k, n):
    if n == 0: return (None, None)
    p = k / n; z = 1.96; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return (round(c - h, 3), round(c + h, 3))
def kappa(a, b):
    n = len(a)
    if n == 0: return None
    cats = sorted(set(a) | set(b)); po = sum(x == y for x, y in zip(a, b)) / n; pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else None
def main():
    key = json.load(open(sys.argv[1])); raters = {}
    for spec in sys.argv[3:]: name, pat = spec.split(":", 1); raters[name] = parse(sorted(glob.glob(pat)))
    out = dict(items=len(key), raters={n: len(r) for n, r in raters.items()})
    def stat(sel, pred):
        ids = [i for i, k in key.items() if sel(k)]; n = len(ids); k_ = sum(1 for i in ids if pred(i)); lo, hi = wilson(k_, n); return dict(n=n, k=k_, share=(k_ / n if n else None), wilson=[lo, hi])
    for rn, R in raters.items():
        done = [i for i in key if i in R and R[i]["best"] is not None and len(R[i]["labels"]) >= 1]
        res = dict(rated=len(done))
        nm = [i for i in done if key[i]["kind"] == "near_miss"]; idn = [i for i in done if key[i]["kind"] == "identical"]
        res["near_miss"] = dict(n=len(nm), no_match_found=sum(1 for i in nm if R[i]["best"] == "NONE" and "SAME" not in R[i]["labels"].values()), says_none=sum(1 for i in nm if R[i]["best"] == "NONE"))
        res["identical"] = dict(n=len(idn), picks_partner=sum(1 for i in idn if R[i]["best"] == key[i]["partner_letter"]), partner_same=sum(1 for i in idn if R[i]["labels"].get(key[i]["partner_letter"]) == "SAME"))
        tg = [i for i in done if key[i]["kind"] == "target"]; cell = {}
        for port in ("gore", "mochadoom", "managed-doom", "prboom-plus"):
            for state in (None, "confirmed", "confirmed-with-dissent", "suggested", "split"):
                ids = [i for i in tg if key[i]["port"] == port and (state is None or key[i]["state"] == state)]; n = len(ids)
                if n == 0: continue
                def sh(f): k_ = sum(1 for i in ids if f(i)); return dict(k=k_, share=round(k_ / n, 3), wilson=wilson(k_, n))
                cell[f"{port}|{state or 'all'}"] = dict(n=n, picks_claimed=sh(lambda i: R[i]["best"] == key[i]["partner_letter"]), claimed_same=sh(lambda i: R[i]["labels"].get(key[i]["partner_letter"]) == "SAME"),
                    claimed_same_or_similar=sh(lambda i: R[i]["labels"].get(key[i]["partner_letter"]) in ("SAME", "SIMILAR")), finds_none=sh(lambda i: R[i]["best"] == "NONE"), inconclusive=n < 20)
        res["targets"] = cell; out.setdefault("by_rater", {})[rn] = res
    names = list(raters)
    if len(names) == 2:
        A, B = raters[names[0]], raters[names[1]]; both = [i for i in key if i in A and i in B and A[i]["best"] and B[i]["best"] and A[i]["labels"] and B[i]["labels"]]
        la, lb = [], []
        for i in both:
            for L in "ABCDE":
                if L in A[i]["labels"] and L in B[i]["labels"]: la.append(A[i]["labels"][L]); lb.append(B[i]["labels"][L])
        out["pair"] = dict(items_both=len(both), kappa_candidate_labels=kappa(la, lb), kappa_best=kappa([A[i]["best"] for i in both], [B[i]["best"] for i in both]), best_same_letter=sum(1 for i in both if A[i]["best"] == B[i]["best"]))
        tg = [i for i in both if key[i]["kind"] == "target"]; cell = {}
        for port in ("gore", "mochadoom", "managed-doom", "prboom-plus"):
            for state in (None, "confirmed", "confirmed-with-dissent", "suggested", "split"):
                ids = [i for i in tg if key[i]["port"] == port and (state is None or key[i]["state"] == state)]; n = len(ids)
                if n == 0: continue
                cl = lambda i: key[i]["partner_letter"]
                cell[f"{port}|{state or 'all'}"] = dict(n=n, both_pick_claimed=sum(1 for i in ids if A[i]["best"] == cl(i) and B[i]["best"] == cl(i)), strict_consensus_same=sum(1 for i in ids if A[i]["labels"].get(cl(i)) == "SAME" and B[i]["labels"].get(cl(i)) == "SAME"),
                    broad_consensus=sum(1 for i in ids if A[i]["labels"].get(cl(i)) in ("SAME", "SIMILAR") and B[i]["labels"].get(cl(i)) in ("SAME", "SIMILAR")), neither_finds_any=sum(1 for i in ids if A[i]["best"] == "NONE" and B[i]["best"] == "NONE"), inconclusive=n < 20)
        out["pair"]["consensus"] = cell
    json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "by_rater"}, indent=1)[:600])
    for rn, r in out.get("by_rater", {}).items(): print(rn, "rated", r["rated"], "| near-miss", r["near_miss"], "| identical", r["identical"])
if __name__ == "__main__": main()
