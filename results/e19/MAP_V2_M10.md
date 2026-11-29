# E19 M10: coarse lesion-family concordance (Amendment 2), 2026-11-28

Code frozen at c3b9c1c (a crash-only run on gore checked completion only). Families: chocolate-doom's intrinsic-feature lesion classes (14 here; port lesions assigned to the nearest centroid, 4% to 7% unassigned beyond the 95th percentile distance); a function is labelled with at least 8 assigned classified lesions (chocolate-doom 117 labelled; gore 115, prboom-plus 117, managed-doom 105, Mocha 83). Pairs are the registered partners j*(i) with both ends labelled. **Forms:** all states as registered (full), L-blind (call counts kept, lesions removed from partner choice and states), behaviour-blind (names, fingerprints, structure only: the headline). **Null:** chocolate labels permuted within reference size tertile x reach tertile x source-file strata, observed partner multiset kept, 2,000 draws; Wilson 95% intervals; a row is marked inconclusive below 20 rated pairs or 8 source files. **Reference level** (not a ceiling): chocolate-doom functions' lesion split-half same-family rate 0.80 (117 functions). Descriptive; no variant of S0/S5 is a headline; Mocha and gore are exploratory-seen, managed-doom and prboom-plus the unseen replication.

## behaviour_blind: same-family rate, all rated pairs (observed with Wilson interval; matched null mean and 2.5-97.5% range)

| port | S0 | S5 |
|---|---|---|
| gore | 0.83 (0.75-0.89); null 0.61 (0.54-0.69); n=105 inconclusive | 0.83 (0.75-0.89); null 0.61 (0.54-0.69); n=105 inconclusive |
| prboom-plus | 0.89 (0.82-0.94); null 0.64 (0.57-0.71); n=101 | 0.87 (0.79-0.92); null 0.62 (0.56-0.69); n=107 |
| mochadoom | 0.88 (0.78-0.93); null 0.63 (0.54-0.71); n=72 | 0.87 (0.77-0.93); null 0.62 (0.53-0.71); n=75 |
| managed-doom | 0.85 (0.74-0.91); null 0.63 (0.55-0.71); n=65 | 0.78 (0.68-0.85); null 0.62 (0.56-0.69); n=86 |

## c_only: same-family rate, all rated pairs (observed with Wilson interval; matched null mean and 2.5-97.5% range)

| port | S0 | S5 |
|---|---|---|
| gore | 0.83 (0.75-0.89); null 0.61 (0.54-0.69); n=105 inconclusive | 0.83 (0.75-0.89); null 0.61 (0.55-0.69); n=105 inconclusive |
| prboom-plus | 0.85 (0.77-0.91); null 0.62 (0.55-0.69); n=109 | 0.87 (0.79-0.92); null 0.62 (0.56-0.69); n=107 |
| mochadoom | 0.88 (0.79-0.94); null 0.63 (0.55-0.72); n=75 | 0.88 (0.78-0.93); null 0.63 (0.54-0.70); n=74 |
| managed-doom | 0.84 (0.76-0.90); null 0.60 (0.52-0.67); n=95 | 0.80 (0.71-0.87); null 0.62 (0.55-0.69); n=86 |

## full: same-family rate, all rated pairs (observed with Wilson interval; matched null mean and 2.5-97.5% range)

| port | S0 | S5 |
|---|---|---|
| gore | 0.83 (0.75-0.89); null 0.62 (0.56-0.69); n=106 inconclusive | 0.83 (0.75-0.89); null 0.62 (0.56-0.69); n=106 inconclusive |
| prboom-plus | 0.88 (0.81-0.93); null 0.63 (0.57-0.70); n=104 | 0.87 (0.79-0.92); null 0.63 (0.57-0.70); n=107 |
| mochadoom | 0.88 (0.79-0.94); null 0.64 (0.57-0.72); n=76 | 0.88 (0.79-0.94); null 0.63 (0.55-0.71); n=75 |
| managed-doom | 0.86 (0.78-0.92); null 0.62 (0.55-0.70); n=94 | 0.84 (0.75-0.90); null 0.65 (0.58-0.72); n=92 |

## Pairs where names agree, and pairs where structure agrees but names do not (behaviour-blind form)

| port | view | names agree | structure agrees, names do not |
|---|---|---|---|
| gore | S0 | 0.84 (0.76-0.90); null 0.61 (0.55-0.69); n=100 inconclusive | 0.60 (0.23-0.88); null 0.61 (0.40-1.00); n=5 inconclusive |
| gore | S5 | 0.84 (0.76-0.90); null 0.61 (0.54-0.69); n=100 inconclusive | 0.60 (0.23-0.88); null 0.60 (0.40-0.80); n=5 inconclusive |
| prboom-plus | S0 | 0.90 (0.83-0.95); null 0.65 (0.57-0.72); n=94 | 0.67 (0.30-0.90); null 0.57 (0.50-0.67); n=6 inconclusive |
| prboom-plus | S5 | 0.91 (0.83-0.95); null 0.64 (0.58-0.72); n=95 | 0.55 (0.28-0.79); null 0.48 (0.36-0.64); n=11 inconclusive |
| mochadoom | S0 | 0.88 (0.77-0.94); null 0.61 (0.52-0.70); n=64 | 0.88 (0.53-0.98); null 0.76 (0.50-1.00); n=8 inconclusive |
| mochadoom | S5 | 0.88 (0.77-0.94); null 0.61 (0.53-0.70); n=64 | 0.82 (0.52-0.95); null 0.68 (0.45-0.91); n=11 inconclusive |
| managed-doom | S0 | 0.85 (0.74-0.92); null 0.63 (0.56-0.70); n=61 | 0.75 (0.30-0.95); null 0.60 (0.50-0.75); n=4 inconclusive |
| managed-doom | S5 | 0.83 (0.71-0.90); null 0.62 (0.54-0.70); n=63 | 0.68 (0.47-0.84); null 0.64 (0.55-0.77); n=22 |

## By E12 structure tier (behaviour-blind, S5): same-family rate (n)

| port | seed | twin | xtwin | ext1 | ext2 | ext3 | no E12 tier |
|---|---|---|---|---|---|---|---|
| gore | 0.71 (17) | - | 1.00 (3) | 0.82 (55) | 0.87 (15) | - | 0.93 (15) |
| prboom-plus | 1.00 (4) | 0.90 (20) | 1.00 (11) | 0.83 (29) | 0.88 (8) | - | 0.85 (33) |
| mochadoom | 0.71 (7) | - | - | 0.94 (18) | 0.91 (11) | 1.00 (3) | 0.83 (36) |
| managed-doom | 1.00 (6) | - | - | 1.00 (10) | 0.89 (9) | 1.00 (2) | 0.69 (59) |

## Reading under the range rule (agreement is suggestive; the map cannot say which family is right)
**Holds in every port, form and view:**
* **Pairs formed by other evidence share a lesion family more often than the matched null predicts.** Same-family 0.78 to 0.89 against a matched null mean of 0.61 to 0.65 (range up to 0.72); every port's observed rate is above the null's 97.5th percentile, in all three forms. The L-blind and behaviour-blind rates equal the all-states rate to within 0.06, so lesions are not inflating it.
* **The honest margin is 0.15 to 0.26, not the 0.5 or more of the exploratory comparison.** The exploratory look compared with a reach-matched chance of 0.16 to 0.33; once the null also matches on **source file**, chance is 0.61 to 0.65: functions in the same file tend to share a lesion family, so most of the earlier gap was file structure. The observed rate (0.78 to 0.89) is also at or above the lesion split-half reference level of 0.80 for chocolate-doom against itself.
* **Names-agree pairs carry the result** (0.83 to 0.91, n = 61 to 100 per port); pairs where structure agrees but names do not are too few for any word (n = 4 to 22; seven of the eight rows are marked inconclusive).

**Predictions scored on the unseen ports (managed-doom, prboom-plus), descriptive hit or miss, no significance claim:**
* P-a (names-agree pairs above the matched null, behaviour-blind): **hit** on both (prboom-plus 0.90 to 0.91 against 0.64 to 0.65; managed-doom 0.83 to 0.85 against 0.62 to 0.63).
* P-b (rate non-increasing seed, extension 1, 2, 3): **miss** on both, with tiny cells (prboom-plus ext1 0.83 then ext2 0.88, n = 8; managed-doom ext2 0.89 then ext3 1.00, n = 2); not a test of the ladder.
* P-c (structure pairs with names differing not above the matched null): **hit on managed-doom** (S5: 0.68, n = 22, null range 0.55 to 0.77); inconclusive on prboom-plus (n = 6 to 11).
* The exploratory Mocha result (structure pairs with names differing at chance, 0.17 on 18 pairs) is **not reproduced** under this definition (structure agrees and names do not: 0.82 to 0.88 on 8 to 11 pairs, inconclusive); the two sets are defined differently (E12-tier pairs with differing names versus pairs where structure agrees and names do not).

**Caveats.** Gore's functions all sit in one source file in the store, so the 8-file rule marks every gore row inconclusive and the file-matched null reduces to size and reach; 14 coarse classes; only about half the functions can be labelled (Mocha 83 of 258); the null permutes labels, so a port whose functions share a file with their partners' neighbours gets a high chance rate; the top-2 overlap, the sensitivities (threshold, class count, port-within standardisation), the demo split-half reference level and the model-audit stage are not in this run; the split-half uses 4 or more lesions per half and halves the counts, so 0.80 is a reference level, not a bound.
