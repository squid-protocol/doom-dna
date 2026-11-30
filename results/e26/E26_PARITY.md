# E26 parity check (PYTHONHASHSEED=0)

doomgeneric (an E22/E23 program) run twice in separate processes: through the full wrapper, and through the frozen
modules with only the output roots moved. Byte-for-byte comparison of every output file:

* e22/comment_arm/pairs_doomgeneric_codekept.csv: identical
* e22/comment_arm/pairs_doomgeneric_entrapment.csv: identical
* e22/comment_arm/pairs_doomgeneric_fullgap.csv: identical
* e22/comment_arm/pairs_doomgeneric_primary.csv: identical
* e22/comment_arm/pairs_doomgeneric_strict.csv: identical
* e22/comment_arm/pairs_doomgeneric_unmasked.csv: identical
* e22/comment_arm/summary_doomgeneric.json: identical
* e23/arms/pairs_doomgeneric_F_primary.csv: identical
* e23/arms/pairs_doomgeneric_F_s2.csv: identical
* e23/arms/pairs_doomgeneric_V_primary.csv: identical
* e23/arms/pairs_doomgeneric_V_s2.csv: identical
* e23/arms/summary_doomgeneric.json: identical
* e22/monitor/profile_doomgeneric.csv: identical
* e22/monitor/summary_doomgeneric.json: identical

**Parity: PASSED**
