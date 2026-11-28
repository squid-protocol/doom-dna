# E17 results note (2026-11-28): Mocha Doom and gore lesion screens against chocolate-doom

Written after the screens finished. Analysis code for Mocha is the frozen `demo/harness/mscreen/analysis/e17*.py` (commit 07697ef), unchanged. Raw outputs: `results/e17/mocha/` and `results/e17/gore/`. Everything here is **descriptive** unless stated; it is not the registered confirmatory result, because that test was inconclusive for power (below).

## The registered primary test (H-B1, strict truth set): inconclusive for power
* **Mocha:** 99 name-agree pairs with chocolate-doom, of which only 6 have a strong E12 structural tier (strict set); the registered minimum is 40 usable pairs. On those 6, lesion distance D reaches the right partner in the top 5 for 83% against 100% for the best call-count method (interval -0.50 to +0.00). Verdict: **INCONCLUSIVE for power**. Quality gates passed (within-function split-half top-5 0.77; group agreement AMI 0.74; crash+hang share 8.9%; no hub or tie flags).
* **gore:** no E12 structural matches against chocolate-doom exist for gore (E12 matched against linuxdoom), so the strict set is empty by construction; only the name-agree (loose) set can be analysed.

## Loose truth set (name agreement; descriptive, not the registered test)
| port | pairs | D top-5 | best call-count top-5 | D minus counts (95% cluster interval) | combined minus counts |
|---|---|---|---|---|---|
| Mocha (Java) | 70 | 0.871 | 1.000 | -0.129 (-0.214 to -0.057) | -0.014 (-0.043 to +0.000) |
| gore (Go), 62 usable demos | 122 | 0.803 | 0.943 | -0.139 (-0.221 to -0.057) | +0.025 (-0.025 to +0.074) |

On both divergent ports, call-count profiles find the name-agree partner at least as often as lesion phenotypes; combining them is about equal to counts alone. Where counts cannot decide (tied or missed): Mocha D top-5 1.000 (n = 3), gore 0.933 (n = 15). Too few pairs to lean on.

## gore by how far it diverges from chocolate-doom (descriptive)
Demos with a tic-0/1 start-state artifact or a missing digest are dropped (62 of 74 kept): 5 identical, 45 early divergence (tic 2 to 99), 12 late (tic >= 100). The identical stratum is too small to run.
* early (45 demos): D top-5 0.761 against 0.889 for counts; counts-undecided pairs n = 22, D top-5 0.727.
* late (12 demos): D top-5 0.648 against 0.833 for counts; one hub candidate in the top 5 of 29% of queries (hub flag); counts-undecided n = 30, D top-5 0.400.
* by demo-id letter (D top-5 vs best call-count top-5; pairs in brackets): b 0.891 vs 0.927 (55); c 0.714 vs 0.736 (91); f 0.678 vs 0.826 (115); s 0.742 vs 0.817 (93); **v 0.804 vs 0.755 (102), the one letter where lesions are ahead**. Not tested for significance. The letter to registered-family mapping is NOT confirmed, so these are shown by letter only (`results/e17/gore/letter_*`).

## Other registered sections run on Mocha (descriptive)
H-B2: 2 of 14 lesion-effect families within the registered 0.4 distance of chocolate-doom's profile (E15 had 11 families; 14 reproduced here). H-B4: the size-aware structural confidence score separates confirmed from unconfirmed pairs with AUC about 0.75 overall, about 0.58 within one of two tiers. H-B5 (E16 frozen scorer, Mocha lesions on chocolate-doom): right function in the top 5 for 85% of 732 cases against 3.6% by chance and 61% for the best fault-localization baseline (Metallaxis); this is exploratory.

## What this does and does not show
* Lesions are a sound signal (87% and 80% top-5 against about 3.6% by chance) but add nothing over call counts for **matching** functions across these two ports, in the direction of the registered null ("lesion value reduced to calibration data and families") but without a confirmed strict test.
* The diagnosis result (H-B5) is the one place lesions clearly beat the baselines.
* The strict test could be made powered only if more strong-tier pairs exist: that needs the E12 matcher run against chocolate-doom (also the first step of E19).

## Deviations from the registration (see also the deviation log in `preregistration/E17_DIVERGENT_PORT_SCREENS.md`)
1. The analysis script's default paths for `pairs` and `sfs` point one directory too shallow; a first run without explicit paths silently used no E12 pairs and a fallback score. It was discarded and rerun with explicit paths (`--pairs results/e17/mocha_choc_e12_pairs.csv --sfs results/e17/sfs_frozen.json`). The frozen code was not edited.
2. The registration describes the gore analysis only in prose (demos kept; strata by faithfulness and family). The frozen code is Mocha-specific, so `demo/harness/mscreen/analysis/e17_gore.py` wraps its functions unchanged. Choices made before any gore outcome was read: keep demos whose clean digest is identical or first diverges at tic >= 2; faithfulness cutoffs match / early (< 100) / late (>= 100); family strata by demo-id letter only; managed-doom comparison and hypotheses H-B2 and H-B5 skipped for gore; no E12 pairs (strict sets empty); gore function-name prefixes stripped (`p_Name` to `Name`, as Mocha's names are bare) in `results/e17/gore/go_manifest_prefix_stripped.json` because the frozen name key only strips the C reference side's prefix. Two earlier gore runs (no rename, then an uppercase-only rename) found only 4 name-agree pairs, an artifact, and were discarded.
3. Gore results were read only after the wrapper's choices were fixed; the wrapper source is committed with its first-read hash e32979b5 (the final prefix edit followed the discarded runs).

## Update (2026-11-28, later): E12 matches against chocolate-doom now exist for gore, managed-doom and prboom-plus
`demo/harness/mscreen/analysis/e17_pairs.py` (the existing helper that runs the E12 matcher for any port against any reference) was run for gore (595 matched: 80 seed, 4 twin, 22 cross-language twin, 489 extension), managed-doom (546) and prboom-plus (1,058), all gates passing, in about two minutes; files in `results/e17/e12_choc_pairs/` (Mocha's file copied there for completeness). Gore's analysis was rerun with its pairs (prefix-stripped to match the manifest copy), in `results/e17/gore/with_e12_pairs/`:
* **Strict set (name-agree and an E12 tier): 25 pairs, 22 usable; still below the registered 40: INCONCLUSIVE for power.** D top-5 0.864 against 0.909 for the best call-count method; lift -0.045 (95% interval -0.227 to +0.136); combined minus counts +0.091 (0.000 to +0.227); n counts-undecided = 3, D top-5 1.000. Early-divergence demos (21 usable pairs): lift +0.000 (-0.238 to +0.238); late (hub dominance flag, UNINTERPRETABLE).
* **H-B4 (descriptive):** the size-aware structural confidence score separates behaviourally confirmed from unconfirmed pairs with AUC about 0.48 on 114 gore pairs (50 confirmed), no better than chance; on Mocha it was about 0.75. This is one port each; not interpreted further.
* Letter strata crashed in the analysis code when run with pairs (an index error in `n0_dists` on small strata); they are shown only in the no-pairs run. The wrapper now catches and reports such failures.
Deviation: the pairs file's port names are prefix-stripped to match the manifest copy (as for gore's no-pairs run).
