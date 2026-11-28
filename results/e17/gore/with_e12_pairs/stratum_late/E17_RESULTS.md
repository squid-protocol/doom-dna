# E17 results: Mocha Doom lesion screen (v2 analysis, strict blind pipeline)

**H-B1 verdict (strict truth set, primary): UNINTERPRETABLE (hub dominance (one candidate in the top-5 of 29% of queries))**

Demos 12; usable Mocha functions 123; chocolate-doom pool 140 (E15 masks). Name-agree pairs 213: strict 25 (narrow twin-only 3, any E12 tier 150); usable on both sides (rankable): loose 108, strict 20.
Missing-D (< 5 co-observed demos): 60.5% of all query x candidate cells, 0.278 of rankable name-agree pairs. Demos where Mocha replays chocolate-doom identically: 0.

## Gates and uninterpretable outcomes
PC1f (Mocha, within-function split-half): top-1 0.40, top-5 0.61 (n=105): pass; PC1g AMI 1.00: pass. Crash+hang share 8.5% (2302 crash rows, 825 hang rows, 298 crash-only lesions). Hub max share 29%, tie>=5 share 20%.
Flags: hub dominance (one candidate in the top-5 of 29% of queries). D top-5 pass threshold max(3 x chance, 0.5 x PC1f top-5) = 0.305.

## H-B1, strict truth set: UNINTERPRETABLE (hub dominance (one candidate in the top-5 of 29% of queries))

pairs 20 (clusters 20); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               |  20 |   0.65 |   0.75 |   0.75 | 0.701 |      23.45 |
| D_kill          |  20 |   0.2  |   0.4  |   0.5  | 0.337 |      23.5  |
| D_tic           |  20 |   0.15 |   0.45 |   0.45 | 0.319 |      25.15 |
| D_class         |  20 |   0.2  |   0.4  |   0.45 | 0.33  |      25.85 |
| N0_l1_all       |  20 |   0.45 |   0.9  |   0.9  | 0.664 |       1.2  |
| N0_cosine_all   |  20 |   0.2  |   0.3  |   0.4  | 0.316 |       8.1  |
| N0_spearman_all |  20 |   0    |   0    |   0.2  | 0.104 |       9.9  |
| N0_jaccard_all  |  20 |   0.05 |   0.05 |   0.1  | 0.097 |      22.5  |
| name_only       |  20 |   1    |   1    |   1    | 1     |       1    |
| e12_structural  |  20 |   1    |   1    |   1    | 1     |       1    |
| combined        |  20 |   0.8  |   0.85 |   0.85 | 0.837 |       1.1  |

D top-5 0.750 (95% cluster CI 0.550 to 0.900). **Lift D minus best N0 (top-5): -0.150, 95% cluster-bootstrap interval -0.300 to +0.000.** Counts plus lesions (combined) minus best N0: -0.050 (-0.150 to +0.000). D top-5 on N0-tied-or-missed pairs: 0.500 (n=4).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.440 (0.250 to 0.601); N0_l1_all 0.461 (0.200 to 0.700)

## H-B1, loose truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 108 (clusters 108); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               | 108 |  0.491 |  0.62  |  0.648 | 0.57  |     36.25  |
| D_kill          | 108 |  0.194 |  0.37  |  0.435 | 0.315 |     36.269 |
| D_tic           | 108 |  0.157 |  0.333 |  0.37  | 0.278 |     37.565 |
| D_class         | 108 |  0.176 |  0.343 |  0.407 | 0.294 |     38.806 |
| N0_l1_all       | 108 |  0.574 |  0.787 |  0.833 | 0.69  |      1.843 |
| N0_cosine_all   | 108 |  0.213 |  0.324 |  0.481 | 0.327 |     25.602 |
| N0_spearman_all | 108 |  0.037 |  0.139 |  0.361 | 0.172 |     29.287 |
| N0_jaccard_all  | 108 |  0.028 |  0.056 |  0.093 | 0.088 |     23.315 |
| name_only       | 108 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  | 108 |  0.852 |  0.852 |  0.852 | 0.853 |     21.519 |
| combined        | 108 |  0.731 |  0.815 |  0.833 | 0.784 |      1.62  |

D top-5 0.648 (95% cluster CI 0.556 to 0.741). **Lift D minus best N0 (top-5): -0.185, 95% cluster-bootstrap interval -0.269 to -0.111.** Counts plus lesions (combined) minus best N0: +0.000 (-0.037 to +0.037). D top-5 on N0-tied-or-missed pairs: 0.400 (n=30).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.105 (0.056 to 0.167); N0_l1_all 0.144 (0.083 to 0.204)

## H-B1, strict_ext (sensitivity) truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 92 (clusters 92); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               |  92 |  0.511 |  0.641 |  0.674 | 0.594 |     30.989 |
| D_kill          |  92 |  0.196 |  0.38  |  0.446 | 0.326 |     31.011 |
| D_tic           |  92 |  0.163 |  0.359 |  0.402 | 0.294 |     32.315 |
| D_class         |  92 |  0.196 |  0.38  |  0.435 | 0.32  |     33.413 |
| N0_l1_all       |  92 |  0.598 |  0.837 |  0.859 | 0.718 |      1.674 |
| N0_cosine_all   |  92 |  0.25  |  0.38  |  0.511 | 0.368 |     19.033 |
| N0_spearman_all |  92 |  0.043 |  0.163 |  0.38  | 0.188 |     22.489 |
| N0_jaccard_all  |  92 |  0.033 |  0.054 |  0.087 | 0.087 |     23.337 |
| name_only       |  92 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  |  92 |  1     |  1     |  1     | 1     |      1     |
| combined        |  92 |  0.739 |  0.837 |  0.848 | 0.797 |      1.511 |

D top-5 0.674 (95% cluster CI 0.576 to 0.772). **Lift D minus best N0 (top-5): -0.185, 95% cluster-bootstrap interval -0.261 to -0.109.** Counts plus lesions (combined) minus best N0: -0.011 (-0.054 to +0.022). D top-5 on N0-tied-or-missed pairs: 0.364 (n=22).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.112 (0.054 to 0.174); N0_l1_all 0.143 (0.076 to 0.217)

## H-B1, strict_narrow (sensitivity) truth set: INCONCLUSIVE for power (3 usable pairs < 40)

pairs 3 (clusters 3); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               |   3 |  0.667 |  0.667 |  0.667 | 0.669 |     47.333 |
| D_kill          |   3 |  0.333 |  0.333 |  0.667 | 0.419 |     47.333 |
| D_tic           |   3 |  0     |  0.333 |  0.333 | 0.195 |     48     |
| D_class         |   3 |  0     |  0.333 |  0.333 | 0.139 |     47.333 |
| N0_l1_all       |   3 |  1     |  1     |  1     | 1     |      1     |
| N0_cosine_all   |   3 |  0.667 |  0.667 |  0.667 | 0.722 |      1     |
| N0_spearman_all |   3 |  0     |  0     |  0     | 0.07  |      4     |
| N0_jaccard_all  |   3 |  0.333 |  0.333 |  0.667 | 0.433 |      8.667 |
| name_only       |   3 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  |   3 |  1     |  1     |  1     | 1     |      1     |
| combined        |   3 |  1     |  1     |  1     | 1     |      1     |

D top-5 0.667 (95% cluster CI 0.000 to 1.000). **Lift D minus best N0 (top-5): -0.333, 95% cluster-bootstrap interval -1.000 to +0.000.** Counts plus lesions (combined) minus best N0: +0.000 (+0.000 to +0.000). D top-5 on N0-tied-or-missed pairs: nan (n=0).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.220 (0.000 to 0.667); N0_l1_all 0.340 (0.000 to 1.000)

## Unrankable name-agree pairs: 4x4 transition matrix (rows Mocha, columns chocolate-doom)

|        |   usable |   hot |   inert |   <4 |
|:-------|---------:|------:|--------:|-----:|
| usable |      107 |     2 |       3 |    4 |
| hot    |        2 |    10 |       0 |    5 |
| inert  |        0 |     0 |       8 |    1 |
| <4     |        2 |     0 |       0 |   69 |

105 unrankable pairs are listed in `unrankable_pairs.csv` (counted, not misses).

## Leave-one-demo-family-out (strict set)

| dropped   |   D_top5 |   best_N0_top5 |   lift |
|:----------|---------:|---------------:|-------:|
| b         |     0.45 |           0.7  |  -0.25 |
| f         |     0.65 |           0.9  |  -0.25 |
| s         |     0.7  |           0.85 |  -0.15 |
| v         |     0.65 |           0.85 |  -0.2  |

## Difference in differences versus managed-doom (same chocolate-doom functions)

{
 "note": "no managed-doom store given"
}

## H-B2 families (descriptive: no pass/fail count)

skipped

## H-B3 flagged pairs (audit list in `hb3_flagged.csv`, blind audit sample in `hb3_audit_sample.csv`)

threshold D >= 0.257 (25th percentile of random cross-port D): 4 of 20 usable strict pairs flagged (0.200); audit sample 4.

## H-B4 SFS confidence (AUC within tier, function-clustered CI; descriptive)

{
 "n": 101,
 "n_confirmed": 50,
 "thresholds": {
  "D05": 0.13677109997000692,
  "N005": 0.2938633770513468
 },
 "power_ok": true,
 "all": {
  "n": 101,
  "confirmed": 50,
  "power_ok": true,
  "sfs_score": {
   "auc": 0.49529411764705883,
   "lo": 0.38344830974842764,
   "hi": 0.6082367623936368
  },
  "tier_only": {
   "auc": 0.4472549019607843,
   "lo": 0.3434610443005448,
   "hi": 0.5423880385487527
  },
  "size_only": {
   "auc": 0.5274509803921569,
   "lo": 0.41370892295597483,
   "hi": 0.6414939914645104
  },
  "auc_D_only_confirmation": 0.5
 },
 "twin tiers (exact, twin, xtwin, seed)": {
  "n": 23,
  "confirmed": 8,
  "power_ok": false,
  "sfs_score": {
   "auc": 0.4,
   "lo": 0.16962225274725276,
   "hi": 0.6472058823529411
  },
  "tier_only": {
   "auc": 0.3958333333333333,
   "lo": 0.23529411764705882,
   "hi": 0.5803571428571429
  },
  "size_only": {
   "auc": 0.4083333333333333,
   "lo": 0.18165584415584418,
   "hi": 0.6517857142857143
  },
  "auc_D_only_confirmation": 0.2692307692307692
 },
 "extension tiers (ext1-3)": {
  "n": 78,
  "confirmed": 42,
  "power_ok": true,
  "sfs_score": {
   "auc": 0.5542328042328042,
   "lo": 0.4212089195625781,
   "hi": 0.6826493286267995
  },
  "tier_only": {
   "auc": 0.5324074074074074,
   "lo": 0.44008102254708586,
   "hi": 0.6230090116854823
  },
  "size_only": {
   "auc": 0.5582010582010583,
   "lo": 0.4242287358393507,
   "hi": 0.6873933043700484
  },
  "auc_D_only_confirmation": 0.5847222222222223
 },
 "sfs_coef": {
  "intercept": 0.46868033028637796,
  "b_tier": 0.18045836826462014,
  "b_logsize": -1.9441482195535427,
  "n_pairs": 136,
  "n_confirmed": 76,
  "source": "E15 managed-doom + prboom-plus pairs (E15_SFS_UPDATE_STEP1 step 2 model, pooled)"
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