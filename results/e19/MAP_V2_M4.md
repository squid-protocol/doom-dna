# E19 M4(b): neighbourhood consistency, and the combined breakdown rule (2026-11-28)

Code frozen at 9e11ef3 (a two-draw smoke test on gore S5 was read before freezing). For each confirmed or suggested pair: of the port function's direct callees, the share whose own partner is a callee of the reference function. **Form A (registered):** all callees in the denominator; unmapped or out-of-scope callees count as inconsistent. **Form B:** only in-scope callees that have a partner. Null: reference labels permuted within size x reach strata applied to every partner at once, 200 draws (seed 198), partner choice and ordering held at their observed values. **The registered rewired-graph null is not computed in this stage.** Combined breakdown = the last window (10% of the M1 ordering) where either corroboration (M1) or Form A consistency is above its null band.

## Full evidence

**Mean neighbourhood consistency, Form A (observed / null mean), eligible pairs:**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.57 / 0.01 (n=155) | 0.56 / 0.01 (n=180) | 0.56 / 0.01 (n=180) | 0.56 / 0.01 (n=178) | 0.57 / 0.01 (n=137) |
| prboom-plus | 0.49 / 0.01 (n=155) | 0.47 / 0.01 (n=188) | 0.47 / 0.01 (n=188) | 0.43 / 0.01 (n=210) | 0.41 / 0.01 (n=180) |
| mochadoom | 0.35 / 0.01 (n=59) | 0.25 / 0.01 (n=131) | 0.25 / 0.01 (n=131) | 0.25 / 0.01 (n=89) | 0.25 / 0.01 (n=84) |
| managed-doom | 0.42 / 0.01 (n=60) | 0.41 / 0.01 (n=146) | 0.41 / 0.01 (n=146) | 0.27 / 0.01 (n=144) | 0.25 / 0.01 (n=136) |

**Form B (in-scope callees with a partner), observed / null mean:**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 1.00 / 0.02 | 0.99 / 0.02 | 0.99 / 0.02 | 0.99 / 0.02 | 0.99 / 0.02 |
| prboom-plus | 0.85 / 0.01 | 0.80 / 0.01 | 0.79 / 0.01 | 0.71 / 0.01 | 0.67 / 0.01 |
| mochadoom | 0.53 / 0.01 | 0.51 / 0.01 | 0.48 / 0.01 | 0.39 / 0.01 | 0.39 / 0.01 |
| managed-doom | 0.73 / 0.01 | 0.76 / 0.01 | 0.73 / 0.01 | 0.50 / 0.01 | 0.49 / 0.01 |

**Combined breakdown** (share of the list where corroboration or consistency stays above the null), with the corroboration-only breakdown of M1 in brackets:

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | above throughout (above throughout) | above throughout (above throughout) | above throughout (above throughout) | above throughout (above throughout) | above throughout (above throughout) |
| prboom-plus | to 94% (to 91%) | to 95% (to 92%) | to 94% (to 90%) | to 100% (to 77%) | to 100% (to 77%) |
| mochadoom | to 84% (to 82%) | to 83% (to 82%) | to 81% (to 81%) | to 80% (to 79%) | to 79% (to 79%) |
| managed-doom | to 58% (to 58%) | to 72% (to 58%) | to 70% (to 54%) | to 70% (to 70%) | to 66% (to 66%) |

## Behaviour-blind (names, fingerprints, structure)

**Mean neighbourhood consistency, Form A (observed / null mean), eligible pairs:**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0.58 / 0.01 (n=165) | 0.58 / 0.01 (n=194) | 0.58 / 0.01 (n=194) | 0.57 / 0.01 (n=192) | 0.58 / 0.01 (n=145) |
| prboom-plus | 0.47 / 0.01 (n=168) | 0.47 / 0.01 (n=194) | 0.47 / 0.01 (n=194) | 0.39 / 0.01 (n=240) | 0.36 / 0.01 (n=200) |
| mochadoom | 0.29 / 0.00 (n=69) | 0.23 / 0.00 (n=133) | 0.23 / 0.00 (n=133) | 0.21 / 0.01 (n=116) | 0.21 / 0.01 (n=110) |
| managed-doom | 0.34 / 0.01 (n=63) | 0.36 / 0.01 (n=103) | 0.36 / 0.01 (n=103) | 0.20 / 0.01 (n=208) | 0.18 / 0.01 (n=196) |

**Form B (in-scope callees with a partner), observed / null mean:**

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 1.00 / 0.02 | 0.99 / 0.02 | 0.99 / 0.02 | 0.99 / 0.02 | 0.98 / 0.02 |
| prboom-plus | 0.83 / 0.01 | 0.82 / 0.02 | 0.82 / 0.02 | 0.67 / 0.01 | 0.62 / 0.01 |
| mochadoom | 0.87 / 0.01 | 0.90 / 0.01 | 0.90 / 0.01 | 0.36 / 0.01 | 0.36 / 0.02 |
| managed-doom | 0.82 / 0.02 | 0.86 / 0.02 | 0.86 / 0.02 | 0.37 / 0.01 | 0.35 / 0.01 |

**Combined breakdown** (share of the list where corroboration or consistency stays above the null), with the corroboration-only breakdown of M1 in brackets:

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | above throughout (above throughout) | above throughout (above throughout) | above throughout (above throughout) | above throughout (above throughout) | above throughout (above throughout) |
| prboom-plus | to 90% (to 78%) | to 91% (to 80%) | to 89% (to 77%) | to 94% (to 77%) | to 92% (to 77%) |
| mochadoom | to 79% (to 61%) | to 79% (to 61%) | to 77% (to 60%) | to 78% (to 73%) | to 77% (to 60%) |
| managed-doom | to 50% (to 42%) | to 52% (to 43%) | to 48% (to 41%) | to 71% (to 42%) | to 58% (to 42%) |

## Reading under the range rule (agreement is suggestive; the map cannot say which family is right)
**Holds in all five views, in both evidence configurations:**
* **Neighbourhood consistency is far above the null on every port** (observed Form A 0.18 to 0.58 against a null mean of 0.00 to 0.01). Where a function and its partner are paired, the callees' partners are, far above chance, callees of the partner.
* **Gore's map hangs together almost perfectly where it can be tested:** Form B, the share of in-scope callees that have a partner and whose partner is a callee of the reference function, is 0.98 to 1.00 in every view. Form A is lower (0.56 to 0.58) because roughly 43% of gore's callees are outside the instrumented scope or have no partner and count as inconsistent by the registered rule.
* **Combined breakdown, the order of the four ports is the same in every view and both configurations:** gore (no breakdown inside the list) > prboom-plus (corroboration or consistency stays above the null to 89% to 100% of the list) > Mocha (77% to 84%) > managed-doom (48% to 72%). Adding consistency therefore resolves the order of prboom-plus and Mocha that corroboration alone could not (M1: S5 and S6 gave 77% against 79%).

**Depends on the view, so the range is the finding:**
* The level of consistency: Mocha Form A 0.21 to 0.35 and Form B 0.36 to 0.90 across views; managed-doom Form A 0.18 to 0.42 and Form B 0.35 to 0.86. Restricting structure to the in-scope pool (S5, S6) cuts Form B on Mocha and managed-doom roughly in half in the behaviour-blind configuration (0.87 to 0.36; 0.82 to 0.37) while the number of eligible pairs changes a lot (Mocha full evidence: 59 pairs under S0 against 131 under S1 and S3).
* How far down the list the managed-doom curve stays above chance (48% to 72%).

**Caveats.** The registered rewired-graph null is **not** computed in this stage (only label shuffling within strata, partner choice and ordering held fixed); Form A mixes consistency with the in-scope coverage of callees (gore 0.56 against 0.99 is mostly coverage); names help choose partners and a name-matched caller and callee make a consistent edge easy to find, so consistency partly reflects how much the two codebases share by name; only confirmed and suggested pairs with callees are eligible (59 to 240 per cell); a two-draw smoke test was read before freezing.
