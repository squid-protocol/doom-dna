# DOOM-E25 (DRAFT v1, 2026-11-29): are the layers distinct? Double dissociation against an instrument-error floor

**Status: DRAFT, unregistered.** It needs two independent design reviews and a dated reconciliation before registration. No E25 quantity is computed before registration.
* **Builds on:** E22 (layer monitor rows at the chosen partner g\*, `name_hyb`), E23 (call vocabulary and fields) and E24 (fixed cohorts over time).
* **Paper section it serves:** 4b of "Function Identity Has Layers".

## A. Why, and what is already known (disclosure)
The paper's central claim is that a function's identity has **distinct** layers. Different decay rates alone do not show that: one underlying signal read through instruments of different sensitivity would also decay at different rates. Distinctness needs a **double dissociation**: on the same functions, at the same partner, layer A kept while B is lost, **and** B kept while A is lost, each more often than instrument error alone produces.

Examples are already known, so the hypotheses are informed:
* Mocha keeps comments 0.96 against code text 0.19.
* dartdoom keeps fields 0.83 and calls 0.62 against comments 0.07.
* doomretro's rewrite keeps comments 0.33 against code text 0.05.

Also known: E22's per-layer state tables, E23's retention at g\*, E24's curves, and that names rarely change on rows other layers anchor (E22 M2).

## B. Question
For each pair of layers, do both "one kept, the other lost" cells exceed what measurement error produces on functions that have not changed at all?

## C. Data (fixed now)
**Rows:** E22 layer-monitor rows with a chosen partner g\* (`name_hyb` key), for the 35 programs of E22.

**States per row:**
* **N, T, B and C** are the E22 states as stored.
* **V and F** are recomputed at the same g\* with the frozen E23 arms. Kept means a cosine at or above the program's E23 cutoff with at least 2 shared items. Unobservable means a set under 3 items, or an empty cutoff.

**Binary:**
* **Kept** = kept.
* **Lost** = changed or conflict.
* Unobservable rows are dropped for any pair that involves that layer.

**Leave-pair-out anchoring:** for a pair (A, B), only rows whose g\* has at least one nominator outside {A, B} are used, so neither layer of the pair certified the partner.

**Identical rows (the instrument-error floor):** rows where the port function's span equals linuxdoom's after normalising line endings and trailing whitespace, **and** its attached comment lines (E22 attachment) are the same. On such a row nothing has changed, so every "lost" state there is instrument error. Examples of instrument error: masking that depends on the port's names, a cutoff, call-graph resolution in a different program, field extraction.

## D. Measures
For an ordered pair "A over B":
* **Dissociation:** `diss(A>B) = P(B lost | A kept)` on non-identical rows.
* **The floor:** `floor(A>B) = P(B lost | A kept)` on identical rows, pooled over programs.
* **The excess:** `excess(A>B) = diss(A>B) − floor(A>B)`.

**Interval:** a program-cluster bootstrap (2,000 draws, seed 250), resampling programs and recomputing both rates.

**Co-variation:** phi(A, B) on non-identical rows, against a within-program shuffle of B's states (200 draws, seed 251).

## E. Predictions
**Primary**, Holm-corrected over the three pairs:
* **D1 (comments against code text):** the excess's 95% lower bound is above 0 in **both** directions.
* **D2 (comments against names):** the same.
* **D3 (fields against comments):** the same.

**Testability:** each direction needs at least 20 rows with A kept on non-identical rows, and the floor at least 50 identical rows with A kept; otherwise that pair is untestable.

**Descriptive:**
* the full matrix of excesses over all pairs of N, T, B, C, V and F;
* phi against its null;
* the same 2×2 counts on E24's cohorts at each snapshot (dissociation over time);
* by class.

## F. Limits
* **Selection:** rows exist only where g\* exists. Leave-pair-out anchoring reduces self-certification but keeps the selection.
* **Identical rows** come from close forks only, so the floor is measured there and assumed elsewhere.
* **D2 may be untestable:** names are rarely lost on rows that other layers anchor.
* **Not blind:** the dissociation examples above are known.

## G. Order of work
1. Reviews, reconciliation, registration.
2. Freeze the code: V and F states at g\*, the identical-row test, the measures. Smoke test with counts only: identical rows, rows per pair.
3. Run.
4. Report.
