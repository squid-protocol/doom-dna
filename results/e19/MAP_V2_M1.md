# E19 M1: the agreement curve and its independence null (2026-11-28)

Code frozen at 817d451 (a four-draw smoke test on gore S5 was read before freezing). Registered ordering: strongest agreeing single-channel percentile at j*(i); sliding window of 10% of the list; 200 null draws that permute each channel's reference labels independently within size x reach strata (seed 197), band = 2.5th to 97.5th percentile. **Breakdown** = the last window in which the observed corroboration rate (a second independent family also agrees on j*) is above the null band, as a share of the list: 'to 58%' means corroboration is above chance down to 58% of the confidence-ordered list and within chance after. Neighbourhood consistency (M4b), the second half of the registered breakdown rule, is **not** yet computed. Range rule: a sentence is stated only if it holds in all five views.

## Full evidence: where corroboration stays above the null (share of the list)

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | above throughout | above throughout | above throughout | above throughout | above throughout |
| prboom-plus | to 91% | to 92% | to 90% | to 77% | to 77% |
| mochadoom | to 82% | to 82% | to 81% | to 79% | to 79% |
| managed-doom | to 58% | to 58% | to 54% | to 70% | to 66% |

**Overall corroboration rate** (share of functions with a second independent family agreeing on j*) against the null mean, by view:

| port | S0 | S1 | S3 | S5 | S6 | null mean (S0) |
|---|---|---|---|---|---|---|
| gore | 72% | 72% | 72% | 83% | 65% | 4% |
| prboom-plus | 52% | 51% | 51% | 55% | 48% | 2% |
| mochadoom | 39% | 39% | 39% | 41% | 39% | 1% |
| managed-doom | 29% | 29% | 29% | 35% | 31% | 1% |

**Overall contradiction share** (j* has at least one contradicting family), by view:

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 22% | 8% | 8% | 10% | 30% |
| prboom-plus | 33% | 16% | 16% | 22% | 32% |
| mochadoom | 64% | 23% | 23% | 58% | 60% |
| managed-doom | 56% | 14% | 15% | 44% | 47% |

## Behaviour-blind (names, fingerprints, structure): where corroboration stays above the null (share of the list)

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | above throughout | above throughout | above throughout | above throughout | above throughout |
| prboom-plus | to 78% | to 80% | to 77% | to 77% | to 77% |
| mochadoom | to 61% | to 61% | to 60% | to 73% | to 60% |
| managed-doom | to 42% | to 43% | to 41% | to 42% | to 42% |

**Overall corroboration rate** (share of functions with a second independent family agreeing on j*) against the null mean, by view:

| port | S0 | S1 | S3 | S5 | S6 | null mean (S0) |
|---|---|---|---|---|---|---|
| gore | 56% | 56% | 56% | 73% | 56% | 3% |
| prboom-plus | 35% | 34% | 34% | 40% | 34% | 2% |
| mochadoom | 12% | 12% | 12% | 18% | 16% | 1% |
| managed-doom | 10% | 10% | 10% | 19% | 16% | 1% |

**Overall contradiction share** (j* has at least one contradicting family), by view:

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 17% | 1% | 1% | 4% | 27% |
| prboom-plus | 20% | 6% | 6% | 8% | 22% |
| mochadoom | 43% | 13% | 13% | 36% | 38% |
| managed-doom | 19% | 1% | 1% | 5% | 10% |

## Reading under the range rule (the map cannot say which family is right; agreement is suggestive)
**Holds in all five views:**
* **Corroboration is far above chance on every port, in every view and both evidence configurations.** The share of functions where a second independent family agrees on j* is 10% to 83% against a null of 1% to 4%.
* **Gore's corroboration stays above the null across the entire confidence-ordered list** in all ten (view x configuration) cells: no breakdown inside the list.
* **Full evidence, the order of the overall corroboration rate is gore > prboom-plus > Mocha > managed-doom in every view** (for example S0: 72%, 52%, 39%, 29%; S6: 65%, 48%, 39%, 31%).
* **Full evidence, the order of the contradiction share has gore lowest and Mocha highest in every view** (gore 8% to 30%, Mocha 23% to 64%).
* **managed-doom's corroboration falls to chance earliest of the four ports in every view**, in both configurations (full evidence: to 54% to 70% of the list; behaviour-blind: to 41% to 43%).

**Does not hold across the views, so the range is the finding:**
* Where corroboration falls to chance: prboom-plus to 77% to 92% of the list, Mocha to 79% to 82%, managed-doom to 54% to 70% (full evidence). **prboom-plus and Mocha cannot be ordered**: prboom-plus is later under S0 to S3 (90% to 92% against 81% to 82%) but not under S5 and S6 (77% against 79%).
* Behaviour-blind (no call counts or lesions), **Mocha and managed-doom cannot be ordered** on overall corroboration (12% against 10% under S0, 18% against 19% under S5, 16% against 16% under S6), and gore's contradiction share is not the lowest in every view (S6: gore 27%, managed-doom 10%).
* How many functions are corroborated depends on how out-of-scope structure hits are treated (for example Mocha 39% to 41%; managed-doom 29% to 35% overall under full evidence; behaviour-blind managed-doom 10% to 19%).

**Correction to an earlier interim reading.** The partial results I gave after 11 of 40 runs (prboom-plus breakdown about 91%, Mocha 81% to 82%, managed-doom 54% to 58%) came from S0 to S3 only and implied an order prboom-plus > Mocha > managed-doom; the S5 and S6 runs do not support the first inequality.

**Caveats.** Neighbourhood consistency (the second half of the registered breakdown rule) is not computed, so the breakdown point rests on corroboration alone; the independence null permutes each channel's reference labels within size x reach strata, so it breaks identity-driven agreement but keeps size and reach structure; observed corroboration is not corrected for the permissive registered agree bars on call counts and lesions (previous notes); the observed ordering by single-channel percentile is the registered one, not the graded-strength ordering of Amendment 1 (that curve has no null here).
