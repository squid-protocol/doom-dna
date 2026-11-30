# Exploratory: string literals and numeric constants as layers (2026-11-29, not registered)

Code: `measure/exploratory_literal_survival.py`, run once; numbers are in `summary.csv`. The literal text is third-party and stays out of git.

## Method
* **Strings:** double-quoted literals outside comments, lowercased, with whitespace collapsed. At least 4 characters, including a letter.
* **Numbers:** integer, hex and float literals of absolute value at least 100, value-normalised.
* **Survival:** the share of linuxdoom 1.10's distinct items found anywhere in the program.

## Strings survive translation strongly
* **Translations:** Mocha 81%, Kocoa 63%, managed-doom 56%, doom-scheme 53%, gore 52%; dartdoom 0.8%.
* **C forks:** 67% to 83%. **Boom family:** 50% to 60%.
* **Controls:** unrelated programs 0.1% to 0.4%; Quake and Quake II 2.5% and 0.9%.

## From-scratch rewrites keep forced strings
room4doom keeps 30% and helion 18%. The strings they keep are **WAD-format names any DOOM engine must use**:
* sprite names (`troo`, `spid`, `bal7`);
* texture names (`sw2zim`, `firelav3`);
* map names (`e3m2`, `map01`);
* command-line flags (`-record`).

So strings split into two sub-layers:
* **Forced strings**, fixed by the data format. They agree without copying, like an analog.
* **Free strings** such as messages and error text. These are copy evidence, like comments.

This fits the pressure reading of the stability order: layers erode unless something holds them in place, and the WAD format holds these.

## Numbers do not work as a plain set
* **The table effect:** linuxdoom's 6,391 distinct numbers of at least 100 are mostly the trigonometry tables of `tables.c`. Survival is about 99% for a port that carries that file and about 4% for one that computes it.
* **Without `tables.c`:** 292 numbers remain. Ports keep 82% to 97% of them, but unrelated programs keep 65% to 74% (curl 74%, nginx 65%), because values such as 256, 1024 and 65536 are common everywhere.
* **What would work:** a constants layer needs rarity weighting (as binary-diffing tools use), or per-function constellations of constants.

## Next
* **Function-level arms, as in the E22 comment arm:**
  * free strings and forced strings as separate layers;
  * rare constants, weighted by inverse frequency across unrelated programs;
  * the scanner's `calls_out_to` callee names as a "call vocabulary" layer. For example, `P_TryMove` and managed-doom's `TryMove` call the same five functions.
* **A forced-string list:** derive WAD lump, sprite, texture and sound names from the IWAD directory, so the two sub-layers can be told apart mechanically.

## Function-level check of four candidate layers (2026-11-29, exploratory, `measure/exploratory_layers_fn.py`)
**Method:**
* **Matching:** linuxdoom against each program, per layer. Reciprocal best hit on Jaccard similarity of each function's set, with ties skipped and Jaccard at least 0.5.
* **Truth:** names agree, by the E12 key or by Amendment 1's stem. This is a lower bound for renamed ports.
* **Controls:** every emitted pair counts as false.
* **No decoy cutoff:** this is a first look, not a registered test.
* **Forced list:** 4,514 names from DOOM1.WAD and Freedoom 1/2: lumps, sprite prefixes, sound and music names, flats and textures.
* **Reading the table:** each cell is the number of pairs at the share whose names agree.

| layer | C forks | Boom family | translations | rewrites | controls |
|---|---|---|---|---|---|
| **call vocabulary** (callee names, prefix stripped) | 146 to 243 at 0.92 to 0.97 | 86 to 156 at 0.72 to 0.92 | gore 164 at 0.99, Mocha 153 at 0.95, Kocoa 124 at 0.94, dartdoom 107 at 0.98, managed-doom 48 at 0.88, Scheme 26 at 0.92 | 1 to 10 | 0 to 5 false pairs |
| **fields touched** (`->x`, `.x`) | 194 to 246 at 0.92 to 0.99 | 136 to 186 at 0.74 to 0.93 | dartdoom 133 at 0.93, Mocha 136 at 0.85, Kocoa 80 at 0.85, managed-doom 56 at 0.70; gore 0 (Go capitalises exported fields), Scheme 2 (no dot access) | **room4doom 82 at 0.56** | 0 to 5 |
| **free strings** | 9 to 63 at 0.81 to 0.96 | 12 to 20 at 0.79 to 0.92 | Mocha 41, Kocoa 33, gore 31, Scheme 28 at 0.86 to 0.93 | 0 | 0 to 2 |
| **forced strings** (WAD names) | about 20 at 0.82 to 1.00 | 11 to 14 at 0.79 to 0.85 | Mocha and Kocoa about 0.63; **managed-doom 10 at 0.00** | room4doom 7 at 0.29 | 0 to 1 |
| **rare constants** | 1 to 2 | 1 to 3 | 2 to 3 | 0 to 1 | 0 to 1 |

**Reading (descriptive):**
* **Call vocabulary and fields touched are strong layers that survive translation.** Of linuxdoom's eligible functions, 435 have at least 2 callees and 395 touch at least 2 fields.
  * **Call vocabulary is built from names:** the names of the neighbours. Expect it to co-vary with the name layer.
  * **Fields reflect the data model,** and the data model survives even a from-scratch rewrite: room4doom has 82 field pairs, more than half agreeing by name.
  * Field matching fails where a language renames fields systematically: Go capitalises exported fields, and Scheme has no dot access.
* **Forced strings match the wrong function much more often than free strings in translations and rewrites** (managed-doom 0 of 10, room4doom 2 of 7). They tell you which lumps a function touches, not which function it is. This confirms the split: forced strings are shared format, free strings are copy evidence.
* **Rare constants are too sparse per function** to be a layer: only 5 linuxdoom functions have at least 2. Constants live in tables, not in function bodies.
* **Limits:** no decoy cutoff, and name agreement is the only truth here. A registered arm would follow E22's comment-arm design: decoys, controls, a blind audit, masking.
