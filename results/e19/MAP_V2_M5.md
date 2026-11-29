# E19 M5: are the evidence families independent? (2026-11-28)

Code frozen at 51cfd90 (statistic checked on synthetic data only; no real data read before freezing). Frame = every in-scope port function's candidate pairs (union of each channel's top five and emitted partners); association of the agree indicators, within strata of 5 size quintiles x 5 reach quintiles (reach at least 5 demos) plus an unreached stratum, plus a degree tertile for structure pairs; strata under 10 pairs dropped; the sample-size-weighted mean within-stratum **phi** is shown with the Cochran-Mantel-Haenszel **odds ratio** in brackets (1 = no association; phi 0 = none). Full evidence, five views.

**What association can and cannot show.** If two channels both detect the same real twins they will agree on the same pairs and be associated even if their errors are independent; M5 cannot separate shared inputs from shared truth. It measures how much the families move together, which is what the corroboration counts of M1 implicitly assume away.

## Text and behaviour, with names: within-stratum phi (CMH odds ratio), all frame pairs

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.65 (65.18) | 0.64 (55.16) | 0.63 (45.45) | 0.65 (64.35) | 0.65 (64.34) |
| prboom-plus | 0.69 (106.70) | 0.69 (90.38) | 0.70 (105.94) | 0.71 (142.84) | 0.71 (141.33) |
| mochadoom | 0.62 (80.96) | 0.62 (51.17) | 0.64 (66.94) | 0.65 (107.12) | 0.65 (106.20) |
| managed-doom | 0.46 (64.05) | 0.48 (39.65) | 0.52 (123.19) | 0.51 (236.66) | 0.51 (230.69) |

## Text and behaviour, fingerprints only, without names: within-stratum phi (CMH odds ratio), all frame pairs

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.05 (3.62) | 0.04 (3.37) | 0.06 (3.43) | 0.07 (4.46) | 0.07 (4.45) |
| prboom-plus | 0.32 (24.08) | 0.32 (20.16) | 0.35 (29.50) | 0.35 (39.28) | 0.35 (39.01) |
| mochadoom | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| managed-doom | -0.03 (0.00) | -0.04 (0.00) | -0.02 (0.00) | -0.02 (0.00) | -0.02 (0.00) |

## Text and structure, with names: within-stratum phi (CMH odds ratio), all frame pairs

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.57 (16.07) | 0.72 (41.20) | 0.70 (28.95) | 0.74 (45.25) | 0.61 (12.99) |
| prboom-plus | 0.41 (8.35) | 0.54 (12.25) | 0.54 (11.28) | 0.49 (12.59) | 0.43 (7.91) |
| mochadoom | 0.10 (1.82) | 0.27 (3.35) | 0.25 (2.76) | 0.20 (3.38) | 0.18 (2.79) |
| managed-doom | 0.12 (3.83) | 0.33 (16.27) | 0.39 (16.65) | 0.31 (15.38) | 0.28 (8.65) |

## Text and structure, fingerprints only, without names: within-stratum phi (CMH odds ratio), all frame pairs

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.08 (4.76) | 0.11 (7.49) | 0.13 (7.05) | 0.09 (5.91) | 0.09 (5.94) |
| prboom-plus | 0.27 (6.55) | 0.37 (8.35) | 0.39 (10.80) | 0.34 (12.96) | 0.31 (9.79) |
| mochadoom | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| managed-doom | -0.03 (0.00) | -0.03 (0.00) | -0.02 (0.00) | -0.02 (0.00) | -0.02 (0.00) |

## Structure and behaviour, with names: within-stratum phi (CMH odds ratio), all frame pairs

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.42 (12.14) | 0.51 (24.78) | 0.49 (19.95) | 0.52 (19.44) | 0.55 (23.92) |
| prboom-plus | 0.36 (9.38) | 0.46 (19.12) | 0.45 (15.37) | 0.43 (13.83) | 0.46 (15.46) |
| mochadoom | 0.09 (2.26) | 0.29 (8.88) | 0.27 (7.87) | 0.15 (3.36) | 0.18 (3.90) |
| managed-doom | 0.05 (1.57) | 0.25 (8.88) | 0.24 (7.78) | 0.20 (4.17) | 0.21 (4.54) |

## Channel-level, S0 (phi within strata, all frame pairs)

| port | names~call counts | names~structure | names~fingerprints | fingerprints~structure | call counts~lesions | structure~call counts | structure~lesions |
|---|---|---|---|---|---|---|---|
| gore | 0.63 | 0.58 | 0.12 | 0.08 | 0.38 | 0.36 | 0.46 |
| prboom-plus | 0.80 | 0.41 | 0.35 | 0.27 | 0.53 | 0.42 | 0.32 |
| mochadoom | 0.62 | 0.10 | n/a | n/a | 0.55 | 0.11 | 0.16 |
| managed-doom | 0.52 | 0.13 | -0.02 | -0.03 | 0.73 | 0.07 | 0.12 |

## Strictest-confirmed: functions whose registered partner has fingerprints (not names), structure and behaviour all agreeing

| port | functions | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|---|
| gore | 226 | 1 | 1 | 1 | 1 | 1 |
| prboom-plus | 311 | 30 | 30 | 30 | 32 | 33 |
| mochadoom | 244 | 0 | 0 | 0 | 0 | 0 |
| managed-doom | 316 | 0 | 0 | 0 | 0 | 0 |

## Selected pairs only (the registered partners): do not read as independence
Among the selected pairs (i, j\*(i)) the families look *negatively* associated (text~structure phi -1.00 to 0.00 on Mocha and managed-doom, structure~behaviour -0.70 to -0.10 on prboom-plus, Mocha and managed-doom, undefined for gore where nearly every pair has a text agreement). This is **selection, not evidence of independence or disagreement**: j\* is chosen to maximise the number of agreeing families, so conditioning on it makes a family's agreement less informative about another's (a collider effect). The frame-pair tables above are the association measure; the selected-pair numbers are in `results/e19/map_v2_m5/*.json` for completeness.

## Reading under the range rule
**Holds in all five views:**
* **The families are not independent.** With names, text and behaviour are strongly associated on every port (phi 0.46 to 0.71, CMH odds ratios 39 to 237); text and structure are associated on every port (gore 0.57 to 0.74, prboom-plus 0.41 to 0.54, managed-doom 0.12 to 0.39, Mocha 0.10 to 0.27), and structure and behaviour on every port (gore 0.42 to 0.55, prboom-plus 0.36 to 0.46, Mocha 0.09 to 0.29, managed-doom 0.05 to 0.25). Names and call counts are the most tightly tied pair (phi 0.52 to 0.80, S0).
* **Take names away and the text family's association shrinks sharply on gore and vanishes on managed-doom.** Fingerprints alone against structure or behaviour: gore 0.04 to 0.13, managed-doom -0.04 to 0.00, and undefined on Mocha (fingerprints never agree there); only prboom-plus keeps a clear association (0.27 to 0.39).
* **The corroboration free of names is rare.** Functions where fingerprints, structure and behaviour all agree on the registered partner: gore 1 of 226, Mocha 0 of 244, managed-doom 0 of 316, prboom-plus 30 to 33 of 311, in every view.

**What this means for the earlier results (suggestive, not a correction of their numbers).** M1's corroboration counts count a name-plus-call-count agreement as two independent families. The two are strongly associated, and the text family is mostly names. A large share of each port's corroboration, above all gore's, therefore rests on names and call counts agreeing; the name-free fingerprint corroboration that would make the families independent exists only for prboom-plus. This does not show the agreements are wrong (names and call counts both track function identity); it limits how independent the evidence is.

**Caveats.** Association is not shared bias; strata can only absorb size, reach and (for structure) degree, not other shared causes such as the same source file; the registered rewired-graph null and the names-free (identifier-normalised) fingerprint run are not done, and the fingerprint channel is nearly silent on three of four ports.
