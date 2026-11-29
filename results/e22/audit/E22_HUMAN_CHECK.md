# E22 human spot check (owner as third reader; limits check, not a registered prediction)

Agreement of the owner with the two-model consensus (SAME vs not; undecidable counts as disagreement): 15/20

* emitted: owner says SAME on 14 of 14 decided items (0 undecidable)
* decoy: owner says SAME on 5 of 6 decided items (0 undecidable)

| item | program | stratum | owner | claude | gemini |
|---|---|---|---|---|---|
| H01 | mochadoom | emitted | SAME | SAME | SAME |
| H02 | mochadoom | emitted | SAME | SAME | SAME |
| H03 | managed-doom | emitted | SAME | SAME | SAME |
| H04 | room4doom | emitted | SAME | SAME | SAME |
| H05 | managed-doom | emitted | SAME | SAME | SAME |
| H06 | kocoa-doom | emitted | SAME | SAME | SAME |
| H07 | room4doom | emitted | SAME | SAME | SAME |
| H08 | managed-doom | emitted | SAME | SAME | SAME |
| H09 | room4doom | emitted | SAME | SAME | SAME |
| H10 | mochadoom | decoy | SAME | DIFFERENT | DIFFERENT |
| H11 | room4doom | decoy | SAME | DIFFERENT | DIFFERENT |
| H12 | managed-doom | emitted | SAME | SAME | SAME |
| H13 | room4doom | emitted | SAME | SAME | SAME |
| H14 | managed-doom | decoy | DIFFERENT | DIFFERENT | DIFFERENT |
| H15 | managed-doom | decoy | SAME | DIFFERENT | DIFFERENT |
| H16 | managed-doom | emitted | SAME | SAME | SAME |
| H17 | kocoa-doom | decoy | SAME | DIFFERENT | DIFFERENT |
| H18 | managed-doom | emitted | SAME | SAME | SAME |
| H19 | kocoa-doom | emitted | SAME | SAME | SAME |
| H20 | room4doom | decoy | SAME | DIFFERENT | DIFFERENT |

## Reading (2026-11-29)
* **Real pairs:** all 14 emitted comment pairs the owner rated were called SAME, agreeing with both model readers. This includes managed-doom (6), room4doom (4), Mocha (2) and Kocoa (2).
* **Decoys:** the owner caught 1 of 6. The one caught (H14) pairs an 80-line function with a 13-line one. The two model readers caught all 6.
* **What this means:** on masked, comment-stripped translated code, a quick human pass confirms that the real pairs look like the same routine, but it does not separate them from wrong pairs (decoys look the same to this reader). The model readers' decoy result (1 of 56 confirmed in the full audit) is therefore the stronger evidence for precision. A discriminating human check needs more time per item or unmasked code.
* **Conditions:**
  * The line-alignment aid (A-5) was on for all 20 items. Decoys get alignments too, which may have pushed toward SAME.
  * One reader, one pass.
  * Not re-rated after the answer key was shown: the five missed decoys are now known to the reader.
