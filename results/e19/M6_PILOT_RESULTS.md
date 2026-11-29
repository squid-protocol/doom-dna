# E19 M6 pilot: do blinded model readers back the claimed partners, state by state? (2026-11-28)

Plan: `M6_AUDIT_PLAN.md` (pilot first, strict blinding as approved). 145 items: 120 targets (30 per port: gore, Mocha, managed-doom, prboom-plus; 8, 8, 7 and 7 over confirmed, confirmed-with-dissent, suggested, split, seed 194), 20 near-miss calibration items (no right answer among the candidates) and 5 identical-text items. Each item shows the target's blinded body and five blinded chocolate-doom candidates in shuffled order: the registered partner plus decoys from the contributing channel's top five, unlabelled. Two independent readers (13 Claude subagents, Gemini through agy) each rated every item; prompt in `m6_pilot/prompt.md`; per-item ratings in `m6_pilot/claude` and `m6_pilot/gemini`; key in `m6_pilot/key_strict.json`; scoring `measure/e19_audit_analyze.py`. The blinded code batches contain third-party source and are not committed. **This is "rater agreement with the state", never accuracy; it is a pilot; the numbers per port and state are 7 or 8 items each and carry no word.**

## Do the raters agree with each other, and do the checks work
* **Inter-rater agreement is high:** Cohen's kappa 0.89 over all 725 candidate labels, 0.95 on the best-candidate pick; the two raters pick the same best candidate on 139 of 145 items.
* **Near-miss items (no right answer):** Gemini finds no match for 19 of 20, Claude for 16 of 20 (the other four are false alarms, Claude's SAME or best pick on a near-miss).
* **Identical-text items (right answer present and trivially identical):** both raters pick the partner and rate it SAME on 5 of 5.
* Cost and time (measured): the 13 Claude batches took 15 to 30 seconds each and about 73,000 input tokens each (about 0.95 million for the pilot, roughly $3 on a Claude-class model); Gemini's 13 batches took tens of minutes through agy at four in parallel; full 594-target run is about 4 times that.

## Do the readers back the claimed partner (both raters pick it among the five candidates)
| state | items | both raters pick the claimed partner | strict consensus SAME | broad consensus SAME or SIMILAR |
|---|---|---|---|---|
| confirmed | 32 | 32 | 26 | 32 |
| confirmed-with-dissent | 32 | 31 | 27 | 31 |
| suggested | 28 | 20 | 19 | 23 |
| split | 28 | 16 | 13 | 16 |

| port | items | both pick claimed | strict consensus SAME | broad consensus | neither finds any candidate |
|---|---|---|---|---|---|
| gore | 30 | 30 | 29 | 30 | 0 |
| Mocha | 30 | 26 | 25 | 27 | 3 |
| managed-doom | 30 | 22 | 22 | 23 | 7 |
| prboom-plus | 30 | 21 | 9 | 22 | 6 |

## Reading (pilot; descriptive; the claims below are about this sample of 120 targets, pooled over ports)
* **Reader support falls along the states in the order the families predict:** every confirmed partner and 31 of 32 with-dissent partners are picked by both readers, against 20 of 28 suggested and 16 of 28 split. A split state is where one family agrees and another contradicts; the readers back it a little over half the time.
* **Dissent does not make the partner less credible to the readers:** confirmed-with-dissent partners are picked as often as confirmed ones (31 against 32 of 32); the dissent in those pairs was not broken down by channel here (the map notes show structure contradicting most on the translated ports, which this pilot does not test), and the readers side with the partner.
* **Port differences are large:** gore's partners are picked 30 of 30, Mocha 26, managed-doom 22, prboom-plus 21; on prboom-plus the readers rate most claimed partners SIMILAR, not SAME (strict consensus 9 of 30, broad 22 of 30; Claude gives SAME to 11 and Gemini to 18), consistent with a C port of a different generation that does the same job with different details.
* **Both readers find no candidate for 10% to 23% of the targets on three ports** (managed-doom 7 of 30, prboom-plus 6, Mocha 3; gore 0): either the claimed partner is not a port of the target or the anonymised body gave too little to see it.

## Caveats (stated, not corrected)
* The readers see anonymised code; with identifiers renamed they judge mostly structure and flow, so this audit is **not independent of the text and structure families** (independent of names and call counts and lesions only), and Claude is also the likely author of the analysis.
* The claimed partner is one of five candidates and the decoys come from the same channel's top five: this is an easier task than finding the partner in the whole reference (chance for picking the claimed partner among five is 0.2).
* Per port and state the cells are 7 or 8 items, far below the 20 required for any qualitative word; only the pooled-over-ports rows (28 to 32 items) are reported as sample statements, and they mix four ports.
* Bodies are cut at 80 lines; numeric constants and switch tables are not blinded; no known-translation control exists for Java, Go or C#; the Claude near-miss false alarms (4 of 20) show Claude is somewhat more willing to find a match than Gemini.
* The strict blinding result is the registered one; the looser-blinding sensitivity (field names kept) planned for the pilot has **not** been run.
* The scoring script was tested on Claude's ratings alone before both sets were scored, so the Claude calibration numbers (16 of 20, 5 of 5) were seen before the final analysis.

## Decision for the full run
The pilot supports running the full audit (594 targets): the two raters agree strongly, the calibration items behave, and reader support separates the states. The cost is small (about $12 on the Claude side) and Gemini's time is the constraint (hours, four in parallel). The open choices are whether to run the looser-blinding sensitivity first on 40 items.
