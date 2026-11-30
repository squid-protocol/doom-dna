# E24 layer half-life: generated scores (registered analysis)


## P1 (comments outlast code text: D_T - D_C > 0): **UNTESTABLE**


Bound A: 7 lineages; Wilcoxon one-sided p 0.1727, Holm 0.3454; relative-scale p 0.1244; log-odds p 0.1244

| lineage | snapshots used | D first layer | D second layer | difference | bootstrap 95% |
|---|---|---|---|---|---|
| chocolate-doom | 7 | 0.380 | 0.293 | +0.087 | -0.144 to +0.182 |
| woof | 6 | 0.139 | 0.070 | +0.069 | -0.072 to +0.275 |
| prboom-plus | 5 | 0.237 | 0.128 | +0.109 | +0.042 to +0.201 |
| doomretro | 6 | 0.695 | 0.602 | +0.093 | -0.261 to +0.321 |
| odamex | 6 | 0.385 | 0.343 | +0.042 | -0.200 to +0.217 |
| srb2 | 7 | -0.000 | -0.000 | +0.000 | +0.000 to +0.000 |
| inter-doom | 7 | -0.164 | 0.102 | -0.266 | -0.430 to -0.074 |

Bound B: 7 lineages; Wilcoxon one-sided p 0.0139, Holm 0.0277; relative-scale p 0.0374; log-odds p 0.0139

| lineage | snapshots used | D first layer | D second layer | difference | bootstrap 95% |
|---|---|---|---|---|---|
| chocolate-doom | 7 | 0.215 | 0.212 | +0.003 | -0.086 to +0.158 |
| woof | 6 | 0.139 | 0.070 | +0.069 | -0.071 to +0.253 |
| prboom-plus | 5 | 0.197 | 0.107 | +0.090 | +0.023 to +0.187 |
| doomretro | 6 | 0.730 | 0.627 | +0.103 | -0.251 to +0.336 |
| odamex | 6 | 0.358 | 0.291 | +0.066 | -0.156 to +0.234 |
| srb2 | 7 | -0.000 | -0.000 | +0.000 | -0.056 to +0.000 |
| inter-doom | 7 | 0.096 | 0.095 | +0.001 | -0.064 to +0.086 |

## P2 (names outlast comments: D_C - D_N > 0): **UNTESTABLE**


Bound A: 7 lineages; Wilcoxon one-sided p 0.5417, Holm 0.5417; relative-scale p 0.0139; log-odds p 0.6234

| lineage | snapshots used | D first layer | D second layer | difference | bootstrap 95% |
|---|---|---|---|---|---|
| chocolate-doom | 7 | 0.293 | 0.304 | -0.011 | -0.096 to +0.202 |
| woof | 6 | 0.070 | -0.000 | +0.070 | +0.000 to +0.222 |
| prboom-plus | 5 | 0.128 | 0.139 | -0.011 | -0.117 to +0.068 |
| doomretro | 6 | 0.602 | 0.629 | -0.028 | -0.272 to +0.146 |
| odamex | 6 | 0.343 | 0.537 | -0.193 | -0.344 to +0.004 |
| srb2 | 7 | -0.000 | -0.000 | +0.000 | +0.000 to +0.000 |
| inter-doom | 7 | 0.102 | -0.198 | +0.300 | +0.077 to +0.519 |

Bound B: 7 lineages; Wilcoxon one-sided p 0.0139, Holm 0.0277; relative-scale p 0.0139; log-odds p 0.1727

| lineage | snapshots used | D first layer | D second layer | difference | bootstrap 95% |
|---|---|---|---|---|---|
| chocolate-doom | 7 | 0.212 | 0.020 | +0.192 | +0.103 to +0.353 |
| woof | 6 | 0.070 | -0.000 | +0.070 | +0.000 to +0.204 |
| prboom-plus | 5 | 0.107 | -0.000 | +0.107 | +0.058 to +0.174 |
| doomretro | 6 | 0.627 | 0.015 | +0.612 | +0.441 to +0.885 |
| odamex | 6 | 0.291 | 0.050 | +0.241 | +0.102 to +0.386 |
| srb2 | 7 | -0.000 | -0.000 | +0.000 | +0.000 to +0.000 |
| inter-doom | 7 | 0.095 | -0.198 | +0.293 | +0.070 to +0.502 |

## S2 growth

| lineage | r(age, log eligible) | identifiable |
|---|---|---|
| chocolate-doom | 0.788 | yes |
| woof | 0.915 | no |
| prboom-plus | 0.845 | yes |
| doomretro | 0.957 | no |
| odamex | 0.984 | no |
| gzdoom | 0.991 | no |
| srb2 | 0.938 | no |
| inter-doom | -0.075 | yes |

S2 downsampling, P1 (bound A): 7 lineages, median difference -0.016, one-sided p 0.6562

S2 downsampling, P2 (bound A): 7 lineages, median difference -0.151, one-sided p 0.9844

### Fixed-effects model per layer (retention ~ age + log eligible + lineage; bound A)

* N: age coefficient +0.0075 per year, log-size coefficient -0.5073 (44 points)
* T: age coefficient +0.0045 per year, log-size coefficient -0.4272 (44 points)
* B: too few points
* C: age coefficient -0.0046 per year, log-size coefficient -0.1834 (44 points)
* V: age coefficient -0.0277 per year, log-size coefficient -0.0663 (44 points)
* F: age coefficient -0.0041 per year, log-size coefficient -0.2208 (50 points)

## S3 ordering (bound A, layers observable in >= 8 lineages)

median D: F 0.120

observed order (most lost first): ['F']; cross-port order: ['F']; Kendall tau nan

## Sensitivities (bound A, descriptive)


### N_e12

* chocolate-doom: cohort 594, D 0.318
* woof: cohort 108, D -0.000
* prboom-plus: cohort 89, D 0.139
* doomretro: cohort 89, D 0.629
* odamex: cohort 41, D 0.537
* gzdoom: cohort 0, D n/a
* srb2: cohort 10, D -0.000
* inter-doom: cohort 121, D -0.198

### C_per_snapshot

* chocolate-doom: cohort 406, D 0.279
* woof: cohort 159, D -0.000
* prboom-plus: cohort 145, D 0.007
* doomretro: cohort 129, D 0.393
* odamex: cohort 79, D 0.294
* gzdoom: cohort 0, D n/a
* srb2: cohort 25, D -0.000
* inter-doom: cohort 170, D -0.061

### C_strict_masking

* chocolate-doom: cohort 406, D 0.293
* woof: cohort 159, D -0.000
* prboom-plus: cohort 145, D 0.107
* doomretro: cohort 129, D 0.481
* odamex: cohort 79, D 0.294
* gzdoom: cohort 0, D n/a
* srb2: cohort 25, D -0.000
* inter-doom: cohort 170, D 0.071

### Drop the earliest kept snapshot (P1, P2 differences, bound A)

* P1: 7 lineages, median +0.029, p 0.3438
* P2: 7 lineages, median -0.011, p 0.6234

## Per-lineage retention curves (bound A)


**chocolate-doom** (ages 0.0, 0.7, 1.3, 2.6, 5.2, 10.5, 21.1)
* N (cohort 594): 1.00, 0.89, 0.87, 0.85, 0.81, 0.79, 0.78
* T (cohort 605): 1.00, 0.85, 0.83, 0.80, 0.75, 0.73, 0.71
* B (cohort 635): 1.00, 0.80, 0.76, 0.73, 0.68, 0.65, 0.61
* C (cohort 406): 0.99, 0.83, 0.81, 0.80, 0.74, 0.72, 0.70
* V (cohort 244): 1.00, 0.82, 0.79, 0.75, 0.70, 0.68, 0.66
* F (cohort 295): 1.00, 0.92, 0.91, 0.91, 0.88, 0.88, 0.87

**woof** (ages 0.0, 0.0, 1.1, 1.6, 8.2, 18.3)
* N (cohort 108): 1.00, 1.00, 1.00, 1.00, 1.00, 0.56
* T (cohort 161): 0.67, 0.66, 0.66, 0.66, 0.66, 0.24
* B (cohort 0): -, -, -, -, -, -
* C (cohort 159): 0.47, 0.46, 0.46, 0.46, 0.46, 0.21
* V (cohort 51): 0.65, 0.65, 0.65, 0.65, 0.65, 0.06
* F (cohort 156): 0.81, 0.81, 0.81, 0.81, 0.81, 0.35

**prboom-plus** (ages 1.4, 2.7, 4.6, 11.6, 23.3)
* N (cohort 89): 0.99, 0.99, 0.99, 0.87, 0.85
* T (cohort 133): 0.66, 0.65, 0.64, 0.47, 0.43
* B (cohort 0): -, -, -, -, -
* C (cohort 145): 0.48, 0.48, 0.48, 0.37, 0.36
* V (cohort 35): 0.71, 0.71, 0.71, 0.40, 0.31
* F (cohort 150): 0.81, 0.81, 0.81, 0.71, 0.69

**doomretro** (ages 0.4, 0.8, 1.6, 3.2, 6.4, 12.8)
* N (cohort 89): 0.99, 0.87, 0.67, 0.61, 0.46, 0.36
* T (cohort 145): 0.61, 0.44, 0.30, 0.21, 0.10, 0.05
* B (cohort 0): -, -, -, -, -, -
* C (cohort 129): 0.88, 0.78, 0.64, 0.57, 0.42, 0.33
* V (cohort 29): 0.86, 0.76, 0.45, 0.24, 0.10, 0.10
* F (cohort 154): 0.86, 0.74, 0.53, 0.49, 0.34, 0.23

**odamex** (ages 0.6, 1.2, 2.4, 4.8, 9.9, 19.7)
* N (cohort 41): 1.00, 1.00, 1.00, 0.95, 0.73, 0.46
* T (cohort 69): 0.59, 0.61, 0.61, 0.57, 0.43, 0.17
* B (cohort 0): -, -, -, -, -, -
* C (cohort 79): 0.62, 0.59, 0.57, 0.57, 0.44, 0.27
* V (cohort 14): 0.86, 0.86, 0.86, 0.86, 0.64, 0.29
* F (cohort 82): 0.67, 0.68, 0.66, 0.59, 0.41, 0.33

**gzdoom** (ages 0.0, 0.6, 1.3, 2.6, 5.1, 10.2)
* N (cohort 0): -, -, -, -, -, -
* T (cohort 0): -, -, -, -, -, -
* B (cohort 0): -, -, -, -, -, -
* C (cohort 0): -, -, -, -, -, -
* V (cohort 0): -, -, -, -, -, -
* F (cohort 4): 0.75, 0.75, 0.75, 0.50, 0.50, 0.50

**srb2** (ages 0.0, 0.3, 0.7, 1.4, 2.8, 5.7, 11.4)
* N (cohort 10): 0.90, 0.90, 0.90, 0.90, 0.90, 0.70, 0.70
* T (cohort 26): 0.35, 0.35, 0.35, 0.35, 0.35, 0.27, 0.27
* B (cohort 0): -, -, -, -, -, -, -
* C (cohort 25): 0.40, 0.40, 0.40, 0.40, 0.40, 0.28, 0.32
* V (cohort 1): 1.00, 1.00, 1.00, 1.00, 1.00, 0.00, 0.00
* F (cohort 20): 0.85, 0.85, 0.85, 0.85, 0.80, 0.75, 0.80

**inter-doom** (ages 0.0, 0.1, 0.2, 0.4, 0.8, 1.6, 3.3)
* N (cohort 121): 0.99, 0.24, 0.24, 0.26, 0.98, 0.96, 0.91
* T (cohort 146): 0.82, 0.36, 0.36, 0.37, 0.82, 0.78, 0.74
* B (cohort 0): -, -, -, -, -, -, -
* C (cohort 170): 0.78, 0.79, 0.79, 0.79, 0.76, 0.73, 0.68
* V (cohort 45): 0.84, 1.00, 1.00, 1.00, 0.80, 0.80, 0.76
* F (cohort 165): 0.84, 0.99, 0.99, 0.99, 0.82, 0.81, 0.80
