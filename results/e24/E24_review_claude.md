<!-- Claude subagent, independent review of E24 DRAFT v1, 2026-11-29. Returned as its final message; saved here (findings and fixes). -->
# E24 design review (draft v1)

Checked against E8, E22, E23 and the R1 rows of `snapshots.csv`. No E24 quantity was computed.

1. **Blocking. The strict-row conditioning decides P2 in advance.** E22 found that names almost never change on rows that other layers anchor (the "name changed" cells held 0 to 5 rows in all but one program). In E24, N's strict rows are anchored by T, B, C, V or F, and V and F are built from names (call vocabulary is stemmed names; fields are named fields). So Δ_N on strict rows sits near 0 by construction, P2 reduces to "comments decay", and E8's finding that names fall (0.11) is hidden.
   * **Fix:** score P2 on rows anchored only by layers that do not depend on names (T and B, plus C for N's side); report the number of name-changed rows with a registered minimum below which P2 is untestable; run reach-based Δ_N as a co-primary.
2. **Blocking. The strict-row population changes with age, so survivorship drives the result.** As code erodes, strict rows narrow toward the most conserved functions, inflating late retention and shrinking every Δ, by different amounts for different layers (T's strict rows are often anchored by C, and C's by T).
   * **Fix:** a fixed cohort as primary: the linuxdoom functions anchored at the earliest usable snapshot, tracked at every later one, with two bounds (unanchored counted as lost; unanchored dropped), and the strict-row count and anchor mix reported per snapshot.
3. **Blocking. Refitting cutoffs per snapshot brings growth back in.** The C, B and V cutoffs are decoy q-values, so more port documents mean more decoy hits, a higher cutoff and fewer kept rows; comments also refit IDF per pair.
   * **Fix:** one fixed cutoff per lineage and layer as primary (frozen at the head, or pooled across snapshots), with per-snapshot cutoffs as a sensitivity, and each cutoff's trajectory reported against log n.
4. **Blocking. Δ can span different snapshots for different layers.** "Earliest usable" is defined per layer, and C cutoffs can be empty at some snapshots (doomretro and eternity at the head), so Δ_T and Δ_C can cover different spans in one lineage.
   * **Fix:** compute the paired difference only over snapshots where both layers are observable, using the same end points or a Theil-Sen slope over the common points.
5. **Important. The two-point Δ is fragile, and some early snapshots are not clean.**
   * inter-doom at f=0 has lower name retention (0.74) than at f=0.125 (0.88), with a different function count: an import or restructure, not erosion.
   * edge-classic's early snapshots are a hybrid, with names at 0.20 (0.03 at the head).
   * prboom-plus at f=1/32 has 2,010 functions against about 1,000 later.
   * eternity switches from C to C++ between f=1/8 and f=1/4, odamex drifts less, and edge-classic's C share drops from 27% to about 0; these steps hit T and B through tokenisation, not erosion.
   * **Fix:** a slope or mean-of-ends estimator; pre-registered exclusion flags for an import or step change and for language composition; a sensitivity dropping the first snapshot.
6. **Blocking. P1 and P2 may be untestable or have little power, and the draft contradicts itself.** Section G says code text is observable "in C ports only", while E22 defines T as unobservable only across languages and reports it for odamex and srb2. If T is C-only, only 7 lineages qualify, fewer than P1's 8; even counting C++, empty cutoffs and edge-classic's near-zero rows put the count at about the threshold. Several lineages have duplicate snapshots (woof 6 distinct, fastdoom 4, srb2 nearly flat), and with n = 8 the Wilcoxon test needs at most about 2 small negatives to reach p < 0.05.
   * **Fix:** state T's observability exactly; count usable snapshots as distinct commits; run a counts-only feasibility table before registration; add a power statement like E8's; pre-state what happens if fewer than 8 lineages qualify.
7. **Important. Floors and ceilings make Δ hard to compare across layers.** N starts near 1, and T in the Boom family near 0.3.
   * **Fix:** a relative or logit-scale amplitude as a registered sensitivity.
8. **Important. The growth control S2 cannot be estimated as written.** Within a lineage, age and log n are nearly collinear (chocolate-doom grows monotonically from 633 to 2,160 functions); with 4 to 7 points and two regressors the partial slope has 1 to 4 degrees of freedom, so E8's "the trend vanished" may be collinearity rather than confounding.
   * **Fix:** a collinearity rule (if |r(age, log n)| > 0.9, S2 is unidentifiable for that lineage); a direct crowding control (restrict the candidate pool to files that existed at the earliest snapshot); and note that the paired difference already cancels any size effect common to both layers.
9. **Important. The partner rule is not E22's rule "unchanged".** E22 nominated with N, T, B and C only; adding V and F changes the plurality, ties and strict rows.
   * **Fix:** call the rule new, reconcile the head values with E22's, run E22's four-nominator rule as a sensitivity, and use leave-L-out partner selection.
10. **Important. V and F carry E23's known defect.** E23 failed C1 because of libc callee overlap.
    * **Fix:** register the libc-drop fix as primary, or exclude V and F from the nominators.
11. **Minor. Masking and comment-arm sensitivities are missing.**
    * **Fix:** E22's stricter masking as a P2 sensitivity, and the share of functions with unobservable comments over age.
12. **Minor. The bootstrap and the inference are unspecified.**
    * **Fix:** resample functions jointly across a lineage's snapshots, clustered by file; state that Wilcoxon uses per-lineage point estimates; use tau-b with ties; note that n = 4 makes tau coarse.
13. **Minor. Fork dating per layer is underspecified.** E8 Amendment 1 replaced the cited rule with a hinge model, an error-in-years measure, a midpoint baseline and placebos, and measured child against parent at the same date; on kocoa/mocha only N, C, V and F can be observed, and three usable pairs cannot rank layers.
    * **Fix:** use Amendment 1's estimator and child-against-parent retention, keep it descriptive, and drop any "best layer" claim.
14. **Minor. The control criterion is vague.** On controls g\* rarely exists, so strict-row retention is undefined, and testing "any snapshot" across many layers and snapshots throws up false exceedances.
    * **Fix:** score controls on reach and anchored share against the null's 95th percentile, with a pre-stated tolerated count.
15. **Minor. Blinding.** The head endpoint of every Δ is known from E22 and E23, and E8 gives the early name values; disclose this as part of the prediction's basis.

**Verdict:** not ready to register. Findings 1 to 4 and 6 must be fixed first. A fixed-cohort, fixed-cutoff design with a counts-only feasibility table would make it registrable.
