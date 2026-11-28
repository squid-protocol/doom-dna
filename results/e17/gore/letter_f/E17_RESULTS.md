# E17 results: Mocha Doom lesion screen (v2 analysis, strict blind pipeline)

**H-B1 verdict (strict truth set, primary): INCONCLUSIVE for power (no usable pairs)**

Demos 8; usable Mocha functions 134; chocolate-doom pool 140 (E15 masks). Name-agree pairs 213: strict 0 (narrow twin-only 0, any E12 tier 0); usable on both sides (rankable): loose 115, strict 0.
Missing-D (< 5 co-observed demos): 57.4% of all query x candidate cells, 0.287 of rankable name-agree pairs. Demos where Mocha replays chocolate-doom identically: 0.

## Gates and uninterpretable outcomes
PC1f (Mocha, within-function split-half): top-1 0.35, top-5 0.50 (n=111): pass; PC1g AMI 1.00: pass. Crash+hang share 7.9% (2177 crash rows, 595 hang rows, 325 crash-only lesions). Hub max share 40%, tie>=5 share 0%.
Flags: hub dominance (one candidate in the top-5 of 40% of queries). D top-5 pass threshold max(3 x chance, 0.5 x PC1f top-5) = 0.252.

## H-B1, strict truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## H-B1, loose truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 115 (clusters 115); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               | 115 |  0.539 |  0.652 |  0.678 | 0.599 |     40.887 |
| D_kill          | 115 |  0.243 |  0.417 |  0.452 | 0.348 |     40.887 |
| D_tic           | 115 |  0.104 |  0.2   |  0.322 | 0.212 |     41.635 |
| D_class         | 115 |  0.226 |  0.417 |  0.47  | 0.346 |     41.704 |
| N0_l1_all       | 115 |  0.609 |  0.73  |  0.826 | 0.691 |      1.539 |
| N0_cosine_all   | 115 |  0.304 |  0.478 |  0.478 | 0.401 |     29.113 |
| N0_spearman_all | 115 |  0.026 |  0.122 |  0.27  | 0.136 |     34.104 |
| N0_jaccard_all  | 115 |  0.061 |  0.157 |  0.226 | 0.133 |     48.861 |
| name_only       | 115 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  | 115 |  0     |  0     |  0     | 0.007 |    140     |
| combined        | 115 |  0.748 |  0.861 |  0.904 | 0.811 |      1.4   |

D top-5 0.678 (95% cluster CI 0.591 to 0.765). **Lift D minus best N0 (top-5): -0.148, 95% cluster-bootstrap interval -0.243 to -0.052.** Counts plus lesions (combined) minus best N0: +0.078 (+0.035 to +0.130). D top-5 on N0-tied-or-missed pairs: 0.485 (n=33).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.085 (0.035 to 0.148); N0_l1_all 0.122 (0.061 to 0.191)

## H-B1, strict_ext (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## H-B1, strict_narrow (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## Unrankable name-agree pairs: 4x4 transition matrix (rows Mocha, columns chocolate-doom)

|        |   usable |   hot |   inert |   <4 |
|:-------|---------:|------:|--------:|-----:|
| usable |      113 |     5 |       3 |    5 |
| hot    |        2 |    15 |       0 |    4 |
| inert  |        1 |     0 |       7 |    3 |
| <4     |        4 |     0 |       1 |   50 |

98 unrankable pairs are listed in `unrankable_pairs.csv` (counted, not misses).

## Leave-one-demo-family-out (strict set)

n/a

## Difference in differences versus managed-doom (same chocolate-doom functions)

{
 "note": "no managed-doom store given"
}

## H-B2 families (descriptive: no pass/fail count)

skipped

## H-B3 flagged pairs (audit list in `hb3_flagged.csv`, blind audit sample in `hb3_audit_sample.csv`)

threshold D >= 0.212 (25th percentile of random cross-port D): 0 of 0 usable strict pairs flagged (nan); audit sample 0.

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