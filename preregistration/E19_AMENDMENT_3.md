# E19 Amendment 3 (DRAFT, 2026-11-28): how out-of-scope reference hits are treated in the instrumented-scope map

**Status: DRAFT; two independent reviews and a dated reconciliation before it takes effect.** Amends `E19_TWIN_ASSEMBLY.md` (d4fa7ba), `E19_AMENDMENT_1.md` and `E19_AMENDMENT_2.md`. The map code was frozen at 6e509a2 and run once (map v1); nothing in the frozen code changes.

## A. What the registration left open, and what was seen
The registration computes the static channels (names, fingerprints, structure) on the **whole chocolate-doom repository** and filters to the 230 in-scope reference functions, "a best hit outside the pool is coded as an out-of-scope hit, not silent". It does not say (i) whether an out-of-scope hit **contradicts** in-scope candidates, nor (ii) whether an out-of-scope id may be the chosen partner j\*(i). Map v1 followed the literal reading (out-of-scope hits count as rival best hits; out-of-scope ids may be partners). Seen, before this draft: under that reading 64% of Mocha and 56% of managed-doom functions were `split` or `confirmed-with-dissent`, driven largely by structure best hits outside the pool (63% and 78% of those ports' functions); six labelled variants (S0 registered, S1 to S5, `results/e19/MAP_V1_SENSITIVITIES.md`) moved the Mocha conflicted share between 22% and 64% and the managed-doom share between 12% and 56%. **The decision below is therefore made after seeing the map and is post hoc;** it is justified on grounds stated here that do not depend on which variant gives which number.

## B. Principle (stated before choosing)
An in-scope comparison should have **every channel judge the same candidate set**: behaviour channels (call counts, lesions) can only see the 230 in-scope reference functions, so a static channel that prefers a function the behaviour channels cannot see is not disagreeing with them about the same question. A like-for-like map restricts all channels to the 230. Information about out-of-scope hits is not discarded; it is reported separately (below).

## C. The proposed headline and what is always shown beside it
* **Headline (S5):** structure's best hit and top five are taken **within the in-scope pool** (from the stored coupling sub-matrix, the global optimal transport unchanged); an emitted name or fingerprint partner outside the pool is **ignored** for the agree and contradict rules (it is neither). Partners j\*(i) are in-scope ids only. All other registered rules (bars, matched strata, family aggregation, states, ordering) are unchanged.
* **Always shown beside it:** the registered view (S0) and S1 (out-of-scope structure hit silent) in every table, labelled; the out-of-scope information as its own columns: per function, the static channels' out-of-scope best hit and its score, and the **share of in-scope functions whose static best hit lies outside the pool** per port (gore 30%, Mocha 63%, managed-doom 78%, prboom-plus 36% for structure), reported as a finding about the screened files' coverage, not discarded.
* **Amendment 1 and 2 consequences:** strengths (Amendment 1), the null bands, M4 to M10 are computed on the headline view and, where cheap, also on S0; the rank-matched nulls for structure are re-derived on the in-scope pool (the existing 10 rewired draws restricted to the 230 columns); the names-free configuration likewise.

## D. Pre-declared readings (descriptive)
No result of the headline is a pass or fail. If the headline leaves most Mocha and managed-doom functions in `split` or `confirmed-with-dissent` while gore and prboom-plus are coherent, that is read as "structure disagrees with the other evidence on the translated ports", not as a defect of the choice (this pattern was seen in S4 and S5 before drafting; it is disclosed, not predicted).

## E. Limits
Post hoc decision; the sensitivities show the headline shifts the conflicted share by up to about 40 points on translated ports; restricting to 230 functions makes structure's task easier than in E12 (fewer decoys); the in-scope pool is the screened files only, so the map says nothing about the rest of each port.

## F. Reconciliation
(pending: two independent reviews, then a dated section here)
