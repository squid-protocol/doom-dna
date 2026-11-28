# E17 results: Mocha Doom lesion screen (v2 analysis, strict blind pipeline)

**H-B1 verdict (strict truth set, primary): INCONCLUSIVE for power (no usable pairs)**

Demos 62; usable Mocha functions 140; chocolate-doom pool 140 (E15 masks). Name-agree pairs 213: strict 0 (narrow twin-only 0, any E12 tier 0); usable on both sides (rankable): loose 122, strict 0.
Missing-D (< 5 co-observed demos): 30.7% of all query x candidate cells, 0.148 of rankable name-agree pairs. Demos where Mocha replays chocolate-doom identically: 5.

## Gates and uninterpretable outcomes
PC1f (Mocha, within-function split-half): top-1 0.49, top-5 0.76 (n=124): pass; PC1g AMI 1.00: pass. Crash+hang share 8.3% (15043 crash rows, 4747 hang rows, 307 crash-only lesions). Hub max share 19%, tie>=5 share 0%.
Flags: none. D top-5 pass threshold max(3 x chance, 0.5 x PC1f top-5) = 0.379.

## H-B1, strict truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## H-B1, loose truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 122 (clusters 122); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method            |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:------------------|----:|-------:|-------:|-------:|------:|-----------:|
| D                 | 122 |  0.615 |  0.77  |  0.803 | 0.7   |     19.328 |
| D_kill            | 122 |  0.164 |  0.385 |  0.516 | 0.327 |     19.328 |
| D_tic             | 122 |  0.123 |  0.27  |  0.344 | 0.246 |     20.262 |
| D_class           | 122 |  0.205 |  0.467 |  0.631 | 0.381 |     20.467 |
| N0_l1_all         | 122 |  0.672 |  0.861 |  0.943 | 0.784 |      1.197 |
| N0_cosine_all     | 122 |  0.156 |  0.5   |  0.598 | 0.358 |     12.492 |
| N0_spearman_all   | 122 |  0.115 |  0.434 |  0.631 | 0.317 |     13.107 |
| N0_jaccard_all    | 122 |  0.197 |  0.303 |  0.336 | 0.278 |     17.074 |
| N0_l1_match       | 122 |  0.32  |  0.369 |  0.451 | 0.379 |     37.066 |
| N0_cosine_match   | 122 |  0.074 |  0.205 |  0.221 | 0.149 |     82.582 |
| N0_spearman_match | 122 |  0     |  0.016 |  0.041 | 0.041 |     89.164 |
| N0_jaccard_match  | 122 |  0     |  0.016 |  0.016 | 0.026 |     93.721 |
| name_only         | 122 |  1     |  1     |  1     | 1     |      1     |
| e12_structural    | 122 |  0     |  0     |  0     | 0.007 |    140     |
| combined          | 122 |  0.852 |  0.951 |  0.967 | 0.906 |      1.049 |

D top-5 0.803 (95% cluster CI 0.730 to 0.869). **Lift D minus best N0 (top-5): -0.139, 95% cluster-bootstrap interval -0.221 to -0.057.** Counts plus lesions (combined) minus best N0: +0.025 (-0.025 to +0.074). D top-5 on N0-tied-or-missed pairs: 0.933 (n=15).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.097 (0.049 to 0.156); N0_l1_all 0.161 (0.107 to 0.222)

## H-B1, strict_ext (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## H-B1, strict_narrow (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## Unrankable name-agree pairs: 4x4 transition matrix (rows Mocha, columns chocolate-doom)

|        |   usable |   hot |   inert |   <4 |
|:-------|---------:|------:|--------:|-----:|
| usable |      121 |     5 |       3 |    3 |
| hot    |        7 |    13 |       0 |    4 |
| inert  |        2 |     0 |       5 |    2 |
| <4     |        3 |     0 |       1 |   44 |

91 unrankable pairs are listed in `unrankable_pairs.csv` (counted, not misses).

## Leave-one-demo-family-out (strict set)

n/a

## Difference in differences versus managed-doom (same chocolate-doom functions)

{
 "note": "no managed-doom store given"
}

## H-B2 families (descriptive: no pass/fail count)

skipped

## H-B3 flagged pairs (audit list in `hb3_flagged.csv`, blind audit sample in `hb3_audit_sample.csv`)

threshold D >= 0.245 (25th percentile of random cross-port D): 0 of 0 usable strict pairs flagged (nan); audit sample 0.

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