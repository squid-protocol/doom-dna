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
