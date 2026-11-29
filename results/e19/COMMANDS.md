# E19 D0 commands and status (2026-11-28)

Reference for every run: `chocolate-doom` (scan `doom-e7-work/scans/704cb35f0/chocolate-doom`). Environment: `doom-e7-work/e11/venv/bin/python`, structural-fingerprint-scanner and e7-three-trees on the path as in `measure/e12_ladder.py` (the gene-view copy of the ladder, which takes the reference as a parameter). Large outputs: `/srv/storage_16tb/projects/doom-e7-work/e19-channels/` (36 MB, `SHA256SUMS`).

| channel | script | command | status |
|---|---|---|---|
| G2 structure (+ N names) | `measure/e19_channels.py` | `python measure/e19_channels.py <port> <out> --draws 10` | done for mochadoom, gore, managed-doom, prboom-plus |
| C call counts | `measure/e19_channel_c.py` | `python measure/e19_channel_c.py <port> <out> --draws 200` | done for all four |
| F fingerprints F0 and F1c (distance-graded, decoy null, K = 25 seeds 0..24) | `measure/e19_channel_f.py` | `python measure/e19_channel_f.py <port> <out> --k 25` | done for all four |
| L lesion distance D (top-5 + scrambled-signature null) | `measure/e19_channel_l.py` | `python measure/e19_channel_l.py <port> <out> --draws 100` | done for all four (gore on the 62 demos kept by the E17 wrapper) |
| pairwise null for the registered agree bar (G2, C, L) | `measure/e19_pair_null.py` | `python measure/e19_pair_null.py <port> <out>` then `... <port> <out> --lesion` | done for all four (20,000 random cross-port pairs per port and channel, seed 190, with sizes and reach for matching) |
| S, X (descriptive sub-columns) | cached E12 matches in `doom-e7-work/gene-view/<port>__chocolate-doom.json` | read, not recomputed | available |

## Clarification of Amendment 1 section B (null implementation; dated 2026-11-28, no result read)
Permuting reference labels cannot change the rank-r scores of a fixed score matrix, so the "rank-matched null" is implemented per channel as: **G2** the registered degree-preserving rewired call graph (10 draws, seeds 1000 to 1009; observed range, not a 95% interval, as registered); **C** each port function's demo profile permuted across demos independently per function (200 draws, seed 191), which keeps the counts and breaks the alignment; **F** E12's decoy distances (target features shuffled within archetype strata, seeds 0..24 as in E12 K = 25), rank 1 to 5; **L** per draw each port function's kill-fraction row is permuted across demos, its median log-tick is replaced by that of a random other port function and its failure-class mix by that of another (seed 192 plus draw, 100 draws), which breaks the link between a function and its signature and keeps the marginals; **N** the share of random port functions that find a name-equal function in a pool with permuted names. The unit of null comparison stays the same rank (1 to 5) in the real and null pools.

## Validation done
* G2: all 107 of E12's cached gore seeds are the rank-1 candidate in `gore_G2_top5.csv` (107 of 107).
* C: real rank-1 distances sit far below the shuffled-profile null (medians 0.29 vs 1.19 Mocha, 0.22 vs 1.13 gore; 0.00 vs about 1 for the two faithful ports, i.e. identical profiles).

## Findings that shape the analysis (read from the run summaries, no hypothesis tested)
* **The raw G2 coupling is a weak per-function strength.** Median rank-1 coupling is about the same as the rewired null (Mocha 1.30e-5 vs 1.43e-5; gore 7.9e-5 vs 6.4e-5; see `CHANNELS_SUMMARY.md`), because global optimal-transport mass is spread over many candidates. E12 used ranks and reciprocal best hits, not magnitudes. Amendment 1's selection-aware strength will therefore give most structure candidates small strengths except the strongest seeds; this is a property of the channel and is reported, not tuned away.
* G2 and N cover the **whole repository blind view** (gore 996, Mocha 3,037, managed-doom 1,285, prboom-plus 2,430 port functions; 2,477 reference functions). The registered **instrumented scope filter (the 230 chocolate-doom functions in the screened files) is applied at analysis time**; best hits outside it are coded out-of-scope, as registered.
* C needs at least 5 co-replayed demos: scorable port functions 169 (Mocha), 166 (gore, 74 demos), 239 (managed-doom), 192 (prboom-plus); reference pool 165 (160 for gore's demo set) of 230.

## Validation of F and L
* F: all 4 of E12's cached gore F0 twins are the rank-1 candidate. Real versus decoy median rank-1 distance (see `CHANNELS_SUMMARY.md`): F0 clearly below the decoy only for prboom-plus (0.183 vs 0.243), marginally for managed-doom and Mocha, not for gore (0.356 vs 0.345); F1c below the decoy for all four.
* L: gore rank-1 candidate has the matching name for 56% of port functions (74% in the top 5; counts functions with no partner too), consistent with the E17 gore analysis; real D is far below the scrambled null on every port.

## Direction of the agree bar
Higher is closer for the G2 coupling (bar = 95th percentile of the pairwise null), lower is closer for the C and L distances (bar = 5th percentile). Per-port medians and tails are in `CHANNELS_SUMMARY.md`.

## Still to do before any map is built
The map analysis code (written, tested on synthetic data and frozen in a commit before it is run on real channels); the identifier-normalised fingerprint run for M8 (a re-scan with identifiers normalised; scanner lens setting to be committed here); stratum definitions for the strengths; applying the 230-function instrumented-scope filter; then the amendment's computations. Nothing in E19 has been scored.

## Clarifications dated 2026-11-28, written before the rewired-null and names-free runs (no result of either read; full definitions in `RUN_PLAN_REWIRED_NAMESFREE.md`)
1. **M4(b) rewired null.** The registration says "degree-preserving call-graph rewiring (10 draws, the observed range reported)" without saying which graph. Implemented as E12's directed double-edge swaps on the table-level call graph that `e19_m4.py` reads, in three kinds (port rewired, reference rewired, both), partner assignment held at its observed value, seeds `[192, d]` (port) and `[192, 100 + d]` (reference). The more conservative reading is taken as the null: the envelope (highest draw mean over the three kinds). Observed Form A and B must reproduce `map_v2_m4` to 1e-9.
2. **M8 identifier normalisation.** The registration says only "identifier tokens normalised". Fixed as: tree-sitter alpha-renaming of identifier tokens to positional v1, v2, ... per file (keep list `e19_blind.KEEP`), comments replaced by newlines, strings emptied, C macro bodies renamed by word, line numbers preserved. Comment and string blanking go beyond the literal wording; they are included because names occur there and the scanner may read them (the more conservative reading for a names-free claim). The reference `chocolate-doom` is normalised the same way. Scanner lens setting: unchanged (F0 = structure lens, F1c = portable lens with rank-normalised composition, as E12 and the cached lists); only the scanned text differs. Scanner setting for the re-scan: engine `704cb35f0`, E7/E10 re-scan procedure.
3. **M8 channel set.** N removed; F recomputed; G2, C, L unchanged (G2's descriptors share the identifier-bearing signals with F: stated limit, not recomputed). Both configurations (full, behaviour-blind) for all four ports, in all five views (Amendment 2 asks for gore and Mocha in the behaviour-blind form; all four are shown).
4. **Controls.** `ctl` re-scan (unchanged export) to separate pipeline noise from normalisation; `nonly` decomposition (N removed, F as cached); replication gate on four cells with the unmodified channel set.
5. **Row space.** F emissions from the re-scans are mapped to the original scan rows by (file path, start line); unaligned pairs are dropped and counted.
6. **Order of the ports** is read on three pre-declared quantities (corroboration rate, combined breakdown share, Form A), strictly, in all five views.
