# E20 feasibility: commands and dated log

Data root `/srv/storage_16tb/projects/doom-e7-work/demo-study`; large outputs `/srv/storage_16tb/projects/doom-e7-work/e20/` (python = screen-venv; `PYTHONPATH=/tmp/e20stub` only supplies a dummy `sklearn` so the E15 loader imports; nothing from it is used).

2026-11-28
1. `draw_feasibility.py results/e20/feasibility_functions.json` (before any build): 150 eligible, 20 drawn.
2. `conformance.py results/e20/donor_conformance_prboom_plus.json`: 77 of 77 conformant (clean digests only).
3. `build_e20.py <plan.json> <out>` with `plan_controls.py` output; build v0 to v3 were compile-only iterations (binding and compile errors read; no demo was run on a donor alternate). Shim changes made during these iterations, all before any control outcome other than the A_FirePistol identity validation: abs/memset-type libc calls whitelisted in the binding test; prototypes emitted only for host functions not declared in a header; `comp_*` indices, `MF_FRIEND`, `MF_BOUNCES`, `CF_NOTARGET` pinned to 0 (vanilla). Decoy candidates were selected by a binding test that includes compilation.
4. `gate.py build_v4/chocolate-doom`: 77 of 77 byte-identical (also 77 of 77 for the first gate build, which had no alternates).
5. Validation: `run_swaps.py build_v2 ... --ids 27` (identity of A_FirePistol): 65 of 65 same, counters consistent. Build v4 is the frozen build (sha256 in `checksums_frozen.txt`).
6. 2026-11-28: all 97 controls run once on the frozen build (`run_swaps.py build_v4 controls_run1.jsonl --workers 6`, 373 s); `summarise.py` -> feasibility_summary.json; no shim change, no second run.
