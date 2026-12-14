/* mc.c -- Monte Carlo check of an exact round-1 policy with the shared rules engine (../shared/wizard.h).
 * usage: mc policyfile Nsims seed [dealer]
 * policy file:  n D a2..aA   then for case k = 0..14 (0..12: suited turn-up of rank k; 13: Jester; 14: Wizard),
 *               seat i, history h (bit j = bid of seat j+1):  "k i h mask1 maskdef" with 28-bit class masks
 *               class 0 = Wizard, 1 = Jester, 2+r = trump (or no-trump) card of rank r, 15+r = off-suit rank r.
 * The simulation deals real cards, applies the dealer's trump rule, the bidding policy, plays the trick with
 * wiz_trick_play / wiz_trick_winner and scores with wiz_score.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "../shared/wizard.h"
static uint64_t s[2];
static inline uint64_t rnd(void){ uint64_t a=s[0],b=s[1]; s[0]=b; a^=a<<23; s[1]=a^b^(a>>17)^(b>>26); return s[1]+b; }
static unsigned pol1[15][6][32], pold[15][6][32];
int main(int argc, char **argv){
    FILE *f = fopen(argv[1], "r"); long N = atol(argv[2]); uint64_t seed = argc > 3 ? strtoull(argv[3], 0, 10) : 1;
    s[0] = 0x9E3779B97F4A7C15ULL ^ (seed * 0xBF58476D1CE4E5B9ULL); s[1] = 0xD1B54A32D192ED03ULL + seed;
    for (int i = 0; i < 20; i++) rnd();
    int n, D, a[13];
    if (fscanf(f, "%d %d", &n, &D) != 2) return 1;
    for (int r = 0; r < 13; r++) if (fscanf(f, "%d", &a[r]) != 1) return 1;
    int k, i, h; unsigned m1, md;
    while (fscanf(f, "%d %d %d %u %u", &k, &i, &h, &m1, &md) == 5){ pol1[k][i][h] = m1; pold[k][i][h] = md; }
    fclose(f);
    if (argc > 4 && !strcmp(argv[4], "dealer")){
        /* dealer-value mode: a Wizard is turned up, the dealer holds a suited card of rank r and names his own suit
         * (choice 0) or a random other suit (choice 1); everybody else follows the policy for the Wizard case and the
         * dealer bids according to his (on- or off-path) policy entry.  Output: mean dealer score and its s.e. */
        for (int r = 0; r < 13; r++) for (int ch = 0; ch < 2; ch++){
            double s1 = 0, s2 = 0; long und = 0;
            for (long it = 0; it < N; it++){
                int up = WIZ_NSUITED + (int)(rnd() % WIZ_NW), su = (int)(rnd() % 4), dc = su * WIZ_NR + r;
                int trump = ch == 0 ? su : (su + 1 + (int)(rnd() % 3)) % 4;
                int d[WIZ_NC], m = 0; for (int j = 0; j < WIZ_NC; j++) if (j != up && j != dc) d[m++] = j;
                for (int j = 0; j < n - 1; j++){ int q = j + rnd() % (m - j); int t = d[j]; d[j] = d[q]; d[q] = t; }
                d[n-1] = dc;
                wiz_trick t; wiz_trick_init(&t); int hh = 0;
                for (int j = 0; j < n; j++){
                    int c = d[j];
                    int cl = wiz_is_wizard(c) ? 0 : wiz_is_jester(c) ? 1 : wiz_suit(c) == trump ? 2 + wiz_rank(c) : 15 + wiz_rank(c);
                    if (!((pold[14][j][hh] >> cl) & 1)) und++;
                    hh |= ((pol1[14][j][hh] >> cl) & 1) << j;
                    wiz_trick_play(&t, c);
                }
                int w = wiz_trick_winner(&t, trump), x = wiz_score((hh >> (n-1)) & 1, w == n-1);
                s1 += x; s2 += (double)x * x;
            }
            double mu = s1 / N; printf("DEALER %d %d %.6f %.6f %ld\n", r, ch, mu, sqrt((s2 / N - mu * mu) / N), und);
        }
        return 0;
    }
    double sc[6] = {0}, sc2[6] = {0}; long b1[6] = {0}, hit[6] = {0}, wn[6] = {0}, dist[7] = {0}, allhit = 0, undef = 0;
    static long cc[6][41], cw[6][41];
    for (long it = 0; it < N; it++){
        int d[WIZ_NC]; for (int j = 0; j < WIZ_NC; j++) d[j] = j;
        for (int j = 0; j <= n; j++){ int q = j + rnd() % (WIZ_NC - j); int t = d[j]; d[j] = d[q]; d[q] = t; }
        int up = d[n], trump, cs;
        if (wiz_is_jester(up)){ trump = WIZ_NOTRUMP; cs = 13; }
        else if (wiz_is_wizard(up)){
            int dc = d[n-1]; cs = 14;
            if (dc >= WIZ_NSUITED) trump = (int)(rnd() % 4);
            else if ((int)(rnd() % D) < a[wiz_rank(dc)]) trump = wiz_suit(dc);
            else trump = (wiz_suit(dc) + 1 + (int)(rnd() % 3)) % 4;
        } else { trump = wiz_suit(up); cs = wiz_rank(up); }
        wiz_trick t; wiz_trick_init(&t); int hh = 0;
        int cls[6];
        for (int j = 0; j < n; j++){
            int c = d[j];
            cls[j] = wiz_is_wizard(c) ? 0 : wiz_is_jester(c) ? 1 : (trump == WIZ_NOTRUMP || wiz_suit(c) == trump) ? 2 + wiz_rank(c) : 15 + wiz_rank(c);
            if (!((pold[cs][j][hh] >> cls[j]) & 1)) undef++;
            hh |= ((pol1[cs][j][hh] >> cls[j]) & 1) << j;
            wiz_trick_play(&t, c);
        }
        int w = wiz_trick_winner(&t, trump), nb = __builtin_popcount(hh);
        dist[nb]++;
        for (int j = 0; j < n; j++){
            int b = (hh >> j) & 1, tr = (w == j), x = wiz_score(b, tr);
            sc[j] += x; sc2[j] += (double)x * x; b1[j] += b; hit[j] += (b == tr); wn[j] += tr;
            int cat = (trump == WIZ_NOTRUMP && cls[j] >= 2) ? cls[j] + 26 : cls[j];
            cc[j][cat]++; cw[j][cat] += tr;
        }
        if (nb == 1 && ((hh >> w) & 1)) allhit++;
    }
    printf("N %ld n %d undefined_policy_lookups %ld\n", N, n, undef);
    for (int j = 0; j < n; j++){
        double m = sc[j] / N, v = sc2[j] / N - m * m;
        printf("EV %d %.6f %.6f\n", j, m, sqrt(v / N));
        printf("BID1 %d %.8f\nHIT %d %.8f\nWIN %d %.8f\n", j, (double)b1[j] / N, j, (double)hit[j] / N, j, (double)wn[j] / N);
    }
    for (int q = 0; q <= n; q++) printf("SUM %d %.8f\n", q, (double)dist[q] / N);
    printf("ALLHIT %.8f\n", (double)allhit / N);
    for (int j = 0; j < n; j++) for (int cat = 0; cat < 41; cat++) printf("CAT %d %d %ld %ld\n", j, cat, cc[j][cat], cw[j][cat]);
    return 0;
}
