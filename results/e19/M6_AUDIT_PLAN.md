# E19 M6: model-review audit of what the states mean. Plan for approval (2026-11-28; nothing launched)

**Purpose (per the registration, section G M6, and Amendments 2 and 3).** A calibration of the registered states, not a truth: do two blinded model readers, who see only code, find the claimed partner more similar than other plausible candidates, state by state? The output column is **"rater agreement with the state"**, never accuracy. The raters read code as the text and structure families do, so they are independent of names and behaviour only; Claude is also the likely author of this analysis.

## Sampling (fixed now)
* **View and form:** the registered view S0 and the full-evidence configuration define the strata and the M3 list (Amendment 3 section E); the same audit is repeated on S5 only for strata that differ.
* **Per port, per auditable state:** a uniform random sample of min(40, N) functions, weight N/n, seed 194. Registered S0 states present: confirmed, confirmed-with-dissent, suggested, split (no `opposed`, `unsupported` or `unobservable` exist under S0, so there is nothing to inspect for those).
* **Counts (S0):** gore 121 (145 / 18 / 31 / 32 per state, sampled 40 / 18 / 31 / 32), Mocha 160, managed-doom 160, prboom-plus 153 = **594 target functions**. The 40 strongest conflicts of M3 are a separate, labelled list and not part of the weighted estimate.
* **What each rater sees for a target:** the port function's body and a **candidate set of up to five reference (chocolate-doom) bodies in shuffled order**: the registered partner j\*(i) and up to four decoys from the same channel's top five (the channel that contributed most to the pair), with no label of which one is claimed. The rater says which candidate, if any, is the same function ported or a close port, and gives SAME / SIMILAR / DIFFERENT / CANNOT TELL for each candidate.
* **Calibration:** per port 20 near-miss negatives (same size, similar callee count, different function) mixed in; per port 20 identical-text pairs (chocolate-doom against prboom-plus bodies, same language) as an attentiveness check only. **No known-translation control exists for Java, Go or C#** (stated: the 0.90 bar of Amendment 2 for known translations cannot be applied).

## Blinding (fixed now; the hard part)
User-defined identifiers renamed to positional tokens; comments and string literals removed; language keywords, built-in types and common library calls kept; bodies cut at 80 lines as E12's audit did (a stated limit). Numeric constants and switch tables that identify a Doom function are **not** blinded (stated leak, per Amendment 2). Implementation needs a per-language renamer (C, C#, Java, Go); **choice for you below** on how aggressive it is.

## Raters and outputs
Two independent readers: Claude subagents and Gemini (the agy lane), each rating every target; both given the same fixed prompt (committed with the samples); cross-tabulation of Claude x Gemini labels per state, strict consensus (both SAME), broad consensus (both SAME or SIMILAR), kappa and PABAK per state, CANNOT TELL kept as a category, a stratum with more than 30% disagreement or CANNOT TELL flagged; **disagreements and CANNOT TELL are reported, never dropped**; 30 disagreement pairs and 30 agreed pairs for the owner's spot check. The share of targets where a rater picks the claimed partner among the candidates, by state, with exact intervals; no significance claim.

## Cost and time (estimates; not measured)
* About 5,600 input tokens per rating task (the target plus five candidates plus the prompt), 594 targets x 2 raters = 1,188 tasks, about **6.7 million input tokens**; a Claude-class model at about $3 per million input tokens is **roughly $20 plus small output cost**; Gemini cost depends on your agy plan and was not estimated. Gemini's agy calls took several minutes each in the earlier reviews, so a full run is **hours of wall time** unless batched.
* **Pilot first (recommended):** 30 targets per port (120 targets, 240 rating tasks, about 1.3 million tokens, **about $4**), to test the blinding, the prompt, rater agreement and the real cost before committing to the full 594.

## Decisions for you
1. **Pilot first (120 targets) or the full 594 at once?** I recommend the pilot.
2. **Blinding strictness.** (a) Rename every identifier except keywords, built-in types and a short library list (strict: raters judge mostly structure, which makes the audit nearly the same view as the fingerprint and structure channels); (b) also keep field and struct member names (looser: keeps semantic hints that survive translation, closer to what a human porter would read, but leaks more). I recommend (a) for the registered audit and (b) as the pilot's sensitivity.
3. **Spend:** approve roughly $4 for the pilot and about $20 plus Gemini usage for the full run?
