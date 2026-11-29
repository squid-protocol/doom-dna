# Function identity has layers (2026-11-29)

**Status:** framework note, not a registered result. It reorganises what E7 to E22 measured; every number below names the study it comes from.
* **Branches:** E13 to E21 live on branch `e13-demo-pilot`. E22 (the layer monitor and its comment arm) is in PR #19. Neither is on `main` yet.
* **Terms:** provisional (see the last sections).
* **Updated 2026-11-29** with E22: comments are now a measured layer; there is a stability order and a new kind of pair.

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
| **Comments** | the natural-language text attached to the function (header and body comments) | identifier-masked comment documents, TF-IDF cosine, reciprocal best hits with a same-file decoy cutoff (E22) | deliberate deletion or rewriting; nothing forces it |

Candidate layers not yet tested as layers: **data touched** (globals, struct fields, constants and lookup tables), **type signature**, **placement** (file, module) and **history** (version lineage). The literature check of 2026-11-29 is meant to say which of these are distinct layers and what they are already called.

### Body shape and wiring are separate layers
Our first framing ("names versus structure") put both in one bucket. E12 shows they come apart in opposite directions:
* **Mocha Doom (Java):** fingerprints work (72% to 90% precision on 29 to 46 pairs), graph methods fail (4%).
* **gore (Go), doom-scheme, dartdoom:** fingerprints emit almost nothing (0% to 0.7% of functions), graph seeds and extension reach 0.91 (Go), 0.43 (Scheme), 0.59 to 0.75 (Dart) at N = 250.
* **The wiring layer is real signal:** a degree-preserving rewire drops graph-only matching from 0.37 to 0.01 and extension from 0.45 to 0.11 (E12).

## What erases what (measured cells only)

| change | name | code text | body shape | wiring | role | comments | source |
|---|---|---|---|---|---|---|---|
| rename every function | **erased** (0.00) | kept (masked by construction) | **kept** (0.95) | n/m | n/m | n/m directly; comment pairs that the name key calls wrong are real twins (audit: Mocha 24 of 24, managed-doom 24 of 24) | E9 spike-ins, E22 |
| rename + strip comments + reformat | erased | n/m | partly (0.49 / 0.64) | n/m | n/m | erased by construction | E9 |
| the above + one statement per function | erased | n/m | mostly erased (0.43 / 0.00 small module) | n/m | n/m | erased by construction | E9 |
| years of fork evolution (C) | mostly kept (Crispy 83% of linuxdoom's names) | mostly erased (Crispy 23%; Doom Retro 63% names vs 0.3% text) | tracks text (closer to text in 21 of 22 ports) | n/m | kept on faithful forks (six C engines identical on 1,800 of 1,800 demos) | **mostly kept**: 0.60 to 0.90 of strict rows, and kept in a median 25% of functions whose code text changed | E7, E13, E22 |
| translation keeping the architecture (Go, Scheme, Dart) | mostly kept (gore nearest by names: doomgeneric 0.77) | erased | erased | **kept** (0.91 Go) | partly (gore diverges by tic 6; one-token bug found) | **kept** at the name partner: gore 0.73, doom-scheme 0.40; dartdoom 0.07 | E7, E12, E13, E22 |
| OOP translation (Java) | partly (prefix dropped: `P_RemoveMobj` becomes `RemoveMobj`) | erased | **kept** (72% to 90%) | erased (4%) | mostly kept (291 of 300 demos gameplay-identical) | **kept**: 151 comment pairs, audited precision 1.00; 0.43 at the name partner | E12, E13, E22 |
| OOP translation (C#, Kotlin) | partly (prefix dropped) | erased | erased | erased | managed-doom: fully faithful on every demo set; Kocoa: diverges on all 500 | **kept**: managed-doom 112 pairs (audit 24 of 24), Kocoa 130 (audited 0.96); 0.56 and 0.40 at the name partner | E12, E13, E22 |
| from-scratch rewrite reusing DOOM's vocabulary | **kept, misleadingly** (names attach room4doom 0.15, fsharp-doom 0.11, fps-cob 0.09, helion 0.06) | erased | erased (structure attaches none) | erased | partly (room4doom: 45 of 300 demos gameplay-identical) | room4doom: about 10% of linuxdoom's comment paragraphs verbatim, 23 comment pairs (audited 0.91); helion and rust-doom 0 | E7, E13, E22 |
| unrelated programs, and id's Quake engines | none | none | none | none | n/a | 0 comment pairs on every control | E7, E22 |

`n/m` = not measured.

## The stability order (E22 layer monitor)
At one chosen partner per (linuxdoom function, port), the layers are lost in a fixed order as ports drift from linuxdoom. The table gives retention on strict rows (kept out of observable, partner chosen by at least two other layers):

| ports | name | comments | code text | body shape |
|---|---|---|---|---|
| near-copies (doomgeneric, sdl-doom, doom-ascii) | 1.00 | 0.90 | 0.95 | 0.84 |
| diverged vanilla (crispy-doom, fastdoom, doom-ios) | 0.97 to 0.99 | 0.70 to 0.74 | 0.62 to 0.89 | 0.30 to 0.67 |
| Boom family (prboom-plus, woof, nugget, dsda) | 0.93 to 0.97 | 0.60 to 0.76 | 0.27 to 0.48 | unobservable |
| re-architected (odamex, srb2) | 1.00 | 0.33 to 0.67 | 0.26 to 0.33 | unobservable |

**Body shape goes first, then code text, then comments; names barely move.** The likely reason is that each layer erodes only under pressure:
* the compiler forces code changes;
* language idioms force shape changes;
* naming conventions push renames (prefix drops);
* nothing forces a comment to change, so porters carry it across as the spec of what the code does.

The order is descriptive. Strict rows favour well-preserved functions, so the figures are upper bounds. The empty cells are the research programme: the known-truth benchmark (below) fills the first three rows completely.

## Kinds of pair, by the layers they share

| kind (provisional) | layers shared | example in our data | prediction |
|---|---|---|---|
| **Full twin** | all | chocolate-doom to crispy-doom near-copies | every method agrees; swaps pass (E20: 24 of 25 near-identical pairs pass) |
| **Translated twin** | name, wiring, role; not text | gore functions | names and graph seeds find them, fingerprints cannot |
| **Reshaped twin** | name, body shape, role; not wiring | Mocha Doom functions | fingerprints find them, graph methods cannot |
| **Disguised copy** | text or shape, not name | E9 renamed spike-ins | structure finds them, names cannot |
| **Annotated namesake** | name and comments; not code text or shape | E22: 61 to 75 functions per Boom-family or diverged vanilla port (prboom-plus 75, woof 69, nugget 69, doom-ios 65, fastdoom 61, dsda 61); room4doom's carried comments | the code was rewritten under the original comments; comments prove the porter worked from the original |
| **Namesake (false friend)** | name only | room4doom, helion, fsharp-doom, fps-cob | names attach them, nothing else does; behaviour diverges |
| **Analog (convergent)** | role only | untested: from-scratch rewrites with matching behaviour | only behaviour can find them |

**Caution from E22:** "name kept, everything else changed" is the same profile for two different things:
* a **false friend** (from-scratch rewrites);
* a **rewritten descendant** (eternity 392, doomretro 420, odamex 348 such rows).

Names alone cannot tell them apart. That takes lineage, behaviour, or a layer that does not depend on the code text.

## How the studies line up under this lens
* **E7, E8, E9, E10:** name versus body shape and text, under fork evolution, renaming and reformatting.
* **E11, E12:** wiring as its own layer; the two-route matcher is one route per layer (fingerprints read body shape, seeds and extension read wiring), and the gate exists because wiring-based extension emits on unrelated code.
* **E13 to E17:** the role layer: demo conformance, same-break-same-role (E14: matched Jaccard 0.87 against 0.23 control, registered, passed), lesion classes, diagnosis.
* **E19:** all layers together; it found they are **not independent** (names and call counts phi 0.52 to 0.80), which this lens explains: faithful porting preserves both together, so they co-vary across pairs without being the same evidence. Without names, almost nothing outside behaviour is corroborated (E19 M8).
* **E20:** a swap is the strictest test of the role layer. Role signals predict which swaps pass among non-copies (call counts AUC 0.89, lesion distance 0.90); the body-shape confidence score does not (0.17). Agreement in shape does not imply agreement in role.

* **E22:** the comment layer and the layer monitor.
  * **Masked comments match linuxdoom's functions:**
    * about 0.95 to 1.00 precision in forks, gore, Scheme, Java and Kotlin;
    * blind audit: Mocha 1.00, Kocoa 0.96, gore 1.00, managed-doom 24 of 24;
    * 0 pairs on every control.
  * **The registered name key fails on prefix-dropping translations,** so Amendment 1 added an exact-first stem key.
  * **Both registered monitor tests (M1, M2) were unscorable.** In translations only names can choose a partner. In C ports names almost never change where code chooses the partner, so the correlation between names and comments cannot be estimated.
  * **The stability order above is the descriptive result.**
  * **Comments also caught a real lateral transfer:** doom-ios reuses Quake's console code (`Cvar_Get`, `Cmd_AddCommand`).
  * **Human spot check:** the owner confirmed 14 of 14 real pairs, but caught only 1 of 6 decoys, so a quick human pass on masked code does not discriminate.

## What this framework predicts (tests to run)
1. **Comments as a layer: done in E22** (see above). The history of the evidence:
   * The exploratory run (`followups/comment-and-temporal-evidence/FINDING.md`, unregistered, before E7's corrections) reported comment-only matches at 92% (Mocha), 94% (Kocoa) and 96.5% (gore) precision. Comments often contain the function's own name, so that result could have been the name layer in disguise. comments are natural-language text, so they may survive translation where code text cannot. The exploratory run (`followups/comment-and-temporal-evidence/FINDING.md`, unregistered, before E7's corrections) reported comment-only matches at 92% (Mocha), 94% (Kocoa), 96.5% (gore) precision, but comments often contain the function's own name, so the result may be the name layer in disguise. **First direct look (2026-11-29, `followups/comment-survival/FINDING.md`):**
   * **Translations:** Mocha keeps 70% of linuxdoom's comment paragraphs word for word, Kocoa 66%, gore 49%, against 0.0% for unrelated programs and under 1% for id Software's Quake engines.
   * **Name mentions don't explain it:** dropping comments that mention a function name barely changes these figures.
   * **A from-scratch rewrite carries the original's comments:** room4doom keeps about 10% verbatim although no code layer attaches it to DOOM.
   * E22 settled the question: identifier masking changed precision by at most 0.013 (P4 passed).
2. **Analogs:** do room4doom's or helion's functions line up with chocolate-doom's by role (call counts on the same demos) when no other layer agrees?
3. **Known-truth benchmark (now the priority):** apply one change at a time to chocolate-doom with a known mapping.
   * **Changes:** clang-based rename, reformat, reorder, inline, split and added statements; a c2rust translation of doomgeneric.
   * **Behaviour check:** the demo digests confirm behaviour is preserved.
   * **What it measures:** which layers survive each change, with real precision and recall.
   * **What it adds since E22:** independent edits, such as renaming while keeping comments, or stripping comments while keeping names. That is the only way to test whether names and comments are separate layers at the function level. Real ports never change them independently enough to measure it.
4. **Name-anchored wiring:** E22's descriptive W_N (wiring checked through name partners) is 0.87 to 1.00 even in Java and C#.
   * **The conflict:** this disagrees with E12, where graph-only matching failed on those ports.
   * **The likely reading:** local call relations among named functions survive object-oriented translation, while the global graph shape does not.
   * **Why it needs its own test:** E22's null bar was weak (one conserved call passes), so this needs a registered test with a stronger null before it is claimed.
5. **Data layer:** constants, lookup tables (`finesine`, `finetangent`), and struct fields touched should survive translation and renaming; binary-diffing tools lean on exactly this.

## Limits
* One program family (DOOM), mostly C-lineage; behaviour means "on what the demos observe".
* The layers are measured by our instruments, and an instrument failure looks like layer loss (E13: the static call graph misses function-pointer thinker calls).
* The layers co-vary in real ports (E19), so a pair's profile is evidence, not independent votes.
* **Real ports cannot separate names from comments** (E22 M2 unscorable). Independence at the function level needs constructed changes (item 3).
* **Name keys are lower bounds** for Java and C#. Object-oriented renames such as `T_MoveFloor` → `FloorMove.Run` are still missed.
* **Model readers only:** comment-arm precision on translations rests on two model readers; a quick human pass could not tell decoys apart (E22 human check).

## Terms (provisional)
Working names in this note: name, code text, body shape, wiring, role, comments. Alternatives under consideration: **label / sequence / shape / wiring / role**, with **annotation** for comments and **data** for constants and fields; for pair kinds, biology's **homolog** (shared ancestry) versus **analog** (shared role only) and **ortholog** versus **paralog** (twins across ports versus duplicates inside one, like `P_InterceptVector` and `P_InterceptVector2` in E20).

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
