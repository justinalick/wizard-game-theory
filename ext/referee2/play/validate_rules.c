/* validate_rules.c -- compare referee2's rules.h with the reference shared/wizard.h.
 * Compile once per deck: gcc -O2 -DWIZ_NS=.. -DWIZ_NR=.. -DWIZ_NW=.. -DWIZ_NJ=.. -I../../../shared
 * Modes:
 *   exhaustive      every ordered trick of 1..3 distinct cards x every trump (winner, led suit), and
 *                   every hand of 1 or 2 cards x every prefix of 0..2 played cards (legal moves)
 *   random N        N random tricks of 3..6 cards and N random legality queries with hands of 1..6 cards
 *   stdin           lines "n trump c1..cn led winner" as written by shared/test_engine tricks
 *   dump            text test vectors for the Python engine (small decks only)
 */
#include <stdio.h>
#include <string.h>
#include "wizard.h"
#include "rules.h"

static uint64_t s[2] = {0x243F6A8885A308D3ULL, 0x13198A2E03707344ULL};
static uint64_t rnd(void){ uint64_t a=s[0],b=s[1]; s[0]=b; a^=a<<23; s[1]=a^b^(a>>17)^(b>>26); return s[1]+b; }

static long ntr = 0, nleg = 0, bad = 0;

static void check_trick(const int *pl, int n, int trump)
{
    wiz_trick t; wiz_trick_init(&t);
    for (int i = 0; i < n; i++) wiz_trick_play(&t, pl[i]);
    int wref = wiz_trick_winner(&t, trump);
    int wmine = trick_winner(pl, n, trump);
    int lref = t.led >= 0 ? t.led : -1;
    int lmine = led_suit(pl, n);
    ntr++;
    if (wref != wmine || lref != lmine) {
        bad++;
        if (bad < 20) { printf("TRICK MISMATCH trump %d cards", trump); for (int i = 0; i < n; i++) printf(" %d", pl[i]); printf(" ref w %d led %d mine w %d led %d\n", wref, lref, wmine, lmine); }
    }
}
static void check_legal(const int *h, int m, const int *pl, int n)
{
    wiz_trick t; wiz_trick_init(&t);
    for (int i = 0; i < n; i++) wiz_trick_play(&t, pl[i]);
    wiz_set hand = 0; for (int i = 0; i < m; i++) hand |= ((wiz_set)1) << h[i];
    wiz_set L = wiz_legal(hand, t.led);
    for (int i = 0; i < m; i++) {
        int ref = (int)((L >> h[i]) & 1), mine = is_legal(h, m, h[i], pl, n);
        nleg++;
        if (ref != mine) { bad++; if (bad < 20) printf("LEGAL MISMATCH card %d ref %d mine %d\n", h[i], ref, mine); }
    }
}
static void cname(int c, char *o)
{
    if (c < DK.nsuited) sprintf(o, "%c%d", 'a' + c / DK.nr, c % DK.nr + 1);
    else if (c_iswiz(c)) sprintf(o, "W%d", c - DK.nsuited + 1);
    else sprintf(o, "J%d", c - DK.nsuited - DK.nw + 1);
}

int main(int argc, char **argv)
{
    deck_init(WIZ_NS, WIZ_NR, WIZ_NW, WIZ_NJ);
    int N = WIZ_NC;
    const char *mode = argc > 1 ? argv[1] : "exhaustive";
    if (!strcmp(mode, "exhaustive") || !strcmp(mode, "dump")) {
        int dump = !strcmp(mode, "dump");
        int pl[3];
        for (int n = 1; n <= 3; n++)
            for (pl[0] = 0; pl[0] < N; pl[0]++)
                for (pl[1] = 0; pl[1] < (n > 1 ? N : 1); pl[1]++)
                    for (pl[2] = 0; pl[2] < (n > 2 ? N : 1); pl[2]++) {
                        if (n > 1 && pl[1] == pl[0]) continue;
                        if (n > 2 && (pl[2] == pl[0] || pl[2] == pl[1])) continue;
                        for (int trump = -1; trump < WIZ_NS; trump++) {
                            check_trick(pl, n, trump);
                            if (dump && n == 3) {
                                wiz_trick t; wiz_trick_init(&t); for (int i = 0; i < n; i++) wiz_trick_play(&t, pl[i]);
                                char a[8], b[8], c[8]; cname(pl[0], a); cname(pl[1], b); cname(pl[2], c);
                                printf("W %s %s %s %s %d\n", trump < 0 ? "none" : (char[]){(char)('a' + trump), 0}, a, b, c, wiz_trick_winner(&t, trump));
                            }
                        }
                    }
        /* legality: prefixes of 0..2 cards, hands of 1..2 cards disjoint from the prefix */
        for (int n = 0; n <= 2; n++)
            for (pl[0] = 0; pl[0] < (n > 0 ? N : 1); pl[0]++)
                for (pl[1] = 0; pl[1] < (n > 1 ? N : 1); pl[1]++) {
                    if (n > 1 && pl[1] == pl[0]) continue;
                    for (int a = 0; a < N; a++)
                        for (int b = a; b < N; b++) {      /* b == a: one-card hand */
                            int h[2] = {a, b}; int m = (a == b) ? 1 : 2, ok = 1;
                            for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) if (pl[i] == h[j]) ok = 0;
                            if (!ok) continue;
                            check_legal(h, m, pl, n);
                            if (dump && m == 2) {
                                char x[8], y[8], p0[8] = "-", p1[8] = "-";
                                cname(a, x); cname(b, y); if (n > 0) cname(pl[0], p0); if (n > 1) cname(pl[1], p1);
                                printf("L %s %s %s %s %d %d\n", x, y, p0, p1, is_legal(h, 2, a, pl, n), is_legal(h, 2, b, pl, n));
                            }
                        }
                }
        if (!dump) printf("deck %d %d %d %d exhaustive: tricks checked %ld, legality checks %ld, mismatches %ld\n", WIZ_NS, WIZ_NR, WIZ_NW, WIZ_NJ, ntr, nleg, bad);
    } else if (!strcmp(mode, "random")) {
        long cnt = atol(argv[2]);
        for (long it = 0; it < cnt; it++) {
            int d[WIZ_NC]; for (int i = 0; i < N; i++) d[i] = i;
            for (int i = N - 1; i > 0; i--) { int j = (int)(rnd() % (uint64_t)(i + 1)); int t = d[i]; d[i] = d[j]; d[j] = t; }
            int n = 3 + (int)(rnd() % 4); if (n > N) n = N;
            int trump = (int)(rnd() % (WIZ_NS + 1)) - 1;
            /* bias towards specials: move a special card to the front in a quarter of the positions */
            for (int i = 0; i < n; i++) if (rnd() % 4 == 0) {
                int want = WIZ_NSUITED + (int)(rnd() % (WIZ_NW + WIZ_NJ));
                for (int j = i; j < N; j++) if (d[j] == want) { int t = d[i]; d[i] = d[j]; d[j] = t; break; }
            }
            check_trick(d, n, trump);
            int np = (int)(rnd() % 4); if (np > n) np = n;          /* prefix length */
            int m = 1 + (int)(rnd() % 6); if (np + m > N) m = N - np;
            check_legal(d + np, m, d, np);
        }
        printf("deck %d %d %d %d random: tricks checked %ld, legality checks %ld, mismatches %ld\n", WIZ_NS, WIZ_NR, WIZ_NW, WIZ_NJ, ntr, nleg, bad);
    } else if (!strcmp(mode, "stdin")) {
        char line[512];
        while (fgets(line, sizeof line, stdin)) {
            int v[16], k = 0; char *p = line; int used;
            while (k < 16 && sscanf(p, "%d%n", &v[k], &used) == 1) { p += used; k++; }
            if (k < 5) continue;
            int n = v[0], trump = v[1]; int *pl = v + 2; int led = v[2 + n], w = v[3 + n];
            int wm = trick_winner(pl, n, trump), lm = led_suit(pl, n);
            ntr++;
            if (wm != w || lm != (led >= 0 ? led : -1)) { bad++; if (bad < 20) printf("MISMATCH %s", line); }
        }
        printf("deck %d %d %d %d stdin: tricks checked %ld, mismatches %ld\n", WIZ_NS, WIZ_NR, WIZ_NW, WIZ_NJ, ntr, bad);
    }
    return bad != 0;
}
