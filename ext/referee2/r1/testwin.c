/* testwin.c -- validates the three rule encodings of rules.h against the
 * repository's reference engine shared/wizard.h on random tricks, and can emit
 * tricks in the format read by shared/crosscheck.py.
 *
 *   ./testwin N            compare on N random tricks (n = 3..6, trump 0..3)
 *   ./testwin emit N       print N tricks "n trump cards... led winner" with
 *                          winner computed by MY winner_plain, in wizard.h ids
 *   ./testwin exhaustive   all ordered 3-card tricks, all 4 trumps
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../../shared/wizard.h"
#include "rules.h"

static u64 s[2] = {0x243F6A8885A308D3ULL, 0x13198A2E03707344ULL};
static inline u64 rnd(void)
{
    u64 a = s[0], b = s[1];
    s[0] = b; a ^= a << 23; s[1] = a ^ b ^ (a >> 17) ^ (b >> 26);
    return s[1] + b;
}
/* my id -> wizard.h id: the turned-up Wizard is wizard.h id 55 */
static int to_ref(int c) { return c < 55 ? c : c + 1; }

static int ref_winner(const int *cards, int n, int trump, int *led)
{
    wiz_trick t; wiz_trick_init(&t);
    for (int i = 0; i < n; i++) wiz_trick_play(&t, to_ref(cards[i]));
    if (led) *led = t.led;
    return wiz_trick_winner(&t, trump);
}

int main(int argc, char **argv)
{
    if (argc > 1 && !strcmp(argv[1], "exhaustive")) {
        long tot = 0, bad = 0;
        for (int t = 0; t < 4; t++) {
            build_sm(t);
            for (int a = 0; a < NC; a++) for (int b = 0; b < NC; b++) for (int c = 0; c < NC; c++) {
                if (a == b || a == c || b == c) continue;
                int cards[3] = {a, b, c};
                int w0 = ref_winner(cards, 3, t, 0);
                int w1 = winner_plain(cards, 3, t), w2 = winner_sm(cards, 3);
                int ok = (w0 == w1 && w0 == w2);
                for (int i = 0; i < 3; i++) if (wins_by_sets(cards, 3, t, i) != (w0 == i)) ok = 0;
                tot++; if (!ok) bad++;
            }
        }
        printf("exhaustive n=3: tricks %ld mismatches %ld\n", tot, bad);
        return bad != 0;
    }
    int emit = argc > 1 && !strcmp(argv[1], "emit");
    long N = atol(argv[emit ? 2 : 1]);
    long bad = 0, nspec = 0, alljes = 0;
    int cur_t = -1;
    for (long it = 0; it < N; it++) {
        int n = 3 + (int)(rnd() % 4), t = (int)(it * 4 / N);
        if (t != cur_t && !emit) { build_sm(t); cur_t = t; }
        int d[NC], cards[6];
        for (int i = 0; i < NC; i++) d[i] = i;
        /* bias toward Wizards and Jesters: with prob 1/2 put the 7 specials first */
        int bias = (int)(rnd() % 3);
        if (bias) { for (int i = 0; i < 7; i++) { int tmp = d[i]; d[i] = d[52 + i]; d[52 + i] = tmp; } }
        int pool = bias == 2 ? 9 : (bias == 1 ? 20 : NC);
        for (int i = 0; i < n; i++) {
            int j = i + (int)(rnd() % (pool - i));
            int tmp = d[i]; d[i] = d[j]; d[j] = tmp; cards[i] = d[i];
        }
        int alj = 1, sp = 0;
        for (int i = 0; i < n; i++) { if (!is_jes(cards[i])) alj = 0; if (cards[i] >= 52) sp = 1; }
        alljes += alj; nspec += sp;
        int w1 = winner_plain(cards, n, t);
        if (emit) {
            int led;
            ref_winner(cards, n, t, &led);
            printf("%d %d", n, t);
            for (int i = 0; i < n; i++) printf(" %d", to_ref(cards[i]));
            printf(" %d %d\n", led, w1);
            continue;
        }
        int w0 = ref_winner(cards, n, t, 0), w2 = winner_sm(cards, n);
        int ok = (w0 == w1 && w0 == w2);
        for (int i = 0; i < n; i++) {
            int h = wins_by_sets(cards, n, t, i);
            if (h != (w0 == i)) ok = 0;
        }
        if (!ok) {
            bad++;
            if (bad < 10) {
                printf("MISMATCH n=%d t=%d cards:", n, t);
                for (int i = 0; i < n; i++) printf(" %d", cards[i]);
                printf(" ref=%d plain=%d sm=%d\n", w0, w1, w2);
            }
        }
    }
    if (!emit)
        printf("random tricks %ld (with a Wizard or Jester: %ld, all Jesters: %ld): mismatches of plain / state machine / allowed sets vs shared/wizard.h: %ld\n",
               N, nspec, alljes, bad);
    return bad != 0;
}
