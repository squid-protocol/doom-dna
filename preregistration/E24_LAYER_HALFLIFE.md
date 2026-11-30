# DOOM-E24: layer half-life, E8 with every identity layer

**Status: RECONCILED (v2, 2026-11-29); becomes REGISTERED by the commit that adds this file in this form, before any E24 retention, reach or cutoff is computed.**
* **Reviews:** v1 (commit in history) had two independent reviews, a Claude subagent (`results/e24/E24_review_claude.md`) and Gemini `gemini-4-neon-high` (`results/e24/E24_review_gemini.md`), reconciled in section K.
* **Feasibility:** a counts-only table (section C) was computed from snapshot metadata before this version. It reads no layer value.
* **Builds on:** E8 and its amendments, E22 (monitor, comment arm, `name_hyb`) and E23 (call vocabulary, fields).

## A. Why, and what is already known (disclosure)
E22 and E23 found a **stability order across ports**: body shape is lost first, then code text, then fields and comments; names barely move. Call vocabulary erodes fast in C but survives translation. The explanation offered is pressure: each layer erodes only when something forces it to change. Those orders were measured at one moment per port. E24 asks whether **each layer decays over time inside a port's history**, in that order.

Known before this design, so the predictions are informed:
* **E8:** names fell by a median 0.11 and structure by 0.09, and the structure trend vanished once function count was controlled. E8's `snapshots.csv` already holds name survival and code-text reach (`text_end`) for every snapshot.
* **E22 and E23:** the values at the heads, which are the f = 1 snapshots.
* **The exploratory isotonic-decay run** (structure only).
* **This version's feasibility table** (section C).

## B. Questions
1. In a port's history, does each layer's hold on linuxdoom's functions fall with age, and by how much?
2. Do comments decay more slowly than code text, and names more slowly than comments, as the snapshot across ports suggests?
3. Does the answer survive E8's growth confound?

## C. Corpus and snapshot rules (fixed now)
* **Snapshots:** E8's calendar plan (fractions 1, 1/2 … 1/32 and 0) and E8's scans (engine `704cb35f0`) with their exported source.
* **Usable snapshots:** duplicates by commit are collapsed first. A snapshot is **excluded** if any of these hold (all metadata, no layer value):
  * it is underpowered (E8);
  * its exact-duplicate share is above 0.25;
  * its C or C++ language share differs from the lineage head's by 10 points or more.
* **The feasibility table** (counts only; computed before this version):

| lineage | distinct usable | excluded: duplicates / language shift | kept | scored |
|---|---|---|---|---|
| chocolate-doom | 7 | 0 / 0 | 7 | yes |
| woof | 6 | 0 / 0 | 6 | yes |
| prboom-plus | 6 | 1 / 0 | 5 | yes |
| doomretro | 6 | 0 / 0 | 6 | yes |
| eternity | 7 | 0 / 4 | 3 | no |
| odamex | 6 | 0 / 0 | 6 | yes |
| gzdoom | 7 | 1 / 0 | 6 | yes |
| srb2 | 7 | 0 / 0 | 7 | yes |
| fastdoom | 4 | 1 / 3 | 0 | no |
| edge-classic | 6 | 2 / 3 | 3 | no |
| inter-doom | 7 | 0 / 0 | 7 | yes |

  **8 lineages are scored** (at least 4 kept distinct snapshots). The other three are descriptive.
* **Children, translations and controls:** children (crispy-doom, nugget-doom, dsda-doom), translations with history (mochadoom, kocoa-doom, managed-doom) and controls (helion, rust-doom, curl, nginx, libuv) are descriptive. freedoom is dropped: it has 1 usable snapshot.
* **Test code** is excluded for every layer (E23's rule).
* **Fork dating is not part of E24.** E8 covered it, and pairwise child-against-parent matching needs code that is not built.

## D. Layers, with snapshot-invariant settings (fixed now)
**Nominators.** Only **N, T, B and C** nominate partners: E22's four-layer rule, unchanged. **V and F are measured, never nominators,** which avoids a name-derived voting bloc.

**Anchors for each layer's partner (leave-layer-out, independent of names where it matters):**

| layer | partner nominated by | why |
|---|---|---|
| N | T, B, C (names never anchor names, and V and F, which are name-built, are excluded) | so that names cannot anchor themselves |
| T | N, B, C | |
| B | N, T, C | |
| C | N, T, B | |
| V | T, B, C | V is name-built, so N may not anchor it |
| F | N, T, B, C | |

**Per-layer settings:**
* **N:** `name_hyb`; the E12 key as a sensitivity.
* **T:** E9 arbiter tokens, kept if Jaccard at the pair is at least 0.6.
  * Observable where P is C or C++, the same language family as linuxdoom.
  * A pure-C sensitivity drops odamex and gzdoom.
* **B:** F0 distance kept at or below a **lineage-pooled cutoff**. The real and decoy (K = 25) twin distances are pooled over the lineage's kept snapshots, and E7 Amendment 2's q-value at 0.01 gives one cutoff per lineage.
  * Unobservable for any snapshot over 10,000 functions.
  * Unobservable if the lineage-pooled F0 emits under 5% of eligible functions at the head.
* **C:** the E22 comment arm, with three frozen pieces:
  * **The masker** uses linuxdoom's function names plus the regex rules only, with the control vocabulary as in E22. Snapshot function names are never used, so a port's growth cannot change how linuxdoom's comments are masked.
  * **IDF** is fitted once per lineage, on linuxdoom's documents plus the head snapshot's documents, and applied to every snapshot.
  * **The cutoff** is lineage-pooled the same way as B: the cosines of real and decoy reciprocal best hits, pooled over kept snapshots, to one q-value cutoff.
* **V and F:** the E23 arms, with the same frozen IDF and lineage-pooled cutoff.
  * **V adds a registered C standard library drop list,** the fix for E23's C1 failure: `printf fprintf sprintf snprintf vsprintf vsnprintf vfprintf puts fputs fopen fclose fread fwrite fseek ftell fflush fgets fgetc feof ferror rewind remove rename malloc calloc realloc free memcpy memmove memset memcmp strcpy strncpy strcat strncat strcmp strncmp strcasecmp strncasecmp strlen strchr strrchr strstr strdup strtol strtoul atoi atof exit abort qsort bsearch vastart vaend vaarg vacopy assert`.
  * The E23-unchanged V is a sensitivity.

**An empty pooled cutoff** makes that layer unobservable for the whole lineage, not zero, since no snapshot then separates real from decoy. **Below a non-empty cutoff, a layer that fails is "changed".** That is decay, not missing data.

## E. Measure: a fixed cohort (primary)
**The cohort.** For each lineage and layer L, the cohort is the set of linuxdoom eligible functions f that, **at the lineage's earliest kept snapshot**:
* have a partner nominated by at least 2 of L's anchor layers agreeing;
* have L observable at that partner.

**At each later kept snapshot,** f's partner is chosen by L's anchors (plurality; ties are ambiguous). L is then:
* **kept** if it passes at that partner;
* **lost** if it fails, or if no partner exists (**bound A: unanchored counts as lost**);
* or the unanchored are dropped from that snapshot (**bound B**).

**Retention** is the share of the cohort kept. Two quantities are reported per snapshot as context: the anchor-source mix, and the share of cohort functions whose partner is the same port function as at the previous snapshot.

**Secondary measures:**
* **Reach:** the share of linuxdoom functions observable for L whose own matcher emits a passing partner at the pooled cutoff, with unanchored counted as lost.
* **Continuous similarity:** cosine, Jaccard or distance at the partner, before any threshold.

## F. Hypotheses and tests (8 scored lineages)
**Decay statistic.** For each lineage and layer L, `D_L = −(Theil-Sen slope of retention on age in years) × (lineage span in years)`: the decline over the lineage's history implied by its trend, using every kept snapshot. For a paired comparison of two layers, the slope uses **only the snapshots where both layers are observable**.

**Intervals:** a function-level bootstrap with 2,000 draws, resampling cohort functions **jointly across all of a lineage's snapshots**, clustered by linuxdoom source file.

**Tests use the per-lineage point estimates:** one-sided exact Wilcoxon signed-rank across lineages, **Holm-corrected over P1 and P2.**

**Primary:**
* **P1 (comments outlast code text):** `D_T − D_C > 0`.
* **P2 (names outlast comments):** `D_C − D_N > 0`.

**What counts as passing:** each needs at least 8 lineages where both layers are observable at 4 or more kept snapshots, otherwise it is **untestable**. It passes only if it passes under **both** bound A and bound B. Holm is computed separately under each bound.

**Power (stated now):** with 8 lineages, the exact one-sided Wilcoxon reaches p < 0.025 (the first Holm step) only when at most about one lineage goes the other way with a small difference. A failed P1 or P2 therefore cannot show that the layers decay alike.

**Secondary:**
* **S1, relative scale:** P1 and P2 repeated on `D_L / retention(earliest)`, and on the log-odds change.
* **S2, growth:**
  * **Collinearity:** `r(age, log eligible functions)` is reported per lineage. If |r| > 0.9, a per-lineage partial slope is declared unidentifiable.
  * **Downsampling control:** each later snapshot's candidate port functions are subsampled to the earliest snapshot's function count (10 draws, seed 240) before matching; P1 and P2 are recomputed on the mean.
  * **Pooled model:** a mixed model `retention ~ age + log n_obs_L + (1 | lineage)` per layer, with the age coefficients compared.
  * **Note:** the paired difference `D_T − D_C` already cancels any size effect common to both layers.
* **S3, ordering:** the median D over the layers observable in 8 or more lineages, ordered and compared with the order across ports from E22 and E23. Reported as Kendall tau, with no threshold.

**Descriptive:**
* **Sensitivities:** dropping the earliest kept snapshot; per-snapshot cutoffs and IDF; the E12 name key; E23-unchanged V; E22 strict masking (name subwords dropped) for C.
* **Other ports:** eternity, fastdoom and edge-classic, children (post-fork segment), translations, and the share of unobservable comments over age.
* **Controls:** reach and false pairs per 1,000 eligible functions, unrelated programs and rewrites kept separate. The tolerated level is at most 1 per 1,000 in at least 90% of control snapshots.

## G. Limits
* **8 lineages:** low power, as stated above. The import-date caveat remains: a first commit is not a copy date.
* **Cohort definition:** the cohort is defined at the earliest kept snapshot, which may already be diverged (odamex, gzdoom). The floor-limited layers there are flagged by the relative-scale sensitivity.
* **Nominators:** partners are re-chosen per snapshot by fixed anchor sets. Bound A and bound B bracket the effect of losing anchors.
* **Pooled cutoffs** remove the per-snapshot size effect of the decoys, but not crowding in reciprocal best hits. The downsampling control addresses that.
* **Not blind:** E8 curves and the head values are known.

## H. Order of work
1. Register (this commit).
2. Write the snapshot runner (frozen E22 and E23 code, paths set to snapshot exports, the settings of section D) and the analysis code, and freeze both.
3. Smoke test on two chocolate-doom snapshots, reporting counts only: cohort sizes, observable layers, the anchor mix.
4. **A counts-only layer-observability table** for the 8 lineages: for each layer, whether the pooled cutoff is non-empty and the number of snapshots where it is observable. It decides P1 and P2 testability **before any retention is read.**
5. Run all kept snapshots with 2 cores, writing rows to disk as they finish.
6. Run the analysis.
7. Write the report.

## K. Reconciliation of the two reviews (2026-11-29)
**Both reviews found (adopted):**
* **Strict rows on a shifting population, with survivorship (Claude 2, Gemini 1).** Replaced by a fixed cohort with bounds A and B.
* **Per-snapshot cutoffs and IDF bring growth back (Claude 3, Gemini 1).** Replaced by lineage-pooled cutoffs and a frozen IDF and masker.
* **P2 decided by construction, and name circularity (Claude 1, Gemini 4).** N is anchored only by T, B and C; V and F never nominate.
* **Endpoint Δ and early artefacts (Claude 4 and 5, Gemini 3).**
  * A Theil-Sen slope over the snapshots both layers share replaces the endpoints.
  * Exclusion rules come from metadata: duplicates, language shift, and duplicate commits collapsed.
  * Dropping the earliest snapshot is a sensitivity.
* **Testability and power (Claude 6, Gemini 2).**
  * T is defined exactly (C and C++, with a pure-C sensitivity).
  * The feasibility table comes first, and Holm correction is applied.
  * The power statement is written out.
  * A counts-only observability step runs before any retention.
* **Growth control (Claude 8, Gemini 5).** A collinearity rule, a downsampling control, a pooled model, and the sign fixed (D defined as decline).
* **The partner rule (Claude 9).** E22's four nominators, unchanged.
* **V's libc defect (Claude 10, Gemini 4).** A registered libc drop, with E23-unchanged as a sensitivity.
* **Fork dating (Claude 13, Gemini 6).** Removed from E24.
* **Controls (Claude 14, Gemini 7).** Reach-based, with a tolerance.
* **Bootstrap (Claude 12, Gemini 7).** Joint function resampling, clustered by file.
* **Disclosure (Claude 15, Gemini 7).** E8's `text_end` curves.

**Adopted from Claude only:**
* The relative and log-odds sensitivity.
* The share of partners that stay the same.
* Strict masking as a sensitivity.
* The share of unobservable comments over age.

**Adopted from Gemini only:**
* The frozen comment masker.
* Continuous similarity reported.
* Uniform test-code exclusion.
* Explicit coding of an empty cutoff as against a failure below it.

**Declined or limited:**
* **Gemini's "empty cutoff means retention 0".** With pooled cutoffs, an empty cutoff means no snapshot separates real from decoy, so the layer is unobservable for that lineage. Below a non-empty cutoff, failing is counted as decay.
* **Claude's file-restricted candidate pool.** Replaced by the downsampling control, which needs no rename tracking.
