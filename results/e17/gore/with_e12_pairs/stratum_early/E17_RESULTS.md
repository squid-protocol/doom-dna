# E17 results: Mocha Doom lesion screen (v2 analysis, strict blind pipeline)

**H-B1 verdict (strict truth set, primary): INCONCLUSIVE for power (21 usable pairs < 40)**

Demos 45; usable Mocha functions 132; chocolate-doom pool 140 (E15 masks). Name-agree pairs 213: strict 25 (narrow twin-only 3, any E12 tier 150); usable on both sides (rankable): loose 117, strict 21.
Missing-D (< 5 co-observed demos): 30.7% of all query x candidate cells, 0.162 of rankable name-agree pairs. Demos where Mocha replays chocolate-doom identically: 0.

## Gates and uninterpretable outcomes
PC1f (Mocha, within-function split-half): top-1 0.50, top-5 0.75 (n=115): pass; PC1g AMI 1.00: pass. Crash+hang share 8.3% (12066 crash rows, 3635 hang rows, 290 crash-only lesions). Hub max share 17%, tie>=5 share 10%.
Flags: none. D top-5 pass threshold max(3 x chance, 0.5 x PC1f top-5) = 0.374.

## H-B1, strict truth set: INCONCLUSIVE for power (21 usable pairs < 40)

pairs 21 (clusters 21); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               |  21 |  0.667 |  0.857 |  0.857 | 0.751 |     10.048 |
| D_kill          |  21 |  0.095 |  0.19  |  0.429 | 0.234 |     10.048 |
| D_tic           |  21 |  0.048 |  0.238 |  0.381 | 0.193 |     10.857 |
| D_class         |  21 |  0.238 |  0.381 |  0.619 | 0.398 |     10.429 |
| N0_l1_all       |  21 |  0.524 |  0.762 |  0.857 | 0.668 |      1.048 |
| N0_cosine_all   |  21 |  0.286 |  0.429 |  0.476 | 0.385 |      7.714 |
| N0_spearman_all |  21 |  0     |  0.333 |  0.524 | 0.193 |      7.857 |
| N0_jaccard_all  |  21 |  0.19  |  0.238 |  0.238 | 0.23  |     30.619 |
| name_only       |  21 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  |  21 |  1     |  1     |  1     | 1     |      1     |
| combined        |  21 |  0.857 |  0.952 |  0.952 | 0.899 |      1     |

D top-5 0.857 (95% cluster CI 0.714 to 1.000). **Lift D minus best N0 (top-5): +0.000, 95% cluster-bootstrap interval -0.238 to +0.238.** Counts plus lesions (combined) minus best N0: +0.095 (-0.095 to +0.286). D top-5 on N0-tied-or-missed pairs: 1.000 (n=4).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.433 (0.238 to 0.620); N0_l1_all 0.414 (0.238 to 0.619)

## H-B1, loose truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 117 (clusters 117); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               | 117 |  0.581 |  0.735 |  0.761 | 0.668 |     19.085 |
| D_kill          | 117 |  0.188 |  0.35  |  0.462 | 0.319 |     19.094 |
| D_tic           | 117 |  0.06  |  0.205 |  0.333 | 0.186 |     20.103 |
| D_class         | 117 |  0.222 |  0.453 |  0.615 | 0.38  |     20.863 |
| N0_l1_all       | 117 |  0.615 |  0.803 |  0.889 | 0.727 |      1.239 |
| N0_cosine_all   | 117 |  0.291 |  0.496 |  0.632 | 0.431 |     11.658 |
| N0_spearman_all | 117 |  0.111 |  0.393 |  0.581 | 0.297 |     12.325 |
| N0_jaccard_all  | 117 |  0.179 |  0.248 |  0.282 | 0.234 |     31.726 |
| name_only       | 117 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  | 117 |  0.846 |  0.846 |  0.846 | 0.847 |     22.299 |
| combined        | 117 |  0.778 |  0.889 |  0.923 | 0.841 |      1.094 |

D top-5 0.761 (95% cluster CI 0.684 to 0.838). **Lift D minus best N0 (top-5): -0.128, 95% cluster-bootstrap interval -0.214 to -0.034.** Counts plus lesions (combined) minus best N0: +0.034 (-0.026 to +0.094). D top-5 on N0-tied-or-missed pairs: 0.727 (n=22).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.091 (0.043 to 0.154); N0_l1_all 0.136 (0.077 to 0.205)

## H-B1, strict_ext (sensitivity) truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 99 (clusters 99); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               |  99 |  0.596 |  0.758 |  0.788 | 0.687 |     15.596 |
| D_kill          |  99 |  0.182 |  0.343 |  0.475 | 0.316 |     15.606 |
| D_tic           |  99 |  0.061 |  0.202 |  0.343 | 0.188 |     16.556 |
| D_class         |  99 |  0.242 |  0.465 |  0.636 | 0.401 |     17.556 |
| N0_l1_all       |  99 |  0.626 |  0.828 |  0.909 | 0.74  |      1.172 |
| N0_cosine_all   |  99 |  0.293 |  0.515 |  0.646 | 0.439 |     10.556 |
| N0_spearman_all |  99 |  0.111 |  0.414 |  0.586 | 0.304 |     11.081 |
| N0_jaccard_all  |  99 |  0.162 |  0.212 |  0.253 | 0.207 |     33.182 |
| name_only       |  99 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  |  99 |  1     |  1     |  1     | 1     |      1     |
| combined        |  99 |  0.808 |  0.919 |  0.949 | 0.866 |      1.081 |

D top-5 0.788 (95% cluster CI 0.707 to 0.869). **Lift D minus best N0 (top-5): -0.121, 95% cluster-bootstrap interval -0.212 to -0.030.** Counts plus lesions (combined) minus best N0: +0.040 (-0.020 to +0.101). D top-5 on N0-tied-or-missed pairs: 0.733 (n=15).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.122 (0.061 to 0.202); N0_l1_all 0.148 (0.091 to 0.212)

## H-B1, strict_narrow (sensitivity) truth set: INCONCLUSIVE for power (3 usable pairs < 40)

pairs 3 (clusters 3); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               |   3 |  0.667 |  1     |  1     | 0.833 |      1     |
| D_kill          |   3 |  0     |  0     |  0.333 | 0.148 |      1     |
| D_tic           |   3 |  0     |  0     |  0     | 0.084 |      1.333 |
| D_class         |   3 |  0.333 |  0.667 |  1     | 0.583 |      1     |
| N0_l1_all       |   3 |  1     |  1     |  1     | 1     |      1     |
| N0_cosine_all   |   3 |  0.333 |  0.333 |  0.333 | 0.389 |      1     |
| N0_spearman_all |   3 |  0     |  0.667 |  0.667 | 0.236 |      1     |
| N0_jaccard_all  |   3 |  0.667 |  0.667 |  0.667 | 0.672 |     21.333 |
| name_only       |   3 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  |   3 |  1     |  1     |  1     | 1     |      1     |
| combined        |   3 |  1     |  1     |  1     | 1     |      1     |

D top-5 1.000 (95% cluster CI 1.000 to 1.000). **Lift D minus best N0 (top-5): +0.000, 95% cluster-bootstrap interval +0.000 to +0.000.** Counts plus lesions (combined) minus best N0: +0.000 (+0.000 to +0.000). D top-5 on N0-tied-or-missed pairs: nan (n=0).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.463 (0.000 to 1.000); N0_l1_all 0.340 (0.000 to 1.000)

## Unrankable name-agree pairs: 4x4 transition matrix (rows Mocha, columns chocolate-doom)

|        |   usable |   hot |   inert |   <4 |
|:-------|---------:|------:|--------:|-----:|
| usable |      115 |     6 |       2 |    1 |
| hot    |        9 |    14 |       0 |    3 |
| inert  |        2 |     0 |       4 |    2 |
| <4     |        3 |     0 |       1 |   51 |

96 unrankable pairs are listed in `unrankable_pairs.csv` (counted, not misses).

## Leave-one-demo-family-out (strict set)

| dropped   |   D_top5 |   best_N0_top5 |   lift |
|:----------|---------:|---------------:|-------:|
| c         |    0.857 |          0.857 |  0     |
| f         |    0.857 |          0.857 |  0     |
| g         |    0.857 |          0.857 |  0     |
| p         |    0.857 |          0.857 |  0     |
| s         |    0.857 |          0.952 | -0.095 |
| v         |    0.857 |          0.857 |  0     |
| x         |    0.857 |          0.857 |  0     |

## Difference in differences versus managed-doom (same chocolate-doom functions)

{
 "note": "no managed-doom store given"
}

## H-B2 families (descriptive: no pass/fail count)

skipped

## H-B3 flagged pairs (audit list in `hb3_flagged.csv`, blind audit sample in `hb3_audit_sample.csv`)

threshold D >= 0.238 (25th percentile of random cross-port D): 3 of 21 usable strict pairs flagged (0.143); audit sample 3.

## H-B4 SFS confidence (AUC within tier, function-clustered CI; descriptive)

{
 "n": 110,
 "n_confirmed": 44,
 "thresholds": {
  "D05": 0.13354259931918516,
  "N005": 0.4655018133544621
 },
 "power_ok": true,
 "all": {
  "n": 110,
  "confirmed": 44,
  "power_ok": true,
  "sfs_score": {
   "auc": 0.46298209366391185,
   "lo": 0.35356588114246046,
   "hi": 0.5726691430312336
  },
  "tier_only": {
   "auc": 0.5068870523415978,
   "lo": 0.4124640958078146,
   "hi": 0.6035142623334112
  },
  "size_only": {
   "auc": 0.4543732782369146,
   "lo": 0.34065484234234233,
   "hi": 0.5607647552610787
  },
  "auc_D_only_confirmation": 0.6119955572010366
 },
 "twin tiers (exact, twin, xtwin, seed)": {
  "n": 24,
  "confirmed": 8,
  "power_ok": false,
  "sfs_score": {
   "auc": 0.453125,
   "lo": 0.2,
   "hi": 0.6853246753246752
  },
  "tier_only": {
   "auc": 0.5,
   "lo": 0.31424107142857144,
   "hi": 0.6974789915966386
  },
  "size_only": {
   "auc": 0.4140625,
   "lo": 0.1796875,
   "hi": 0.6433566433566433
  },
  "auc_D_only_confirmation": 0.4714285714285714
 },
 "extension tiers (ext1-3)": {
  "n": 86,
  "confirmed": 36,
  "power_ok": true,
  "sfs_score": {
   "auc": 0.47805555555555557,
   "lo": 0.35876266029567916,
   "hi": 0.6012237625313281
  },
  "tier_only": {
   "auc": 0.56,
   "lo": 0.46993464305818466,
   "hi": 0.6458423913043478
  },
  "size_only": {
   "auc": 0.4647222222222222,
   "lo": 0.3460320438209589,
   "hi": 0.5860521235521235
  },
  "auc_D_only_confirmation": 0.677338355304457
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