/* E20 donor-level shim for doomretro (our code; ONE header per donor, written once, frozen with results/e20/DONOR_COVERAGE_PLAN.md before the donor coverage check; no per-pair edits).
   Same pattern as e20_shim_pb.h, kept minimal: doomretro is a Boom-descended engine with its own settings (r_*, compat_*, bloodsplat state, liquid clipping, friends): none of those is mapped, so functions that use
   them do not bind (UNSCORABLE by rule). Only names that have a vanilla value are pinned (Doom 1.9: no friends, no bouncing missiles, no notarget cheat, no infinite ammo, no manual zero tags).
   Each non-blank line below is one counted shim line when the donor text uses its name. */
#ifndef E20_SHIM_DR_H
#define E20_SHIM_DR_H
#define M_Random() M_Random()
#define MF_FRIEND 0
#define MF_BOUNCES 0
#define CF_NOTARGET 0
#define infiniteammo 0
#define zerotag_manual 0
#endif
