# E22 Amendment 1: an exact-first name key that survives prefix-dropping translations

**Status: RECONCILED (v2, 2026-11-29); takes effect with the commit that adds this file in this form.**
* **Reviews:** v1 (commit `22df515`) had two independent reviews, a Claude subagent and Gemini `gemini-4-neon-high`, saved in `results/e22/E22_amd1_review_claude.md` and `results/e22/E22_amd1_review_gemini.md`. They are reconciled in the last section.
* **Timing:** registered before any layer-monitor code is written. The comment arm is finished, and none of its registered verdicts is re-scored.

## Why
The registered name layer N (section E) and the comment arm's truth use the E12 key: the last qualified component, lowercased, alphanumerics only. Translations that follow their language's naming style drop DOOM's subsystem prefix: `P_RemoveMobj` becomes `RemoveMobj` (Java, Kotlin, C#), and `P_NewChaseDir` becomes `new_chase_dir` (Rust). The E12 key treats each of these as a different name.

The evidence, all seen before this amendment:
* **E12:** the key undercounts Mocha (about 0.18 true against 0.03 by key).
* **E22 comment arm:**
  * registered-key precision on Mocha, Kocoa and managed-doom: 0.23, 0.13 and 0.00;
  * the blind audit confirmed 24 of 24, 22 of 23 and 24 of 24 of the pairs that key calls wrong;
  * an exploratory prefix-stripped key scored the same pairs 0.95, 0.95 and 0.79.

**Effect on the monitor if left as is:** it would mark N "changed" across Java, Kotlin and C# because of the instrument, not the code. N also nominates the partner g\*, so the error would spread to every other layer.

## Change
### 1. Key `name_hyb`: exact first, stem only as a fallback
A pair (f in linuxdoom, g in P) **matches by name** under `name_hyb` if either of these holds:
* **(a) Exact:** the registered E12 keys are equal and not stoplisted (unchanged); or
* **(b) Stem fallback:** f has **no** E12-key partner in P, and all of the following hold:
  1. `stem(f) == stem(g)`;
  2. the stem has at least 4 characters and is **not in the E7 stoplist**, compared in the same key space;
  3. the stem is **unique among linuxdoom's eligible functions**;
  4. f and g do not carry **different explicit DOOM prefixes**. For example, `M_LoadGame` and `G_LoadGame` never match, nor do `PIT_ChangeSector` and `P_ChangeSector`.

**Consequence:** no pair that matches under the E12 key is lost. The stem only adds matches where the E12 key had none.

### 2. `stem(name)`, with the exact code frozen with the monitor in `measure/e22_names.py`
1. **Last component:** take the last qualified component (split on `::` and `.`). Names starting with `~` or `operator` give no stem, as in E12.
2. **Detect an explicit prefix:** a leading token from the prefix list **followed by `_` or `-`** (`P_TryMove`, `p-try-move`, `t_MoveFloor`). Also, an all-lowercase list token followed directly by an uppercase letter (Dart's `pNewChaseDir`, `amTicker`). A capitalised English word such as `NetUpdate` is **never** treated as a prefix.
3. **Strip:** remove the prefix only if at least one character remains after it.
4. **Normalise:**
   * split the remainder into words at `_` and `-`;
   * also split at lower-to-upper case boundaries;
   * runs of capitals stay one word until the last capital before a lowercase letter, so `XYMovement` gives xy and movement;
   * digits stay attached to the preceding word;
   * empty words are dropped;
   * lowercase everything, join, and remove non-alphanumerics.
5. **Prefix list:** derived mechanically from linuxdoom 1.10's own names: every token `X` with at least 2 linuxdoom functions named `X_...`:
   * **Kept (24):** `a am cht d ev f g hu hulib i m p pit ptr r s st stlib t v w wi wipe z`.
   * **Excluded (2):** `write` and `isr`, which are ordinary words rather than subsystem prefixes (2 functions each).
   * **Dropped from v1:** `net`, `txt`, `deh` are not linuxdoom prefixes.

### 3. Port-side duplicates
* **Exact before stem:** if several port functions match f, exact matches (a) are preferred to stem matches (b).
* **Then size ratio:** among the same kind, the one whose size ratio is closest to 1.
* **Exact ties:** an exact tie on size ratio makes N **ambiguous** for f: no nomination, and N unobservable for that row.
* **Reported:** the count of ambiguous rows per program.

### 4. Which key decides the verdicts
* **M1 and M2:** scored under **both** the registered E12 key and `name_hyb`, with N, g\*, the states and the kinds of pair all recomputed for each. A prediction passes only if it **passes under both keys**; otherwise it is reported as failed, with the per-key results.
* **Labelling:** the `name_hyb` results are labelled "amended after the comment arm".
* **Kinds of pair:** reported under both keys.
* **Controls and rewrites:** reported separately under each key, because the stem adds name matches to rewrites too (room4doom).

### 5. Before the monitor code is frozen (committed and reported first)
* **Inventory per program, both keys:**
  * E12-key matches;
  * stem-fallback gains;
  * cross-prefix rejections;
  * port functions sharing a stem;
  * ambiguous rows;
  * stem matches in each class (rewrites, unrelated programs, Quake).
* **Fixture tests** in `measure/e22_names.py`, run and passing before the freeze:
  * `P_NewChaseDir`, `new_chase_dir`, `pNewChaseDir` and `p-new-chase-dir` all give `newchasedir`;
  * `NetUpdate` is not stripped;
  * `T_MoveFloor` gives `movefloor`;
  * `HUlib_drawTextLine` gives `drawtextline`;
  * `_castTicker` gives `castticker`;
  * `XYMovement` gives `xymovement`;
  * `M_LoadGame` and `G_LoadGame` do not match.
* **Gate (binding):** `name_hyb` cannot lose an E12 match by construction. If the fixture tests fail, the monitor uses the E12 key alone, and the change is reported.

### 6. Stem-only audit (descriptive, not a gate)
* **Sampling:** up to 40 stem-only pairs (matched by (b), not (a)) per translation and room4doom, drawn with seed 227.
* **Rating:** the P1 audit's protocol, with the same two readers and the same masking.
* **Scoring:** audited precision is reported. It does not decide any verdict, because section 4 already requires both keys to pass.
* **Timing:** the sampler is committed before rating; it runs after the inventory.

## Not changed
Everything else in E22 v2: layers T, B, W and C, cutoffs, nulls, thresholds, and the order of work.

## Limits added to section H
* **Still a lower bound:** `name_hyb` is a lower bound for C# and Java. Object-oriented renames and de-abbreviations are still missed: `T_MoveFloor` → `FloorMove.Run`, `EV_DoPlat` → `DoPlatform`, `P_SetPsprite` → `SetPlayerSprite`, and bare `Ticker` methods told apart only by class.
* **Not fitted:** no port-specific heuristic is added.

## Disclosure
The rule was written after seeing comment-arm names and the exploratory prefix-stripped score, and after reading name inventories, both in the drafts and in the reviews. No monitor quantity exists yet.

## Reconciliation of the two reviews (2026-11-29)
**Both reviews found (adopted):**
* **Stoplist and collision loss (Claude 1, Gemini 1 and 4).** Unconditional stripping loses 15% to 17% of linuxdoom's usable keys, mostly to the stoplist. Remedy: an exact-first hybrid, so no existing match is lost, and a binding gate.
* **Post-hoc primary key (Claude 2, Gemini 3).** Remedy: both keys must pass for M1 and M2.
* **Missing prefixes (Claude 4, Gemini 5).** `t hulib stlib wipe cht` were missing; the list is now derived mechanically; `net txt deh` were dropped.
* **False stripping of English first words (Claude 5, Gemini 2).** `NetUpdate` gave `update`. Remedy: a separator or a lowercase-then-capital form is required.
* **Port duplicates (Claude 7, Gemini 2).** Exact matches go first, then size ratio; exact ties are ambiguous and counted.
* **Spec precision (Claude 10, Gemini 5 and 7).** Exact rules and fixture tests; the E12 `~` and `operator` handling.
* **Residual renames (Claude 6, Gemini 5).** Stated as a limit, with no port heuristics.

**Adopted from Gemini only:**
* No matching across different explicit prefixes.
* Inventory of matches in the control classes.

**Adopted from Claude only:**
* A stem-only blind audit, here descriptive.
* Rewrites reported separately.
* The inventory committed before the code freeze, not just before output.

**Declined:**
* **Gemini's "co-primary".** Replaced by the stricter "passes under both".
* **Claude's class-name join sensitivity (`HU` + `Ticker`).** Not added, to avoid port-specific fitting.
* **A separate N2 sensitivity.** Superseded by the hybrid; N2's 6-character minimum would drop more short stems.
