# DOOM-E26 (DRAFT v1, 2026-11-29): held-out replication of the layer findings on unused DOOM programs

**Status: DRAFT, unregistered.** It needs two independent design reviews and a dated reconciliation before registration. No E26 quantity is computed before registration.
* **Replicates:** E22 (comment arm and layer monitor), E23 (call vocabulary and fields) and E25 (reader-verified nested order).
* **Code:** all frozen code is reused unchanged. Only new programs are added.

## A. Why, and what is already known (disclosure)
The paper's thesis is that a function's identity is read through layers that are lost in a stable, nested order: code text first, then comments, then fields; names barely move. Each layer is reliable in a measured domain, and unrelated code gives no matches. Every number so far comes from the programs the method was developed on.

E26 runs the **frozen pipeline, unchanged**, on DOOM-family programs that are already cloned, pinned and scanned but never entered E22 to E25. It tests predictions written down now.

Known before this design:
* **Program-level survival.** The exploratory comment-survival and string-survival checks of 2026-11-29 (`followups/comment-survival`, `followups/literal-survival` on PR #18) ran over every cloned program. For example, cpp-doom kept 78% of linuxdoom's comment paragraphs, d2k 59%, broom 69% and doo-cr 64%; doom3-bfg kept 75%, iron-doom 0.2%, doomf77 0%.
* **Unseen:** no function-level layer result (comment pairs, fields, call vocabulary, states at a chosen partner, reader judgements) exists for any E26 program.

## B. Programs and classes (fixed now, from each program's documented lineage in `manifest/`)
| class | programs | lineage source |
|---|---|---|
| vanilla forks (VF) | cpp-doom (C++ fork of Crispy Doom), broom (refactor of the original codebase, Chocolate-compatible), cydoomgeneric (doomgeneric with Python bindings), doom3-bfg (DOOM Classic bundled in Doom 3 BFG, C++) | E7 Phase B2 and map manifests |
| Boom family (BF) | d2k (fork of PrBoom+) | E7 Phase B2 manifest |
| own-lineage engines (OL) | doom3do (3DO source), doomsday (own lineage), gzdoom (ZDoom) | map manifest |
| translations (TR) | doo-cr (Crystal; PureDOOM and linuxdoom), iron-doom (Rust port), doomf77 (Fortran 77), sqldoom (SQL and Python) | map and Phase B1 manifests |
| look-alikes, written from scratch (LA) | fsharp-doom, cssdoom, doom-fx (independent SNES engine), doome, DOOM-style-Game, goom3d, fps-cob, agentic-cobol-doom-cc, agentic-cobol-doom-codex (DOOM-like raycasters written by coding agents) | manifests |
| unrelated (UN) | c-raycasting, c-raycasting2, macroquad, bubbletea, carddemo-cobol-ctrl | |

**Excluded:**
* derp: it vendors linuxdoom, a duplicate copy like mood.
* freedoom: assets, not an engine.
* doomarkable: 41 functions.

**Scope by size:** gzdoom and doomsday (over 10,000 functions) enter the comment, call-vocabulary and field arms only. The layer monitor is not run on them, as in E12.

## C. Pipeline (frozen, unchanged)
* **Comment arm:** E22's `e22_comments.run_program`, with the same masking, decoys, cutoff and entrapment.
* **Call vocabulary and fields:** E23's `e23_layers.run_program`.
* **Monitor:** E22's `e22_monitor.monitor`, with the name key from Amendment 1. It gives the chosen partner g\* and the states of N, T, B and C.
* **Fields at g\*:** E25's `f_states`.

**What E26 adds:**
* entries in the program-class tables;
* output roots under `results/e26/` and `doom-e7-work/e26/`;
* a wrapper that calls the frozen functions.

None of these change a measurement.

## D. Predictions
**P1 (controls stay clean):** on every LA and UN program, the comment, call-vocabulary and field arms each emit at most 1 pair per 1,000 eligible functions. Names are not tested here: false friends are expected and are reported.

**P2 (fork profiles replicate):**
* **Scope:** each VF and BF program, in each of the comment, call-vocabulary and field arms that emits at least 30 pairs.
* **The prediction:** `name_hyb` precision of at least 0.85.
* **Scoring:** P2 holds if it holds for at least 80% of the scorable arm and program pairs.

**P3 (the nested order replicates, reader-verified):** E25's design applied to the E26 programs (VF, BF, OL and TR, excluding gzdoom and doomsday). It uses the same rows, cells, leave-pair-out rule, sampling and reader questions.
* **P3a (comments against code text):**
  * the confirmed share for "comments kept, code changed" is at least 0.5, with at least 10 confirmed rows;
  * the confirmed share for "code kept, comments changed" is at most 0.25.
* **P3b (fields against comments):** the same rule, with "fields kept, comments changed" against the reverse.
* **Testability:** a direction is testable if its cell has at least 20 rows from at least 3 programs. Counts are committed before sampling.

**P4 (translations are matched precisely):** for each TR program with at least 30 emitted pairs in a layer (comments, call vocabulary or fields), the blind audit (E22 and E23 protocol, masked code) gives audited precision of at least 0.85. P4 holds if it holds in at least 80% of the scorable cases.

**Descriptive:**
* the per-program layer profile at g\* (the atlas view);
* name matches on the look-alikes;
* the own-lineage engines;
* the two agent-written COBOL raycasters.

Counts, not tests, so no multiplicity correction. Failed and untestable predictions are reported.

## E. Limits
* **Not fully blind:** program-level survival was seen for these programs (section A).
* **Some lineages are thin:** only one Boom-family program and four translations.
* **The readers are models.**
* **The look-alikes reuse DOOM's vocabulary,** so name matches there are expected false friends, not failures.

## F. Order of work
1. Reviews, reconciliation, registration.
2. Commit the wrapper (class tables and output roots only). Smoke test on cpp-doom, counts only.
3. Run all programs.
4. Count the cells and commit the counts.
5. Sample, then commit the keys.
6. Rate.
7. Score.
8. Report and update the paper.
