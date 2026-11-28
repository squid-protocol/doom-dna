# E19 (DRAFT v2, 2026-11-28): the evidence map: how coherent is the picture of functional twins when every kind of evidence is laid together

**Status: DRAFT v2; independent design reviews of this version and a dated reconciliation before any map is built.** v1 (commit 14a48d3) framed this as a contest of assemblers scored against a truth set; two independent reviews (`results/e19/E19_review_claude.md`, `results/e19/E19_review_gemini.txt`) showed the truth set was built from the same evidence being assembled, so v1's accuracy claims could not be made. The owner reframed the study (below); v2 follows the reframing. Nothing here has been run.

## The owner's framing (2026-11-28, verbatim, the focus every design choice must serve)
"Scoring will be how easy was it and how confident are we. Like if we do that and then analyze the data are we left with a map that seems to be logical or does it leave us with holes and some evidence screaming NO for some data points. Like I wanna know if we take all the evidence and build a map is that map coherent or full of chaos after a certain point. Like if we end up with a 50 50 mix of low quality evidence for x percent of functions that is the finding. I just wanna know. For the top candidates the most confident data points cumulatively agree and then they fall apart by this level. Let's use agreement as a type of suggestive evidence."

## What this study is and is not
It **describes the internal coherence of the evidence**. It does **not** claim any method, arm or map is accurate, because no ground truth is available; agreement among families is **suggestive evidence** and is always shown next to a null (what agreement chance and structure alone would produce). The words "coherent" and "chaotic" are used only relative to that null and to a reference of faithful ports, with the numbers beside them.

## Question
Take every kind of evidence we hold for pairing a port's functions with `chocolate-doom`'s. (1) At the most confident end, do independent kinds of evidence agree, and how many of the functions are that clear? (2) Where, going down the confidence ordering, does agreement fall to what chance would give? (3) Where does evidence **contradict** (one kind says same, another says clearly different)? (4) Does the resulting map hang together (consistent neighbourhoods, no function claimed twice), or break up past some level? (5) What share of a port's functions end in each state: confirmed, suggested, conflicted, unsupported, unobservable?

## Scope (two, never mixed)
* **Instrumented scope (primary):** the functions in the files the demos exercise and for which the screen stores hold call counts and lesion outcomes (about 230 to 330 functions per port: gore 226, Mocha 258, managed-doom 332, prboom-plus 311; the `chocolate-doom` reference pool 202 with at least one demo reached). All three evidence families can speak here.
* **Full-port scope (secondary):** every eligible function (at least 6 lines, E12's rule). The behaviour family is absent; **reach is an axis**, not a tier: a function is reached (runs in at least 5 of the demos both ports replay) or unreached, and the report is a table of states by reach. Percentages from the instrumented scope are **not** shares of a whole port and are never written as such.

## Ports
Test ports with the most informative differences: `mochadoom` (Java), `gore` (Go). Reference points that show what a faithful port looks like: `managed-doom` (C#, behaviourally faithful), `prboom-plus` (C). Reference for all: `chocolate-doom`. There is no held-out/development split: nothing is fitted, so nothing can leak.

## Evidence families (fixed now; channels within a family are not independent and never count as two votes)
| family | channels | speaks about |
|---|---|---|
| text | N prefix-stripped case-folded name; F fingerprint twins (E12 F0, F1c, pooled K = 25 cutoff) | the code as written (F reads identifier-bearing text, so it is not independent of N; reported both with and without N) |
| structure | G fused Gromov-Wasserstein reciprocal hits (E12 G2); S seeds; X extension from the accepted scaffold | call-graph shape and per-function measurements (S derives from G, not from names: to be verified in the first review pass; if it uses name anchors, S is moved to the text family) |
| behaviour | C clean call-count profile (log1p entries on the demos both replay, mean L1, at least 5 demos reached); L lesion phenotype distance D (E15 definition, only where a screen is frozen) | what the function does in the running game |

**Gore's lesion channel** enters only after E17's gore analysis is frozen and read; until then gore has no L (pre-declared fallback, not a deviation).

## Per-pair evidence state (fixed rules, no fitting)
For a candidate pair (port function i, reference function j) and family f:
* **scorable:** f can score i (names exist; a fingerprint twin search ran; i has at least 5 reached demos for behaviour; the graph covers i).
* **agrees:** j is f's reciprocal best hit for i and its score is beyond the 5th percentile of f's score for random cross-port pairs, matched on function size and reach (null drawn once per port from 20,000 random pairs; the cutoff is the f-specific rule fixed in the commit that registers this file).
* **contradicts:** f is scorable for both i and j and its reciprocal best hit for i is a different function j' beyond the same 5th percentile cutoff, **and** j is outside f's top 5 candidates for i.
* **silent:** none of the above.
A pair's **agreement count** is the number of families that agree (0 to 3), its **contradiction count** the number that contradict.

## The ordering and the confidence reading (fixed, not fitted)
All candidate pairs are ordered by: agreement count (high first), then contradiction count (low first), then mean within-family percentile of the agreeing channels. There is no model, no development truth and no stage cutoff. "Confidence" is read off this ordering: top tier = at least two families agree and none contradict. The ordering is applied function by function (each port function's best-ranked pair) and one-to-one after the fact: ties for a reference function are resolved by the ordering; losers are reported as **claimed twice**, not silently dropped.

## What is measured (all descriptive; reported per port, per scope)
* **M1 Agreement curve.** Pairs sorted by the ordering, in bins of 25. For each bin: mean agreement count, share with at least two families agreeing, share with any contradiction, and the same quantities for the nulls (M7). The **breakdown point** is the first bin after which the share with at least two families agreeing stays within the null's 95% band for three consecutive bins; reported with a function-cluster bootstrap interval. If there is no such bin, "no breakdown within the list" is the finding.
* **M2 State breakdown.** Each port function ends in exactly one state: **confirmed** (best pair: at least two families agree, none contradict); **suggested** (one agrees, none contradict); **conflicted** (at least one agrees and at least one contradicts); **unsupported** (scorable by at least one family, none agrees); **unobservable** (no family scorable). Counts and file-clustered bootstrap intervals; the headline sentence, fixed now: "Of N functions in P, a% are confirmed, b% suggested, c% conflicted, d% unsupported, e% unobservable; agreement stays above chance down to rank k."
* **M3 Conflicts as findings.** Every conflicted pair listed with the families that disagree and their scores; counts by family pair (for example text-agrees-behaviour-contradicts). The 40 strongest are audited (M6).
* **M4 Map coherence.** (a) **Claimed twice:** share of port functions whose best reference function is also best for another port function. (b) **Neighbourhood consistency:** among confirmed and suggested pairs, for each, the share of the port function's mapped callees that are callees of the reference function, against the same statistic when the mapping is shuffled within size x reach strata and when the call graph is rewired preserving degrees (E12's rewiring). (c) Both reported by ordering tier, so the point where the map stops hanging together can be read off.
* **M5 Independence of the families.** Pairwise association (phi) of the agree indicators across sampled candidate pairs, per port, against the faithful ports. If two families agree with each other far above what their individual rates predict, they are not independent evidence on that port, and agreement counts there are read with that caveat.
* **M6 Audit of what the states mean (a calibration, not a truth).** A random function sample of 40 per state per port (stratified by state, so every state is covered; analysed with inverse-probability weights), each shown to two blinded model raters (Claude, Gemini) with the best pair, reporting the share rated SAME or SIMILAR per state. Blinding: user-defined identifiers renamed to positional tokens, language keywords, types and library calls kept, comments and strings removed. Calibration pairs per port: 20 near-miss negatives (same size, similar callee count) and, where one exists, 20 known translations (for Java and Go, synthetic or from non-test files); a rater below 0.90 on them invalidates its run. Labels: SAME, SIMILAR, DIFFERENT, CANNOT TELL; agreement as kappa and PABAK; **disagreements and CANNOT TELL are kept and reported**, never dropped; if more than 30% of a stratum is excluded the stratum is flagged. The review reads code like the text and structure families do, so it is **not independent of them** (independent of names and behaviour only); it is reported as one more suggestive source, and as a check that the states are not meaningless, never as the answer.
* **M7 Nulls.** (i) Candidate lists shuffled within function-size x reach strata (200 draws); (ii) degree-preserving rewiring of the call graph for the structure family and for M4(b) (10 draws, as E12). The curve and every ratio in M1 to M5 are shown beside these.
* **M8 With and without names.** M1, M2 and M4 re-run with N removed from the text family and with fingerprint twins recomputed with identifier tokens normalised, to show how far the map stands without the labels.
* **M9 Reach.** The full-port table: state by reached or unreached, so the share the demos cannot speak about is visible and separate.

## Pre-declared readings (no pass or fail; the numbers are the result)
* **Breakdown point** (M1) is reported as a rank and as a share of the port's functions.
* A **coherent top** is described when, in the top tier, the contradiction share is below 0.05 and neighbourhood consistency is at least 0.25 above the rewired null; a **chaotic tail** when, past the breakdown point, the share with at least two families agreeing is within the null band and the contradiction share is above its top-tier value. These are descriptive labels attached to numbers, not thresholds of an experiment.
* If most functions fall in **suggested or unsupported** on a port, that is the finding for that port ("low-quality evidence for most of it").

## Disclosures (direction is partly known)
The authors know: E12's per-rung numbers on every port; E15; E17's Mocha analysis (run 2026-11-28 as exploratory output); and quick unregistered call-count numbers (top-5 against the name key: gore 93%, Mocha 95%, managed-doom 96%, prboom-plus 99%; the testable share of the **instrumented** functions: 71%, 45%, 40%, 48%). Not known: the gore lesion screen's outcomes; any M1 to M9 quantity.

## Limits
Agreement is not truth; shared mistakes look like agreement, and faithful ports agree on almost everything, so the reference ports are the upper end of the range and the test ports are read against them. The behaviour family exists only for the instrumented scope. The model review is a calibration of the states and shares text-and-structure blindness with the other families. Two test ports are two points. Reference is `chocolate-doom`, not `linuxdoom`; E12's numbers are not comparable.

## Stopping and amendments
Nothing is built until the reviews of this version are reconciled and the `agrees` and `contradicts` cutoffs, the null draws and the sampling seeds are committed. A defect found after a map is built is reported as a deviation with both results shown.

## Deviation log
(empty)
