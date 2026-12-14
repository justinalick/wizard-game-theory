/* brute.c -- GROUND TRUTH for round 1 of Wizard by enumeration of every ordered deal.
 * Independent of wizcount.c / r1lib.py: trick resolution and scoring come from ../shared/wizard.h,
 * the forward induction is done by direct counting, and NO symmetry reduction is used
 * (every one of the 60 turned-up cards, and for a turned-up Wizard every one of the 4 named suits).
 *
 * usage: brute n D a2 a3 ... aA [U t [deckmask_hex]]   (U = -1: all turned-up cards)      dealer rule: with a suited card of rank r he names his own suit
 *        with probability a_r/D and each other suit with (D-a_r)/(3D); Wizard/Jester: 1/4 each.
 *        optional "U t": run only that configuration (turned-up card id U, named suit t; t ignored unless U is a Wizard).
 * Weights: in a Wizard configuration a deal has weight 12*D*sigma(t | dealer card) for seats 1..n-1
 *          (the dealer's own tables are unweighted); other configurations have weight 1 in the tables.
 *          In the aggregate statistics every deal has weight 12*D*P(named suit | deal) (12*D if no choice).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../shared/wizard.h"
typedef long long ll;
static int n, U, trump, D, a[13];
static int c[6];
static ll wt[60], unitw;                 /* wt: dealer-card weight in Wizard configurations (else 1) */
static ll cnt[6][32][60], win[6][32][60], pc[6][60], pw[6][60];
static unsigned char bid[6][32][60], nibid[6][60];
static int mode, pseat;                  /* mode 0 = forward pass for seat pseat, 1 = prior pass, 2 = stats EQ, 3 = stats NI */
/* aggregate statistics [policy] */
static ll s_score[2][6], s_bid1[2][6], s_hit[2][6], s_win[2][6], s_sum[2][7], s_allhit[2], s_total[2];
static ll j_cnt[2][64], j_win[2][64][6];

static inline void leaf(void){
    wiz_trick t; wiz_trick_init(&t);
    for (int i = 0; i < n; i++) wiz_trick_play(&t, c[i]);
    int w = wiz_trick_winner(&t, trump);
    if (mode == 0){
        int i = pseat; ll x = (i == n-1) ? 1 : wt[c[n-1]];
        if (!x) return;
        int h = 0; for (int j = 0; j < i; j++) h |= bid[j][h][c[j]] << j;
        cnt[i][h][c[i]] += x; if (w == i) win[i][h][c[i]] += x;
    } else if (mode == 1){
        for (int i = 0; i < n; i++){ ll x = (i == n-1) ? 1 : wt[c[n-1]]; pc[i][c[i]] += x; if (w == i) pw[i][c[i]] += x; }
    } else {
        int pol = mode - 2; ll x = unitw ? unitw : wt[c[n-1]];
        if (!x) return;
        int h = 0; for (int j = 0; j < n; j++){ int b = pol ? nibid[j][c[j]] : bid[j][h][c[j]]; h |= b << j; }
        int nb = __builtin_popcount(h);
        s_total[pol] += x; s_sum[pol][nb] += x; j_cnt[pol][h] += x; j_win[pol][h][w] += x;
        for (int j = 0; j < n; j++){ int b = (h >> j) & 1, tr = (w == j);
            s_score[pol][j] += x * wiz_score(b, tr); s_bid1[pol][j] += x * b; s_hit[pol][j] += x * (b == tr); s_win[pol][j] += x * tr; }
        if (nb == 1 && ((h >> w) & 1)) s_allhit[pol] += x;
    }
}
static void rec(int k, wiz_set used){
    if (k == n){ leaf(); return; }
    for (int d = 0; d < WIZ_NC; d++) if (!((used >> d) & 1)){ c[k] = d; rec(k+1, used | ((wiz_set)1 << d)); }
}
int main(int argc, char **argv){
    if (argc < 16){ fprintf(stderr, "usage: brute n D a2..aA [U t]\n"); return 1; }
    n = atoi(argv[1]); D = atoi(argv[2]); for (int r = 0; r < 13; r++) a[r] = atoi(argv[3+r]);
    int onlyU = argc > 16 ? atoi(argv[16]) : -1, onlyT = argc > 17 ? atoi(argv[17]) : 0;
    /* optional reduced deck (hex mask of the card ids in play): used to brute-force n = 5, 6 on a small deck */
    wiz_set deck = argc > 18 ? (wiz_set)strtoull(argv[18], 0, 16) : ~(wiz_set)0;
    printf("N %d D %d\n", n, D);
    for (U = 0; U < WIZ_NC; U++){
        if (!((deck >> U) & 1)) continue;
        int isw = wiz_is_wizard(U);
        for (int ti = 0; ti < (isw ? 4 : 1); ti++){
            if (onlyU >= 0 && (U != onlyU || (isw && ti != onlyT))) continue;
            trump = isw ? ti : (wiz_is_jester(U) ? WIZ_NOTRUMP : wiz_suit(U));
            for (int d = 0; d < WIZ_NC; d++){
                if (!isw) wt[d] = 1;
                else if (d >= WIZ_NSUITED) wt[d] = 3LL * D;
                else wt[d] = wiz_suit(d) == trump ? 12LL * a[wiz_rank(d)] : 4LL * (D - a[wiz_rank(d)]);
            }
            unitw = isw ? 0 : 12LL * D;
            wiz_set used = ((wiz_set)1 << U) | ~deck;
            memset(cnt, 0, sizeof cnt); memset(win, 0, sizeof win); memset(bid, 0, sizeof bid);
            for (pseat = 0; pseat < n; pseat++){
                mode = 0; rec(0, used);
                for (int h = 0; h < (1 << pseat); h++) for (int d = 0; d < WIZ_NC; d++)
                    bid[pseat][h][d] = 7 * win[pseat][h][d] > 3 * cnt[pseat][h][d];
            }
            memset(pc, 0, sizeof pc); memset(pw, 0, sizeof pw);
            mode = 1; rec(0, used);
            for (int i = 0; i < n; i++) for (int d = 0; d < WIZ_NC; d++) nibid[i][d] = 7 * pw[i][d] > 3 * pc[i][d];
            mode = 2; rec(0, used);
            mode = 3; rec(0, used);
            printf("CFG %d %d\n", U, trump);
            for (int i = 0; i < n; i++) for (int h = 0; h < (1 << i); h++) for (int d = 0; d < WIZ_NC; d++)
                if (cnt[i][h][d]) printf("T %d %d %d %lld %lld\n", i, h, d, cnt[i][h][d], win[i][h][d]);
            for (int i = 0; i < n; i++) for (int d = 0; d < WIZ_NC; d++)
                if (pc[i][d]) printf("P %d %d %lld %lld\n", i, d, pc[i][d], pw[i][d]);
            fflush(stdout);
        }
    }
    for (int pol = 0; pol < 2; pol++){
        printf("TOTAL %d %lld\n", pol, s_total[pol]);
        for (int j = 0; j < n; j++) printf("STATS %d %d %lld %lld %lld %lld\n", pol, j, s_score[pol][j], s_bid1[pol][j], s_hit[pol][j], s_win[pol][j]);
        for (int k = 0; k <= n; k++) printf("SUM %d %d %lld\n", pol, k, s_sum[pol][k]);
        printf("ALLHIT %d %lld\n", pol, s_allhit[pol]);
        for (int h = 0; h < (1 << n); h++){ printf("JOINT %d %d %lld", pol, h, j_cnt[pol][h]); for (int j = 0; j < n; j++) printf(" %lld", j_win[pol][h][j]); printf("\n"); }
    }
    return 0;
}
