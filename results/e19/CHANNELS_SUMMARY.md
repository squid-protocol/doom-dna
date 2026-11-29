# E19 channel outputs, chocolate-doom reference (summary only; the CSVs are in /srv/storage_16tb/projects/doom-e7-work/e19-channels/, listed with checksums in SHA256SUMS there)

| port | G2: port functions scored | G2 median rank-1 coupling | rewired-null median rank-1 | N unique name pairs | C: port functions scorable (>=5 demos) | C median rank-1 distance | shuffled-profile null median |
|---|---|---|---|---|---|---|---|
| mochadoom | 3037 | 1.30e-05 | 1.43e-05 | 365 | 169 | 0.286 | 1.189 |
| gore | 996 | 7.88e-05 | 6.42e-05 | 704 | 166 | 0.215 | 1.127 |
| managed-doom | 1285 | 3.87e-05 | 3.78e-05 | 180 | 239 | 0.000 | 0.891 |
| prboom-plus | 2430 | 3.68e-05 | 3.28e-05 | 695 | 192 | 0.000 | 1.075 |

## F (fingerprints) and L (lesions) added (2026-11-28)

| port | F0: port functions | F0 median rank-1 distance | F0 decoy median | F1c: functions | F1c real | F1c decoy | L: port functions usable | L median rank-1 D | L scrambled-null median |
|---|---|---|---|---|---|---|---|---|---|
| mochadoom | 1751 | 0.355 | 0.379 | 1751 | 0.105 | 0.122 | 112 | 0.067 | 0.125 |
| gore | 812 | 0.356 | 0.345 | 812 | 0.087 | 0.110 | 140 | 0.076 | 0.129 |
| managed-doom | 947 | 0.312 | 0.327 | 947 | 0.095 | 0.116 | 136 | 0.047 | 0.125 |
| prboom-plus | 2044 | 0.183 | 0.243 | 2044 | 0.074 | 0.111 | 160 | 0.084 | 0.134 |

## Pairwise nulls for the registered 'agrees' bar (20,000 random cross-port pairs per port and channel, seed 190)

| port | channel | pairs | median score | 5th percentile | 95th percentile |
|---|---|---|---|---|---|
| mochadoom | G2 | 20000 | 4.36e-10 | 2.67e-16 | 6.21e-07 |
| mochadoom | C | 20000 | 3.74 | 0.699 | 9.52 |
| mochadoom | L | 20000 | 0.402 | 0.146 | 1 |
| gore | G2 | 20000 | 1.04e-10 | 1.76e-17 | 1.28e-06 |
| gore | C | 20000 | 3.64 | 0.617 | 9.3 |
| gore | L | 20000 | 0.42 | 0.156 | 1 |
| managed-doom | G2 | 20000 | 1.62e-10 | 1.13e-16 | 1.19e-06 |
| managed-doom | C | 20000 | 3.46 | 0.586 | 9.26 |
| managed-doom | L | 20000 | 0.397 | 0.147 | 1 |
| prboom-plus | G2 | 20000 | 4.47e-11 | 1.8e-17 | 4e-07 |
| prboom-plus | C | 20000 | 3.58 | 0.532 | 9.21 |
| prboom-plus | L | 20000 | 0.408 | 0.16 | 1 |
