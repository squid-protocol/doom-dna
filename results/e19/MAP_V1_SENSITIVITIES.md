# E19 map v1 sensitivities (2026-11-28): how the out-of-scope decisions move the result

Wrapper `measure/e19_sensitivities.py` over the frozen code (6e509a2, unchanged); the registered view (S0) is shown beside each variant. Instrumented scope; counts are functions.

## Full evidence (names, fingerprints, structure, call counts, lesions)

| port | variant | functions | confirmed | confirmed-with-dissent | suggested | split | opposed | unsupported | structure: agree / contradict / silent | partners out of scope |
|---|---|---|---|---|---|---|---|---|---|
| gore | S0: registered | 226 | 145 | 18 | 31 | 32 | 0 | 0 | 136 / 40 / 50 | 0 |
| gore | S1: out-of-scope hit silent | 226 | 157 | 6 | 50 | 13 | 0 | 0 | 136 / 3 / 87 | 0 |
| gore | S2: no out-of-scope partners | 226 | 145 | 18 | 31 | 32 | 0 | 0 | 136 / 40 / 50 | 0 |
| gore | S3: S1 + S2 | 226 | 157 | 6 | 50 | 13 | 0 | 0 | 136 / 3 / 87 | 0 |
| gore | S4: structure restricted to in-scope pool | 226 | 174 | 13 | 29 | 10 | 0 | 0 | 173 / 8 / 45 | 0 |
| mochadoom | S0: registered | 244 | 47 | 47 | 41 | 109 | 0 | 0 | 75 / 145 / 24 | 35 |
| mochadoom | S1: out-of-scope hit silent | 244 | 79 | 15 | 80 | 39 | 2 | 29 | 44 / 36 / 144 | 4 |
| mochadoom | S2: no out-of-scope partners | 244 | 47 | 47 | 12 | 106 | 11 | 21 | 44 / 154 / 29 | 0 |
| mochadoom | S3: S1 + S2 | 244 | 79 | 15 | 80 | 38 | 3 | 29 | 44 / 36 / 144 | 0 |
| mochadoom | S4: structure restricted to in-scope pool | 244 | 62 | 38 | 40 | 102 | 1 | 1 | 89 / 127 / 28 | 4 |
| managed-doom | S0: registered | 316 | 50 | 42 | 88 | 136 | 0 | 0 | 131 / 152 / 33 | 80 |
| managed-doom | S1: out-of-scope hit silent | 316 | 86 | 5 | 122 | 33 | 7 | 63 | 60 / 4 / 194 | 10 |
| managed-doom | S2: no out-of-scope partners | 316 | 50 | 41 | 21 | 130 | 15 | 59 | 60 / 164 / 37 | 0 |
| managed-doom | S3: S1 + S2 | 316 | 86 | 5 | 118 | 33 | 8 | 66 | 60 / 4 / 191 | 0 |
| managed-doom | S4: structure restricted to in-scope pool | 316 | 94 | 13 | 81 | 124 | 0 | 4 | 174 / 93 / 49 | 10 |
| prboom-plus | S0: registered | 311 | 129 | 33 | 78 | 71 | 0 | 0 | 196 / 67 / 48 | 52 |
| prboom-plus | S1: out-of-scope hit silent | 311 | 145 | 15 | 78 | 29 | 7 | 37 | 150 / 16 / 113 | 8 |
| prboom-plus | S2: no out-of-scope partners | 311 | 128 | 32 | 45 | 58 | 13 | 35 | 152 / 73 / 71 | 0 |
| prboom-plus | S3: S1 + S2 | 311 | 145 | 15 | 74 | 29 | 7 | 41 | 152 / 14 / 109 | 0 |
| prboom-plus | S4: structure restricted to in-scope pool | 311 | 148 | 19 | 86 | 58 | 0 | 0 | 211 / 40 / 60 | 8 |

## Behaviour-blind (names, fingerprints, structure only)

| port | variant | functions | confirmed | confirmed-with-dissent | suggested | split | opposed | unsupported | structure: agree / contradict / silent | partners out of scope |
|---|---|---|---|---|---|---|---|---|---|
| gore | S0: registered | 226 | 126 | 0 | 61 | 39 | 0 | 0 | 137 / 39 / 50 | 1 |
| gore | S1: out-of-scope hit silent | 226 | 126 | 0 | 96 | 3 | 0 | 1 | 136 / 3 / 86 | 0 |
| gore | S2: no out-of-scope partners | 226 | 126 | 0 | 60 | 39 | 0 | 1 | 136 / 39 / 51 | 0 |
| gore | S3: S1 + S2 | 226 | 126 | 0 | 96 | 3 | 0 | 1 | 136 / 3 / 86 | 0 |
| gore | S4: structure restricted to in-scope pool | 226 | 163 | 0 | 55 | 8 | 0 | 0 | 174 / 8 / 44 | 0 |
| mochadoom | S0: registered | 244 | 29 | 0 | 109 | 106 | 0 | 0 | 115 / 106 / 23 | 70 |
| mochadoom | S1: out-of-scope hit silent | 244 | 29 | 0 | 117 | 32 | 0 | 66 | 49 / 32 / 97 | 4 |
| mochadoom | S2: no out-of-scope partners | 244 | 29 | 0 | 43 | 102 | 3 | 67 | 49 / 102 / 38 | 0 |
| mochadoom | S3: S1 + S2 | 244 | 29 | 0 | 113 | 32 | 0 | 70 | 49 / 32 / 93 | 0 |
| mochadoom | S4: structure restricted to in-scope pool | 244 | 44 | 0 | 106 | 91 | 0 | 3 | 127 / 91 / 26 | 4 |
| managed-doom | S0: registered | 316 | 32 | 0 | 223 | 61 | 0 | 0 | 236 / 56 / 24 | 184 |
| managed-doom | S1: out-of-scope hit silent | 316 | 31 | 0 | 107 | 4 | 0 | 174 | 61 / 3 / 82 | 13 |
| managed-doom | S2: no out-of-scope partners | 316 | 31 | 0 | 51 | 50 | 7 | 177 | 61 / 51 / 63 | 0 |
| managed-doom | S3: S1 + S2 | 316 | 31 | 0 | 97 | 4 | 0 | 184 | 61 / 3 / 70 | 0 |
| managed-doom | S4: structure restricted to in-scope pool | 316 | 57 | 0 | 222 | 28 | 0 | 9 | 252 / 24 / 40 | 10 |
| prboom-plus | S0: registered | 311 | 108 | 0 | 140 | 63 | 0 | 0 | 213 / 54 / 44 | 68 |
| prboom-plus | S1: out-of-scope hit silent | 311 | 106 | 0 | 125 | 20 | 0 | 60 | 151 / 16 / 89 | 10 |
| prboom-plus | S2: no out-of-scope partners | 311 | 106 | 0 | 85 | 54 | 4 | 62 | 153 / 50 / 74 | 0 |
| prboom-plus | S3: S1 + S2 | 311 | 106 | 0 | 119 | 20 | 0 | 66 | 153 / 14 / 83 | 0 |
| prboom-plus | S4: structure restricted to in-scope pool | 311 | 120 | 0 | 156 | 35 | 0 | 0 | 225 / 28 / 58 | 8 |

## Reading
* **The registered conflicts on Mocha and managed-doom are mostly the scope filter.** Treating an out-of-scope structure hit as silent (S1) cuts the share of functions in `split` or `confirmed-with-dissent` from 64% to 22% on Mocha and from 56% to 12% on managed-doom; on gore and prboom-plus the change is smaller (gore 22% to 8%, prboom-plus 33% to 14%).
* **Restricting structure to the in-scope pool (S4) is the cleaner like-for-like reading, and it still leaves real disagreement for the two translated ports.** On Mocha 140 of 244 functions are still `split` or `confirmed-with-dissent` (57%), on managed-doom 137 of 316 (43%): structure's best in-scope hit differs from the partner that names, counts and lesions point to. That matches the earlier finding that structure matching fails for the Java and C# ports (E12); on gore and prboom-plus structure agrees much more (gore 173 agreeing, 8 contradicting).
* **S1 hides disagreement that S4 shows to be real for Mocha and managed-doom;** S0 overstates it. Which variant is the headline is a decision for a dated amendment after review; this note does not make it. A reasonable default to propose: S4 for in-scope comparisons (every channel judges the same candidates), S0 and S1 shown beside it.
* **Excluding out-of-scope partners (S2, S3)** changes the partner for 35 to 80 functions per port and surfaces `opposed` and `unsupported` states that the registered view could not show.
* The continuous-channel permissiveness of the registered agree bar (previous note) is unchanged by any variant; Amendment 1's selection-aware strengths are the remedy.
