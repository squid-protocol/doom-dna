# E20 report: can swapping function bodies between ports give a behavioural ground truth for "this function is that function"?

Hand-written summary (2026-11-29). Every number names its source: `results/e20/FEASIBILITY.md`, `FEASIBILITY_PASS2.md`, `COVERAGE_CHECK.md`, `EXPLORATORY_RESULTS.md`, `DONOR_COVERAGE.md`. **This is an exploratory result with a small anchor set; it is not a confirmation of our twin claims.**

## The question
Every twin-finding method we have (names, text fingerprints, structure, call counts from the demos, lesion signatures) was judged against the others (E19) and E19 showed the families are not independent. The swap test asks something behavioural: put port B's version of a function into chocolate-doom in place of its own and replay the 77 demos; if every per-tic digest stays identical, the two bodies are **interchangeable on what the demos can observe**.

## The answer in ten lines
1. **The label works.** Switch-off build replays 77 of 77 demos byte-identically; identity swaps pass 113 of 113 attempted hosts; the no-op stub fails on 111 of 113 (so 98% of hosts are observable); strict decoys pass 0 of 44 and all decoy kinds 6 of 148 (EXPLORATORY_RESULTS).
2. **It can find twins nobody listed.** Of the 6 passing decoys, one text review judged 2 to be a genuine pair (`P_InterceptVector` and `P_InterceptVector2`, two functions inside chocolate-doom itself); the other 4 were judged different (a weak pass).
3. **31 of 55 bindable method-proposed pairs passed.** 24 of 25 near-identical pairs pass; only 7 of 30 other pairs do. So the confirmed set is mostly near-copies; about 7 confirmed non-copies, and the same review judged 8 of the 13 non-near-identical passes (pairs and decoys together) to be different functions.
4. **On the bindable pairs, precision by method:** E12 strong tier 16/16 (3 of the 16 not near-identical); extension tiers 10/11; name-agree 29/29 (6 not near-identical, 6/6); call-count nearest neighbour 29/31 (non-near-identical 6/8); lesion-distance nearest neighbour 15/17 (non-near-identical 3/5); fingerprints F0 14/26 and F1c 16/27, and for non-near-identical picks only 1/12 and 2/13.
5. **Which scores tell passes from fails (AUC over bindable pairs):** call-count closeness 0.96, lesion distance 0.94, name-agree 0.94, the frozen SFS confidence score **0.58 (in-sample)**; excluding near-identical pairs 0.89, 0.90, 0.83 and **0.17**. SFS's confidence score is not validated by this.
6. **Recall (20 hosts, 79 bindable donors):** 3 passers, all near-identical, all proposed by at least one method. This is an existence check, not a recall estimate.
7. **The confirmatory test (S1) was infeasible by the rule we set in advance:** only 16 hosts in 8 files had any bound strong-tier pair (3 hosts in 2 files in the non-near-identical stratum) against the required 30 hosts in 10 files; bound decoys covered 45 hosts in 8 files with 25 donor functions against 20 hosts, 10 files and 20 donors (COVERAGE_CHECK).
8. **Binding is the bottleneck:** only 55 of 251 donor-eligible proposals (22%) compile under the frozen mechanical rules; failures were missing callees (190), arity or type mismatch (154), undeclared identifiers (92), missing struct fields (32). Pairs that use a struct field the host lacks bind essentially never.
9. **More donors do not rescue it:** pooled over prboom-plus, dsda-doom and doomretro, the non-near-identical bound stratum is 12 hosts in 5 files; looser, post-hoc similarity cutoffs give 19 hosts in 7 files (< 0.95) and 31 hosts in 8 files (< 0.99); dsda-doom adds one host over prboom-plus because they share lineage (DONOR_COVERAGE).
10. **Ground truth is therefore a small anchor, not a map.** What we can say: among interface-compatible, same-language, vanilla-compatible pairs the demos accept, we confirmed about 31 interchangeable pairs, mostly copies. What we cannot say: anything about the 78% that do not compile, about cross-language ports, or about structure finding non-copy twins.

## What each stage did
| stage | what it asked | result |
|---|---|---|
| Feasibility pass 1 (20 hosts, controls only) | does the label resolve twins from non-twins? | all registered S5 gates pass; decoys 0 of 29; positive controls only 2 (FEASIBILITY) |
| Feasibility pass 2 (same 20 hosts) | Tier 2 glue, relaxed signatures, positive panel | positive panel 29/29; rewritten-equivalent 20/20; decoy gate unmet on count (32 of 40, from 5 hosts); Tier 2 uninformative (true twins with shadowed fields pass 4/18) (FEASIBILITY_PASS2) |
| Coverage check (118 hosts, compile only) | is S1 powered? | no: 16 hosts/8 files strong; 45 hosts/8 files decoys (COVERAGE_CHECK) |
| Exploratory run | descriptive swap outcomes | numbers above (EXPLORATORY_RESULTS) |
| Donor coverage (5 donors) | would more donors power S1? | no: pooled 12 hosts / 5 files (DONOR_COVERAGE) |

## Takeaways (plain terms)
* **For the methods:** names and call counts predict interchangeability well wherever we can test, but that is largely because the testable pairs are near-copies; call counts and lesion distance keep separating passes from fails among non-copies (about 0.9), names less (0.83), and fingerprints barely (non-copy picks pass about 1 in 10). **Lesions give a real, independent signal here, about as good as call counts.** SFS's strong tier mostly proposes near-copies, and its confidence score did not separate passes from fails.
* **For "prove all our twin claims":** this test cannot. It reaches only pairs the glue can compile, in one language, and a pass means "interchangeable on these demos". Treat the confirmed pairs as a **calibration anchor** (to score and tune the methods), not as proof of the rest.

## Lessons learned (process)
1. **Pre-declared rules did their job.** The coverage check ran before any swap and its feasibility rule declared S1 exploratory with no rule changes; nothing was tuned to rescue it.
2. **Review caught arithmetic the author missed:** the first decoy-first draft (at most 2 per host, 15 hosts, 40 decoys) was unmeetable; reviewers also found that aggregate-only reading was an honour rule, that a "cluster-adjusted" bound had assumed zero clustering, and that a lift formula was dead code.
3. **The author's own errors:** a count of "about 270" bound pairs in the plan was a misreading (the true figure was 55) and was corrected in the record (fa83475); a first estimate of 35 hosts with all callees active counted uninstrumented callees as inactive.
4. **Thresholds set after seeing data are labelled** (the 40/20/10/20 decoy gate, the 50% rule withdrawn for a power rule), with the rejected alternatives recorded.
5. **Practicalities:** the generator cannot build hosts with function-pointer parameters (3 hosts); two hosts' identity swaps failed to build; recursive hosts break the dispatch-equals-entries check; the text audit was one model, once.

## Limits
Exploratory only; the strong-tier non-copy stratum has 3 hosts; binding censors Boom-diverged and cross-language twins; same language (C) and one host (chocolate-doom); the audit is a single model; decoys are interface-compatible; E15 to E19 results were known to the authors; the SFS rows are in-sample (it was fitted on prboom-plus pairs).

## Reproduction (branch e13-demo-pilot)
Registration `preregistration/E20_SWAP_TEST.md` (v1 4fb09b1, v2 20ffeba), `E20_AMENDMENT_1.md` (v2 167ba71), `E20_AMENDMENT_2.md` (v2 66ff056), `E20_EXPLORATORY_PHASE.md` (4b073c7, correction fa83475), `E20_LESION_CHANNELS_NOTE.md` (04648c5; the donor lesion screens were paused, 027d62b). Code and results: feasibility ac598ef/22c3143; pass 2 bb6c814/fbfce81; coverage check 1564b5e/01d6500; exploratory d361014/be7ef21; donor coverage 2cdb8a8/19bc3ac. Large outputs and checksums under `doom-e7-work/e20/`.
