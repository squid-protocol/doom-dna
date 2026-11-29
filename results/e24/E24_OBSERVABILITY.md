# E24 counts-only layer observability (computed from the run files before any retention is read)

| lineage | kept snapshots | B pooled cutoff / B observable | C, V, F pooled cutoff non-empty | cohort sizes N T B C V F | snapshots where each layer is observable (N T B C V F) |
|---|---|---|---|---|---|
| chocolate-doom | 7 | True / True | True, True, True | 594 605 635 406 244 295 | 7 7 7 7 7 7 |
| woof | 6 | True / False | True, True, True | 108 161 0 159 51 156 | 6 6 0 6 6 6 |
| prboom-plus | 5 | True / False | True, True, True | 89 133 0 145 35 150 | 5 5 0 5 5 5 |
| doomretro | 6 | True / False | True, True, True | 89 145 0 129 29 154 | 6 6 0 6 6 6 |
| odamex | 6 | True / False | True, True, True | 41 69 0 79 14 82 | 6 6 0 6 6 6 |
| gzdoom | 6 | True / False | False, True, True | 0 0 0 0 0 4 | 0 0 0 0 0 6 |
| srb2 | 7 | True / False | True, True, True | 10 26 0 25 1 20 | 7 7 0 7 7 7 |
| inter-doom | 7 | True / False | True, True, True | 121 146 0 170 45 165 | 7 7 0 7 7 7 |

Lineages where both layers have a non-empty cohort and >= 4 observable snapshots: P1 (T and C) 7, P2 (C and N) 7. P1 and P2 need 8.
