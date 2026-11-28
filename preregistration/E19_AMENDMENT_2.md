# E19 Amendment 2 (DRAFT, 2026-11-28): M10, role-family consistency as a validation layer

**Status: DRAFT; two independent reviews and a dated reconciliation before it takes effect. Nothing has been built or run as a test.** Amends `E19_TWIN_ASSEMBLY.md` (registered d4fa7ba) and `E19_AMENDMENT_1.md` (reconciled 5283436). Everything registered stands; this adds one measure and states exactly how it differs from the evidence families.

## A. Why (the owner's idea, 2026-11-28, verbatim)
"Based on the lesion families of functions, maybe we should use this as a sign of agreed family role and check if our structure and name matches agree with this role info when we have it, seems like it can be an extra validation, and functions we think are the same should be in the same family of lesions."

An exploratory look (`results/e19/FAMILY_CHECK_EXPLORATORY.md`, not registered, seen by the authors before this draft) suggests lesion families agree with name matches far above chance (Mocha 0.96, gore 0.86, chance about 0.16), fall off along the structure tiers (seeds highest, extension hops lower), and sit at chance for the 18 Mocha structure pairs whose names differ. Those numbers are **disclosed prior knowledge** and are not outputs of M10.

## B. The measure: a validation layer, not a fourth vote
**Family label.** The vocabulary is chocolate-doom's lesion classes (E15 k-means via `lesion_classes.classify`, seed 0). A port lesion is assigned to the nearest chocolate class centroid in the shared z-scored space (feature set and standardisation as in E17 H-B2). A function's **family** is its most frequent class among its classified lesions (killed on at least one demo and run on at least 3), **labelled only when it has at least 8 classified lesions** (E15's rule). A function without a label is **not rated** by M10 (counted, never treated as a disagreement). Ties in the dominant class are broken by the larger summed kill fraction, then the lower class id (fixed now).

**What is compared.** For each port function with a label whose primary pair j\*(i) (registered partner) has a labelled reference function: `fam(i) = fam(j*(i))` (the **same-family rate**). A soft companion: the Jensen-Shannon divergence between the two functions' class mixes, against the same null.

**It is not an evidence channel.** The agreement counts, states, strengths and ordering of the registration and Amendment 1 are unchanged and never read M10. M10 only reports how often **already-formed pairs** agree on family, per state and per channel that formed them.

**Independence from channel L.** Channel L (lesion distance D) already reads the same lesion data (and its distance includes a class-mix term), so a pair that L supports will agree on family by construction. M10 is therefore reported in two forms, always side by side: (i) **all states as registered**; (ii) **L-blind states**: the states and j\*(i) recomputed with L removed from the behaviour family (call counts C alone), so family agreement is judged on pairs formed without any lesion evidence. The L-blind form is the one that counts as a validation; the all-states form is reported to show how much L inflates it.

## C. What is reported (all descriptive, per port; no pass or fail)
1. **Coverage:** labelled functions per port and the share of each registered state that can be rated.
2. **Same-family rate by registered state** (confirmed, confirmed-with-dissent, suggested, split, opposed, unsupported), in the all-states and L-blind forms, with function-clustered bootstrap intervals (resampling by source file as registered), beside the null (item 5).
3. **By forming evidence:** the same-family rate of pairs supported by each channel alone (N only, F only, G only, C only) and by each combination present, so the structure-only and names-differ pairs (those the owner's idea most tests) are visible. The names-differ stratum is reported as its own row with its n.
4. **By structure tier** (seed, twin, cross-language twin, extension hops 1 to 3 of the cached E12 matches against chocolate-doom): the same-family rate per tier. This is the ladder seen in the exploratory look, re-run under this definition.
5. **Null.** The partner of each rated function is replaced by a random labelled chocolate-doom function drawn within the same function-size tertile (2,000 draws, seed 195); the observed rate is shown with the null's range. A second null shuffles each port function's own lesion-class assignment across port functions in the same size tertile (so the family labels are decoupled from the functions while keeping their base rates).
6. **A reference ceiling:** the same-family rate of chocolate-doom functions with themselves under a split-half of the demos (E15's split-half groups), so rates are read against how consistently a family label reproduces at all (a faithful port's rate cannot be expected to exceed it).
7. **Conflict list:** every rated pair where at least two registered families agree (text or structure, behaviour excluded) but the family labels differ, with the class mixes, as findings for M3 (a role disagreement between pair and family is evidence, not an error).
8. **Soft agreement:** the distribution of the class-mix divergence for the rated pairs against the null, by state.
9. **Sensitivity:** the dominant-class threshold (at least 8 classified lesions) varied to 5 and 12, and the number of classes (k from the chocolate-doom fit; k = 11 as in E15).

## D. Pre-declared readings (descriptive only)
* A **role-consistent** state is one whose same-family rate lies above the null's range with its interval clear of the null, in the L-blind form; the words are labels on numbers, not thresholds.
* If the L-blind rate of a state is at the null, that is the finding for that state (the pair does not show a shared role on this measure) and it is reported with the labelled n, never dropped.
* No M10 number feeds any other quantity.

## E. Disclosures and limits
Coarse labels (14 classes, chance about 0.16, one dominant class per function); only functions with enough classified lesions can be rated, so coverage is partial and biased to functions the demos reach and break; family agreement with a true twin can fail when a port reorganizes, so a disagreement is not proof of a wrong pair; family agreement is not independent of channel C (both reflect which functions the demos reach) and the dependence is reported with the L-blind form; the families come from a clustering fitted on chocolate-doom and applied to ports (a class absent in a port is simply unused); two ports are two points. The exploratory result above was seen before this draft.

## F. Reconciliation
(pending: two independent reviews, then a dated section here)
