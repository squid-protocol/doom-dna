# Exploratory: do structure and name matches land in the same lesion family? (2026-11-28; not registered; code `measure/exploratory_family_check.py`)

Idea (owner): functions we think are the same should sit in the same lesion family, so family agreement is extra validation of name and structure matches.
Method: chocolate-doom's lesion classes (E15 k-means, 14 here) are the shared vocabulary; each port lesion is assigned to the nearest chocolate class centroid in the shared z-scored space; a function's family is its dominant class among its classified lesions (at least 8). Chance = random partner among labelled chocolate functions (2,000 shuffles). Descriptive only, one port against the reference each.

| port | labelled functions (choc / port) | name-agree pairs | same family | chance |
|---|---|---|---|---|
| Mocha (Java) | 117 / 89 | 52 | 0.96 | 0.16 |
| gore (Go) | 117 / 123 | 105 | 0.86 | 0.15 |

By E12 structure tier (pairs found by structure, whatever the names):
| port | tier | pairs | same family | names equal (n, same family) | names differ (n, same family) |
|---|---|---|---|---|---|
| Mocha | seed | 7 | 1.00 | 6, 1.00 | 1, 1.00 |
| Mocha | ext1 | 24 | 0.75 | 18, 1.00 | 6, 0.00 |
| Mocha | ext2 | 16 | 0.62 | 11, 0.91 | 5, 0.00 |
| Mocha | ext3 | 9 | 0.56 | 3, 1.00 | 6, 0.33 |
| gore | seed | 15 | 0.87 | 15, 0.87 | 0 |
| gore | ext1 | 59 | 0.86 | 56, 0.88 | 3, 0.67 |
| gore | ext2 | 16 | 0.75 | 15, 0.73 | 1, 1.00 |
| gore | ext3 | 2 | 0.50 | 0 | 2, 0.50 |
| gore | xtwin | 6 | 0.33 | 3, 0.67 | 3, 0.00 |

Structure pairs where the names differ: Mocha 18 pairs, same family 0.17 (chance 0.16); gore 9 pairs, 0.44.

Reading (descriptive): agreement with the family falls with the tier (seed highest, extension hops lower), a confidence ladder seen independently of the structure scores. Structure pairs that disagree with the names are at chance for Mocha, so they are mostly not same-role by this measure (or the families are too coarse to show it); gore's names-differ sample is 9. Limits: 14 coarse families (chance about 0.16); only functions with at least 8 classified lesions (89 and 123 labelled); most structure pairs also agree by name, so the independent test rests on a few pairs; the lesion data also feeds channel L (use as a validation layer, not a vote).
