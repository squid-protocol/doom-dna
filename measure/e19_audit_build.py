"""E19 M6 pilot builder (plan results/e19/M6_AUDIT_PLAN.md): 30 targets per port stratified over the four registered S0 states (allocation 8, 8, 7, 7 over confirmed, confirmed-with-dissent, suggested, split; a state with fewer
functions gives them all and the remainder is filled from the other states), seed 194; each target is shown with a candidate set of up to five chocolate-doom bodies in shuffled order (the registered partner plus up to four decoys:
the other in-scope top-5 members of the channel that contributed most to the pair, then of the other channels, then random same-size-tertile reference functions), blinded (identifiers renamed, comments and strings removed).
Calibration: 5 near-miss items per port (five reference functions of similar size and callee count that are not the partner, so no candidate is right) and 5 identical-text items (a prboom-plus function whose body
is identical to a chocolate-doom function, in the candidate set). Writes <out>/items.json (key, hidden from raters), <out>/batches/batch_NN.md (what raters see), prompt.md. Usage (selfscan venv with e11 data via PYTHONPATH not needed): python e19_audit_build.py <out> [strict|loose]"""
import sys, json, random, sqlite3
from pathlib import Path
sys.path.insert(0, "/srv/storage_16tb/projects/doom-dna-worktrees/e19-twin-assembly/measure")
