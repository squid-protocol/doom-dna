<!-- Claude subagent, independent review of E23 DRAFT v1, 2026-11-29. Returned as its final message; saved here (findings and fixes). -->
# Review of DOOM-E23 draft v1: call vocabulary and fields touched as identity layers

Checked against E22, its Amendment 1, `e22_comments.py`, `e22_names.py`, the scan columns and the source. No registered quantity was computed.

1. **Blocking. R1 and C1 contradict each other.** R1 says room4doom keeps DOOM's data model, so its F pairs count as real. C1 says every F pair on helion and rust-doom, which are also DOOM rewrites, is false. Both readings cannot hold. Field names in a rewrite are also expected: authors copy `momx`, `floorz` and `flags` from the C source or the wiki, so "shares no code" does not make R1 informative. The audit asks "same routine?", which is not R1's question ("same data model?").
   * **Fix:** move helion and rust-doom into the rewrite class next to room4doom, and score false pairs only on the unrelated programs and Quake. Reword R1 as "the same routine is found through fields", or add a separate audit question about data-model correspondence.
2. **Blocking. Field-regex false positives are large and differ by language.**
   * **Rust (room4doom):** `-> Self`, `-> bool`, `-> Option`, `-> Result` appear hundreds of times each, and return types are read as fields. There are also 772 range forms `..len`. Turbofish `.collect::<..>()` is not caught by "not followed by `(`".
   * **Kotlin (Kocoa):** 550 `->` lambda and `when` arrows, and about 7,400 uppercase qualifiers or enum members after `.`.
   * **Java (Mocha):** `.mobj_t`, `.sfxenum_t`, `.Tables`, `.S_NULL`, `.sk_nightmare`.
   * **C#:** float literals such as `0.15F`.
   * **Fix:** count `->` only in C and C++; require the token after `.` to start with a letter and not be followed by `\s*(`, `::`, `<` or `.`; drop all-caps tokens and declared type, class or package names; exclude `..` and `?.` forms from the range rule; commit fixture tests for each, and report an extraction-precision sample before the run.
3. **Blocking. Decoy sets can shrink and break the binary weighting.** Pooling a file's tokens and dealing them out again can repeat a token inside one decoy (`I_Error` appears in 94 functions). The decoy then has fewer distinct items than the real set. Because `vectorise` uses `1 + log k`, the repeated token also gets more weight, so the scoring is no longer binary. Smaller decoys score lower, which lowers the cutoff: the anti-conservative direction.
   * **Fix:** draw each decoy's items without replacement from the file pool, redraw on a duplicate, exclude f's own stem, and assert in code that every document is a set.
4. **Blocking. The decoy does not model the most likely false pair.** That false pair is a sibling: another port function that calls the same helpers or touches the same fields. Shuffling within a file does not produce one. Two-item sets are common (117 of 689 eligible linuxdoom functions have exactly two callees before stem collapse), and one shared rare item can give a high cosine.
   * **Fix:** require at least 2 shared items to emit, or make 3 the observable minimum with 2-item sets as a sensitivity; require or report a best-to-second margin; stratify the q-value by set size, or at least report emitted pairs and name precision by set size.
5. **Important. V is close to a name layer and to E22's W_N.** V is built from callee names through the same `stem()` that `name_hyb` uses. Kept-V at E22's g\* is close to tautological, because g\* is chosen by name. That is E22's W_N reading again.
   * **Fix:** report V's overlap with E22's W_N rows; base "reaches where names cannot" claims only on audit-confirmed name-disagree pairs; say outright that `name_hyb` precision for V is not evidence.
6. **Important. Some predictions are already known to fail or are already met.** doom-ios contains Quake console code (E22: 2.6% entrapment), so the 1% entrapment rule will fail for a known reason, and "SL" is undefined in the draft. Mocha has vendored C files (21 E22 pairs), which inflates V1 and F1. K3 is met by construction.
   * **Fix:** pre-state doom-ios and exclude it, exclude Mocha's vendored C or score Mocha both ways, and define the classes.
7. **Important. The gore limit gives the wrong reason.** Fields are lowercased, so capitalisation cannot be the cause. gore is ccgo output, and its fields carry an `F` prefix (`mo.Fmomx`).
   * **Fix:** state the true cause, and either call K3 an artifact or pre-register an `F`-strip sensitivity.
8. **Important. `calls_out_to` is noisy, and the noise differs by language.**
   * Go type conversions are listed as calls (`int32` 305, `uint32`, `len`).
   * C# constructors appear as calls (`TicCmd`, `Exception`).
   * Java has `C` (93) and `ordinal`; Rust has `new`, `Some`, `assert_eq`.
   * Scheme operators collapse under the stem (`fx+`, `fx<`, `fx=` all become `fx`).
   * The stem merges `M_LoadGame` and `G_LoadGame`.
   * managed-doom and room4doom include test functions (`AreEqual` 158).
   * **Fix:** report observable counts and top callees per side at the smoke step, decide test-file exclusion before the freeze, and drop g's own stem as well as f's.
9. **Important. The audit is too small for the 0.85 bar, and minimum counts are missing.** About 40 items split into strata cannot tell 0.85 from about 0.75.
   * **Fix:** set a minimum number of items per stratum, report Wilson intervals, consider passing on the lower bound, set minimum observable functions per side (for example 100), and report ambiguous ties.
10. **Minor.** Dropping one-character names contradicts the claim that IDF down-weights `x`, `y`, `type`. Pick one rule.
11. **Minor.** "Kept" at g\* is undefined when a program's cutoff is empty, and the E23 cutoff is a different instrument from E22's per-layer rules. Report "unobservable" in that case and state how the definitions differ.
12. **Minor.** Define field ownership for nested functions, lambdas and anonymous classes: the innermost span, as the comment arm does.
13. **Minor.** The two sides use different denominators. C1 counts per 1,000 eligible port functions, while observability excludes about 37% of linuxdoom (254 of 689 have fewer than 2 callees). Report observable denominators beside eligible ones.

**Verdict:** not ready to register. Fix 1 to 4 first: class consistency for rewrites, language-aware field extraction with fixtures, decoy sampling without replacement, and a sibling-aware emission rule for small sets. Pre-state the known doom-ios and Mocha outcomes and correct the gore explanation. After that the design is sound: the matching machinery reuses E22 cleanly, and the binary-TF claim holds once every document is a true set.
