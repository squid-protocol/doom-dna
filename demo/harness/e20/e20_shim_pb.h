/* E20 donor-level shim for prboom-plus (our code; ONE header per donor, frozen before the controls run; no per-pair edits).
   Maps prboom-plus's environment onto chocolate-doom's: names, RNG stream macros, compatibility flags pinned to vanilla (Doom 1.9), struct accessors.
   Each non-blank line below is one counted shim line when the donor text uses its name. */
#ifndef E20_SHIM_PB_H
#define E20_SHIM_PB_H
#define dboolean boolean
#define P_Random(c) P_Random()
#define M_Random() M_Random()
#define pr_dummy 0
extern const int e20_comp_ones[64];
#define comp e20_comp_ones
#define demo_compatibility 1
#define compatibility_level 3
#define mbf_features 0
#define prboom_features 0
#define boom_features 0
#define default_comp comp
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
#define in_game 1
#define D_abs abs
#define PLAYERSLOTS MAXPLAYERS
#define FRACTOMAPUNIT FRACUNIT
#define mbf_compatibility 5
#define boom_compatibility_compatibility 2
#define doom_1666_compatibility 3
#define lxdoom_1_compatibility 4
#define prboom_2_compatibility 7
#define prboom_4_compatibility 9
#define comp_666 0
#define comp_blazing 0
#define comp_doorlight 0
#define comp_doorstuck 0
#define comp_dropoff 0
#define comp_falloff 0
#define comp_floors 0
#define comp_god 0
#define comp_infcheat 0
#define comp_lev_str 0
#define comp_maskedanim 0
#define comp_maxhealth 0
#define comp_model 0
#define comp_moveblock 0
#define comp_ouchface 0
#define comp_pain 0
#define comp_pursuit 0
#define comp_respawn 0
#define comp_respawnfix 0
#define comp_skull 0
#define comp_skymap 0
#define comp_skytransfers 0
#define comp_soul 0
#define comp_sound 0
#define comp_stairs 0
#define comp_staylift 0
#define comp_telefrag 0
#define comp_translucency 0
#define comp_vile 0
#define comp_zerotags 0
#define comp_zombie 0
#define MF_FRIEND 0
#define MF_BOUNCES 0
#define CF_NOTARGET 0
#endif
