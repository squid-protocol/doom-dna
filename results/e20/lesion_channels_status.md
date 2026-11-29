# E20 donor lesion screens: status (PAUSED by owner, 2026-11-28)

**The driver was NOT written or launched. No screen has run. No lesion outcome was read.** Only builds and validation checks were done.

Code (all new, no frozen file edited): `demo/harness/mscreen/` build_c_donor.py (parametrised schemata builder: crispy-doom, woof, dsda-doom, doomgeneric), donor_common.py, donor_clean.py (engine's own clean digests + repeat-run check), validate_donor.py, prep_dg_scr.py, prep_boom_scr.py, e13_dg_main.c. Data under demo-study/: build/{crispy-scr,dg-scr,woof-scr,dsda-scr}, prefix3/ (SDL3, SDL3_net, OpenAL, libsndfile, libzip built for woof/dsda), screen/<engine>_v2/.

| engine | state |
|---|---|
| crispy-doom | built (8531 lesions, 243 functions, 17 dropped, 16/16 files matched); clean digests 77/77 demos (all Freedoom demos run), repeat runs byte-identical 77/77; zero-lesion 77/77; profile F 79 / S 2227 lines. Classical-rebuild check was cut short at about 17 of 20 lesions: all identical except one (lesion 11877, kind `not`, P_SetThingPosition: switch vs rebuild differ on one demo: unresolved, to inspect). A first mismatch (1767) was a validator precedence artefact, fixed (rebuild now parenthesises the node). |
| doomgeneric | built (7271 lesions, 227 functions, 14 dropped, 16/16 matched); clean 77/77, repeat-identical 77/77; zero-lesion 77/77. Classical check, profile check: not run. |
| woof | SDL3 stack built; engine with 19-column digest builds and replays; schemata build was mid-compile-loop (needs the ill-typed-lesion fallback just added); not validated. |
| dsda-doom | not started (needs OpenGL headers/stub; sources prepared in build/dsda-scr, libsndfile/libzip ready). |

Runner note: runner.py/check_zero.py pick the binary by name; screen/crispy-doom_v2 and doomgeneric_v2 carry a `chocolate-doom` symlink to the engine so `--engine c` works unedited. woof needs `woof.pk3` beside the binary (copied).

## To resume
Finish woof (rerun `build_c_donor.py woof screen/woof_v2`), dsda, resolve lesion 11877, write orch/orch_donors.sh, then launch detached with nohup, PID files in /home/joe/.claude/jobs/2d0f7fb1/tmp/donor_screen.pid (wrapper) and donor_screen_runner.pid (python runner); stop by `kill <runner pid>` then the wrapper pid (by PID, never pkill -f). Runner is resumable.
