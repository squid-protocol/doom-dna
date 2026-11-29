# E19 M6 full audit: do two blinded model readers back the claimed partners, state by state? (2026-11-28)

Plan `M6_AUDIT_PLAN.md`; pilot `M6_PILOT_RESULTS.md` (its 145 items are a separate sample; the full sample is a fresh draw, seed 194, so some pilot targets recur). **636 items**: **546 targets** (per port and registered S0 state, min(40, N) of the eligible functions, those with extractable bodies and an in-scope partner: gore 121, Mocha 132, managed-doom 141, prboom-plus 152), **80 near-miss** and **10 identical-text** calibration items (all the exact identical-text pairs available, not the 20 planned). Each item: the target's blinded body and up to five blinded chocolate-doom candidates in shuffled order (the registered partner plus decoys, unlabelled); strict blinding (identifiers renamed, comments and strings removed). Two independent readers, 27 batches each: Claude subagents and Gemini (agy); every item rated by both. Ratings in `m6_full/claude` and `m6_full/gemini`, key `m6_full/key_strict.json`, scoring `measure/e19_audit_analyze.py`, `m6_full/results.json`. The blinded batches contain third-party source and are not committed. **This is "rater agreement with the state", never accuracy.**

## The readers and the checks
* **Agreement between the two readers:** Cohen's kappa **0.88** over all candidate labels, **0.94** on the best pick; they pick the same best candidate on 606 of 636 items.
* **Near-miss items (no right answer):** Gemini finds no match for 77 of 80, Claude for 72 of 80.
* **Identical-text items:** both readers pick the partner and rate it SAME on 10 of 10.

## Reader support for the claimed partner, by registered state (both readers pick it among the candidates)

| state | items | both pick the claimed partner | strict consensus SAME | broad consensus SAME or SIMILAR | neither reader finds any candidate | weighted share (state sizes) |
|---|---|---|---|---|---|---|
| confirmed | 160 | 154 (96%) | 144 | 157 | 2 | 95% |
| confirmed-with-dissent | 130 | 128 (98%) | 119 | 129 | 0 | 99% |
| suggested | 104 | 67 (64%) | 68 | 75 | 19 | 64% |
| split | 152 | 89 (59%) | 80 | 98 | 44 | 55% |

| port | items | both pick claimed | strict consensus SAME | broad consensus | neither finds any | weighted share of the eligible functions |
|---|---|---|---|---|---|---|
| gore | 121 | 114 (94%) | 115 | 118 | 0 | 96% of 226 |
| mochadoom | 132 | 119 (90%) | 116 | 120 | 9 | 85% of 209 |
| managed-doom | 141 | 107 (76%) | 103 | 109 | 27 | 63% of 236 |
| prboom-plus | 152 | 98 (64%) | 77 | 112 | 29 | 70% of 259 |

**By port and state (both readers pick the claimed partner / items):**

| port | confirmed | confirmed with dissent | suggested | split |
|---|---|---|---|---|
| gore | 39 / 40 | 18 / 18 | 27 / 31 | 30 / 32 |
| mochadoom | 40 / 40 | 40 / 40 | 10 / 12 | 29 / 40 |
| managed-doom | 40 / 40 | 40 / 40 | 12 / 21 | 15 / 40 |
| prboom-plus | 35 / 40 | 30 / 32 | 18 / 40 | 15 / 40 |

## Reading (descriptive; the claims are about this sample, pooled over ports unless a port is named)
**Holds on every port:**
* **Reader support falls along the states in the order the families predict.** Pooled: confirmed 96% and confirmed-with-dissent 98% of partners are picked by both readers, against **64%** for suggested and **59%** for split (weighted by state size: 95%, 99%, 64%, 55%). On every port the confirmed and confirmed-with-dissent partners are the best supported (gore 98% and 100%, Mocha 100% and 100%, managed-doom 100% and 100%, prboom-plus 88% and 94%).
* **Dissent does not make the partner less credible to the readers:** confirmed-with-dissent partners are picked as often as confirmed ones on every port (98% against 96% pooled). The dissent was not broken down by channel in this audit.
* **For suggested and split the readers often find no candidate at all, and this depends on the port:** both readers find none for 44 of 152 split targets and 19 of 104 suggested targets (managed-doom split 21 of 40, prboom-plus split 15 of 40 and suggested 12 of 40, Mocha split 8 of 40; gore 0 of 63). Where one family agrees and another contradicts, a large share of the claimed partners are not recognised by the readers as ports of the target.

**Depends on the port, so the range is the finding:**
* The weighted share of eligible functions whose claimed partner both readers pick: **gore 96%, Mocha 85%, prboom-plus 70%, managed-doom 63%**. Gore's partners are recognised almost everywhere, including its suggested and split ones (87% and 94%); managed-doom's split and suggested partners are recognised for only 38% and 57%.
* On prboom-plus the readers rate many claimed partners SIMILAR rather than SAME (strict consensus SAME 77 of 152, broad 112), consistent with a C port of a different generation that does the same job with different details.

## What this audit supports, and what it does not
It supports reading **suggested and split states as weaker than confirmed ones**, independent of names, call counts and lesions (the readers saw anonymised code only): where only one family agrees or families split, a substantial fraction of partners are not recognised by two readers as a port of the target, and on managed-doom and prboom-plus that is the majority. It does **not** show that confirmed pairs are correct (support is agreement of two models reading code), and it cannot say which family is right when they differ.

## Caveats and deviations (stated)
* The readers see anonymised code: with identifiers renamed they judge structure and flow, so the audit is **not independent of the text and structure families** (independent of names, call counts and lesions only); Claude is also the likely author of this analysis; Claude and Gemini may share errors.
* The claimed partner is one of five candidates and decoys come from the same channel's top five: this is easier than finding the partner in the whole reference (chance for picking the claimed partner among five is 0.2).
* The sample covers the **eligible** functions only (both bodies extractable, partner in scope): 930 of the 1,097 instrumented functions in the four ports; weighted shares are for those 930. No known-translation control for Java, Go or C#; bodies cut at 80 lines; numeric constants and switch tables not blinded.
* Claude is somewhat more willing to find a match than Gemini (near-miss false alarms 8 of 80 against 3 of 80).
* Only the strict blinding was run; the looser (field names kept) sensitivity is **not** done.
* Deviations: 10 identical-text items instead of 20 (all that exist); one item (I055, gore) was dropped from its batch by the first Claude reader and re-rated alone in batch 28 by a fresh Claude reader; Claude's 27 raters wrote to files, Gemini's output was read from its stdout; the earlier note that the chosen blinding was "strict" is unchanged.
* Seen before this note: the pilot results (a separate, smaller sample with the same raters).
