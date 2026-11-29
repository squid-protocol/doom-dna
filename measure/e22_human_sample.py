"""DOOM-E22 human spot check (owner as third reader; a limits check on the model audit, not a registered prediction).
Committed before the owner sees any item. Draws 20 items from the existing audit packets (seed 226):
managed-doom 8, room4doom 6, mochadoom 3, kocoa-doom 3; within each program 3/4 emitted pairs and 1/4 decoys
(rounded: managed 6+2, room4doom 4+2, mocha 2+1, kocoa 2+1), order shuffled. Builds a self-contained local HTML page
(third-party code: stays in WORK, never published). Scoring: human verdicts against the answer key and the two model
readers (agreement, confirmed share by stratum).
usage: python3 -I e22_human_sample.py build | score <ratings.csv>

A-5 (2026-11-29, owner request after starting): an optional line-alignment aid. It is computed from the shown code
only, never the answer key, and applied identically to decoys. Each line becomes a shape-token multiset (canonical
keywords, operators, numbers, strings, CALL); placeholders and type words are ignored. Lines are paired by a monotone
alignment maximising Dice similarity (pairs need >= 0.5; lines with fewer than 2 tokens are skipped). The page records
whether the aid was on when each item was rated (column `aid`). The same items and ids as before; saved progress is kept.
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


CANON = {"if": "IF", "else": "ELSE", "elif": "IF", "for": "LOOP", "while": "LOOP", "do": "LOOP", "foreach": "LOOP",
         "loop": "LOOP", "return": "RET", "break": "BRK", "continue": "CONT", "switch": "CASE", "case": "CASE",
         "when": "CASE", "match": "CASE", "default": "CASE", "true": "BOOL", "false": "BOOL", "null": "NULL",
         "NULL": "NULL", "nil": "NULL", "None": "NULL", "new": "NEW", "goto": "GOTO", "cond": "IF", "begin": "",
         "lambda": "", "define": ""}
TOKS = re.compile(r'0[xX][0-9a-fA-F]+|\d+\.\d+|\d+|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[A-Za-z_][A-Za-z0-9_]*|->|==|!=|<=|>=|&&|\|\||<<|>>|\+\+|--|[-+*/%<>=!&|^~?.]')
from collections import Counter as _C


def shape(line):
    raw = TOKS.findall(line); out = []
    for k, t in enumerate(raw):
        nxt = raw[k + 1] if k + 1 < len(raw) else ""
        if t[0].isdigit():
            try: out.append("N" + str(int(t, 16) if t.lower().startswith("0x") else (float(t) if "." in t else int(t))))
            except ValueError: out.append("N")
        elif t[0] in "\"'": out.append("STR")
        elif t[0].isalpha() or t[0] == "_":
            if t in CANON:
                if CANON[t]: out.append(CANON[t])
            elif nxt == "(": out.append("CALL")
            elif re.fullmatch(r"id\d+", t): out.append("ID")
        elif t == "->": out.append(".")
        elif t == "++": out.append("INC")
        elif t == "--": out.append("DEC")
        else: out.append(t)
    return _C(out)


def align(a_code, b_code):
    A = [shape(l) for l in a_code.split("\n")]; B = [shape(l) for l in b_code.split("\n")]
    def sim(x, y):
        if sum(x.values()) < 2 or sum(y.values()) < 2: return 0.0
        return 2 * sum((x & y).values()) / (sum(x.values()) + sum(y.values()))
    n, m = len(A), len(B)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]; P = [[None] * (m + 1) for _ in range(n + 1)]
    S = [[sim(A[i], B[j]) for j in range(m)] for i in range(n)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best, bp = D[i - 1][j], "u"
            if D[i][j - 1] > best: best, bp = D[i][j - 1], "l"
            s = S[i - 1][j - 1]
            if s >= 0.5 and D[i - 1][j - 1] + s > best: best, bp = D[i - 1][j - 1] + s, "d"
            D[i][j], P[i][j] = best, bp
    pairs, i, j = [], n, m
    while i > 0 and j > 0:
        bp = P[i][j]
        if bp == "d": pairs.append((i - 1, j - 1, round(S[i - 1][j - 1], 2))); i -= 1; j -= 1
        elif bp == "u": i -= 1
        else: j -= 1
    return pairs[::-1]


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
        items.append({"id": hid, "a": a, "b": b, "lang": lang, "al": align(a, b)})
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
.ln{display:block;padding:0 6px;border-radius:2px;min-height:1.45em}.ln .s{float:right;font-size:10px;color:var(--muted);margin-left:8px}
.ln.hot{outline:2px solid var(--accent);outline-offset:-1px}.ln.lone{opacity:.75}
.c0{background:#dcebf7}.c1{background:#fbe3c8}.c2{background:#dff0d8}.c3{background:#f3dcef}.c4{background:#fff3c4}.c5{background:#d9f1f0}.c6{background:#e8e0f6}.c7{background:#f6dede}
@media (prefers-color-scheme:dark){.c0{background:#1f3a52}.c1{background:#4a3520}.c2{background:#24402a}.c3{background:#43283f}.c4{background:#4a4220}.c5{background:#1f4442}.c6{background:#352c4d}.c7{background:#4a2626}}
label.aid{display:inline-flex;gap:6px;align-items:center;margin-top:8px}
</style></head><body>
<header><h1>Twin spot check</h1><span class="muted" id="prog"></span><div class="dots" id="dots"></div></header>
<main>
<div class="rubric"><b>Does Function B implement the same routine as Function A?</b> A is C; B is C or another language. Comments are removed and identifiers are replaced by placeholders (<code>id1</code>, <code>id2</code>…) numbered separately on each side, so matching numbers mean nothing. Allow for translation, renamed variables, being split into methods, and small edits.
<b>Same</b>: same role and logic. <b>Different</b>: different routines. <b>Undecidable</b>: not enough shown. Some items are deliberately wrong pairs. Keys: <kbd>S</kbd> <kbd>D</kbd> <kbd>U</kbd>, <kbd>←</kbd> <kbd>→</kbd> to move, <kbd>H</kbd> toggles highlighting.<br>
<label class="aid"><input type="checkbox" id="aid" checked> Highlight likely matching lines: an automatic guess from the code shown (statement shape: keywords, operators, numbers, calls), not from any answer. It can be wrong, and wrong pairs get highlights too. Same colour = paired lines; hover a line to outline its partner; the small number is the line similarity.</label></div>
<div class="pair"><div class="pane"><h2>Function A (C)</h2><pre id="a"></pre></div><div class="pane"><h2 id="bh">Function B</h2><pre id="b"></pre></div></div>
<div class="bar"><button id="prev">← Prev</button><button class="v same" data-v="SAME">Same (S)</button><button class="v diff" data-v="DIFFERENT">Different (D)</button><button class="v und" data-v="UNDECIDABLE">Undecidable (U)</button><input type="text" id="note" placeholder="Optional note"><button id="next">Next →</button></div>
<div class="bar"><button id="dl">Download results CSV</button><span class="muted" id="status"></span></div>
</main>
<script>
const ITEMS=__ITEMS__;const KEY="twin-spot-check-v1";let st={};try{st=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
let i=0;const $=id=>document.getElementById(id);
function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}
const esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
function paint(it){const on=$("aid").checked;const ma={},mb={};it.al.forEach((p,k)=>{ma[p[0]]=[p[1],k,p[2]];mb[p[1]]=[p[0],k,p[2]]});
const lines=(txt,mine,side)=>txt.split("\n").map((l,n)=>{const m=mine[n];const cls=on&&m?" c"+(m[1]%8):(on?" lone":"");
const s=on&&m?`<span class="s">${m[2].toFixed(2)}</span>`:"";return `<span class="ln${cls}" data-side="${side}" data-n="${n}" data-p="${m&&on?m[0]:""}">${s}${esc(l)||" "}</span>`}).join("");
$("a").innerHTML=lines(it.a,ma,"a");$("b").innerHTML=lines(it.b,mb,"b");
document.querySelectorAll(".ln").forEach(el=>{el.onmouseenter=()=>{const p=el.dataset.p;if(p==="")return;const other=el.dataset.side==="a"?"b":"a";
const t=document.querySelector(`#${other} .ln[data-n="${p}"]`);el.classList.add("hot");if(t){t.classList.add("hot");t.scrollIntoView({block:"nearest"})}};
el.onmouseleave=()=>document.querySelectorAll(".hot").forEach(x=>x.classList.remove("hot"))})}
$("aid").onchange=()=>{try{localStorage.setItem(KEY+"-aid",$("aid").checked?"1":"0")}catch(e){}paint(ITEMS[i])};
try{const v=localStorage.getItem(KEY+"-aid");if(v==="0")$("aid").checked=false}catch(e){}
function render(){const it=ITEMS[i];paint(it);$("bh").textContent="Function B ("+it.lang+")";
$("prog").textContent="Item "+(i+1)+" of "+ITEMS.length+" ("+it.id+")";const r=st[it.id]||{};
document.querySelectorAll("button.v").forEach(b=>b.classList.toggle("sel",b.dataset.v===r.v));$("note").value=r.n||"";
$("dots").innerHTML=ITEMS.map((x,k)=>`<div class="dot ${st[x.id]&&st[x.id].v?'done':''} ${k===i?'cur':''}" data-k="${k}">${k+1}</div>`).join("");
document.querySelectorAll(".dot").forEach(d=>d.onclick=()=>{i=+d.dataset.k;render()});
const n=ITEMS.filter(x=>st[x.id]&&st[x.id].v).length;$("status").textContent=n+" of "+ITEMS.length+" rated"}
function setv(v){const id=ITEMS[i].id;st[id]=Object.assign(st[id]||{},{v,aid:$("aid").checked?1:0});save();render();if(i<ITEMS.length-1)setTimeout(()=>{i++;render()},150)}
document.querySelectorAll("button.v").forEach(b=>b.onclick=()=>setv(b.dataset.v));
$("note").oninput=e=>{const id=ITEMS[i].id;st[id]=Object.assign(st[id]||{},{n:e.target.value});save()};
$("prev").onclick=()=>{if(i>0){i--;render()}};$("next").onclick=()=>{if(i<ITEMS.length-1){i++;render()}};
document.addEventListener("keydown",e=>{if(e.target.tagName==="INPUT")return;const k=e.key.toLowerCase();
if(k==="h"){$("aid").checked=!$("aid").checked;$("aid").onchange();return}if(k==="s")setv("SAME");else if(k==="d")setv("DIFFERENT");else if(k==="u")setv("UNDECIDABLE");else if(k==="arrowright")$("next").click();else if(k==="arrowleft")$("prev").click()});
$("dl").onclick=()=>{const rows=[["id","verdict","aid","note"]].concat(ITEMS.map(x=>[x.id,(st[x.id]||{}).v||"",(st[x.id]||{}).aid===undefined?"":(st[x.id]||{}).aid,'"'+((st[x.id]||{}).n||"").replace(/"/g,'""')+'"']));
const blob=new Blob([rows.map(r=>r.join(",")).join("\n")+"\n"],{type:"text/csv"});const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="human_ratings.csv";a.click()};
render();
</script></body></html>"""

if __name__ == "__main__":
    build() if sys.argv[1] == "build" else score(sys.argv[2])
