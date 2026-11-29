# E23 results: call vocabulary and fields touched as identity layers (2026-11-29)

Hand-written from the generated files:
* `results/e23/arms/E23_ARM_SCORES.md`
* `results/e23/audit/E23_AUDIT_RESULTS.md`
* `results/e23/E23_STABILITY.md`
* `results/e23/extraction_check/E23_EXTRACTION_CHECK.md`

**Code and design:**
* Design registered at `60521f3` (`preregistration/E23_VOCAB_FIELDS.md`, two reviews reconciled).
* Arms code frozen at `bb2d87d`; audit code `37e5d97`; stability code `9cfe233`. Each was committed before it was run.

## The answer in short
1. **Both layers are real identity layers that survive translation (V1 and F1 passed).** Two blind readers (Claude and Gemini, kappa 0.994 over 400 items) confirmed the pairs, and confirmed 0 of 79 decoys.

   | layer | port | audited precision |
   |---|---|---|
   | call vocabulary | gore | 1.00 |
   | | dartdoom | 0.99 |
   | | Mocha | 0.97 |
   | | Kocoa | 0.97 |
   | | managed-doom | 0.97 |
   | fields | dartdoom | 0.98 |
   | | Mocha | 0.96 |
   | | Kocoa | 0.88 |
   | | managed-doom | 0.85 (on the threshold) |

2. **Routines are found through fields in room4doom (R1 passed).** room4doom is a from-scratch Rust rewrite with new code that carried DOOM's comments. It gives 35 field pairs at audited precision 0.85.
3. **The controls are clean.** Every unrelated program, both Quake engines, helion and rust-doom emit **0** pairs on both layers.
4. **C1 failed on the Quake entrapment check** (registered rule: at most 1%). A diagnostic, not part of the registered analysis, shows two causes:
   * **Library-call overlap:** functions whose callees are just `va_start`/`va_end`/`vfprintf`, or `fopen`/`fread`/`fclose`, match unrelated engines. The built-ins list did not include the C standard library. A follow-up should drop libc callees.
   * **Genuine shared code:** odamex's `NET_SendPacket` and `NET_GetPacket` match Quake's functions of the same names; doom-ios's `Cvar_Command` is the Quake console code E22 found.
5. **The two layers differ where names fail.** On audited pairs the name key calls wrong, the readers confirmed:

   | | Mocha | Kocoa | managed-doom |
   |---|---|---|---|
   | call vocabulary | 7 of 8 | 7 of 8 | 7 of 8 |
   | fields | 6 of 8 | 2 of 7 | 5 of 10 |

   Fields find real partners mostly where names already agree. Call vocabulary also finds partners the name key misses. That is expected, since its items are themselves stemmed names.
6. **A function-level dissociation between comments and the code-side layers:** dartdoom keeps fields at 0.83 and call vocabulary at 0.62 at E22's name partners, but comments at only 0.07. Its translator dropped DOOM's comments while keeping the data model and call structure. This is the kind of independent-layer evidence that E22's M2 could not get from names and comments.

## Predictions, scored as registered
| prediction | result |
|---|---|
| K1 (V and F): vanilla forks precision >= 0.90 | PASSED (V 0.93 to 0.98; F 0.95 to 1.00) |
| K2 (V and F): unrelated programs <= 1 per 1,000 | PASSED (0) |
| K3: fields on gore and doom-scheme fewer than 30 | PASSED (0 and 0; the Go `F`-strip sensitivity gives 179 pairs at 0.99) |
| **V1:** audited >= 0.85 on every scorable translation | **PASSED** (5 of 5) |
| **F1:** audited >= 0.85 on every scorable translation | **PASSED** (4 of 4; managed-doom exactly 0.850) |
| **R1:** room4doom fields >= 30 pairs, audited >= 0.50 | **PASSED** (35, 0.85) |
| **C1:** controls and Quake entrapment | **FAILED** (controls 0; entrapment above 1% on 7 programs, the highest odamex at 2 of 31, causes above) |

## Arms (primary run, name agreement under `name_hyb`)
* **Call vocabulary:**
  * C forks: 89 to 165 pairs at 0.93 to 0.98;
  * Boom family: 25 to 66 at 0.68 to 0.94;
  * translations:

    | port | pairs | name agreement |
    |---|---|---|
    | gore | 123 | 0.99 |
    | dartdoom | 79 | 0.98 |
    | Mocha | 93 | 0.76 |
    | Kocoa | 92 | 0.77 |
    | managed-doom | 40 | 0.78 |
    | doom-scheme | 25 | 0.92 |

* **Fields:**
  * C forks: 125 to 207 at 0.95 to 1.00;
  * Boom family: 48 to 105 at 0.77 to 0.96;
  * translations:

    | port | pairs | name agreement |
    |---|---|---|
    | dartdoom | 120 | 0.95 |
    | Mocha | 67 | 0.84 |
    | Kocoa | 43 | 0.84 |
    | managed-doom | 50 | 0.70 |

  * gore and Scheme: 0.
* **Sensitivities:**
  * **2-item sets:** emit little or nothing in most ports. They match decoys too easily to clear the cutoff, which supports the 3-item minimum.
  * **Mocha with its vendored C files:** call vocabulary 110 pairs, fields 77.
  * **Duplicates:** de-duplicated, puredoom gives 164 and 229 pairs and mood 265 and 247.

## Stability order (descriptive)
At E22's chosen partners, kept shares are specific to the partner: shuffled partners give 0.00 to 0.04. The registered primary row set for same-language ports (partners not nominated by names) is almost empty, because names help nominate nearly every partner in C ports. The all-rows view is therefore the informative one:

| ports | fields | call vocabulary | (E22 comments, strict rows) |
|---|---|---|---|
| near-copy forks | 0.95 to 0.97 | 0.79 to 0.82 | about 0.90 |
| Boom family | 0.33 to 0.56 | 0.11 to 0.34 | 0.60 to 0.76 |
| re-architected | 0.17 to 0.33 | 0.10 to 0.15 | 0.33 to 0.67 |
| gore | unobservable | 0.71 | 0.73 (at name partner) |
| dartdoom | 0.83 | 0.62 | 0.07 |
| Mocha, Kocoa | 0.36, 0.25 | 0.48, 0.49 | 0.43, 0.40 |
| managed-doom | 0.35 | 0.34 | 0.56 |

**Reading, with the different row sets in mind:**
* **Inside C**, comments are kept more often than fields, and fields more often than call vocabulary, as ports diverge. Call vocabulary erodes fastest, because callees get renamed and refactored.
* **In translations** the order depends on the translator. gore kept comments and calls; dartdoom kept fields and calls but not comments; the C# and Java ports kept each at a third to a half.
* **Overlap:** most call-vocabulary pairs fall on rows where E22's name-anchored wiring was kept (gore 114 of 123). This confirms that call vocabulary is largely "names of the neighbourhood".

## Extraction precision (one model reader; not a gate)
Labelled wrong, of the items the reader could judge:
* C, C++ and Rust: 0% to 2%;
* C#, Dart, Go and Java: 0% to 11%;
* Kotlin: 15%;
* Scheme: 17% for callees (fields almost absent).

The errors are enum constants with lowercase qualifiers, Go package variables, Kotlin scope functions, constructors and casts. They add a little random overlap that the decoy cutoff absorbs.

## Deviations and notes
* **Run order:** the extraction-precision check was run alongside the arms run, not before it. It is not a gate, and nothing in the run depends on it.
* **X-6 (before freeze):** the Go `F`-strip rule followed the registered example (`Fmomx`), not the contradictory wording.
* **Answer keys:** one reader saw the key file names in a directory listing (it reports not opening them). Future packets should keep the keys outside the rated directory.

## Limits
* Model readers only.
* Call vocabulary shares the name stem with `name_hyb`, so its name precision is not evidence.
* The E22 and E23 retention figures come from different row sets.
* Field extraction depends on language conventions, and Go needs the `F`-strip.
* One reference.
