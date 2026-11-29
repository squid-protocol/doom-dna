# E20 donor coverage check: aggregate counts only (outcome-free)

Plan (frozen before Stage B, commit 2cdb8a8): `DONOR_COVERAGE_PLAN.md`. Scripts: `demo/harness/e20/donor_coverage.py`, `donor_fingerprints.py`; frozen binder (bb6c814) not edited. **No swap run, no digest compared, no swap outcome read; the E20 exploratory results were not an input; no lesion screen.** Cells with fewer than 3 hosts are suppressed (n/a). No per-pair, per-host or per-file lists; raw rows are sealed (mode 440, sha256 in `DONOR_COVERAGE.json`) under `doom-e7-work/e20/donor_coverage_sealed/`.

Hosts: 118 confirmatory hosts in 15 source files. Near-identical = token similarity >= 0.90 (as the prboom-plus check). Donor-eligible = every callee mappable by the name part of the frozen binding rule (static callee list; **no call coverage exists for these donors**, so reach is not tested; Stage A is shim-free).

## Stage A: headline (non-near-identical, donor-eligible, pre-binding; strong tier or exact-name agree)

| donor | donor functions in the 16 files | hosts | source files | strong tier only (hosts / files) | exact-name only (hosts / files) | any channel incl. fingerprints (hosts / files) |
|---|---|---|---|---|---|---|
| woof | 409 | 20 | 7 | 6 / 3 | 20 / 7 | 66 / 12 |
| dsda-doom | 1008 | 37 | 12 | 12 / 6 | 31 / 11 | 67 / 12 |
| nugget-doom | 467 | 25 | 9 | 7 / 5 | 24 / 8 | 68 / 12 |
| crispy-doom | 248 | 13 | 6 | 3 / 2 | 12 / 6 | 30 / 9 |
| doomretro | 397 | 32 | 10 | 3 / 3 | 31 / 10 | 75 / 12 |
| doomgeneric (control) | 231 | n/a | n/a | n/a | n/a | 11 / 5 |
| doom-ascii (control) | 231 | n/a | n/a | n/a | n/a | 13 / 4 |

Stage B donors by the fixed rule (most Stage-A hosts, ties by the stated order): **dsda-doom, doomretro**. prboom-plus, for reference (already done): 6 hosts / 4 files strong-or-name bound non-near-identical.

## Stage A: per channel

### woof

| channel | hosts | pairs | near-id. | not near | strict sig | arity eq. | eligible not-near hosts / files |
|---|---|---|---|---|---|---|---|
| E12 exact | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 twin | 15 | 15 | 9 (60%) | 6 | 11 | 15 | 1 / 1 |
| E12 xtwin | 12 | 12 | 2 (17%) | 10 | 8 | 9 | 3 / 2 |
| E12 seed | 5 | 5 | 0 (0%) | 5 | 1 | 2 | 2 / 2 |
| E12 strong (any strong tier) | 32 | 32 | 11 (34%) | 21 | 20 | 26 | 6 / 3 |
| E12 ext1 | 28 | 28 | 3 (11%) | 25 | 16 | 23 | 5 / 5 |
| E12 ext2 | 22 | 22 | 3 (14%) | 19 | 12 | 12 | 8 / 4 |
| E12 ext3 | 6 | 6 | 0 (0%) | 6 | 2 | 4 | 2 / 2 |
| E12 extension (any ext tier) | 56 | 56 | 6 (11%) | 50 | 30 | 39 | 15 / 6 |
| name-agree (exact name) | 87 | 87 | 26 (30%) | 61 | 69 | 74 | 20 / 7 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 109 | 115 | 28 (24%) | 87 | 84 | 90 | 31 / 8 |
| fingerprint F0 top-1 | 118 | 118 | 16 (14%) | 102 | 49 | 106 | 42 / 9 |
| fingerprint F1c top-1 | 118 | 118 | 18 (15%) | 100 | 51 | 94 | 41 / 12 |

Ineligibility reasons (channel pairs, counts): {"unbound callee (no host, library, helper or macro match)": 153, "callee inactive in host": 6, "helper limits": 7}. Decoy candidates pre-binding, unadjusted: {"candidates_pre_binding": 580, "hosts": 64, "files": 10, "distinct_donor_functions": 68}; exclusion-adjusted (proposal pairs only): {"candidates_pre_binding": 565, "hosts": 64, "files": 10, "distinct_donor_functions": 67}

### dsda-doom

| channel | hosts | pairs | near-id. | not near | strict sig | arity eq. | eligible not-near hosts / files |
|---|---|---|---|---|---|---|---|
| E12 exact | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 twin | 13 | 13 | 5 (38%) | 8 | 9 | 13 | 2 / 2 |
| E12 xtwin | 28 | 28 | 2 (7%) | 26 | 14 | 23 | 9 / 5 |
| E12 seed | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 strong (any strong tier) | 44 | 44 | 8 (18%) | 36 | 25 | 38 | 12 / 6 |
| E12 ext1 | 23 | 23 | 1 (4%) | 22 | 13 | 20 | 4 / 2 |
| E12 ext2 | 14 | 14 | 0 (0%) | 14 | 3 | 6 | 4 / 3 |
| E12 ext3 | 5 | 5 | 0 (0%) | 5 | 2 | 4 | 1 / 1 |
| E12 extension (any ext tier) | 42 | 42 | 1 (2%) | 41 | 18 | 30 | 9 / 3 |
| name-agree (exact name) | 111 | 111 | 17 (15%) | 94 | 90 | 101 | 31 / 11 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 112 | 120 | 17 (14%) | 103 | 90 | 101 | 33 / 11 |
| fingerprint F0 top-1 | 118 | 118 | 10 (8%) | 108 | 47 | 110 | 30 / 9 |
| fingerprint F1c top-1 | 118 | 118 | 8 (7%) | 110 | 53 | 94 | 41 / 10 |

Ineligibility reasons (channel pairs, counts): {"unbound callee (no host, library, helper or macro match)": 192, "helper limits": 14, "callee inactive in host": 2}. Decoy candidates pre-binding, unadjusted: {"candidates_pre_binding": 1605, "hosts": 71, "files": 10, "distinct_donor_functions": 175}; exclusion-adjusted (proposal pairs only): {"candidates_pre_binding": 1585, "hosts": 70, "files": 10, "distinct_donor_functions": 173}

### nugget-doom

| channel | hosts | pairs | near-id. | not near | strict sig | arity eq. | eligible not-near hosts / files |
|---|---|---|---|---|---|---|---|
| E12 exact | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 twin | 13 | 13 | 7 (54%) | 6 | 10 | 13 | 0 / 0 |
| E12 xtwin | 12 | 12 | 2 (17%) | 10 | 8 | 10 | 5 / 4 |
| E12 seed | 4 | 4 | 0 (0%) | 4 | 1 | 2 | 2 / 2 |
| E12 strong (any strong tier) | 29 | 29 | 9 (31%) | 20 | 19 | 25 | 7 / 5 |
| E12 ext1 | 25 | 25 | 2 (8%) | 23 | 16 | 20 | 4 / 4 |
| E12 ext2 | 19 | 19 | 0 (0%) | 19 | 6 | 12 | 4 / 3 |
| E12 ext3 | 5 | 5 | 0 (0%) | 5 | 1 | 3 | 1 / 1 |
| E12 extension (any ext tier) | 49 | 49 | 2 (4%) | 47 | 23 | 35 | 9 / 6 |
| name-agree (exact name) | 113 | 113 | 23 (20%) | 90 | 95 | 101 | 24 / 8 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 113 | 121 | 23 (19%) | 98 | 95 | 101 | 26 / 8 |
| fingerprint F0 top-1 | 118 | 118 | 14 (12%) | 104 | 51 | 107 | 43 / 9 |
| fingerprint F1c top-1 | 118 | 118 | 13 (11%) | 105 | 55 | 99 | 49 / 11 |

Ineligibility reasons (channel pairs, counts): {"unbound callee (no host, library, helper or macro match)": 166, "callee inactive in host": 4, "helper limits": 4}. Decoy candidates pre-binding, unadjusted: {"candidates_pre_binding": 551, "hosts": 68, "files": 9, "distinct_donor_functions": 67}; exclusion-adjusted (proposal pairs only): {"candidates_pre_binding": 530, "hosts": 67, "files": 9, "distinct_donor_functions": 65}

### crispy-doom

| channel | hosts | pairs | near-id. | not near | strict sig | arity eq. | eligible not-near hosts / files |
|---|---|---|---|---|---|---|---|
| E12 exact | 54 | 54 | 54 (100%) | 0 | 54 | 54 | 0 / 0 |
| E12 twin | 27 | 27 | 23 (85%) | 4 | 27 | 27 | 2 / 2 |
| E12 xtwin | 8 | 8 | 5 (62%) | 3 | 4 | 4 | 1 / 1 |
| E12 seed | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 strong (any strong tier) | 89 | 89 | 82 (92%) | 7 | 85 | 85 | 3 / 2 |
| E12 ext1 | 9 | 9 | 5 (56%) | 4 | 8 | 8 | 2 / 1 |
| E12 ext2 | 11 | 11 | 1 (9%) | 10 | 7 | 7 | 5 / 2 |
| E12 ext3 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 extension (any ext tier) | 22 | 22 | 7 (32%) | 15 | 16 | 16 | 8 / 3 |
| name-agree (exact name) | 118 | 118 | 91 (77%) | 27 | 110 | 110 | 12 / 6 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 118 | 124 | 91 (73%) | 33 | 110 | 110 | 16 / 7 |
| fingerprint F0 top-1 | 118 | 118 | 85 (72%) | 33 | 104 | 114 | 24 / 8 |
| fingerprint F1c top-1 | 118 | 118 | 88 (75%) | 30 | 99 | 109 | 20 / 8 |

Ineligibility reasons (channel pairs, counts): {"unbound callee (no host, library, helper or macro match)": 28, "callee inactive in host": 2}. Decoy candidates pre-binding, unadjusted: {"candidates_pre_binding": 662, "hosts": 66, "files": 11, "distinct_donor_functions": 88}; exclusion-adjusted (proposal pairs only): {"candidates_pre_binding": 651, "hosts": 66, "files": 11, "distinct_donor_functions": 88}

### doomretro

| channel | hosts | pairs | near-id. | not near | strict sig | arity eq. | eligible not-near hosts / files |
|---|---|---|---|---|---|---|---|
| E12 exact | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 twin | 3 | 3 | 1 (33%) | 2 | 1 | 3 | 1 / 1 |
| E12 xtwin | 13 | 13 | 0 (0%) | 13 | 3 | 8 | 0 / 0 |
| E12 seed | 6 | 6 | 1 (17%) | 5 | 2 | 4 | 2 / 2 |
| E12 strong (any strong tier) | 22 | 22 | 2 (9%) | 20 | 6 | 15 | 3 / 3 |
| E12 ext1 | 31 | 31 | 0 (0%) | 31 | 3 | 16 | 12 / 6 |
| E12 ext2 | 17 | 17 | 0 (0%) | 17 | 3 | 6 | 6 / 5 |
| E12 ext3 | 6 | 6 | 0 (0%) | 6 | 0 | 2 | 1 / 1 |
| E12 extension (any ext tier) | 54 | 54 | 0 (0%) | 54 | 6 | 24 | 19 / 7 |
| name-agree (exact name) | 109 | 109 | 2 (2%) | 107 | 21 | 66 | 31 / 10 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 109 | 117 | 2 (2%) | 115 | 21 | 66 | 33 / 10 |
| fingerprint F0 top-1 | 118 | 118 | 1 (1%) | 117 | 13 | 92 | 28 / 10 |
| fingerprint F1c top-1 | 118 | 118 | 0 (0%) | 118 | 10 | 58 | 42 / 11 |

Ineligibility reasons (channel pairs, counts): {"unbound callee (no host, library, helper or macro match)": 237, "helper limits": 1, "callee inactive in host": 1}. Decoy candidates pre-binding, unadjusted: {"candidates_pre_binding": 47, "hosts": 23, "files": 6, "distinct_donor_functions": 14}; exclusion-adjusted (proposal pairs only): {"candidates_pre_binding": 45, "hosts": 23, "files": 6, "distinct_donor_functions": 14}

### doomgeneric

| channel | hosts | pairs | near-id. | not near | strict sig | arity eq. | eligible not-near hosts / files |
|---|---|---|---|---|---|---|---|
| E12 exact | 95 | 95 | 95 (100%) | 0 | 95 | 95 | 0 / 0 |
| E12 twin | 15 | 15 | 15 (100%) | 0 | 15 | 15 | 0 / 0 |
| E12 xtwin | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 seed | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 strong (any strong tier) | 110 | 110 | 110 (100%) | 0 | 110 | 110 | 0 / 0 |
| E12 ext1 | 6 | 6 | 4 (67%) | 2 | 6 | 6 | 2 / 1 |
| E12 ext2 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 ext3 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 extension (any ext tier) | 8 | 8 | 6 (75%) | 2 | 8 | 8 | 2 / 1 |
| name-agree (exact name) | 118 | 118 | 116 (98%) | 2 | 118 | 118 | 2 / 1 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 118 | 124 | 116 (94%) | 8 | 118 | 118 | 8 / 3 |
| fingerprint F0 top-1 | 118 | 118 | 115 (98%) | 3 | 118 | 118 | 3 / 1 |
| fingerprint F1c top-1 | 118 | 118 | 113 (96%) | 5 | 118 | 118 | 5 / 3 |

Ineligibility reasons (channel pairs, counts): {"unbound callee (no host, library, helper or macro match)": 3}. Decoy candidates pre-binding, unadjusted: {"candidates_pre_binding": 821, "hosts": 71, "files": 10, "distinct_donor_functions": 109}; exclusion-adjusted (proposal pairs only): {"candidates_pre_binding": 812, "hosts": 71, "files": 10, "distinct_donor_functions": 109}

### doom-ascii

| channel | hosts | pairs | near-id. | not near | strict sig | arity eq. | eligible not-near hosts / files |
|---|---|---|---|---|---|---|---|
| E12 exact | 67 | 67 | 67 (100%) | 0 | 67 | 67 | 0 / 0 |
| E12 twin | 40 | 40 | 40 (100%) | 0 | 9 | 40 | 0 / 0 |
| E12 xtwin | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 seed | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 strong (any strong tier) | 107 | 107 | 107 (100%) | 0 | 76 | 107 | 0 / 0 |
| E12 ext1 | 10 | 10 | 7 (70%) | 3 | 7 | 10 | 2 / 1 |
| E12 ext2 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 ext3 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 extension (any ext tier) | 11 | 11 | 8 (73%) | 3 | 7 | 11 | 2 / 1 |
| name-agree (exact name) | 118 | 118 | 115 (98%) | 3 | 83 | 118 | 2 / 1 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 118 | 124 | 115 (93%) | 9 | 83 | 118 | 8 / 3 |
| fingerprint F0 top-1 | 118 | 118 | 113 (96%) | 5 | 83 | 118 | 4 / 2 |
| fingerprint F1c top-1 | 118 | 118 | 109 (92%) | 9 | 82 | 118 | 8 / 3 |

Ineligibility reasons (channel pairs, counts): {"unbound callee (no host, library, helper or macro match)": 3}. Decoy candidates pre-binding, unadjusted: {"candidates_pre_binding": 754, "hosts": 53, "files": 9, "distinct_donor_functions": 90}; exclusion-adjusted (proposal pairs only): {"candidates_pre_binding": 746, "hosts": 53, "files": 9, "distinct_donor_functions": 90}

The controls doomgeneric and doom-ascii are identical-text engines: strong-tier proposals are almost all near-identical (110 of 110 and 107 of 107 pairs), so they add no non-copy strong pairs.

## Stage B: binding (generation + Tier-1 compilation), selected donors

### dsda-doom (shim `e20_shim_ds.h`, 86 lines; pairs bind-tested 1701)

| channel | hosts proposed | eligible pairs | bound | hosts bound | bind rate | bound not-near (pairs / hosts / files) |
|---|---|---|---|---|---|---|
| E12 exact | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 twin | 13 | 6 | 2 | 2 | 0.3333 | 0 / 0 / 0 |
| E12 xtwin | 28 | 9 | 2 | 2 | 0.2222 | 2 / 2 / 2 |
| E12 seed | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 strong (any strong tier) | 44 | 17 | 5 | 5 | 0.2941 | 2 / 2 / 2 |
| E12 ext1 | 23 | 4 | 0 | 0 | 0.0 | 0 / 0 / 0 |
| E12 ext2 | 14 | 4 | 0 | 0 | 0.0 | 0 / 0 / 0 |
| E12 ext3 | 5 | 1 | 0 | 0 | 0.0 | 0 / 0 / 0 |
| E12 extension (any ext tier) | 42 | 9 | 0 | 0 | 0.0 | 0 / 0 / 0 |
| name-agree (exact name) | 111 | 42 | 13 | 13 | 0.3095 | 5 / 5 / 3 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 112 | 46 | 13 | 13 | 0.2826 | 5 / 5 / 3 |
| fingerprint F0 top-1 | 118 | 37 | 9 | 9 | 0.2432 | 5 / 5 / 5 |
| fingerprint F1c top-1 | 118 | 45 | 12 | 12 | 0.2667 | 8 / 8 / 5 |

Headline sets (hosts / files): {"strong_or_name_bound_not_near_0_90": {"hosts": 5, "files": 3, "pairs": 5}, "strong_or_name_bound_sim_lt_0_95": {"hosts": 8, "files": 3, "pairs": 8}, "strong_or_name_bound_sim_lt_0_99": {"hosts": 12, "files": 4, "pairs": 12}, "strong_bound_not_near_0_90": {"hosts": null, "files": null, "pairs": null}, "any_bound_strong_pair": {"hosts": 5, "files": 3, "pairs": 5}, "name_agree_bound_not_near_0_90": {"hosts": 5, "files": 3, "pairs": 5}}

Bind rate by donor-body struct-field use (channel pairs): {"fields none": null, "fields all in host": {"hosts": 46, "pairs": 68, "bound": 22, "rate": 0.3235}, "fields some missing": {"hosts": 39, "pairs": 46, "bound": 0, "rate": 0.0}}

Bind rate by donor-body struct-field use (decoy candidates): {"fields none": {"hosts": 20, "pairs": 46, "bound": 31, "rate": 0.6739}, "fields all in host": {"hosts": 62, "pairs": 782, "bound": 208, "rate": 0.266}, "fields some missing": {"hosts": 58, "pairs": 777, "bound": 0, "rate": 0.0}}

Decoy candidates: {"unadjusted": {"candidates_pre_binding": 1605, "candidates_bound": 239, "hosts_with_bound": 46, "files_with_bound": 8, "distinct_donor_functions_bound": 30, "bind_rate": 0.1489}, "exclusion_adjusted_proposal_pairs_only": {"candidates_pre_binding": 1585, "candidates_bound": 234, "hosts_with_bound": 45, "files_with_bound": 8, "distinct_donor_functions_bound": 28, "bind_rate": 0.1476}}

Binder failures by category (counts): {"all": {"undeclared identifier": 670, "missing struct field": 645, "arity/type mismatch": 111, "other": 18}, "channel_pairs": {"undeclared identifier": 37, "missing struct field": 36, "arity/type mismatch": 10, "other": 10}, "decoy_candidates_only": {"missing struct field": 609, "undeclared identifier": 633, "arity/type mismatch": 101, "other": 8}}

### doomretro (shim `e20_shim_dr.h`, 13 lines; pairs bind-tested 157)

| channel | hosts proposed | eligible pairs | bound | hosts bound | bind rate | bound not-near (pairs / hosts / files) |
|---|---|---|---|---|---|---|
| E12 exact | n/a | n/a | n/a | n/a | n/a | n/a |
| E12 twin | 3 | 1 | 1 | 1 | 1.0 | 1 / 1 / 1 |
| E12 xtwin | 13 | 0 | 0 | 0 | n/a | 0 / 0 / 0 |
| E12 seed | 6 | 3 | 0 | 0 | 0.0 | 0 / 0 / 0 |
| E12 strong (any strong tier) | 22 | 4 | 1 | 1 | 0.25 | 1 / 1 / 1 |
| E12 ext1 | 31 | 12 | 1 | 1 | 0.0833 | 1 / 1 / 1 |
| E12 ext2 | 17 | 6 | 2 | 2 | 0.3333 | 2 / 2 / 1 |
| E12 ext3 | 6 | 1 | 0 | 0 | 0.0 | 0 / 0 / 0 |
| E12 extension (any ext tier) | 54 | 19 | 3 | 3 | 0.1579 | 3 / 3 / 1 |
| name-agree (exact name) | 109 | 32 | 5 | 5 | 0.1562 | 5 / 5 / 2 |
| name-agree after prefix stripping (EV_ P_ A_ T_ PIT_ PTR_) | 109 | 36 | 5 | 5 | 0.1389 | 5 / 5 / 2 |
| fingerprint F0 top-1 | 118 | 28 | 3 | 3 | 0.1071 | 3 / 3 / 2 |
| fingerprint F1c top-1 | 118 | 42 | 1 | 1 | 0.0238 | 1 / 1 / 1 |

Headline sets (hosts / files): {"strong_or_name_bound_not_near_0_90": {"hosts": 6, "files": 3, "pairs": 6}, "strong_or_name_bound_sim_lt_0_95": {"hosts": 6, "files": 3, "pairs": 6}, "strong_or_name_bound_sim_lt_0_99": {"hosts": 6, "files": 3, "pairs": 6}, "strong_bound_not_near_0_90": {"hosts": null, "files": null, "pairs": null}, "any_bound_strong_pair": {"hosts": null, "files": null, "pairs": null}, "name_agree_bound_not_near_0_90": {"hosts": 5, "files": 2, "pairs": 5}}

Bind rate by donor-body struct-field use (channel pairs): {"fields none": {"hosts": 4, "pairs": 4, "bound": 2, "rate": 0.5}, "fields all in host": {"hosts": 47, "pairs": 59, "bound": 9, "rate": 0.1525}, "fields some missing": {"hosts": 42, "pairs": 49, "bound": 0, "rate": 0.0}}

Bind rate by donor-body struct-field use (decoy candidates): {"fields none": null, "fields all in host": {"hosts": 3, "pairs": 7, "bound": 6, "rate": 0.8571}, "fields some missing": {"hosts": 21, "pairs": 40, "bound": 0, "rate": 0.0}}

Decoy candidates: {"unadjusted": {"candidates_pre_binding": 47, "candidates_bound": 6, "hosts_with_bound": 2, "files_with_bound": 1, "distinct_donor_functions_bound": 4, "bind_rate": 0.1277}, "exclusion_adjusted_proposal_pairs_only": {"candidates_pre_binding": 45, "candidates_bound": 5, "hosts_with_bound": 2, "files_with_bound": 1, "distinct_donor_functions_bound": 4, "bind_rate": 0.1111}}

Binder failures by category (counts): {"all": {"missing struct field": 73, "arity/type mismatch": 26, "undeclared identifier": 40, "other": 2}, "channel_pairs": {"missing struct field": 55, "arity/type mismatch": 24, "undeclared identifier": 20, "other": 2}, "decoy_candidates_only": {"missing struct field": 18, "undeclared identifier": 20, "arity/type mismatch": 2}}

Stage A to bound conversion (hosts, headline stratum): {"dsda-doom": {"stage_a_hosts_eligible_not_near": 37, "stage_b_hosts_bound_not_near": 5, "host_conversion": 0.135}, "doomretro": {"stage_a_hosts_eligible_not_near": 32, "stage_b_hosts_bound_not_near": 6, "host_conversion": 0.188}}

## Pooled projection (counts only)

Sets are hosts (and files) with a bound, non-near-identical strong-tier or exact-name pair, per donor and pooled; prboom-plus read in memory from its sealed file (sha256 verified). Rows other than the first are **post-hoc alternative strata, not choices**.

| stratum | prboom-plus | dsda-doom | doomretro | pooled union (hosts / files) | >= 30 hosts in >= 10 files? |
|---|---|---|---|---|---|
| strong or exact-name, similarity < 0.90 (the check's primary) | 6 / 4 | 5 / 3 | 6 / 3 | 12 / 5 | no |
| post-hoc: similarity < 0.95 | 15 / 6 | 8 / 3 | 6 / 3 | 19 / 7 | no |
| post-hoc: similarity < 0.99 | 27 / 8 | 12 / 4 | 6 / 3 | 31 / 8 | no |
| strong tier only, < 0.90 | 3 / 2 | 2 / 2 | 1 / 1 | 4 / 3 | no |
| post-hoc: any bound strong pair (any similarity) | 16 / 8 | 5 / 3 | 1 / 1 | 17 / 8 | no |
| exact-name only, < 0.90 | 6 / 4 | 5 / 3 | 5 / 2 | 12 / 5 | no |

Sequential union (prboom-plus, then dsda-doom, then doomretro) and a rough independence extrapolation (labelled; optimistic because the observed overlap is high):

* strong or exact-name, similarity < 0.90 (the check's primary): +prboom-plus: 6 h / 4 f; +dsda-doom: 7 h / 4 f; +doomretro: 12 h / 5 f; independence model: about 6.0 donors for 30 hosts (sum of per-donor hosts 17 vs union 12).
* post-hoc: similarity < 0.95: +prboom-plus: 15 h / 6 f; +dsda-doom: 16 h / 6 f; +doomretro: 19 h / 7 f; independence model: about 3.4 donors for 30 hosts (sum of per-donor hosts 29 vs union 19).
* post-hoc: similarity < 0.99: +prboom-plus: 27 h / 8 f; +dsda-doom: 28 h / 8 f; +doomretro: 31 h / 8 f; independence model: about 2.2 donors for 30 hosts (sum of per-donor hosts 45 vs union 31).
* strong tier only, < 0.90: +prboom-plus: 3 h / 2 f; +dsda-doom: 4 h / 3 f; +doomretro: 4 h / 3 f; independence model: about 17.2 donors for 30 hosts (sum of per-donor hosts 6 vs union 4).
* post-hoc: any bound strong pair (any similarity): +prboom-plus: 16 h / 8 f; +dsda-doom: 17 h / 8 f; +doomretro: 17 h / 8 f; independence model: about 4.6 donors for 30 hosts (sum of per-donor hosts 22 vs union 17).
* exact-name only, < 0.90: +prboom-plus: 6 h / 4 f; +dsda-doom: 7 h / 4 f; +doomretro: 12 h / 5 f; independence model: about 6.3 donors for 30 hosts (sum of per-donor hosts 16 vs union 12).

## Reading (counts only; nothing registered, no rule change proposed)

* **Not powered.** In the primary stratum the three donors pooled give 12 hosts in 5 files against the 30 hosts / 10 files threshold; no combination of the checked donors reaches it. The file count is the harder limit: bound non-copy pairs fall in 3-4 files per donor and the union adds about one file.
* **Boom-family donors overlap**: dsda-doom adds 1 host to prboom-plus (7 after adding); doomretro adds 5 (12). The unchecked Boom-family donors (woof, nugget-doom) share code with prboom-plus and dsda-doom and would add little; the Stage A to bound conversion (13.5% and 18.8% of eligible hosts) applied to their Stage A counts (20 and 25 hosts) gives roughly 3-5 bound hosts each, mostly overlapping.
* **At the observed yields** (about 5-6 bound non-copy hosts per donor, about 30% overlap) an independence model needs about 6 donors for 30 hosts, and the 10-file threshold (10 of the 15 host files) is not approached (4-5 files after three donors); with the observed overlap the real number is higher. That is a lower bound, not a plan.
* **The binding limit is struct fields.** Donor bodies that use a struct field absent from every host struct bind 0 times in Tier 1 (0 of 46 channel pairs and 0 of 777 decoy candidates for dsda-doom; 0 of 49 and 0 of 40 for doomretro), as for prboom-plus (0 of 24 name-agree pairs). Tier 2 (shadow fields) is the rule that addresses this and is exploratory by Amendment 1 v2.
* **Post-hoc alternatives**: with similarity < 0.99 as the cut the pooled count reaches 31 hosts but only 8 files; with 'any bound strong pair' 17 hosts in 8 files. Those strata admit near-copies (similarity 0.90 to 0.99) and are not choices.
* **Recommendation (counts only)**: more donors from this list do not make a pooled S1 powered under the primary stratum. The data point to the field-missing stratum (Tier 2) rather than more Boom-family donors as the lever for hosts and files; donors outside the Boom family (doomretro-like) add distinct hosts but few files. For the owner to decide; nothing here is a registration.

## Caveats

1. Stage A was run before the plan was committed (shim-free, outcome-free); Stage B and the projection followed the freeze commit 2cdb8a8. The report stage was extended after the freeze with the sequential-union and extrapolation lines and the Stage-A-to-bound conversion (aggregation only; binding and the sets are unchanged).
2. No call coverage for the new donors: eligibility does not test that the donor function is reached (prboom-plus's did), so Stage A counts are optimistic on reach; Stage A is shim-free, so they are conservative on macros.
3. F0/F1c top-1 for the new donors is over the donor's 16-file functions (>= 6 lines) from the scan tables, not an instrumented-scope matrix; call-count and lesion channels are not computed. Exclusion-adjusted decoy counts use proposal pairs only (no top-5 rankings).
4. Tier-1 compile only (nothing is linked; pass 2 lost 16 of 332 alternates to compile or link together). The shims were written from donor headers and an identifier inventory of the eligible bodies, once, without pair compile results; a richer shim (dsda `map_format`, `prboom_comp[]`; doomretro settings) would bind more at the cost of inventing semantics, which was not done.
5. Unions read the sealed raw files in memory by script; no row was printed or summarised per pair.
