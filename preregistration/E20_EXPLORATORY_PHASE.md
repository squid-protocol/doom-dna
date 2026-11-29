# E20 exploratory phase: status record and plan (2026-11-29)

**Status record.** The outcome-free coverage check (`results/e20/COVERAGE_CHECK.md`, frozen at 1564b5e, results 01d6500) found S1 **not feasible** by the pre-declared rule of Amendment 2 v2: hosts with a bound strong-tier pair 16 (8 files; primary stratum 3 hosts in 2 files) against >= 30 hosts in >= 10 files; bound strict-decoy candidates on 45 hosts in 8 files with 25 donor functions (gate needs 20 hosts, 10 files, 20 donors with the caps). **S1 is therefore exploratory and the decoy-first stage is not run.** No rule, binder or threshold was changed after seeing the counts.

## What is run (descriptive; nothing here is a confirmatory test)
* **Hosts:** the 118 confirmatory-list hosts (`results/e20/confirmatory_hosts.json`). **Swaps:** every method-proposed pair that bound in the coverage check (about 270, all channels and tiers, labelled with every proposing channel), every **bound strict decoy** drawn under the pass-2 rules with the exclusion list scoped to (host, donor-function) pairs (up to 2 per host, up to 2 per donor function), plus per host the identity swap and no-op stub (observability) and, for a seeded random 20-host subset stratified by body size, the **exhaustive** set of bound signature-compatible donor functions (recall).
* **Label:** PASS/FAIL/VOID/UNSCORABLE exactly as in E20 v2 (all 19 columns including RNG indices, donor-conformant demos reaching the host, runtime executed-counter must be non-zero, hang timeout 6x clean time with a 15 s floor).
* **Order:** (1) freeze by one commit, before any swap is run: the analysis code, the FAIL audit protocol and the text-audit protocol for passing decoys; (2) run all swaps; (3) run the frozen analysis; read results only after (1).

## Descriptive outputs (all with exact or Wilson intervals; cluster by host, source file and donor function, the two-way interval co-reported)
1. Swap pass rate by channel and tier (top-1 of each channel and every proposal), by near-identical text (similarity >= 0.90) versus not, by name-agree status, by observability, and **the same table under intent-to-treat** (UNSCORABLE as FAIL and as PASS) with binding rates beside it (**"binding-limited"** where the worst case interval includes 0).
2. Strong-tier versus bound-decoy pass rate (pooled contrast, descriptive), and the decoy pass rate per kind (strict, wrong-body, within-engine) with exact bounds, each with the caveat that the decoys are interface-compatible and twin-like.
3. Recall (S3): in the exhaustive subset, which passing donors each channel ranks in its top 3 and how many passers no channel proposes; Wilson intervals; pass rate by body size; every passer that no channel found is text-audited.
4. S4 out-of-sample: whether the size-aware SFS confidence score and lesion D separate passes from fails (AUC, within tier), prboom-plus rows labelled in-sample for SFS, on an unselected frame where possible.
5. Passing decoys are text-audited blind to channel and host (function text only) and **reported raw and with reclassification as a sensitivity**; FAILs of method-chosen pairs are diagnosed by the registered column-diff protocol without changing labels.

## Limits (stated now)
Exploratory, not a confirmatory S1; the strong-tier primary stratum has about 3 hosts, so claims about structure-found twins that are not near-copies cannot be made; the scorable set is the vanilla-compatible, bindable subset (Boom-diverged twins are censored by binding); pass means interchangeable on these demos, not equivalent; decoys are interface-compatible so the decoy rate is a bound for easy non-twins only; E15 to E19 results are known to the authors; same-language (C) and one host.

## Correction (2026-11-29, after the run)
The plan above says "every method-proposed pair that bound in the coverage check (about 270)". **That figure was wrong** (a misreading of the coverage aggregates by the author): the sealed coverage file holds **55 bound method-proposed pairs** (of 251 donor-eligible proposals), plus bound decoy candidates. The run used all 55. Results: `results/e20/EXPLORATORY_RESULTS.md` (freeze d361014, results be7ef21).
