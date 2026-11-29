# E22 audit (P1): generated results

Readers: Claude subagent and Gemini (agy), code only, comments removed, identifiers masked. Kappa (SAME vs not) over all rated items: 0.976 (n = 195).

| program | audited precision (stratum-weighted) | name-disagree confirmed | name-agree confirmed | decoys confirmed (calibration) | emitted strata | missing |
|---|---|---|---|---|---|---|
| gore | 1.000 | 0/0 (und 0) | 8/8 (und 0) | 0/8 (und 0) | dis 0 / agr 235 | 0 |
| doom-scheme | 1.000 | 1/1 (und 0) | 8/8 (und 0) | 0/8 (und 0) | dis 1 / agr 103 | 0 |
| dartdoom | 1.000 | 3/3 (und 0) | 8/8 (und 0) | 0/8 (und 0) | dis 3 / agr 14 | 0 |
| mochadoom | 1.000 | 24/24 (und 0) | 8/8 (und 0) | 0/8 (und 0) | dis 117 / agr 34 | 0 |
| kocoa-doom | 0.962 | 22/23 (und 1) | 7/7 (und 1) | 1/8 (und 0) | dis 113 / agr 17 | 0 |
| managed-doom | 1.000 | 24/24 (und 0) | 0/0 (und 0) | 0/8 (und 0) | dis 112 / agr 0 | 0 |
| room4doom | 0.913 | 13/15 (und 0) | 8/8 (und 0) | 0/8 (und 0) | dis 15 / agr 8 | 0 |

**P1 (audited precision >= 0.85 on each of mochadoom, kocoa-doom, gore): PASSED**
