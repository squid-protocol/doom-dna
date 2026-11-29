# Function identity has layers (2026-11-29)

**Status:** framework note, not a registered result. It reorganises what E7 to E21 already measured; every number below names the study it comes from. Studies E13 to E21 live on branch `e13-demo-pilot` (not yet on `main`). Terms are provisional (see the last section).

## The claim in one paragraph
There is no single ground truth for "function A in one port is function B in another", because a function can be recognised across programs by several **separable layers**, and **each layer is erased by a different kind of change**. Renaming erases the name and leaves the shape; reformatting and small edits erase the text and the shape and leave the name; translation erases the text, and keeps the call-graph position only if the architecture survives; a from-scratch rewrite erases everything except, at most, the role. So the useful question is not "are these twins?" but **"in which layers are these twins?"** Every pair gets a profile, and the profiles fall into a small number of kinds, each with testable predictions.

## The layers

| layer | what it is | how we measure it | what erases it |
|---|---|---|---|
| **Name** | the identifier people call it by | normalised name key (E7, E12) | renaming |
| **Code text** | the body's tokens (comments excluded) | name-masked 4-token shingles, Jaccard (E9 text arbiter) | reformatting, edits, any translation |
| **Body shape** | size, branching, loops, operator counts | 37-feature fingerprint, `sfs twins` (E7, E12 rung F0) | reformatting (line-count ratios), added statements |
| **Wiring** | its position in the call graph: callers, callees, neighbourhood | graph seeds and extension (E12 rungs G1, S, E) | rewiring; translations that restructure the program (OOP decomposition) |
| **Role (behaviour)** | what it does when the game runs | call counts on the same demos (E17, E19), lesion phenotypes (E14 to E17), body swaps (E20) | only a real change of behaviour |

Candidate layers not yet tested as layers: **comments** (an exploratory run exists, see below; registered test drafted as E22), **data touched** (globals, struct fields, constants and lookup tables), **type signature**, **placement** (file, module) and **history** (version lineage). The literature check of 2026-11-29 is meant to say which of these are distinct layers and what they are already called.

### Body shape and wiring are separate layers
Our first framing ("names versus structure") put both in one bucket. E12 shows they come apart in opposite directions:
* **Mocha Doom (Java):** fingerprints work (72% to 90% precision on 29 to 46 pairs), graph methods fail (4%).
* **gore (Go), doom-scheme, dartdoom:** fingerprints emit almost nothing (0% to 0.7% of functions), graph seeds and extension reach 0.91 (Go), 0.43 (Scheme), 0.59 to 0.75 (Dart) at N = 250.
* **The wiring layer is real signal:** a degree-preserving rewire drops graph-only matching from 0.37 to 0.01 and extension from 0.45 to 0.11 (E12).

## What erases what (measured cells only)

| change | name | code text | body shape | wiring | role | source |
|---|---|---|---|---|---|---|
| rename every function | **erased** (0.00) | kept (masked by construction) | **kept** (0.95) | n/m | n/m | E9 spike-ins |
| rename + strip comments + reformat | erased | n/m | partly (0.49 / 0.64) | n/m | n/m | E9 |
| the above + one statement per function | erased | n/m | mostly erased (0.43 / 0.00 small module) | n/m | n/m | E9 |
| years of fork evolution (C) | mostly kept (Crispy 83% of linuxdoom's names) | mostly erased (Crispy 23%; Doom Retro 63% names vs 0.3% text) | tracks text (closer to text in 21 of 22 ports) | n/m | kept on faithful forks (six C engines identical on 1,800 of 1,800 demos) | E7, E13 |
| translation keeping the architecture (Go, Scheme, Dart) | mostly kept (gore nearest by names: doomgeneric 0.77) | erased | erased | **kept** (0.91 Go) | partly (gore diverges by tic 6; one-token bug found) | E7, E12, E13 |
| OOP translation (Java) | partly (name key undercounts renames: Mocha about 0.18) | erased | **kept** (72% to 90%) | erased (4%) | mostly kept (291 of 300 demos gameplay-identical) | E12, E13 |
| OOP translation (C#, Kotlin) | partly | erased | erased | erased | managed-doom: fully faithful on every demo set; Kocoa: diverges on all 500 | E12, E13 |
| from-scratch rewrite reusing DOOM's vocabulary | **kept, misleadingly** (names attach room4doom 0.15, fsharp-doom 0.11, fps-cob 0.09, helion 0.06) | erased | erased (structure attaches none) | erased | partly (room4doom: 45 of 300 demos gameplay-identical) | E7, E13 |

`n/m` = not measured. The empty cells are the research programme: the known-truth benchmark (below) fills the first three rows completely.

## Kinds of pair, by the layers they share

| kind (provisional) | layers shared | example in our data | prediction |
|---|---|---|---|
| **Full twin** | all | chocolate-doom to crispy-doom near-copies | every method agrees; swaps pass (E20: 24 of 25 near-identical pairs pass) |
| **Translated twin** | name, wiring, role; not text | gore functions | names and graph seeds find them, fingerprints cannot |
| **Reshaped twin** | name, body shape, role; not wiring | Mocha Doom functions | fingerprints find them, graph methods cannot |
| **Disguised copy** | text or shape, not name | E9 renamed spike-ins | structure finds them, names cannot |
| **Namesake (false friend)** | name only | room4doom, helion, fsharp-doom, fps-cob | names attach them, nothing else does; behaviour diverges |
| **Analog (convergent)** | role only | untested: from-scratch rewrites with matching behaviour | only behaviour can find them |

## How the studies line up under this lens
* **E7, E8, E9, E10:** name versus body shape and text, under fork evolution, renaming and reformatting.
* **E11, E12:** wiring as its own layer; the two-route matcher is one route per layer (fingerprints read body shape, seeds and extension read wiring), and the gate exists because wiring-based extension emits on unrelated code.
* **E13 to E17:** the role layer: demo conformance, same-break-same-role (E14: matched Jaccard 0.87 against 0.23 control, registered, passed), lesion classes, diagnosis.
* **E19:** all layers together; it found they are **not independent** (names and call counts phi 0.52 to 0.80), which this lens explains: faithful porting preserves both together, so they co-vary across pairs without being the same evidence. Without names, almost nothing outside behaviour is corroborated (E19 M8).
* **E20:** a swap is the strictest test of the role layer. Role signals predict which swaps pass among non-copies (call counts AUC 0.89, lesion distance 0.90); the body-shape confidence score does not (0.17). Agreement in shape does not imply agreement in role.

## What this framework predicts (tests to run)
1. **Comments as a layer (E22, drafted):** comments are natural-language text, so they may survive translation where code text cannot. The exploratory run (`followups/comment-and-temporal-evidence/FINDING.md`, unregistered, before E7's corrections) reported comment-only matches at 92% (Mocha), 94% (Kocoa), 96.5% (gore) precision, but comments often contain the function's own name, so the result may be the name layer in disguise. **First direct look (2026-11-29, `followups/comment-survival/FINDING.md`):**
   * **Translations:** Mocha keeps 70% of linuxdoom's comment paragraphs word for word, Kocoa 66%, gore 49%, against 0.0% for unrelated programs and under 1% for id Software's Quake engines.
   * **Name mentions don't explain it:** dropping comments that mention a function name barely changes these figures.
   * **A from-scratch rewrite carries the original's comments:** room4doom keeps about 10% verbatim although no code layer attaches it to DOOM.
2. **Analogs:** do room4doom's or helion's functions line up with chocolate-doom's by role (call counts on the same demos) when no other layer agrees?
3. **Known-truth benchmark:** apply one change at a time to chocolate-doom with known mapping (clang-based rename, reformat, reorder, inline, split, added statements; c2rust translation of doomgeneric), check behaviour is preserved by the demo digests, and read off which layers survive each change, with real precision and recall.
4. **Data layer:** constants, lookup tables (`finesine`, `finetangent`), and struct fields touched should survive translation and renaming; binary-diffing tools lean on exactly this.

## Limits
* One program family (DOOM), mostly C-lineage; behaviour means "on what the demos observe".
* The layers are measured by our instruments, and an instrument failure looks like layer loss (E13: the static call graph misses function-pointer thinker calls).
* The layers co-vary in real ports (E19), so a pair's profile is evidence, not independent votes.

## Terms (provisional)
Working names in this note: name, code text, body shape, wiring, role. Alternatives under consideration: **label / sequence / shape / wiring / role**, with **annotation** for comments and **data** for constants and fields; for pair kinds, biology's **homolog** (shared ancestry) versus **analog** (shared role only) and **ortholog** versus **paralog** (twins across ports versus duplicates inside one, like `P_InterceptVector` and `P_InterceptVector2` in E20).

## Prior art and vocabulary (first pass, 2026-11-29; references from a model's recall, NOT yet verified)
A literature scan (model-written from memory; no source opened, every citation to be checked before use) suggests:
* **Code-clone types** (Roy and Cordy 2007; Bellon et al. 2007): Type-1 identical, Type-2 renamed identifiers, Type-3 edited statements, Type-4 same behaviour, different syntax. This is a **ladder of tolerated edits**, not separable layers: it has no slot for "name matches, nothing else does" (our namesakes) or for call-graph position. Our layers should be mapped onto it, not replace it.
* **Origin analysis** (Godfrey and Zou 2005; Kim, Notkin and Grossman 2007) already matches functions across versions with separate evidence sources: name, signature, metric fingerprint, callers and callees, location. Our body-shape versus wiring split has precedent there.
* **Binary diffing** (BinDiff, Diaphora; Dullien and Rolles 2005) matches in a cascade: exact hash, names, **string references and constants**, then control-flow shape, then call-graph propagation from matched anchors. Constants and strings are a layer we do not measure yet.
* **Semantic clones** (Jiang and Su 2009; Wagner et al. 2016): behaviourally similar code is often not a real clone, which is our analog kind; no agreed ground truth there either.
* **Provenance** (Software Heritage; Davies et al. 2011, "software bertillonage"): history is the only layer that proves ancestry; every other layer is evidence. Suggests a separate **lineage-confirmed** flag on pairs.
* **Biology** (Fitch; Koonin 2005): homology = shared ancestry regardless of similarity; homoplasy/analogy = convergence; ortholog (split by speciation, our port-to-port twin) versus paralog (split by duplication inside one codebase).
* **Words to avoid:** "structural" (means AST or dependence-graph similarity in clone work) and "semantic" (means behaviour in clone work, word meaning in NLP).
* **Candidate layers it adds:** data (constants, strings, globals, struct fields, tables; weight rare constants), placement (file and definition order, which translators often keep), history, and signature (better as a filter than a layer). Whether a control-flow-graph hash adds anything beyond the 37-feature fingerprint should be tested before calling it a layer.
