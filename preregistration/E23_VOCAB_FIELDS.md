# DOOM-E23 (DRAFT v1, 2026-11-29): call vocabulary and fields touched as identity layers

**Status: DRAFT, unregistered.** It needs two independent design reviews and a dated reconciliation before registration. Nothing in this design is run before registration.
* **Builds on E22:** `preregistration/E22_LAYER_MONITOR.md`, its Amendment 1, and the comment-arm code `measure/e22_comments.py`.
* **Framework:** `docs/notes/FUNCTION_IDENTITY_LAYERS.md` (PR #18).

## A. Why, and what is already known (disclosure)
E22 showed that comments are a separate identity layer: more durable than code text and body shape, less durable than names. An exploratory function-level check (`followups/literal-survival/FINDING.md` on PR #18, run once, no decoy cutoff, plain Jaccard at least 0.5) found two more candidate layers:
* **Call vocabulary,** the stemmed names of a function's callees, from the scan's `calls_out_to`. Reciprocal best-hit pairs, at the share whose names agree:
  * C forks: 146 to 243 pairs at 0.92 to 0.97;
  * gore 164 at 0.99, Mocha 153 at 0.95, Kocoa 124 at 0.94, dartdoom 107 at 0.98, managed-doom 48 at 0.88, doom-scheme 26 at 0.92;
  * controls: 0 to 5 false pairs.
* **Fields touched,** the identifiers after `->` or `.` that are not calls:
  * C forks: 194 to 246 pairs at 0.92 to 0.99;
  * dartdoom 133 at 0.93, Mocha 136 at 0.85, Kocoa 80 at 0.85, managed-doom 56 at 0.70;
  * gore 0 and doom-scheme 2;
  * room4doom, a from-scratch rewrite: 82 at 0.56;
  * controls: 0 to 5.

These numbers are known, so predictions that follow from them are labelled **checks**. Everything in E7 to E22 is known to the author.

## B. Questions
1. Matched on call vocabulary alone, or on fields alone, how precisely do linuxdoom's functions find their counterparts, and where do these layers reach that comments and code cannot?
2. Is the fields layer kept by a from-scratch rewrite (room4doom) that shares no code with DOOM, as the data-model reading of the exploratory result suggests?
3. Where do the two layers sit in E22's stability order (name, comments, code text, body shape), measured at E22's chosen partners?

## C. Programs, classes, pins
* **Programs:** E22's 36, the same classes and the same pins (engine `704cb35f0` scans; E7 source clones).
* **Eligibility:** functions of at least 6 lines on both sides.
* **chocolate-doom:** the development port, excluded from predictions.

## D. Layer extraction (method fixed now)
**Call vocabulary, V(f):**
* the set of `name_stem(c)` (E22 Amendment 1 stem) over the callee names in the scan's `calls_out_to` for f;
* the empty and `None` stems are dropped; f's own stem is dropped, so self-recursion does not count;
* V is **observable** if it has at least 2 distinct stems.

**Fields touched, F(f):**
* the set of identifiers that follow `->` or `.` and are not followed by `(`. They are taken from f's body after comments and string literals are removed (E22's `strip_comments`), lowercased, alphanumerics only;
* one-character names are dropped;
* F is **observable** if it has at least 2 distinct fields.
* **No language-specific renaming rule is applied.** This is a stated limit: Go code that capitalises exported fields, and Scheme, which has no dot access, are expected to be largely unobservable or unmatched.

**Common items:** no stoplist. Common callees (`I_Error`, `Z_Malloc`) and common fields (`x`, `y`, `type`) are down-weighted by IDF.

## E. Matching (the E22 comment-arm machinery, unchanged except for the documents)
* **Documents:** each function's set, as space-joined tokens.
* **Scoring:** binary TF-IDF cosine: each token counted once, the comment arm's smoothed IDF, fitted on the pair's documents and frozen; rows L2-normalised.
* **Pairs:** reciprocal best hits, one to one; an exact tie emits nothing ("ambiguous"); ties in emission order are broken by cosine, then size ratio, then scan order.
* **Decoys:** K = 25 decoy references (seeds 230 to 254). Each linuxdoom function's set keeps its size, and the items are redistributed among the observable functions of the **same source file**. Files with one observable function give a decoy equal to the real set, which is conservative and is counted.
* **Cutoff:** the pooled q-value of E7 Amendment 2, `(1 + Σ_k n_d,k(c)) / (K · n_t(c))`, made monotone; the cutoff is the smallest cosine with q at most 0.01. If none qualifies, that layer emits nothing for that program. A descriptive sweep at q {0.001, 0.05, 0.10} is reported.
* **Entrapment:** quake and quake2 functions are added to the reference set. Hits on them are false, and the rate is reported per program.

## F. Truth and audit (none used by the matcher)
* **Name truth:** E22 Amendment 1's `name_hyb` (primary) and the registered E12 key (reported beside it).
  * Both are lower bounds for renamed ports.
  * Call vocabulary is built from callee **names**, so name-key precision for V is **not independent** of names. The audit is the independent check.
* **Blind audit:** E22's audit protocol (two model readers, Claude and Gemini; code only; comments removed; every identifier masked with per-side placeholders, so neither callee names nor field names are visible; bodies cut at 80 lines). The `->` masking defect found in E22 is fixed: `-` is no longer an identifier character.
  * **Which programs:** for each layer, every TR program and room4doom with at least 30 emitted pairs.
  * **Items per program, up to 40:**
    * 24 pairs that disagree with `name_hyb`, or have no name partner;
    * 8 pairs that agree;
    * 8 same-file decoys.
  * **Scoring:** stratum-weighted audited precision (E22 rule A-1); confirmed means both readers say SAME; kappa is reported.

## G. Predictions (before any registered run; chocolate-doom excluded)
**Checks (follow from the exploratory run; reported, not primary):**
* **K1:** `name_hyb` precision at least 0.90 for both layers on each VF program with at least 50 emitted pairs.
* **K2:** both layers emit at most 1 false pair per 1,000 eligible functions on each unrelated program (nginx, leveldb, curl, libuv, lua).
* **K3:** the fields layer emits fewer than 30 pairs on gore and doom-scheme.

**Primary:**
* **V1 (call vocabulary across languages):** audited precision at least 0.85 on each of mochadoom, kocoa-doom, gore and managed-doom that emits at least 30 V pairs. V1 fails if fewer than 3 of the 4 are scorable.
* **F1 (fields across languages):** audited precision at least 0.85 on each of mochadoom, kocoa-doom and dartdoom that emits at least 30 F pairs. F1 fails if fewer than 2 of the 3 are scorable.
* **R1 (the data model survives a from-scratch rewrite):** on room4doom, the fields layer emits at least 30 pairs at the registered cutoff, with audited precision at least 0.50. The bar is low because R1 asks whether the data model is kept at all, not whether matching is accurate.
* **C1 (controls):**
  * both layers at most 1 false pair per 1,000 eligible functions on UN, helion and rust-doom;
  * at most 5 per 1,000 on quake and quake2;
  * Quake entrapment at most 1% of emitted pairs on every SL and TR program.

**Descriptive (no threshold):**
* **The stability order at E22's chosen partners:** for each E22 strict row, using both keys and E22's own g\*, whether V and F are kept. Kept means the layer's cosine at (f, g\*) is at or above the program's E23 cutoff. Reported beside E22's name, comment, code text and body shape retention, by class.
* **Overlap between the layers:** the share of V pairs that are also F pairs, and of each that are also E22 comment pairs.
* **Name disagreements confirmed by the audit:** pairs where the layer reaches functions that the name key misses.

Counts, not tests, so no multiplicity correction. Failed predictions are reported as failed, and unscorable ones as unscorable.

## H. Limits
* **V is partly a name layer:** it is built from the neighbours' names. Its precision against names is not independent evidence, and only the audit is.
* **F depends on language field-naming conventions,** and no normalisation is fitted.
* **Call graph gaps:** the scanner's call extraction misses function-pointer calls (E13) and varies by language, so V inherits those gaps.
* **One reference** (linuxdoom). Model readers only (E22's human check could not tell decoys apart).
* **Not blind:** the exploratory results are known.

## I. Order of work (fixed)
1. Two reviews, reconciliation, registration.
2. Freeze the extraction, matching and scoring code. Smoke test on chocolate-doom, reporting counts only: observable functions per layer per side.
3. Run both layers on all programs, plus entrapment.
4. Commit the audit sampler and scoring before any rating. Run the audit.
5. Run the descriptive stability-order step on E22's g\*.
6. Write the report.
