/* E20 runtime (our code): E20_SWAP="name=alt,name=alt" selects the alternate body of a switched host function (alt 0 = the host's own); every dispatch and every execution of an
   alternate body is counted; E20_COUNTERS=<file> receives "name calls exec" at exit (a swap whose exec counter is zero on a reaching demo is VOID, never PASS). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* Tier-2 shadow store (Amendment 1 v2): zero-initialised per-object records keyed by (alternate id, object address); cleared by e20_sh_free_range (hooked into Z_Free) and e20_sh_clear_all
   (hooked into Z_FreeTags when its range covers PU_LEVEL, i.e. at level load). Host callees never reach it. Per-alternate counters: gets, created, nonzero at free, freed. */
#include <stdint.h>
#define SH_B 8192
#define SH_ALTS 16384
typedef struct sh_ent { struct sh_ent *next; int alt; void *obj; unsigned long sz; unsigned char rec[1]; } sh_ent;
static sh_ent *sh_tab[SH_B]; static unsigned long sh_live;
static unsigned long sh_gets[SH_ALTS], sh_created[SH_ALTS], sh_nzfree[SH_ALTS], sh_freed[SH_ALTS];
static unsigned sh_h(void *p) { return (unsigned)((((uintptr_t)p) >> 3) * 2654435761u) % SH_B; }
void *e20_sh_get(int alt, void *obj, unsigned long sz)
{
    sh_ent *e; unsigned h = sh_h(obj);
    if (alt >= 0 && alt < SH_ALTS) sh_gets[alt]++;
    for (e = sh_tab[h]; e; e = e->next) if (e->obj == obj && e->alt == alt) return e->rec;
    e = (sh_ent *)calloc(1, sizeof(sh_ent) + sz); e->alt = alt; e->obj = obj; e->sz = sz; e->next = sh_tab[h]; sh_tab[h] = e; sh_live++;
    if (alt >= 0 && alt < SH_ALTS) sh_created[alt]++;
    return e->rec;
}
static void sh_drop(sh_ent *e)
{
    unsigned long i; int nz = 0; for (i = 0; i < e->sz; i++) if (e->rec[i]) { nz = 1; break; }
    if (e->alt >= 0 && e->alt < SH_ALTS) { sh_freed[e->alt]++; sh_nzfree[e->alt] += nz; }
    free(e); sh_live--;
}
void e20_sh_free_range(void *p, unsigned long n)
{
    unsigned b; sh_ent **pp, *e;
    if (!sh_live) return;
    for (b = 0; b < SH_B; b++) for (pp = &sh_tab[b]; (e = *pp); ) {
        if ((uintptr_t)e->obj >= (uintptr_t)p && (uintptr_t)e->obj < (uintptr_t)p + n) { *pp = e->next; sh_drop(e); } else pp = &e->next;
    }
}
void e20_sh_clear_all(void)
{
    unsigned b; sh_ent *e, *nx;
    if (!sh_live) return;
    for (b = 0; b < SH_B; b++) { for (e = sh_tab[b]; e; e = nx) { nx = e->next; sh_drop(e); } sh_tab[b] = NULL; }
}
int e20_sel[512]; unsigned e20_calls[512]; unsigned e20_exec[512];
extern const char *e20_names[]; extern const int e20_nfun;
const int e20_comp_ones[64] = { 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1 };
static void e20_dump(void)
{
    const char *f = getenv("E20_COUNTERS"); FILE *o; int i;
    if (!f || !(o = fopen(f, "w"))) return;
    for (i = 0; i < e20_nfun; i++) fprintf(o, "%s %u %u\n", e20_names[i], e20_calls[i], e20_exec[i]);
    for (i = 0; i < SH_ALTS; i++) if (sh_gets[i]) fprintf(o, "#shadow %d %lu %lu %lu %lu\n", i, sh_gets[i], sh_created[i], sh_freed[i], sh_nzfree[i]);
    fclose(o);
}
__attribute__((constructor)) static void e20_init(void)
{
    const char *s = getenv("E20_SWAP"); char *buf, *tok, *save = NULL; int i;
    if (getenv("E20_COUNTERS")) atexit(e20_dump);
    if (!s) return;
    buf = strdup(s);
    for (tok = strtok_r(buf, ",", &save); tok; tok = strtok_r(NULL, ",", &save)) {
        char *eq = strchr(tok, '='); if (!eq) continue; *eq = 0;
        for (i = 0; i < e20_nfun; i++) if (!strcmp(e20_names[i], tok)) e20_sel[i] = atoi(eq + 1);
    }
    free(buf);
}
