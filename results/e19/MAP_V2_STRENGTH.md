# E19 graded evidence view (Amendment 1) over the five views (Amendment 3), 2026-11-28

Code frozen at 49ee2ea (strength, runner) before the run; smoke test only. Instrumented scope. **Descriptive; E is an evidence measure, not a probability or an accuracy; no variant is the headline; claims below hold across all five views or the range is stated.** Strength scale: -log10 tail of the same-rank null, capped at the common cap per port (gore 2.87, Mocha 2.90, managed-doom 3.02, prboom-plus 3.02), set by structure's 10 rewired draws (null sizes in `strength_summary.json`).

## Graded tier of E at the registered partner's best evidence (full evidence): above the label-permutation null / inside / net negative

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 216 / 9 / 1 | 218 / 7 / 1 | 218 / 7 / 1 | 219 / 6 / 1 | 217 / 7 / 2 |
| mochadoom | 165 / 65 / 14 | 169 / 37 / 18 | 165 / 37 / 22 | 159 / 64 / 21 | 159 / 60 / 25 |
| managed-doom | 209 / 91 / 16 | 209 / 26 / 23 | 205 / 23 / 27 | 147 / 114 / 55 | 147 / 91 / 78 |
| prboom-plus | 213 / 82 / 16 | 217 / 44 / 18 | 218 / 38 / 19 | 222 / 71 / 18 | 220 / 73 / 18 |

Behaviour-blind (names, fingerprints, structure only):

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 215 / 10 / 1 | 218 / 6 / 1 | 218 / 6 / 1 | 219 / 7 / 0 | 218 / 7 / 1 |
| mochadoom | 160 / 84 / 0 | 162 / 16 / 0 | 158 / 16 / 0 | 154 / 87 / 3 | 153 / 87 / 4 |
| managed-doom | 116 / 195 / 5 | 113 / 28 / 5 | 107 / 25 / 2 | 119 / 193 / 4 | 115 / 194 / 7 |
| prboom-plus | 208 / 92 / 11 | 208 / 39 / 9 | 210 / 32 / 8 | 215 / 87 / 9 | 216 / 85 / 10 |

**Rows missing in S1 and S3:** functions whose every static claim is silent in those views have no in-scope candidate and are absent from the rows (rows per view: see `functions` in the JSON; e.g. Mocha 224 of 244, managed-doom 255 to 258 of 316, prboom-plus 275 to 279 of 311). They are not states of this view; the next stage lists them as `unsupported`. Counts in the S1 and S3 columns are therefore of fewer functions.

## Off-diagonal cells of the cross-table (registered state of j* against the tier of E at j*; full evidence)

thin-confirmed = confirmed (two or more families agree, no contradiction) whose E is inside the null or net negative; strong-single = one family agrees (suggested or split) and E is above the null.

| port | cell | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|---|
| gore | thin-confirmed | 2 | 2 | 2 | 1 | 2 |
| gore | strong-single | 55 | 57 | 57 | 33 | 72 |
| mochadoom | thin-confirmed | 1 | 1 | 1 | 0 | 1 |
| mochadoom | strong-single | 72 | 76 | 72 | 59 | 64 |
| managed-doom | thin-confirmed | 0 | 0 | 0 | 0 | 0 |
| managed-doom | strong-single | 117 | 118 | 114 | 37 | 49 |
| prboom-plus | thin-confirmed | 2 | 1 | 1 | 0 | 0 |
| prboom-plus | strong-single | 54 | 57 | 58 | 52 | 72 |

## Partners by positive strength and by net evidence (strict improvements only; functions with a candidate)

| port | j* vs j_S+ (S0 / S1 / S3 / S5 / S6) | j_S+ vs j_E | functions |
|---|---|---|---|
| gore | 6 / 6 / 6 / 5 / 6 | 5 / 5 / 5 / 5 / 3 | 226 / 226 / 226 / 226 / 226 |
| mochadoom | 37 / 26 / 25 / 50 / 50 | 22 / 17 / 16 / 29 / 25 | 244 / 224 / 224 / 244 / 244 |
| managed-doom | 68 / 35 / 30 / 134 / 135 | 13 / 14 / 12 / 33 / 30 | 316 / 258 / 255 / 316 / 316 |
| prboom-plus | 68 / 39 / 37 / 59 / 67 | 21 / 15 / 14 / 27 / 32 | 311 / 279 / 275 / 311 / 311 |

## Weak dissent against agreement (the question 'three strong over several faint?')

For functions where at least two families agree on the registered partner: how many have dissent from channels **below** the registered contradiction bar that exceeds the positive evidence.

| port | S0 | S1 | S3 | S5 | S6 |
|---|---|---|---|---|---|
| gore | 0 of 163 | 0 of 163 | 0 of 163 | 0 of 187 | 0 of 147 |
| mochadoom | 0 of 94 | 0 of 94 | 0 of 94 | 0 of 100 | 0 of 96 |
| managed-doom | 0 of 92 | 0 of 91 | 0 of 91 | 0 of 110 | 0 of 98 |
| prboom-plus | 0 of 162 | 0 of 160 | 0 of 160 | 0 of 170 | 0 of 148 |

## Reading under the range rule (the map cannot say which family is right)
**Holds in all five views (and both evidence configurations where stated):**
* For functions where two or more families agree, faint disagreement below the registered bar **never** outweighs the agreement: 0 of 92 to 187 such functions per port and view. (Dissent itself is not absent: for 50% to 75% of functions the registered partner carries some dissent and for 5% to 35% it exceeds 0.3; it is the registered contradictions, not sub-bar dissent, that matter where families agree.)
* Gore is the most uniform: 216 to 219 of 226 functions are above the null in every view and evidence configuration; prboom-plus is above the null for 68% to 71% of its functions in every view.
* **`strong-single` is common** (one family agrees and E is above the null): gore 33 to 72 functions, Mocha 59 to 76, managed-doom 37 to 118, prboom-plus 52 to 72, in every view. A single strong channel (typically names or call counts) often clears the independence null on its own, so 'above the null' by itself is not corroboration; it does not mean a second family agrees. Corroboration is the registered family count, not the tier.
* Few functions are `thin-confirmed` (agreement that barely cleared the null): at most a handful per port in the views where it can be counted; the table gives the cells.

**Depends on the view, so the range is the finding:**
* managed-doom: 47% to 66% of functions above the null, and 16 to 78 net negative, depending on the view; Mocha: 65% to 69% above (of the functions with a candidate), 14 to 25 net negative.
* The registered partner and the partner by summed positive strength differ for 2% to 3% of gore's functions, 10% to 20% of Mocha's, 11% to 43% of managed-doom's and 12% to 23% of prboom-plus's; the evidence ordering is therefore sensitive to how strength is weighed on the translated ports, most under S5 and S6 for managed-doom.

## Caveats of this stage (all disclosed before reading, none corrected here)
* The common cap is limited by structure's 10 rewired draws (M about 740 to 1,050); a larger draw count would raise it.
* The graded-tier null is a Monte Carlo independence null (clarification in the module docstring); a name channel's null is a fixed pair-level rate; fingerprint strengths are from the pair's own distance against decoys; where a fingerprint partner is out of scope its strength is the floor.
* Functions with no in-scope candidate are absent in S1 and S3 rows (above).
* Not yet run: the agreement curve (M1) and its nulls, M4 to M9, M10, the model audit, the names-free fingerprint run, and the faithful-port floor for the collision counts.
