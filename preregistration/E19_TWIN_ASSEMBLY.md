# E19 (DRAFT v1, 2026-11-28): how many functional twins can be certified at all, and how far does a tiered evidence assembly get

**Status: DRAFT; two independent design reviews and a dated reconciliation before any assembler output is scored.** Builds on E12 (method ladder), E15 to E17 (lesion screens, call-count profiles), E18 (DoomGraph layers). Nothing in this file has been run as a test of the hypotheses below.

## Why
Every method we have for pairing a port's functions with `chocolate-doom`'s fails somewhere different: fingerprints find nothing for Go, seeds and extension find almost nothing for Java, call-count profiles cover only the functions the 77 demos reach, names undercount renamed ports. E12 also showed that the ranking of methods depends on the truth used (Kendall tau 0.48 between two truths, prediction P7). Two questions follow, and they are answered separately:

* **Part A (the ceiling):** even with the best evidence available in demo mode, how many of a port's functions can be *certified* as having a twin, how many certified as having none, and how many cannot be decided by any tier? That fraction is a result in itself: it says how hard twin-finding is under the most favourable conditions we can build.
* **Part B (the assembly):** if the methods are treated as evidence with calibrated confidence and applied strictest first, each accepted pair removing its two functions from the pool and anchoring what follows (a scaffold), does the assembled result beat each method alone and the same evidence fused in one pass, with and without names?

## Disclosures (the direction of the hypotheses is not blind)
The authors know: E12's per-rung numbers on every port; E15's results on faithful ports; E17's Mocha analysis (run as exploratory output on 2026-11-28, lesion distance did not beat call counts on name-agree pairs, 6 usable strict pairs); a quick unregistered call-count calculation on 2026-11-28 (top-5 against the name key: gore 93%, Mocha 95%, managed-doom 96%, prboom-plus 99%; testable share of functions 71%, 45%, 40%, 48%). The gore lesion screen is still running and its outcome has **not** been read. Gore's lesion channel enters only after E17's gore analysis is frozen and read; until then gore runs without it, which is the pre-declared fallback, not a deviation.

## Evidence families and channels (fixed now; nothing tuned on the test ports)
Channels in the same family are **not independent** and are never counted as two votes:

| family | channels | what it can see |
|---|---|---|
| text | **N** names (prefix-stripped, case-folded), **F** fingerprint twins (E12 F0 and F1c, pooled K = 25 cutoff) | the code as written |
| structure | **G** fused Gromov-Wasserstein reciprocal hits (E12 G2), **S** the seed set, **X** extension from a scaffold (E12 E3c mechanics, scaffold supplied by the stage rather than by S) | call-graph shape plus per-function measurements |
| behaviour | **C** clean call-count profile on the demos (log1p entries, mean L1 over co-reached demos; at least 5 demos reached), **L** lesion phenotype distance D (E15 definition; only where a lesion screen is frozen) | what the function does in the running game |

Every channel produces, per (port function, reference function) candidate, a score and a rank; the assembler uses them only through the calibrated confidence below.

## Part A: the certifiability ceiling (descriptive; no pass or fail)
For each port, every code function is placed in exactly one cell by the **strongest tier that decides it**. Tiers are cumulative evidence, not methods:

* **T0 name:** a unique prefix-stripped name partner exists in the reference.
* **T1 reached:** the function runs in at least 5 of the demos both ports replay (the demo-mode requirement for any behavioural evidence); otherwise it is **unreachable by demos**.
* **T2 behaviour-agrees:** T1 and the call-count profile is within the 5th percentile of the random cross-port distance, and (where a frozen lesion screen exists) lesion distance D is within its 5th percentile and the same call-profile class (E17's confirmation definition).
* **T3 independent review:** a blinded two-rater model review (below) rates the pair "same" or "similar role".
* **T4 substitution (exploratory, optional):** where the port builds and replays identically, swapping the candidate function for the reference function's compiled behaviour and replaying the demos gives identical digests. Reported only for the faithful C ports that make it possible; not required for any hypothesis.

Reported per port, with Wilson intervals: the share of functions **certified as twins** at each tier and at "any tier", **certified as having no twin** (reached, and no candidate in the pool is T2 or T3 consistent), **undecidable** (unreachable by demos and no review verdict), and the share where tiers **disagree**. Headline sentence, fixed now: "Of the N code functions in port P, X% can be certified as having a reference twin, Y% as having none, Z% cannot be decided by any tier we have." No threshold is registered for X; the point of Part A is to measure it.

## The independent review tier (T3 and truth set R)
* **Sample:** pairs drawn from the **union** of every channel's proposals plus a random sample of non-proposed pairs (so recall and missed matches are estimable, not only precision); stratified by port, channel agreement and function size; target 300 pairs per held-out port (Mocha, gore), 150 per development port. Sampling seed and strata fixed in the commit that registers this file.
* **Blinding:** the rater sees only the two function bodies with identifiers renamed to positional tokens (`f1`, `v1`, ...), string literals and comments removed, no file paths, no method labels, no scores. Where the language is not C-like the same rule applies. Names are therefore unavailable to the rater, which is stricter than E12's audit.
* **Raters:** two independent model raters (Claude and Gemini), each rating every pair, prompts fixed in the commit. Label: SAME (same job), SIMILAR (same role, different job details), DIFFERENT, CANNOT TELL. A pair is in truth set R only if both raters agree on SAME or SIMILAR (R+) or on DIFFERENT (R-); disagreements and CANNOT TELL are reported and excluded.
* **Calibration:** 40 pairs per port with known answers (20 identical-text pairs and 20 deliberately wrong shuffled pairs) are mixed in; a rater below 0.90 accuracy on them invalidates its run. Inter-rater agreement is reported as Cohen's kappa; **if kappa is below 0.60 the review tier is descriptive only** and no hypothesis below is judged against R.
* **Human spot check:** the owner, or a person the owner names, adjudicates 30 pairs the raters disagreed on, reported but not used to alter any label.

## Part B: the assembler
**Development ports:** `managed-doom`, `prboom-plus` (E15's two frozen ports) with `chocolate-doom` as reference. **Held-out test ports:** `mochadoom` (Java) and `gore` (Go). Calibration uses development ports only; the test ports are scored once.

**Confidence.** A pair's confidence is a logistic model with one feature **per family** (the best channel score within the family, converted to a within-port percentile rank, plus whether it is the family's reciprocal best hit), plus a size term (E17's SFS size-aware term), fitted on development-port pairs against the *development truth* (name key where it is unambiguous, T2 elsewhere). The coefficients are written to `results/e19/confidence_frozen.json` before any test-port pair is scored.

**Tiered procedure (stages and cutoffs fixed now):**
1. **Stage 1 (certain):** accept a pair when it is a reciprocal best hit in at least two **different families** and its calibrated confidence is at least the value at which the development precision was 0.95. One-to-one: an accepted pair removes both functions from the pool.
2. **Stage 2 (scaffolded):** with stage 1 as the scaffold, recompute structure scores restricted to the remaining pool (X channel, 1 hop from scaffold); accept pairs at confidence cutoff for development precision 0.85, again one-to-one.
3. **Stage 3 (fill):** repeat with the cutoff for development precision 0.70, up to the rung's volume N.
4. Every accepted pair is labelled with its stage; confidence is never raised by the stage.

**Arms (each emits a strict one-to-one list; compared at matched volume N = 50, 100, 250 and at the full list):**

| arm | description |
|---|---|
| S1 to S6 | each channel family alone: names (N), fingerprints (F), structure (G+S+X as E12 E3c), behaviour (C), lesion (L), SFS-score alone |
| FLAT | all families fused in one pass by the same confidence model, no elimination, no scaffold |
| PROG | the tiered procedure above |
| PROG-noN | PROG without the name channel (names also withheld from the confidence model's features) |
| PROG-noB | PROG without the behaviour family |
| PROG-noT | PROG without the text family (names and fingerprints) |
| SHUF | PROG with candidate lists shuffled within function-size x reach strata (chance control, 200 draws) |

Names are never a **truth** for an arm that uses the name channel; arms are scored against every truth set that does not contain their own evidence (**leave-channel-out scoring**): an arm using C is not scored against T2; an arm using N is not scored against the name key; an arm using L is not scored against lesion-confirmed pairs. The R sets (review) are independent of all channels and score every arm.

## Hypotheses (primary unless marked)
* **H-1 (primary):** on each held-out port, PROG at N = 250 has precision at least 0.05 above the best single-family arm (S1 to S6, each scored against its leave-channel-out truth), with a function-clustered bootstrap interval for the difference entirely above 0, judged on **R+ / R-** (independent of all channels) and on the name key for arms that do not use N.
* **H-2 (primary):** PROG exceeds FLAT in recall at precision >= 0.85 by at least 0.05 on at least one held-out port, interval above 0. If PROG does not beat FLAT, progressive elimination did not add information and the result is reported as such.
* **H-3 (descriptive):** names-free: PROG-noN's recall at precision >= 0.85 as a fraction of PROG's, per held-out port. Pre-declared reading: at or above 0.80 is "names are not carrying the result".
* **H-4 (descriptive, Part A):** the certifiable and undecidable shares per port as defined above, with intervals, reported before and after adding T3 to show what an independent reviewer adds beyond behaviour.
* **H-5 (descriptive):** error propagation: among PROG stage-2 and stage-3 pairs, the share wrong when their nearest scaffold neighbour (in the call graph) is wrong versus right.
* **H-6 (descriptive):** drop-one: precision and recall at N = 250 for PROG, PROG-noN, PROG-noB, PROG-noT, naming the family each port depends on most.
* **Pre-declared null:** if H-1 fails on both ports, the evidence families are not independent enough for assembly to add anything on translations; Part A still stands.

## Limits
Two held-out ports are two points. The call-count channel can only see functions the 77 demos reach (about 62% to 73% of a port's functions by the clean runs), so every arm using C or L is blind outside that region by construction. A model review is not ground truth; it is an independent reading that can be wrong where code looks alike but behaves differently, and Java and Go bodies compared with C are harder to read than C with C. Reference is `chocolate-doom` for every port, not `linuxdoom`; the E12 `linuxdoom`-based numbers are not comparable. Gore has 74 of 77 demos in its clean run (three fail in its own clean build); counts use the demos common to both.

## Stopping and amendments
Nothing is scored until the review truth set R is complete and kappa is reported. If the confidence model's development fit has AUC below 0.70, the assembler is not run and the failure is reported. Any change after registration is a dated amendment with the reason; a defect found after a test port is scored is reported as a deviation and the arm is re-run, with both results shown.

## Deviation log
(empty)
