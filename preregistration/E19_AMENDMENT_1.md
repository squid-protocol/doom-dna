# E19 Amendment 1 (DRAFT, 2026-11-28): a graded evidence view, so strength above the baseline counts and not only whether a family cleared it

**Status: DRAFT; two independent reviews and a dated reconciliation before it takes effect. Nothing has been built or run.** Amends `E19_TWIN_ASSEMBLY.md` (registered at d4fa7ba). Where this file and the registration differ, the registration stands until the reconciliation below is committed.

## Why (the owner's question, 2026-11-28, verbatim)
"Does it take into account how confident a measure is above some internal baseline? So three confident ones over rule 5 weak conflicting ones?"

The registered design clears each channel against a baseline (agrees: beyond the 5th percentile of size- and reach-matched random pairs; contradicts: beyond the same cutoff or worse than the random median), then **counts families**. After the bar is cleared, strength is used only for tie-breaking the partner and for the ease reading. Consequences: a pair with two families barely over the bar is "confirmed" while one with a single family far above the bar is only "suggested"; and the states cannot say that a few very strong agreements outweigh several faint disagreements, because faint disagreements below the bar are silent and cannot add up.

## Change: a second, parallel view (the registered view is unchanged)
**Per-channel strength.** For each channel and candidate (i, j), the strength s is the **negative log10 of the null tail probability** of the observed score: the share of the same 20,000 size- and reach-matched random cross-port pairs (the registered null draw, seed 190) whose score is at least as good. Capped at 4 (the null's resolution is 5e-5). Below the 5th percentile cutoff s is reported but a channel is "not agreeing" in the registered view. For the discrete channels the null tail is: **N** the share of random pairs whose prefix-stripped names are equal (about one in the pool size) when the name is unique; **F** the registered false discovery rate of the twin (FDR 0.01 gives s = 2); a non-twin gets s = 0.

**Family strength.** The **maximum** of its channels' strengths (channels in a family are one vote and never summed; this keeps the within-family double counting out). Strength against: for a channel that contradicts by a stronger rival j', d is the negative log10 null tail of the **rival's** score margin over j; for a direct-dissimilarity contradiction d is the negative log10 of the share of random pairs at least as dissimilar as (i, j), floored at 0.3 (the median). Family dissent strength is the maximum over its channels.

**Net evidence.** E(i, j) = (sum over agreeing families of family strength) minus (sum over contradicting families of family dissent strength). Because there are three families, E ranges from -8 to 12. A function's **graded partner** j_E(i) is the candidate with the highest E (ties: higher mean percentile).

**Reported (all descriptive, beside the registered view, per port and scope):**
1. **Graded tiers from the null, not from thresholds.** The null distribution of each function's best E under the registered 200 label-permutation draws (selection re-run each time) gives a per-port band; a function is **above chance net** when its best E exceeds the null's 95th percentile of best E, **inside the band** when within it, **net negative** when E < 0. The shares are reported next to the registered states.
2. **The cross-table of the registered state (a x c) against the graded tier.** The two disagreement cells are the point: **thin-confirmed** (a >= 2 but inside the band: agreement that barely cleared the bar) and **strong-single** (a = 1 but above chance net: one very strong family, nothing corroborating). Their counts per port are results. Also reported: functions where a pile of weak contradictions would have outweighed agreement under an additive reading but did not clear the bar (their total d), so the answer to "three strong over five weak" is a number and not a rule.
3. **Partner agreement between views:** the share of port functions whose graded partner j_E(i) differs from the registered partner j\*(i), by state. A large share is a finding (the evidence ordering is unstable to how strength is weighed).
4. **M1 alternative ordering:** the agreement curve of the registered file re-drawn with functions ordered by their best E instead of their strongest single-channel percentile, with the same null re-run, rolling window and breakdown-point rule, shown beside the registered curve. Both curves stay in the report; neither is "the" curve.
5. **Dependence discount (sensitivity):** because summing strengths treats families as independent, E is also computed with the family sum replaced by the **maximum** family strength and by a sum discounted by the M5 association of each pair of families (strength of the weaker family multiplied by one minus its phi with the stronger); the three versions (sum, max, discounted) are reported, and the graded tiers are given for each.

## What does not change
No fitting, no truth, no accuracy claim: E is a **descriptive evidence score, not a probability and not an accuracy**; it is never used to say a pair is a twin. The registered ordering, partner choice, states, M1 to M9 and nulls stand. Nothing in the amendment is used for partner selection in the registered view.

## Limits
Summed strengths are meaningful only to the degree the families are independent (M5 measures that, per port, with and without names). The null tail is bounded by 20,000 draws, so very strong evidence saturates at 4. Strength of dissent has a floor, so weak contradiction cannot grow without limit by multiplicity (at most two families can dissent).

## Reconciliation
(pending: two independent reviews, then a dated section here)
