/* r1eq.c -- FINDER. Round 1, Wizard turned up, n players: iterate the dealer's best reply under a stated
 * tie-breaking convention, by exact integer forward induction (r1core.h), and write the resulting profile
 * (dealer rule + every bid) to a file for the independent brute-force verifier r1verify.c.
 *
 * usage: r1eq n J=a,b,c,d W=a,b,c,d|auto low=even|first|last|cyc|to0|own out=FILE [quiet] [D=den] [init=k]
 *   J=   weights (out of 12) with which a Jester-holding dealer names suits 0..3 (fixed convention)
 *   W=   the same for a Wizard-holding dealer, or "auto": even mixing over his best suits (iterated)
 *   low= what a suited dealer does when another suit is strictly better than his own:
 *        even  = even mixing over his best other suits;   first/last = lowest/highest-numbered best other suit;
 *        cyc   = the next best suit after his own, cyclically;   to0 = suit 0 if it is among his best, else even;
 *        own   = never leave his own suit (then the final check may fail)
 */
#include "r1core.h"
static const char *RK = "23456789TJQKA";
static int parse4(const char *s, i64 *w){ return sscanf(s, "%lld,%lld,%lld,%lld", &w[0], &w[1], &w[2], &w[3]) == 4; }
int main(int argc, char **argv){
    if (argc < 2){ fprintf(stderr, "usage: r1eq n J=.. W=.. low=.. out=..\n"); return 1; }
    n = atoi(argv[1]); i64 J[4] = {3, 3, 3, 3}, W[4] = {3, 3, 3, 3}; int wauto = 0, quiet = 0, initk = 0;   /* init=k: START the iteration with suited ranks below index k naming the other suits evenly */ const char *low = "even", *out = NULL;
    for (int a = 2; a < argc; a++){
        if (!strncmp(argv[a], "J=", 2)){ if (!parse4(argv[a] + 2, J)) return 2; }
        else if (!strncmp(argv[a], "W=", 2)){ if (!strcmp(argv[a] + 2, "auto")) wauto = 1; else if (!parse4(argv[a] + 2, W)) return 2; }
        else if (!strncmp(argv[a], "low=", 4)) low = argv[a] + 4;
        else if (!strncmp(argv[a], "out=", 4)) out = argv[a] + 4;
        else if (!strncmp(argv[a], "D=", 2)) D = atoll(argv[a] + 2);
        else if (!strcmp(argv[a], "quiet")) quiet = 1;
        else if (!strncmp(argv[a], "init=", 5)) initk = atoi(argv[a] + 5);
    }
    if (J[0] + J[1] + J[2] + J[3] != D || (!wauto && W[0] + W[1] + W[2] + W[3] != D)){ fprintf(stderr, "weights must sum to D=%lld\n", D); return 2; }
    for (int c = 0; c < NC; c++) for (int t = 0; t < 4; t++)
        sig[c][t] = c < 52 ? (c % 13 < initk ? (t == c / 13 ? 0 : D / 3) : (t == c / 13 ? D : 0)) : c < 55 ? (wauto ? D / 4 : W[t]) : J[t];
    int conv = 0, it;
    for (it = 0; it < 60; it++){
        solve_all();
        i64 ns[NC][4]; memcpy(ns, sig, sizeof ns);
        for (int c = 0; c < NC; c++){
            i64 mx = VAL[c][0]; for (int t = 1; t < 4; t++) if (VAL[c][t] > mx) mx = VAL[c][t];
            if (c >= 55) continue;                                  /* Jester: fixed convention */
            if (c >= 52){ if (!wauto) continue; int k = 0; for (int t = 0; t < 4; t++) k += VAL[c][t] == mx;
                for (int t = 0; t < 4; t++) ns[c][t] = VAL[c][t] == mx ? D / k : 0; continue; }
            int s = c / 13; i64 om = -1; for (int t = 0; t < 4; t++) if (t != s && VAL[c][t] > om) om = VAL[c][t];
            if (VAL[c][s] >= om || !strcmp(low, "own")){ for (int t = 0; t < 4; t++) ns[c][t] = t == s ? D : 0; continue; }
            int A[4], k = 0; for (int t = 0; t < 4; t++) if (t != s && VAL[c][t] == om) A[k++] = t;
            for (int t = 0; t < 4; t++) ns[c][t] = 0;
            if (!strcmp(low, "first")) ns[c][A[0]] = D;
            else if (!strcmp(low, "last")) ns[c][A[k - 1]] = D;
            else if (!strcmp(low, "cyc")){ for (int d = 1; d < 4; d++){ int t = (s + d) % 4, ok = 0; for (int q = 0; q < k; q++) ok |= A[q] == t; if (ok){ ns[c][t] = D; break; } } }
            else if (!strcmp(low, "to0") && A[0] == 0) ns[c][0] = D;
            else for (int q = 0; q < k; q++) ns[c][A[q]] = D / k;
        }
        if (!memcmp(ns, sig, sizeof ns)){ conv = 1; break; }
        memcpy(sig, ns, sizeof ns);
    }
    if (!conv) solve_all();     /* no fixed point reached: evaluate the last rule honestly (the check below will then fail) */
    /* final check by the finder itself (the verifier repeats it by brute force) */
    i64 den = perm(58, n - 1); i64 maxgain = 0; int nbad = 0, own_ties = 0; i64 minmargin = -1;
    for (int c = 0; c < NC; c++){
        i64 mx = VAL[c][0]; for (int t = 1; t < 4; t++) if (VAL[c][t] > mx) mx = VAL[c][t];
        i64 smin = -1, omax = -1;
        for (int t = 0; t < 4; t++){ if (sig[c][t]){ if (mx - VAL[c][t] > maxgain) maxgain = mx - VAL[c][t]; if (VAL[c][t] < mx) nbad++; if (smin < 0 || VAL[c][t] < smin) smin = VAL[c][t]; }
                                     else if (VAL[c][t] > omax) omax = VAL[c][t]; }
        if (omax >= 0){ if (smin == omax) own_ties++; if (minmargin < 0 || smin - omax < minmargin) minmargin = smin - omax; }
    }
    i128 num[6]; seat_values(num); i128 sden = (i128)D * perm(59, n);
    printf("n=%d J=%lld,%lld,%lld,%lld W=%s low=%s  iterations=%d converged=%d\n", n, J[0], J[1], J[2], J[3], wauto ? "auto" : "fixed", low, it, conv);
    printf("  dealer rule is a best reply: %s (largest gain %.6f points, %d card-suit pairs); exact ties at 3/7 on path: %d\n", nbad ? "NO" : "YES", (double)maxgain / den, nbad, nties);
    printf("  smallest |posterior - 3/7| on path: %lld/%lld = %.6f (trump %d, seat %d, history %d, card %d)\n", mind_num, mind_den, (double)mind_num / mind_den, mind_loc[0], mind_loc[1] + 1, mind_loc[2], mind_loc[3]);
    printf("  smallest margin of a dealer type over a suit outside his support: %.6f points; types exactly indifferent to an outside suit: %d\n", (double)minmargin / den, own_ties);
    printf("  seat values, Wizard turned up:");
    for (int i = 0; i < n; i++){ printf(" %.6f", (double)num[i] / (double)sden); }
    printf("\n  exact:"); for (int i = 0; i < n; i++){ printf(" "); prfrac(stdout, num[i], sden); } printf("\n");
    if (!quiet){
        printf("  Wizard holder names (twelfths): %lld,%lld,%lld,%lld   value by suit:", sig[52][0], sig[52][1], sig[52][2], sig[52][3]);
        for (int t = 0; t < 4; t++) printf(" %.5f", (double)VAL[52][t] / den);
        printf("\n  Jester holder names (twelfths): %lld,%lld,%lld,%lld   value by suit:", sig[55][0], sig[55][1], sig[55][2], sig[55][3]);
        for (int t = 0; t < 4; t++) printf(" %.5f", (double)VAL[55][t] / den);
        printf("\n");
        for (int s = 0; s < 4; s++){
            printf("  suit %d holder: own suit with ranks {", s);
            for (int r = 0; r < 13; r++) if (sig[s * 13 + r][s] == D) putchar(RK[r]);
            printf("}; others:");
            for (int r = 0; r < 13; r++) if (sig[s * 13 + r][s] != D){ int c = s * 13 + r; printf(" %c->(%lld,%lld,%lld,%lld)", RK[r], sig[c][0], sig[c][1], sig[c][2], sig[c][3]); }
            printf("\n");
        }
        for (int t = 0; t < 4; t++){
            u64 s1 = bset[t][0][0][1]; int lo = -1, upper = 1, side = 0;
            for (int r = 0; r < 13; r++) if ((s1 >> (t * 13 + r)) & 1){ if (lo < 0) lo = r; } else if (lo >= 0) upper = 0;
            for (int c = 0; c < 52; c++) if (c / 13 != t && ((s1 >> c) & 1)) side++;
            printf("  suit %d named: seat 1 bids 1 on trump from %c%s; side cards bidding 1: %d; Wizard bids %d; Jester bids %d", t, lo < 0 ? '-' : RK[lo], upper ? "" : " (not an upper set)", side, (int)((s1 >> 52) & 1), (int)((s1 >> 55) & 1));
            if (n >= 3){ u64 a = bset[t][1][0][1], b = bset[t][1][1][1]; int la = -1, lb = -1;
                for (int r = 12; r >= 0; r--){ if ((a >> (t * 13 + r)) & 1) la = r; if ((b >> (t * 13 + r)) & 1) lb = r; }
                printf(" | seat 2 lowest trump bidding 1: after 0: %c, after 1: %c", la < 0 ? '-' : RK[la], lb < 0 ? '-' : RK[lb]); }
            printf("\n");
        }
    }
    if (out){ FILE *f = fopen(out, "w"); if (!f) return 3;
        fprintf(f, "%d %lld\n", n, D);
        for (int c = 0; c < NC; c++) fprintf(f, "%lld %lld %lld %lld\n", sig[c][0], sig[c][1], sig[c][2], sig[c][3]);
        for (int t = 0; t < 4; t++) for (int i = 0; i < n; i++) for (int h = 0; h < (1 << i); h++) fprintf(f, "%d %d %d %llx\n", t, i, h, bset[t][i][h][1]);
        fclose(f); }
    return 0;
}
