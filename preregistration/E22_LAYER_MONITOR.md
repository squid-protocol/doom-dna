# DOOM-E22: the layer monitor, an extension of E7 with a comment arm

**Status: RECONCILED (v2, 2026-11-29); becomes REGISTERED by the commit that adds this file in this form, before any comment is attached to a function or any function-level comment score is computed.**
* **Reviews:** two independent design reviews of v1 (a Claude subagent: `results/e22/E22_review_claude.md`; Gemini `gemini-4-neon-high`: `results/e22/E22_review_gemini.md`) are reconciled in §K.
* **v1** is in git history (commit before this one).
* **Framework:** `docs/notes/FUNCTION_IDENTITY_LAYERS.md` (PR #18).

## A. Why, and what is already known (disclosure)
E7 asked which function in a port *is* which function in linuxdoom, and the studies since kept meeting the same wall: no single ground truth, because the kinds of evidence disagree. The framework note recasts that disagreement as information. A function is recognisable by separable **layers**: name, code text, body shape, wiring, role, and comments. Each layer is erased by a different kind of change. E22 stops asking "is it a twin?" and instead **records, for every linuxdoom function in every program, which layers kept their state at one chosen partner, which changed, which conflict, and which cannot be observed.** A divergence is an observation, not a failure of the method.

Known before this design, and so the hypotheses are informed, not blind:
* **Paragraph-level survival is already measured** (`followups/comment-survival/FINDING.md`, exploratory, run once). Share of linuxdoom's comment paragraphs found word for word:
  * C forks 78% to 81%; Boom family 56% to 63%;
  * Mocha 70%, Kocoa 66%, gore 49%, doom-scheme 45%, managed-doom 24%, dartdoom 1.7%;
  * room4doom 9.6%; Quake engines under 1%; unrelated programs 0.0%.
* An older comment-only matcher (`followups/comment-and-temporal-evidence/FINDING.md`, before E7's corrections, identifiers not masked) reported 92% to 99% precision on several ports.
* Everything in E7 to E21 is known to the author: E12's per-layer precision (code rungs about 0 on the C# and Kotlin ports), E19's finding that the families co-vary, and E20's swap results. Predictions that follow from this are labelled **checks** (§F), not primary tests.

## B. Questions
1. **Comment arm:** matched on comments alone, with identifiers masked, how many linuxdoom functions find their counterpart, how precisely, and where do comments find counterparts that the code-based layers cannot?
2. **Layer monitor:** at one chosen partner per (linuxdoom function, program), which layers are kept, changed, in conflict or unobservable? How do the layers co-vary within a program? How do the resulting kinds of pair distribute across program classes?

## C. Programs, classes and pins (fixed now)
* **Reference:** linuxdoom 1.10 (clone `a77dfb9`), 783 scanned functions.
* **Engine:** `704cb35f0` scans; function spans are `start_line` and `loc`, and `start_line + loc - 1` is the last line (checked on linuxdoom by the Claude review).
* **Sources:** at the E7 pins (`manifest/RUN_PINS.json`, clones in `doom-e7-work/repos`).
* **helion:** pinned to its checkout `0e5a78f`. It is not in E12, so it is in the comment arm only.
* **Reused as committed:** E12's pair lists, the E7/E12 name key, and the E9 text arbiter's tokenizer.
* **Eligibility:** functions of at least 6 lines on both sides, as in E12.

| class | programs |
|---|---|
| vanilla forks (VF) | doomgeneric, sdl-doom, doom-ascii, doom-wasm, puredoom, mood, fastdoom, doom-ios, crispy-doom, inter-doom |
| Boom family (BF) | prboom-plus, woof, nugget-doom, dsda-doom |
| re-architected C/C++ (RA) | doomretro, eternity, odamex, edge-classic, srb2 |
| translations (TR) | gore, doom-scheme, dartdoom, mochadoom, kocoa-doom, managed-doom |
| from-scratch rewrites (RW) | room4doom, rust-doom; helion (comment arm only) |
| unrelated (UN) | nginx, leveldb, curl, libuv, lua |
| same authors, different code (SA) | quake, quake2 |
| development port, excluded from every prediction | chocolate-doom |

Same-language (SL) = VF + BF + RA (19 programs). mood vendors linuxdoom, and puredoom is 99% internal duplicates (E7). Both get a de-duplicated sensitivity analysis.

## D. Comment arm (method fixed now; code frozen before any score)
**Extraction:**
* Per-language syntax as in the exploratory extractor, with these fixes before freezing:
  * string literals are skipped for the `;` and `--` syntaxes too;
  * Rust lifetimes (`'a`) are not treated as strings;
  * the boilerplate expression is applied to each **comment block** before it is split into lines.
* A line is dropped if it is a **banner**: it repeats in 3 or more files, or in 3 or more functions, of the same program. The function rule covers single-file programs such as gore.
* **Code-like lines:** a line is code-like if it contains at least 2 of `;` `{` `}` `=` `#define`, plus `(` `)` for non-Lisp languages, and at most 50% of its characters are alphabetic word characters. Code-like lines are excluded from the primary run and kept in a sensitivity run.

**Attachment:**
* **Header comment:** the last contiguous comment block whose last line is at most 2 lines above `start_line`. No code or declaration line may lie between it and `start_line`, and it must not overlap any scanned function of any size. The same rule applies to the first function in a file.
* **File-level blocks are never attached.** A block is file-level if it starts in the first 3 lines of the file or matches the boilerplate expression.
* **Body comments:** comment lines inside the function's span. Each belongs to the **innermost** scanned span that contains it.
* **Ineligible functions:** comments attached to functions under 6 lines are dropped and counted.
* **Sensitivity:** the v1 full-gap header rule.
* The scanner's `docstring` and `has_header_comment` columns are not used: both are wrong on linuxdoom.

**Masking (primary), applied to the original text before lowercasing:**
1. Remove every whole token equal to a function name in either program's scan (case-sensitive).
2. Remove every snake_case, camelCase, kebab-case or ALL_CAPS token of at least 3 characters.
3. Remove a plain lowercase token only if it equals a function or field name of at least 4 characters in either program, **and** it does not occur in the comments of the unrelated controls (curl, nginx, leveldb, libuv, lua). The controls stand in for ordinary English usage. This rule is fixed now and uses no outcome.

**Masking sensitivities:**
* **Unmasked:** shows how much of the result is the name layer in disguise.
* **Stricter:** also drops the subwords of f's name and of its candidate partner's name, e.g. "explode" and "missile" for `P_ExplodeMissile`.

**Document:** the header and body comments of one function, after exclusions and masking, lowercased, words only. A function's comment layer is **unobservable** if its document has fewer than 4 words. The share of unobservable functions is reported per program and per side.

**Leak classes:** each linuxdoom comment line is labelled:
* prose;
* mentions a function name (before masking);
* code-like.

The smoke test on chocolate-doom validates the code-like rule by counts per class only. Precision is reported by leak class.

**Scoring:**
* TF-IDF word cosine: term weight `1 + log(tf)`, smoothed IDF `log((1 + n) / (1 + df)) + 1`, rows L2-normalised.
* IDF is fitted once per pair on the port's documents plus the real reference documents, and frozen. Decoys are scored with that same IDF.

**Pairs:**
* Reciprocal best hits, one to one.
* A function whose best cosine is tied exactly between two or more candidates emits nothing; this is reported as "ambiguous".
* Otherwise, ties in emission order are broken by cosine, then by the size ratio closest to 1, then by scan order.

**Decoys and cutoff:** K = 25 decoy references (seeds 220 to 244).
* **Decoy construction:** each decoy keeps every linuxdoom comment document's length and term counts, but redistributes words among the documents of the **same source file** (a permutation of tokens within the file). Topic vocabulary is kept and function identity is broken.
* **Matching:** decoys go through the identical reciprocal-best-hit procedure against the port.
* **Cutoff formula:** `q(c) = (1 + Σ_k n_d,k(c)) / (K · n_t(c))`, made monotone over c (a q-value). The cutoff is the smallest cosine with q at most 0.01. If none qualifies, the comment layer emits 0 pairs for that program.
* **Sweep:** a descriptive sweep reports q at most {0.001, 0.05, 0.10}; nothing is selected from it.

**Entrapment check:** quake and quake2 comment documents are added to the reference set in a separate run. Any emitted pair whose reference side is a Quake function is false. The entrapment rate is reported per port.

**Truth (none used by the matcher):**
* **Name key:** the E12 key, a lower bound. It undercounts renamed ports (Mocha about 0.18 true against 0.03 by key, E12). In rewrites it is the misleading layer, so it is not truth there.
* **Same-language programs:** the E9 text arbiter.
* **Audit:** the blind audit below.

**Audit:** for each TR program and room4doom, up to 40 items, drawn blind and shuffled:
* 24 emitted pairs where the comment match disagrees with the name key or the name key has no partner;
* 8 emitted pairs that agree with the name key (a calibration check);
* 8 decoy pairs: random same-file non-partners.

The procedure:
* **Readers:** two model readers (Claude, Gemini) see both functions' code with all identifiers masked and all comments removed, so the comment layer cannot vouch for itself.
* **Rubric:** a translation-aware version of E9's: same role and logic despite language.
* **Verdicts:** same, different, or undecidable.
* **Scoring:** a pair is confirmed only if both readers say same. Cohen's kappa is reported. Undecidable items are reported and excluded from audited precision.
* **Sample size:** "up to": if fewer than 24 disagreements exist, all are used.

## E. Layer monitor (method fixed now; code frozen after the comment arm, before the monitor runs)
**Layer evidence at a pair (f, g), each with its own cutoff:**

| layer | evidence | kept if | unobservable when |
|---|---|---|---|
| **N name** | E12 normalised name keys | keys equal | f's key is not unique in linuxdoom |
| **T code text** | arbiter tokenizer, name-masked 4-token shingles, Jaccard **recomputed at (f, g)** (new frozen code) | Jaccard >= 0.6 (the arbiter's "derived" band) | P is cross-language (TR, RW); f or g is unmapped by the arbiter |
| **B body shape** | 37-feature fingerprint distance, linuxdoom-to-P direction | distance within F0's registered cutoff for that program (pooled K = 25, FDR 0.01), or the exact-clone bypass | F0 has no usable cutoff for P (it emits under 5% of eligible functions: gore, doom-scheme, dartdoom, and any other program where this holds) |
| **W wiring** | share of f's callers and callees whose **neighbour anchors** (below) are callers or callees of g, directions kept | strictly above the 95th percentile of the same quantity under directed degree-preserving rewiring of P's call graph (in and out degree kept; 10 swaps per edge); linuxdoom's graph fixed; null pooled per program within f's degree bin (quartiles) | f has fewer than 3 anchored neighbours |
| **C comments** | comment cosine (§D) | at or above P's §D cutoff | f's document has fewer than 4 words, or P's comment cutoff is empty |

**Neighbour anchors for W:**
* **Primary:** consensus of B and C (both pass and agree on the same partner) or T at Jaccard >= 0.9. No N, no W.
* **Sensitivity:** N is added.

**Rewiring draws:** 100 for programs up to 3,000 functions, 25 above (the compute limit), seed 222.

**The chosen partner g\* (one per (f, P)):**
* **Nominators:** each of N, T, B and C nominates its own best partner for f, but only if that partner passes the layer's cutoff. A duplicate name key nominates the holder with the size ratio closest to 1, then the first in scan order. W never nominates.
* **Choosing g\*:** g\* is the partner nominated by the most layers. A tie between different partners makes the row **ambiguous**. No nominator makes it **unanchored**. A row with only one nominating layer is flagged **single-layer**, with that layer named.
* **States at g\*:**
  * **kept:** the layer's evidence passes at g\*.
  * **changed:** the layer is observable and fails at g\*.
  * **conflict:** the layer passes its cutoff at a different partner g' ≠ g\*.
  * **unobservable:** as in the table.

**Retention and co-variation use strict leave-one-layer-out rows.** For layer L, a row counts only if g\* is nominated by at least 2 layers other than L, all passing their cutoffs. No layer certifies itself, and a layer that was the only nominator is never counted as "kept" at its own pick. Every retention figure is also given per **anchor source**: which layers nominated g\*.

**Kinds of pair, assigned at g\* by the first matching rule:**
1. **Full twin:** at least 3 observable layers, all kept.
2. **Annotated namesake:** N and C kept; every other observable layer changed or unobservable; at least one of T, B or W observable and changed.
3. **Namesake:** N kept; every other observable layer changed or unobservable; at least one other layer observable and changed.
4. **Disguised copy:** N changed; T or B kept.
5. **Translated twin:** P in TR; N kept; W kept; at least one of B or C changed or unobservable.
6. **Reshaped twin:** N kept; B kept; W changed.
7. **Other:** any remaining row with at least 2 observable layers.
8. **Too thin:** a row with fewer than 2 observable layers.

Ambiguous and unanchored rows are counted, not given a kind. Single-layer rows are given a kind and reported separately.

**Role layer:** not in E22. Linuxdoom has no demo harness. A later arm can repeat the monitor with chocolate-doom as reference and add call counts and lesions (E17, E19).

## F. Predictions (before any function-level comment score; chocolate-doom excluded)
**Checks (follow from known data; reported, not primary):**
* **K1:** comment-arm name-key precision at least 0.90 on each VF program with at least 50 emitted pairs.
* **K2:** at most 1 false pair per 1,000 eligible port functions on UN.
* **K3:** room4doom emits at least 20 comment pairs, and F0 and gated E3c attach none of its functions.

**Primary:**
* **P1 (translations are matched precisely by comments):** audited precision at least 0.85 on each of mochadoom, kocoa-doom and gore that emits at least 30 comment pairs. A program emitting fewer than 30 is unscorable and reported. P1 fails if fewer than 2 of the 3 are scorable. Name-key precision is reported alongside and does not decide P1.
* **P2 (comments reach where code cannot):**
  * **Prediction:** on kocoa-doom and managed-doom, comment recall exceeds by at least 0.20 the highest full-list recall among E12 rungs F0, F1c, G2, S and E3c that have name-key precision at least 0.5.
  * **Recall:** the share of name-key pairs with an observable comment on both sides that the comment arm emits.
  * **Scorable only if** there are at least 20 such pairs.
  * **No comparator:** if no rung meets the precision floor, the comparator recall is 0.
  * **Check first:** the full E12 lists must not be truncated at N = 250. If they are, the comparison is made at each rung's longest committed list, and this is reported.
  * **Known:** since code rungs are about 0 on these ports, P2 is largely "comment recall at least 0.20". The masking and attachment rules are what is new.
* **P3 (controls stay clean):**
  * **UN, helion and rust-doom:** at most 1 false pair per 1,000 eligible port functions.
  * **quake, quake2:** at most 5 per 1,000.
  * **Entrapment:** at most 1% of emitted pairs on every SL and TR program.
  * Rates per 1,000 linuxdoom functions are reported too.
* **P4 (masking does not carry the result):** on the VF programs and on mochadoom, kocoa-doom and gore, masking lowers name-key precision by at most 0.05 **and** keeps at least 70% of the unmasked run's emitted pairs. Scored per program; P4 holds if it holds on at least 80% of the scorable programs.
* **M1 (comments outlast code shape in translations):**
  * **Rows:** strict leave-one-layer-out rows for C, with at least 30 rows per program (otherwise unscorable).
  * **Part (a):** kept(C) at least 0.20 on each of mochadoom, kocoa-doom and gore.
  * **Part (b):** kept(C) greater than the larger of kept(B) and kept(W) on kocoa-doom and managed-doom, on the rows where all three are observable; the margin is reported with a Wilson interval.
  * M1 needs both parts.
* **M2 (the layers co-vary but are not one layer):**
  * **Correlation:** phi(N, C), computed **within each SL program** on rows whose g\* is nominated by T or B. It is computed only when all four cells have at least 5 rows. The median across scorable programs must be at least 0.20.
  * **Comments where code changed:** the per-program share of rows where C is kept, among rows with T changed and C observable. Its median must be at least 0.20.
  * At least 8 programs must be scorable.

**Descriptive:** the kinds-of-pair distribution per program class; the order in which layers are lost per class; anchor-source tables.

Counts, not tests, so no multiplicity correction is claimed. Failed predictions are reported as failed, and unscorable ones as unscorable.

## G. Controls and nulls
* **Decoys:** the same-file word redistribution of §D, plus the Quake entrapment check.
* **Controls:**
  * unrelated programs: nginx, leveldb, curl, libuv, lua;
  * same authors, different code: quake, quake2;
  * from-scratch rewrites: helion, rust-doom, room4doom.
* **Monitor nulls:**
  1. **Shuffled anchors:** g\* permuted among anchored rows within program and within loc deciles of P, 25 draws, seed 223. This gives the kept share chance would produce for every layer.
  2. **Harder null:** g\* replaced by f's second-most-nominated partner, or else by a same-file neighbour of g\*. This tests whether kept shares are specific to the chosen partner rather than to its file or neighbourhood.
* **Wiring:** the directed rewiring null of §E.

## H. Limits
* **One reference:** linuxdoom, of 783 functions. Functions a port added are outside the monitor.
* **Shared correlation:** the layers co-vary in real ports (E19). Strict leave-one-layer-out rows stop self-certification, not correlation. Anchor-source tables and within-program phi show how much remains.
* **Name key:** a lower bound that undercounts renamed ports, and the misleading layer in rewrites.
* **Masking:** lowercase field names used as English words can survive it.
* **Heuristic rules:** the code-like line rule is a heuristic, checked on chocolate-doom by counts only.
* **Unobservable by construction:** T across languages; B where F0 has no cutoff.
* **Third-party text:** comment text is third-party and stays outside git. Only scores, counts and identifiers are committed.
* **Not blind:** survival rates are known (§A), so the predictions are informed.

## I. Reporting
Per program:
* observable-comment shares per side, dropped and ambiguous counts, and emitted pairs at each cutoff;
* precision against the name key with a Wilson interval and a file-cluster bootstrap (10,000 draws, seed 224); for SL programs, precision against the text arbiter;
* recall among name-key pairs;
* false pairs per 1,000 on controls, and entrapment rates;
* precision by leak class;
* the masking and attachment sensitivities, and the de-duplicated runs for mood and puredoom;
* the audit result with kappa.

For the monitor:
* the state table (kept, changed, conflict, unobservable) per layer and program, with anchor flags and anchor sources;
* strict-row retention with Wilson intervals;
* within-program phi;
* kinds of pair;
* both monitor nulls.

Every prediction is scored exactly as registered.

## J. Order of work (fixed)
1. Register (this commit).
2. Write the extraction, attachment, masking and matching code, then freeze it by commit. Smoke test on chocolate-doom, reporting counts only: documents per side, leak-class counts, the unobservable share. No precision.
3. Run the comment arm on all programs. Run the entrapment check.
4. Write the monitor code (T recomputation, B at the pair, W with its null, g\*, states, kinds), then freeze it by commit. Smoke test on chocolate-doom, counts only.
5. Run the monitor.
6. Run the audit. Its sampler and scoring script are committed before any rating.
7. Write the report.

## K. Reconciliation of the two reviews (2026-11-29)
**Both reviews found (adopted):**
* **Anchor rule (Claude 3, Gemini 1).** v1's leave-one-layer-out anchor read each layer at a different partner, made pure namesakes unobservable and double-counted name and comment agreement. Now: one partner g\* per row, chosen by passing nominators, with conflict, ambiguous, unanchored and single-layer states. Strict leave-one-layer-out rows are used only for retention and co-variation.
* **Wiring (Claude 4, Gemini 2).** W was circular, with undefined neighbour anchors and a coarse tied cutoff. Now: W never nominates; neighbour anchors come from B, C and T without N (N as a sensitivity); at least 3 anchored neighbours; directed degree-preserving null with strict exceedance, pooled within degree bins.
* **Decoys and cutoff (Claude 1, Gemini 3).** The decoys were too weak, and the rule dropped E7 Amendment 2's +1 and q-value. Now: same-file word redistribution, an identical reciprocal-best-hit procedure, the exact formula with monotone q, frozen IDF, empty-cutoff handling, and Quake entrapment.
* **Code text (Claude 2, Gemini 4).** T is erased across languages by construction, so v1's M1 was vacuous. Now T is unobservable across languages, and M1 compares C with B and W on shared rows.
* **Known predictions (Claude 8, Gemini 4).** These are relabelled as checks K1 to K3. P1 uses audited precision for translations. C2 and C3 are pinned (comparator, denominator, helion and rust-doom added). The masking check needs both precision and retention.
* **Attachment and masking (Claude 5 and 6, Gemini 5).** Contiguous header block only; no file-level blocks; innermost span; drop and count stubs; masking before lowercasing; ALL_CAPS and kebab-case; English-usage protection; exact-tie rejection; de-duplicated sensitivity.
* **Audit (Claude 13, Gemini 7).** Agreed and decoy items are mixed in; all identifiers masked; a translation-aware rubric; an undecidable verdict; both readers must say same; kappa; "up to 40".
* **Minimum counts and intervals (Claude 10, Gemini 7).** Minimum counts for every prediction, Wilson intervals and file-cluster bootstraps.
* **Fixed class table and chocolate-doom excluded (Claude 16, Gemini 6 and 8).**

**Adopted from the Claude review only:**
* B is unobservable where F0 has no cutoff (7).
* Kinds of pair use a precedence order and a minimum of observed layers (11).
* The harder null and anchor-source stratification (12).
* Leak classes (14).
* The banner rule also works across functions (15).
* The `docstring` column is not used (6).

**Adopted from the Gemini review only:**
* Within-program phi, against pooled Simpson effects and collider bias (6).
* T is unobservable on rows the arbiter cannot map (6).
* B's exact rule (direction, cutoff, clone bypass) (6).
* C4 corrected: E12's extension did emit on room4doom; only F0 and the gate rejected it (6).
* Rust-lifetime and Lisp-parenthesis fixes, and the boilerplate rule applied per block (5, 8).
* helion pinned (8).

**Declined or limited:**
* **Gemini's K = 100 rewirings everywhere:** 100 up to 3,000 functions, 25 above, for compute (E12 needed 10).
* **Gemini's BH-FDR alternative for W:** kept to one rule (strict exceedance and at least 3 anchored neighbours) to avoid a choice after seeing data.
* **Claude's suggestion to replace the text truth with a new arbiter run:** T is new frozen code at the pair, but the E9 arbiter list stays as same-language truth.
