/* E20 runtime (our code): E20_SWAP="name=alt,name=alt" selects the alternate body of a switched host function (alt 0 = the host's own); every dispatch and every execution of an
   alternate body is counted; E20_COUNTERS=<file> receives "name calls exec" at exit (a swap whose exec counter is zero on a reaching demo is VOID, never PASS). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int e20_sel[512]; unsigned e20_calls[512]; unsigned e20_exec[512];
extern const char *e20_names[]; extern const int e20_nfun;
const int e20_comp_ones[64] = { 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1 };
static void e20_dump(void)
{
    const char *f = getenv("E20_COUNTERS"); FILE *o; int i;
    if (!f || !(o = fopen(f, "w"))) return;
    for (i = 0; i < e20_nfun; i++) fprintf(o, "%s %u %u\n", e20_names[i], e20_calls[i], e20_exec[i]);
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
