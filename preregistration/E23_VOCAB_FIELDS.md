# DOOM-E23: call vocabulary and fields touched as identity layers

**Status: RECONCILED (v2, 2026-11-29); becomes REGISTERED by the commit that adds this file in this form, before any extraction code is written.**
* **Reviews:** v1 had two independent reviews, a Claude subagent (`results/e23/E23_review_claude.md`) and Gemini `gemini-4-neon-high` (`results/e23/E23_review_gemini.md`), reconciled in section K.
* **Builds on E22:** `preregistration/E22_LAYER_MONITOR.md`, Amendment 1, and `measure/e22_comments.py`.
* **Framework:** `docs/notes/FUNCTION_IDENTITY_LAYERS.md` (PR #18).

## A. Why, and what is already known (disclosure)
E22 showed that comments are a separate identity layer: more durable than code text and body shape, less durable than names. An exploratory function-level check (`followups/literal-survival/FINDING.md` on PR #18, run once, no decoy cutoff, plain Jaccard at least 0.5, extraction rules cruder than below) found two more candidate layers:
* **Call vocabulary,** the stemmed callee names. Pairs, at the share whose names agree:
  * C forks: 146 to 243 at 0.92 to 0.97;
  * gore 164 at 0.99, Mocha 153 at 0.95, Kocoa 124 at 0.94, dartdoom 107 at 0.98, managed-doom 48 at 0.88, doom-scheme 26 at 0.92;
  * controls: 0 to 5.
* **Fields touched:**
  * C forks: 194 to 246 at 0.92 to 0.99;
  * dartdoom 133 at 0.93, Mocha 136 at 0.85, Kocoa 80 at 0.85, managed-doom 56 at 0.70;
  * gore 0, doom-scheme 2;
  * room4doom 82 at 0.56;
  * controls: 0 to 5.

Also known, and pre-stated as expectations rather than tests:
* **doom-ios contains Quake console code** (`cvar.c`, `cmd.c`). E22's entrapment was 2.6% there.
* **Mocha's repository vendors C files** (E22: 21 comment pairs in them).
* **gore is ccgo output, and its fields carry an `F` prefix** (`mo.Fmomx`), so fields are expected to fail there.
* **room4doom is not a clean-room rewrite.** E22 found 23 comment pairs (audited 0.91) and about 10% of linuxdoom's comment paragraphs in it.

Everything in E7 to E22 is known to the author.

## B. Questions
1. Matched on call vocabulary alone, or on fields alone, how precisely do linuxdoom's functions find their counterparts, and how far into translations do these layers reach?
2. In room4doom, a rewrite with new code but carried comments, are routines found through fields?
3. Where do the two layers sit in E22's stability order at E22's chosen partners, and how much of call vocabulary is the name layer of the neighbourhood?

## C. Programs, classes, pins
* **Programs:** E22's 36 programs, pins and classes.
* **Rewrites are their own class (RW: room4doom, helion, rust-doom),** reported descriptively and not counted as false pairs. The **false-pair controls** are the unrelated programs (UN: nginx, leveldb, curl, libuv, lua) and id's Quake engines (SA: quake, quake2).
* **Same-language (SL):** VF + BF + RA as in E22. **Translations (TR):** gore, doom-scheme, dartdoom, mochadoom, kocoa-doom, managed-doom.
* **chocolate-doom** is excluded from predictions.
* **Eligibility:** functions of at least 6 lines on both sides.
* **Test code excluded on both sides:** files whose path contains a `test`, `tests`, `spec` or `Test` component, or whose name matches `*Test*`, `*_test.*` or `test_*`. Counts are reported.
* **Mocha:** primary analysis on its non-C files only (port files ending `.c` or `.h` excluded). Mocha with all files is a sensitivity analysis.

## D. Layer extraction (code frozen with fixture tests before any run)
**Shared preprocessing:**
* **Comments** are removed with E22's comment stripper.
* **String literals** are removed with a per-language string stripper:
  * double quotes in every language;
  * single quotes in C, C++, Java, C#, Kotlin (character literals), Dart, Python and JavaScript;
  * Go backticks;
  * Rust lifetimes (`'a`) are not strings.
* **Ownership:** each token belongs to the **innermost** scanned function span that contains it.

**Call vocabulary, V(f).** Callee names come from the scan's `calls_out_to` for f.
* **Mapping:** each callee is mapped by `name_stem` (E22 Amendment 1).
* **Dropped:**
  * stems under 2 characters;
  * f's own stem, and on the port side g's own stem;
  * a fixed list of language built-ins and conversions: `int int8 int16 int32 int64 uint uint8 uint16 uint32 uint64 uintptr float32 float64 byte rune string len cap make append new delete panic copy some none ok err unwrap clone into from tostring toint tolong tofloat todouble ordinal valueof equals hashcode assert assertequal assertequals areequal asserteq should`.
* **The stem collision is a limit:** `name_stem` merges subsystem prefixes of callees (`M_LoadGame` and `G_LoadGame` both become `loadgame`; the 10 `*_Init` functions become `init`). IDF down-weights the common ones. The number of merged linuxdoom callee groups is reported.

**Fields touched, F(f).**
* **Accesses:**
  * `a->b` in C and C++ files only;
  * `a.b` in all languages;
  * Kotlin and C# `a?.b`.
* **Kept** if all of these hold:
  * the receiver token `a` is an identifier, `this`, `self` or a closing bracket/parenthesis, and it does **not** start with an uppercase letter. Uppercase receivers are type, namespace and enum qualifiers (`Tables.x`, `Fixed.Zero`, `mobjtype_t.MT_PLAYER`);
  * `b` starts with a letter, is **not ALL_CAPS** (2 or more characters, all capitals, digits and `_`), and is not followed by `(`, `<`, `::` or `.`(`. That excludes calls, generic calls and method references;
  * the `.` is not part of `..` or `...`, and is not preceded by a digit (float literals such as `0.15F`);
  * `b` is not one of `class`, `java`, `kotlin`.
* **Normalisation:** `b` is lowercased, alphanumerics only. One-character fields (`x`, `y`, `z`) are **kept**, and IDF handles them.
* **Not applied:** no language-specific renaming. **Sensitivity (fixed now):** in Go files, a leading `F` before an uppercase letter is stripped (`Fmomx` → `momx`). It is never primary.
* **Scheme** has no dot access and is expected to be unobservable.

**Observability:**
* a layer is **observable** for a function if its set has at least **3** distinct items;
* the 2-item sets are a sensitivity analysis;
* a layer is **scored** for a program only if at least 100 port functions are observable, otherwise unscorable.

**Fixture tests (must pass before the freeze):**
* **Rust:**
  * `fn f(&self) -> bool` gives no field;
  * `self.momx` gives `momx`;
  * `a..len` gives none;
  * `.collect::<Vec<_>>()` gives none.
* **Kotlin:**
  * `when (x) { A -> b }` gives none;
  * `mo?.momx` gives `momx`;
  * `MobjInfo.MT_TROOP` gives none.
* **Java:**
  * `Tables.finesine` gives none;
  * `mo.momx` gives `momx`;
  * `x.ordinal()` gives none.
* **C#:**
  * `0.15F` gives none;
  * `mobj.MomX` gives `momx`;
  * `Fixed.Zero` gives none.
* **C:**
  * `mo->momx` gives `momx`;
  * `sec.floorheight` gives `floorheight`.
* **Go:** `mo.Fmomx` gives `fmomx` (primary) and `momx` (sensitivity).

**Extraction-precision check (before the run, reported, not a gate):**
* **Sample:** 50 extracted field tokens and 50 callee stems per language, drawn with seed 231.
* **Rating:** labelled by one model reader (true field or callee, or not).
* **Report:** the share labelled wrong.

## E. Matching
**Documents:** each function's set, as space-joined distinct tokens. The code asserts every document is a set.

**Scoring:**
* binary TF-IDF cosine: each token counted once; smoothed IDF as in E22; fitted on the pair's documents and frozen; decoys are scored with the same IDF.
* **Emission needs at least 2 shared items** between f and g, so a single shared item can never emit.

**Pairs:**
* reciprocal best hits, one to one; an exact best tie emits nothing ("ambiguous", counted);
* emission order: cosine, then size ratio, then scan order;
* **the margin** between best and second-best cosine on each side is reported per pair.

**Decoys (K = 25, seeds 230 to 254):**
* **Size and distinctness:** each linuxdoom function's set keeps its size, and its items are drawn **without replacement** (all distinct) from the item pool of its **subsystem**: the linuxdoom file-name prefix before `_` (`p`, `r`, `g`, `m`, `s`, `i`, `w`, `z`, `hu`, `st`, `am`, `wi`, `d`, `f`, `v`), with others pooled as `other`. Items are drawn at the pool's frequencies.
* **Small pools:** if a pool has fewer distinct items than the set needs, the shortfall is drawn from the program-wide pool.
* **No verbatim copies:** a real set is never copied, because a draw identical to the real set is redrawn.

**Cutoff:**
* the E7 Amendment 2 pooled q-value `(1 + Σ_k n_d,k(c)) / (K · n_t(c))`, made monotone; the smallest cosine with q at most 0.01;
* if none qualifies, the layer emits nothing for the program, and it is reported as unscorable;
* **reported beside it:**
  * the descriptive sweep at q {0.001, 0.05, 0.10};
  * emitted pairs and name precision **by set size** (3, 4 to 5, 6 and more), plus the 2-item sensitivity.

**Entrapment:**
* quake and quake2 documents are added to the reference set, and IDF is refitted including them (as E22 D-3, using the main cutoff);
* hits on Quake are false;
* a rate is reported only for programs with at least 30 emitted pairs.

## F. Truth and audit (none used by the matcher)
**Name truth:** `name_hyb` (primary) and the E12 key (beside it).
* Both are lower bounds for renamed ports.
* **Call vocabulary is built from callee names, so name precision for V is not independent evidence.** Only the audit is.

**Blind audit:** E22's protocol, with these changes:
* **Masking:**
  * `->` is tokenised separately, fixing the E22 defect;
  * `-` stays inside identifiers only in Lisp and Scheme;
  * every identifier of 2 or more characters is masked;
  * bodies are cut at 80 lines.
* **Who is audited:** each layer, in every TR program and room4doom with at least 30 emitted pairs.
* **Items per program, 40:**
  * 32 emitted pairs, split between the name-disagree and name-agree strata in proportion to their shares of emitted pairs, with a floor of `min(8, stratum size)` per stratum;
  * 8 same-file decoys.
* **Validity gate:** if more than 2 of the 8 decoys are confirmed, that program's audit is invalid and reported as such.
* **Scoring:**
  * audited precision is stratum-weighted (E22 rule A-1), with Wilson intervals per stratum;
  * confirmed means both readers say SAME; undecidable items are excluded;
  * kappa is reported;
  * an audited precision is scorable only if at least 25 emitted items are rated without an undecidable.

## G. Predictions (before any registered run; chocolate-doom excluded)
**Checks (follow from the exploratory run; reported, not primary):**
* **K1:** `name_hyb` precision at least 0.90 for both layers on each VF program with at least 50 emitted pairs.
* **K2:** both layers emit at most 1 false pair per 1,000 eligible port functions on each UN program.
* **K3:** fields are unscorable or emit fewer than 30 pairs on gore (ccgo `F` prefix) and doom-scheme (no dot access).

**Primary:**
* **V1 (call vocabulary across languages):**
  * audited precision at least 0.85 on **every** TR program that is scorable for V (at least 30 emitted, audit scorable, decoy gate passed);
  * V1 fails if fewer than 3 TR programs are scorable;
  * Mocha is scored on its non-C files.
* **F1 (fields across languages):**
  * the same rule for F on every scorable TR program;
  * F1 fails if fewer than 2 are scorable.
* **R1 (routines found through fields in a rewrite that carried comments):** on room4doom, F emits at least 30 pairs with audited precision at least 0.50. helion and rust-doom are reported descriptively for both layers, with no threshold.
* **C1 (false-pair controls):**
  * both layers at most 1 false pair per 1,000 eligible port functions on each UN program;
  * at most 5 per 1,000 on quake and quake2;
  * Quake entrapment at most 1% of emitted pairs on every SL and TR program with at least 30 emitted pairs, **except doom-ios**. doom-ios is expected above 1% because of its shared Quake code, and is reported separately.

**Descriptive (no threshold):**
* **The stability order at E22's chosen partner g\*:** V and F are evaluated at g\*. Kept means cosine at or above the program's E23 cutoff, with at least 2 shared items. Unobservable means a set under 3 items, or an empty cutoff. Reported:
  * by class, beside E22's retention;
  * **for SL on rows whose g\* nominators exclude N (primary), and on all rows as a sensitivity**;
  * with E22's shuffled-anchor and same-file-neighbour nulls.
* **Overlap:**
  * V and F pairs that are also E22 comment pairs;
  * V pairs whose g\* rows were W_N-kept in E22, to show how much of V is name-anchored wiring.
* **Name disagreements confirmed by the audit:** the only basis for any "reaches where names cannot" statement.
* **Sensitivities:** 2-item sets; Mocha with all files; the Go `F`-strip; mood and puredoom de-duplicated.

Counts, not tests, so no multiplicity correction. Failed predictions are reported as failed, and unscorable ones as unscorable.

## H. Limits
* **V is partly a name layer:** it is built from neighbours' names and shares the stem rule with `name_hyb`. Its name precision is not evidence; the audit is.
* **F depends on language field conventions.** No renaming normalisation is fitted beyond the Go sensitivity.
* **The call extraction varies by language** and misses function-pointer calls (E13).
* **One reference** (linuxdoom). Model readers only (E22's human check could not tell decoys apart).
* **Not blind:** the exploratory results are known.

## I. Order of work (fixed)
1. Register (this commit).
2. Write the extraction code with fixture tests, matching and scoring. Run the fixtures. Freeze by commit.
3. Run the extraction-precision check and report it. Smoke test on chocolate-doom, reporting counts only: observable functions per layer per side, top callees and fields, test files excluded, and merged callee groups.
4. Run both layers on all programs, plus entrapment.
5. Commit the audit sampler and scoring before any rating. Run the audit.
6. Run the descriptive stability-order step.
7. Write the report.

## K. Reconciliation of the two reviews (2026-11-29)
**Both reviews found (adopted):**
* **Decoys (Claude 3 and 4, Gemini 1).** Decoys could repeat items and shrink sets; single-function files were copied verbatim; and siblings were not modelled. Now: draws without replacement from subsystem pools, a program-wide fallback, no verbatim copies, and a set assertion.
* **Small sets (Claude 4, Gemini 2).** Two-item sets reached cosine 1.0, and one shared item could emit. Now: at least 3 items to be observable, at least 2 shared items to emit, reporting by set size, and 2-item sets as a sensitivity.
* **Field extraction (Claude 2, Gemini 3):**
  * Rust return types, Kotlin arrows, enum and type qualifiers, generic calls, float literals and ranges are excluded;
  * `->` is used in C and C++ only;
  * string stripping is per language;
  * fixture tests and an extraction-precision check are added.
* **Rewrites contradicted the controls (Claude 1, Gemini 4).** Rewrites are now their own descriptive class; the false-pair controls are UN and Quake; and R1 is reframed around room4doom as a rewrite that carried comments.
* **Known outcomes (Claude 6, Gemini 4).** doom-ios is excluded from entrapment with a stated expectation, Mocha's vendored C is excluded, and the gore cause is corrected (ccgo `F` prefix).
* **Noisy call lists (Claude 8, Gemini 6).** Built-ins and conversions are dropped, test code is excluded, stems under 2 characters are dropped, collisions are reported, and g's own stem is dropped too.
* **V and names (Claude 5, Gemini 7).** V's name precision is declared not to be evidence; the stability order is run on rows without N; and the overlap with W_N is reported.
* **Audit (Claude 9, Gemini 5).** Proportional allocation with floors, a decoy validity gate, Wilson intervals, a minimum of rated items, and the masking fixes.
* **Denominators and intervals (Claude 13, Gemini 8).** Pinned denominators, a minimum emitted count for entrapment, the entrapment IDF rule, and de-duplication sensitivities.

**Adopted from Gemini only:**
* V1 and F1 score **every** scorable TR program, not a chosen subset.
* Subsystem pooling for small files.

**Adopted from Claude only:**
* The minimum of 100 observable port functions per layer.
* The margin report.
* Innermost-span ownership.
* The one-character rule made consistent (kept).

**Declined or limited:**
* **Gemini's bipartite degree-preserving swaps for decoys.** Replaced by distinct draws from subsystem pools. These are simpler, and they keep each item's frequency within the pool.
* **Gemini's IDF-mass shrinkage term.** Replaced by the at-least-2-shared-items rule plus the 3-item minimum.
* **Claude's pass on the lower bound of the interval.** Kept the point threshold with a minimum of rated items, and report intervals.
