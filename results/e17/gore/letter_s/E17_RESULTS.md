# E17 results: Mocha Doom lesion screen (v2 analysis, strict blind pipeline)

**H-B1 verdict (strict truth set, primary): INCONCLUSIVE for power (no usable pairs)**

Demos 16; usable Mocha functions 105; chocolate-doom pool 140 (E15 masks). Name-agree pairs 213: strict 0 (narrow twin-only 0, any E12 tier 0); usable on both sides (rankable): loose 93, strict 0.
Missing-D (< 5 co-observed demos): 38.2% of all query x candidate cells, 0.129 of rankable name-agree pairs. Demos where Mocha replays chocolate-doom identically: 0.

## Gates and uninterpretable outcomes
PC1f (Mocha, within-function split-half): top-1 0.40, top-5 0.71 (n=90): pass; PC1g AMI 0.58: pass. Crash+hang share 8.5% (3994 crash rows, 1301 hang rows, 246 crash-only lesions). Hub max share 21%, tie>=5 share 0%.
Flags: none. D top-5 pass threshold max(3 x chance, 0.5 x PC1f top-5) = 0.356.

## H-B1, strict truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## H-B1, loose truth set: NOT PASSED (inconclusive: lift interval not within +-0.05; pass rule not met)

pairs 93 (clusters 93); chance top-5 0.036; best N0 variant (by top-5): N0_l1_all.

| method          |   n |   top1 |   top3 |   top5 |   mrr |   mean_tie |
|:----------------|----:|-------:|-------:|-------:|------:|-----------:|
| D               |  93 |  0.516 |  0.688 |  0.742 | 0.619 |     10.581 |
| D_kill          |  93 |  0.151 |  0.355 |  0.473 | 0.293 |     10.591 |
| D_tic           |  93 |  0.129 |  0.172 |  0.194 | 0.217 |     12.097 |
| D_class         |  93 |  0.204 |  0.376 |  0.473 | 0.342 |     13.796 |
| N0_l1_all       |  93 |  0.548 |  0.677 |  0.817 | 0.649 |      1.656 |
| N0_cosine_all   |  93 |  0.215 |  0.538 |  0.602 | 0.405 |      6.462 |
| N0_spearman_all |  93 |  0.183 |  0.43  |  0.462 | 0.325 |     10.828 |
| N0_jaccard_all  |  93 |  0.054 |  0.075 |  0.108 | 0.085 |     42.925 |
| name_only       |  93 |  1     |  1     |  1     | 1     |      1     |
| e12_structural  |  93 |  0     |  0     |  0     | 0.007 |    140     |
| combined        |  93 |  0.645 |  0.753 |  0.774 | 0.714 |      1.581 |

D top-5 0.742 (95% cluster CI 0.656 to 0.828). **Lift D minus best N0 (top-5): -0.075, 95% cluster-bootstrap interval -0.183 to +0.022.** Counts plus lesions (combined) minus best N0: -0.043 (-0.129 to +0.043). D top-5 on N0-tied-or-missed pairs: 0.552 (n=29).
Shuffled partners within strata of function size x reach (top-5, mean and 95% range of 200 shuffles): D 0.126 (0.065 to 0.194); N0_l1_all 0.145 (0.086 to 0.215)

## H-B1, strict_ext (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## H-B1, strict_narrow (sensitivity) truth set: INCONCLUSIVE for power (no usable pairs)

no usable pairs

## Unrankable name-agree pairs: 4x4 transition matrix (rows Mocha, columns chocolate-doom)

|        |   usable |   hot |   inert |   <4 |
|:-------|---------:|------:|--------:|-----:|
| usable |       93 |     4 |       1 |    1 |
| hot    |        3 |     6 |       0 |    1 |
| inert  |        0 |     0 |       7 |    1 |
| <4     |        3 |     0 |       0 |   93 |

120 unrankable pairs are listed in `unrankable_pairs.csv` (counted, not misses).

## Leave-one-demo-family-out (strict set)

n/a

## Difference in differences versus managed-doom (same chocolate-doom functions)

{
 "note": "no managed-doom store given"
}

## H-B2 families (descriptive: no pass/fail count)

skipped

## H-B3 flagged pairs (audit list in `hb3_flagged.csv`, blind audit sample in `hb3_audit_sample.csv`)

threshold D >= 0.242 (25th percentile of random cross-port D): 0 of 0 usable strict pairs flagged (nan); audit sample 0.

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