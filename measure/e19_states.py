"""E19 stage 1: per-pair evidence states, family aggregation, partner selection and named states (preregistration E19_TWIN_ASSEMBLY.md sections E and F).
Pure logic, no data loading: a data layer (stage 2) supplies each channel's top-5 lists, direct scores, cutoffs and medians. Nothing here fits anything.

Per channel and pair (i, j) the state is one of: agree, contradict, silent, unscorable.
  continuous channel (G2, C, L): agree  = j is i's directed best hit and its score is beyond the size/reach-matched cutoff.
                                  contradict = (best hit j' != j is beyond the cutoff AND j is outside the channel's top-k for i)
                                               OR (j is NOT beyond the cutoff AND the direct score of (i, j) is worse than the random-pair median; ties at equal score are optimistic).
  discrete channel (N, F):        agree = (i, j) is in the channel's emitted set; contradict = the channel emitted some other partner j' for i and not j.
Family: agrees when at least one channel agrees and none contradicts; contradicts when at least one contradicts and none agrees; a family with one agreeing and one contradicting channel is an
INTRA-FAMILY CONFLICT (neither; counted separately). a = families agreeing (0 to 3); c = families contradicting.
Partner j*(i): over the candidate set (union of each channel's top candidates and emitted partners) the pair with highest a, then highest mean percentile of its agreeing channels
(N and F count 1.0), then lowest id. Contradictions never steer the choice. States: confirmed (a>=2,c=0), confirmed-with-dissent (a>=2,c>=1), suggested (a=1,c=0), split (a=1,c>=1),
opposed (a=0,c>=1), unsupported (a=0,c=0, at least one family scorable), unobservable (no family scorable)."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Iterable

AGREE, CONTRADICT, SILENT, UNSCORABLE = "agree", "contradict", "silent", "unscorable"
FAMILIES = ("text", "structure", "behaviour")

@dataclass
class Channel:
    name: str
    family: str
    discrete: bool = False
    higher_is_better: bool = False
    scorable: Callable[[int], bool] = lambda i: True
    top: Callable[[int], list] = lambda i: []              # continuous: [(ref_id, score)] best first; discrete: unused
    emitted: Callable[[int], set] = lambda i: set()        # discrete: {ref_id} emitted for port function i
    score: Callable[[int, int], "float | None"] = lambda i, j: None   # direct score of any pair, None if unavailable
    cutoff: Callable[[int], float] = lambda i: 0.0         # agree bar for port function i (matched stratum)
    median: Callable[[int], float] = lambda i: 0.0         # random-pair median of i's stratum
    percentile: Callable[[int, int], float] = lambda i, j: 1.0   # within-port percentile of the pair's score in [0, 1]

def _beyond(ch: Channel, s: float, bar: float) -> bool:
    return s >= bar if ch.higher_is_better else s <= bar

def _worse_than(ch: Channel, s: float, ref: float) -> bool:
    return s < ref if ch.higher_is_better else s > ref   # strictly worse; equal is a tie, counted optimistically (not worse)

def channel_state(ch: Channel, i: int, j: int, topk: int = 5) -> str:
    if not ch.scorable(i): return UNSCORABLE
    if ch.discrete:
        em = ch.emitted(i)
        if j in em: return AGREE
        return CONTRADICT if em else SILENT
    top = ch.top(i)
    if not top: return SILENT
    best, s_best = top[0]; bar = ch.cutoff(i); ranks = [r for r, _ in top[:topk]]
    sj = ch.score(i, j)
    if best == j and _beyond(ch, s_best, bar): return AGREE
    if best != j and _beyond(ch, s_best, bar) and j not in ranks: return CONTRADICT
    if sj is not None and not _beyond(ch, sj, bar) and _worse_than(ch, sj, ch.median(i)): return CONTRADICT
    return SILENT

@dataclass
class PairEvidence:
    i: int; j: int
    channel_states: dict
    family_states: dict
    a: int; c: int
    intra_family: list = field(default_factory=list)
    mean_percentile: float = 0.0

def evidence(channels: Iterable[Channel], i: int, j: int, topk: int = 5) -> PairEvidence:
    cs = {}; fam_sets = {f: [] for f in FAMILIES}
    for ch in channels:
        st = channel_state(ch, i, j, topk); cs[ch.name] = st; fam_sets[ch.family].append((ch, st))
    fs, intra = {}, []; pcts = []
    for f, items in fam_sets.items():
        sts = [s for _, s in items]
        if all(s == UNSCORABLE for s in sts) or not sts: fs[f] = UNSCORABLE; continue
        ag, co = AGREE in sts, CONTRADICT in sts
        if ag and co: fs[f] = SILENT; intra.append(f)
        elif ag:
            fs[f] = AGREE; pcts += [1.0 if ch.discrete else ch.percentile(i, j) for ch, s in items if s == AGREE]
        elif co: fs[f] = CONTRADICT
        else: fs[f] = SILENT
    a = sum(1 for s in fs.values() if s == AGREE); c = sum(1 for s in fs.values() if s == CONTRADICT)
    return PairEvidence(i, j, cs, fs, a, c, intra, (sum(pcts) / len(pcts)) if pcts else 0.0)

def candidates(channels: Iterable[Channel], i: int) -> set:
    out = set()
    for ch in channels:
        if not ch.scorable(i): continue
        out |= set(ch.emitted(i)) if ch.discrete else {r for r, _ in ch.top(i)}
    return out

def partner(channels, i: int, topk: int = 5):
    """j*(i) by positive evidence only; returns (PairEvidence or None). None when there is no candidate at all."""
    channels = list(channels); best = None
    for j in sorted(candidates(channels, i)):
        ev = evidence(channels, i, j, topk)
        key = (-ev.a, -ev.mean_percentile, ev.j)
        if best is None or key < best[0]: best = (key, ev)
    return best[1] if best else None

def state(channels, i: int, ev: "PairEvidence | None") -> str:
    channels = list(channels)
    if not any(ch.scorable(i) for ch in channels): return "unobservable"
    if ev is None: return "unsupported"
    a, c = ev.a, ev.c
    if a >= 2: return "confirmed" if c == 0 else "confirmed-with-dissent"
    if a == 1: return "suggested" if c == 0 else "split"
    return "opposed" if c >= 1 else "unsupported"

def grid(channels, port_ids: Iterable[int], topk: int = 5):
    """{(a, c): count} and {id: (PairEvidence, state)} over the port functions; the full a x c grid is the primary object."""
    channels = list(channels); g, per = {}, {}
    for i in port_ids:
        ev = partner(channels, i, topk); st = state(channels, i, ev); per[i] = (ev, st)
        if ev is not None: g[(ev.a, ev.c)] = g.get((ev.a, ev.c), 0) + 1
    return g, per
