# DOOM-E26 (v2, REGISTERED 2026-11-29): replicating the layer findings on new DOOM programs

**Status: REGISTERED (v2), 2026-11-29**, with the frozen wrapper `measure/e26_run.py` (sha256 prefix `a86bd85485af686f`). v1 was reviewed by two independent reviewers (Claude, `results/e26/reviews/E26_review_claude.md`, and Gemini, `results/e26/reviews/E26_review_gemini.md`); the changes are in section H. The parity check and the hash-seed spread on doomgeneric (an E22/E23 program) were run before registration; no E26 program has been run.
* **What is replicated:** the E22 comment arm and layer monitor, the E23 call-vocabulary and field arms, and the E25 reader-verified nested order.
* **What it is:** a **new-program** replication. The measuring code is frozen and unchanged, and run on programs that E22–E25 never measured. It is not a blind one: section A lists every earlier contact with these programs.

## A. What was already seen (full disclosure)
**Already seen for the E26 programs:**
* **E7 (names and body-shape placement):** every program in section B. For example, cpp-doom's name agreement was 0.898; d2k and broom were placed with their declared parents; iron-doom, doome and the other look-alikes attach to nothing. E7's null result on the look-alikes makes P1 largely expected.
* **E10 and E11:** per-program eligible counts and coverage. E11 classed sqldoom as a rewrite.
* **E12:** doom3-bfg.
* **E24:** gzdoom, whose comment cutoff was empty and code-text survival near the floor.
* **The 2026-11-29 exploratory survival checks** (PR #18), at whole-program level only:
  * comment paragraphs kept: cpp-doom 78%, broom 69%, d2k 59%, doo-cr 64%, doom3-bfg 75%, iron-doom 0.2%, doomf77 0%;
  * string literals: similar program-level figures.

**Never computed for any E26 program:**
* function-level comment pairs;
* call-vocabulary or field pairs;
* states at a chosen partner g\*;
* reader judgements.

This was checked: the exploratory function-level pass (`followups/literal-survival/layers_fn_summary.csv`) covers only the E22 programs.

**Lineage overlap:** several E26 programs descend from E22 lineages (cpp-doom from Crispy, cydoomgeneric from doomgeneric, d2k from PrBoom+, doo-cr from PureDOOM). They share the lineage labels below, so they do not count as new lineages.

## B. Programs, classes and the size rule
**Size rule (E7's bar):** a program enters a registered prediction only if it has at least **150 eligible functions** (loc ≥ 3, `E.MIN_LOC`). Smaller programs are reported descriptively. The counts below are function counts from the pinned scans, not results.

| class | programs (eligible functions) | lineage label | source |
|---|---|---|---|
| vanilla forks (VF) | cpp-doom (2,094), broom (2,276), cydoomgeneric (971), doom3-bfg (836, `doomclassic/` only per `manifest/scope.csv`), derp (5,325) | chocolate, broom, vanilla-generic, doom3-bfg, derp | E7 Phase B2 and map manifests |
| Boom family (BF) | d2k (3,573) | boom | E7 Phase B2 ("a fork of PrBoom+") |
| remote or advanced ports (RA) | gzdoom (12,864), doomsday (13,392) | own labels | map manifest: gzdoom's declared parent is linuxdoom (through ZDoom); doomsday carries libdoom |
| translations (TR) | doo-cr (646, Crystal) | puredoom | map manifest ("Crystal port based on PureDOOM / linuxdoom") |
| rewrites (RW) | iron-doom (223, Rust), sqldoom (389, SQL and Python) | own labels | E7 (iron-doom attaches to nothing); E11 (sqldoom a rewrite) |
| look-alike controls (LA) | cssdoom (176), doom-fx (1,468), doome (380) | | manifests: reimplementations written independently |
| unrelated controls (UN) | macroquad (614), bubbletea (509) | | not DOOM code |

**Descriptive only (under 150 eligible):** doomf77 (144), agentic-cobol-doom-codex (124), agentic-cobol-doom-cc (47), fps-cob (48), goom3d (47), fsharp-doom (39), DOOM-style-Game (39), carddemo-cobol-ctrl (37), c-raycasting (21), c-raycasting2 (18), doomarkable (30). The two agent-written COBOL raycasters are reported this way as a case of interest.

**Also descriptive:** doom3do. Its lineage is uncertain (3DO console source), so it enters no prediction.

**Excluded:** freedoom (assets, not an engine).

**derp vendors linuxdoom** but declares itself a port, so it is kept. P2 and P3 are reported with and without it as a sensitivity check.

**Scope by size:** gzdoom and doomsday (over 10,000 functions) enter the comment, call-vocabulary and field arms only. The monitor is not run on them, as in E12 and E24.

**Known hazards, stated in advance:**
* doom3-bfg's `doomclassic` moves globals into `::g->`, so its field sets differ systematically.
* E23's comment and string stripping does not handle Fortran or COBOL. This affects only descriptive programs.

## C. Pipeline: frozen code plus one frozen wrapper
**Frozen measuring code, unchanged:**
* `e22_comments.run_program` (comment arm);
* `e23_layers.run_program` (call vocabulary and fields, with Quake entrapment as in E23);
* `e22_monitor.monitor` (the chosen partner g\* and the states of N, T, B, W and C, under Amendment 1's `name_hyb` key);
* `e25_audit` (`cells`, `f_states`, `sample` and `score` logic).

**The wrapper, `measure/e26_run.py`,** is committed and hashed with the registration. Toward the frozen code it only sets module globals and edits no measuring function. It also holds E26's own scoring (P1, P2, and P3's sampling and scoring), built from E25's `cells`, `snippet` and `wilson` and E23's `agree`. Its set-up steps, in order:
1. **Import `e22_comments` as `E`.** Then:
   * add each E26 program to `E.CLASS` under its class;
   * add TR to `E.TR` and RW to `E.RW` **before** `e22_monitor` is imported;
   * leave `E.UN` **unchanged**, because `control_vocab()` reads it and the masking must stay E22's. New controls get class `UN` in `E.CLASS` only.
2. **Import `e22_monitor` as `M`, `e23_layers` as `L` and `e25_audit` as `A`.**
3. **Extend `M.CROSS`** with every E26 program whose primary language is not C or C++: doo-cr, iron-doom, sqldoom, cssdoom, doom-fx, doome, macroquad and bubbletea, plus the descriptive programs not in C or C++. The wrapper then **asserts** that every non-C/C++ E26 program is in `M.CROSS`.
4. **Redirect output roots** to an E26 tree:
   * `E.OUT` → `results/e26/e22/comment_arm`; `E.WORK` → `doom-e7-work/e26/e22`;
   * `L.OUT` → `results/e26/e23/arms`; `L.WORK` → `doom-e7-work/e26/e23`;
   * `M.OUT` → `results/e26/e22/monitor`;
   * `A.R` → `results/e26`, `A.OUT` → `results/e26/e25`, `A.WORK` → `doom-e7-work/e26/e25`.
5. **Set E25's tables.** `A.EXCL` is the descriptive and excluded programs. `A.LINEAGE` is extended with the labels in section B.
6. **Add one classification step, `strict_bar`,** used only by P3's strict stratum (section D). It is built from frozen functions only:
   * **D1:** code text is strictly kept when the frozen code-text Jaccard (`AR.jaccard` on `AR.shingle_array`, as in `layer_T`) is at least **0.9**. That is the frozen `nom90` tier.
   * **D3:** comments are strictly kept when the frozen comment cosine (as in `layer_C`) is at least **0.9**.

**Hash seed, pinned.** Every E26 run uses `PYTHONHASHSEED=0`, and the wrapper re-executes itself to enforce it (with `python3 -s`, since `-I` ignores that variable).
* **Why:** the first parity attempt (2026-11-29) found that the frozen code's outputs depend on Python's per-run hash seed. E23's decoy draw builds weighted pools from sets, so the seeded random draw sees items in a different order on each run. E22's comment arm shows the same effect in float sums and tie order.
* **Consequence for earlier studies:** the stored E22 and E23 outputs came from unrecorded hash seeds and cannot be reproduced byte for byte. `results/e26/E26_HASHSPREAD.md` reports doomgeneric's cutoffs and pair counts under seeds 0 to 4 beside the stored values, as a disclosed reproducibility limit of E23 (and, to float precision, E22). Result: the comment arm is unchanged under every seed (273 pairs); call vocabulary moves between 164 and 165 pairs and fields between 207 and 208, and the stored values fall inside that range.

**Parity check, before any E26 program is run (done 2026-11-29, `results/e26/E26_PARITY.md`):** doomgeneric (an E22/E23 program, not an E26 one) is run in two separate processes under the pinned seed. One goes through the full wrapper; the other goes through the frozen modules with only the output roots moved. All 14 output files (comment arm, call vocabulary and fields, monitor) are **identical byte for byte**, so the class settings change nothing for an existing program.

## D. Predictions
All thresholds are fixed here. For every cell, the report gives n, the count and a 97.5% Wilson interval. A prediction is scored PASSED, FAILED or UNTESTABLE, and an untestable one is never counted as passed.

**P1, controls stay clean.** The scorable controls are cssdoom, doom-fx, doome, macroquad and bubbletea.
* **P1a (comments and fields):** each control, in each arm, emits at most 1 pair per 1,000 eligible functions. That means 0 pairs for every control under 1,000 eligible, and at most 1 for doom-fx. P1a holds only if every scorable cell meets it.
* **P1b (call vocabulary):** the same bound, scored the same way. The libc defect is known and left unfixed (E23 C1): libc-only callees match unrelated C code. Pairs whose shared callees are all libc or standard-library names count as **failures**, and they are listed as that defect.
* **Not tested:** names. False friends are expected on the look-alikes and are reported.

**P2, fork matches are precise (VF only).**
* **Scope:** cpp-doom, broom, cydoomgeneric, doom3-bfg and derp, in the comment arm and the field arm. A cell is scorable if it emits at least 30 pairs.
* **The prediction:** `name_hyb` precision of at least **0.90**, E22 and E23's VF bar. Precision is the share of emitted pairs whose names agree under E23's rule (`e23_score.agree(..., "hyb")`), for both arms.
* **Scoring:**
  * P2 holds if at least 80% of the scorable cells pass and there are **at least 4 scorable cells**. Fewer than 4 makes P2 UNTESTABLE.
  * Reported with and without derp.
* **Not in P2:**
  * Call vocabulary shares its name stem with `name_hyb`, so it is descriptive.
  * d2k (BF, a single program) is reported descriptively against E22 and E23's Boom-family range (0.68–0.96).

**P3, the nested order replicates (reader-verified).**
* **Rows:** E25's `cells` on the E26 monitor profiles.
  * D1 (comments against code text) uses VF and BF, where code text is observable.
  * D3 (fields against comments) uses VF, BF, TR and RW, with results also given by class.
  * gzdoom, doomsday and doom3do are not used.
* **Cells:** the leave-pair-out rule and reader questions are E25's.

| sample per pair | n | role |
|---|---|---|
| forward cell (A kept, B changed) | 40, round-robin by lineage | scored |
| strict reverse: B>A rows whose kept layer clears `strict_bar` | up to 40 (all if fewer) | scored |
| ordinary reverse (B>A, any) | 16 | descriptive, comparison with E25 |
| both kept, instrument bar | 8 | calibration, as in E25 |
| both kept, strict bar | 8 | strict calibration |
| both changed | 8 | calibration, as in E25 |
| unstratified g\* rows | 24 | descriptive, reader-space prevalence |

* **Forward test:** E25's `passes()` rule: confirmed share of at least 0.5, 97.5% Wilson lower bound of at least 0.30, at least 10 confirmed rows, and at least 3 lineages with a confirmed row. It is testable if the forward cell has at least 20 rows from at least 3 lineages (counts committed before sampling).
* **Strict reverse test (the nested prediction):**
  * If the strict-reverse cell has at least 10 rows: the confirmed share is at most **0.25**.
  * If it has fewer than 10 rows: scored on instrument counts. Strict-reverse rows must number at most 0.25 × the forward cell's rows.
* **Strict calibration gate:** both readers must answer SAME on the strictly kept layer's question (Q-code for D1, Q-comment for D3) for at least 75% of the "both kept, strict bar" items (6 of 8). If not, the strict bar does not match the readers either. The reverse test is then scored **UNTESTABLE** (not interpretable), not passed.
* **Joint rule:**
  * P3a (D1) holds if its forward test passes and its strict reverse test holds; P3b (D3) likewise.
  * P3 holds if both hold. It is UNTESTABLE if either is untestable.
* **Sampling:** seed **262**. Strata are drawn in the table's order, and no row is drawn twice. The unstratified rows come from all four cells. Packets go to `doom-e7-work/e26/e25/packets`. The answer keys go to `results/e26/e25/sample_key.csv`, outside the packet directory.
* **Readers:**
  * reader 1 is Gemini (`agy`, gemini-4-neon-high);
  * reader 2 is a Claude subagent on the default model;
  * the fallback, if Gemini's quota is exhausted, is a Claude subagent on Sonnet, recorded with the results.

**Descriptive (no test):**
* translations: doo-cr's arm outputs and name precision, plus doomf77;
* the rewrites: iron-doom, sqldoom;
* the RA engines: gzdoom, doomsday, including their arm outputs;
* doom3do;
* the agent-written COBOL raycasters and the other small programs;
* names on the look-alikes;
* Quake entrapment hits per program (as in E22 and E23);
* the per-program layer profile at g\*, the atlas view.

**Overall reading:**
* the replication is **supported** if P1a, P2 and P3 hold;
* **partly supported** if one or two of them hold;
* **not supported** if none holds.

P1b is reported beside these, with the libc defect called out. Untestable parts are named.

## E. Limits
* **Not blind:** see section A. Program-level survival and E7 placements were seen.
* **Thin lineages:** one Boom-family program; one translation large enough to score (doo-cr), so translation results are descriptive.
* **The readers are models.**
* **The strict bar is an assumption.** The strict calibration items test it, and a failure makes the reverse test untestable.
* **The libc defect is frozen in,** so P1b may fail for a known reason.

## F. Order of work
1. **Commit and register v2 with the wrapper.**
2. **Parity check** on doomgeneric (byte for byte). Commit the result.
3. **Run the E26 programs:**
   * the comment arm first;
   * then call vocabulary and fields;
   * then the monitor, which reads the comment arm.
4. **Feasibility counts** per cell, including the strict-reverse counts. Commit them.
5. **Sample (seed 262).** Commit the keys.
6. **Rate:** reader 1 and reader 2.
7. **Score.** The P1 and P2 scores come from the arm outputs; P3 from the ratings.
8. **Report and update the paper and the atlas.**

## H. Changes from v1 (reconciling both reviews, 2026-11-29)
| # | finding (reviewer) | change |
|---|---|---|
| 1 | the pipeline was not frozen as described: CROSS is built at import, OL and LA classes didn't exist, `e25_audit` hard-codes its paths, and adding controls to `E.UN` would change the masking (Claude 1, Gemini 3) | the exact wrapper in section C, frozen and hashed; `E.UN` untouched; `M.CROSS` extended and asserted; doomgeneric parity check instead of the cpp-doom smoke test |
| 2 | P3 counted programs, not lineages (Claude 2, Gemini 1) | E25's lineage rule restored, with lineage labels that join new programs to existing lineages |
| 3 | P3 could pass on the readers' strictness alone (Claude 3, Gemini 1) | the reverse test now uses a strict-bar stratum, gated by strict calibration items; an unstratified reader-space sample is added |
| 4 | no rule when a cell is too small; E25's Wilson bound was dropped (Claude 4, Gemini 1) | E25's `passes()` rule for the forward test; an instrument-count rule for a small strict-reverse cell; an explicit joint rule; UNTESTABLE never counts as passed |
| 5 | some class assignments lacked support (Claude 5, Gemini 4) | gzdoom and doomsday moved to RA; iron-doom and sqldoom to RW; c-raycasting to descriptive (by size); doom3do descriptive (lineage uncertain); doom3-bfg's scope cited |
| 6 | inconsistent size exclusions; derp dropped without support (Claude 6, Gemini 4) | one rule (at least 150 eligible functions); derp kept, with a sensitivity check |
| 7 | P2's bar and pooling; call vocabulary is not independent of names (Claude 7, Gemini 2) | P2 is VF only, at a 0.90 bar, with at least 4 scorable cells; call vocabulary and d2k are descriptive |
| 8 | P4 could pass on one program (Claude 8, Gemini 2) | P4 dropped: only doo-cr meets the size rule, so translations are descriptive |
| 9 | incomplete disclosure (Claude 9, Gemini 5) | section A now lists E7, E10, E11, E12 and E24. Gemini's claim that the exploratory function-level pass covered E26 programs was checked and is not so: it covered E22 programs only |
| 10 | the libc defect (Claude 10, Gemini 6) | P1b counts libc-only pairs as failures and labels them |
| 11 | P1's cells were too small to fail; Quake entrapment was dropped (Gemini 6, Claude 11) | P1 uses only controls with at least 150 eligible functions; Quake entrapment is reported per program |
| 13 | found by the first parity attempt, not by a reviewer: the frozen arms' outputs depend on Python's hash seed | the seed is pinned at 0 for every E26 run; parity is tested wrapper against bare frozen modules under the same seed (passed); the spread under seeds 0 to 4 is disclosed |
| 12 | multiplicity, aggregation, seeds, readers, key location, stoplist path (Gemini 7–8, Claude 11) | Wilson intervals per cell; an overall reading rule; seed 262; readers and fallback named; keys outside the packets; the stoplist path was checked and exists |
