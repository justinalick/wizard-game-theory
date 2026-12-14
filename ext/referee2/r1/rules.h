/* rules.h -- referee2/r1: round-1 Wizard trick rule in three independent encodings.
 * Written from shared/RULES.md and the task statement only.
 *
 * Deck after a Wizard turn-up: 59 unseen cards.
 *   ids 0..51  suited, suit = id/13, rank = id%13 (0 = the 2, 12 = the Ace)
 *   ids 52..54 the three unseen Wizards
 *   ids 55..58 the four Jesters
 *
 * Encoding 1: winner_plain()   direct transcription of the rule text.
 * Encoding 2: state machine    TR / BT / BSET, one card at a time.
 * Encoding 3: win_sets()       "seat i wins with card c" as a conjunction of
 *                              per-seat allowed card sets (plus a case index k).
 */
#ifndef R2_RULES_H
#define R2_RULES_H
#include <stdint.h>
typedef uint64_t u64;
#define NC 59
#define BIT(c) (1ULL << (c))
static const u64 ALLC = (1ULL << 59) - 1;
static const u64 WIZS = 7ULL << 52;
static const u64 JESS = 15ULL << 55;
static inline int is_wiz(int c) { return c >= 52 && c <= 54; }
static inline int is_jes(int c) { return c >= 55; }
static inline u64 suitmask(int s) { return 0x1FFFULL << (13 * s); }

/* ---------- encoding 1: plain ---------- */
/* cards[0..n-1] in seat order, seat 0 leads. Returns index of the winner. */
static int winner_plain(const int *cards, int n, int trump)
{
    int i;
    /* the first Wizard played wins */
    for (i = 0; i < n; i++)
        if (is_wiz(cards[i])) return i;
    /* otherwise the highest trump */
    int best = -1, br = -1;
    for (i = 0; i < n; i++) {
        int c = cards[i];
        if (c < 52 && c / 13 == trump && c % 13 > br) { br = c % 13; best = i; }
    }
    if (best >= 0) return best;
    /* otherwise the highest card of the led suit; led suit = suit of the first
       non-Jester card (it is suited here, because there is no Wizard) */
    int led = -1;
    for (i = 0; i < n; i++)
        if (cards[i] < 52) { led = cards[i] / 13; break; }
    if (led < 0) return 0; /* only Jesters: the first Jester wins */
    for (i = 0; i < n; i++) {
        int c = cards[i];
        if (c < 52 && c / 13 == led && c % 13 > br) { br = c % 13; best = i; }
    }
    return best;
}

/* ---------- encoding 2: state machine ---------- */
/* state 0: nothing but Jesters so far (or no card yet); 1: a Wizard was played;
 * 2+r: best trump so far has rank r; 15+13k+r: no trump so far, led suit is the
 * k-th non-trump suit, best card of it has rank r. */
#define NST 54
#define ST_NONE 0
#define ST_WIZ 1
static int TR[NST][NC];
static unsigned char BT[NST][NC]; /* card becomes the current winner */
static u64 BSET[NST];             /* set of cards that would take over */
static void build_sm(int t)
{
    for (int s = 0; s < NST; s++) {
        BSET[s] = 0;
        for (int c = 0; c < NC; c++) {
            int ns = s, beat = 0;
            if (s == ST_WIZ) {
                /* nothing changes */
            } else if (is_jes(c)) {
                /* a Jester never takes over */
            } else if (is_wiz(c)) {
                ns = ST_WIZ; beat = 1;
            } else {
                int cs = c / 13, r = c % 13;
                if (cs == t) {
                    if (s >= 2 && s < 15) {
                        if (r > s - 2) { ns = 2 + r; beat = 1; }
                    } else {
                        ns = 2 + r; beat = 1;
                    }
                } else {
                    int k = cs < t ? cs : cs - 1;
                    if (s == ST_NONE) {
                        ns = 15 + 13 * k + r; beat = 1;
                    } else if (s >= 15) {
                        int lk = (s - 15) / 13, lr = (s - 15) % 13;
                        if (lk == k && r > lr) { ns = 15 + 13 * k + r; beat = 1; }
                    }
                }
            }
            TR[s][c] = ns;
            BT[s][c] = (unsigned char)beat;
            if (beat) BSET[s] |= BIT(c);
        }
    }
}
static int winner_sm(const int *cards, int n)
{
    int s = ST_NONE, w = 0;
    for (int i = 0; i < n; i++) {
        if (BT[s][cards[i]]) w = i;
        s = TR[s][cards[i]];
    }
    return w;
}

/* ---------- encoding 3: allowed sets ---------- */
/* Seat i holds card c, trump t, n seats. The event "seat i wins" is the
 * disjoint union over k = 0 .. win_cases()-1 of the events
 * "for every seat j != i the card of seat j lies in C[j]". */
static int win_cases(int t, int i, int c)
{
    if (is_wiz(c) || is_jes(c)) return 1;
    if (c / 13 == t) return 1;
    return i + 1; /* k = seat of the first non-Jester card, k <= i */
}
/* returns 0 if the case is impossible */
static int win_sets(int t, int n, int i, int c, int k, u64 *C)
{
    int j;
    if (is_wiz(c)) { /* no Wizard before me */
        for (j = 0; j < n; j++) C[j] = (j < i) ? (ALLC & ~WIZS) : ALLC;
        return 1;
    }
    if (is_jes(c)) { /* only as the first of n Jesters */
        if (i != 0) return 0;
        for (j = 0; j < n; j++) C[j] = JESS;
        return 1;
    }
    int cs = c / 13, r = c % 13;
    if (cs == t) { /* trump: no Wizard, no higher trump anywhere */
        u64 hi = suitmask(t) & ~((1ULL << (13 * t + r + 1)) - 1);
        for (j = 0; j < n; j++) C[j] = ALLC & ~WIZS & ~hi;
        return 1;
    }
    /* plain suit: no Wizard, no trump, my suit is led, nothing higher in it */
    u64 low = suitmask(cs) & ((1ULL << (13 * cs + r)) - 1);
    u64 oth = 0;
    for (int s = 0; s < 4; s++)
        if (s != t && s != cs) oth |= suitmask(s);
    u64 gen = JESS | low | oth;
    for (j = 0; j < n; j++) {
        if (j == i) continue;
        if (j < k) C[j] = JESS;
        else if (j == k) C[j] = low; /* only reached when k < i */
        else C[j] = gen;
    }
    return 1;
}
static int wins_by_sets(const int *cards, int n, int t, int i)
{
    u64 C[8];
    int nk = win_cases(t, i, cards[i]), hits = 0;
    for (int k = 0; k < nk; k++) {
        if (!win_sets(t, n, i, cards[i], k, C)) continue;
        int ok = 1;
        for (int j = 0; j < n && ok; j++)
            if (j != i && !((C[j] >> cards[j]) & 1)) ok = 0;
        hits += ok;
    }
    return hits; /* must be 0 or 1 */
}
#endif
