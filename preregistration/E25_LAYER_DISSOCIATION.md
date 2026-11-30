# DOOM-E25: are the layers distinct? Reader-verified double dissociation

**Status: RECONCILED (v2, 2026-11-29); becomes REGISTERED by the commit that adds this file in this form, before any row is sampled or rated.**
* **Reviews:** v1 had two independent reviews, both by Claude subagents (`results/e25/E25_review_claude_a.md` and `E25_review_claude_b.md`, the second on a different model, Sonnet). The registered practice is one Claude and one Gemini reviewer; Gemini's quota was exhausted (`results/e25/E25_gemini_quota.txt`), and the owner's standing rule is not to wait hours for a Gemini reset. The reconciliation is in section K.
* **Feasibility:** a counts-only table (section C) was taken from E22's stored states before this version.

## A. Why, and what is already known (disclosure)
The paper's central claim is that a function's identity has **distinct** layers. Different decay rates do not show that. One underlying signal, say "how much the function changed", read through layer-specific thresholds would also produce cases where one layer is kept and another lost. But it produces them in **one direction only**: if code text has the lower threshold, "comments kept, code lost" can occur and "code kept, comments lost" cannot.

So **reader-confirmed cases in both directions**, on functions that really are the same routine, refute any one-signal explanation without needing a model of instrument error.

Known before this design:
* **Examples:**
  * Mocha keeps comments 0.96 against code text 0.19. It is a translation: code text is unobservable there, so it bears on D3 only.
  * dartdoom keeps fields 0.83 against comments 0.07 (D3).
  * doomretro, as read with E24's lineage-pooled cutoffs, a different instrument (descriptive only).
* **Cell counts for D1** (section C).
* **E22's finding** that names are rarely lost on rows that other layers anchor.

## B. Question
For a pair of layers A and B, are there functions that are verifiably the same routine in which A is unchanged while B changed, **and** others in which B is unchanged while A changed?

## C. Rows, cells and feasibility (fixed now)
**Rows:** E22 layer-monitor rows with a chosen partner g\* (`name_hyb`).
* **Excluded programs:** mood and puredoom (duplicate-copy artefacts), chocolate-doom (the development port), the unrelated controls, Quake and rust-doom.

**Leave-pair-out:** a row is used for pair (A, B) only if g\* has a nominator outside {A, B}. The analysis is split by whether A or B was among the nominators. Rows with at least 2 outside nominators are a sensitivity analysis.

**States:**
* **Primary:** kept, or changed.
* **Conflict:** excluded from the primary analysis; a sensitivity analysis includes it as changed.
* **Unobservable:** dropped.

**Fields (F) at g\*,** by the frozen E23 arm:
* **Kept:** both sets have at least 3 items, at least 2 items are shared, and the cosine is at or above the program's E23 cutoff.
* **Changed:** observable and below that.
* **Conflict:** F's own best partner passes and differs from g\*.
* **Unobservable:** an empty cutoff or a set under 3 items.

**Lineages**, fixed now, for clustering:
* vanilla-generic: doomgeneric, sdl-doom, doom-ascii, doom-wasm;
* chocolate: crispy-doom, inter-doom;
* boom: prboom-plus, dsda-doom, woof, nugget-doom;
* mocha: mochadoom, kocoa-doom;
* every other program is its own lineage.

**Feasibility for D1, counts only, from the stored E22 states:**

| cell | rows | programs | lineages |
|---|---|---|---|
| comments kept, code text changed | 600 | 15 | 8 |
| code text kept, comments changed | 354 | 14 | 7 |

**Testability:** a direction is testable if its cell has at least 20 rows from at least 3 lineages. For D3 this is computed from F's states after registration and before sampling, counts only.

## D. Pairs
* **D1, primary:** comments (C) against code text (T).
* **D3, primary:** fields (F) against comments (C).
* **D2, descriptive only:** comments against names. It is declared untestable in advance: E22 found 0 to 29 name-lost rows per program, so it moves to the known-answer benchmark.

## E. The reader audit
**Sampling:** for each testable direction, 40 rows from its cell, spread round-robin over lineages (seed 252).

**Calibration items:** 8 rows from the "both kept" cell and 8 from the "both changed" cell, so the readers' sense of "same" and "changed" can be checked.

**Readers:**
* Two independent model readers: a Claude subagent and Gemini.
* If Gemini is unavailable when the audit runs, a second Claude reader on a different model takes its place, and this is recorded.
* Each item shows both functions **in full, unmasked**: code with its attached header and body comments, cut at 120 lines each.
* Items are shuffled, and readers are not told which cell an item came from.

**Questions per item (each answered SAME, CHANGED or UNSURE; or NONE where no comments):**
1. **Q0:** Is B's function the same routine as A's (same role and logic, allowing translation and edits)?
2. **Q-code:** Ignoring comments, is the code essentially the same (allowing whitespace, renamed locals and trivial edits)?
3. **Q-comment:** Ignoring the code, are the comments essentially the same in wording?
4. **Q-fields (D3 items only):** Do the two functions read and write essentially the same struct fields?

**A confirmed dissociation in direction "A kept, B changed":** both readers say Q0 SAME, A's question SAME, and B's question CHANGED.

**Calibration check (reported):** on "both kept" items, both readers say SAME on both layer questions in at least 70% of items; on "both changed" items, CHANGED on both in at least 50%. If either fails, that pair's audit is flagged.

## F. Predictions
A pair is **distinct** if **both** directions pass. This is an intersection-union test, so no correction is needed within a pair. Bonferroni over the two primary pairs uses 97.5% Wilson intervals.

A direction **passes** if all of these hold:
* its confirmed share is at least 0.5;
* its 97.5% Wilson lower bound is at least 0.3;
* it has at least 10 confirmed rows, from at least 3 lineages.

* **D1:** comments and code text are distinct.
* **D3:** fields and comments are distinct.

**Descriptive:**
* the D2 counts;
* every pair's cell counts and E22 state rates, split by lineage and nominator set;
* reader agreement (kappa per question);
* the sensitivities (conflict counted as changed; 2 or more outside nominators).

## G. Limits
* **The rows:** results apply to functions whose chosen partner exists.
* **The readers:** model readers judge "essentially the same", which is a human-level notion, not an instrument.
* **The calibration items** test the readers, not the instruments.
* **Lineages are few** (7 to 8 for D1). Confirmed rows are required from at least 3.
* **D2** is left to the known-answer benchmark.

## H. Order of work
1. Register (this commit).
2. Freeze the code: F at g\*, cells, the sampler, the packet builder and the scorer. The D3 feasibility counts are committed before sampling.
3. Draw the samples and commit the keys.
4. Rate.
5. Score.
6. Report, and fill section 4b of the paper.

## K. Reconciliation of the two reviews (2026-11-29)
**Both reviews found (adopted):**
* **The identical-row floor is zero by construction (A1, B1).** It is dropped; no instrument-error model is used.
* **The excess test cannot rule out a single signal with layer-specific thresholds (A2, B3).** Reader-verified cases in **both** directions refute any one-signal threshold explanation directly.
* **D2 is untestable (A4, B5).** It is descriptive only, and testability now rests on the dissociation cell, not the conditioning cell.
* **The program set (A3, B2).** mood, puredoom, controls and chocolate are excluded, and the programs feeding each pair are named from counts.
* **F at g\* is under-specified (A6, B7).** It now uses 3 items, at least 2 shared, and a conflict state.
* **Conflict comes from voting (A7).** It is excluded from the primary analysis and included as changed in a sensitivity.
* **Leave-pair-out and selection (A8, B4).** The analysis is split by nominator set, rows with 2 or more outside nominators are a sensitivity, and the scope is stated.
* **Clustering (A9, B8).** Lineages are fixed, at least 3 are required, and the intersection-union rule is stated.
* **The phi shuffle (A10, B9).** Dropped.
* **The motivating examples (A5, B10).** Each is mapped to its pair, and the doomretro instrument is labelled.

**Declined, or met another way:**
* **A latent factor or IRT model as primary (A2, B3).** Fitting one needs layer noise rates that cannot be estimated here. Reader verification answers the same question, one signal or two, without them.
* **A perturbation benchmark (B1).** That is the separate known-answer benchmark, and D2 moves there.
* **The E23 audit rates as a floor (B2).** Not needed once there is no floor.
