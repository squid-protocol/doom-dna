# E20 feasibility phase: results (2026-11-28; counts and rates only)

Run plan: `RUN_PLAN_FEASIBILITY.md` (frozen in commit ac598ef before the controls). One control run on the frozen build; no shim change after any control outcome, so there is no second run. Machine-readable: `feasibility_summary.json`; raw per-demo rows (1,897 demo runs) at `/srv/storage_16tb/projects/doom-e7-work/e20/controls_run1.jsonl` (sha256 in `checksums_run1.txt`). No method-chosen pair was built or read.

## Gate checks (S5, v2 thresholds, unchanged)
| Gate | Result | Passes? |
|---|---|---|
| Switch-off build replays all 77 demos byte-identically to the clean host digests | 77 of 77 | yes |
| Identity swap pass >= 95% of attempted X (v1's 100% also met) | 20 of 20 | yes |
| Positive control pass >= 95% | 2 of 2 (n far too small; see below) | yes, on n = 2 |
| Stub must FAIL on observable X; observability | stub FAILED on 20 of 20 (all observable) | yes |
| Decoy pass in the observable stratum <= 10% (> 30% stops) | 0 of 29 (0%) | yes (proceed confirmatorily on this gate) |
| Void rate | 0 of 97 swaps | yes |
| Constant-return must FAIL on observable X | FAIL on 6 of 6 (14 void X: not applicable) | yes |

Caveats that the numbers do not hide: only 2 of 20 host functions have an identical or near-identical prboom-plus text, so the positive-control gate rests on n = 2; the decoy rate rests on 29 decoys from 15 host functions (9 of them with a prboom-plus decoy), the upper 95% bound of 0 of 29 is about 12% (Clopper-Pearson), so "<= 10%" is met by the point estimate but is not statistically established; 5 of 20 host functions have no signature-compatible, non-name-agree donor at all.

## Per control (X = 20 host functions)
| Control | PASS | FAIL | VOID | UNSCORABLE | Glue lines (mean, max; generated + shim used) | Run cost |
|---|---|---|---|---|---|---|
| (a) identity swap | 20 | 0 | 0 | 0 | 3.2, 4 | 827 demo runs, 869 s |
| (b) no-op stub | 0 | 20 (18 divergence, 1 hang, 1 crash) | 0 | 0 | 3, 3 | 70 runs, 87 s (aborts at first divergence) |
| (c) constant return (non-void X only: 6) | 0 | 6 (4 div, 1 hang, 1 crash) | 0 | 0 | 3, 3 | 8 runs, 23 s |
| (d) shim without body | 20 | 0 | 0 | 0 | 4, 4 | 827 runs, 869 s |
| (e) positive, identical text (A_FatRaise) | 1 | 0 | 0 | 0 | 3 | 5 runs |
| (e) positive, near-identical (T_LightFlash) | 1 | 0 | 0 | 0 | 4 | 63 runs |
| (e) positive: none for 18 of 20 X | none | | | | | |
| (f) decoy, size-matched prboom-plus (2 per X asked) | 0 | 9 (8 div, 1 crash) | 0 | 31 candidates | 3.7, 6 | 11 runs |
| (f) decoy, semantically wrong prboom-plus (1 per X asked) | 0 | 6 (all div) | 0 | 23 candidates | 5, 10 | 58 runs |
| (f) decoy, within-engine (1 per X asked) | 0 | 14 (12 div, 1 crash, 1 length) | 0 | 0 (no candidate failed; 6 X have no same-signature host function) | 3.5, 5 | 28 runs |

UNSCORABLE for decoys is a candidate-level count: candidates drawn in seeded order that failed the mechanical binding test (generation plus compilation, nothing run) and were skipped. 54 of 69 prboom-plus decoy candidates examined were UNSCORABLE (78%; size-matched 31 of 40, wrong 23 of 29), so only 15 prboom-plus decoys across 9 host functions were scored. Reasons (compile-time, counted from the plan): missing struct fields or types in the host (dropoffz, sector_list, anim_t, platlist_t), host callee with a different arity (P_TryMove with an extra argument), helper depth over 3, callees with no host counterpart (Z_BFree, realloc, sentient, comperr, LittleLong), function-pointer type mismatch (think_t). All 20 identity swaps, stubs, shim-without-body controls and both positives built (0 UNSCORABLE).

## Stratification by observability
Observable (stub FAILS): 20 of 20 (small tercile 7/7, middle 6/6, large 7/7; hot 3/3, not hot 17/17). Unobservable: 0, so the "unobservable" stratum is empty here and decoy pass cannot be compared across strata. The stub fails with a divergence in 18 of 20, so the no-op stub criterion looks like a loose observability gate for this draw (functions chosen as reached by >= 5 demos are nearly always observable).

## Decoy pass rate, observable stratum (all 20 X)
All decoys 0 of 29 pass (prboom-plus 0 of 15: size-matched 0 of 9, wrong 0 of 6; within-engine 0 of 14). Decoy X coverage: 15 of 20 X have at least one decoy; 9 have a prboom-plus decoy; 5 X (T_LightFlash, P_FindSectorFromLineTag, T_MoveFloor, EV_DoDoor, P_SpawnMobj) have no decoy of any kind (unique signature in both engines).

## Cost and size
Build: 97 alternates compiled and linked into one host build in under 2 s of wall time on this machine (alternate TUs and 16 host files). Run: 1,897 demo runs, 2,018 s of single-process time (about 1.1 s per demo run; a PASS swap costs one full replay per reaching demo, a FAIL aborts at first divergence). Glue: identity 3.2 lines, donors up to 10 lines of generated glue plus shim lines used (budget 60, never approached). Dispatch counts equalled clean entry counts on every identical run (0 mismatches), and the execution counter equalled the dispatch count on every PASS.

## Donor-conformant demos
prboom-plus clean digests versus chocolate-doom, all columns common to both (all but the cosmetic M_Random index, which the two digests track differently; the gameplay RNG index is compared, with chocolate col 2 = prboom-plus col 3): 77 of 77 demos conformant (list: `donor_conformance_prboom_plus.json`). Woof, dsda-doom and crispy-doom were not examined in this phase.

## Hazards met
* Statics: chocolate's file statics had to be exported (the 16 files compile and link with no name collision); function-local statics of X are duplicated in the alternate (all calls are swapped, so state stays consistent).
* Inlining: handled by the dispatcher/noinline split; the counter check found no case where a swapped body was bypassed (0 VOID).
* Same-name functions with different arity (P_TryMove) bind exactly and then fail to compile: counted UNSCORABLE, not mis-bound.
* Donor types that chocolate lacks (dropoffz, firsttag lists) are the dominant UNSCORABLE cause; flags with a vanilla pin (comp[], MF_FRIEND, MF_BOUNCES, CF_NOTARGET) were pinned in the shim.
* Collisions: none at link time. Function-pointer-typed parameters are not reproduced by the prototype printer (a prototype is emitted only for host functions absent from the headers).
* Mid-run rule (crash + hang > 15%) not triggered: 3 crash and 2 hang among 97 swaps, all in stub/const controls, which are meant to fail.

## What this means for the registration (not edited)
* The gates as written pass, but with thin support: decoy denominators (29, from 15 X) and positives (2) are small, and no unobservable X exist in the draw, so the observability stratification is untested.
* The pair-level UNSCORABLE rate for prboom-plus donors is high (78% of decoy candidates), above the pre-declared 25% limit for a channel; if method-chosen pairs bind as poorly the study would be uninterpretable on that rule. Strong-tier pairs (similar by construction) are expected to bind better than random decoys, but the 15-point gap rule (strong versus decoy UNSCORABLE) is likely to trip: the decoy pool should be defined as bound-eligible donors before the draw (this phase did that, and then still saw the gap by counting skipped candidates).
* "Signature-compatible" as identical normalised types leaves 5 of 20 X without any decoy; a relaxed (ABI-compatible with casts) tier would need a registered decision.
* The positive-control gate needs more identical-text X than 2 per 20 (34 identical plus 48 near-identical prboom-plus functions exist in the scope).
