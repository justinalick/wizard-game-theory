/* r1grid.c -- task 2: n = 3, Wizard turned up. Systematic map of the equilibria in the family
 *     F = { every suited dealer names his own suit;  a Jester holder names suit t with probability j_t/D;
 *           a Wizard holder names suit t with probability w_t/D }.
 * Key fact (proved in REPORT.md): given that suit t is named, the bids of seats 1 and 2 depend on the dealer rule
 * only through the pair (w_t, j_t).  So one "cell" computation per pair (w, j) in {0..D}^2 gives everything, and a
 * profile (j_0..j_3; w_0..w_3) is an equilibrium iff
 *     (W) every suit in the Wizard holder's support has the highest Wizard-holder value among the four cells, and
 *     (S) every suited dealer weakly prefers his own suit (value in his own cell) to every other suit's cell.
 * A Jester-holding dealer scores exactly 20 whatever he names.  All comparisons are exact integer comparisons.
 *
 * usage: r1grid D [list|nolist] [FILE]   D = 12 or 24 (grid denominator). "list" prints the subset pairs that are
 *        equilibria (one per class of suit renamings); FILE receives every grid equilibrium with its exact seat values.
 */
#include "r1core.h"
typedef struct { u64 s0, s10, s11; i64 VW, VJ, Vown[13], Voth[13], S[2][3], Sd; int ties, id; } Cell;
static Cell cell[25][25]; static int DD;
static u64 sigs[700][3]; static int nsig = 0; static int repw[700], repj[700];
static void compute_cell(int w, int j){
    Cell *C = &cell[w][j];
    for (int c = 0; c < NC; c++) for (int t = 0; t < 4; t++) sig[c][t] = 0;
    for (int c = 0; c < 13; c++) sig[c][0] = DD;
    for (int c = 52; c < 55; c++) sig[c][0] = w;
    for (int c = 55; c < 59; c++) sig[c][0] = j;
    nties = 0; mind_num = -1; mindoff_num = -1; forward(0);
    C->s0 = bset[0][0][0][1]; C->s10 = bset[0][1][0][1]; C->s11 = bset[0][1][1][1]; C->ties = nties;
    C->VW = VAL[52][0]; C->VJ = VAL[55][0]; C->Sd = 0;
    if (VAL[53][0] != C->VW || VAL[54][0] != C->VW || VAL[56][0] != C->VJ){ fprintf(stderr, "symmetry error\n"); exit(5); }
    for (int r = 0; r < 13; r++){ C->Vown[r] = VAL[r][0]; C->Voth[r] = VAL[13 + r][0]; C->Sd += VAL[r][0];
        if (VAL[26 + r][0] != C->Voth[r] || VAL[39 + r][0] != C->Voth[r]){ fprintf(stderr, "symmetry error\n"); exit(5); } }
    for (int ty = 0; ty < 3; ty++){
        i64 wt[NC]; for (int c = 0; c < NC; c++) wt[c] = ty == 0 ? (c < 13) : ty == 1 ? (c >= 52 && c < 55) : (c >= 55);
        for (int i = 0; i < 2; i++){ i64 s = 0;
            for (int h = 0; h < (1 << i); h++){ i64 cnt[NC], win[NC]; tables_seat(0, i, h, wt, cnt, win);
                for (int c = 0; c < NC; c++) s += ((bset[0][i][h][1] >> c) & 1) ? 40 * win[c] - 10 * cnt[c] : 20 * cnt[c] - 30 * win[c]; }
            C->S[i][ty] = s; }
    }
    int k; for (k = 0; k < nsig; k++) if (sigs[k][0] == C->s0 && sigs[k][1] == C->s10 && sigs[k][2] == C->s11) break;
    if (k == nsig){ sigs[k][0] = C->s0; sigs[k][1] = C->s10; sigs[k][2] = C->s11; repw[k] = w; repj[k] = j; nsig++; }
    C->id = k;
}
static int lowtr(u64 m){ for (int r = 0; r < 13; r++) if ((m >> r) & 1) return r; return -1; }
static const char *RK = "23456789TJQKA";
static int perms[24][4];
static int cmp3(const void *a, const void *b){ const i64 *x = a, *y = b; for (int k = 0; k < 3; k++){ if (x[k] < y[k]) return -1; if (x[k] > y[k]) return 1; } return 0; }
int main(int argc, char **argv){
    n = 3; DD = argc > 1 ? atoi(argv[1]) : 12; D = DD; int list = argc > 2 && !strcmp(argv[2], "list");
    FILE *eqf = argc > 3 ? fopen(argv[3], "w") : NULL;   /* optional: every grid equilibrium, one per line */
    if (DD > 24){ fprintf(stderr, "D <= 24\n"); return 1; }
    { int k = 0; for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) for (int c = 0; c < 4; c++) for (int d = 0; d < 4; d++) if (a != b && a != c && a != d && b != c && b != d && c != d){ perms[k][0] = a; perms[k][1] = b; perms[k][2] = c; perms[k][3] = d; k++; } }
    for (int w = 0; w <= DD; w++) for (int j = 0; j <= DD; j++) compute_cell(w, j);
    i64 den = 58 * 57; i128 sden = (i128)DD * 59 * 58 * 57;
    printf("n=3, Wizard turned up, grid denominator D=%d: %d cells (w,j), %d distinct bidding rules for seats 1 and 2\n", DD, (DD + 1) * (DD + 1), nsig);
    printf("\nrule id | seat 1: lowest trump bidding 1 | seat 2 lowest trump after 0 / after 1 | Wizard-holder value | example (w,j)/D | cells | cells with an exact 3/7 tie\n");
    for (int k = 0; k < nsig; k++){ int cnt = 0, tie = 0; Cell *R = &cell[repw[k]][repj[k]];
        for (int w = 0; w <= DD; w++) for (int j = 0; j <= DD; j++) if (cell[w][j].id == k){ cnt++; tie += cell[w][j].ties > 0; }
        int a = lowtr(R->s0), b = lowtr(R->s10), c = lowtr(R->s11);
        printf("  %3d | %c | %c / %c | %.6f = ", k, a < 0 ? '-' : RK[a], b < 0 ? '-' : RK[b], c < 0 ? '-' : RK[c], (double)R->VW / den); prfrac(stdout, R->VW, den);
        printf(" | (%d,%d) | %d | %d\n", repw[k], repj[k], cnt, tie); }
    printf("\nrule id by (w = Wizard weight on the named suit, rows) x (j = Jester weight, columns), each 0..%d:\n", DD);
    for (int w = 0; w <= DD; w++){ printf("  w=%2d:", w); for (int j = 0; j <= DD; j++) printf(" %2d", cell[w][j].id); printf("\n"); }
    /* is the own-suit rule ever in doubt?  smallest own-minus-other margin over ALL ordered pairs of cells */
    i64 gm = -1; int ga[5] = {0, 0, 0, 0, 0}; for (int w = 0; w <= DD; w++) for (int j = 0; j <= DD; j++) for (int w2 = 0; w2 <= DD; w2++) for (int j2 = 0; j2 <= DD; j2++) for (int r = 0; r < 13; r++){
        i64 m = cell[w][j].Vown[r] - cell[w2][j2].Voth[r]; if (gm < 0 || m < gm){ gm = m; ga[0] = r; ga[1] = w; ga[2] = j; ga[3] = w2; ga[4] = j2; } }
    printf("\nsmallest (own suit) - (other suit) value of any suited dealer over all pairs of cells: %.6f points = ", (double)gm / den); prfrac(stdout, gm, den);
    printf("  (rank %c; own suit's cell (w,j)=(%d,%d), other suit's cell (%d,%d))  => condition (S) %s on this grid\n", RK[ga[0]], ga[1], ga[2], ga[3], ga[4], gm > 0 ? "always holds strictly" : "can fail");
    i64 vjmin = cell[0][0].VJ, vjmax = vjmin; for (int w = 0; w <= DD; w++) for (int j = 0; j <= DD; j++){ if (cell[w][j].VJ < vjmin) vjmin = cell[w][j].VJ; if (cell[w][j].VJ > vjmax) vjmax = cell[w][j].VJ; }
    printf("Jester-holding dealer's value: min %.6f max %.6f over all cells\n", (double)vjmin / den, (double)vjmax / den);
    /* enumerate (j_0..j_3; w_0..w_3) */
    static int comp[3000][4]; int nc = 0;
    for (int a = 0; a <= DD; a++) for (int b = 0; a + b <= DD; b++) for (int c = 0; a + b + c <= DD; c++){ comp[nc][0] = a; comp[nc][1] = b; comp[nc][2] = c; comp[nc][3] = DD - a - b - c; nc++; }
    i64 neq = 0, norb = 0, ntie = 0, nsub = 0, nsubeq = 0, nsuborb = 0, nsuborbeq = 0, ntot = 0, eqmargin = -1, nWfail = 0;
    i128 mn[3], mx[3]; int have = 0; int argmn[3][8], argmx[3][8];
    size_t cap = DD <= 12 ? 300000 : 1; i64 (*vals)[3] = malloc(cap * sizeof(i64[3])); size_t nv = 0;
    for (int aj = 0; aj < nc; aj++) for (int aw = 0; aw < nc; aw++){
        const int *J = comp[aj], *W = comp[aw]; ntot++;
        Cell *C[4]; for (int t = 0; t < 4; t++) C[t] = &cell[W[t]][J[t]];
        int sub = 1; { int kj = 0, kw = 0; for (int t = 0; t < 4; t++){ kj += J[t] > 0; kw += W[t] > 0; } for (int t = 0; t < 4; t++){ if (J[t] && J[t] * kj != DD) sub = 0; if (W[t] && W[t] * kw != DD) sub = 0; } }
        /* canonical representative under the 24 suit permutations */
        int canon = 1; for (int p = 1; p < 24 && canon; p++){ int lt = 0; for (int q = 0; q < 8 && !lt; q++){ int x = q < 4 ? J[perms[p][q]] : W[perms[p][q - 4]], y = q < 4 ? J[q] : W[q - 4]; if (x < y){ canon = 0; break; } if (x > y) lt = 1; } }
        if (sub){ nsub++; if (canon) nsuborb++; }
        i64 vmax = C[0]->VW; for (int t = 1; t < 4; t++) if (C[t]->VW > vmax) vmax = C[t]->VW;
        int ok = 1; for (int t = 0; t < 4; t++) if (W[t] > 0 && C[t]->VW != vmax) ok = 0;
        for (int s = 0; s < 4 && ok; s++) for (int t = 0; t < 4 && ok; t++) if (t != s) for (int r = 0; r < 13; r++) if (C[s]->Vown[r] < C[t]->Voth[r]){ ok = 0; break; }
        if (!ok) continue;
        for (int s2 = 0; s2 < 4; s2++) for (int t = 0; t < 4; t++) if (t != s2) for (int r = 0; r < 13; r++){ i64 m = C[s2]->Vown[r] - C[t]->Voth[r]; if (eqmargin < 0 || m < eqmargin) eqmargin = m; }
        neq++; if (canon) norb++; int tie = 0; for (int t = 0; t < 4; t++) tie |= C[t]->ties > 0; ntie += tie;
        i128 v[3] = {0, 0, 0};
        for (int t = 0; t < 4; t++){ for (int i = 0; i < 2; i++) v[i] += (i128)DD * C[t]->S[i][0] + (i128)W[t] * C[t]->S[i][1] + (i128)J[t] * C[t]->S[i][2];
            v[2] += (i128)DD * C[t]->Sd + (i128)W[t] * 3 * C[t]->VW + (i128)J[t] * 4 * C[t]->VJ; }
        for (int i = 0; i < 3; i++){ if (!have || v[i] < mn[i]){ mn[i] = v[i]; for (int q = 0; q < 8; q++) argmn[i][q] = q < 4 ? J[q] : W[q - 4]; } if (!have || v[i] > mx[i]){ mx[i] = v[i]; for (int q = 0; q < 8; q++) argmx[i][q] = q < 4 ? J[q] : W[q - 4]; } }
        have = 1;
        if (eqf){ fprintf(eqf, "%d,%d,%d,%d %d,%d,%d,%d ", J[0], J[1], J[2], J[3], W[0], W[1], W[2], W[3]); for (int i = 0; i < 3; i++){ prfrac(eqf, v[i], sden); fputc(i < 2 ? ' ' : '\n', eqf); } }
        if (nv < cap && DD <= 12){ vals[nv][0] = (i64)v[0]; vals[nv][1] = (i64)v[1]; vals[nv][2] = (i64)v[2]; nv++; }
        if (sub){ nsubeq++; if (canon){ nsuborbeq++;
            if (list){ printf("  subset pair J=(%d,%d,%d,%d)/%d W=(%d,%d,%d,%d)/%d: seat values", J[0], J[1], J[2], J[3], DD, W[0], W[1], W[2], W[3], DD);
                for (int i = 0; i < 3; i++){ printf(" %.6f", (double)v[i] / (double)sden); } printf("  exact"); for (int i = 0; i < 3; i++){ printf(" "); prfrac(stdout, v[i], sden); }
                printf("  seat-1 thresholds %c%c%c%c%s\n", RK[lowtr(C[0]->s0)], RK[lowtr(C[1]->s0 )], RK[lowtr(C[2]->s0)], RK[lowtr(C[3]->s0)], tie ? "  [exact tie at 3/7 somewhere]" : ""); } } }
    }
    printf("\nprofiles on the grid (j,w), D=%d: %lld;  exact equilibria: %lld (%lld up to renaming suits);  of these with an exact 3/7 tie at some information set: %lld\n", DD, ntot, neq, norb, ntie);
    printf("in every one of these equilibria each suited dealer strictly prefers his own suit, by at least %.6f points\n", (double)eqmargin / den);
    printf("subset pairs with even mixing (15 x 15 = %lld, %lld up to renaming suits): exact equilibria %lld (%lld up to renaming suits)\n", nsub, nsuborb, nsubeq, nsuborbeq);
    if (DD <= 12){ qsort(vals, nv, sizeof(i64[3]), cmp3); size_t nd = 0; for (size_t q = 0; q < nv; q++) if (q == 0 || cmp3(vals[q], vals[q - 1])) nd++; printf("distinct seat-value vectors among the grid equilibria: %zu\n", nd); }
    for (int i = 0; i < 3; i++){
        printf("seat %d, Wizard turned up: min %.6f = ", i + 1, (double)mn[i] / (double)sden); prfrac(stdout, mn[i], sden);
        printf(" at J=(%d,%d,%d,%d) W=(%d,%d,%d,%d);  max %.6f = ", argmn[i][0], argmn[i][1], argmn[i][2], argmn[i][3], argmn[i][4], argmn[i][5], argmn[i][6], argmn[i][7], (double)mx[i] / (double)sden); prfrac(stdout, mx[i], sden);
        printf(" at J=(%d,%d,%d,%d) W=(%d,%d,%d,%d);  width %.6f, over all deals (x 4/60) %.6f\n", argmx[i][0], argmx[i][1], argmx[i][2], argmx[i][3], argmx[i][4], argmx[i][5], argmx[i][6], argmx[i][7], (double)(mx[i] - mn[i]) / (double)sden, (double)(mx[i] - mn[i]) / (double)sden / 15.0); }
    return 0;
}
