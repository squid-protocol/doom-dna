# The experiments, one by one

The study ran in four acts. Each act changed the question the next one asked. Every confirmatory experiment from E5 on was registered before it ran. From E7 on, each was reviewed by two independent reviewers before registration. Failed predictions are listed as failed.

* **Act 1 (E1–E6):** can DOOM be found in a port without reading names?
* **Act 2 (E7–E12):** names against structure, through history, sideways between ports, and inside the method.
* **Act 3 (E13–E21):** behaviour. Do matched functions *act* the same?
* **Act 4 (E22–E26):** identity has layers. What survives, layer by layer?

Results for E13–E21 live on the [`e13-demo-pilot`](https://github.com/squid-protocol/doom-dna/tree/e13-demo-pilot) branch. Links marked **(branch)** go there.

Some words used below:
* **Structure** or **fingerprint:** a function's shape (size, arguments, keyword counts), compared without names.
* **Seed-and-extend:** match the most confident pairs first, then walk outward along the call graph.
* **Decoy:** a shuffled look-alike used to estimate how many matches chance alone would produce.

## Act 1: can DOOM be found without reading names? (E1–E6)

| | question | outcome | results |
|---|---|---|---|
| **E1** | Did the Java, Kotlin and C# ports really lose DOOM's subsystem wiring, or do their many tiny methods hide it? | **Refuted.** Collapsing tiny wrappers moved the wiring score by at most +0.020, against +0.10 predicted. Seed-and-extend later found a partial rescue (managed-doom 14.0% to 18.9%). | [FINDING](../followups/oop-function-collapse/FINDING.md) |
| **E2** | Does measuring keyword *shares*, rather than keywords per line, place functions across languages? | No verdict stated. gore (Go) moved from 0.603 to 0.622 against a bar of 0.60; Dart, Scheme and Java unchanged. | [FINDING](../followups/composition-lens/FINDING.md) |
| **E3** | How much of the low wiring scores comes from files left outside any subsystem? | Not run as registered. A related cross-language twin test found 0 twins in gore, dartdoom and doom-scheme. | [cross-lang-twins](../followups/cross-lang-twins/FINDING.md) |
| **E4** | Why does raw graph-shape distance not separate ports from unrelated programs? | Not run; listed as open. | — |
| **E5** | Five repos picked before cloning: can blind matching tell true ports from from-scratch engines? | **3 confirmed, 2 falsified.** cydoomgeneric placed under doomgeneric; DOOM-style-Game and doome at 0%. iron-doom (predicted at least 25%) gave 0%: it was rebuilt as an entity-component design. doomarkable gave 0%: it is a 41-function wrapper. | [E5 results](../followups/seed-and-extend/DOOM_E5_RESULTS.md) |
| **E6** | In games built from DOOM's engine, is the DOOM core still found? | **Heretic 77.6%, Hexen 58.2%, Doom64EX 41.8%** all cleared their bars; SRB2 24.2% just missed 25%; dhewm3 too large to score. | [E6 results](../followups/seed-and-extend/DOOM_E6_RESULTS.md) |

**What Act 1 taught:**
* Name-blind seed-and-extend finds DOOM in true ports, including across languages (gore in Go: 76%).
* It finds nothing in from-scratch engines.
* A new architecture (ECS) erases the call-graph signal even when the port says where it came from.

## Act 2: names against structure, history and borrowing (E7–E12)

| | question | outcome | results |
|---|---|---|---|
| **E7** | Do names and name-blind structure each recover the family tree? Which is better? Do 15 withheld programs place correctly? | **Both far above chance** (structure 0.62, names 0.71, chance 0.24). Structure tracked text survival in 21 of 22 ports. **Names placed the withheld set better** (12 against 11; structure placed 3 of 5 positives). With a pooled 25-decoy cutoff (Amendment 2), 5 of 6 predictions were met. | [E7](../results/e7/E7_RESULTS.md), [Amendment 2](../results/e7_amendment2/E7_AMENDMENT_2_RESULTS.md) |
| **E8** | Through a port's history, do names stay flat while structure decays, and can a copy date be read off? | **Not supported.** Names decay too (median fall 0.11, structure 0.09). Structure's decay mostly vanishes once growth is controlled. Dating did not beat simple guesses. | [E8](../results/e8/E8_RESULTS.md) |
| **E8b** | Does comparing each port with its closest ancestor, not linuxdoom, explain E8? | **Met but fragile:** 5 of 6 ports (p = 0.031); it fails the C-only sensitivity check; controls not met. | [E8b](../results/e8b/E8B_RESULTS.md) |
| **E9** | Does structure or do names better find code copied *sideways* between ports? | **Structure is more precise** (0.39 against 0.19), but it flagged 60 unrelated functions where names flagged 0. A planted renamed copy: structure 0.95, names 0.00. | [E9](../results/e9/E9_RESULTS.md) |
| **E10** | Does reformatting every program the same way before scanning change E7? | **Barely.** 4 of 6 predictions met. Detectability rose slightly (28 against 25), but nearest-neighbour family placement fell (0.62 to 0.54). | [E10 part 2](../results/e10/E10_PART2_RESULTS.md) |
| **E11** | Does a call graph split into stable subsystems, and do ports keep linuxdoom's? (four stages) | **Stage 1 passed:** subsystems are stable and meaningful. **Stage 2:** close copies keep them (edge retention 0.93–0.98). **Stage 3 failed its gate** (kappa 0.08): the partition does not predict other programs' communities. Stage 4 was mostly not met. | [stages 1–4](../results/e11/) |
| **E12** | What does each piece of the matcher add, at equal numbers of matches? | **Within a language, fingerprints alone beat extension. Across languages, extension helps** (Go, Scheme, Dart). Extension also emits pairs on unrelated programs. 3 passed, 4 failed, 1 incomplete. | [E12](../results/e12/E12_RESULTS.md) |

**What Act 2 taught:**
* Names and structure carry different information, and neither is enough alone.
* Names are strong but can mislead.
* Structure survives renaming but over-matches.
* Both fade with time.
* Ground truth, meaning which functions really are the same, is the hard part. That pushed the study towards behaviour.

## Act 3: do matched functions behave the same? (E13–E21, branch)

DOOM's demos record only player inputs, so a demo replays in sync only if the engine computes every tic exactly as the original did. That makes behaviour testable.

| | question | outcome | results |
|---|---|---|---|
| **E13** | Given the demo tic where behaviour first diverges, can a localiser point to an injected bug? | **Primary failed** (23.1% hits against at least 50%). 39 of 110 mutants were detected by the demos. | [E13 part A (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/results/e13/E13_PART_A_RESULTS.md) |
| **E14** | Do structurally matched functions break the same way given the same one-token bug? | **Yes.** Matched pairs agree far more than controls (+0.61, CI +0.44 to +0.73). 4 predictions passed, 1 inconclusive. | [E14 (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/results/e14/E14_CONFIRM_RESULTS.md) |
| **E15** | Does breaking each function define "roles" that recur across ports? | **Main test failed** (no distinct groups), so the rest is exploratory. Plain call counts explain as much as the roles do. | [E15 (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/results/e15/E15_RESULTS.md) |
| **E16** | Can a bug's symptom, looked up in a "break dictionary", find the faulty function? | **managed-doom passed:** top-5 0.97, against 0.36 for standard fault localisation. prboom-plus underpowered. | [E16 (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/results/e16/E16_TEST.md) |
| **E17** | Do break patterns find partner functions in ports that diverge (Java, Go)? | **Underpowered** (6 strong pairs, 40 needed). Descriptively, top-5 0.87 (Java) and 0.80 (Go), but call counts do better (1.00 and 0.94). | [E17 (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/results/e17/E17_RESULTS_NOTE.md) |
| **E18** | Can every evidence layer be merged into one graph that predicts a held-out layer? | **Never scored:** the merged graph failed its stability gate (0.71 against 0.85). | [build report (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/results/doomgraph/BUILD_REPORT_V1.md) |
| **E19** | Laid side by side, how coherent is all the evidence for functional twins? | **Descriptive.** Ports rank the same way under every view. A second, independent kind of evidence agrees for 10–83% of functions, against 1–4% by chance. Blind readers confirmed 96% of "confirmed" pairs. | [E19 (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/results/e19/E19_REPORT.md) |
| **E20** | Swap a port's function into Chocolate Doom and replay the demos: a behavioural ground truth? | **The test works:** identity swaps pass 113 of 113, and decoys pass 0 of 44. 31 of 55 compiled swaps stayed in sync, mostly near-copies. Only 22% of proposals compile, so the confirmatory test was infeasible. | [E20 (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/results/e20/E20_REPORT.md) |
| **E21** | The same swap test reversed: a Boom host with vanilla donors. | **Only drafted;** not reviewed or run. | [draft (branch)](https://github.com/squid-protocol/doom-dna/blob/e13-demo-pilot/preregistration/E21_REVERSE_SWAP.md) |

**What Act 3 taught:**
* Behaviour can be measured exactly, and it agrees with structure where both apply.
* Swapping only works between near-copies, though, so it cannot be the ground truth for distant ports.
* Ports carry several kinds of evidence. The question became how to read them separately.

## Act 4: identity has layers (E22–E26)

The framework: [docs/notes/FUNCTION_IDENTITY_LAYERS.md](notes/FUNCTION_IDENTITY_LAYERS.md). A function is recognised through separate layers: name, code text, body shape, wiring, comments, call vocabulary, fields touched and behaviour. Each is erased by a different kind of change. Each layer gets its own decoy-calibrated cutoff and a blind audit.

| | question | outcome | results |
|---|---|---|---|
| **E22** | The layer monitor: at each linuxdoom function's matched partner, which layers were kept? Plus a comment arm: can comments alone find a function's port? | **The comment arm works:** audited precision 1.00 (Mocha, Java), 0.96 (Kocoa, Kotlin), 1.00 (gore, Go); reader agreement kappa 0.98; masking names out costs almost nothing. **It failed its control test:** comments found genuine Quake code inside doom-ios. Two monitor predictions were unscorable. The owner's blind spot check called 14 of 14 real pairs the same. | [comment arm](../results/e22/E22_COMMENT_ARM_RESULTS.md), [monitor](../results/e22/E22_MONITOR_RESULTS.md) |
| **E23** | Are call vocabulary (names of the functions called) and fields touched (struct members used) identity layers too? | **Yes.** Call-vocabulary precision 0.97–1.00; fields 0.85–0.98; a Rust rewrite's fields 0.85. **Control test failed:** C library calls match unrelated C code, and Quake code turned up in odamex and doom-ios. | [E23](../results/e23/E23_RESULTS.md) |
| **E24** | E8 redone with every layer: how fast does each layer fade over a port's history? | **Registered tests untestable** (7 of 8 lineages too thin; 14 of 25 controls failed). Descriptively, every layer fades. Over 21 years of Chocolate Doom: fields 0.87, names 0.78, code text 0.71, comments 0.70, call vocabulary 0.66, body shape 0.61. The losses follow growth more than age, in bursts. | [E24](../results/e24/E24_RESULTS.md) |
| **E25** | Are the layers distinct? Do blind readers confirm a layer kept while another is lost, in both directions? | **Not in both directions.** "Comments kept, code changed" was confirmed 24 of 40, the reverse 3 of 40. "Fields kept, comments changed" 28 of 40, the reverse 4 of 40. This suggested a nested order of loss: code text, then comments, then fields. | [E25](../results/e25/E25_RESULTS.md) |
| **E26** | Held-out replication: do E22–E25's findings hold on 30 programs never measured? | **Controls clean** (0 pairs on every large control) and **forks precise** (9 of 10 at 0.90 or more): both passed. **The nested order failed to replicate:** forward 13 and 12 of 40, while the reverse appears in 8 of 40 at a strict bar. The Crystal port carries 235 comment pairs at 1.00. Also found: the frozen code's outputs depend on Python's hash seed (about one pair; now pinned). | [E26](../results/e26/E26_RESULTS.md) |

**What Act 4 taught:**
* The layers are real, distinct and calibrated instruments.
* Each is clean on unrelated code and reliable in its own range: comments across languages, fields even into rewrites, names everywhere but with false friends.
* They are not a fixed ladder of loss.
* The paper's thesis is that identity is read through several instruments, each trusted where it has been shown to work.

## Exploratory studies (not registered)
* [Seed-and-extend, 41 ports and 3 controls](../followups/seed-and-extend/FINDING.md); [horizontal borrowing](../followups/seed-and-extend/HORIZONTAL_BORROWING.md) (Chocolate Doom's text UI inside Eternity and Odamex); [cross-pair controls](../followups/seed-and-extend/CONTROLS_CROSSPAIRS.md).
* [Comment survival](../followups/comment-survival/FINDING.md): paragraph-level survival in every program.
* [String literals and constants](../followups/literal-survival/FINDING.md): strings survive translation, but WAD-format strings are forced, not copied.
* [Translation shift](../followups/translation-shift/FINDING.md), [comment and temporal evidence](../followups/comment-and-temporal-evidence/FINDING.md).
