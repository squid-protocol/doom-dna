"""Figures for the README and docs/EXPERIMENTS.md (descriptive; reads committed results only).

  docs/media/family_tree.png       the family tree the programs claim (declared lineage), coloured by how each was built
  docs/media/comment_survival.png  share of linuxdoom's comment paragraphs found again in each program
  docs/media/layer_atlas.png       per port and layer, the share of linuxdoom functions whose layer was kept (E22/E23)
  docs/media/layer_stages.png      the same, averaged by kind of port: layers come off in stages as ports drift
  docs/media/progenitors.png       per subsystem of linuxdoom's call graph, which progenitor each port's functions trace to

usage: python3 -I measure/readme_figures.py
"""
import csv, json, subprocess
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "docs" / "media"; OUT.mkdir(parents=True, exist_ok=True)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

# How each program was built (from manifest/manifest.csv, manifest/e7_groups.csv and manifest/e7_new.csv)
CATS = [  # key, label, colour (reference palette, light; validated)
    ("orig", "The original (linuxdoom, 1997)", INK),
    ("fork", "Ports and forks in C/C++", "#257de0"),
    ("trans", "Translated into another language", "#f47230"),
    ("scratch", "Engines rebuilt from scratch", "#00b894"),
    ("alike", "DOOM-like games (by people)", "#f2a600"),
    ("agent", "DOOM-like games (by AI agents)", "#ee7fac"),
    ("ctrl", "Unrelated control programs", "#b3b3b3"),
]
COL = {k: c for k, _, c in CATS}
FORKS = ("chocolate-doom crispy-doom doomgeneric doomretro prboom-plus dsda-doom woof eternity odamex gzdoom doom-wasm fastdoom "
         "puredoom doom-ios doom3-bfg doom-ascii srb2 doomsday edge-classic nugget-doom inter-doom sdl-doom doom3do mood "
         "cydoomgeneric derp d2k cpp-doom broom").split()
TRANS = {"gore": "Go", "managed-doom": "C#", "mochadoom": "Java", "kocoa-doom": "Kotlin", "doom-scheme": "Scheme",
         "dartdoom": "Dart", "doo-cr": "Crystal", "doomf77": "Fortran", "sqldoom": "SQL"}
SCRATCH = {"room4doom": "Rust", "rust-doom": "Rust", "helion": "C#", "fsharp-doom": "F#", "cssdoom": "JavaScript",
           "doom-fx": "SNES assembly", "iron-doom": "Rust", "doome": "Rust", "doomarkable": "Rust (wrapper)"}
ALIKE = {"fps-cob": "COBOL", "DOOM-style-Game": "Python", "goom3d": "Go"}
AGENT = {"agentic-cobol-doom-cc": "COBOL, by Claude", "agentic-cobol-doom-codex": "COBOL, by Codex"}
CTRL = "lua quake quake2 nginx leveldb curl libuv carddemo-cobol-ctrl c-raycasting c-raycasting2 bubbletea macroquad".split()


def cat(p):
    if p == "linuxdoom": return "orig"
    if p in FORKS: return "fork"
    if p in TRANS: return "trans"
    if p in SCRATCH: return "scratch"
    if p in ALIKE: return "alike"
    if p in AGENT: return "agent"
    if p in CTRL: return "ctrl"
    return None


def style(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=INK2, length=0)


# ------------------------------------------------------------------ 1. the claimed family tree (graphviz)
def family_tree():
    groups = {r["name"]: r for r in csv.DictReader(open(REPO / "manifest" / "e7_groups.csv"))}
    parent = {n: r["declared_parent"] for n, r in groups.items() if r.get("declared_parent")}
    for r in csv.DictReader(open(REPO / "manifest" / "e7_new.csv")):
        if r.get("expected_family_anchor"): parent[r["name"]] = r["expected_family_anchor"]
    parent["cydoomgeneric"] = "doomgeneric"           # README: doomgeneric with Python bindings
    dashed = {"iron-doom": "chocolate-doom", "room4doom": "doom3do"}   # declared source, rewritten from scratch
    lang = {n: r["primary_language"] for n, r in groups.items()}
    lang.update({k: v for d in (TRANS, SCRATCH, ALIKE, AGENT) for k, v in d.items()})
    pretty = {"c": "C", "cpp": "C++", "c++": "C++"}
    nodes = ["linuxdoom"] + FORKS + list(TRANS) + list(SCRATCH) + list(ALIKE) + list(AGENT)
    L = ['digraph G {', 'graph [rankdir=LR, bgcolor="white", nodesep=0.08, ranksep=0.45, fontname="Helvetica", pad=0.3];',
         'node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, penwidth=0, margin="0.08,0.03"];',
         'edge [color="#9c9c9c", arrowsize=0.5, penwidth=1.1];']
    for n in nodes:
        c = cat(n); fc = "white" if c in ("orig", "fork") else INK
        lab = f"{n}\\n{pretty.get(lang.get(n, ''), lang.get(n, ''))}"
        L.append(f'"{n}" [label="{lab}", fillcolor="{COL[c]}", fontcolor="{fc}"];')
    for n in nodes:
        if n in parent and parent[n] in nodes: L.append(f'"{parent[n]}" -> "{n}";')
    for n, p in dashed.items(): L.append(f'"{p}" -> "{n}" [style=dashed, label=" declared, rebuilt", fontsize=9, fontcolor="{INK2}"];')
    free = [n for n in nodes if n != "linuxdoom" and n not in parent and n not in dashed]
    L.append('subgraph cluster_free { label="no parent named in the corpus (colour = how it was built)"; fontsize=12; fontcolor="#666666"; style="rounded,dashed"; color="#cccccc";')
    L += [f'"{n}";' for n in free] + ['}']
    L.append('subgraph cluster_legend { label="How each program was built"; fontsize=12; fontcolor="#191919"; style="rounded"; color="#cccccc"; rank=same;')
    for k, lab, c in CATS[:-1]:
        fc = "white" if k in ("orig", "fork") else INK
        L.append(f'"legend_{k}" [label="{lab}", fillcolor="{c}", fontcolor="{fc}"];')
    L.append('}')
    L.append('"legend_orig" -> "linuxdoom" [style=invis];')
    L.append('}')
    dot = OUT / "family_tree.dot"; dot.write_text("\n".join(L))
    subprocess.run(["dot", "-Tpng", "-Gdpi=130", str(dot), "-o", str(OUT / "family_tree.png")], check=True)
    dot.unlink()


# ------------------------------------------------------------------ 2. comment survival
def comment_survival():
    rows = [r for r in csv.DictReader(open(REPO / "followups" / "comment-survival" / "summary.csv"))
            if cat(r["program"]) and r["contain_ge_0.8"] not in ("", None)]
    order = [k for k, _, _ in CATS if k != "orig"]
    rows.sort(key=lambda r: (order.index(cat(r["program"])), -float(r["contain_ge_0.8"])))
    n = len(rows); fig, ax = plt.subplots(figsize=(8.6, 0.21 * n + 1.6), dpi=150)
    y = list(range(n))[::-1]
    for yi, r in zip(y, rows):
        v = float(r["contain_ge_0.8"]); c = cat(r["program"])
        ax.barh(yi, v, height=0.72, color=COL[c], edgecolor="white", linewidth=0)
        ax.text(v + 0.008, yi, f"{v:.0%}" if v >= 0.005 else "0%", va="center", fontsize=7.5, color=INK2)
    ax.set_yticks(y); ax.set_yticklabels([r["program"] for r in rows], fontsize=8, color=INK)
    ax.set_xlim(0, 1.08); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True); style(ax)
    ax.set_xlabel("linuxdoom comment paragraphs found again (at least 80% of their words)", fontsize=9, color=INK2)
    ax.set_title("Comments survive wherever code was copied, even into Java, Kotlin, Crystal and Go,\nand nowhere else",
                 fontsize=11, color=INK, loc="left")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for k, _, c in CATS if k != "orig"]
    ax.legend(handles, [l for k, l, _ in CATS if k != "orig"], loc="lower right", fontsize=8, frameon=False)
    ax.set_ylim(-0.7, n - 0.3)
    fig.tight_layout(); fig.savefig(OUT / "comment_survival.png", facecolor="white"); plt.close(fig)


# ------------------------------------------------------------------ 3. layer atlas
def layer_atlas():
    a = json.load(open(REPO / "results" / "e23" / "atlas" / "atlas.json"))["rows"]
    ports = sorted({(r["port_order"], r["port"], r["class_label"], r["language"]) for r in a})
    layers = sorted({(r["layer_order"], r["layer"]) for r in a})
    val = {(r["port"], r["layer"]): r["share"] for r in a}
    cmap = LinearSegmentedColormap.from_list("blue", ["#eef4fc", "#9dc3f0", "#257de0", "#0d3d7a"])
    fig, ax = plt.subplots(figsize=(8.4, 0.3 * len(ports) + 1.9), dpi=150)
    for i, (_, p, cl, lg) in enumerate(ports):
        for j, (_, l) in enumerate(layers):
            v = val.get((p, l))
            if v is None:
                ax.add_patch(plt.Rectangle((j, i), 0.94, 0.88, facecolor="white", edgecolor=GRID, hatch="///", linewidth=0.6))
                continue
            ax.add_patch(plt.Rectangle((j, i), 0.94, 0.88, facecolor=cmap(v), linewidth=0))
            ax.text(j + 0.47, i + 0.46, f"{v:.2f}", ha="center", va="center", fontsize=7, color="white" if v > 0.55 else INK)
    ax.set_xlim(0, len(layers)); ax.set_ylim(len(ports), -0.1)
    ax.set_xticks([j + 0.47 for j in range(len(layers))]); ax.set_xticklabels([l.replace(" ", "\n", 1) for _, l in layers], fontsize=8.5, color=INK, rotation=0)
    ax.xaxis.tick_top()
    ax.set_yticks([i + 0.44 for i in range(len(ports))])
    ax.set_yticklabels([f"{p}  ({lg})" if lg != "C/C++" else p for _, p, _, lg in ports], fontsize=8, color=INK)
    prev = None
    for i, (_, p, cl, _) in enumerate(ports):
        if cl != prev:
            ax.text(len(layers) + 0.15, i + 0.44, cl, fontsize=8, color=INK2, va="center")
            if prev is not None: ax.axhline(i - 0.06, color=INK2, linewidth=0.6, xmin=0, xmax=1)
            prev = cl
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("What survives, port by port: share of linuxdoom functions whose layer was kept at the matched partner\n"
                 "(hatched = cannot be measured there, e.g. code text across languages)", fontsize=9.5, color=INK, loc="left", pad=26)
    fig.tight_layout(); fig.savefig(OUT / "layer_atlas.png", facecolor="white", bbox_inches="tight"); plt.close(fig)


def layer_stages():
    a = json.load(open(REPO / "results" / "e23" / "atlas" / "atlas.json"))["rows"]
    classes = ["Vanilla forks", "Boom family", "Translations", "Re-architected engines", "From-scratch rewrites"]
    layers = sorted({(r["layer_order"], r["layer"]) for r in a if r["layer_code"] != "W_N"})
    from collections import defaultdict
    acc = defaultdict(list)
    for r in a:
        if r["class_label"] in classes and r["share"] is not None: acc[(r["class_label"], r["layer"])].append(r["share"])
    cmap = LinearSegmentedColormap.from_list("blue", ["#eef4fc", "#9dc3f0", "#257de0", "#0d3d7a"])
    fig, ax = plt.subplots(figsize=(8.6, 3.5), dpi=150)
    for i, c in enumerate(classes):
        for j, (_, l) in enumerate(layers):
            v = acc.get((c, l))
            if not v:
                ax.add_patch(plt.Rectangle((j, i), 0.94, 0.88, facecolor="white", edgecolor=GRID, hatch="///", linewidth=0.6)); continue
            m = sum(v) / len(v)
            ax.add_patch(plt.Rectangle((j, i), 0.94, 0.88, facecolor=cmap(m), linewidth=0))
            ax.text(j + 0.47, i + 0.46, f"{m:.2f}", ha="center", va="center", fontsize=8, color="white" if m > 0.55 else INK)
    ax.set_xlim(0, len(layers)); ax.set_ylim(len(classes), -0.1)
    ax.set_xticks([j + 0.47 for j in range(len(layers))]); ax.set_xticklabels([l.replace(" ", "\n", 1) for _, l in layers], fontsize=8.5, color=INK)
    ax.xaxis.tick_top(); ax.set_yticks([i + 0.44 for i in range(len(classes))])
    ax.set_yticklabels(["Close C forks", "Boom-family forks", "Translations\n(Go, Java, Kotlin, C#, Dart, Scheme)", "Re-architected engines", "Rust rewrite (room4doom)"], fontsize=8.5, color=INK)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("Layers come off in stages as a port drifts: average share of linuxdoom functions whose layer was kept\n"
                 "(hatched = cannot be measured there, e.g. code text across languages; names help pick partners, so read names as an upper bound)",
                 fontsize=9, color=INK, loc="left", pad=26)
    fig.tight_layout(); fig.savefig(OUT / "layer_stages.png", facecolor="white", bbox_inches="tight"); plt.close(fig)


PROG = [("linuxdoom", "linuxdoom (direct)", INK), ("chocolate-doom", "Chocolate Doom", "#257de0"), ("prboom-plus", "PrBoom+", "#f47230"),
        ("doomgeneric", "doomgeneric", "#00b894"), ("woof", "Woof", "#f2a600")]


def progenitors():
    d = json.load(open(REPO / "article" / "subsystem_map_data.json"))
    subs = [s.split(": ", 1)[1] for s in d["subsystems"]]
    ports = [("crispy-doom", "crispy-doom: mostly Chocolate Doom, its parent"), ("nugget-doom", "nugget-doom: mostly Woof, its parent"),
             ("doom-ios", "doom-ios: id's iPhone port, carrying PrBoom+ it never declares"), ("gore", "gore (Go): straight from linuxdoom")]
    fig, axes = plt.subplots(len(ports), 1, figsize=(8.8, 2.05 * len(ports) + 0.9), dpi=150, sharex=True)
    for ax, (p, title) in zip(axes, ports):
        tr = d["ports"][p]["tracks"]
        for k, track in enumerate(tr):
            bottom = 0
            for src, _, col in PROG:
                n = sum(1 for f in track if f[2] == src)
                if n: ax.bar(k, n, bottom=bottom, width=0.78, color=col, edgecolor="white", linewidth=0.8)
                bottom += n
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
        ax.yaxis.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True); style(ax)
        ax.tick_params(axis="y", labelsize=7.5)
    axes[-1].set_xticks(range(len(subs))); axes[-1].set_xticklabels(subs, rotation=55, ha="right", fontsize=8, color=INK)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in PROG]
    fig.legend(handles, [l for _, l, _ in PROG], loc="upper center", ncol=5, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.supylabel("functions traced", fontsize=8.5, color=INK2)
    fig.suptitle("Each port's functions, sorted into linuxdoom's 16 call-graph subsystems and coloured by the progenitor they trace to",
                 fontsize=9.5, color=INK, y=1.035)
    fig.tight_layout(); fig.savefig(OUT / "progenitors.png", facecolor="white", bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    family_tree(); comment_survival(); layer_atlas(); layer_stages(); progenitors(); print("written to", OUT)
