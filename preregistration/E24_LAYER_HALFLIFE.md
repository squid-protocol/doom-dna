# DOOM-E24 (DRAFT v1, 2026-11-29): layer half-life, E8 with every identity layer

**Status: DRAFT, unregistered.** It needs two independent design reviews and a dated reconciliation before registration. No E24 quantity is computed before registration.
* **Builds on:** E8 (`preregistration/E8_HALF_LIFE.md` and its amendments: snapshots, lineages, the growth confound), E22 (layer monitor, comment arm, `name_hyb`) and E23 (call vocabulary, fields).
* **Framework:** `docs/notes/FUNCTION_IDENTITY_LAYERS.md`.

## A. Why, and what is already known (disclosure)
E22 found a **stability order** across ports: body shape is lost first, then code text, then comments, while names barely move. E23 added fields and call vocabulary. Both were measured **at one moment per port** (its pinned head). The explanation offered is pressure: a layer erodes only when something forces it to change (the compiler for code, idioms for shape, naming conventions for names), and nothing forces a comment to change.

A cross-port snapshot cannot show that erosion happens **over time inside one port**. E24 looks back through each port's history and asks whether each layer decays at its own rate, in the order the snapshot suggests.

Known before this design:
* **E8 (names and structure over the same snapshots):**
  * names decayed about as much as structure: a median fall of 0.11 against 0.09;
  * the structure trend vanished once repository growth (function count) was controlled, because one-to-one matching gets crowded;
  * fork dates were recovered for 2 of 3 same-language pairs;
  * controls behaved.
* **The E22 and E23 values at the heads,** which are the E7 pins, and so the f = 1 snapshots.
* **The exploratory isotonic-decay run** in `followups/comment-and-temporal-evidence` (structure only).

## B. Questions
1. Within a port's history, does each layer's retention of linuxdoom's functions fall with age, and how much?
2. Is the order of decay the same as the cross-port stability order? In particular, do comments decay more slowly than code text, and names more slowly than comments?
3. Does the answer survive E8's growth confound?
4. Can each layer date a fork (E8's part b), and which does it best?

## C. Corpus (E8's, unchanged)
* **Snapshots:** E8's 281 scans (engine `704cb35f0`), with each snapshot's exported source (`doom-e7-work/halflife/snaps/<tag>/_export`). Plans: calendar fractions {1, 1/2, 1/4, 1/8, 1/16, 1/32, 0} as primary, E8's commit-count plan as a sensitivity, and E8's yearly fork grids for part (b).
* **Primary sample:** E8's 11 independent lineages: chocolate-doom, woof, prboom-plus, doomretro, eternity, odamex, gzdoom, srb2, fastdoom, edge-classic, inter-doom.
* **Children** (crispy-doom, nugget-doom, dsda-doom) are analysed on their post-fork segment only.
* **Translations with history** (mochadoom, kocoa-doom, managed-doom) are descriptive.
* **Controls:** helion, rust-doom, freedoom, curl, nginx, libuv.
* **Usable snapshot:** E8's rule (at least 100 eligible functions, not underpowered). A lineage is scored only if it has at least 4 usable calendar snapshots.
* **Reference:** linuxdoom 1.10 at its pin (R1), fixed.

## D. Layers (each as registered in E22 or E23, unchanged)
| layer | definition | source |
|---|---|---|
| N name | `name_hyb` (Amendment 1); the E12 key as a sensitivity | E22 |
| T code text | arbiter tokens, Jaccard at the pair at least 0.6 | E22 monitor F-2 |
| B body shape | F0 fingerprint distance with the pooled K = 25 cutoff per snapshot; unobservable for a snapshot with over 10,000 functions (gzdoom) or where F0 emits under 5% | E22 monitor F-1 |
| C comments | the E22 comment arm (masking, decoys, cutoff) run on the snapshot | E22 |
| V call vocabulary | the E23 arm (3-item minimum, at least 2 shared, subsystem decoys) | E23 |
| F fields | the E23 arm | E23 |

**Wiring is not measured:** its E22 null was too weak to read.

## E. Measures per snapshot
1. **Retention at the chosen partner (primary).** For each eligible linuxdoom function f:
   * **The partner:** g\* is chosen in the snapshot by E22's rule (each of N, T, B, C, V and F nominates its own passing partner; plurality; ties ambiguous).
   * **A layer's state:** kept, changed, conflict or unobservable at g\*.
   * **Retention of layer L:** the share kept on **strict rows for L**, those whose g\* is nominated by at least 2 layers other than L.

   Because this asks whether f's partner still carries the layer, rather than how many one-to-one matches survive, it is less exposed to E8's crowding confound.
2. **Reach (secondary, E8-style).** The share of linuxdoom's eligible functions for which layer L's own matcher emits a partner at its own cutoff. Reported, and known to be crowding-sensitive.
3. **Anchored share.** The share of linuxdoom's functions with any g\*, reported as context.

## F. Hypotheses and tests (scored on lineages with at least 4 usable calendar snapshots)
For each lineage and layer, the **amplitude** is `Δ_L = retention(earliest usable) − retention(head)`, and the **trend** is Kendall tau-b between age in years and retention. Function-level bootstrap per snapshot, as in E8; time points are never resampled.

**Primary:**
* **P1 (comments outlast code text over time):** across scored lineages where both are observable at 4 or more snapshots, `Δ_T − Δ_C > 0`, by a one-sided Wilcoxon signed-rank test at p < 0.05. P1 needs at least 8 such lineages; otherwise it is untestable.
* **P2 (names outlast comments over time):** `Δ_C − Δ_N > 0`, by the same test and rule.

**Secondary:**
* **S1:** the median trend tau is at most −0.3 for T and C, and is in (−0.3, 0.3] for N.
* **S2 (growth control):** P1 and P2 repeated with each lineage's retention adjusted for log eligible functions. The per-lineage slope of retention on age, controlling for log function count, enters the Wilcoxon test in place of Δ.
* **S3 (the order agrees with the snapshot):** the per-lineage ordering of the median Δ over B, T, C, V, F and N, compared with the order E22 and E23 found across ports. Reported as Kendall tau between the two orderings, with no threshold.

**Descriptive:**
* functional form (exponential against two-phase; burst share);
* the commit-count sensitivity;
* the E12 key for N;
* fork dating per layer on E8's child and parent grids (crispy/chocolate, nugget/woof, dsda/prboom-plus, kocoa/mocha), using E8's change-point rule and its plus-or-minus one year criterion;
* translations with history;
* controls (no layer's retention above its shuffled-partner null at any snapshot).

**Null per snapshot:** g\* shuffled within the snapshot's size deciles (25 draws), as in E22. A retention is meaningful only above it.

## G. Limits
* **Same rows E8 used:** the same 11 lineages, so power is modest, and the same import-date caveat (a first commit is not a copy date).
* **The layer cutoffs are refitted per snapshot:** decoys scale with the snapshot, so a cutoff change is part of the measurement.
* **Partners are re-chosen per snapshot:** g\* may move between snapshots. That is a feature, since the question is whether f is still recognisable, but it is reported (the share of functions whose g\* is the same function across adjacent snapshots).
* **Body shape** is unobservable in gzdoom and in many Boom-family snapshots. **Code text** is observable in C ports only.
* **Not blind:** E8 results and the head-snapshot layer values are known.

## H. Order of work
1. Reviews, reconciliation, registration.
2. Freeze a snapshot runner reusing the frozen E22 and E23 code, with paths parametrised to snapshot exports. Smoke test on two chocolate-doom snapshots, reporting counts only.
3. Run all usable snapshots (2 cores; per-snapshot rows written to disk as they finish).
4. Freeze the analysis code, then run it.
5. Write the report.
