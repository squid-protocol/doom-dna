/* DOOM-E13 headless platform layer for doomgeneric-family engines. Our own code; no third-party source.
 * Platform layer only: the per-tic digest and the early abort live in p_tick.c (prep_dg_scr.py, as for the SDL engines). A fake clock makes timing deterministic (the demo is played with -timedemo, one tic per loop). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "doomgeneric.h"
#include "doomstat.h"
#include "d_player.h"
#include "p_mobj.h"
#include "m_random.h"
#include "p_local.h"

extern int prndindex, rndindex;
extern int leveltime;
static uint32_t fake_ms = 0;

void DG_Init(void) {}
void DG_DrawFrame(void) {}
void DG_SleepMs(uint32_t ms) { fake_ms += ms; }
uint32_t DG_GetTicksMs(void) { return fake_ms += 1; }
int DG_GetKey(int *pressed, unsigned char *key) { (void)pressed; (void)key; return 0; }
void DG_SetWindowTitle(const char *title) { (void)title; }

int main(int argc, char **argv)
{
    doomgeneric_Create(argc, argv);
    for (;;) doomgeneric_Tick();
    return 0;
}
