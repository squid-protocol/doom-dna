# E22 design review (Claude, independent, 2026-11-29)

Reviewed: `preregistration/E22_LAYER_MONITOR.md` (DRAFT v1). Checked read-only against the scans (`704cb35f0`), `measure/e7_arbiter.py`, `measure/e7_names.py`, E7 Amendment 2 and the E12 report. No comment was attached to a function and nothing was scored.

## Findings

**1. Blocking. §D Cutoff: the decoy is too weak, and the rule is not E7 Amendment 2's.** Decoys built as bags of words drawn at corpus frequency have no topic. A port document will rarely get a high cosine against one, because the shared words are frequent and carry low IDF. The false matches that matter are real DOOM comments on the wrong function, which share rare topic words like sector, missile and sound. So the decoy hits undercount the real error rate and "FDR 0.01" overstates precision. The wording also departs from Amendment 2: it drops the `+1`, has no monotone q-value step, and doesn't say whether decoys compete with targets, whether reciprocity applies to decoy hits, or whether IDF is refitted with the decoy. **Fix:** build decoys from real text. Shuffle words among linuxdoom documents within the same file or subsystem, keeping each document's length, so topic vocabulary is kept and function identity is broken. Add an entrapment check: put quake and quake2 documents into the reference, and count any hit to them as false. Write the rule out as `(1 + Σ_k n_d,k(c)) / (K · n_t(c)) ≤ 0.01` with q-value monotonicity, with decoys going through the same reciprocal best-hit step and IDF fitted on port plus decoy.

**2. Blocking. §E layer T, and M1: T cannot be read "as committed", and across languages it is erased by construction.** `e7_arbiter.py` gives one best partner per reference function (top-20 MinHash shortlist). It does not give a Jaccard at an arbitrary (f, anchor). The E12 text truth lists only pairs at or above 0.6. It masks only the function's own name, and it works on raw language tokens. So Go, Kotlin and C# bodies will score about 0 against C whatever the anchor. M1 ("C kept beats T kept on translations") is therefore close to certain. **Fix:** say that T is recomputed at the anchor with the arbiter's tokenizer, which is new code and must be frozen. Make T **unobservable** for cross-language programs, or keep it and declare M1 known. Replace M1 with a comparison that can fail: C kept against the best of B and W kept, per translation.

**3. Blocking. §E Anchor: each layer is read at a different partner, and in two-layer programs the result is circular.** Each layer gets its own anchor, so one profile row can hold N kept at g1 and C kept at g2. The "kinds of pair" are then not properties of any single pair. Where only N and C emit (kocoa, managed-doom, room4doom), every anchor is single-layer. C is "kept" when its partner equals N's, and N is "kept" when its partner equals C's. That one agreement event is counted twice, which inflates phi(N, C) by construction and makes M2's phi ≥ 0.20 nearly automatic. Several cases are also undefined:
- whether "own best partners" must pass their layer's cutoff;
- what happens when two pairs of layers agree on different g;
- what happens when several layers pass their cutoffs but disagree. That is real information and should not be filed as "unobservable".
- what N's "best partner" is when a key has several holders (kocoa has two `ExplodeMissile`);
- how W can have a best partner at all.

**Fix:**
- Require best partners to pass their cutoffs.
- Add a **conflict** state.
- Assign kinds only to rows where all observed layers' anchors are the same g, and report how often the anchors coincide.
- Break duplicate-key ties by size ratio, then scan order.
- W never nominates an anchor.
- Compute phi only over rows where both layers are anchored by a third layer. Report it per anchor source.

**4. Blocking. §E layer W: the neighbour anchors are undefined, and the cutoff is coarse.** "Callers and callees with an anchor" doesn't say which anchor. If neighbours are anchored by consensus, W can feed itself. If they are mostly anchored by names, W becomes the neighbourhood's name layer. With 2 neighbours the statistic can only be 0, 0.5 or 1. The 95th percentile of 25 draws is about the second-largest value, and ties decide the outcome. **Fix:** anchor neighbours with a fixed set of layers that excludes W. Run the primary analysis without N, and the version with N as a sensitivity analysis. Require at least 3 anchored neighbours and strict exceedance. Pool the null per program within degree bins. Say whether linuxdoom's graph stays fixed. E12 had to cut the null to 10 draws on programs of at most 3,000 functions, so give a compute plan for gzdoom and doomsday.

**5. Important. §D masking: the symbol source does not exist as described.** The scans have no global symbol table, and `file_data.declared_names` is empty in linuxdoom. Rules that do catch names: snake_case catches `MT_PLAYER`, `mobj_t`, `P_XYMovement`, and the internal-capital rule catches camelCase. Names that get past both: all-caps macros (`FRACUNIT`, `STOPSPEED`), plain lowercase fields (`momx`, `tics`), and a name split into prose words ("explode missile"). The order of steps is also wrong as written: lowercasing and "words only" would destroy the case and underscore cues before masking runs. **Fix:** name the source of globals (or drop the claim). Mask all-caps tokens of 3 or more characters. Apply masking before lowercasing. Add a sensitivity run that also drops the subwords of f's own name and its partner's name.

**6. Important. §D attachment: the header region is too wide.** I checked this against the scan, and `start_line + loc - 1` is the true last line in linuxdoom. But the gap before the first function in a file is undefined. If it runs from the start of the file, file-level descriptions get attached to that function, which is a placement leak. In mochadoom, `// P_XYMovement` sits above constants and a one-line interface stub (`ActionsMovement.java:66–74`), so it would attach to whatever eligible function comes next. Nested or overlapping spans (Java and Kotlin classes, lambdas) are not handled. **Fix:**
- The header is the last contiguous comment block, ending at most k lines (fixed now) above `start_line`.
- The first function's header region starts after the last file-level comment block.
- Comments go to the innermost span.
- Comments on ineligible stubs are dropped and counted.

The full-gap rule becomes a sensitivity analysis. Don't use the scanner's `docstring` / `has_header_comment` columns: it is 0 for `P_SetMobjState`, which has a header comment.

**7. Important. §E layer B: undefined where F0 has no cutoff.** For gore, doom-scheme and dartdoom, F0 emits almost nothing (E12 P2), so the cutoff may be 0 and B would be "changed" by construction. **Fix:** when F0 has no usable cutoff for the pair, B is unobservable. State whether F0's ratio test and distinctiveness filter apply at the anchor (I suggest distance only).

**8. Important. §F: many predictions are already known or rest on a truth that fails.**
- C1 on the C forks and C3 follow from the disclosed 78–81% and 0.0% paragraph survival.
- C4 repeats what E7 and E12 found.
- E12 reports code rungs at about 0 on kocoa-doom and managed-doom, so C2 reduces to "comment recall ≥ 0.20".
- In room4doom the name key is the *misleading* layer (framework note), so C4's "name-key agreement ≥ 0.80" is not precision.
- The name key undercounts mochadoom (0.03 against about 0.18 true, E12), so C1 can fail there because of the truth, not the matcher.

**Fix:** label the known ones as checks. Score C1 on the name key only, and report audit-adjusted precision separately without rescuing the prediction. Drop mochadoom from C1 or give it a named-audit criterion. Put helion and rust-doom in C3.

**9. Important. §F C2: "best code-based rung at its full list" is ambiguous.** It doesn't say which rungs, best by what, or which side's comment must be observable. Extension fills any quota, so comparing recall without a precision floor favours it. **Fix:** name the comparison, e.g. "the highest recall among F0, F1c, G2, S and E3c with name-key precision ≥ 0.5, on full lists". Confirm the committed E12 lists are not cut at N = 250. Use as denominator the name-key pairs where both sides have an observable comment.

**10. Important. Minimum counts and power are missing.** M1 and M2, the phi values and per-class shares have no minimum n. **Fix:** at least 30 anchored, comment-observable functions per program for M1 (fewer = unscorable, reported). Give phi only when each of the four cells is ≥ 5. Give Wilson intervals on every precision and share. Say whether M2 is pooled or per program.

**11. Important. §E kinds of pair: they overlap and have no minimum.** An annotated namesake is also a namesake. "Full twin" applies to a row with only N observable. It isn't said whether unobservable counts toward "all of T, B, W changed". **Fix:** fix a precedence order, require at least 3 observed layers for any named kind, and treat unobservable explicitly.

**12. Important. §G shuffled anchors: the null cannot fail, and the size band is undefined.** Random anchors will always lose to real ones, so this says nothing about the shared-anchor correlation flagged in §H. **Fix:** define the size bands. Add a harder null: the anchor is f's second-best consensus partner, or a same-file neighbour. Stratify every monitor output by anchor source (which layers chose it).

**13. Important. §D audit: the protocol is incomplete.** It has no agreement statistic and no rule for when the two readers disagree, and it doesn't say whether callee names stay visible. In room4doom and managed-doom the code differs, so readers may be unable to confirm true comment matches, and "not confirmed" will look like "false". **Fix:**
- Report kappa.
- A pair is true only if both readers say so.
- Add an "undecidable" verdict.
- Mask all function names.
- Add 10 name-key-agreeing pairs per program as a calibration check.

**14. Minor. The leak classes are missing.** FINDING.md's "Next" promised a leak class per comment (prose, name mention, commented-out code), and the draft dropped it. The code-like-line rule has not been tested. **Fix:** report precision by leak class. Validate the rule on chocolate-doom in the smoke test, counting by class only.

**15. Minor. The banner rule fails on single-file programs.** gore is one file (`doom.go`), so "repeats in 3 or more files" never fires. **Fix:** also drop lines that repeat in 3 or more functions.

**16. Minor. Some details are missing.**
- List the members of each program class (gzdoom, doomsday, doom3-bfg, mood, derp).
- Exclude chocolate-doom from scored predictions, as E12 did.
- "Ties broken by cosine" means nothing for equal cosines. Use size ratio, then scan order.
- Justify T ≥ 0.6 as the arbiter's "derived" threshold.

## Verdict
**Not ready to register.** The comment arm is close: fix the decoy (1), masking (5) and attachment (6). The layer monitor needs a rewrite of the anchor and state rules (3, 4) and an honest treatment of T and B across languages (2, 7). Without that, its headline results (M1, M2, and the kinds-of-pair table) are largely fixed by how the rules are built. Relabel the predictions already known from the disclosed data and E12 as checks, so the primary endpoints are ones that can fail.
