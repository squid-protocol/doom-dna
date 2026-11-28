# E19 map v1: the registered view (2026-11-28). Code frozen at 6e509a2 before the run; registered quantities only

No curve, no nulls, no Amendment 1 or 2 layers, no model audit yet. Descriptive; percentages are shares of instrumented functions, never of a whole port. Reference: chocolate-doom, 230 in-scope reference functions.

## State breakdown (partner j*(i) chosen by positive evidence; states from the a x c grid)

| port | config | functions | confirmed | confirmed-with-dissent | suggested | split | opposed | unsupported | unobservable |
|---|---|---|---|---|---|---|---|---|---|
| gore | full | 226 | 145 (64%) | 18 (8%) | 31 (14%) | 32 (14%) | 0 (0%) | 0 (0%) | 0 (0%) |
| gore | c_only | 226 | 147 (65%) | 18 (8%) | 34 (15%) | 27 (12%) | 0 (0%) | 0 (0%) | 0 (0%) |
| gore | behaviour_blind | 226 | 126 (56%) | 0 (0%) | 61 (27%) | 39 (17%) | 0 (0%) | 0 (0%) | 0 (0%) |
| mochadoom | full | 244 | 47 (19%) | 47 (19%) | 41 (17%) | 109 (45%) | 0 (0%) | 0 (0%) | 0 (0%) |
| mochadoom | c_only | 244 | 47 (19%) | 44 (18%) | 48 (20%) | 105 (43%) | 0 (0%) | 0 (0%) | 0 (0%) |
| mochadoom | behaviour_blind | 244 | 29 (12%) | 0 (0%) | 109 (45%) | 106 (43%) | 0 (0%) | 0 (0%) | 0 (0%) |
| managed-doom | full | 316 | 50 (16%) | 42 (13%) | 88 (28%) | 136 (43%) | 0 (0%) | 0 (0%) | 0 (0%) |
| managed-doom | c_only | 316 | 54 (17%) | 38 (12%) | 88 (28%) | 136 (43%) | 0 (0%) | 0 (0%) | 0 (0%) |
| managed-doom | behaviour_blind | 316 | 32 (10%) | 0 (0%) | 223 (71%) | 61 (19%) | 0 (0%) | 0 (0%) | 0 (0%) |
| prboom-plus | full | 311 | 129 (41%) | 33 (11%) | 78 (25%) | 71 (23%) | 0 (0%) | 0 (0%) | 0 (0%) |
| prboom-plus | c_only | 311 | 140 (45%) | 27 (9%) | 78 (25%) | 66 (21%) | 0 (0%) | 0 (0%) | 0 (0%) |
| prboom-plus | behaviour_blind | 311 | 108 (35%) | 0 (0%) | 140 (45%) | 63 (20%) | 0 (0%) | 0 (0%) | 0 (0%) |

config: full = names, fingerprints, structure, call counts, lesions; c_only = without lesions; behaviour_blind = names, fingerprints, structure only (states carry the -2 reading only in the full-port scope; here they are the registered states on that family set).

## Per-channel verdicts on each function's chosen partner (full config)

| port | channel | agree | contradict | silent | unscorable |
|---|---|---|---|---|---|
| gore | N | 219 | 0 | 7 | 0 |
| gore | F | 3 | 4 | 188 | 31 |
| gore | G2 | 136 | 40 | 50 | 0 |
| gore | C | 98 | 11 | 57 | 60 |
| gore | L | 77 | 20 | 43 | 86 |
| mochadoom | N | 158 | 0 | 86 | 0 |
| mochadoom | F | 0 | 0 | 172 | 72 |
| mochadoom | G2 | 75 | 145 | 24 | 0 |
| mochadoom | C | 119 | 12 | 29 | 84 |
| mochadoom | L | 63 | 19 | 24 | 138 |
| managed-doom | N | 113 | 3 | 200 | 0 |
| managed-doom | F | 3 | 7 | 249 | 57 |
| managed-doom | G2 | 131 | 152 | 33 | 0 |
| managed-doom | C | 183 | 30 | 14 | 89 |
| managed-doom | L | 100 | 21 | 14 | 181 |
| prboom-plus | N | 199 | 7 | 105 | 0 |
| prboom-plus | F | 63 | 16 | 212 | 20 |
| prboom-plus | G2 | 196 | 67 | 48 | 0 |
| prboom-plus | C | 154 | 24 | 14 | 119 |
| prboom-plus | L | 82 | 38 | 40 | 151 |

## What these numbers do and do not say
* **Every function has a partner and at least one agreeing family.** `unsupported`, `opposed` and `unobservable` are empty in every port and configuration. This follows from the registered bars, not from the data being unusually coherent (below).
* **The registered agree bar is permissive for the continuous channels.** C and L agree when the function's best hit is beyond the 5th percentile of a *random pair's* distance, but a best-of-230 hit is far closer than a random pair, so almost every scorable function clears it (C agrees for 59% to 81% of scorable functions, L for 51% to 74%). This is the selection effect that Amendment 1's rank-matched strengths and null bands are meant to correct; the registered-view states should be read with that in mind and not as strong agreement.
* **Structure (G2) contradicts a great deal on Mocha (145 of 244) and managed-doom (152 of 316).** Its best hit over the whole chocolate-doom repository is often an out-of-scope function (the structure channel's top-1 is out of scope for 30% of gore, 63% of Mocha, 78% of managed-doom and 36% of prboom-plus functions). Under the registered rule an out-of-scope best hit beyond the bar contradicts every in-scope candidate not in its top 5. Whether that is real disagreement or an artefact of scope filtering is **not decided by the registration**; a sensitivity treating out-of-scope hits as silent is needed before drawing any conclusion about structure.
* **Out-of-scope partners.** For Mocha 35, managed-doom 80 and prboom-plus 52 functions the chosen partner j*(i) is an out-of-scope id (gore 0). The registration does not say whether an out-of-scope id may be a partner; as written the code allows it. A sensitivity restricting partners to in-scope reference functions is needed. These two points are **decisions, not defects of the frozen code**, and any change will be a dated amendment with both versions shown.
* Fingerprints agree for almost nothing (0 to 22% of scorable functions), as in E12. Names agree for 97% (gore), 65% (Mocha), 36% (managed-doom), 64% (prboom-plus) of functions: managed-doom's C# names rarely equal chocolate-doom's after prefix stripping.
* The `behaviour_blind` configuration still has most functions as confirmed or suggested; for prboom-plus 108 of 311 are confirmed on names, fingerprints and structure alone.

## Integrity checks that preceded the run (no outcome read)
Top-1 candidates in the stored files equal the full matrices (C 100%, L 100%, G2 in-scope 100% per port); function-ID join validated against function size (100% within 2 lines); join coverage 95% to 100%.

## Open before the amendment layers
Sensitivities for out-of-scope hits (silent) and out-of-scope partners (excluded); M1 curve and nulls (rank-matched strengths and bands of Amendment 1); M4 to M9; M10; the names-free fingerprint run; model audit.
