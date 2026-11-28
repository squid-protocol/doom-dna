"""Synthetic tests for e19_states (stage 1). Run: python -m pytest measure/test_e19_states.py -q"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from e19_states import *

def cont(name, family, tops, scores=None, bar=1.0, med=3.0, hib=False, scorable=None):
    scores = scores or {}
    return Channel(name, family, higher_is_better=hib, scorable=(scorable or (lambda i: True)), top=lambda i: tops.get(i, []),
                   score=lambda i, j: scores.get((i, j), dict(tops.get(i, [])).get(j)), cutoff=lambda i: bar, median=lambda i: med, percentile=lambda i, j: 0.9)
def disc(name, family, em): return Channel(name, family, discrete=True, scorable=lambda i: True, emitted=lambda i: set(em.get(i, [])))

def test_three_families_agree_is_confirmed():
    chs = [disc("N", "text", {1: [10]}), cont("G", "structure", {1: [(10, 0.2), (11, 0.9)]}), cont("C", "behaviour", {1: [(10, 0.3), (12, 0.8)]})]
    ev = partner(chs, 1); assert (ev.j, ev.a, ev.c) == (10, 3, 0); assert state(chs, 1, ev) == "confirmed"

def test_strong_conflict_with_two_agreeing_is_confirmed_with_dissent_and_does_not_steer_the_partner():
    # names and structure agree on 10; call counts strongly prefer 11 and 10 is outside C's top 5 -> C contradicts 10; partner stays 10 (positive evidence only)
    chs = [disc("N", "text", {1: [10]}), cont("G", "structure", {1: [(10, 0.2)]}), cont("C", "behaviour", {1: [(11, 0.1), (13, 0.5), (14, 0.6), (15, 0.7), (16, 0.8)]})]
    ev = partner(chs, 1); assert ev.j == 10 and (ev.a, ev.c) == (2, 1); assert state(chs, 1, ev) == "confirmed-with-dissent"

def test_intra_family_conflict_is_neither_agree_nor_contradict():
    # text family: N agrees on 10, F emits a different partner 11 -> F contradicts 10; family conflicted, not agreeing
    chs = [disc("N", "text", {1: [10]}), disc("F", "text", {1: [11]}), cont("G", "structure", {1: [(10, 0.2)]})]
    ev = evidence(chs, 1, 10); assert ev.family_states["text"] == SILENT and ev.intra_family == ["text"] and ev.a == 1

def test_direct_dissimilarity_contradicts_without_a_rival_hit():
    chs = [cont("C", "behaviour", {1: [(11, 5.0)]}, scores={(1, 10): 9.0}, bar=1.0, med=3.0)]   # best hit not beyond the bar; (1,10) worse than median
    assert channel_state(chs[0], 1, 10) == CONTRADICT

def test_ties_at_the_median_are_optimistic():
    chs = [cont("C", "behaviour", {1: [(11, 5.0)]}, scores={(1, 10): 3.0}, bar=1.0, med=3.0)]
    assert channel_state(chs[0], 1, 10) == SILENT

def test_higher_is_better_channels_use_the_reverse_direction():
    g = cont("G", "structure", {1: [(10, 5.0), (11, 1.0)]}, bar=2.0, med=0.5, hib=True)
    assert channel_state(g, 1, 10) == AGREE                 # best hit, 5.0 >= bar 2.0
    assert channel_state(g, 1, 12) == CONTRADICT            # rival best hit beyond the bar and 12 is outside the top 5
    assert channel_state(g, 1, 11) == SILENT                # rank 2 (inside the top 5); direct score 1.0 is not worse than the median 0.5

def test_states_unsupported_opposed_split_suggested_unobservable():
    none = [cont("C", "behaviour", {}, scorable=lambda i: i == 9)]
    assert state(none, 1, None) == "unobservable"
    only_n = [disc("N", "text", {})]; assert state(only_n, 1, partner(only_n, 1)) == "unsupported"
    opp = [cont("C", "behaviour", {1: [(11, 0.1)]}, scores={(1, 10): 8.0})]
    assert channel_state(opp[0], 1, 10) == CONTRADICT
    sug = [disc("N", "text", {1: [10]}), cont("G", "structure", {})]; ev = partner(sug, 1); assert state(sug, 1, ev) == "suggested"
    split = [disc("N", "text", {1: [10]}), cont("C", "behaviour", {1: [(11, 0.1)]}, scores={(1, 10): 8.0})]
    ev = evidence(split, 1, 10); assert (ev.a, ev.c) == (1, 1) and state(split, 1, ev) == "split"

def test_partner_ties_break_by_percentile_then_lowest_id_deterministically():
    chs = [disc("N", "text", {1: [20, 10]})]
    assert partner(chs, 1).j == 10            # equal a and percentile: lowest id

def test_grid_counts_and_per_function_states():
    chs = [disc("N", "text", {1: [10], 2: [20]}), cont("G", "structure", {1: [(10, 0.2)], 2: [(21, 0.2)]})]
    g, per = grid(chs, [1, 2, 3]); assert g[(2, 0)] == 1 and per[1][1] == "confirmed" and per[2][0].j in (20, 21) and per[3][1] == "unsupported"
