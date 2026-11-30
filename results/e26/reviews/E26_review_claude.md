<!-- Claude subagent (default model), independent review of E26 DRAFT v1, 2026-11-29. Returned as its final message; saved here. -->
# Review of DOOM-E26 draft v1 (independent design review; Claude reviewer)

**1. Blocking: "frozen pipeline unchanged" does not hold as described.** The class lists and paths are fixed when each module is imported, and in places they are hard-coded.
* `e22_monitor.CROSS = set(E.TR) | {...}` and `SL = E.VF+E.BF+E.RA` are built at import. If the wrapper appends doo-cr, iron-doom, doomf77 or sqldoom to `E.TR` after import, they are not in CROSS. `layer_T` then scores code text across languages, and the translations would flood D1's "comments kept, code changed" cell with spurious rows. E25 itself ruled code text unobservable on translations.
* The draft's new classes, OL and LA, do not exist in `E.CLASS`, so `run_program` and `monitor` raise a KeyError or need edits.
* `e25_audit` hard-codes `R/"e22"/"monitor"`, `R/"e23"/"arms"`, `EXCL` and `LINEAGE` inside its functions. Writing to `results/e26/` breaks `f_states`, `rows_of` and `programs()`. Writing into `results/e22/` instead would pool the old E22 programs into the E26 sample.
* **Fix:** specify the wrapper exactly: which module globals it sets, and that it sets them before import. OL maps to an existing class (see 5). `R` is redirected to a `results/e26` tree. Freeze the wrapper and record its hash. Replace the cpp-doom smoke test with a check that rerunning one E22/E23 program (say doomgeneric) through the wrapper reproduces the stored outputs byte for byte. Assert that CROSS contains every TR program.

**2. Blocking: P3's lineage rule is weaker than E25's, and lineages are undefined.** E25 required 3 lineages; E26 asks for 3 programs. Under `lin(p)=p`, cpp-doom (a Crispy fork), cydoomgeneric (doomgeneric) and d2k (PrBoom+) each count as their own lineage. They belong with the existing chocolate, vanilla-generic and boom lineages.
* **Fix:** extend `LINEAGE` in the registration. Require at least 3 lineages, sample round-robin by lineage, and keep the 97.5% Wilson lower bound of at least 0.3.

**3. Blocking: P3 can pass from the known reader/instrument mismatch alone.** E25 found that readers' "same" is stricter than the instruments' "kept", and most so for code text (Jaccard 0.6). In D1's reverse direction the kept side is code text, so strict readers push its confirmed share down. In the forward direction the changed side is code, so strict readers push it up. Both effects favour "forward at least 0.5, reverse at most 0.25". E25's numbers (0.08 and 0.10) are already likely under any underlying truth. As written, P3 mostly re-measures a bias in the instrument.
* **Fix:** add a registered strict-bar stratum: reverse rows whose kept layer clears a reader-matched bar (for example code Jaccard of at least 0.9, comment cosine in the top decile). Sampling from it is a classification step, not a change to the pipeline. Alternatively, add an unstratified random sample of g* rows and predict the asymmetry in reader space (E25 point 3: 4 against 26, 4 against 39). State in advance how a failed calibration check changes the reading, because it will very likely fail again.

**4. Important: P3 does not say what happens when a cell is untestable.** The nested hypothesis itself predicts a small reverse cell. A reverse cell under 20 rows is then neither a pass nor a fail. About 6 same-language programs feed D1; cydoomgeneric is a near-copy and will mostly land in "both kept". E25 drew on 15 programs.
* **Fix:** score a reverse cell's absolute size, as a rate per g* row, as part of the prediction. Fix n = 40 per direction explicitly. Pre-declare P3 as UNTESTABLE, not passed, when the forward cell lacks 3 lineages.

**5. Important: several class assignments lack support in the manifests.** gzdoom: the map manifest says its lineage is linuxdoom ("yes"); Doomsday's descent is also id-derived; labelling either "own lineage" is unsupported, and E22's RA class exists for exactly these. doom3do derives from id-licensed console source: name the basis or mark it "lineage uncertain" and keep it out of P3. iron-doom: the only manifest entry is "phase-B1-withheld" with no lineage, and E7 found it attaches to nothing, so it could be a rewrite (RW), not a translation. doom3-bfg: manifest class "separate-engine"; cite `scope.csv` (`doomclassic/` only, 836 functions).
* **Fix:** cite a lineage line from the manifests for each assignment, or reclassify.

**6. Important: exclusions are inconsistent.** doomarkable (41 functions) is excluded, but fsharp-doom (39), agentic-cobol-doom-cc (47), fps-cob (48), goom3d (47) and c-raycasting2 (18) are kept. cydoomgeneric, a doomgeneric copy with bindings, is kept while derp is dropped as a duplicate.
* **Fix:** use one size rule, for example E7's 100-function evidence minimum; small look-alikes become descriptive. Either treat cydoomgeneric as a duplicate or report it apart from P2.

**7. Important: P2's threshold ignores in-sample evidence, and pooling hides the Boom family.** E22 measured BF name precision at 0.84 to 0.93, with woof at 0.58; E23 measured BF call vocabulary at 0.68 to 0.94 and fields at 0.77 to 0.96, so 0.85 would have failed in-sample on several Boom programs. d2k contributes at most 3 of about 15 cells, so the 80% rule lets the Boom family fail entirely while P2 still passes. Call vocabulary shares its name stem with `name_hyb` (E23's own limit), so its P2 cells are not evidence.
* **Fix:** set thresholds per class from E22/E23 (for example VF at least 0.90 as in K1, BF at least 0.75). Drop call vocabulary from P2. Require a minimum number of scorable cells, for example 5.

**8. Important: P4 may reduce to one or two cells, with no minimum.** Section A already shows doomf77 at 0% and iron-doom at 0.2% comment survival; field extraction (`.`/`->` access) is undefined for Fortran and SQL. The scorable set is largely predictable from data already seen. The audit's sample sizes, strata, seed, readers and fallback are unstated.
* **Fix:** require at least 3 scorable cells or declare P4 untestable. Name the arms that cannot be observed per language in advance. Register the audit parameters.

**9. Important: the disclosure is incomplete.** These programs already appear in E7 (program-level names: cpp-doom 0.898; d2k and broom placements; iron-doom, doome and others attach to nothing), E10 and E11 (per-program eligible counts and coverage), E12 (doom3-bfg) and E24, a layer study, which found gzdoom's comment cutoff empty and its code text near the floor (0.44% text survival). This contradicts "no function-level layer result exists".
* **Fix:** list every earlier contact, including E7's null result on the look-alikes, which makes P1 largely expected.

**10. Important: a known defect stays frozen in.** E23's C1 found that libc-only callees (`va_*`, `fopen`/`fread`) match unrelated C code; the C raycasters in LA and UN may fail P1 for that reason.
* **Fix:** say in advance that such pairs count as failures under the frozen rule, and report them as the known libc defect. Leave the defect unfixed.

**11. Minor.** P1 is a conjunction of about 42 program-by-arm cells: say whether one failed cell fails P1, and give per-cell power (with 18 to 50 functions the bound is effectively 0 pairs). Name the readers and their fallback, and keep answer keys outside the packet directory. doom3-bfg's `doomclassic` moves globals into `::g->`, so field sets differ systematically: flag it as a hazard for the fields arm. State the analysis split when OL or TR rows enter D3.

**Verdict:** not ready to register. Items 1 to 3 must be fixed first; the others are needed for the "held-out replication" claim to hold up.
