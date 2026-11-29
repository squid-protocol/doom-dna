"""DOOM-E22 layer monitor scoring (sections E, F, I; Amendment 1; choices F-5..F-7 in e22_monitor.py).
Committed before any monitor output is read. Reads results/e22/monitor/profile_*.csv and summary_*.json, writes
results/e22/monitor/E22_MONITOR_SCORES.md.
* Binary "kept" = state kept; observable = kept, changed or conflict (conflict counts as not kept).
* Strict rows for L: nominators of g* other than L >= 2.
* M1 as registered with its minimum of 30 rows (F-7 expects UNSCORABLE). M2 within each SL program (chocolate-doom
  excluded): phi(N, C) on rows whose g* was nominated by T or B, all four cells >= 5; second part = C kept among rows with
  T not kept and C observable (scorable with >= 10 rows); medians >= 0.20; >= 8 scorable programs; both keys must pass.
usage: python3 -I e22_monitor_score.py
"""
import csv, json, math, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e22_comments as E

M = HERE.parent / "results" / "e22" / "monitor"
SL = E.VF + E.BF + E.RA
LAYERS = ["N", "T", "B", "W", "C"]


def wilson(k, n, z=1.959964):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def obs(s): return s in ("kept", "changed", "conflict")


def load(prog):
    p = M / f"profile_{prog}.csv"
    if not p.exists(): return None
    rows = defaultdict(list)
    for r in csv.DictReader(open(p)):
        if r["anchor"] == "ok": rows[r["key"]].append(r)
    return rows


def strict(rows, L):
    return [r for r in rows if len([x for x in r["nominators"].split("+") if x and x != L]) >= 2]


def retention(rows, L):
    s = [r for r in strict(rows, L) if obs(r[L])]
    k = sum(r[L] == "kept" for r in s)
    return k, len(s)


def phi(rows):
    a = b = c = d = 0
    for r in rows:
        if not (obs(r["N"]) and obs(r["C"])): continue
        n, cc = r["N"] == "kept", r["C"] == "kept"
        a += n and cc; b += n and not cc; c += (not n) and cc; d += (not n) and not cc
    if min(a, b, c, d) < 5: return None, (a, b, c, d)
    den = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    return ((a * d - b * c) / den if den else None), (a, b, c, d)


def main():
    progs = [p for p in ["chocolate-doom"] + SL + E.TR + ["room4doom", "rust-doom"] + E.UN + E.SA if (M / f"profile_{p}.csv").exists()]
    data = {p: load(p) for p in progs}
    summ = {p: json.load(open(M / f"summary_{p}.json")) for p in progs}
    L_ = []
    w = L_.append
    w("# E22 layer monitor: generated scores (frozen code; registered analysis)\n")
    for key in ("hyb", "e12"):
        w(f"\n## Key: {key} ({'Amendment 1 name_hyb' if key == 'hyb' else 'registered E12 key'})\n")
        w("\n### Strict-row retention per layer (kept / observable strict rows)\n\n| program | class | anchored | " + " | ".join(LAYERS + ["W_N"]) + " |\n|---|---|---|" + "---|" * 6)
        for p in progs:
            rows = data[p].get(key, [])
            cells = []
            for L in LAYERS + ["W_N"]:
                k, n = retention(rows, L if L != "W_N" else "W") if L != "W_N" else (sum(r["W_N"] == "kept" for r in strict(rows, "W") if obs(r["W_N"])), sum(1 for r in strict(rows, "W") if obs(r["W_N"])))
                cells.append(f"{k}/{n} ({k / n:.2f})" if n else "-")
            w(f"| {p} | {E.CLASS[p]} | {len(rows)} | " + " | ".join(cells) + " |")
        # M1
        m1a, m1b, m1_note = [], [], []
        for p in ("mochadoom", "kocoa-doom", "gore"):
            k, n = retention(data.get(p, {}).get(key, []), "C"); m1a.append((p, k, n))
        for p in ("kocoa-doom", "managed-doom"):
            rows = [r for r in strict(data.get(p, {}).get(key, []), "C") if obs(r["C"]) and obs(r["B"]) and obs(r["W"])]
            m1b.append((p, len(rows), sum(r["C"] == "kept" for r in rows), sum(r["B"] == "kept" for r in rows), sum(r["W"] == "kept" for r in rows)))
        scorable_a = all(n >= 30 for _, _, n in m1a); scorable_b = all(n >= 30 for _, n, *_ in m1b)
        if not (scorable_a and scorable_b): m1 = "UNSCORABLE"
        else:
            m1 = "PASSED" if all(k / n >= 0.20 for _, k, n in m1a) and all(c > max(b, ww) for _, _, c, b, ww in m1b) else "FAILED"
        w(f"\n**M1 ({key}): {m1}.** (a) strict C rows: " + "; ".join(f"{p} {k}/{n}" for p, k, n in m1a) +
          ". (b) rows with C, B, W observable: " + "; ".join(f"{p} n={n} C {c} B {b} W {ww}" for p, n, c, b, ww in m1b) + "\n")
        # M2
        phis, shares, detail = [], [], []
        for p in SL:
            rows = data.get(p, {}).get(key, [])
            tb = [r for r in rows if ("T" in r["nominators"].split("+") or "B" in r["nominators"].split("+"))]
            ph, cells = phi(tb)
            sub = [r for r in rows if obs(r["T"]) and r["T"] != "kept" and obs(r["C"])]
            sh = (sum(r["C"] == "kept" for r in sub) / len(sub)) if len(sub) >= 10 else None
            if ph is not None: phis.append(ph)
            if sh is not None: shares.append(sh)
            detail.append(f"{p}: phi {ph if ph is None else round(ph, 3)} cells {cells}; C kept where T changed {sh if sh is None else round(sh, 3)} (n={len(sub)})")
        ok_n = len(phis) >= 8 and len(shares) >= 8
        mp = statistics.median(phis) if phis else float("nan"); ms = statistics.median(shares) if shares else float("nan")
        m2 = ("UNSCORABLE" if not ok_n else ("PASSED" if mp >= 0.20 and ms >= 0.20 else "FAILED"))
        w(f"\n**M2 ({key}): {m2}.** median phi(N, C) {mp:.3f} over {len(phis)} programs; median C kept where T changed {ms:.3f} over {len(shares)} programs.\n")
        for d in detail: w(f"* {d}")
        # TR descriptive
        w(f"\n### Translations at the name partner ({key}; descriptive, F-7)\n\n| program | rows nominated by N | C kept / observable | W_N kept / observable |\n|---|---|---|---|")
        for p in E.TR + ["room4doom"]:
            rows = [r for r in data.get(p, {}).get(key, []) if "N" in r["nominators"].split("+")]
            c = [r for r in rows if obs(r["C"])]; wn = [r for r in rows if obs(r["W_N"])]
            ck = sum(r["C"] == "kept" for r in c); wk = sum(r["W_N"] == "kept" for r in wn)
            w(f"| {p} | {len(rows)} | {ck}/{len(c)}" + (f" ({ck / len(c):.2f})" if c else "") + f" | {wk}/{len(wn)}" + (f" ({wk / len(wn):.2f})" if wn else "") + " |")
        # kinds
        w(f"\n### Kinds of pair ({key})\n\n| program | " + " | ".join(["full_twin", "translated_twin", "reshaped_twin", "disguised_copy", "namesake", "annotated_namesake", "other", "too_thin"]) + " |\n|---|" + "---|" * 8)
        for p in progs:
            k = summ[p][key]["kinds"]
            w(f"| {p} | " + " | ".join(str(k.get(x, 0)) for x in ["full_twin", "translated_twin", "reshaped_twin", "disguised_copy", "namesake", "annotated_namesake", "other", "too_thin"]) + " |")
        w(f"\n### Nulls ({key}): kept share at g* (real) vs shuffled anchors (mean of 25) vs harder null\n")
        for p in progs:
            nl = summ[p][key].get("null") or {}
            if not nl: continue
            fmt = lambda d: ", ".join(f"{L} {v:.2f}" for L, v in d.items() if v is not None)
            w(f"* {p}: real [{fmt(nl['real'])}] shuffled [{fmt(nl['shuffled_mean'])}] harder [{fmt(nl['harder'])}]")
    w("\n## Program meta\n")
    for p in progs:
        s = summ[p]; w(f"* {p}: B observable {s['B_observable']} ({s['B_accepted']} of {s['elig_p']}), T {s['T_observable']}, C {s['C_observable']}, rewire draws {s['rewire_draws']}, anchors hyb {s['hyb']['anchor']}")
    open(M / "E22_MONITOR_SCORES.md", "w").write("\n".join(L_) + "\n")
    print("wrote", M / "E22_MONITOR_SCORES.md")


if __name__ == "__main__":
    main()
