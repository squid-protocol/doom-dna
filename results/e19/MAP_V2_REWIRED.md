# E19 M4(b) with the registered rewired-graph null (2026-11-28)

Plan and definitions frozen at de736ac (`RUN_PLAN_REWIRED_NAMESFREE.md`, clarification 1 in `COMMANDS.md`); code `measure/e19_rewired_m4.py`, tables formatted by `measure/e19_rewired_report.py`. No smoke test printed a real result. **What was run:** for every port, both configurations (full evidence; behaviour-blind) and the five equally weighted views (S0 S1 S3 S5 S6), M4(b) neighbourhood consistency on the same partner assignment, states and M1 ordering as `MAP_V2_M4.md`, against a **degree-preserving rewiring of the call graph** (E12's directed double-edge swaps, 10 swaps per edge, 10 draws, observed range reported, not a 95% interval). Three kinds of rewiring were run: P (the port's graph rewired), R (the reference `chocolate-doom` graph rewired), PR (both); the null range stated is the **envelope** (highest draw mean over the three kinds), the more conservative reading of a registration that does not say which graph. Form A has every callee in the denominator (registered); Form B only callees that have a partner. Range rule: a sentence is stated only if it holds in all five views.

**Check that the observed numbers are the old ones:** the observed Form A, Form B and number of eligible pairs reproduce `map_v2_m4/*.json` to 1e-9 in all 40 cells (printed per cell in the run log as `repro True`). The **previous null** (`MAP_V2_M4.md`) was a label shuffle: reference labels permuted within size x reach strata, applied to every partner at once, 200 draws, partner choice and ordering held fixed; its mean was 0.00 to 0.01 for Form A. The registered null is a different object (it breaks the graph, not the labels) and is shown beside it.

## Result (holds in all five views and both configurations)
* **Observed neighbourhood consistency is above the rewired-null envelope in every one of the 40 cells (4 ports x 5 views x 2 configurations), for Form A and for Form B.** Form A: observed 0.18 to 0.58 against an envelope maximum of 0.007 to 0.017 (smallest ratio 15 on Mocha, 19 on managed-doom, 35 on prboom-plus, 45 on gore). Form B: observed 0.35 to 1.00 against an envelope maximum of 0.047 to 0.135 (smallest ratio 3.5 on Mocha, 6.1 on managed-doom, 8.2 on prboom-plus, 10.2 on gore).
* **The registered null is not smaller than the old one for Form A and is larger for Form B.** Form A: rewired envelope maximum 0.007 to 0.017 against the old null mean 0.00 to 0.01 (the two agree to about 0.01). Form B: rewired envelope maximum up to 0.135 (Mocha, behaviour-blind S0) against the old null mean of 0.01 to 0.02, so the old figure understated what a graph with the same degrees can do for Form B by up to nine times; the observed Form B is still at least 3.5 times the envelope everywhere.
* **Gore's Form B stays 0.98 to 1.00 against an envelope maximum of 0.073 to 0.097**; gore's Form A 0.56 to 0.58 against 0.011 to 0.013.
* **Windows:** the share of the confidence-ordered windows (10% of the list) where Form A is above the per-window envelope maximum is 100% on gore, 97% to 100% on prboom-plus, 73% to 95% on Mocha and 57% to 97% on managed-doom.

## Where it does not hold across the views, so the range is the finding
* **The combined breakdown point (corroboration or consistency above its null) moves with the choice of null in some cells.** It is identical to the label-shuffle version in 24 of 40 cells and differs in 16. Full evidence: prboom-plus 94% to 100% (label shuffle: 94% to 100%), Mocha 79% to 85% (79% to 84%), managed-doom 58% to 72% (58% to 72%): unchanged to within four points in every cell. Behaviour-blind: **managed-doom under S5 and S6 reaches 94% and 88% of the list under the rewired null against 71% and 58% under the label shuffle**, and prboom-plus S5 and S6 reach 100% against 94% and 92%. So the order Mocha above managed-doom that the label-shuffle breakdown gave in every view **does not hold behaviour-blind under S5 and S6 with the rewired null** (managed-doom 94% and 88% against Mocha 77% and 76%); in the full-evidence configuration the order gore > prboom-plus > Mocha > managed-doom holds in all five views under the rewired null as well (prboom-plus 94% to 100%, Mocha 79% to 85%, managed-doom 58% to 72%; S5: 100%, 81%, 70%).
* The level of Form A and Form B differs a lot by view (Mocha Form B 0.36 to 0.90, managed-doom 0.35 to 0.86) exactly as in `MAP_V2_M4.md`; this note adds nothing to that part.

## What this changes about E19_REPORT
The report said the map hangs together "against a null near 0.01" and listed the rewired-graph null among the things not run. It now has been run, and the claim stands: in all 40 cells the callees' partners are callees of the partner far above what a call graph with the same in- and out-degrees gives (about 0.01 for Form A; up to 0.14 for Form B), so neighbourhood consistency is not an artefact of hubs or degrees. Two corrections to what the report said: the null near 0.01 is right for Form A but too small for Form B (up to 0.14), and the port order that the report took from the combined breakdown (gore > prboom-plus > Mocha > managed-doom "in every view") holds under the registered null only for full evidence; behaviour-blind, managed-doom's curve under S5 and S6 runs later than Mocha's. The 0.18 to 0.58 figure and gore's 0.98 to 1.00 are unchanged. Still not run: the two-hop secondary form.

## Tables

## Full evidence

**Form A (registered; all callees in the denominator): observed (previous value) vs rewired-null envelope maximum, with the previous label-shuffle null mean in brackets**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.57 (0.57) vs 0.011 (0.009) | 0.56 (0.56) vs 0.011 (0.009) | 0.56 (0.56) vs 0.011 (0.009) | 0.56 (0.56) vs 0.011 (0.009) | 0.57 (0.57) vs 0.012 (0.009) |
| prboom-plus | 0.49 (0.49) vs 0.011 (0.008) | 0.47 (0.47) vs 0.011 (0.008) | 0.47 (0.47) vs 0.011 (0.008) | 0.43 (0.43) vs 0.010 (0.008) | 0.41 (0.41) vs 0.012 (0.009) |
| mochadoom | 0.35 (0.35) vs 0.017 (0.009) | 0.25 (0.25) vs 0.008 (0.007) | 0.25 (0.25) vs 0.008 (0.007) | 0.25 (0.25) vs 0.011 (0.009) | 0.25 (0.25) vs 0.015 (0.009) |
| managed-doom | 0.42 (0.42) vs 0.014 (0.007) | 0.41 (0.41) vs 0.009 (0.007) | 0.41 (0.41) vs 0.009 (0.007) | 0.27 (0.27) vs 0.007 (0.007) | 0.25 (0.25) vs 0.007 (0.006) |

**Form B (in-scope callees that have a partner): observed vs rewired-null envelope maximum**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 1.00 vs 0.081 | 0.99 vs 0.078 | 0.99 vs 0.078 | 0.99 vs 0.073 | 0.99 vs 0.097 |
| prboom-plus | 0.85 vs 0.093 | 0.80 vs 0.095 | 0.79 vs 0.095 | 0.71 vs 0.076 | 0.67 vs 0.082 |
| mochadoom | 0.53 vs 0.116 | 0.51 vs 0.054 | 0.48 vs 0.062 | 0.39 vs 0.078 | 0.39 vs 0.113 |
| managed-doom | 0.73 vs 0.096 | 0.76 vs 0.094 | 0.73 vs 0.092 | 0.50 vs 0.047 | 0.49 vs 0.049 |

**Rewired null range of Form A by kind (min to max of the 10 draw means), over the five views**

| port | P (port graph) | R (reference graph) | PR (both) | observed Form A over the views | eligible pairs |
|---|---|---|---|---|---|
| gore | 0.003 to 0.012 | 0.000 to 0.005 | 0.000 to 0.002 | 0.56 to 0.57 | 137 to 180 |
| prboom-plus | 0.000 to 0.012 | 0.000 to 0.009 | 0.000 to 0.005 | 0.41 to 0.49 | 155 to 210 |
| mochadoom | 0.000 to 0.015 | 0.000 to 0.010 | 0.000 to 0.017 | 0.25 to 0.35 | 59 to 131 |
| managed-doom | 0.000 to 0.012 | 0.000 to 0.014 | 0.000 to 0.006 | 0.25 to 0.42 | 60 to 146 |

**Share of the M1-ordered windows where Form A is above the per-window rewired envelope maximum; combined breakdown (corroboration or consistency above null) under the rewired envelope, with the label-shuffle version of MAP_V2_M4 in brackets**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 100% windows; throughout (throughout) | 100% windows; throughout (throughout) | 100% windows; throughout (throughout) | 100% windows; throughout (throughout) | 100% windows; throughout (throughout) |
| prboom-plus | 99% windows; 94% (94%) | 99% windows; 95% (95%) | 98% windows; 94% (94%) | 100% windows; throughout (100%) | 99% windows; 100% (100%) |
| mochadoom | 87% windows; 84% (84%) | 89% windows; 85% (83%) | 88% windows; 85% (81%) | 79% windows; 81% (80%) | 77% windows; 79% (79%) |
| managed-doom | 70% windows; 58% (58%) | 86% windows; 72% (72%) | 85% windows; 70% (70%) | 60% windows; 70% (70%) | 57% windows; 66% (66%) |

cells where observed Form A is above the envelope: 20 of 20; Form B: 20 of 20; observed reproduces the stored value: 20 of 20

## Behaviour-blind (names, fingerprints, structure)

**Form A (registered; all callees in the denominator): observed (previous value) vs rewired-null envelope maximum, with the previous label-shuffle null mean in brackets**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.58 (0.58) vs 0.011 (0.009) | 0.58 (0.58) vs 0.011 (0.009) | 0.58 (0.58) vs 0.011 (0.009) | 0.57 (0.57) vs 0.011 (0.009) | 0.58 (0.58) vs 0.013 (0.009) |
| prboom-plus | 0.47 (0.47) vs 0.010 (0.008) | 0.47 (0.47) vs 0.011 (0.008) | 0.47 (0.47) vs 0.011 (0.008) | 0.39 (0.39) vs 0.011 (0.008) | 0.36 (0.36) vs 0.010 (0.009) |
| mochadoom | 0.29 (0.29) vs 0.014 (0.004) | 0.23 (0.23) vs 0.008 (0.003) | 0.23 (0.23) vs 0.008 (0.003) | 0.21 (0.21) vs 0.010 (0.009) | 0.21 (0.21) vs 0.014 (0.009) |
| managed-doom | 0.34 (0.34) vs 0.009 (0.006) | 0.36 (0.36) vs 0.010 (0.007) | 0.36 (0.36) vs 0.010 (0.007) | 0.20 (0.20) vs 0.009 (0.007) | 0.18 (0.18) vs 0.010 (0.007) |

**Form B (in-scope callees that have a partner): observed vs rewired-null envelope maximum**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 1.00 vs 0.083 | 0.99 vs 0.079 | 0.99 vs 0.079 | 0.99 vs 0.073 | 0.98 vs 0.096 |
| prboom-plus | 0.83 vs 0.096 | 0.82 vs 0.091 | 0.82 vs 0.091 | 0.67 vs 0.077 | 0.62 vs 0.073 |
| mochadoom | 0.87 vs 0.135 | 0.90 vs 0.082 | 0.90 vs 0.082 | 0.36 vs 0.085 | 0.36 vs 0.099 |
| managed-doom | 0.82 vs 0.104 | 0.86 vs 0.106 | 0.86 vs 0.106 | 0.37 vs 0.056 | 0.35 vs 0.057 |

**Rewired null range of Form A by kind (min to max of the 10 draw means), over the five views**

| port | P (port graph) | R (reference graph) | PR (both) | observed Form A over the views | eligible pairs |
|---|---|---|---|---|---|
| gore | 0.002 to 0.013 | 0.000 to 0.006 | 0.000 to 0.002 | 0.57 to 0.58 | 145 to 194 |
| prboom-plus | 0.001 to 0.011 | 0.000 to 0.008 | 0.000 to 0.002 | 0.36 to 0.47 | 168 to 240 |
| mochadoom | 0.000 to 0.014 | 0.000 to 0.004 | 0.000 to 0.014 | 0.21 to 0.29 | 69 to 133 |
| managed-doom | 0.000 to 0.010 | 0.000 to 0.010 | 0.000 to 0.004 | 0.18 to 0.36 | 63 to 208 |

**Share of the M1-ordered windows where Form A is above the per-window rewired envelope maximum; combined breakdown (corroboration or consistency above null) under the rewired envelope, with the label-shuffle version of MAP_V2_M4 in brackets**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 100% windows; throughout (throughout) | 100% windows; throughout (throughout) | 100% windows; throughout (throughout) | 100% windows; throughout (throughout) | 100% windows; throughout (throughout) |
| prboom-plus | 99% windows; 90% (90%) | 99% windows; 91% (91%) | 99% windows; 89% (89%) | 97% windows; 100% (94%) | 97% windows; 100% (92%) |
| mochadoom | 90% windows; 77% (79%) | 95% windows; 77% (79%) | 95% windows; 76% (77%) | 75% windows; 77% (78%) | 73% windows; 76% (77%) |
| managed-doom | 81% windows; 51% (50%) | 97% windows; 54% (52%) | 96% windows; 51% (48%) | 74% windows; 94% (71%) | 65% windows; 88% (58%) |

cells where observed Form A is above the envelope: 20 of 20; Form B: 20 of 20; observed reproduces the stored value: 20 of 20

**Caveats.** Ten draws give a range, not a 95% interval (as registered); the envelope takes the highest of three kinds of rewiring, so it is the more demanding reading; the rewired graph keeps the partner assignment, so it asks whether this map's edges line up with the reference's beyond what degrees give, not whether the map is right; Form A mixes consistency with in-scope coverage (gore 0.56 against 0.99); names help choose partners and a name-matched caller and callee make a consistent edge easy to find (the names-free run, `MAP_V2_NAMES_FREE.md`, repeats M4 without names); per-cell windows, null bands and draw means are in `map_v2_rewired/`.
