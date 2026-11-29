<!-- Claude subagent, independent review of E22 Amendment 1 v1, 2026-11-29. Returned as its final message; saved here verbatim in substance (findings and fixes). -->
# Review of E22 Amendment 1 (draft v1): the `name_stem` key

How I tested it: I re-implemented the stem rule exactly as written and ran it read-only on function names from linuxdoom and eight ports (scans at `704cb35f0`), using the E7 `manifest/name_stoplist.txt`. I computed no monitor quantity. The counts below come from my re-implementation, so they are approximate.

1. **Blocking. The stoplist, applied to stems, removes the core DOOM families, and the gate does not count this.**
   * The E7 stoplist was built from whole-name keys. Once a prefix is stripped, the stem is often a generic word on that list: `ticker`, `responder`, `drawer`, `start`, `init`, `look`, `fire`, `lower`, `raise`, `explode`, `random`, `quit`, `display`.
   * Of linuxdoom's 716 functions with a unique, non-stoplisted E12 key, 121 lose a usable unique key under `name_stem` (16.9%): 98 because the stem is stoplisted or too short, 23 through true collisions.
   * Among the casualties are every `*_Ticker`, `*_Responder` and `*_Drawer`, and most `A_` actions, exactly the functions the Java, Kotlin and C# translations keep.
   * The inventory and the gate count only "collide under name_stem", about 3.2%, so the 5% gate would pass while N is lost for about 17% of functions.
   * **Fix:** make the gate count every loss of a usable unique key, collisions and stoplist alike. Make N a hybrid: E12 key first; the stem only when the E12 key finds no match in P, the stem is unique in linuxdoom, and the stem is not stoplisted.

2. **Blocking. Making N primary is a choice made after seeing data, and it feeds predictions that are still open.**
   * The rule was tuned on comment-arm pairs. Under the old key, N almost never nominates on Mocha, Kocoa or managed-doom; under the stem it will.
   * That changes which rows qualify for M1(a) and M1(b), the phi(N, C) part of M2, and the "annotated namesake" kind. N has, in effect, been selected to agree with C, so N–C agreement is inflated by construction.
   * **Fix:** before any monitor run, pick the verdict key by a rule that does not depend on C: either the registered E12 key decides M1 and M2 with the stem reported beside it, or a prediction passes only if it passes under both keys. Say which one now.

3. **Important. The 0.95 / 0.95 / 0.79 was measured only on pairs the comment arm emitted.** That is selection on agreement with C, and says nothing about false merges among pairs where the stem matches and comments do not, which is where N would nominate g\* on its own.
   * **Fix:** commit a blind audit sampler now (P1 protocol, up to 40 stem-only pairs per translation and room4doom). Make the stem primary only if audited precision is at least 0.85, a bar fixed now; otherwise keep it as a sensitivity.

4. **Important. The prefix list misses real linuxdoom prefixes.**
   * Missing: `T_` (9 functions, e.g. `T_MoveFloor`; gore has `t_MoveFloor`, doom-scheme `t-move-floor`), `HUlib_` (20), `STlib_` (10), `wipe_` (10), `cht_` (2). `HUlib` is not split into words by the case rule either, so it is never stripped.
   * **Fix:** derive the list mechanically now from linuxdoom's `X_` tokens, and list it.

5. **Important. The rule strips a capitalised English first word, not only a real prefix.**
   * `NetUpdate` becomes `update` (stoplisted). The same can happen to port names starting with `Net`, `St`, `Am`, `Wi` or `A`.
   * **Fix:** strip only when the prefix is followed by `_` or `-`, or is an all-lowercase prefix followed directly by a capital (Dart's `pNewChaseDir`, `amTicker`). Report how many port names were stripped, and under which form.

6. **Important. Renames beyond prefix drops are still missed.**
   * In managed-doom, `XYMovement`, `PointToAngle` and `MoveFloor` do not appear under any similar name. A_ actions become `Look` and `Chase` (`look` is stoplisted). Bare `Ticker` methods appear many times in Mocha and Kocoa, with only the class to tell them apart.
   * **Fix:** state in H that the stem is still a lower bound for C# and Java. Optionally add a registered sensitivity joining a stoplisted stem with the port's class or file name (e.g. `HU` + `Ticker`), never primary.

7. **Important. Port-side duplicates get worse.** Java overloads and repeated `Ticker` and `RemoveMobj` names make the scan-order tie-break arbitrary more often.
   * **Fix:** report per program the number of N nominations decided by scan order, and treat exact ties as ambiguous, as the comment arm does.

8. **Important. The denominators move.** 716 functions are observable under E12 but about 595 under the stem, so state shares and kinds of pair are compared on different sets.
   * **Fix:** report both keys on their common set as well, or use the hybrid in finding 1, which removes this.

9. **Minor. The amendment ignores the existing N2 variant.** `name_key_n2` already strips prefixes, with a minimum stem of 6 characters; the amendment uses 4 and adds `a`, `ev`, `pit` and `ptr` after reading inventories.
   * **Fix:** justify 4 against 6, or report N2 as a second sensitivity.

10. **Minor. The spec is not exact enough to freeze.**
    * Say that empty words are dropped (Dart's `_castTicker` must give `castticker`), how acronyms and digits are split, and that the stoplist is compared in whole-name key space.
    * Put the code in `e7_names.py` style with fixture tests: `P_NewChaseDir`, `new_chase_dir`, `pNewChaseDir` and `p-new-chase-dir` all give `newchasedir`; `NetUpdate` is not stripped; `T_MoveFloor` gives `movefloor`.

11. **Minor. From-scratch rewrites gain names.** room4doom (`a_chase`, `p_ticker`, `new_chase_dir`) gains name matches, and H already calls N misleading in rewrites. Report the rewrite and control classes separately under each key.

12. **Minor.** State that the inventory and the gate are committed and reported before the monitor code is frozen, not just before its output.

**Verdict:** not ready to register. The reason for the change is sound and well disclosed, but as written the stem loses about 17% of the functions N can observe today, mostly through the stoplist, and the gate cannot see that loss; making it primary would feed a key tuned on C into M1 and M2. Adopt the hybrid key, fix the prefix list and the stripping rule, gate on every kind of loss, and either fix the verdict key now or make the stem primary conditional on a blind audit.
