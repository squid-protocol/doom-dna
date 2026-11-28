# E19 D0 commands and status (2026-11-28)

Reference for every run: `chocolate-doom` (scan `doom-e7-work/scans/704cb35f0/chocolate-doom`). Environment: `doom-e7-work/e11/venv/bin/python`, structural-fingerprint-scanner and e7-three-trees on the path as in `measure/e12_ladder.py` (the gene-view copy of the ladder, which takes the reference as a parameter). Large outputs: `/srv/storage_16tb/projects/doom-e7-work/e19-channels/` (36 MB, `SHA256SUMS`).

| channel | script | command | status |
|---|---|---|---|
| G2 structure (+ N names) | `measure/e19_channels.py` | `python measure/e19_channels.py <port> <out> --draws 10` | done for mochadoom, gore, managed-doom, prboom-plus |
| C call counts | `measure/e19_channel_c.py` | `python measure/e19_channel_c.py <port> <out> --draws 200` | done for all four |
| F fingerprints (distance-graded, decoy null) | not written | | open |
| L lesion distance (top-5 + shuffled-demo null) | not written | | open; gore's screen is finished and analysed |
| S, X (descriptive sub-columns) | cached E12 matches in `doom-e7-work/gene-view/<port>__chocolate-doom.json` | read, not recomputed | available |

## Clarification of Amendment 1 section B (null implementation; dated 2026-11-28, no result read)
Permuting reference labels cannot change the rank-r scores of a fixed score matrix, so the "rank-matched null" is implemented per channel as: **G2** the registered degree-preserving rewired call graph (10 draws, seeds 1000 to 1009; observed range, not a 95% interval, as registered); **C** each port function's demo profile permuted across demos independently per function (200 draws, seed 191), which keeps the counts and breaks the alignment; **F** (to do) E12's pooled K = 25 decoy distances; **N** the share of random port functions that find a name-equal function in a pool with permuted names. The unit of null comparison stays the same rank (1 to 5) in the real and null pools.

## Validation done
* G2: all 107 of E12's cached gore seeds are the rank-1 candidate in `gore_G2_top5.csv` (107 of 107).
* C: real rank-1 distances sit far below the shuffled-profile null (medians 0.29 vs 1.19 Mocha, 0.22 vs 1.13 gore; 0.00 vs about 1 for the two faithful ports, i.e. identical profiles).

## Findings that shape the analysis (read from the run summaries, no hypothesis tested)
* **The raw G2 coupling is a weak per-function strength.** Median rank-1 coupling is about the same as the rewired null (Mocha 1.30e-5 vs 1.43e-5; gore 7.9e-5 vs 6.4e-5; see `CHANNELS_SUMMARY.md`), because global optimal-transport mass is spread over many candidates. E12 used ranks and reciprocal best hits, not magnitudes. Amendment 1's selection-aware strength will therefore give most structure candidates small strengths except the strongest seeds; this is a property of the channel and is reported, not tuned away.
* G2 and N cover the **whole repository blind view** (gore 996, Mocha 3,037, managed-doom 1,285, prboom-plus 2,430 port functions; 2,477 reference functions). The registered **instrumented scope filter (the 230 chocolate-doom functions in the screened files) is applied at analysis time**; best hits outside it are coded out-of-scope, as registered.
* C needs at least 5 co-replayed demos: scorable port functions 169 (Mocha), 166 (gore, 74 demos), 239 (managed-doom), 192 (prboom-plus); reference pool 165 (160 for gore's demo set) of 230.

## Still to do before any map is built
F and L channel scripts; the identifier-normalised fingerprint run for M8 (scanner lens setting to be committed here); stratum definitions for the strengths; then the amendment's computations. Nothing in E19 has been scored.
