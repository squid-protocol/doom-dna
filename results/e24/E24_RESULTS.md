# E24 results: layer half-life, E8 with every identity layer (2026-11-29)

Hand-written from the generated files:
* `results/e24/E24_SCORES.md` (frozen `measure/e24_analysis.py`);
* `results/e24/E24_OBSERVABILITY.md` (counts only, committed before any retention was read).

**Code and design:**
* Runner and analysis frozen at `374ff54`, before the smoke test.
* Design registered at `1134b34` (`preregistration/E24_LAYER_HALFLIFE.md`, two reviews reconciled, feasibility table first).

## The answer in short
1. **Both primary tests are untestable as registered.** Only **7** lineages can measure the layer pairs, against the registered minimum of **8**. gzdoom's pooled comment cutoff is empty, so no comment cohort forms, and names and code text have no anchors there. Body shape is observable only in chocolate-doom: elsewhere the lineage-pooled fingerprint emits under 5% at the head.
2. **Every layer decays over a port's history.** In chocolate-doom, the longest clean history (21 years from the 2005 import), each cohort falls from about 1.00 to:

   | layer | fields | names | code text | comments | call vocabulary | body shape |
   |---|---|---|---|---|---|---|
   | retention at 21 years | **0.87** | 0.78 | 0.71 | 0.70 | 0.66 | 0.61 |

   **Fields are the most durable layer over time** and body shape the least. Comments and code text are level.
3. **Whether comments outlast code text, and names outlast comments, depends on how lost partners are counted:**
   * **Bound B** (only functions that still have a partner): both hold. One-sided Wilcoxon p 0.014 for each, Holm 0.028, on 7 lineages.
   * **Bound A** (a lost partner counts as lost): neither holds (p 0.17 and 0.54). Names then decay about as much as comments, as E8 found.
4. **The growth control removes both differences.**
   * **Downsampling:** with each snapshot's candidate functions held to the earliest snapshot's count, the median differences become −0.016 for comments against code text and −0.151 for names against comments.
   * **The fixed-effects model:** retention follows repository size far more than age. Log-size coefficients are names −0.51, code text −0.43, fields −0.22, comments −0.18; age coefficients are within ±0.03 per year.
   * **Collinearity:** age and size are collinear (|r| > 0.9) in 5 of 8 lineages, so age and growth cannot be separated there.

   E8's lesson holds for every layer: **decline over time is mostly the port growing around linuxdoom's functions**, which crowds matching. It is not a steady per-year erosion.
5. **Decay comes in bursts.**
   * **woof:** every layer holds flat for 8 years, then drops at the last snapshot. For example, code text falls 0.66 → 0.24, comments 0.46 → 0.21, call vocabulary 0.65 → 0.06.
   * **doomretro:** a steady wholesale rewrite. Code text falls 0.61 → 0.05 and call vocabulary 0.86 → 0.10, while comments fall 0.88 → 0.33 and names 0.99 → 0.36. This is the clearest single case of comments (and names) outlasting code over time.

## What this means for the layer framework
* **The order seen across ports is not a clean clock over time.**
  * Inside one lineage, layers decline together when the port grows or is rewritten.
  * Their relative order shows mainly in rewrites (doomretro), and in which functions keep a partner (bound B).
  * The "names barely move" pattern of E22 is partly a product of names helping to choose partners. Measured on a fixed cohort with lost partners counted, names decay as comments do.
* **Fields are the most durable layer over time,** as they are in a rewrite (E23 R1). This is the data model.
* **The pressure explanation fits bursts better than steady erosion.** Layers survive until a rewrite forces change, and then the code-side layers go first.

## Predictions, scored as registered
| prediction | result |
|---|---|
| P1: comments outlast code text over time | **UNTESTABLE** (7 of 8 lineages); descriptive: bound B p 0.014, bound A p 0.17, downsampled median −0.016 |
| P2: names outlast comments over time | **UNTESTABLE** (7 of 8); descriptive: bound B p 0.014, bound A p 0.54, downsampled median −0.151 |
| S1 relative and log-odds scales | P1 relative p 0.12 (A), 0.04 (B); P2 relative p 0.014 (A), 0.014 (B); log-odds p 0.12 / 0.014 (P1), 0.62 / 0.17 (P2) |
| S2 growth | collinear in 5 of 8; the downsampling control removes both differences; size dominates age in the fixed-effects model |
| S3 ordering | not computable: only fields are observable in 8 or more lineages |

## Caveats found in the data
* **inter-doom's early snapshots dip and recover** (names 0.99 → 0.24 → 0.98, code text 0.82 → 0.36 → 0.82). This matches the Heretic/Hexen pruning-scope change E8 flagged. It drives inter-doom's negative difference under bound A. A matched-pruning rule was not registered here.
* **Small cohorts:** srb2 (10 to 26 functions), odamex's call vocabulary (14) and woof's (51).
* **Cohorts are defined at the earliest kept snapshot,** which for chocolate-doom is the 2005 import, so retention starts at about 1.00 by construction.
* **Sensitivities not run (runner choice R-9):** the E23-unchanged call vocabulary. Mocha's snapshots include its vendored C files.
* **The mixed model** was fitted with lineage fixed effects (statsmodels unavailable; R-8).

## Descriptive lineages (`E24_SCORES_DESCRIPTIVE.md`, presentation code `measure/e24_descriptive.py`)
**Ports not run:** fastdoom and managed-doom have no kept snapshot after the registered exclusions.

**Retention at the last snapshot, by port:**

| port | span | names | fields | comments | code text | body shape | call vocabulary |
|---|---|---|---|---|---|---|---|
| crispy-doom (child of chocolate-doom) | 21 years | 0.57 | 0.68 | 0.49 | 0.51 | 0.40 | 0.40 |
| dsda-doom (child of prboom-plus) | 27 years | 0.64 | 0.34 | 0.23 | 0.18 | n/a | 0.08 |
| eternity | 21 years | 0.62 | 0.15 | 0.19 | 0.10 | n/a | n/a (cohort of 2) |

* **nugget-doom:** the same single burst at the last snapshot as woof.
* **Mocha (Java):** once translated, every layer stays flat for 11 years.
* **Kocoa (Kotlin):** flat, then a collapse at one snapshot (names 1.00 → 0.14, comments 0.96 → 0.15). A rewrite event, not gradual decay.
* **edge-classic:** cohorts too small to read.

**Controls fail the registered tolerance:** 14 of 25 snapshots are at or under 1 partner per 1,000 eligible functions on every layer, against the 90% bar.

| control | worst layer | rate | snapshots within tolerance |
|---|---|---|---|
| rust-doom | names | 16.8 per 1,000 | 0 of 6 |
| libuv | fields | 2.05 per 1,000 (1 to 2 pairs) | 2 of 6 |
| nginx | call vocabulary | 1.18 per 1,000 | 5 of 6 |
| curl | none | 0 | 6 of 6 |
| helion | none | 0 | 1 of 1 |

* **rust-doom** is the known false-friend effect. It is a rewrite reusing DOOM's names, and names have no decoy cutoff.
* **libuv and nginx** are a pair or two of generic field or callee matches under the lineage-pooled cutoffs.
