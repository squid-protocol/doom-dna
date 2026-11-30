# E26 results: do the layer findings replicate on new DOOM programs? (2026-11-29)

Hand-written from `results/e26/e26/E26_P1_P2.md`, `E26_FEASIBILITY.md` and `E26_P3_SCORES.md`.
* **Design:** registered at `3cf4bb2` with the frozen wrapper `measure/e26_run.py`. The cell counts (`24401b8`) and the sample key (`3a8eaf5`) were committed before any rating.
* **Readers:** reader 1 Gemini (gemini-4-neon-high), reader 2 a Claude subagent. Gemini was available, so no fallback was used.
* **The programs:** 30 DOOM-family and control programs never measured by E22–E25 (section B of the registration).

## The answer in short
| prediction | result |
|---|---|
| **P1a** controls stay clean (comments, fields) | **PASSED**: all five large controls (cssdoom, doom-fx, doome, macroquad, bubbletea) emit **0** pairs |
| **P1b** controls stay clean (call vocabulary) | **PASSED**: 0 pairs, so the libc defect did not fire |
| **P2** fork matches are precise (VF, name agreement ≥ 0.90) | **PASSED**: 9 of 10 scorable cells (7 of 8 without derp); the miss is broom's fields at 0.897 |
| **P3** the nested order, reader-verified | **FAILED**: both forward cells fall short of 0.5 (D1 0.33, D3 0.30); both strict reverse cells hold (0.20 each) |
| overall reading (registered rule) | **partly supported**: P1a and P2 hold, P3 fails |

## 1. The instruments replicate: clean on unrelated code, precise on forks
* **Controls:** no false matches in any layer on 2,976 functions of code that is not DOOM, including three independent DOOM look-alikes.
* **Forks:** name agreement of 0.90–1.00 in comments and fields on five new vanilla forks (2,094–5,325 functions each). That includes a C++ conversion (cpp-doom) and DOOM Classic inside Doom 3 BFG.
* **A new translation:** doo-cr (Crystal) carried **235 comment pairs at 1.00 name agreement** (descriptive). It is the first language outside the development set where the comment layer is shown to survive translation.
* **Nothing where nothing was copied:** every rewrite (iron-doom, sqldoom), look-alike and small program, including both agent-written COBOL raycasters, emits 0 pairs in every layer.

## 2. The nested order does not replicate at the registered bar
| pair | forward: A kept, B changed | strict reverse: B kept at the strict bar, A changed |
|---|---|---|
| D1 comments against code text | 13 of 40 confirmed (0.33; lower bound 0.19; 6 lineages) | 8 of 40 (0.20) |
| D3 fields against comments | 12 of 40 (0.30; lower bound 0.17; 5 lineages) | 8 of 40 (0.20) |

* **Calibration passed this time.** The readers agreed with the instruments on 7 of 8 "both kept" items in each pair, and on all 8 strict items. The readers agreed with each other on Q0 for 288 of 288 items.
* **Why the forward cells fall short (exploratory reading of the ratings):**
  * The largest group of unconfirmed forward rows is **both layers judged the same**: 14 of 40 in D1, 19 of 40 in D3. The instrument called a layer "changed" that the readers saw as essentially unchanged. Examples are cpp-doom's C-to-C++ edits and doom3-bfg's `::g->` globals, which drop code-text overlap below the 0.6 bar without changing the code.
  * The next group is **both layers changed** (10 and 7).
  * Confirmation varies by program (D1: cydoomgeneric 5 of 7, cpp-doom 1 of 8; D3: d2k 5 of 7, derp 0 of 6, doo-cr 0 of 6).
* **The reverse direction is real.** In 8 of 40 rows in each pair, code text was near-identical (Jaccard ≥ 0.9) yet the comments had changed (D1), or comments were near-identical yet the fields had changed (D3). E25 saw 3 and 4 of 40 at the looser bar.
* **Across all rated items, dissociation in either direction is uncommon.** In the unstratified rows the readers found 3 forward and 0 reverse cases in D1, and 0 forward and 1 reverse in D3, out of 24 each.

## What this means for the framework
* **What survives a test on new programs:**
  * **The layers as instruments.** Each is clean on unrelated code, precise on forks, and the comment layer crosses a new language.
  * **The reliability map,** which says where each layer can be trusted.
* **What does not survive: a stable, nested order of loss.**
  * E25's forward cells (0.60, 0.70) came from the programs the method was developed on. On new programs a third of the forward rows are confirmed.
  * Reverse cases appear at a fifth when tested at a bar the readers agree with.
  * The order's direction is still the more common one (13 against 8, 12 against 8), but the gap is not reliable at this sample size.
* **Most layer disagreements at the instrument level are not real dissociations.** The readers usually saw both layers kept or both changed. The instruments' kept/changed boundary is the weak link: surface edits read as change.
* **The paper's thesis therefore narrows.** Identity is recognisable through several layers, each a distinct, calibrated instrument with its own reliability domain. When layers disagree, it is mostly measurement, and real dissociations in either direction are uncommon. "Code text, then comments, then fields" is at most a tendency, not a demonstrated order.

## Limits
* **Not blind** (registration section A). Program-level survival and E7 placements were seen.
* **Thin lineages:** only one Boom-family program, and one translation large enough to score (doo-cr, descriptive).
* **Model readers only,** although the panel now mixes model families (Gemini and Claude).
* **The forward test sits on the instruments' "changed" call,** which this audit shows is too sensitive on C++ conversions and refactors.
* **The hash seed is pinned at 0.** Under other seeds, E23's call-vocabulary and field arms move by about one pair on doomgeneric (`E26_HASHSPREAD.md`).
