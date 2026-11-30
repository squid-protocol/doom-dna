# E25 results: are the layers distinct? (2026-11-29)

Hand-written from `results/e25/E25_SCORES.md` (frozen `measure/e25_audit.py`).
* **Design:** registered at `892b453`. The feasibility counts and the sample key were committed before any rating.
* **Readers:** two Claude subagents, the default model and Sonnet, in place of Gemini (quota exhausted; the registered fallback).
* **The sample:** 192 blind items.

## The answer in short
1. **Both primary pairs fail the registered double-dissociation test.** Each pair shows one direction often and the reverse rarely. That is the pattern a single "amount of change" signal read through layer-specific thresholds would produce.

   | pair | the direction that holds | the reverse direction |
   |---|---|---|
   | comments against code text (D1) | comments kept, code changed: **24 of 40** confirmed (0.60; lower bound 0.43; 7 lineages) | code kept, comments changed: **3 of 40** (0.08; 2 lineages) |
   | fields against comments (D3) | fields kept, comments changed: **28 of 40** confirmed (0.70; lower bound 0.52; 11 lineages) | comments kept, fields changed: **4 of 40** (0.10; 3 lineages) |

2. **Loss is largely nested.** As a function changes, its code text goes first, then its comments, and its fields last. The earlier examples fit this order rather than contradict it:
   * Mocha keeps comments while its code text is gone;
   * dartdoom keeps fields while its comments are gone;
   * the Boom family's "annotated namesakes" keep names and comments while their code is rewritten.
3. **Reverse cases exist but are rare.** Judged by the readers alone over all 192 items (exploratory, not the registered statistic):
   * code the same with comments changed: 4 items (3 lineages), against 26 the other way;
   * comments the same with fields changed: 4 items (3 lineages), against 39 the other way.

   At about 4% they cannot be told apart from reader error with this sample.
4. **The readers' "same" is stricter than the instruments' "kept"** (the calibration check failed). On items the instruments call kept in both layers, both readers said "same" on both for 3 of 8 (D1) and 5 of 8 (D3). Code text counts as kept at a token Jaccard of 0.6 or more, which a reader often judges "changed".
   * This works against the reverse directions in particular: their "kept" side is code text (D1) or comments (D3).
   * So the test is conservative for them. A rerun with an instrument bar matched to the readers would need a new registration.

## What this means for the layer framework
* **What survives:**
  * **Distinct instruments.** The layers measure different things with different domains and failures (E22, E23).
  * **A durability order:** code text, then comments, then fields, with names and call vocabulary beside them (E22, E23).
  * **They are not interchangeable.** A function can be recognised by a later layer after an earlier one is gone. That is the practical point of the reliability map.
* **What does not survive:** the claim that the layers are **independent signals that come apart in both directions**. The verified evidence fits a nested hierarchy of how much change a function has undergone, with rare exceptions.
* **The paper's thesis becomes:** a function's identity is recognisable through layers that are erased by increasing amounts of change, in a stable order. Different layers are needed at different distances from the original. They are not independent votes.

## Scoring, as registered
| prediction | result |
|---|---|
| D1: comments and code text are distinct (both directions pass) | **FAILED** (the reverse direction 3 of 40) |
| D3: fields and comments are distinct | **FAILED** (the reverse direction 4 of 40) |
| D2: comments against names | descriptive only (declared untestable in advance) |
| Calibration | failed for "both kept" in both pairs; "both changed" passed in D1 and failed in D3 |

**Reader agreement (raw):** Q0 191 of 192, Q_COMMENT 172 of 192, Q_CODE 72 of 96, Q_FIELDS 76 of 96.

## Limits
* **Model readers only,** and both are Claude models (the registered Gemini reader was unavailable).
* **The sample is stratified on the instruments' cells,** so the reader-space counts in point 3 are not prevalence estimates.
* **Packets show 15 lines above each function,** so readers may see a neighbour's comment.
* **A reverse direction needs its "kept" layer at the readers' bar;** the calibration failure shows the instruments' bar is lower.
