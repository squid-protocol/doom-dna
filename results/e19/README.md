# results/e19: the evidence map of functional twins

Start with **`E19_REPORT.md`** (the answer, takeaways, lessons learned, limits, reproduction). Then:

| file | what it is |
|---|---|
| `../../preregistration/E19_TWIN_ASSEMBLY.md` and `E19_AMENDMENT_1.md` to `_3.md` | the registration and its three amendments, each with its reconciliation of two independent reviews |
| `E19_review*`, `E19_amd*_review*` | the ten saved design reviews (Claude subagent and Gemini, five rounds) |
| `COMMANDS.md`, `CHANNELS_SUMMARY.md` | how each channel was scored against chocolate-doom, null clarifications, validation, per-channel summaries |
| `MAP_V1_NOTE.md`, `MAP_V1_SENSITIVITIES.md` | the registered view and the out-of-scope sensitivities |
| `MAP_V2_VARIANTS.md`, `MAP_V2_STRENGTH.md` | the five equally weighted views and the graded evidence view |
| `MAP_V2_M1.md`, `MAP_V2_M4.md`, `MAP_V2_M5.md`, `MAP_V2_M10.md` | agreement curve, neighbourhood consistency, independence, role-family concordance |
| `FAMILY_CHECK_EXPLORATORY.md` | the exploratory lesion-family check that led to M10 (not registered) |
| `M6_AUDIT_PLAN.md`, `M6_PILOT_RESULTS.md`, `M6_FULL_RESULTS.md` | the blinded model-reader audit: plan, pilot, full run (`m6_pilot/`, `m6_full/` hold the ratings and keys; the blinded code batches contain third-party source and are not committed) |
| `map_v1/`, `map_v2_*/` | per-function tables and summary JSON for every stage |

Code is in `measure/e19_*.py` (frozen commits listed in the report). Large channel outputs (86 MB) are in `doom-e7-work/e19-channels/` with `SHA256SUMS`. E17 (the lesion screens) is on branch `e13-demo-pilot`, `results/e17/`.
