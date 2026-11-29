# E20 feasibility pass 2: results (2026-11-28; counts and rates only; controls only)

Plan: `RUN_PLAN_PASS2.md`, frozen in commit bb6c814 ("FROZEN (binder and rules) before pass 2") before any swap outcome was read (only the A_FirePistol identity validation, 65 of 65, preceded it). One run on the frozen build, no rule change, no second run, no pass 3. Machine-readable: `feasibility_summary_pass2.json`; raw rows (6,869 demo runs) at `/srv/storage_16tb/projects/doom-e7-work/e20/pass2/controls_pass2.jsonl` (sha256 in `checksums_pass2.txt`). No method-chosen pair was built or read; the decoy exclusion list was EMPTY (name-agree after prefix stripping only), a stated weakening that can only raise decoy pass rates.

## Gates
| Gate | Result | Passes? |
|---|---|---|
| Switch-off (hooked build) | 77 of 77 byte-identical | yes |
| Identity swaps | 20 of 20 | yes |
| Stub FAILS on observable X | 20 of 20 observable, 20 of 20 FAIL (18 div, 1 hang, 1 crash); constant return FAIL 6 of 6 | yes |
| Execution counter | VOID 0 of 316 swaps | yes |
| Rewritten-but-equivalent control | 20 of 20 PASS (not gated) | n/a |
| Positive panel (identical text, prboom-plus) | 29 of 29 PASS (100%; 95% CI 88-100%); 5 of the 34 listed (A_BrainDie, A_BrainPain, A_PainDie, A_SpawnSound, A_StartFire) are entered by no demo; intent-to-treat 29 of 34 = 85% | **yes** (gate on scorable) |
| Decoy gate | **n = 32 < 40: UNMET.** Observed 0 of 32 (0%), exact one-sided 95% upper bound 8.9%, cluster-adjusted 8.9% (ICC 0), two-sided CP [0, 10.9%] | **no (n)**; rate and bounds would pass |
| S5 as a whole | switch-off, identity, stub, panel pass; decoy gate unmet for n, so by the amendment S1 is exploratory | **not met** |

## Decoys (prboom-plus Tier 1 gate set = strict + relaxed, observable X; all 20 X observable)
* Pool, before binding (sum over the 20 X, donor-eligible = reached by >= 5 conformant demos, callees active, not name-agree): strict-signature 466 candidates, 242 donor-eligible, 81 size-matched (13 X have one); relaxed-only signature 18, 2 donor-eligible, **0 size-matched**; wrong-body pool 72 (9 X); within-engine 253 (15 X). 5 X have no strict decoy of any kind.
* Binding of the 81 size-matched strict candidates: Tier 1 32 (39.5%), Tier 2 1 (1.2%), UNSCORABLE 48 (59.3%). Reasons: callee arity or type mismatch 16, callee without host counterpart 16, undeclared identifier 8, missing field or type (not rescued by the shadow rule) 4, helper depth 4. Relaxed tier: 0 candidates, so 0 bound. Pair-level UNSCORABLE above the 25% caution level.
* Draw: cap 3 per host and tier gave 12; the cap was raised to 11 (pools exhausted) giving **32** Tier-1 decoys, from only **5 host functions** (A_PosAttack 11, A_CPosAttack 11, A_FatRaise 7, A_FirePistol 2, PIT_StompThing 1): heavily clustered.
* Per-kind pass rates (all decoys FAIL): strict 0/32 (upper 8.9%); relaxed 0/0 (empty); wrong-body 0/11 (upper 23.8%, 6 X); within-engine 0/35 (upper 8.2%, 14 X); Tier-2 strict 0/1. All kinds 0/78 (upper 3.8%). Fail kinds on strict decoys: 30 divergence, 1 crash, 1 length. Decoy crash plus hang 2 of 78.

## Tier 2 (shadow-field rule)
* Binding: only 1 of 81 strict candidates needed and got the shadow rule (P_InitTagLists for P_RespawnSpecials; 2 shadow fields, firsttag and nexttag); it FAILED (divergence). Tier-2 decoy stratum: n = 1; no bound statement possible. Tier 2 does not rescue binding: the dominant causes are callee arity, missing callees and undeclared identifiers, which the rule does not address.
* Forced-shadow identity (true twin with k of its own accessed host fields moved to the empty store): k = 1: 4 of 18 PASS, 14 FAIL (6 crash from NULL pointer fields, 8 divergence); k = 2: 3 of 17 PASS, 14 FAIL (2 crash, 11 divergence, 1 length). So a true twin passes Tier 2 only about one time in five when it reads a shadowed field first: **a Tier-2 FAIL carries little information**, as stated in the plan (expected, not a defect). Tier-2 stub: 20 of 20 FAIL (same as stub).
* Store behaviour: no lifecycle crash at k = 0; identity swaps and panel ran on the hooked build with 77 of 77 and 0 mismatches. Stale-state evidence: records created 2,647 (k=1) and 3,002 (k=2), freed 2,119 and 2,281, and **every freed record was non-zero (2,118 of 2,119; 2,281 of 2,281)**, i.e. the swapped body did write state that the clearing hooks then discarded at free or level load; the rest remained live at exit. One Tier-2 decoy made 926 million store lookups and created 447k records (performance hazard, 38 demo runs).

## Other positives (ungated, per donor)
* Panel near-identical (48 listed, 43 reached): 27 PASS, 0 FAIL, 16 UNSCORABLE (callee arity, missing callees such as P_SetTarget, comperr, realloc; undeclared prboom-only identifiers).
* crispy-doom: 125 identical-text functions in the screened files, 81 host-eligible, 20 sampled: 20 of 20 PASS. doomgeneric: 184 identical, 125 eligible, 20 sampled: 20 of 20 PASS.

## Cost and hazards
Build 4.6 s (316 alternates linked); run 1,476 s wall at 6 workers (7,920 s single-process, 6,869 demo runs). Glue lines mean/max: identity 3.2/4, panel 3.0/4, decoys 3.5/6, Tier-2 identity 5.3/6 (budget 60). Hazards: (1) **recursive functions** (P_CrossBSPNode): the swapped body recurses inside the donor copy, so dispatch count (24,424) is below the clean entry count (407,022) on 130 PASS runs; PASS stands (execution counter equals dispatch count) but the "dispatch = clean entries" check does not apply to recursion; (2) macro-wrapped struct typedefs and function-pointer typedefs were missed by the first indexer (fixed before any swap run, logged); (3) relaxed signature tier is empty in practice for these 20 X; (4) decoy concentration in 5 hosts.

## What this means for the registration (not edited)
The decoy gate cannot be met as written with these 20 functions: the pool yields 32 bound prboom-plus Tier-1 strict+relaxed decoys, below the 40 required, from 5 hosts; the rate (0%) and bounds (<= 8.9%) are fine. The relaxed tier as defined (typedef and const only) adds nothing; Tier 2 binds 1 pair and its FAILs are weak evidence. Per the amendment the consequence is S1 exploratory (decoy n unmet), not another round.
