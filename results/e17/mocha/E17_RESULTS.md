# E17 results: Mocha Doom lesion screen (v2 analysis, strict blind pipeline)

**H-B1 verdict (strict truth set, primary): INCONCLUSIVE for power (6 usable pairs < 40)**

Demos 77; usable Mocha functions 112; chocolate-doom pool 140 (E15 masks). Name-agree pairs 99: strict 6 (narrow twin-only 0, any E12 tier 50); usable on both sides (rankable): loose 70, strict 6.
Missing-D (< 5 co-observed demos): 23.2% of all query x candidate cells, 0.071 of rankable name-agree pairs. Demos where Mocha replays chocolate-doom identically: 49.

## Gates and uninterpretable outcomes
PC1f (Mocha, within-function split-half): top-1 0.51, top-5 0.77 (n=90): pass; PC1g AMI 0.74: pass. Crash+hang share 8.9% (13983 crash rows, 2296 hang rows, 231 crash-only lesions). Hub max share 19%, tie>=5 share 0%.
Flags: none. D top-5 pass threshold max(3 x chance, 0.5 x PC1f top-5) = 0.383.

## H-B1, strict truth set: INCONCLUSIVE for power (6 usable pairs < 40)

pairs 6 (clusters 6); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method            |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:------------------|----:|-------:|-------:|-------:|------:|-----------:|
| D                 |   6 |  0.667 |  0.667 |  0.833 | 0.724 |      1     |
| D_kill            |   6 |  0.667 |  0.667 |  0.667 | 0.676 |      1     |
| D_tic             |   6 |  0     |  0.167 |  0.333 | 0.199 |      3     |
| D_class           |   6 |  0.5   |  0.5   |  0.833 | 0.578 |      1     |
| N0_l1_all         |   6 |  1     |  1     |  1     | 1     |      1     |
| N0_cosine_all     |   6 |  0     |  0.5   |  0.667 | 0.226 |      1     |
| N0_spearman_all   |   6 |  0.667 |  1     |  1     | 0.806 |      1     |
| N0_jaccard_all    |   6 |  0.5   |  0.5   |  0.667 | 0.55  |     14.5   |
| N0_l1_match       |   6 |  1     |  1     |  1     | 1     |      1     |
| N0_cosine_match   |   6 |  0.333 |  1     |  1     | 0.667 |      1.667 |
| N0_spearman_match |   6 |  0.667 |  1     |  1     | 0.833 |      1.333 |
| N0_jaccard_match  |   6 |  0.333 |  0.333 |  0.667 | 0.425 |     15     |
| name_only         |   6 |  1     |  1     |  1     | 1     |      1     |
| e12_structural    |   6 |  1     |  1     |  1     | 1     |      1     |
| combined          |   6 |  1     |  1     |  1     | 1     |      1     |

D top-5 0.833 (95% cluster CI 0.500 to 1.000). **Lift D minus best N0 (top-5): -0.167, 95% cluster-bootstrap interval -0.500 to +0.000.** Counts plus lesions (combined) minus best N0: +0.000 (+0.000 to +0.000). D top-5 on N0-tied-or-missed pairs: nan (n=0).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.142 (0.000 to 0.500); N0_l1_all 0.223 (0.000 to 0.667)

## H-B1, loose truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 70 (clusters 70); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method            |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:------------------|----:|-------:|-------:|-------:|------:|-----------:|
| D                 |  70 |  0.729 |  0.843 |  0.871 | 0.786 |      9.571 |
| D_kill            |  70 |  0.471 |  0.643 |  0.686 | 0.565 |      9.571 |
| D_tic             |  70 |  0.114 |  0.214 |  0.3   | 0.232 |     10.557 |
| D_class           |  70 |  0.243 |  0.486 |  0.629 | 0.398 |      9.929 |
| N0_l1_all         |  70 |  0.857 |  1     |  1     | 0.929 |      1.043 |
| N0_cosine_all     |  70 |  0.086 |  0.486 |  0.614 | 0.31  |      7.429 |
| N0_spearman_all   |  70 |  0.257 |  0.586 |  0.757 | 0.455 |      9.586 |
| N0_jaccard_all    |  70 |  0.271 |  0.471 |  0.514 | 0.383 |     16.343 |
| N0_l1_match       |  70 |  0.871 |  0.943 |  0.943 | 0.91  |      2.1   |
| N0_cosine_match   |  70 |  0.586 |  0.857 |  0.871 | 0.711 |     19.286 |
| N0_spearman_match |  70 |  0.643 |  0.829 |  0.843 | 0.735 |     20.829 |
| N0_jaccard_match  |  70 |  0.171 |  0.3   |  0.471 | 0.285 |     24.814 |
| name_only         |  70 |  1     |  1     |  1     | 1     |      1     |
| e12_structural    |  70 |  0.614 |  0.614 |  0.614 | 0.617 |     54.471 |
| combined          |  70 |  0.943 |  0.986 |  0.986 | 0.965 |      1     |

D top-5 0.871 (95% cluster CI 0.786 to 0.943). **Lift D minus best N0 (top-5): -0.129, 95% cluster-bootstrap interval -0.214 to -0.057.** Counts plus lesions (combined) minus best N0: -0.014 (-0.043 to +0.000). D top-5 on N0-tied-or-missed pairs: 1.000 (n=3).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.164 (0.086 to 0.257); N0_l1_all 0.213 (0.128 to 0.314)

## H-B1, strict_ext (sensitivity) truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; N0 better, interval below 0)

pairs 43 (clusters 43); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method            |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:------------------|----:|-------:|-------:|-------:|------:|-----------:|
| D                 |  43 |  0.767 |  0.837 |  0.884 | 0.813 |     13.93  |
| D_kill            |  43 |  0.512 |  0.674 |  0.674 | 0.591 |     13.93  |
| D_tic             |  43 |  0.093 |  0.233 |  0.326 | 0.233 |     15.116 |
| D_class           |  43 |  0.233 |  0.488 |  0.628 | 0.394 |     14.209 |
| N0_l1_all         |  43 |  0.837 |  1     |  1     | 0.919 |      1.047 |
| N0_cosine_all     |  43 |  0.093 |  0.419 |  0.558 | 0.281 |     10.744 |
| N0_spearman_all   |  43 |  0.279 |  0.605 |  0.744 | 0.471 |     11.209 |
| N0_jaccard_all    |  43 |  0.372 |  0.581 |  0.651 | 0.485 |     13.674 |
| N0_l1_match       |  43 |  0.837 |  0.907 |  0.907 | 0.877 |      2.744 |
| N0_cosine_match   |  43 |  0.558 |  0.86  |  0.884 | 0.703 |     17.628 |
| N0_spearman_match |  43 |  0.651 |  0.86  |  0.86  | 0.752 |     17.558 |
| N0_jaccard_match  |  43 |  0.279 |  0.395 |  0.558 | 0.38  |     26.884 |
| name_only         |  43 |  1     |  1     |  1     | 1     |      1     |
| e12_structural    |  43 |  1     |  1     |  1     | 1     |      1     |
| combined          |  43 |  0.953 |  1     |  1     | 0.977 |      1     |

D top-5 0.884 (95% cluster CI 0.791 to 0.977). **Lift D minus best N0 (top-5): -0.116, 95% cluster-bootstrap interval -0.233 to -0.023.** Counts plus lesions (combined) minus best N0: +0.000 (+0.000 to +0.000). D top-5 on N0-tied-or-missed pairs: 1.000 (n=2).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.234 (0.139 to 0.373); N0_l1_all 0.285 (0.163 to 0.442)

## H-B1, strict_narrow (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## Unrankable name-agree pairs: 4x4 transition matrix (rows Mocha, columns chocolate-doom)

|        |   usable |   hot |   inert |   <4 |
|:-------|---------:|------:|--------:|-----:|
| usable |       70 |     1 |       1 |    0 |
| hot    |        0 |     3 |       0 |    1 |
| inert  |        2 |     0 |       1 |    0 |
| <4     |        6 |     0 |       0 |   14 |

29 unrankable pairs are listed in `unrankable_pairs.csv` (counted, not misses).

## Leave-one-demo-family-out (strict set)

| dropped   |   D_top5 |   best_N0_top5 |   lift |
|:----------|---------:|---------------:|-------:|
| b         |    0.833 |              1 | -0.167 |
| c         |    0.833 |              1 | -0.167 |
| f         |    0.833 |              1 | -0.167 |
| g         |    0.667 |              1 | -0.333 |
| p         |    0.833 |              1 | -0.167 |
| s         |    0.833 |              1 | -0.167 |
| v         |    0.833 |              1 | -0.167 |
| x         |    0.833 |              1 | -0.167 |

## Difference in differences versus managed-doom (same chocolate-doom functions)

{
 "managed_doom": {
  "n": 100,
  "D_top5": 0.9,
  "best_n0": "N0_l1_all",
  "n0_top5": 1.0,
  "gap": -0.09999999999999998
 },
 "strict": {
  "n": 6,
  "mocha_gap": -0.16666666666666666,
  "md_gap": -0.16666666666666666,
  "did": 0.0,
  "lo": 0.0,
  "hi": 0.0
 },
 "loose": {
  "n": 57,
  "mocha_gap": -0.10526315789473684,
  "md_gap": -0.07017543859649122,
  "did": -0.03508771929824561,
  "lo": -0.10526315789473684,
  "hi": 0.03508771929824561
 }
}

## H-B2 families (descriptive: no pass/fail count)

chocolate-doom lesion classes reproduced: k = 14 (E15: 11).

|   family |   choc_lesions |   matched_hosts |   mocha_lesions |   dist | within_0_4   |   null_mean |   null_p05 |
|---------:|---------------:|----------------:|----------------:|-------:|:-------------|------------:|-----------:|
|        0 |            338 |              11 |             607 |  0.919 | False        |       1.035 |      1.028 |
|        1 |            838 |              37 |            1325 |  0.405 | False        |       0.608 |      0.602 |
|        2 |            552 |              25 |             810 |  0.489 | False        |       0.485 |      0.48  |
|        3 |             91 |              17 |             288 |  1.109 | False        |       1.16  |      1.148 |
|        4 |            301 |              38 |            1253 |  1.172 | False        |       1.209 |      1.205 |
|        5 |            129 |              14 |             283 |  0.377 | True         |       0.444 |      0.435 |
|        6 |            130 |               8 |             441 |  0.625 | False        |       0.718 |      0.713 |
|        7 |             76 |              20 |             597 |  2.374 | False        |       2.387 |      2.386 |
|        8 |            113 |               9 |             219 |  0.435 | False        |       0.501 |      0.491 |
|        9 |             88 |              15 |             695 |  1.197 | False        |       1.211 |      1.206 |
|       10 |            125 |              12 |             157 |  0.382 | True         |       0.442 |      0.422 |
|       11 |            300 |              16 |             639 |  0.449 | False        |       0.574 |      0.567 |
|       12 |            288 |              28 |            1076 |  0.459 | False        |       0.641 |      0.636 |
|       13 |            114 |              13 |             583 |  0.77  | False        |       0.926 |      0.916 |

## H-B3 flagged pairs (audit list in `hb3_flagged.csv`, blind audit sample in `hb3_audit_sample.csv`)

threshold D >= 0.248 (25th percentile of random cross-port D): 0 of 6 usable strict pairs flagged (0.000); audit sample 0.

## H-B4 SFS confidence (AUC within tier, function-clustered CI; descriptive)

{
 "n": 67,
 "n_confirmed": 32,
 "thresholds": {
  "D05": 0.1329316127522008,
  "N005": 0.4088545854898179
 },
 "power_ok": true,
 "all": {
  "n": 67,
  "confirmed": 32,
  "power_ok": true,
  "sfs_score": {
   "auc": 0.7508928571428571,
   "lo": 0.63122186942959,
   "hi": 0.8626292335115865
  },
  "tier_only": {
   "auc": 0.5772321428571429,
   "lo": 0.44954954954954957,
   "hi": 0.7022662726247118
  },
  "size_only": {
   "auc": 0.7473214285714286,
   "lo": 0.6207611601953034,
   "hi": 0.8591870212458447
  },
  "auc_D_only_confirmation": 0.7780952380952381
 },
 "twin tiers (exact, twin, xtwin, seed)": {
  "n": 9,
  "confirmed": 5,
  "power_ok": false,
  "sfs_score": {
   "auc": 0.75,
   "lo": 0.25,
   "hi": 1.0
  },
  "tier_only": {
   "auc": 0.5,
   "lo": 0.5,
   "hi": 0.5
  },
  "size_only": {
   "auc": 0.75,
   "lo": 0.25,
   "hi": 1.0
  },
  "auc_D_only_confirmation": 0.35714285714285715
 },
 "extension tiers (ext1-3)": {
  "n": 58,
  "confirmed": 27,
  "power_ok": true,
  "sfs_score": {
   "auc": 0.7610513739545998,
   "lo": 0.6272141878618693,
   "hi": 0.8785904164533196
  },
  "tier_only": {
   "auc": 0.5752688172043011,
   "lo": 0.43689903846153844,
   "hi": 0.7024123376623375
  },
  "size_only": {
   "auc": 0.7443249701314217,
   "lo": 0.6041616586538461,
   "hi": 0.8653869047619048
  },
  "auc_D_only_confirmation": 0.8322981366459627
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

## H-B5 E16 frozen scorer, Mocha lesions on chocolate-doom (exploratory)

| method          |   n |   top1 |   top3 |   top5 |   top10 |   mrr |
|:----------------|----:|-------:|-------:|-------:|--------:|------:|
| random (chance) | 732 |  0.007 |  0.021 |  0.036 |   0.071 | 0.039 |
| dictionary      | 732 |  0.384 |  0.79  |  0.852 |   0.888 | 0.577 |
| dictionary_C    | 732 |  0.34  |  0.65  |  0.753 |   0.833 | 0.517 |
| ochiai          | 732 |  0.098 |  0.215 |  0.317 |   0.35  | 0.199 |
| tarantula       | 732 |  0.012 |  0.054 |  0.141 |   0.249 | 0.077 |
| metallaxis      | 732 |  0.35  |  0.563 |  0.609 |   0.737 | 0.485 |
| size            | 732 |  0     |  0     |  0     |   0     | 0.029 |
| calls           | 732 |  0.048 |  0.1   |  0.148 |   0.289 | 0.126 |
| family          | 732 |  0.071 |  0.118 |  0.129 |   0.266 | 0.143 |
| shuffled        | 732 |  0.002 |  0.044 |  0.048 |   0.073 | 0.042 |

{
 "bootstrap": {
  "ochiai": {
   "delta": 0.5351568301179391,
   "lo": 0.36441052744017444,
   "hi": 0.6990240561648937
  },
  "metallaxis": {
   "delta": 0.24221242159024478,
   "lo": 0.1438346416964398,
   "hi": 0.34569536377150534
  },
  "family": {
   "delta": 0.7230810374752612,
   "lo": 0.6168708534625755,
   "hi": 0.822089202125983
  },
  "size": {
   "delta": 0.8516775246419707,
   "lo": 0.7719907010591355,
   "hi": 0.9199235176480253
  },
  "calls": {
   "delta": 0.7040825270469732,
   "lo": 0.5823098458154808,
   "hi": 0.8154807284157677
  },
  "dictionary_C": {
   "delta": 0.09829791560460448,
   "lo": 0.04634052241343448,
   "hi": 0.16966393815760458
  },
  "shuffled": {
   "delta": 0.8032484637495667,
   "lo": 0.7032526067922182,
   "hi": 0.8909141072963053
  }
 },
 "a1": {
  "top5": 0.8516775246419707,
  "ochiai_top5": 0.3165206945240316,
  "lift": 0.5351568301179391,
  "ci": [
   0.36441052744017444,
   0.6990240561648937
  ],
  "n_functions": 33,
  "power_ok": true,
  "pass": true
 },
 "dropped": 524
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