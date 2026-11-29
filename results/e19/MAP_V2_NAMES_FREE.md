# E19 M8 names-free: M1, M2 and M4 without names and with identifier-normalised fingerprints (2026-11-28)

Plan and definitions frozen at de736ac (`RUN_PLAN_REWIRED_NAMESFREE.md`; clarifications 2 to 6 in `COMMANDS.md`); code `measure/e19_nf_*.py`, tables formatted by `measure/e19_nf_report.py` (presentation only, written after the run). **No smoke test printed a real result.** Two configurations (full evidence; behaviour-blind), the five equally weighted views (S0 S1 S3 S5 S6), all four ports, reference `chocolate-doom`. Range rule: a sentence is stated only if it holds in all five views. Nothing was tuned after a result was seen; there is no deviation from the plan (clarification listed below).

## What was run
* **Channels.** N removed. F (F0 and F1c twins, E12's registered setting) recomputed on re-scans of identifier-normalised source for the four ports **and the reference**. G2, C and L unchanged; **G2's node descriptors read the same identifier-bearing signals as F, so G2 is not names-free** (stated before the run, not recomputed).
* **Normalisation (fixed before the run).** Alpha-renaming of identifiers to positional tokens per file (keep list of the M6 blinding), comments replaced by their newlines, strings emptied, C macro bodies renamed word by word, line numbers preserved (newline count checked for every file: no mismatch in any of the five repositories). Files normalised: gore 9, Mocha 452, managed-doom 245, prboom-plus 282, chocolate-doom 346. Function rows in languages with no parser here stay as scanned: gore 15 of 1011 (html, yaml), prboom-plus 22 of 2439 (yaml, perl, .inl, shell), chocolate-doom 75 of 2503 (extensionless python scripts, yaml, makefile, shell); Mocha and managed-doom none.
* **Audit of the normaliser.** Distinct original names still present as whole words in a normalised file: 0 names of 4 or more letters on gore; 3 on Mocha (errno, ioctl, socket, inside preprocessor text); 11 on managed-doom; 91 on prboom-plus and 16 on chocolate-doom, mostly C keywords and system names inside preprocessor conditions (else, char, errno, stat, signal, time, TRUE, FALSE). Shorter names that remain are mostly single letters (for example B, G, R on gore) that coincide with character literals. The residue is small against thousands of identifiers but not zero.
* **Gates, all passed.** (1) Replication: the unmodified channel set (N included, cached F) run through the copies of the M1 and M4 loops reproduces the stored M1, M4 and state outputs **exactly** on gore full S0, Mocha behaviour-blind S5, managed-doom full S6 and prboom-plus full S1 (all identical). (2) Pipeline control: re-scanning the **unchanged** sources and rerunning F reproduces the cached F0 and F1c lists exactly in all four ports (overlap 100%, nothing only on either side), and every original table row is recovered by (file, start line) on both sides, so the control `ctl` configuration of the plan was not needed. (3) The same alignment holds for the normalised scans: all original rows covered, 2 to 3 extra rows in the new scans (not used).
* **What normalisation did to the fingerprint channel.**

| port | rows whose lens vector changed | F0 twins (cached to names-free) | F1c twins (cached to names-free) | of the cached F0 / F1c twins still found |
|---|---|---|---|---|
| gore | 21% | 4 to 8 | 22 to 0 | 4 of 4 / 0 of 22 |
| mochadoom | 28% | 27 to 30 | 7 to 6 | 22 of 27 / 6 of 7 |
| managed-doom | 31% | 11 to 21 | 21 to 3 | 10 of 11 / 3 of 21 |
| prboom-plus | 31% | 213 to 194 | 299 to 312 | 151 of 213 / 220 of 299 |

(The reference's lens vectors changed in 33% of its rows.) The same-language ports keep most of their text twins; gore and managed-doom lose almost all F1c twins.

## Result: full evidence (names-free against the full run in brackets)
**Holds in all five views.**
* **Every port loses corroboration, confirmed share and neighbourhood consistency, and keeps them far above chance.** Overall corroboration rate (a second independent family agrees on j\*): gore 35% to 42% (65% to 83%), prboom-plus 29% to 33% (48% to 55%), Mocha 11% to 16% (39% to 41%), managed-doom 9% to 21% (29% to 35%), against a null of 0% to 1%. Confirmed share: gore 35% to 42% (63% to 77%), prboom-plus 25% to 31% (41% to 49%), Mocha 11% to 16% (19% to 32%), managed-doom 9% to 21% (16% to 30%). The conflicted share moves less and not in one direction (gore 7% to 19% against 8% to 30%; prboom-plus 20% to 35% against 14% to 33%; Mocha 11% to 45% against 22% to 64%; managed-doom 10% to 56% against 12% to 56%), because the views still disagree on out-of-scope structure hits. Between 6% and 37% of the functions get a different partner j\* (gore 19% to 35%, prboom-plus 19% to 28%, Mocha 30% to 37%, managed-doom 6% to 16%).
* **Neighbourhood consistency stays above the registered rewired-graph null in every one of the 20 cells** (Form A and Form B): Form A gore 0.41 to 0.49 (0.56 to 0.57), prboom-plus 0.31 to 0.40 (0.41 to 0.49), Mocha 0.15 to 0.23 (0.25 to 0.35), managed-doom 0.18 to 0.38 (0.25 to 0.42), against a rewired envelope maximum of 0.006 to 0.022; Form B gore 0.72 to 0.87 (0.99 to 1.00), prboom-plus 0.50 to 0.68, Mocha 0.24 to 0.35, managed-doom 0.32 to 0.67, against an envelope maximum of 0.046 to 0.123. The 'hangs together' finding therefore does not come from names alone, but gore's near-perfect Form B (0.98 to 1.00) is no longer there: names helped choose partners whose callees line up.
* **The name-free text, structure and behaviour corroboration count is smaller than before**: gore 0 of 226 (was 1), prboom-plus 21 to 22 of 311 (was 30 to 33), Mocha 0 of 244 (0), managed-doom 0 of 316 (0).
* **Gore no longer stays above the null for the whole list**: its corroboration falls to chance at 84% to 90% of the confidence-ordered list (was above throughout in all five views); managed-doom 49% to 80% (was 54% to 70%), Mocha 74% to 84% (79% to 82%), prboom-plus 83% to 100% (77% to 92%). Combined with consistency (label-shuffle null) the breakdown is gore 96% to throughout, prboom-plus 89% to 100%, Mocha 77% to 85%, managed-doom 55% to 100%.
* **The top of the port order survives; the bottom does not.** gore above prboom-plus above Mocha holds in all five views on the overall corroboration rate (gore 35% to 42%, prboom-plus 29% to 33%, Mocha 11% to 16%) and prboom-plus above Mocha holds in all five views on the combined breakdown as well (89% to 100% against 77% to 85%). Mocha above managed-doom holds under S0, S1 and S3 (corroboration 11% against 9%) and **reverses under S5 and S6** (15% against 20%, 16% against 21%; combined breakdown 85% against 97% and 84% against 100%). On the M1 breakdown alone Mocha stays above managed-doom in all five views (74% to 84% against 49% to 80%), but gore against prboom-plus no longer orders (86% against 86% under S0, prboom-plus 100% against gore 90% and 84% under S5 and S6). **The registered four-port order gore > prboom-plus > Mocha > managed-doom does not hold in all five views on any of the three pre-declared quantities** (corroboration rate fails under S5 and S6; combined breakdown under S1, S5, S6; mean Form A, on which managed-doom is above Mocha in every view of the full run too, never held). Mean Form A was not what the earlier order was read from.

## Result: behaviour-blind (names, fingerprints, structure) without names
Without names the only text evidence is the fingerprint twins (gore 8, Mocha 36, managed-doom 24, prboom-plus 506 emitted), so almost nothing is corroborated by a second family: overall corroboration is 0% on gore, Mocha and managed-doom and 8% to 9% on prboom-plus (was 56% to 73%, 12% to 18%, 10% to 19%, 34% to 40%), and M1 reports 'never above the null' for the first three ports in every view (prboom-plus 23% to 31% of the list). Most functions end 'suggested' or 'unsupported' (unsupported up to 30% on gore, 63% on Mocha, 78% on managed-doom under S1 and S3). The port order cannot be tested in this configuration. Neighbourhood consistency is still above the rewired envelope in all 20 cells (Form A gore 0.41 to 0.49, prboom-plus 0.25 to 0.32, Mocha 0.10 to 0.12, managed-doom 0.12 to 0.14 against an envelope maximum of 0.008 to 0.016).

## Decomposition: is it the names or the normalised fingerprints?
Removing N alone (F as cached, mode `nonly`, tables in the appendix) gives almost the same full-evidence numbers as removing N and normalising F: corroboration gore 36% to 43%, prboom-plus 32% to 36%, Mocha 11% to 16%, managed-doom 9% to 21%. **In the full evidence the loss comes from losing the names**, not from normalising the fingerprints. The normalised fingerprints matter for one thing: the name-free text, structure and behaviour count (unchanged by dropping N, 1 and 30 to 33 for gore and prboom-plus; with normalised F, 0 and 21 to 22), i.e. part of the earlier name-free corroboration was fingerprints reading identifier-bearing text.

## What this changes about E19_REPORT
The report said that the picture is coherent, that corroboration is far above chance everywhere (10% to 83% against 1% to 4%), that gore is coherent through the whole list and that the port order gore > prboom-plus > Mocha > managed-doom holds "in the same order under every view we tried". Without names and with identifier-normalised fingerprints the first claim stands in a weaker form (full evidence 9% to 42% corroborated against 0% to 1%, consistency still above the rewired null in every cell), but three statements must be softened: gore's corroboration is no longer above chance for the whole list (it ends at 84% to 90%); the port order holds for gore above prboom-plus above Mocha on corroboration in all views but not for Mocha above managed-doom (it reverses under S5 and S6), so the order is "top two clear, bottom two not separable without names"; and the shares are roughly halved (confirmed 9% to 42% instead of 16% to 77%). The earlier name-free counts (gore 1 of 226, prboom-plus 30 to 33 of 311) fall to 0 and 21 to 22 once fingerprints cannot read identifiers. Behaviour-blind and without names, almost nothing is corroborated, so names carry most of the text-and-structure agreement. Limit that remains: G2's descriptors share the identifier-bearing signals and were not recomputed, and a handful of preprocessor-text names survive the normaliser.

## Tables


## Full evidence

**States (shares of in-scope functions): confirmed / conflicted (split + with dissent) / unsupported / unobservable, names-free run (full run in brackets)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 35% / 19% / 0% / 0% (64% / 22% / 0% / 0%) | 35% / 7% / 12% / 0% (69% / 8% / 0% / 0%) | 35% / 7% / 12% / 0% (69% / 8% / 0% / 0%) | 41% / 13% / 0% / 0% (77% / 10% / 0% / 0%) | 42% / 12% / 2% / 0% (63% / 30% / 0% / 0%) |
| prboom-plus | 25% / 35% / 0% / 0% (41% / 33% / 0% / 0%) | 25% / 20% / 15% / 0% (47% / 14% / 12% / 0%) | 25% / 20% / 17% / 0% (47% / 14% / 13% / 0%) | 30% / 26% / 0% / 0% (49% / 22% / 0% / 0%) | 31% / 28% / 0% / 0% (45% / 32% / 0% / 0%) |
| mochadoom | 11% / 45% / 0% / 0% (19% / 64% / 0% / 0%) | 11% / 11% / 25% / 0% (32% / 22% / 12% / 0%) | 11% / 11% / 25% / 0% (32% / 22% / 12% / 0%) | 15% / 43% / 1% / 0% (25% / 57% / 0% / 0%) | 16% / 43% / 1% / 0% (26% / 60% / 0% / 0%) |
| managed-doom | 9% / 56% / 0% / 0% (16% / 56% / 0% / 0%) | 9% / 10% / 23% / 0% (27% / 12% / 20% / 0%) | 9% / 10% / 23% / 0% (27% / 12% / 21% / 0%) | 20% / 49% / 0% / 0% (30% / 44% / 0% / 0%) | 21% / 49% / 1% / 0% (28% / 47% / 1% / 0%) |

**Share of functions whose partner j\* changed against the full run (names present)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 28% | 27% | 27% | 19% | 35% |
| prboom-plus | 22% | 23% | 19% | 21% | 28% |
| mochadoom | 32% | 32% | 30% | 34% | 37% |
| managed-doom | 10% | 10% | 6% | 13% | 16% |

**M1: where corroboration stays above the permutation null (share of the list), overall corroboration rate vs null mean; names-free (full run in brackets)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 86%; 35% vs 1% (throughout; 72%) | 87%; 35% vs 1% (throughout; 72%) | 87%; 35% vs 1% (throughout; 72%) | 90%; 41% vs 1% (throughout; 83%) | 84%; 42% vs 1% (throughout; 65%) |
| prboom-plus | 86%; 30% vs 1% (91%; 52%) | 87%; 29% vs 1% (92%; 51%) | 83%; 29% vs 1% (90%; 51%) | 100%; 33% vs 1% (77%; 55%) | 100%; 33% vs 1% (77%; 48%) |
| mochadoom | 74%; 11% vs 0% (82%; 39%) | 75%; 11% vs 0% (82%; 39%) | 75%; 11% vs 0% (81%; 39%) | 84%; 15% vs 0% (79%; 41%) | 82%; 16% vs 0% (79%; 39%) |
| managed-doom | 51%; 9% vs 0% (58%; 29%) | 51%; 9% vs 0% (58%; 29%) | 49%; 9% vs 0% (54%; 29%) | 80%; 20% vs 1% (70%; 35%) | 80%; 21% vs 1% (66%; 31%) |

**M4: Form A / Form B mean consistency, names-free (full run in brackets); rewired envelope maximum (Form A, Form B); exceeds it?**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.49 / 0.87 (0.57 / 1.00); 0.013, 0.091; yes | 0.47 / 0.83 (0.56 / 0.99); 0.013, 0.083; yes | 0.47 / 0.83 (0.56 / 0.99); 0.013, 0.083; yes | 0.49 / 0.87 (0.56 / 0.99); 0.011, 0.075; yes | 0.41 / 0.72 (0.57 / 0.99); 0.014, 0.083; yes |
| prboom-plus | 0.40 / 0.68 (0.49 / 0.85); 0.015, 0.080; yes | 0.38 / 0.64 (0.47 / 0.80); 0.013, 0.086; yes | 0.38 / 0.63 (0.47 / 0.79); 0.013, 0.085; yes | 0.34 / 0.55 (0.43 / 0.71); 0.011, 0.083; yes | 0.31 / 0.50 (0.41 / 0.67); 0.015, 0.092; yes |
| mochadoom | 0.23 / 0.35 (0.35 / 0.53); 0.022, 0.099; yes | 0.19 / 0.35 (0.25 / 0.51); 0.013, 0.075; yes | 0.19 / 0.35 (0.25 / 0.48); 0.013, 0.075; yes | 0.15 / 0.25 (0.25 / 0.39); 0.015, 0.104; yes | 0.15 / 0.24 (0.25 / 0.39); 0.012, 0.123; yes |
| managed-doom | 0.38 / 0.67 (0.42 / 0.73); 0.013, 0.109; yes | 0.35 / 0.67 (0.41 / 0.76); 0.010, 0.093; yes | 0.35 / 0.65 (0.41 / 0.73); 0.010, 0.092; yes | 0.21 / 0.35 (0.27 / 0.50); 0.006, 0.046; yes | 0.18 / 0.32 (0.25 / 0.49); 0.006, 0.048; yes |

**Combined breakdown (corroboration or consistency above its null): label-shuffle null / rewired envelope, names-free (full run's label-shuffle value in brackets)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 100% / 94% (throughout) | 96% / 95% (throughout) | 96% / 95% (throughout) | throughout / throughout (throughout) | throughout / throughout (throughout) |
| prboom-plus | 91% / 91% (94%) | 92% / 92% (95%) | 89% / 89% (94%) | 100% / throughout (100%) | 100% / 100% (100%) |
| mochadoom | 77% / 74% (84%) | 77% / 75% (83%) | 77% / 75% (81%) | 85% / 91% (80%) | 84% / 84% (79%) |
| managed-doom | 55% / 55% (58%) | 77% / 77% (72%) | 76% / 76% (70%) | 97% / 100% (70%) | 100% / 100% (66%) |

**Does gore > prboom-plus > Mocha > managed-doom hold (strict), per view, on three quantities; names-free [full run]**

| quantity | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| overall corroboration rate | holds [holds] | holds [holds] | holds [holds] | gore > prboom-plus > managed-doom > mochadoom [holds] | gore > prboom-plus > managed-doom > mochadoom [holds] |
| combined breakdown share (label shuffle) | holds [holds] | gore > prboom-plus > mochadoom > managed-doom [holds] | holds [holds] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > mochadoom > managed-doom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > mochadoom > managed-doom] |
| mean Form A | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [holds] |

holds in all five views: overall corroboration rate: no; combined breakdown share (label shuffle): no; mean Form A: no

**Strictest-confirmed: functions where the partner has fingerprints (not names), structure and behaviour all agreeing; names-free run (previous, MAP_V2_M5 full run)**

| port | functions | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|---|
| gore | 226 | 0 (1) | 0 (1) | 0 (1) | 0 (1) | 0 (1) |
| prboom-plus | 311 | 21 (30) | 21 (30) | 21 (30) | 22 (32) | 22 (33) |
| mochadoom | 244 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| managed-doom | 316 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |

## Behaviour-blind

**States (shares of in-scope functions): confirmed / conflicted (split + with dissent) / unsupported / unobservable, names-free run (full run in brackets)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0% / 0% / 0% / 0% (56% / 17% / 0% / 0%) | 0% / 0% / 30% / 0% (56% / 1% / 0% / 0%) | 0% / 0% / 30% / 0% (56% / 1% / 0% / 0%) | 0% / 0% / 0% / 0% (73% / 4% / 0% / 0%) | 0% / 0% / 4% / 0% (56% / 27% / 0% / 0%) |
| prboom-plus | 9% / 11% / 0% / 0% (35% / 20% / 0% / 0%) | 8% / 6% / 29% / 0% (34% / 6% / 19% / 0%) | 8% / 6% / 33% / 0% (34% / 6% / 21% / 0%) | 9% / 4% / 2% / 0% (40% / 8% / 1% / 0%) | 8% / 5% / 2% / 0% (34% / 22% / 2% / 0%) |
| mochadoom | 0% / 0% / 0% / 0% (12% / 43% / 0% / 0%) | 0% / 0% / 63% / 0% (12% / 13% / 27% / 0%) | 0% / 0% / 63% / 0% (12% / 13% / 29% / 0%) | 0% / 0% / 3% / 0% (18% / 36% / 1% / 0%) | 0% / 0% / 3% / 0% (16% / 38% / 1% / 0%) |
| managed-doom | 0% / 3% / 0% / 0% (10% / 19% / 0% / 0%) | 0% / 1% / 77% / 0% (10% / 1% / 55% / 0%) | 0% / 1% / 78% / 0% (10% / 1% / 58% / 0%) | 0% / 0% / 3% / 0% (19% / 5% / 2% / 0%) | 0% / 0% / 4% / 0% (16% / 10% / 3% / 0%) |

**Share of functions whose partner j\* changed against the full run (names present)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 39% | 39% | 39% | 23% | 39% |
| prboom-plus | 34% | 35% | 31% | 27% | 32% |
| mochadoom | 53% | 53% | 51% | 45% | 47% |
| managed-doom | 27% | 28% | 23% | 15% | 18% |

**M1: where corroboration stays above the permutation null (share of the list), overall corroboration rate vs null mean; names-free (full run in brackets)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | never; 0% vs 0% (throughout; 56%) | never; 0% vs 0% (throughout; 56%) | never; 0% vs 0% (throughout; 56%) | never; 0% vs 0% (throughout; 73%) | never; 0% vs 0% (throughout; 56%) |
| prboom-plus | 31%; 9% vs 1% (78%; 35%) | 31%; 8% vs 0% (80%; 34%) | 23%; 8% vs 0% (77%; 34%) | 23%; 9% vs 0% (77%; 40%) | 23%; 8% vs 0% (77%; 34%) |
| mochadoom | never; 0% vs 0% (61%; 12%) | never; 0% vs 0% (61%; 12%) | never; 0% vs 0% (60%; 12%) | never; 0% vs 0% (73%; 18%) | never; 0% vs 0% (60%; 16%) |
| managed-doom | never; 0% vs 0% (42%; 10%) | never; 0% vs 0% (43%; 10%) | never; 0% vs 0% (41%; 10%) | never; 0% vs 0% (42%; 19%) | never; 0% vs 0% (42%; 16%) |

**M4: Form A / Form B mean consistency, names-free (full run in brackets); rewired envelope maximum (Form A, Form B); exceeds it?**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.45 / 0.89 (0.58 / 1.00); 0.015, 0.105; yes | 0.45 / 0.89 (0.58 / 0.99); 0.015, 0.105; yes | 0.45 / 0.89 (0.58 / 0.99); 0.015, 0.105; yes | 0.49 / 0.83 (0.57 / 0.99); 0.012, 0.073; yes | 0.41 / 0.70 (0.58 / 0.98); 0.016, 0.082; yes |
| prboom-plus | 0.32 / 0.68 (0.47 / 0.83); 0.014, 0.098; yes | 0.31 / 0.67 (0.47 / 0.82); 0.013, 0.098; yes | 0.31 / 0.66 (0.47 / 0.82); 0.013, 0.098; yes | 0.27 / 0.45 (0.39 / 0.67); 0.009, 0.074; yes | 0.25 / 0.41 (0.36 / 0.62); 0.012, 0.074; yes |
| mochadoom | 0.12 / 0.43 (0.29 / 0.87); 0.012, 0.167; yes | 0.12 / 0.43 (0.23 / 0.90); 0.012, 0.167; yes | 0.12 / 0.43 (0.23 / 0.90); 0.012, 0.167; yes | 0.10 / 0.18 (0.21 / 0.36); 0.008, 0.069; yes | 0.10 / 0.17 (0.21 / 0.36); 0.012, 0.103; yes |
| managed-doom | 0.13 / 0.70 (0.34 / 0.82); 0.010, 0.192; yes | 0.13 / 0.70 (0.36 / 0.86); 0.010, 0.192; yes | 0.14 / 0.70 (0.36 / 0.86); 0.010, 0.192; yes | 0.13 / 0.22 (0.20 / 0.37); 0.013, 0.061; yes | 0.12 / 0.20 (0.18 / 0.35); 0.009, 0.066; yes |

**Combined breakdown (corroboration or consistency above its null): label-shuffle null / rewired envelope, names-free (full run's label-shuffle value in brackets)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 100% / 79% (throughout) | 80% / 79% (throughout) | 80% / 79% (throughout) | throughout / throughout (throughout) | throughout / throughout (throughout) |
| prboom-plus | 80% / 80% (90%) | 80% / 80% (91%) | 76% / 76% (89%) | 92% / 98% (94%) | 87% / 100% (92%) |
| mochadoom | 44% / 42% (79%) | 44% / 42% (79%) | 44% / 42% (77%) | 64% / 89% (78%) | 75% / 84% (77%) |
| managed-doom | 32% / 32% (50%) | 32% / 32% (52%) | 31% / 31% (48%) | 93% / 93% (71%) | 100% / 100% (58%) |

**Does gore > prboom-plus > Mocha > managed-doom hold (strict), per view, on three quantities; names-free [full run]**

| quantity | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| overall corroboration rate | prboom-plus > gore > mochadoom > managed-doom [holds] | prboom-plus > gore > mochadoom > managed-doom [holds] | prboom-plus > gore > mochadoom > managed-doom [holds] | prboom-plus > gore > mochadoom > managed-doom [gore > prboom-plus > managed-doom > mochadoom] | prboom-plus > gore > mochadoom > managed-doom [holds] |
| combined breakdown share (label shuffle) | holds [holds] | gore > prboom-plus > mochadoom > managed-doom [holds] | holds [holds] | gore > managed-doom > prboom-plus > mochadoom [holds] | gore > managed-doom > prboom-plus > mochadoom [holds] |
| mean Form A | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [holds] | gore > prboom-plus > managed-doom > mochadoom [holds] |

holds in all five views: overall corroboration rate: no; combined breakdown share (label shuffle): no; mean Form A: no


## Appendix: removing N alone (F as cached; mode `nonly`), full evidence
**M1: where corroboration stays above the permutation null (share of the list), overall corroboration rate vs null mean; names-free (full run in brackets)**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 86%; 36% vs 1% (throughout; 72%) | 87%; 36% vs 1% (throughout; 72%) | 87%; 36% vs 1% (throughout; 72%) | 90%; 42% vs 1% (throughout; 83%) | 84%; 43% vs 1% (throughout; 65%) |
| prboom-plus | 86%; 32% vs 1% (91%; 52%) | 86%; 32% vs 1% (92%; 51%) | 84%; 32% vs 1% (90%; 51%) | 100%; 36% vs 1% (77%; 55%) | 100%; 35% vs 1% (77%; 48%) |
| mochadoom | 74%; 11% vs 0% (82%; 39%) | 75%; 11% vs 0% (82%; 39%) | 75%; 11% vs 0% (81%; 39%) | 84%; 15% vs 0% (79%; 41%) | 82%; 16% vs 0% (79%; 39%) |
| managed-doom | 51%; 9% vs 0% (58%; 29%) | 51%; 9% vs 0% (58%; 29%) | 49%; 9% vs 0% (54%; 29%) | 80%; 20% vs 1% (70%; 35%) | 80%; 21% vs 1% (66%; 31%) |

**Does gore > prboom-plus > Mocha > managed-doom hold (strict), per view, on three quantities; names-free [full run]**

| quantity | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| overall corroboration rate | holds [holds] | holds [holds] | holds [holds] | gore > prboom-plus > managed-doom > mochadoom [holds] | gore > prboom-plus > managed-doom > mochadoom [holds] |
| combined breakdown share (label shuffle) | holds [holds] | gore > prboom-plus > mochadoom > managed-doom [holds] | holds [holds] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > mochadoom > managed-doom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > mochadoom > managed-doom] |
| mean Form A | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [gore > prboom-plus > managed-doom > mochadoom] | gore > prboom-plus > managed-doom > mochadoom [holds] |

holds in all five views: overall corroboration rate: no; combined breakdown share (label shuffle): no; mean Form A: no

**Strictest-confirmed: functions where the partner has fingerprints (not names), structure and behaviour all agreeing; names-free run (previous, MAP_V2_M5 full run)**

| port | functions | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|---|
| gore | 226 | 1 (1) | 1 (1) | 1 (1) | 1 (1) | 1 (1) |
| prboom-plus | 311 | 30 (30) | 30 (30) | 30 (30) | 32 (32) | 33 (33) |
| mochadoom | 244 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| managed-doom | 316 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |



**Caveats.** Ranges come from five views of two test ports and two faithful ports, four points that are not ranked statistically; the label-shuffle and rewired nulls are as in `MAP_V2_M1.md` and `MAP_V2_REWIRED.md`; names help choose partners, so removing N changes j\* for 6% to 53% of functions and the cells are not paired comparisons of the same pairs; the normaliser leaves a small residue (audit above); function rows in untransformed languages (gore 15, prboom-plus 22, chocolate-doom 75) keep their original vectors. Per-cell outputs are in `map_v2_names_free/` (nf and nonly, m1, m2, m4, rewired); the re-scans, audits and F lists (large, third-party-derived) stay in `doom-e7-work/e19-namesfree/`.
