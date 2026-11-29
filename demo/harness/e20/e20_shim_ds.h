/* E20 donor-level shim for dsda-doom (our code; ONE header per donor, written once, frozen with results/e20/DONOR_COVERAGE_PLAN.md before the donor coverage check; no per-pair edits).
   Same pattern as e20_shim_pb.h: names, RNG stream macros mapped to the host RNG, compatibility flags pinned to vanilla (Doom 1.9 = doom2_19_compatibility), no struct accessors are invented.
   dsda-doom's compatibility enum values are copied from its own doomtype.h (complevel_t). Heretic/Hexen state (map_format, prboom_comp[], hexen constants, skill_info, ...) is NOT mapped: functions that use it do not bind (UNSCORABLE by rule).
   Each non-blank line below is one counted shim line when the donor text uses its name. */
#ifndef E20_SHIM_DS_H
#define E20_SHIM_DS_H
#define dboolean boolean
#define P_Random(c) P_Random()
#define M_Random() M_Random()
extern const int e20_comp_ones[64];
#define comp e20_comp_ones
#define compatibility_level 2
#define compatibility 1
#define demo_compatibility 1
#define mbf_features 0
#define mbf21 0
#define monster_infighting 1
#define monsters_remember 0
#define monkeys 0
#define dogs 0
#define help_friends 0
#define variable_friction 0
#define allow_pushers 0
#define weapon_recoil 0
#define player_bobbing 1
#define heretic 0
#define hexen 0
#define raven 0
#define MF_FRIEND 0
#define MF_BOUNCES 0
#define CF_NOTARGET 0
#define doom_12_compatibility 0
#define doom_1666_compatibility 1
#define doom2_19_compatibility 2
#define ultdoom_compatibility 3
#define finaldoom_compatibility 4
#define dosdoom_compatibility 5
#define tasdoom_compatibility 6
#define boom_compatibility_compatibility 7
#define boom_201_compatibility 8
#define boom_202_compatibility 9
#define lxdoom_1_compatibility 10
#define mbf_compatibility 11
#define prboom_1_compatibility 12
#define prboom_2_compatibility 13
#define prboom_3_compatibility 14
#define prboom_4_compatibility 15
#define prboom_5_compatibility 16
#define prboom_6_compatibility 17
#define placeholder_18_compatibility 18
#define placeholder_19_compatibility 19
#define placeholder_20_compatibility 20
#define mbf21_compatibility 21
#define comp_telefrag 0
#define comp_dropoff 0
#define comp_vile 0
#define comp_pain 0
#define comp_skull 0
#define comp_blazing 0
#define comp_doorlight 0
#define comp_model 0
#define comp_god 0
#define comp_falloff 0
#define comp_floors 0
#define comp_skymap 0
#define comp_pursuit 0
#define comp_doorstuck 0
#define comp_staylift 0
#define comp_zombie 0
#define comp_stairs 0
#define comp_infcheat 0
#define comp_zerotags 0
#define comp_moveblock 0
#define comp_respawn 0
#define comp_sound 0
#define comp_666 0
#define comp_soul 0
#define comp_maskedanim 0
#define comp_ouchface 0
#define comp_maxhealth 0
#define comp_translucency 0
#define comp_ledgeblock 0
#define comp_friendlyspawn 0
#define comp_voodooscroller 0
#define comp_reservedlineflag 0
#endif
