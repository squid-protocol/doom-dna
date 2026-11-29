# Exploratory: how many of linuxdoom's comments survive in each program? (2026-11-29, not registered)

Owner's idea: extract the comments and see how well they match up; a simple word-matching test should find surprisingly good matches. Code: `measure/exploratory_comment_survival.py` (run once, nothing tuned). Numbers: `summary.csv`. Comment text is third-party and stays outside git (`doom-e7-work/comment-layer/`).

## Method
* **Unit:** a comment paragraph, meaning a comment block split at blank comment lines. Comment syntax is handled per language (C-like, `#`, `;`, `--`, Fortran, COBOL, F#).
* **Boilerplate removed:**
  * paragraphs matching licence and header words (licence, copyright, warranty, `$Id`, `$Log`, Emacs mode lines);
  * paragraphs under 4 words;
  * banners repeated in 3 or more linuxdoom files.
* **Result:** 2,237 distinct linuxdoom 1.10 paragraphs; 243 (11%) mention a linuxdoom function name.
* **Matching:** for every linuxdoom paragraph, its best match in the program by TF-IDF word cosine (vocabulary fitted on the pair). Also exact match after normalising (lowercase, words only) and word containment (share of the original's words in the best match).
* **Controls:**
  * unrelated programs (curl, lua, libuv, leveldb, nginx and others);
  * id Software's own later engines (quake, quake2);
  * from-scratch rewrites (helion, room4doom, rust-doom and others).

## Result (share of linuxdoom's comment paragraphs found in the program)

| group | exact | cosine >= 0.9 |
|---|---|---|
| C forks: chocolate-doom, doomgeneric, sdl-doom, doom-wasm, doom-ascii, crispy-doom, cpp-doom | 78% to 81% | 79% to 82% |
| Boom family and later C: prboom-plus, dsda-doom, woof, nugget-doom, inter-doom | 56% to 63% | 57% to 64% |
| **Mocha Doom (Java)** | **70%** | 73% |
| **Kocoa Doom (Kotlin)** | **66%** | 68% |
| doo-cr (Crystal) | 64% | 68% |
| **gore (Go)** | **49%** | 50% |
| doom-scheme | 45% | 46% |
| managed-doom (C#) | 24% | 25% |
| large re-architected engines: gzdoom, doomsday, edge-classic, srb2 | 17% to 29% | 19% to 32% |
| dartdoom | 1.7% | 2.6% |
| doom3-bfg (contains DOOM Classic's source) | 75% | 83% |
| **room4doom (from-scratch Rust)** | **9.6%** (6% of paragraphs of 10+ words) | 10.5% |
| helion and the other from-scratch rewrites | 0% to 0.1% | 0% to 0.1% |
| quake, quake2 (same authors, different code) | 0.5% to 0.9% | 0.5% to 0.9% |
| unrelated programs | 0.0% | 0.0% to 0.1% |

Restricting to paragraphs of 10 or more words barely changes the ports (chocolate-doom 78%, Mocha 67%, Kocoa 63%, gore 48%). Dropping paragraphs that mention a function name barely changes them either (column `cos_ge_0.9_no_name_mention`).

## Reading (descriptive)
1. **Comments are the most translation-proof layer measured so far.**
   * Mocha, Kocoa and gore keep half to two-thirds of linuxdoom's comments word for word.
   * Their code text is fully erased: fingerprints emit 0% to 0.7% for gore (E12).
   * Kocoa's wiring and body shape are erased too.
2. **The null is clean.** Unrelated programs give 0.0% exact, and even id Software's own Quake engines give under 1%. So a high score is not a matter of shared writing style or vocabulary.
3. **Comments can reveal provenance where code cannot.** room4doom is a from-scratch Rust rewrite that structure does not attach to DOOM (E7), yet it carries about 10% of linuxdoom's comments verbatim, so its author worked with the original source open. This may be a sixth kind of pair beside the namesake: **annotated namesake** (name plus comments, no code).
4. **Survival tracks how much a port was rewritten**, roughly in the order the other layers give: C forks first, then the Boom family, then the re-architected engines.

## Limits and leaks
* **This measures survival of comments, not function matching.** Comments are not yet attached to functions.
* **Some comments are code.** Mocha carries commented-out C (`#define PAUSELEN ...`), which is code text, not annotation.
* **Name mentions:** 11% of linuxdoom paragraphs mention a function name. Removing them changes little, but identifiers inside comments were not masked.
* **Matching is one-sided.** Best match per linuxdoom paragraph, with no reciprocal test or decoy cutoff. Exact match needs no cutoff, which is why it is the headline.
* **Vendored copies count:** mood and derp contain linuxdoom itself, so they score 99% to 100%.
* **The extractor is heuristic** (strings are skipped only on one line). Assembly, COBOL and HTML ports have few comments to compare.

## Next
A registered E22: attach comments to functions, mask identifiers, and match functions by comments alone. Score with reciprocal best hits and a decoy cutoff against the name key and the E20 swap anchors. Report each comment's leak class (prose, name mention, commented-out code).
