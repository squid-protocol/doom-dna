# E17 results: Mocha Doom lesion screen (v2 analysis, strict blind pipeline)

**H-B1 verdict (strict truth set, primary): INCONCLUSIVE for power (22 usable pairs < 40)**

Demos 62; usable Mocha functions 140; chocolate-doom pool 140 (E15 masks). Name-agree pairs 213: strict 25 (narrow twin-only 3, any E12 tier 150); usable on both sides (rankable): loose 122, strict 22.
Missing-D (< 5 co-observed demos): 30.7% of all query x candidate cells, 0.148 of rankable name-agree pairs. Demos where Mocha replays chocolate-doom identically: 5.

## Gates and uninterpretable outcomes
PC1f (Mocha, within-function split-half): top-1 0.49, top-5 0.76 (n=124): pass; PC1g AMI 1.00: pass. Crash+hang share 8.3% (15043 crash rows, 4747 hang rows, 307 crash-only lesions). Hub max share 19%, tie>=5 share 9%.
Flags: none. D top-5 pass threshold max(3 x chance, 0.5 x PC1f top-5) = 0.379.

## H-B1, strict truth set: INCONCLUSIVE for power (22 usable pairs < 40)

pairs 22 (clusters 22); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method            |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:------------------|----:|-------:|-------:|-------:|------:|-----------:|
| D                 |  22 |  0.727 |  0.818 |  0.864 | 0.773 |     13.636 |
| D_kill            |  22 |  0.045 |  0.409 |  0.455 | 0.256 |     13.636 |
| D_tic             |  22 |  0.182 |  0.409 |  0.455 | 0.318 |     14.364 |
| D_class           |  22 |  0.182 |  0.545 |  0.727 | 0.415 |     13.773 |
| N0_l1_all         |  22 |  0.591 |  0.864 |  0.909 | 0.746 |      1.045 |
| N0_cosine_all     |  22 |  0.091 |  0.409 |  0.545 | 0.282 |     13.727 |
| N0_spearman_all   |  22 |  0.045 |  0.318 |  0.5   | 0.247 |     13.818 |
| N0_jaccard_all    |  22 |  0.182 |  0.227 |  0.273 | 0.243 |     17.545 |
| N0_l1_match       |  22 |  0.409 |  0.5   |  0.636 | 0.491 |     27.364 |
| N0_cosine_match   |  22 |  0.091 |  0.273 |  0.364 | 0.202 |     65.273 |
| N0_spearman_match |  22 |  0     |  0.045 |  0.136 | 0.072 |     72.818 |
| N0_jaccard_match  |  22 |  0     |  0     |  0     | 0.021 |     82.364 |
| name_only         |  22 |  1     |  1     |  1     | 1     |      1     |
| e12_structural    |  22 |  1     |  1     |  1     | 1     |      1     |
| combined          |  22 |  0.955 |  1     |  1     | 0.97  |      1     |

D top-5 0.864 (95% cluster CI 0.727 to 1.000). **Lift D minus best N0 (top-5): -0.045, 95% cluster-bootstrap interval -0.227 to +0.136.** Counts plus lesions (combined) minus best N0: +0.091 (+0.000 to +0.227). D top-5 on N0-tied-or-missed pairs: 1.000 (n=3).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.390 (0.182 to 0.636); N0_l1_all 0.411 (0.182 to 0.636)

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
| e12_structural    | 122 |  0.844 |  0.844 |  0.844 | 0.845 |     22.566 |
| combined          | 122 |  0.852 |  0.951 |  0.967 | 0.906 |      1.049 |

D top-5 0.803 (95% cluster CI 0.730 to 0.869). **Lift D minus best N0 (top-5): -0.139, 95% cluster-bootstrap interval -0.221 to -0.057.** Counts plus lesions (combined) minus best N0: +0.025 (-0.025 to +0.074). D top-5 on N0-tied-or-missed pairs: 0.933 (n=15).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.097 (0.049 to 0.156); N0_l1_all 0.161 (0.107 to 0.222)

## H-B1, strict_ext (sensitivity) truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 103 (clusters 103); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method            |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:------------------|----:|-------:|-------:|-------:|------:|-----------:|
| D                 | 103 |  0.641 |  0.796 |  0.835 | 0.728 |     14.942 |
| D_kill            | 103 |  0.165 |  0.398 |  0.544 | 0.336 |     14.942 |
| D_tic             | 103 |  0.136 |  0.291 |  0.369 | 0.264 |     15.806 |
| D_class           | 103 |  0.214 |  0.485 |  0.67  | 0.399 |     16.155 |
| N0_l1_all         | 103 |  0.699 |  0.883 |  0.951 | 0.806 |      1.146 |
| N0_cosine_all     | 103 |  0.136 |  0.534 |  0.641 | 0.361 |     11.388 |
| N0_spearman_all   | 103 |  0.126 |  0.456 |  0.641 | 0.331 |     11.913 |
| N0_jaccard_all    | 103 |  0.184 |  0.272 |  0.311 | 0.255 |     17.854 |
| N0_l1_match       | 103 |  0.34  |  0.398 |  0.485 | 0.403 |     35.311 |
| N0_cosine_match   | 103 |  0.087 |  0.223 |  0.243 | 0.165 |     79.825 |
| N0_spearman_match | 103 |  0     |  0.019 |  0.049 | 0.045 |     86.583 |
| N0_jaccard_match  | 103 |  0     |  0.019 |  0.019 | 0.029 |     91.34  |
| name_only         | 103 |  1     |  1     |  1     | 1     |      1     |
| e12_structural    | 103 |  1     |  1     |  1     | 1     |      1     |
| combined          | 103 |  0.883 |  0.971 |  0.99  | 0.931 |      1.049 |

D top-5 0.835 (95% cluster CI 0.757 to 0.903). **Lift D minus best N0 (top-5): -0.117, 95% cluster-bootstrap interval -0.204 to -0.029.** Counts plus lesions (combined) minus best N0: +0.039 (+0.000 to +0.087). D top-5 on N0-tied-or-missed pairs: 1.000 (n=10).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.126 (0.068 to 0.194); N0_l1_all 0.172 (0.107 to 0.243)

## H-B1, strict_narrow (sensitivity) truth set: INCONCLUSIVE for power (3 usable pairs < 40)

pairs 3 (clusters 3); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method            |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:------------------|----:|-------:|-------:|-------:|------:|-----------:|
| D                 |   3 |  0.667 |  1     |  1     | 0.778 |      1     |
| D_kill            |   3 |  0     |  0.333 |  0.333 | 0.181 |      1     |
| D_tic             |   3 |  0     |  0.333 |  0.333 | 0.198 |      1     |
| D_class           |   3 |  0.333 |  0.667 |  1     | 0.583 |      1     |
| N0_l1_all         |   3 |  1     |  1     |  1     | 1     |      1     |
| N0_cosine_all     |   3 |  0.333 |  0.333 |  0.667 | 0.456 |      1     |
| N0_spearman_all   |   3 |  0     |  0.333 |  0.667 | 0.236 |      1     |
| N0_jaccard_all    |   3 |  0.667 |  0.667 |  0.667 | 0.683 |      7.667 |
| N0_l1_match       |   3 |  0.333 |  0.333 |  0.333 | 0.343 |     48.333 |
| N0_cosine_match   |   3 |  0     |  0     |  0     | 0.007 |    140     |
| N0_spearman_match |   3 |  0     |  0     |  0     | 0.007 |    140     |
| N0_jaccard_match  |   3 |  0     |  0     |  0     | 0.038 |     96.667 |
| name_only         |   3 |  1     |  1     |  1     | 1     |      1     |
| e12_structural    |   3 |  1     |  1     |  1     | 1     |      1     |
| combined          |   3 |  1     |  1     |  1     | 1     |      1     |

D top-5 1.000 (95% cluster CI 1.000 to 1.000). **Lift D minus best N0 (top-5): +0.000, 95% cluster-bootstrap interval +0.000 to +0.000.** Counts plus lesions (combined) minus best N0: +0.000 (+0.000 to +0.000). D top-5 on N0-tied-or-missed pairs: nan (n=0).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.463 (0.000 to 1.000); N0_l1_all 0.340 (0.000 to 1.000)

## Unrankable name-agree pairs: 4x4 transition matrix (rows Mocha, columns chocolate-doom)

|        |   usable |   hot |   inert |   <4 |
|:-------|---------:|------:|--------:|-----:|
| usable |      121 |     5 |       3 |    3 |
| hot    |        7 |    13 |       0 |    4 |
| inert  |        2 |     0 |       5 |    2 |
| <4     |        3 |     0 |       1 |   44 |

91 unrankable pairs are listed in `unrankable_pairs.csv` (counted, not misses).

## Leave-one-demo-family-out (strict set)

| dropped   |   D_top5 |   best_N0_top5 |   lift |
|:----------|---------:|---------------:|-------:|
| b         |    0.864 |          0.864 |  0     |
| c         |    0.864 |          0.909 | -0.045 |
| f         |    0.818 |          0.864 | -0.045 |
| g         |    0.818 |          0.864 | -0.045 |
| p         |    0.864 |          0.909 | -0.045 |
| s         |    0.864 |          1     | -0.136 |
| v         |    0.818 |          0.955 | -0.136 |
| x         |    0.864 |          0.909 | -0.045 |

## Difference in differences versus managed-doom (same chocolate-doom functions)

{
 "note": "no managed-doom store given"
}

## H-B2 families (descriptive: no pass/fail count)

skipped

## H-B3 flagged pairs (audit list in `hb3_flagged.csv`, blind audit sample in `hb3_audit_sample.csv`)

threshold D >= 0.245 (25th percentile of random cross-port D): 2 of 22 usable strict pairs flagged (0.091); audit sample 2.

## H-B4 SFS confidence (AUC within tier, function-clustered CI; descriptive)

{
 "n": 114,
 "n_confirmed": 50,
 "thresholds": {
  "D05": 0.14226468630712166,
  "N005": 0.3548728631645831
 },
 "power_ok": true,
 "all": {
  "n": 114,
  "confirmed": 50,
  "power_ok": true,
  "sfs_score": {
   "auc": 0.47765625,
   "lo": 0.3807343959689845,
   "hi": 0.5839085070559957
  },
  "tier_only": {
   "auc": 0.49125,
   "lo": 0.39952585079170555,
   "hi": 0.585611817617866
  },
  "size_only": {
   "auc": 0.47578125,
   "lo": 0.37916288742333293,
   "hi": 0.5783970338204208
  },
  "auc_D_only_confirmation": 0.6781966575981345
 },
 "twin tiers (exact, twin, xtwin, seed)": {
  "n": 25,
  "confirmed": 8,
  "power_ok": false,
  "sfs_score": {
   "auc": 0.5441176470588235,
   "lo": 0.31164610389610387,
   "hi": 0.78
  },
  "tier_only": {
   "auc": 0.5073529411764706,
   "lo": 0.3332792207792208,
   "hi": 0.7023809523809523
  },
  "size_only": {
   "auc": 0.5147058823529411,
   "lo": 0.28568948412698414,
   "hi": 0.746031746031746
  },
  "auc_D_only_confirmation": 0.5441176470588235
 },
 "extension tiers (ext1-3)": {
  "n": 89,
  "confirmed": 42,
  "power_ok": true,
  "sfs_score": {
   "auc": 0.49214792299898685,
   "lo": 0.37434263459023026,
   "hi": 0.6189081943753111
  },
  "tier_only": {
   "auc": 0.5709219858156028,
   "lo": 0.48406021662819315,
   "hi": 0.6542210170419012
  },
  "size_only": {
   "auc": 0.4688449848024316,
   "lo": 0.3469654240576497,
   "hi": 0.5942600448126363
  },
  "auc_D_only_confirmation": 0.7364953886693018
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