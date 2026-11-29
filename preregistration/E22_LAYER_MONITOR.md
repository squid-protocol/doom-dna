# DOOM-E22 (DRAFT v1, 2026-11-29): the layer monitor, an extension of E7 with a comment arm

**Status: DRAFT, unregistered.** Two independent design reviews (a Claude subagent and Gemini) and a dated reconciliation are required before registration. No comment is attached to a function and no function-level comment score is computed before registration. Framework: `docs/notes/FUNCTION_IDENTITY_LAYERS.md` (PR #18).

## A. Why, and what is already known (disclosure)
E7 asked which function in a port *is* which function in linuxdoom, and the studies since kept meeting the same wall: no single ground truth, because the kinds of evidence disagree. The framework note recasts that disagreement as information. A function is recognisable by separable **layers**: name, code text, body shape, wiring, role, and now comments. Each layer is erased by a different kind of change. E22 stops asking "is it a twin?" and instead **records, for every linuxdoom function in every program, which layers kept their state and which changed**. A divergence is an observation, not a failure of the method.

Known before this design, and so the hypotheses are not blind:
* **Paragraph-level survival is already measured** (`followups/comment-survival/FINDING.md`, exploratory, run once). Share of linuxdoom's comment paragraphs found word for word:
  * C forks 78% to 81%; Boom family 56% to 63%;
  * Mocha 70%, Kocoa 66%, gore 49%, doom-scheme 45%, managed-doom 24%, dartdoom 1.7%;
  * room4doom 9.6%; Quake engines under 1%; unrelated programs 0.0%.
* An older comment-only matcher (`followups/comment-and-temporal-evidence/FINDING.md`, before E7's corrections, identifiers not masked) reported 92% to 99% precision on several ports.
* Everything in E7 to E21 is known to the author: E12's per-layer precision, E19's finding that the families co-vary, and E20's swap results.

## B. Questions
1. **Comment arm:** matched on comments alone, with identifiers masked, how many linuxdoom functions find their counterpart, how precisely, and where do comments find counterparts that the code-based layers cannot?
2. **Layer monitor:** for each (linuxdoom function, program) pair, which layers are kept, which changed, and which can't be observed? How do the layers co-vary, and how do the resulting profiles (kinds of pair) distribute across forks, translations and rewrites?

## C. Programs and pins
* **Programs:** E12's 35 (19 same-language, chocolate-doom, the translations gore, doom-scheme, dartdoom, mochadoom, kocoa-doom and managed-doom, and the controls). Added for the comment arm only: **helion** (from-scratch C#) as a scratch-rewrite control.
* **Pins:** reference linuxdoom 1.10; engine `704cb35f0` scans (function spans: `start_line`, `loc`); sources at the E7 pins (`manifest/RUN_PINS.json`, clones in `doom-e7-work/repos`). E12's pair lists, the E9 text arbiter and the E7/E12 name key are used **as committed, unmodified**.
* **Eligibility:** as in E12, functions of at least 6 lines on both sides.

## D. Comment arm (method fixed now)
* **Attachment:**
  * **Header comment:** the comment lines between the previous function's last line (`start_line + loc - 1`) and this function's `start_line`, in the same file.
  * **Body comments:** the comment lines inside the function's span.
  * **Extraction:** per-language syntax as in the exploratory extractor (C-like, `#`, `;`, `--`, Fortran, F#), with string literals skipped.
* **Excluded lines (fixed now):**
  * **Licence and header boilerplate:** the exploratory regular expression.
  * **Banners:** lines that repeat in 3 or more files of the same program.
  * **Commented-out code:** a line is code-like if it contains at least 2 of `;` `{` `}` `=` `#define` `(` `)` and has at most 50% alphabetic word characters. A sensitivity analysis keeps these lines.
* **Identifier masking (primary):** remove every token that is a function or global name in *either* program (from the scans' function and symbol tables), and every token in snake_case or with an internal capital. The unmasked run is a sensitivity analysis that measures how much of the result is the name layer in disguise.
* **Document:** the header and body comments of one function, lowercased, words only, after exclusions and masking. A function's comment layer is **unobservable** if its document has fewer than 4 words. The share of unobservable functions is reported per program.
* **Matching:**
  * **Scoring:** TF-IDF word cosine; vocabulary and IDF are fitted on the pair (both programs' documents).
  * **Pairs:** reciprocal best hits, one to one; ties broken by cosine, then function size, then row index.
* **Cutoff:** target-decoy, pooled over **K = 25 decoy references** as in E7 Amendment 2.
  * **Decoy document:** each decoy keeps a reference function's word count and draws its words from the pooled reference vocabulary at its corpus frequencies (seed 220, then 221 to 244).
  * **Matching against decoys:** each port function's best decoy cosine is computed the same way as against the real reference.
  * **Cutoff:** the smallest cosine at which the decoy hits, divided by K, are at most 1% of the target hits (FDR 0.01).
  * A descriptive sweep reports FDR {0.001, 0.05, 0.10}; nothing is selected from it.
* **Truth (none used by the matcher):**
  * **Name key:** the E12 key, a safe lower bound (80 of 80 confirmed in E12).
  * **Same-language programs:** the E9 text arbiter.
  * **Blind audit:** for each translation plus room4doom, 40 emitted pairs where the comment match disagrees with the name key or the name key has no partner, read by two model readers (Claude, Gemini). They see both functions' code with names masked and comments removed, so the comment layer cannot vouch for itself. Rubric as in E9.

## E. Layer monitor (method fixed now)
For each eligible linuxdoom function *f* and program *P*, each layer *L* gets its own evidence and its own cutoff:

| layer | evidence at a pair (f, g) | kept if |
|---|---|---|
| **N name** | normalised name keys equal | equal |
| **T code text** | E9 text arbiter Jaccard (name-masked 4-token shingles) | Jaccard >= 0.6 |
| **B body shape** | fingerprint distance (E12 rung F0 scorer) | within F0's registered cutoff (pooled K = 25, FDR 0.01) |
| **W wiring** | neighbour conservation: the share of f's callers and callees with an anchor whose anchor partner is a caller or callee of g | above the 95th percentile of the same quantity under 25 degree-preserving rewirings of P's call graph (seed 222) |
| **C comments** | comment cosine (section D) | at or above the section D cutoff |

**Anchor (leave one layer out).** Layer *L*'s state for (f, P) is read at the partner chosen by the **other** layers, so no layer certifies itself:
* **Choosing the anchor:** a function g in P is the anchor for layer *L* if at least two of the other layers' own best partners for f agree on g. Otherwise, if exactly one other layer emits a partner above its cutoff, that partner is the anchor, flagged as single-layer.
* **No anchor:** if neither holds, there is no anchor for *L*.
* **States:**
  * **kept:** *L*'s evidence at (f, anchor) passes its cutoff.
  * **changed:** an anchor exists and *L*'s evidence fails.
  * **unobservable:** there is no anchor, or *f* lacks the layer (no comment document; fewer than 2 anchored neighbours for W).

**Role layer.** Not in E22: the demo-based layers use chocolate-doom as the reference, and linuxdoom has no demo harness. A later arm can repeat the monitor with chocolate-doom as reference and add call counts and lesions (E17, E19).

**Outputs:**
* **The profile table:** one row per (f, P), five layer states, anchor flags.
* **Per program:** the kept, changed and unobservable shares per layer.
* **Co-retention:** phi between every pair of layers over (f, P) pairs where both are observable, per program class (forks, Boom family, translations, rewrites).
* **Kinds of pair:**
  * full twin: all observable layers kept;
  * translated twin: N, W kept, T changed;
  * reshaped twin: N, B kept, W changed;
  * disguised copy: T or B kept, N changed;
  * namesake: N kept, all of T, B, W changed;
  * annotated namesake: N and C kept, T, B, W changed;
  * other.
* **Order of loss:** for each program class, which layer is kept most often.

## F. Predictions (before any function-level comment score)
* **C1 (primary): the comment matcher is precise where it emits.** Name-key precision at the registered cutoff is at least 0.90 on each program with at least 50 emitted pairs, among the C forks (doomgeneric, sdl-doom, doom-ascii, doom-wasm, crispy-doom), mochadoom, kocoa-doom and gore. The name key is a lower bound, so failures are checked against the audit.
* **C2 (primary): comments reach where code cannot.** On kocoa-doom and managed-doom, the comment matcher recovers at least 0.20 more name-key pairs, as a share of name-key pairs among functions with an observable comment, than the best code-based E12 rung at its full list.
* **C3 (primary, controls):** false pairs per 1,000 functions are at most 1 on unrelated programs (nginx, leveldb, curl, libuv, lua) and at most 5 on quake and quake2.
* **C4: room4doom is an annotated namesake.** It emits at least 20 comment pairs at the registered cutoff, with name-key agreement at least 0.80, while E12's code-based rungs attach none (known: E7, E12).
* **C5 (masking):** masking identifiers lowers name-key precision by at most 0.05 on the programs in C1. A larger drop means the unmasked result was carried by names.
* **M1 (primary, monitor): comments outlast code text in translations.** Among anchored functions with an observable comment, the share where C is kept exceeds the share where T is kept on each of gore, mochadoom, kocoa-doom, doom-scheme and managed-doom. dartdoom is reported but not predicted.
* **M2: the layers co-vary but are not one layer.** Over same-language programs, phi between N and C is at least 0.20, and C is kept in at least 20% of anchored (f, P) pairs where T is changed.
* **M3 (descriptive):** the distribution of kinds of pair per program class; no threshold.

Primary: C1, C2, C3, M1; counts, not tests, so no multiplicity correction is claimed. Failed predictions are reported as failed.

## G. Controls and nulls
* **Decoys:** K = 25 decoy references inside the cutoff.
* **Unrelated programs:** nginx, leveldb, curl, libuv, lua.
* **Same authors, different code:** quake, quake2.
* **From-scratch rewrites:** helion and rust-doom, plus room4doom as the prediction C4 case.
* **Shuffled anchors:** layer states recomputed with anchors permuted within program and size band (25 draws, seed 223). This gives the kept share chance would produce for every layer.
* **Wiring:** the degree-preserving rewiring null of section E.

## H. Limits
* **One reference:** linuxdoom, of 783 functions. Functions a port added are outside the monitor.
* **Shared anchors:** layer states depend on the other layers' anchors, so layers that co-vary (E19) also share anchors. The leave-one-layer-out rule stops self-certification, not correlation.
* **Name key:** a lower bound that undercounts renamed ports, so C1 precision is a lower bound.
* **Heuristic rules:** comment attachment depends on function spans from the scanner, and the code-like line rule is a heuristic.
* **Third-party text:** comment text is third-party and stays outside git. Only scores, counts and identifiers are committed.
* **Not blind:** survival rates are known (section A), so the predictions are informed.

## I. Reporting
Per program:
* functions with an observable comment, unobservable shares, and emitted pairs at each cutoff;
* precision against the name key and, for same-language programs, against the text arbiter;
* recall among name-key pairs, false pairs per 1,000 on controls, and the masking sensitivity;
* the audit result;
* the five-layer state table, co-retention, kinds of pair, and the shuffled-anchor null;
* predictions, scored exactly as registered.

## J. Order of work (fixed)
1. Two reviews and a dated reconciliation, then registration.
2. Freeze the extraction and matching code; run a smoke test on chocolate-doom only. It reports counts only, no precision.
3. Run the comment arm.
4. Freeze the monitor code, then run the monitor.
5. Run the audit.
6. Write the report.
