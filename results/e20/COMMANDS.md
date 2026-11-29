# E20 feasibility: commands and dated log

Data root `/srv/storage_16tb/projects/doom-e7-work/demo-study`; large outputs `/srv/storage_16tb/projects/doom-e7-work/e20/` (python = screen-venv; `PYTHONPATH=/tmp/e20stub` only supplies a dummy `sklearn` so the E15 loader imports; nothing from it is used).

2026-11-28
1. `draw_feasibility.py results/e20/feasibility_functions.json` (before any build): 150 eligible, 20 drawn.
2. `conformance.py results/e20/donor_conformance_prboom_plus.json`: 77 of 77 conformant (clean digests only).
3. `build_e20.py <plan.json> <out>` with `plan_controls.py` output; build v0 to v3 were compile-only iterations (binding and compile errors read; no demo was run on a donor alternate). Shim changes made during these iterations, all before any control outcome other than the A_FirePistol identity validation: abs/memset-type libc calls whitelisted in the binding test; prototypes emitted only for host functions not declared in a header; `comp_*` indices, `MF_FRIEND`, `MF_BOUNCES`, `CF_NOTARGET` pinned to 0 (vanilla). Decoy candidates were selected by a binding test that includes compilation.
4. `gate.py build_v4/chocolate-doom`: 77 of 77 byte-identical (also 77 of 77 for the first gate build, which had no alternates).
5. Validation: `run_swaps.py build_v2 ... --ids 27` (identity of A_FirePistol): 65 of 65 same, counters consistent. Build v4 is the frozen build (sha256 in `checksums_frozen.txt`).
6. 2026-11-28: all 97 controls run once on the frozen build (`run_swaps.py build_v4 controls_run1.jsonl --workers 6`, 373 s); `summarise.py` -> feasibility_summary.json; no shim change, no second run.

## Pass 2 (2026-11-28; Amendment 1 v2 steps i and ii; plan in `RUN_PLAN_PASS2.md`)
Python = screen-venv with `PYTHONPATH=/tmp/e20stub` as before; data root as above; pass-2 outputs in `/srv/storage_16tb/projects/doom-e7-work/e20/pass2/`.
1. Harness extended (not rewritten): `build_e20.py` (donor trees pb/cr/dg, Tier-2 rule, rewritten control, hooked `z_zone.c`), `e20_rt.c` (shadow store), `e20_t2.py`, `plan_pass2.py`, `summarise_pass2.py`, `run_swaps.py` (shadow counters), shims `e20_shim_cr.h`, `e20_shim_dg.h`. Regression: the extended generator reproduces all 97 pass-1 alternate sources byte for byte.
2. `plan_pass2.py feasibility_functions.json donor_conformance_prboom_plus.json decoy_exclusions.json plan_pass2.json pools_pass2.json` (binding tests only, nothing run; `decoy_exclusions.json` empty). One mid-way fix before any swap was run: the typedef indexer missed macro-wrapped struct typedefs and function-pointer typedefs (Tier-2 forced identity could not bind), fixed and the plan re-drawn; no outcome had been read.
3. `build_e20.py plan_pass2.json build_p2` (316 of 332 alternates compile; the 16 UNSCORABLE are near-identical panel functions); `gate.py build_p2/chocolate-doom gate_p2.json 6`: 77 of 77 byte-identical on the hooked build; validation `run_swaps.py build_p2 validate_identity_A_FirePistol.jsonl --ids 60 --workers 1`: 65 of 65 identical, counters consistent.
4. Frozen by the commit titled "FROZEN (binder and rules) before pass 2"; its hash is recorded in the entry below.
5. Freeze commit: bb6c814 (FROZEN (binder and rules) before pass 2). Run: `run_swaps.py build_p2 controls_pass2.jsonl --workers 6` (1,476 s, 316 alternates, 6,869 demo runs), `summarise_pass2.py` -> `feasibility_summary_pass2.json`; no rule change after the freeze, no second run. Results in `FEASIBILITY_PASS2.md`.

## Step (iii) coverage check (2026-11-29; Amendment 2 v2)
1. `confirmatory_hosts.py feasibility_functions.json confirmatory_hosts.json`: 230 scope, 150 eligible, 130 after the 20 feasibility hosts, 118 after removing 12 identical-text hosts. Committed with the plan and coverage script as 1564b5e ("FROZEN before the coverage check"); a 4-host smoke run (output deleted, only "something binds" checked) preceded it.
2. `coverage_check.py` run ONCE (nice 10, 6 compile jobs, screen-venv, `-I`), no crash, no re-run; aggregates in `COVERAGE_CHECK.md/.json`; sealed raw file under `doom-e7-work/e20/coverage_sealed/` (sha256 in the summary), not opened. No rule or binder change.
