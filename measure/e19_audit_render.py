"""E19 M6 pilot, stage B (selfscan venv): blind every body (e19_blind.blind) and render rater batches. Usage: python e19_audit_render.py <items_raw.json> <out_dir> <strict|loose> [per_batch=12]
Writes <out>/batches/batch_NN.md (raters see these only), <out>/prompt.md, and <out>/key.json (item id -> kind, port, state, state_n, the claimed partner's letter; never shown to raters)."""
import sys, json
from pathlib import Path
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
from e19_blind import blind
LN = {"c": "C", "c_sharp": "C#", "java": "Java", "go": "Go"}
PROMPT = """You are an independent code reader. For each ITEM below you are shown a TARGET function and five CANDIDATE functions (A to E). The code has been anonymised: identifiers are renamed v1, v2, ... separately inside each function, comments and string contents are removed. Keywords, built-in types and common library calls are kept. The TARGET and the candidates come from different programs (the language of each is stated) and may be in different languages.

Task, for every item: decide, from the code alone, whether each candidate is the SAME function as the target (a direct port or translation doing the same job), SIMILAR (the same role with different details), DIFFERENT, or CANNOT_TELL. It is possible that none of the candidates is related to the target. Do not assume that one of them is right.

Answer ONLY with CSV lines, no commentary, in exactly this form (one block per item):
ITEM_ID,A,LABEL
ITEM_ID,B,LABEL
ITEM_ID,C,LABEL
ITEM_ID,D,LABEL
ITEM_ID,E,LABEL
ITEM_ID,BEST,X
where LABEL is SAME, SIMILAR, DIFFERENT or CANNOT_TELL, and X is the letter of the candidate you judge most likely to be the same function, or NONE. If a candidate letter does not exist for an item, omit that line.
"""
def main():
    raw = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); strict = sys.argv[3] == "strict"; per = int(sys.argv[4]) if len(sys.argv) > 4 else 12; (out / "batches").mkdir(parents=True, exist_ok=True); key = {}
    for k in range(0, len(raw), per):
        md = ["# Batch %02d\n" % (k // per + 1)]
        for it in raw[k:k + per]:
            md.append("## ITEM %s\n\n**TARGET** (%s):\n```\n%s\n```\n" % (it["id"], LN[it["lang"]], blind(it["body"], it["lang"], strict)))
            letters = "ABCDE"; pl = None
            for L_, c in zip(letters, it["cands"]):
                md.append("**CANDIDATE %s** (C):\n```\n%s\n```\n" % (L_, blind(c["body"], "c", strict)))
                if c["is_partner"]: pl = L_
            key[it["id"]] = dict(kind=it["kind"], port=it["port"], state=it["state"], state_n=it["state_n"], partner_letter=pl, port_fid=it["port_fid"], target_name=it["port_name"])
        (out / "batches" / ("batch_%02d.md" % (k // per + 1))).write_text("\n".join(md))
    (out / "prompt.md").write_text(PROMPT); json.dump(key, open(out / "key.json", "w"), indent=1)
    print("batches", (len(raw) + per - 1) // per, "items", len(raw), "mode", "strict" if strict else "loose")
if __name__ == "__main__": main()
