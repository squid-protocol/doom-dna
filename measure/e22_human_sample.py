"""DOOM-E22 human spot check (owner as third reader; a limits check on the model audit, not a registered prediction).
Committed before the owner sees any item. Draws 20 items from the existing audit packets (seed 226):
managed-doom 8, room4doom 6, mochadoom 3, kocoa-doom 3; within each program 3/4 emitted pairs and 1/4 decoys
(rounded: managed 6+2, room4doom 4+2, mocha 2+1, kocoa 2+1), order shuffled. Builds a self-contained local HTML page
(third-party code: stays in WORK, never published). Scoring: human verdicts against the answer key and the two model
readers (agreement, confirmed share by stratum).
usage: python3 -I e22_human_sample.py build | score <ratings.csv>
"""
import csv, html, json, random, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
KEYDIR = REPO / "results" / "e22" / "audit"
WORK = Path("/srv/storage_16tb/projects/doom-e7-work/e22/audit")
PLAN = {"managed-doom": (6, 2), "room4doom": (4, 2), "mochadoom": (2, 1), "kocoa-doom": (2, 1)}
SEED = 226


def packet_items(prog):
    txt = open(WORK / f"{prog}_packet.md").read()
    out = {}
    for blk in txt.split("### ITEM ")[1:]:
        iid = blk.split("\n", 1)[0].strip()
        codes = re.findall(r"```\n(.*?)\n```", blk, re.S)
        lang = re.search(r"Function B \((.*?)\)", blk).group(1)
        out[iid] = (codes[0], codes[1], lang)
    return out


def build():
    rng = random.Random(SEED); chosen = []
    for prog, (n_em, n_dec) in PLAN.items():
        key = list(csv.DictReader(open(KEYDIR / f"{prog}_key.csv")))
        em = [k for k in key if k["stratum"] != "decoy"]; dec = [k for k in key if k["stratum"] == "decoy"]
        chosen += rng.sample(em, min(n_em, len(em))) + rng.sample(dec, min(n_dec, len(dec)))
    rng.shuffle(chosen)
    items, sel = [], []
    for n, k in enumerate(chosen, 1):
        a, b, lang = packet_items(k["program"])[k["item"]]
        hid = f"H{n:02d}"
        items.append({"id": hid, "a": a, "b": b, "lang": lang})
        sel.append({"human_id": hid, "item": k["item"], "program": k["program"], "stratum": k["stratum"]})
    with open(KEYDIR / "human_selection.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sel[0])); w.writeheader(); w.writerows(sel)
    page = TEMPLATE.replace("__ITEMS__", json.dumps(items))
    out = WORK / "human_check.html"; open(out, "w").write(page)
    print("wrote", out, "and", KEYDIR / "human_selection.csv")


def score(path):
    sel = {r["human_id"]: r for r in csv.DictReader(open(KEYDIR / "human_selection.csv"))}
    hum = {r["id"]: r["verdict"].upper() for r in csv.DictReader(open(path))}
    def model(reader, prog, item):
        p = KEYDIR / f"ratings_{reader}_{prog}.csv"
        return {r["item"]: r["verdict"].upper() for r in csv.DictReader(open(p))}.get(item)
    rows, agree = [], 0
    by = {}
    for hid, s in sel.items():
        h = hum.get(hid); c = model("claude", s["program"], s["item"]); g = model("gemini", s["program"], s["item"])
        cons = "SAME" if (c == "SAME" and g == "SAME") else "NOT"
        hb = "SAME" if h == "SAME" else ("UNDECIDABLE" if h == "UNDECIDABLE" else "NOT")
        agree += (hb == cons)
        st = "decoy" if s["stratum"] == "decoy" else "emitted"
        by.setdefault(st, [0, 0, 0])
        by[st][0] += (h == "SAME"); by[st][1] += (h not in (None, "UNDECIDABLE")); by[st][2] += (h == "UNDECIDABLE")
        rows.append((hid, s["program"], st, h, c, g))
    with open(KEYDIR / "E22_HUMAN_CHECK.md", "w") as fh:
        fh.write("# E22 human spot check (owner as third reader; limits check, not a registered prediction)\n\n")
        fh.write(f"Agreement of the owner with the two-model consensus (SAME vs not; undecidable counts as disagreement): {agree}/{len(rows)}\n\n")
        for st, (s_, n_, u_) in by.items():
            fh.write(f"* {st}: owner says SAME on {s_} of {n_} decided items ({u_} undecidable)\n")
        fh.write("\n| item | program | stratum | owner | claude | gemini |\n|---|---|---|---|---|---|\n")
        for r in rows: fh.write("| " + " | ".join(str(x) for x in r) + " |\n")
    print(open(KEYDIR / "E22_HUMAN_CHECK.md").read())


TEMPLATE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Twin Spot Check</title>
<style>
:root{--bg:#f7f7f5;--fg:#1d1d1b;--muted:#6b6b66;--card:#fff;--line:#deded8;--accent:#2f5d8a;--same:#2e7d4f;--diff:#a33b3b;--und:#8a6d1f;--code:#f1f1ec}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--fg:#e9e9e4;--muted:#9b9b94;--card:#1f1f1d;--line:#34342f;--accent:#7fb0de;--same:#5fbf86;--diff:#e07a7a;--und:#d6b35a;--code:#262623}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
header{padding:16px;border-bottom:1px solid var(--line);display:flex;gap:16px;align-items:center;flex-wrap:wrap}
h1{font-size:18px;margin:0}.muted{color:var(--muted)}main{padding:16px;max-width:1400px;margin:0 auto}
.rubric{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin-bottom:16px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media (max-width:800px){.pair{grid-template-columns:1fr}}
.pane{background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden}
.pane h2{font-size:13px;margin:0;padding:8px 12px;border-bottom:1px solid var(--line);color:var(--muted)}
pre{margin:0;padding:12px;background:var(--code);overflow:auto;max-height:65vh;font:12.5px/1.45 ui-monospace,Menlo,monospace;tab-size:4}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0;align-items:center}
button{font:inherit;padding:8px 14px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
button.v.sel{color:#fff}button.same.sel{background:var(--same);border-color:var(--same)}button.diff.sel{background:var(--diff);border-color:var(--diff)}button.und.sel{background:var(--und);border-color:var(--und)}
input[type=text]{flex:1;min-width:200px;font:inherit;padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg)}
.dots{display:flex;gap:4px;flex-wrap:wrap}.dot{width:22px;height:22px;border-radius:4px;border:1px solid var(--line);font-size:11px;display:grid;place-items:center;cursor:pointer}
.dot.done{background:var(--accent);color:#fff;border-color:var(--accent)}.dot.cur{outline:2px solid var(--accent)}
kbd{border:1px solid var(--line);border-radius:3px;padding:0 4px;font-size:12px}
</style></head><body>
<header><h1>Twin spot check</h1><span class="muted" id="prog"></span><div class="dots" id="dots"></div></header>
<main>
<div class="rubric"><b>Does Function B implement the same routine as Function A?</b> A is C; B is C or another language. Comments are removed and identifiers are replaced by placeholders (<code>id1</code>, <code>id2</code>…) numbered separately on each side, so matching numbers mean nothing. Allow for translation, renamed variables, being split into methods, and small edits.
<b>Same</b>: same role and logic. <b>Different</b>: different routines. <b>Undecidable</b>: not enough shown. Some items are deliberately wrong pairs. Keys: <kbd>S</kbd> <kbd>D</kbd> <kbd>U</kbd>, <kbd>←</kbd> <kbd>→</kbd> to move.</div>
<div class="pair"><div class="pane"><h2>Function A (C)</h2><pre id="a"></pre></div><div class="pane"><h2 id="bh">Function B</h2><pre id="b"></pre></div></div>
<div class="bar"><button id="prev">← Prev</button><button class="v same" data-v="SAME">Same (S)</button><button class="v diff" data-v="DIFFERENT">Different (D)</button><button class="v und" data-v="UNDECIDABLE">Undecidable (U)</button><input type="text" id="note" placeholder="Optional note"><button id="next">Next →</button></div>
<div class="bar"><button id="dl">Download results CSV</button><span class="muted" id="status"></span></div>
</main>
<script>
const ITEMS=__ITEMS__;const KEY="twin-spot-check-v1";let st={};try{st=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
let i=0;const $=id=>document.getElementById(id);
function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}
function render(){const it=ITEMS[i];$("a").textContent=it.a;$("b").textContent=it.b;$("bh").textContent="Function B ("+it.lang+")";
$("prog").textContent="Item "+(i+1)+" of "+ITEMS.length+" ("+it.id+")";const r=st[it.id]||{};
document.querySelectorAll("button.v").forEach(b=>b.classList.toggle("sel",b.dataset.v===r.v));$("note").value=r.n||"";
$("dots").innerHTML=ITEMS.map((x,k)=>`<div class="dot ${st[x.id]&&st[x.id].v?'done':''} ${k===i?'cur':''}" data-k="${k}">${k+1}</div>`).join("");
document.querySelectorAll(".dot").forEach(d=>d.onclick=()=>{i=+d.dataset.k;render()});
const n=ITEMS.filter(x=>st[x.id]&&st[x.id].v).length;$("status").textContent=n+" of "+ITEMS.length+" rated"}
function setv(v){const id=ITEMS[i].id;st[id]=Object.assign(st[id]||{},{v});save();render();if(i<ITEMS.length-1)setTimeout(()=>{i++;render()},150)}
document.querySelectorAll("button.v").forEach(b=>b.onclick=()=>setv(b.dataset.v));
$("note").oninput=e=>{const id=ITEMS[i].id;st[id]=Object.assign(st[id]||{},{n:e.target.value});save()};
$("prev").onclick=()=>{if(i>0){i--;render()}};$("next").onclick=()=>{if(i<ITEMS.length-1){i++;render()}};
document.addEventListener("keydown",e=>{if(e.target.tagName==="INPUT")return;const k=e.key.toLowerCase();
if(k==="s")setv("SAME");else if(k==="d")setv("DIFFERENT");else if(k==="u")setv("UNDECIDABLE");else if(k==="arrowright")$("next").click();else if(k==="arrowleft")$("prev").click()});
$("dl").onclick=()=>{const rows=[["id","verdict","note"]].concat(ITEMS.map(x=>[x.id,(st[x.id]||{}).v||"",'"'+((st[x.id]||{}).n||"").replace(/"/g,'""')+'"']));
const blob=new Blob([rows.map(r=>r.join(",")).join("\n")+"\n"],{type:"text/csv"});const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="human_ratings.csv";a.click()};
render();
</script></body></html>"""

if __name__ == "__main__":
    build() if sys.argv[1] == "build" else score(sys.argv[2])
