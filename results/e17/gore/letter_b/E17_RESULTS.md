# E17 results: Mocha Doom lesion screen (v2 analysis, strict blind pipeline)

**H-B1 verdict (strict truth set, primary): INCONCLUSIVE for power (no usable pairs)**

Demos 12; usable Mocha functions 59; chocolate-doom pool 140 (E15 masks). Name-agree pairs 213: strict 0 (narrow twin-only 0, any E12 tier 0); usable on both sides (rankable): loose 55, strict 0.
Missing-D (< 5 co-observed demos): 54.5% of all query x candidate cells, 0.036 of rankable name-agree pairs. Demos where Mocha replays chocolate-doom identically: 5.

## Gates and uninterpretable outcomes
PC1f (Mocha, within-function split-half): top-1 0.36, top-5 0.73 (n=45): pass; PC1g AMI 0.57: pass. Crash+hang share 8.6% (1677 crash rows, 716 hang rows, 155 crash-only lesions). Hub max share 25%, tie>=5 share 0%.
Flags: hub dominance (one candidate in the top-5 of 25% of queries). D top-5 pass threshold max(3 x chance, 0.5 x PC1f top-5) = 0.367.

## H-B1, strict truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## H-B1, loose truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; pass rule not met)

pairs 55 (clusters 55); chance top-5 0.036; best N0 variant (by top-5): N0_l1_match.

| method            |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:------------------|----:|-------:|-------:|-------:|------:|-----------:|
| D                 |  55 |  0.745 |  0.855 |  0.891 | 0.813 |      6.055 |
| D_kill            |  55 |  0.2   |  0.455 |  0.582 | 0.372 |      6.255 |
| D_tic             |  55 |  0.382 |  0.6   |  0.727 | 0.542 |      7.473 |
| D_class           |  55 |  0.327 |  0.455 |  0.455 | 0.426 |     11.927 |
| N0_l1_all         |  55 |  0.6   |  0.855 |  0.927 | 0.743 |      3     |
| N0_cosine_all     |  55 |  0.127 |  0.309 |  0.436 | 0.28  |      6.818 |
| N0_spearman_all   |  55 |  0.055 |  0.182 |  0.255 | 0.185 |     15.018 |
| N0_jaccard_all    |  55 |  0     |  0.055 |  0.055 | 0.058 |     44.327 |
| N0_l1_match       |  55 |  0.655 |  0.764 |  0.927 | 0.758 |      3.2   |
| N0_cosine_match   |  55 |  0.164 |  0.436 |  0.473 | 0.305 |     28.873 |
| N0_spearman_match |  55 |  0     |  0.036 |  0.091 | 0.079 |     40.436 |
| N0_jaccard_match  |  55 |  0     |  0.018 |  0.018 | 0.04  |     49.018 |
| name_only         |  55 |  1     |  1     |  1     | 1     |      1     |
| e12_structural    |  55 |  0     |  0     |  0     | 0.007 |    140     |
| combined          |  55 |  0.873 |  0.982 |  0.982 | 0.921 |      2.345 |

D top-5 0.891 (95% cluster CI 0.800 to 0.964). **Lift D minus best N0 (top-5): -0.036, 95% cluster-bootstrap interval -0.145 to +0.073.** Counts plus lesions (combined) minus best N0: +0.055 (+0.000 to +0.127). D top-5 on N0-tied-or-missed pairs: 0.789 (n=19).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.209 (0.109 to 0.327); N0_l1_match 0.214 (0.109 to 0.309)

## H-B1, strict_ext (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## H-B1, strict_narrow (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## Unrankable name-agree pairs: 4x4 transition matrix (rows Mocha, columns chocolate-doom)

|        |   usable |   hot |   inert |   <4 |
|:-------|---------:|------:|--------:|-----:|
| usable |       54 |     0 |       0 |    1 |
| hot    |        0 |     4 |       0 |    1 |
| inert  |        0 |     0 |      10 |    1 |
| <4     |        1 |     0 |       1 |  140 |

158 unrankable pairs are listed in `unrankable_pairs.csv` (counted, not misses).

## Leave-one-demo-family-out (strict set)

n/a

## Difference in differences versus managed-doom (same chocolate-doom functions)

{
 "note": "no managed-doom store given"
}

## H-B2 families (descriptive: no pass/fail count)

skipped

## H-B3 flagged pairs (audit list in `hb3_flagged.csv`, blind audit sample in `hb3_audit_sample.csv`)

threshold D >= 0.263 (25th percentile of random cross-port D): 0 of 0 usable strict pairs flagged (nan); audit sample 0.

## H-B4 SFS confidence (AUC within tier, function-clustered CI; descriptive)

{
 "n": 0,
 "note": "no usable E12 pairs",
 "sfs_coef": {
  "intercept": 0.0,
  "b_tier": 1.0,
  "b_logsize": -1.0,
  "note": "NO frozen SFS file given: fallback tier minus log size"
 }
}

## Deviations from the registration, forced by the data layout

* 'Twin tier' for the strict set = the E15 strong tiers (exact, twin, xtwin, seed); a narrow variant (exact, twin, xtwin only) and a variant with any E12 tier are reported as sensitivities. The text arbiter has no Mocha/chocolate-doom source, so confirmation comes from the optional --arbiter CSV (none by default).
* Mocha-matching demos (variant b): a demo counts when the two clean digests are identical on the common columns (RNG index excluded, dead-angle ignored) over the full length. The store holds only whole-demo entry counts, so counts cannot be truncated at a first-divergence tic; demos that diverge are excluded, not truncated (the first-divergence tics are in `demo_agreement.csv`).
* Eligibility of a function ('<4' class) uses the E15 rule, at least 4 informative lesions, not 4 observed demos.
* Best N0 variant is chosen on the truth set being evaluated (top-5, then MRR), which favours N0 and is conservative for the lift; the managed-doom gap uses its own best all-demo variant.
* Cosine and Spearman need >= 3 co-observed demos (else the maximum distance 2). Ties always count against the matcher (pessimistic ranks).
* 'Same call-profile class' in H-B4 = raw-L1 N0 within the 5th percentile of random cross-port N0 (a divergent port cannot reproduce counts exactly); D-only confirmation AUC is reported beside it. SFS confidence = E15 step-2 logistic (tier, log size ratio) refit on managed-doom + prboom-plus pairs and frozen in `sfs_frozen.json` (E15's step 2 fitted one port and tested on the other).
* H-B2 families are reproduced by re-running lesion_classes.classify on the chocolate-doom store (seed 0), not read from a stored file; the shuffled-demo null permutes demo labels across Mocha result rows (30 shuffles).
* E12 structural matcher as a ranker: its one-to-one proposal ranks 1 when right, otherwise ties with all candidates. Name-only baseline = difflib similarity of names (name agreement defines truth, so this baseline is circular by construction; reported for completeness).
* Hub (25%) and tie (20%) dominance thresholds and the 'carried by one family' rule (D top-5 below the pass threshold and below half its full value when one family is dropped) are my operationalisations; the registration gives no numbers.