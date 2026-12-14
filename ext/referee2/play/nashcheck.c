/* nashcheck.c -- referee2's exact Nash verifier for theory2's hand-size-two profile files.
 *
 * Written from shared/RULES.md and the file-format description only. Uses rules.h (own engine,
 * validated against shared/wizard.h by validate_rules.c). All arithmetic is in integers.
 *
 * The game (one turn-up subgame): three seats, two cards each, dealt from the cards left after the
 * turn-up; undealt cards stay hidden. Suited turn-up: its suit is trump. Jester: no trump. Wizard:
 * seat 2 (the dealer) names a suit knowing only his own hand. Bids 0..2, public, seats 0,1,2.
 * Seat 0 leads trick 1, the winner of trick 1 leads trick 2, play goes round in seat order.
 * Score: bid == tricks ? 20 + 10*tricks : -10*|tricks - bid|.
 *
 * What a seat knows when he moves (his information set):
 *   suit choice (dealer, Wizard turn-up):  own hand
 *   bid:                                   own hand, trump, the earlier bids
 *   card in trick 1:                       own hand, trump, all three bids, the cards already on the table
 *   trick 2:                               one card left, no decision
 *
 * Best response of seat i against the other two seats' fixed strategies, two methods:
 *   br_dp     Forward enumeration: every (deal, own suit choice, own bid, own card) is played out
 *             once; the outcome is filed under what seat i has observed at his card decision.
 *             Then: max over the card per observation, summed and maximized over the bid per
 *             (hand, trump, earlier bids), then summed and maximized over the suit per hand.
 *             The bid and the later card are therefore chosen together: for every bid the best
 *             card plan AFTER that bid is used.
 *   br_brute  Literal enumeration of complete reduced pure strategies. For each own hand (and suit,
 *             for the dealer) and each observed bidding context, every pair (own bid, complete card
 *             plan = one card for every card-decision information set that can arise after that bid)
 *             is played against all deals of the context and the best total is taken. Feasible only
 *             when the number of card-decision information sets in a context is small.
 *
 * Options: -b brute force as well   -B brute force seat 0 only   -c completeness classification
 *          -k FILE  write the on-path information sets with per-card payoff sums to FILE
 *          -v list missing entries
 *          -d FILE  test T3: flip the strictly dominated trick-1 cards of seat 2, check again, write the
 *                   repaired profile to FILE ("-" = do not write)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <limits.h>
#include "rules.h"

#define MAXC 11
#define MAXH 45
#define MAXD 18900
#define MAXT 4
#define NPREV (MAXC * MAXC)
#define NB (3 * MAXH * MAXT * 9)
#define NP (3 * MAXH * MAXT * 27 * NPREV)
typedef long long i64;

static int turnup, tu_kind;                 /* 0 suited, 1 Jester, 2 Wizard */
static int nrem, rem[MAXC];
static int nhands, hc[MAXH][2], hid[MAXC][MAXC];
static int ndeals, deal[MAXD][3];
static int ntr, trsuit[MAXT];               /* trump options of this subgame: suit, or -1 for none */

static signed char T[MAXH];                 /* dealer's suit choice (index into trsuit), -1 = no entry */
static signed char Bd[NB];                  /* bid, -1 = no entry */
static signed char Pl[NP];                  /* card id, -1 = no entry */

static inline int ixB(int s, int h, int ti, int hist) { return ((s * MAXH + h) * MAXT + ti) * 9 + hist; }
static inline int ixP(int s, int h, int ti, int bids, int prev) { return (((s * MAXH + h) * MAXT + ti) * 27 + bids) * NPREV + prev; }

static long n_lines, n_dup, n_conflict, n_bad, n_forced_entry;
static int verbose;

/* ---------- names ---------- */
static void cname(int c, char *o)
{
    if (c < DK.nsuited) sprintf(o, "%c%d", 'a' + c / DK.nr, c % DK.nr + 1);
    else if (c_iswiz(c)) sprintf(o, "W%d", c - DK.nsuited + 1);
    else sprintf(o, "J%d", c - DK.nsuited - DK.nw + 1);
}
static void hname(int h, char *o) { char a[8], b[8]; cname(hc[h][0], a); cname(hc[h][1], b); sprintf(o, "%s.%s", a, b); }
static void tname(int ti, char *o) { if (trsuit[ti] < 0) strcpy(o, "none"); else sprintf(o, "%c", 'a' + trsuit[ti]); }
static void pname(int s, int prev, char *o)
{
    if (s == 0) strcpy(o, "-");
    else if (s == 1) cname(prev, o);
    else { char a[8], b[8]; cname(prev / MAXC, a); cname(prev % MAXC, b); sprintf(o, "%s,%s", a, b); }
}
static void histname(int s, int hist, char *o)
{
    if (s == 0) strcpy(o, "-");
    else if (s == 1) sprintf(o, "%d", hist);
    else sprintf(o, "%d%d", hist / 3, hist % 3);
}
static int cparse(const char *s, int len)
{
    if (len < 2 || len > 3) return -1;
    int k = 0;
    for (int i = 1; i < len; i++) { if (s[i] < '0' || s[i] > '9') return -1; k = k * 10 + (s[i] - '0'); }
    if (s[0] == 'W') return (k >= 1 && k <= DK.nw) ? DK.nsuited + k - 1 : -1;
    if (s[0] == 'J') return (k >= 1 && k <= DK.nj) ? DK.nsuited + DK.nw + k - 1 : -1;
    if (s[0] >= 'a' && s[0] < 'a' + DK.ns) return (k >= 1 && k <= DK.nr) ? (s[0] - 'a') * DK.nr + k - 1 : -1;
    return -1;
}
static int hparse(const char *s)
{
    const char *dot = strchr(s, '.');
    if (!dot) return -1;
    int a = cparse(s, (int)(dot - s)), b = cparse(dot + 1, (int)strlen(dot + 1));
    if (a < 0 || b < 0 || a == b || a == turnup || b == turnup) return -1;
    return hid[a][b];
}
static int tparse(const char *s)
{
    int suit;
    if (!strcmp(s, "none")) suit = -1;
    else if (strlen(s) == 1 && s[0] >= 'a' && s[0] < 'a' + DK.ns) suit = s[0] - 'a';
    else return -1;
    for (int ti = 0; ti < ntr; ti++) if (trsuit[ti] == suit) return ti;
    return -1;
}

/* ---------- game set-up ---------- */
static void setup(void)
{
    nrem = 0;
    for (int c = 0; c < DK.nc; c++) if (c != turnup) rem[nrem++] = c;
    nhands = 0;
    memset(hid, -1, sizeof hid);
    for (int i = 0; i < nrem; i++)
        for (int j = i + 1; j < nrem; j++) {
            hc[nhands][0] = rem[i]; hc[nhands][1] = rem[j];
            hid[rem[i]][rem[j]] = hid[rem[j]][rem[i]] = nhands; nhands++;
        }
    ndeals = 0;
    for (int a = 0; a < nhands; a++)
        for (int b = 0; b < nhands; b++) {
            if (hc[b][0] == hc[a][0] || hc[b][0] == hc[a][1] || hc[b][1] == hc[a][0] || hc[b][1] == hc[a][1]) continue;
            for (int c = 0; c < nhands; c++) {
                int ok = 1;
                for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++)
                    if (hc[c][x] == hc[a][y] || hc[c][x] == hc[b][y]) ok = 0;
                if (!ok) continue;
                deal[ndeals][0] = a; deal[ndeals][1] = b; deal[ndeals][2] = c; ndeals++;
            }
        }
    if (c_iswiz(turnup)) { tu_kind = 2; ntr = DK.ns; for (int k = 0; k < ntr; k++) trsuit[k] = k; }
    else if (c_isjes(turnup)) { tu_kind = 1; ntr = 1; trsuit[0] = -1; }
    else { tu_kind = 0; ntr = 1; trsuit[0] = c_suit(turnup); }
    memset(T, -1, sizeof T); memset(Bd, -1, sizeof Bd); memset(Pl, -1, sizeof Pl);
}

static void put(signed char *slot, int val, const char *line)
{
    if (*slot >= 0) { if (*slot == val) n_dup++; else { n_conflict++; fprintf(stderr, "CONFLICTING ENTRY: %s", line); } }
    *slot = (signed char)val;
}

static i64 hdr_val[3]; static int hdr_nd;

static void parse(const char *path)
{
    FILE *f; int piped = 0; size_t L = strlen(path);
    if (L > 3 && !strcmp(path + L - 3, ".gz")) {
        char cmd[1024]; snprintf(cmd, sizeof cmd, "gzip -dc '%s'", path); f = popen(cmd, "r"); piped = 1;
    } else f = fopen(path, "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); exit(2); }
    char line[256], w[8][64];
    int have = 0;
    while (fgets(line, sizeof line, f)) {
        int n = sscanf(line, "%63s %63s %63s %63s %63s %63s %63s %63s", w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7]);
        if (n < 1) continue;
        if (!strcmp(w[0], "deck")) { deck_init(atoi(w[1]), atoi(w[2]), atoi(w[3]), atoi(w[4])); have |= 1; continue; }
        if (!strcmp(w[0], "turnup")) {
            if (!(have & 1)) { fprintf(stderr, "turnup before deck\n"); exit(2); }
            turnup = cparse(w[1], (int)strlen(w[1]));
            if (turnup < 0 || DK.nc > MAXC) { fprintf(stderr, "bad turnup or deck too large\n"); exit(2); }
            setup(); have |= 2; continue;
        }
        if (!strcmp(w[0], "values")) { hdr_val[0] = atoll(w[1]); hdr_val[1] = atoll(w[2]); hdr_val[2] = atoll(w[3]); hdr_nd = atoi(w[5]); have |= 4; continue; }
        if (!(have & 2)) { fprintf(stderr, "entry before header\n"); exit(2); }
        n_lines++;
        if (!strcmp(w[0], "T") && n == 3) {
            int h = hparse(w[1]), ti = tparse(w[2]);
            if (tu_kind != 2 || h < 0 || ti < 0) { n_bad++; fprintf(stderr, "BAD LINE: %s", line); continue; }
            put(&T[h], ti, line);
        } else if (!strcmp(w[0], "B") && n == 6) {
            int s = atoi(w[1]), h = hparse(w[2]), ti = tparse(w[3]), b = atoi(w[5]);
            int hist = 0, ok = (s >= 0 && s < 3 && h >= 0 && ti >= 0 && strlen(w[5]) == 1 && b >= 0 && b <= 2);
            if (ok) {
                if (s == 0) ok = !strcmp(w[4], "-");
                else {
                    ok = ((int)strlen(w[4]) == s);
                    for (int k = 0; ok && k < s; k++) { if (w[4][k] < '0' || w[4][k] > '2') ok = 0; else hist = hist * 3 + (w[4][k] - '0'); }
                }
            }
            if (!ok) { n_bad++; fprintf(stderr, "BAD LINE: %s", line); continue; }
            put(&Bd[ixB(s, h, ti, hist)], b, line);
        } else if (!strcmp(w[0], "P") && n == 7) {
            int s = atoi(w[1]), h = hparse(w[2]), ti = tparse(w[3]);
            int ok = (s >= 0 && s < 3 && h >= 0 && ti >= 0 && strlen(w[4]) == 3), bids = 0, prev = 0, pl[2], np = 0;
            for (int k = 0; ok && k < 3; k++) { if (w[4][k] < '0' || w[4][k] > '2') ok = 0; else bids = bids * 3 + (w[4][k] - '0'); }
            if (ok) {
                if (s == 0) ok = !strcmp(w[5], "-");
                else if (s == 1) { pl[0] = cparse(w[5], (int)strlen(w[5])); np = 1; ok = pl[0] >= 0; prev = pl[0]; }
                else {
                    char *comma = strchr(w[5], ',');
                    if (!comma) ok = 0;
                    else { pl[0] = cparse(w[5], (int)(comma - w[5])); pl[1] = cparse(comma + 1, (int)strlen(comma + 1)); np = 2;
                           ok = pl[0] >= 0 && pl[1] >= 0 && pl[0] != pl[1]; prev = pl[0] * MAXC + pl[1]; }
                }
            }
            int card = ok ? cparse(w[6], (int)strlen(w[6])) : -1;
            if (ok) {
                for (int k = 0; k < np; k++) if (pl[k] == turnup || pl[k] == hc[h][0] || pl[k] == hc[h][1]) ok = 0;
                if (card != hc[h][0] && card != hc[h][1]) ok = 0;
            }
            if (!ok) { n_bad++; fprintf(stderr, "BAD LINE: %s", line); continue; }
            if (!(is_legal(hc[h], 2, hc[h][0], pl, np) && is_legal(hc[h], 2, hc[h][1], pl, np))) n_forced_entry++;
            put(&Pl[ixP(s, h, ti, bids, prev)], card, line);
        } else { n_bad++; fprintf(stderr, "BAD LINE: %s", line); }
    }
    if (piped) pclose(f); else fclose(f);
    if (have != 7) { fprintf(stderr, "incomplete header in %s\n", path); exit(2); }
}

/* ---------- one playout ---------- */
typedef struct {
    int ti, b[3], bids, c1[3], sc[3];
    int nleg_own, prev_own;     /* for the deviator: number of legal cards and what was on the table */
    int nleg[3], prev[3];       /* the same for every seat */
    int miss;                   /* bit 1: T entry missing, 2: a bid entry, 4: a card entry (of a non-deviator) */
} Sim;

/* Tricks won by each seat when trick 1 is pl[0..2] (seat 0 led) and trick 2 is the forced rest, led by the winner. */
static void settle(const int *h, int trump, const int *pl, int *tricks)
{
    tricks[0] = tricks[1] = tricks[2] = 0;
    int w1 = trick_winner(pl, 3, trump);            /* seat 0 led, so position = seat */
    tricks[w1]++;
    int p2[3];
    for (int k = 0; k < 3; k++) { int s = (w1 + k) % 3; const int *c = hc[h[s]]; p2[k] = (c[0] == pl[s]) ? c[1] : c[0]; }
    int w2 = (w1 + trick_winner(p2, 3, trump)) % 3;
    tricks[w2]++;
}

/* dev = deviating seat or -1. The deviator uses trump index ot (dealer after a Wizard turn-up only),
 * bid ob and, if both his cards are legal, the card in slot ok of his hand. Everybody else follows the file. */
static void simulate(int d, int dev, int ot, int ob, int ok, Sim *S)
{
    const int *h = deal[d];
    S->miss = 0; S->nleg_own = 0; S->prev_own = 0;
    int ti = 0;
    if (tu_kind == 2) {
        if (dev == 2) ti = ot;
        else { ti = T[h[2]]; if (ti < 0) { S->miss |= 1; ti = 0; } }
    }
    S->ti = ti;
    int trump = trsuit[ti], hist = 0;
    for (int s = 0; s < 3; s++) {
        int b;
        if (s == dev) b = ob;
        else { b = Bd[ixB(s, h[s], ti, hist)]; if (b < 0) { S->miss |= 2; b = 0; } }
        S->b[s] = b; hist = hist * 3 + b;
    }
    int bids = hist, pl[3], prev = 0;
    S->bids = bids;
    for (int s = 0; s < 3; s++) {
        const int *c = hc[h[s]];
        int l0 = is_legal(c, 2, c[0], pl, s), l1 = is_legal(c, 2, c[1], pl, s), card;
        S->nleg[s] = l0 + l1; S->prev[s] = prev;
        if (l0 && l1) {
            if (s == dev) card = c[ok];
            else { card = Pl[ixP(s, h[s], ti, bids, prev)]; if (card < 0) { S->miss |= 4; card = c[0]; } }
        } else card = l0 ? c[0] : c[1];
        if (s == dev) { S->nleg_own = l0 + l1; S->prev_own = prev; }
        pl[s] = card; S->c1[s] = card;
        prev = prev * MAXC + card;
    }
    int tricks[3];
    settle(h, trump, pl, tricks);
    for (int s = 0; s < 3; s++) S->sc[s] = round_score(S->b[s], tricks[s]);
}

static int own_hist(int dev, const int *b) { return dev == 0 ? 0 : dev == 1 ? b[0] : b[0] * 3 + b[1]; }

/* ---------- profile value ---------- */
static void profile_value(i64 *val, long *miss)
{
    val[0] = val[1] = val[2] = 0; *miss = 0;
    for (int d = 0; d < ndeals; d++) {
        Sim S; simulate(d, -1, 0, 0, 0, &S);
        if (S.miss) (*miss)++;
        for (int s = 0; s < 3; s++) val[s] += S.sc[s];
    }
}

static void classify_walk(void);
/* ---------- best response, forward enumeration and aggregation by observation ---------- */
static int *Q3; static unsigned char *N3;       /* per card-decision observation: payoff sums per card slot */
static unsigned char clsT[MAXH], clsB[NB], *clsP;   /* bit m set: some node of the set is reached with deviator set m */
static long t1_sets[3], t1_fail[3], t1_noentry[3];

static i64 br_dp(int dev, long *miss)
{
    int nopt = (tu_kind == 2 && dev == 2) ? ntr : 1;
    memset(Q3, 0, sizeof(int) * 2 * (size_t)NP / 3);
    memset(N3, 0, (size_t)NP / 3);
    #define IX3(h, ti, bids, prev) ((((h) * MAXT + (ti)) * 27 + (bids)) * NPREV + (prev))
    for (int ot = 0; ot < nopt; ot++)
        for (int d = 0; d < ndeals; d++)
            for (int ob = 0; ob < 3; ob++) {
                Sim S; simulate(d, dev, ot, ob, 0, &S);
                if (S.miss) (*miss)++;
                int ix = IX3(deal[d][dev], S.ti, S.bids, S.prev_own);
                if (N3[ix] && N3[ix] != S.nleg_own) { fprintf(stderr, "internal: inconsistent information set\n"); exit(3); }
                N3[ix] = (unsigned char)S.nleg_own;
                Q3[2 * ix] += S.sc[dev];
                if (S.nleg_own == 2) { Sim S2; simulate(d, dev, ot, ob, 1, &S2); if (S2.miss) (*miss)++; Q3[2 * ix + 1] += S2.sc[dev]; }
            }
    /* test T1 at the card level: information sets of dev that are off the path but reached when only dev himself
     * has deviated (the others conform). Is the file's card there a best one for him? Needs clsP (on-path flags). */
    if (clsP) {
        for (int h = 0; h < nhands; h++) for (int ti = 0; ti < ntr; ti++) for (int bids = 0; bids < 27; bids++) for (int prev = 0; prev < NPREV; prev++) {
            int ix = IX3(h, ti, bids, prev), pix = ixP(dev, h, ti, bids, prev);
            if (N3[ix] != 2 || (clsP[pix] & 1)) continue;
            t1_sets[dev]++;
            if (Pl[pix] < 0) { t1_noentry[dev]++; continue; }
            int slot = (Pl[pix] == hc[h][0]) ? 0 : 1;
            if (Q3[2 * ix + slot] < Q3[2 * ix + 1 - slot]) t1_fail[dev]++;
        }
    }
    static i64 Q2[MAXH][MAXT][9][3]; static char seen2[MAXH][MAXT][9];
    memset(Q2, 0, sizeof Q2); memset(seen2, 0, sizeof seen2);
    for (int h = 0; h < nhands; h++)
        for (int ti = 0; ti < ntr; ti++)
            for (int bids = 0; bids < 27; bids++) {
                int b[3] = {bids / 9, bids / 3 % 3, bids % 3};
                int hist = own_hist(dev, b);
                for (int prev = 0; prev < NPREV; prev++) {
                    int ix = IX3(h, ti, bids, prev);
                    if (!N3[ix]) continue;
                    int v = Q3[2 * ix];
                    if (N3[ix] == 2 && Q3[2 * ix + 1] > v) v = Q3[2 * ix + 1];
                    Q2[h][ti][hist][b[dev]] += v; seen2[h][ti][hist] = 1;
                }
            }
    i64 total = 0;
    for (int h = 0; h < nhands; h++) {
        i64 best = LLONG_MIN, sum = 0;
        for (int ti = 0; ti < ntr; ti++) {
            i64 v1 = 0;
            for (int hist = 0; hist < 9; hist++) {
                if (!seen2[h][ti][hist]) continue;
                i64 m = Q2[h][ti][hist][0];
                for (int b = 1; b < 3; b++) if (Q2[h][ti][hist][b] > m) m = Q2[h][ti][hist][b];
                v1 += m;
            }
            sum += v1; if (v1 > best) best = v1;
        }
        total += (nopt > 1) ? best : sum;       /* the dealer chooses the suit; other seats observe it */
    }
    return total;
}

/* ---------- best response, literal enumeration of complete reduced pure strategies ---------- */
static i64 br_brute(int dev, double work_cap, long *skipped, long *nplans)
{
    int nopt = (tu_kind == 2 && dev == 2) ? ntr : 1;
    i64 total = 0;
    static int dl[MAXD], u[420][3][2], key3[420][3], nl[420][3], ctx[420], done[420];
    for (int h = 0; h < nhands; h++) {
        int nd = 0;
        for (int d = 0; d < ndeals; d++) if (deal[d][dev] == h) dl[nd++] = d;
        if (nd > 420) { fprintf(stderr, "internal: too many deals per hand\n"); exit(3); }
        i64 besth = LLONG_MIN;
        for (int ot = 0; ot < nopt; ot++) {
            for (int j = 0; j < nd; j++)
                for (int ob = 0; ob < 3; ob++) {
                    Sim S; simulate(dl[j], dev, ot, ob, 0, &S);
                    u[j][ob][0] = S.sc[dev]; u[j][ob][1] = 0;
                    nl[j][ob] = S.nleg_own; key3[j][ob] = S.bids * NPREV + S.prev_own;
                    ctx[j] = S.ti * 9 + own_hist(dev, S.b);        /* what he has seen before his bid */
                    if (S.nleg_own == 2) { Sim S2; simulate(dl[j], dev, ot, ob, 1, &S2); u[j][ob][1] = S2.sc[dev]; }
                }
            i64 sumt = 0;
            memset(done, 0, sizeof(int) * (size_t)nd);
            for (int j0 = 0; j0 < nd; j0++) {
                if (done[j0]) continue;
                int mem[420], nm = 0;
                for (int j = j0; j < nd; j++) if (ctx[j] == ctx[j0]) { mem[nm++] = j; done[j] = 1; }
                i64 bestc = LLONG_MIN;
                for (int ob = 0; ob < 3; ob++) {
                    int keys[420], idx[420], n = 0;
                    for (int a = 0; a < nm; a++) {
                        int j = mem[a]; idx[a] = -1;
                        if (nl[j][ob] != 2) continue;
                        int q; for (q = 0; q < n; q++) if (keys[q] == key3[j][ob]) break;
                        if (q == n) keys[n++] = key3[j][ob];
                        idx[a] = q;
                    }
                    i64 bestb = LLONG_MIN;
                    if (n > 40 || (double)nm * (double)((i64)1 << n) > work_cap) {
                        /* too many plans: fall back to the per-observation maximum and say so */
                        (*skipped)++;
                        i64 v = 0;
                        for (int a = 0; a < nm; a++) if (idx[a] < 0) v += u[mem[a]][ob][0];
                        for (int q = 0; q < n; q++) {
                            i64 s0 = 0, s1 = 0;
                            for (int a = 0; a < nm; a++) if (idx[a] == q) { s0 += u[mem[a]][ob][0]; s1 += u[mem[a]][ob][1]; }
                            v += s0 > s1 ? s0 : s1;
                        }
                        bestb = v;
                    } else {
                        for (i64 mask = 0; mask < ((i64)1 << n); mask++) {
                            i64 v = 0;
                            for (int a = 0; a < nm; a++) v += u[mem[a]][ob][idx[a] < 0 ? 0 : (int)((mask >> idx[a]) & 1)];
                            if (v > bestb) bestb = v;
                            (*nplans)++;
                        }
                    }
                    if (bestb > bestc) bestc = bestb;
                }
                sumt += bestc;
            }
            if (sumt > besth) besth = sumt;
        }
        total += besth;
    }
    return total;
}

/* ---------- completeness: every information set of the extensive form, and who must deviate to reach it ---------- */
static void classify_walk(void)
{
    for (int ti = 0; ti < ntr; ti++)
        for (int d = 0; d < ndeals; d++) {
            const int *h = deal[d];
            int m0 = 0;
            if (tu_kind == 2) { clsT[h[2]] |= 1; if (T[h[2]] >= 0 && T[h[2]] != ti) m0 = 4; }
            for (int bids = 0; bids < 27; bids++) {
                int b[3] = {bids / 9, bids / 3 % 3, bids % 3}, m = m0, hist = 0;
                for (int s = 0; s < 3; s++) {
                    int ix = ixB(s, h[s], ti, hist);
                    clsB[ix] |= (unsigned char)(1 << m);
                    if (Bd[ix] >= 0 && Bd[ix] != b[s]) m |= 1 << s;
                    hist = hist * 3 + b[s];
                }
                const int *c0 = hc[h[0]], *c1 = hc[h[1]], *c2 = hc[h[2]];
                int pl[3], ix0 = ixP(0, h[0], ti, bids, 0);
                clsP[ix0] |= (unsigned char)(1 << m);
                for (int k0 = 0; k0 < 2; k0++) {
                    pl[0] = c0[k0];
                    int m1 = m; if (Pl[ix0] >= 0 && Pl[ix0] != pl[0]) m1 |= 1;
                    int l0 = is_legal(c1, 2, c1[0], pl, 1), l1 = is_legal(c1, 2, c1[1], pl, 1);
                    int ix1 = ixP(1, h[1], ti, bids, pl[0]);
                    if (l0 && l1) clsP[ix1] |= (unsigned char)(1 << m1);
                    for (int k1 = 0; k1 < 2; k1++) {
                        if (!(k1 ? l1 : l0)) continue;
                        pl[1] = c1[k1];
                        int m2 = m1; if (l0 && l1 && Pl[ix1] >= 0 && Pl[ix1] != pl[1]) m2 |= 2;
                        int q0 = is_legal(c2, 2, c2[0], pl, 2), q1 = is_legal(c2, 2, c2[1], pl, 2);
                        if (q0 && q1) clsP[ixP(2, h[2], ti, bids, pl[0] * MAXC + pl[1])] |= (unsigned char)(1 << m2);
                    }
                }
            }
        }
}
/* class of an information set of seat s: 0 on the path; 1 reached when exactly one OTHER seat deviates
 * (the mover conforming); 2 else reached when only the mover himself deviated; 3 needs two or more deviators */
static int cls_of(unsigned char bits, int s)
{
    if (bits & 1) return 0;
    for (int j = 0; j < 3; j++) if (j != s && (bits >> (1 << j) & 1)) return 1;
    if (bits >> (1 << s) & 1) return 2;
    return 3;
}
static void classify_report(const char *tag)
{
    static const char *cn[4] = {"on_path", "one_other_deviates", "own_deviation_only", "two_or_more_deviate"};
    long cnt[3][3][4][2]; memset(cnt, 0, sizeof cnt);     /* type T/B/P, seat, class, present */
    long spurious = 0;
    char a[32], b[32], c[32], e[32];
    for (int h = 0; h < nhands; h++) {
        if (clsT[h]) { int k = cls_of(clsT[h], 2); cnt[0][2][k][T[h] >= 0]++; if (T[h] < 0 && verbose) { hname(h, a); printf("MISSING %s T %s\n", cn[k], a); } }
        else if (T[h] >= 0) spurious++;
    }
    for (int s = 0; s < 3; s++) for (int h = 0; h < nhands; h++) for (int ti = 0; ti < MAXT; ti++) for (int hist = 0; hist < 9; hist++) {
        int ix = ixB(s, h, ti, hist);
        if (ti < ntr && clsB[ix]) {
            int k = cls_of(clsB[ix], s); cnt[1][s][k][Bd[ix] >= 0]++;
            if (Bd[ix] < 0 && (verbose > 1 || (verbose && k < 3))) { hname(h, a); tname(ti, b); histname(s, hist, c); printf("MISSING %s B %d %s %s %s\n", cn[k], s, a, b, c); }
        } else if (Bd[ix] >= 0) spurious++;
    }
    for (int s = 0; s < 3; s++) for (int h = 0; h < nhands; h++) for (int ti = 0; ti < MAXT; ti++) for (int bids = 0; bids < 27; bids++) for (int prev = 0; prev < NPREV; prev++) {
        int ix = ixP(s, h, ti, bids, prev);
        if (ti < ntr && clsP[ix]) {
            int k = cls_of(clsP[ix], s); cnt[2][s][k][Pl[ix] >= 0]++;
            if (Pl[ix] < 0 && (verbose > 1 || (verbose && k < 3))) { hname(h, a); tname(ti, b); pname(s, prev, e); printf("MISSING %s P %d %s %s %d%d%d %s\n", cn[k], s, a, b, bids / 9, bids / 3 % 3, bids % 3, e); }
        } else if (Pl[ix] >= 0) spurious++;
    }
    static const char *tn[3] = {"T", "B", "P"};
    long tot[4][2]; memset(tot, 0, sizeof tot);
    for (int t = 0; t < 3; t++) for (int s = 0; s < 3; s++) for (int k = 0; k < 4; k++) {
        long p = cnt[t][s][k][1], m = cnt[t][s][k][0];
        if (p + m == 0) continue;
        printf("CLS %s %s seat%d %-20s infosets %6ld present %6ld missing %6ld\n", tag, tn[t], s, cn[k], p + m, p, m);
        tot[k][1] += p; tot[k][0] += m;
    }
    for (int k = 0; k < 4; k++) printf("CLSTOT %s %-20s infosets %6ld present %6ld missing %6ld\n", tag, cn[k], tot[k][0] + tot[k][1], tot[k][1], tot[k][0]);
    printf("CLSEXTRA %s entries_at_no_information_set_with_a_choice %ld\n", tag, spurious);
}

/* ---------- on-path information sets with per-card payoff sums (for the kingmaker counts) ---------- */
static void onpath_dump(const char *out)
{
    FILE *f = fopen(out, "w"); if (!f) { fprintf(stderr, "cannot write %s\n", out); exit(2); }
    int *cntT = calloc(MAXH, sizeof(int)), *cntB = calloc(NB, sizeof(int)), *cntP = calloc(NP, sizeof(int));
    int *qP = calloc((size_t)NP * 6, sizeof(int));
    for (int d = 0; d < ndeals; d++) {
        const int *h = deal[d];
        Sim S0; simulate(d, -1, 0, 0, 0, &S0);
        if (tu_kind == 2) cntT[h[2]]++;
        int hist = 0;
        for (int s = 0; s < 3; s++) { cntB[ixB(s, h[s], S0.ti, hist)]++; hist = hist * 3 + S0.b[s]; }
        for (int s = 0; s < 3; s++) {
            if (S0.nleg[s] != 2) continue;
            int ix = ixP(s, h[s], S0.ti, S0.bids, S0.prev[s]);
            cntP[ix]++;
            for (int k = 0; k < 2; k++) {
                Sim S; simulate(d, s, S0.ti, S0.b[s], k, &S);
                if (S.miss) fprintf(stderr, "onpath_dump: missing entry after a one-card deviation\n");
                if (hc[h[s]][k] == S0.c1[s] && (S.sc[0] != S0.sc[0] || S.sc[1] != S0.sc[1] || S.sc[2] != S0.sc[2])) { fprintf(stderr, "internal: replay differs\n"); exit(3); }
                for (int j = 0; j < 3; j++) qP[(size_t)ix * 6 + k * 3 + j] += S.sc[j];
            }
        }
    }
    char a[32], b[32], c[32], x[8], y[8], z[8];
    for (int h = 0; h < nhands; h++) if (cntT[h]) { hname(h, a); tname(T[h], b); fprintf(f, "KT %s %d %s\n", a, cntT[h], b); }
    for (int s = 0; s < 3; s++) for (int h = 0; h < nhands; h++) for (int ti = 0; ti < ntr; ti++) for (int hist = 0; hist < 9; hist++) {
        int ix = ixB(s, h, ti, hist); if (!cntB[ix]) continue;
        hname(h, a); tname(ti, b); histname(s, hist, c);
        fprintf(f, "KB %d %s %s %s %d %d\n", s, a, b, c, cntB[ix], Bd[ix]);
    }
    for (int s = 0; s < 3; s++) for (int h = 0; h < nhands; h++) for (int ti = 0; ti < ntr; ti++) for (int bids = 0; bids < 27; bids++) for (int prev = 0; prev < NPREV; prev++) {
        int ix = ixP(s, h, ti, bids, prev); if (!cntP[ix]) continue;
        hname(h, a); tname(ti, b); pname(s, prev, c); cname(Pl[ix], x); cname(hc[h][0], y); cname(hc[h][1], z);
        int *q = qP + (size_t)ix * 6;
        fprintf(f, "KP %d %s %s %d%d%d %s %d %s %s %d %d %d %s %d %d %d\n", s, a, b, bids / 9, bids / 3 % 3, bids % 3, c, cntP[ix], x, y, q[0], q[1], q[2], z, q[3], q[4], q[5]);
    }
    fclose(f); free(cntT); free(cntB); free(cntP); free(qP);
}

/* ---------- test T3: strictly dominated trick-1 cards of seat 2 (the dealer, last to play in trick 1) ----------
 * After his card nothing is left to decide, so at every node of his information set (every deal consistent with
 * his hand and the two cards on the table, whatever anybody did before) his score for each of his two cards is
 * known. domP bit 0: at some node card 0 is at least as good as card 1; bit 1: the reverse. An entry is strictly
 * dominated if its bit is never set: the other card is strictly better at every node. */
static long repair_flip(const char *tag, const char *out)
{
    unsigned char *dom = calloc(NP / 3, 1);
    #define IXD(h, ti, bids, prev) ((((h) * MAXT + (ti)) * 27 + (bids)) * NPREV + (prev))
    for (int ti = 0; ti < ntr; ti++)
        for (int d = 0; d < ndeals; d++) {
            const int *h = deal[d]; const int *c0 = hc[h[0]], *c1 = hc[h[1]], *c2 = hc[h[2]];
            int pl[3];
            for (int k0 = 0; k0 < 2; k0++) {
                pl[0] = c0[k0];
                for (int k1 = 0; k1 < 2; k1++) {
                    if (!is_legal(c1, 2, c1[k1], pl, 1)) continue;
                    pl[1] = c1[k1];
                    if (!(is_legal(c2, 2, c2[0], pl, 2) && is_legal(c2, 2, c2[1], pl, 2))) continue;
                    int tr[2][3];
                    pl[2] = c2[0]; settle(h, trsuit[ti], pl, tr[0]);
                    pl[2] = c2[1]; settle(h, trsuit[ti], pl, tr[1]);
                    for (int b2 = 0; b2 < 3; b2++) {
                        int sA = round_score(b2, tr[0][2]), sB = round_score(b2, tr[1][2]);
                        unsigned char fl = (unsigned char)((sA >= sB ? 1 : 0) | (sB >= sA ? 2 : 0));
                        for (int bb = 0; bb < 9; bb++) dom[IXD(h[2], ti, bb * 3 + b2, pl[0] * MAXC + pl[1])] |= fl;
                    }
                }
            }
        }
    long flips = 0, byclass[4] = {0, 0, 0, 0}, seen = 0;
    for (int h = 0; h < nhands; h++) for (int ti = 0; ti < ntr; ti++) for (int bids = 0; bids < 27; bids++) for (int prev = 0; prev < NPREV; prev++) {
        int ix = ixP(2, h, ti, bids, prev);
        if (Pl[ix] < 0) continue;
        unsigned char fl = dom[IXD(h, ti, bids, prev)];
        if (!fl) { fprintf(stderr, "internal: entry at an information set without nodes\n"); exit(3); }
        seen++;
        int slot = (Pl[ix] == hc[h][0]) ? 0 : 1;
        if (!(fl >> slot & 1)) { byclass[cls_of(clsP[ix], 2)]++; flips++; Pl[ix] = (signed char)hc[h][1 - slot]; }
    }
    free(dom);
    printf("DOMFLIP %s seat3_card_entries %ld strictly_dominated %ld (on_path %ld, one_other_deviates %ld, own_deviation_only %ld)\n",
           tag, seen, flips, byclass[0], byclass[1], byclass[2]);
    if (out) {
        FILE *f = fopen(out, "w"); if (!f) { fprintf(stderr, "cannot write %s\n", out); exit(2); }
        char a[32], b[32], c[32], x[8], tu[8]; cname(turnup, tu);
        fprintf(f, "deck %d %d %d %d\nturnup %s\nvalues %lld %lld %lld / %d\n", DK.ns, DK.nr, DK.nw, DK.nj, tu, hdr_val[0], hdr_val[1], hdr_val[2], hdr_nd);
        for (int h = 0; h < nhands; h++) if (T[h] >= 0) { hname(h, a); tname(T[h], b); fprintf(f, "T %s %s\n", a, b); }
        for (int s = 0; s < 3; s++) for (int h = 0; h < nhands; h++) for (int ti = 0; ti < ntr; ti++) for (int hist = 0; hist < 9; hist++) {
            int ix = ixB(s, h, ti, hist); if (Bd[ix] < 0) continue;
            hname(h, a); tname(ti, b); histname(s, hist, c); fprintf(f, "B %d %s %s %s %d\n", s, a, b, c, Bd[ix]);
        }
        for (int s = 0; s < 3; s++) for (int h = 0; h < nhands; h++) for (int ti = 0; ti < ntr; ti++) for (int bids = 0; bids < 27; bids++) for (int prev = 0; prev < NPREV; prev++) {
            int ix = ixP(s, h, ti, bids, prev); if (Pl[ix] < 0) continue;
            hname(h, a); tname(ti, b); pname(s, prev, c); cname(Pl[ix], x);
            fprintf(f, "P %d %s %s %d%d%d %s %s\n", s, a, b, bids / 9, bids / 3 % 3, bids % 3, c, x);
        }
        fclose(f);
    }
    return flips;
}

int main(int argc, char **argv)
{
    int do_brute = 0, do_cls = 0; const char *kfile = NULL, *dfile = NULL, *path = NULL; double work_cap = 1.5e8;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-b")) do_brute = 2;
        else if (!strcmp(argv[i], "-B")) do_brute = 1;
        else if (!strcmp(argv[i], "-c")) do_cls = 1;
        else if (!strcmp(argv[i], "-v")) verbose++;
        else if (!strcmp(argv[i], "-k") && i + 1 < argc) kfile = argv[++i];
        else if (!strcmp(argv[i], "-d") && i + 1 < argc) dfile = argv[++i];
        else if (!strcmp(argv[i], "-w") && i + 1 < argc) work_cap = atof(argv[++i]);
        else path = argv[i];
    }
    if (!path) { fprintf(stderr, "usage: nashcheck [-b|-B] [-c] [-v] [-k FILE] profile\n"); return 2; }
    parse(path);
    const char *base = strrchr(path, '/'); base = base ? base + 1 : path;
    Q3 = malloc(sizeof(int) * 2 * (size_t)NP / 3); N3 = malloc((size_t)NP / 3);
    char tu[8]; cname(turnup, tu);

    i64 val[3], br[3]; long miss_on, miss_br[3] = {0, 0, 0};
    if (do_cls || dfile) { clsP = calloc(NP, 1); classify_walk(); }
    profile_value(val, &miss_on);
    int ne = 1;
    for (int s = 0; s < 3; s++) { br[s] = br_dp(s, &miss_br[s]); if (br[s] != val[s]) ne = 0; if (br[s] < val[s]) { fprintf(stderr, "internal: best response below profile value\n"); return 3; } }
    /* Verdict. A best-response value is certain only if no entry of another seat was missing while it was
     * computed (a missing entry is replaced by bid 0 or the lower card and counted). NOT_NASH needs one seat
     * with a certain, strictly larger best-response value; NASH needs all three certain and equal. */
    int certain_dev = 0, clean = (miss_on == 0);
    for (int s = 0; s < 3; s++) { if (miss_br[s]) clean = 0; else if (br[s] > val[s]) certain_dev = 1; }
    const char *verdict = miss_on ? "UNDETERMINED_ENTRY_MISSING_ON_PATH" : certain_dev ? "NOT_NASH" : (clean && ne) ? "NASH" : "UNDETERMINED_ENTRIES_MISSING";
    int hdr_ok = (hdr_nd == ndeals && hdr_val[0] == val[0] && hdr_val[1] == val[1] && hdr_val[2] == val[2]);
    printf("RESULT %s deck %d %d %d %d turnup %s deals %d lines %ld dup %ld conflict %ld bad %ld forced_entries %ld | header %lld %lld %lld / %d %s | value %lld %lld %lld | best_response %lld %lld %lld | gain %lld %lld %lld | missing_on_path %ld missing_in_br %ld %ld %ld | %s\n",
           base, DK.ns, DK.nr, DK.nw, DK.nj, tu, ndeals, n_lines, n_dup, n_conflict, n_bad, n_forced_entry,
           hdr_val[0], hdr_val[1], hdr_val[2], hdr_nd, hdr_ok ? "header_matches" : "HEADER_DIFFERS",
           val[0], val[1], val[2], br[0], br[1], br[2], br[0] - val[0], br[1] - val[1], br[2] - val[2],
           miss_on, miss_br[0], miss_br[1], miss_br[2], verdict);
    if (do_brute) {
        for (int s = 0; s < (do_brute == 2 ? 3 : 1); s++) {
            long skipped = 0, nplans = 0;
            i64 bb = br_brute(s, work_cap, &skipped, &nplans);
            printf("BRUTE %s seat%d enumerated_value %lld dp_value %lld %s plans_evaluated %ld contexts_not_enumerated %ld\n",
                   base, s, bb, br[s], bb == br[s] ? "agree" : "DISAGREE", nplans, skipped);
        }
    }
    if (do_cls) {
        classify_report(base);
        printf("T1CARD %s off-path card information sets reached when only the mover deviated: %ld %ld %ld; file's card not a best one there: %ld %ld %ld; no entry: %ld %ld %ld\n",
               base, t1_sets[0], t1_sets[1], t1_sets[2], t1_fail[0], t1_fail[1], t1_fail[2], t1_noentry[0], t1_noentry[1], t1_noentry[2]);
    }
    if (kfile) onpath_dump(kfile);
    if (dfile) {
        /* flip every strictly dominated trick-1 entry of seat 2 and check the result again */
        repair_flip(base, strcmp(dfile, "-") ? dfile : NULL);
        unsigned char *keep = clsP; clsP = NULL;          /* no T1 counting in the re-check */
        i64 v2[3], b2[3]; long mo, mb[3] = {0, 0, 0}; int cd = 0, cl = 1;
        profile_value(v2, &mo);
        for (int s = 0; s < 3; s++) { b2[s] = br_dp(s, &mb[s]); if (mb[s]) cl = 0; else if (b2[s] > v2[s]) cd = 1; }
        printf("REPAIRED %s value %lld %lld %lld (file %lld %lld %lld) | gain %lld %lld %lld | missing_on_path %ld missing_in_br %ld %ld %ld | %s\n",
               base, v2[0], v2[1], v2[2], val[0], val[1], val[2], b2[0] - v2[0], b2[1] - v2[1], b2[2] - v2[2], mo, mb[0], mb[1], mb[2],
               mo ? "UNDETERMINED_ENTRY_MISSING_ON_PATH" : cd ? "NOT_NASH" : (cl && b2[0] == v2[0] && b2[1] == v2[1] && b2[2] == v2[2]) ? "NASH" : "UNDETERMINED_ENTRIES_MISSING");
        clsP = keep;
    }
    return 0;
}
