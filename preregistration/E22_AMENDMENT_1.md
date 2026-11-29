# E22 Amendment 1 (DRAFT v1, 2026-11-29): a name key that survives prefix-dropping translations

**Status: DRAFT.** Two independent reviews and a dated reconciliation are required before it takes effect. It must be registered before any layer-monitor code is written or run. The comment arm is finished and is not re-scored for any registered prediction.

## Why
The registered name layer N (section E) and the comment arm's truth use the E12 key: the last qualified component, lowercased, alphanumerics only. Translations that follow their language's naming style drop DOOM's subsystem prefix: `P_RemoveMobj` becomes `RemoveMobj` (Java, Kotlin, C#), and `P_NewChaseDir` becomes `new_chase_dir` (Rust). The E12 key treats each of these as a different name.

The evidence, all seen before this draft:
* **E12:** the key undercounts Mocha (about 0.18 true against 0.03 by key).
* **E22 comment arm:**
  * registered-key precision on Mocha, Kocoa and managed-doom: 0.23, 0.13 and 0.00;
  * the blind audit confirmed 24 of 24, 22 of 23 and 24 of 24 of the pairs that key calls wrong;
  * an exploratory prefix-stripped key scored the same pairs 0.95, 0.95 and 0.79.

**Effect on the monitor if left as is:** it would mark N "changed" across Java, Kotlin and C# because of the instrument, not the code. N also nominates the partner g\*, so the error would spread to every other layer's state.

## Change
1. **New key, `name_stem`** (code in `measure/e7_names.py` style, frozen with the monitor code):
   1. Take the last qualified component (split on `::` and `.`).
   2. Split it into words at `_`, `-`, and lower-to-upper case boundaries (`TryMove` gives try, move), and lowercase the words.
   3. If the first word is one of DOOM's subsystem prefixes, and at least one word remains, drop it. The prefixes: `p r g d i v w z m s f hu st am wi net txt deh a ev pit ptr`. These are E7's documented list plus `a`, `ev`, `pit`, `ptr`.
   4. Join the remaining words.
   5. **Match:** two names match if their stems are equal, the stem has at least 4 characters, and the stem is not in the E7 stoplist.
2. **Monitor:** layer N uses `name_stem` as its **primary** key, both for its state and for nominating g\*. The registered E12 key is run as a **sensitivity** analysis, with N, g\*, the states and the kinds of pair all recomputed.
3. **Comment arm, descriptive only:** precision, recall and P2 are also reported under `name_stem`. Registered verdicts K1 to K3 and P1 to P4 stay as scored.
4. **Duplicates:** the duplicate-key rule (section E: size ratio closest to 1, then scan order) applies to `name_stem` too. A stem shared by several linuxdoom functions makes N unobservable for those functions, as before.

## Checks fixed now (reported before any monitor output)
* **Inventory, both keys:**
  * per program, the number of linuxdoom functions with a unique stem;
  * the number of port functions sharing a stem with linuxdoom;
  * the number of linuxdoom functions whose E12 key is unique and that collide under `name_stem` (e.g. `P_Ticker` and `G_Ticker` both become `ticker`).
* **Collision gate:** if more than 5% of linuxdoom's eligible functions lose a unique key under `name_stem`, that is reported, and N stays unobservable for them. No other change follows.

## Not changed
Everything else in E22 v2: layers T, B, W and C, cutoffs, nulls, predictions, and the order of work.

## Disclosure
The rule was written after seeing comment-arm names and the exploratory prefix-stripped score (`E22_COMMENT_ARM_RESULTS.md`), and after reading name inventories. No monitor quantity exists yet.
