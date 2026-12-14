#!/usr/bin/env python3
"""referee.py -- independent recomputation of the headline numbers of ext/ladder/REPORT.md.

Written by the referee from the raw per-game and per-round files and from the simulator's output
code (ext/ladder/src/main.c, mode_play).  It does not import or read analyze_t1.py, analyze_t2.py,
lib.py or reduce_rounds.py of the work under review.  Python standard library only.

    python3 -I referee.py > results_referee.txt

File layout, as read from main.c:
  per-game file (--gcsv):  deal, then for every player group k (first group = the focal seat, physical
      seat 0): ppr_<k>, hit_<k>, win_<k>;  with --baseline: base_ppr_seats_of_<k> = points per round
      of the baseline table's player in the physical seat(s) of group k;  ppr_base, hit_base.
      The baseline table is four copies of the baseline player on the same decks (deck = f(seed, game,
      round)), so   ppr_<focal> - base_ppr_seats_of_<focal>   is the figure the report quotes.
  per-round file (--rounds-csv): deal, table (0 = focal table, 1 = baseline table), r (hand size),
      trump, upcard, seat (1 = first bidder .. 4 = dealer), phys (physical seat, focal = 0), player,
      bid, tricks, score.
  --games-csv: deal, table, score_phys0..3 (game totals), player_phys0..3.
All intervals: 1.96 * sample standard deviation (n-1) / sqrt(n), the unit being one game.
"""
import csv, gzip, math, os, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
LAD = ROOT + '/ext/ladder'
T1 = LAD + '/t1'
T2 = LAD + '/t2'
COM = ROOT + '/full/search_pooled'
NR = 15           # rounds per game


# ------------------------------------------------------------------ small helpers
def rd(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt', newline='') as f:
        r = csv.reader(f)
        hdr = next(r)
        rows = list(r)
    return hdr, rows


def mci(x):
    """mean, 95% half-width, n (game = unit)"""
    n = len(x)
    m = math.fsum(x) / n
    v = math.fsum((t - m) ** 2 for t in x) / (n - 1)
    return m, 1.96 * math.sqrt(v / n), n


def sd(x):
    n = len(x)
    m = math.fsum(x) / n
    return math.sqrt(math.fsum((t - m) ** 2 for t in x) / (n - 1))


def corr(x, y):
    n = len(x)
    mx, my = math.fsum(x) / n, math.fsum(y) / n
    sxy = math.fsum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = math.fsum((a - mx) ** 2 for a in x)
    syy = math.fsum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def fmt(t):
    return '%+.4f +- %.4f (n=%d)' % t


def pnorm2(z):
    """two-sided normal p-value"""
    return math.erfc(abs(z) / math.sqrt(2.0))


def chi2sf3(x):
    """survival function of chi-square with 3 degrees of freedom"""
    return math.erfc(math.sqrt(x / 2.0)) + math.sqrt(2.0 * x / math.pi) * math.exp(-x / 2.0)


NOK = [0, 0]      # [matches, mismatches] against the claimed figures


def check(label, mine, claim_m, claim_ci=None, claim_n=None, tol=0.0051):
    """print mine beside the claim; a claim is 'matched' if it equals mine after rounding to 2 decimals"""
    m, ci, n = mine
    ok = abs(m - claim_m) < tol and (claim_ci is None or abs(ci - claim_ci) < tol) and (claim_n is None or n == claim_n)
    NOK[0 if ok else 1] += 1
    c = '%+.2f' % claim_m + (' +- %.2f' % claim_ci if claim_ci is not None else '') + (' (n=%d)' % claim_n if claim_n is not None else '')
    print('  %-58s mine %s   claimed %-24s %s' % (label, fmt(mine), c, 'MATCH' if ok else '*** MISMATCH ***'))
    return ok


class G:
    """a per-game file with a baseline (one focal seat among three field players)"""

    def __init__(self, paths):
        if isinstance(paths, str):
            paths = [paths]
        self.focal = self.field = None
        self.rows = {}
        for p in paths:
            hdr, rows = rd(p)
            assert hdr[0] == 'deal' and hdr[1].startswith('ppr_') and hdr[4].startswith('ppr_'), (p, hdr)
            focal, field = hdr[1][4:], hdr[4][4:]
            assert hdr[2] == 'hit_' + focal and hdr[3] == 'win_' + focal and hdr[5] == 'hit_' + field
            assert hdr[7] == 'base_ppr_seats_of_' + focal and hdr[8] == 'base_ppr_seats_of_' + field, (p, hdr)
            assert hdr[9] == 'ppr_base' and hdr[10] == 'hit_base' and len(hdr) == 11, (p, hdr)
            assert self.focal in (None, focal) and self.field in (None, field), p
            self.focal, self.field = focal, field
            for row in rows:
                d = int(row[0])
                assert d not in self.rows, ('duplicate deal', p, d)
                self.rows[d] = [float(v) for v in row[1:]]
        self.deals = sorted(self.rows)
        assert self.deals == list(range(len(self.deals))), ('deal indices are not 0..n-1', paths)
        self.n = len(self.deals)

    def edge(self, n=None):          # focal minus the baseline player in the same chair, per game
        return [self.rows[d][0] - self.rows[d][6] for d in self.deals[:n]]

    def ppr(self, n=None):
        return [self.rows[d][0] for d in self.deals[:n]]

    def win(self, n=None):
        return [self.rows[d][2] for d in self.deals[:n]]

    def base(self, d):               # every baseline column of a game
        return tuple(self.rows[d][6:10])

    def basechair(self, n=None):
        return [self.rows[d][6] for d in self.deals[:n]]


def same_baseline(a, b, n):
    """number of games among the first n whose four baseline columns differ between two files"""
    return sum(1 for d in range(n) if a.base(d) != b.base(d))


# ====================================================================== inventory
print('REFEREE RECOMPUTATION OF ext/ladder  (referee.py)')
print('=' * 110)
print('\n[0] Files read')
t1 = {}
for K in (40, 80, 160):
    for s in (8101, 8102):
        t1[K, s] = G('%s/g_MCI%d_s%d.csv' % (T1, K, s))
        g = t1[K, s]
        print('  t1/g_MCI%d_s%d.csv: %d games, focal %s, field %s' % (K, s, g.n, g.focal, g.field))
        assert g.focal == 'MCI:%d' % K and g.field == 'H1'

# ====================================================================== claim 1
print('\n[1] CLAIM 1: one MCI:K seat among three H1, minus H1 in the same chair (per game), 1.96 SE over games')
claims1 = {(160, 8101): (7.34, 1.02, 250), (160, 8102): (7.10, 0.95, 250), (160, 0): (7.22, 0.69, 500),
           (80, 8101): (5.96, 0.77, 400), (80, 8102): (6.46, 0.80, 400), (80, 0): (6.21, 0.55, 800),
           (40, 8101): (5.65, 0.81, 400), (40, 8102): (5.23, 0.81, 400), (40, 0): (5.44, 0.57, 800)}
pool1 = {}
for K in (160, 80, 40):
    for s in (8101, 8102):
        check('MCI:%d seed %d' % (K, s), mci(t1[K, s].edge()), *claims1[K, s])
    pool1[K] = t1[K, 8101].edge() + t1[K, 8102].edge()
    check('MCI:%d pooled (games concatenated)' % K, mci(pool1[K]), *claims1[K, 0])
    # alternative pooling: stratified by seed (equal sizes here, so the mean is identical)
    a, b = t1[K, 8101].edge(), t1[K, 8102].edge()
    na, nb = len(a), len(b)
    ms = (na * mci(a)[0] + nb * mci(b)[0]) / (na + nb)
    ses = math.sqrt((na * sd(a)) ** 2 / na + (nb * sd(b)) ** 2 / nb) / (na + nb)
    print('      stratified by seed: %+.4f +- %.4f; lower 95%% limit %+.4f; one-sided 95%% lower limit %+.4f'
          % (ms, 1.96 * ses, ms - 1.96 * ses, ms - 1.645 * ses))
    w = t1[K, 8101].win() + t1[K, 8102].win()
    print('      games won (ties shared): %.1f%% +- %.1f; per seed %.1f%%, %.1f%%'
          % (100 * mci(w)[0], 100 * mci(w)[1], 100 * mci(t1[K, 8101].win())[0], 100 * mci(t1[K, 8102].win())[0]))
print('  between-seed difference of the K=160 gain: %+.3f, SE %.3f'
      % (mci(t1[160, 8101].edge())[0] - mci(t1[160, 8102].edge())[0],
         math.sqrt((mci(t1[160, 8101].edge())[1] / 1.96) ** 2 + (mci(t1[160, 8102].edge())[1] / 1.96) ** 2)))
print('  the simulator\'s own summary lines (t1/*.log, ppr_minus_baseline) for comparison:')
for K in (160, 80, 40):
    for s in (8101, 8102):
        for line in open('%s/MCI%d_s%d.log' % (T1, K, s)):
            if line.split()[:2] == ['MCI:%d' % K, 'ppr_minus_baseline']:
                print('      MCI%d_s%d.log: %s' % (K, s, ' '.join(line.split()[2:])))

# ====================================================================== claim 2
print('\n[2] CLAIM 2: paired doublings on common deals (game-by-game differences)')
print('  identical-deal check: the four baseline columns (all-H1 table) must agree game by game across K on one seed')
for s in (8101, 8102):
    for Ka, Kb in ((40, 80), (40, 160), (80, 160)):
        n = min(t1[Ka, s].n, t1[Kb, s].n)
        print('      seed %d, K=%d vs K=%d: %d common games, %d with different baseline columns'
              % (s, Ka, Kb, n, same_baseline(t1[Ka, s], t1[Kb, s], n)))
claims2 = {(40, 80): ((0.31, 0.68, 400), (1.23, 0.68, 400), (0.77, 0.48, 800)),
           (80, 160): ((1.53, 0.80, 250), (0.93, 0.82, 250), (1.23, 0.57, 500)),
           (40, 160): ((2.05, 0.75, 250), (1.64, 0.88, 250), (1.84, 0.58, 500))}
pd = {}
for Ka, Kb in ((40, 80), (80, 160), (40, 160)):
    allp = []
    for i, s in enumerate((8101, 8102)):
        n = min(t1[Ka, s].n, t1[Kb, s].n)
        a, b = t1[Ka, s].edge(n), t1[Kb, s].edge(n)
        d = [y - x for x, y in zip(a, b)]
        # same thing without the baseline (it cancels if the baselines are identical)
        d2 = [y - x for x, y in zip(t1[Ka, s].ppr(n), t1[Kb, s].ppr(n))]
        assert max(abs(u - v) for u, v in zip(d, d2)) < 2e-5
        pd[Ka, Kb, s] = d
        allp += d
        check('K=%d -> K=%d seed %d (paired)' % (Ka, Kb, s), mci(d), *claims2[Ka, Kb][i])
    pd[Ka, Kb, 0] = allp
    check('K=%d -> K=%d pooled (paired)' % (Ka, Kb), mci(allp), *claims2[Ka, Kb][2])
# second difference on the 500 games all three K played
sdiff = []
for s in (8101, 8102):
    a, b, c = t1[40, s].edge(250), t1[80, s].edge(250), t1[160, s].edge(250)
    sdiff += [(z - y) - (y - x) for x, y, z in zip(a, b, c)]
check('(K160-K80)-(K80-K40) on the 500 common games', mci(sdiff), 0.61, 1.02, 500)
inc1, inc2 = [], []
for s in (8101, 8102):
    a, b, c = t1[40, s].edge(250), t1[80, s].edge(250), t1[160, s].edge(250)
    inc1 += [y - x for x, y in zip(a, b)]
    inc2 += [z - y for y, z in zip(b, c)]
print('  on those 500 games: K40->80 %s; K80->160 %s; correlation of the two increments game by game %.3f'
      % (fmt(mci(inc1)), fmt(mci(inc2)), corr(inc1, inc2)))
print('  what pairing buys: sd of the per-game edge K=80 %.2f, K=160 %.2f; sd of the paired difference %.2f; '
      'correlation of the K=80 and K=160 edges %.3f'
      % (sd(t1[80, 8101].edge(250) + t1[80, 8102].edge(250)), sd(pool1[160]), sd(pd[80, 160, 0]),
         corr(t1[80, 8101].edge(250) + t1[80, 8102].edge(250), pool1[160])))
m4080 = mci(pd[40, 80, 8101])[0] - mci(pd[40, 80, 8102])[0]
se4080 = math.sqrt((mci(pd[40, 80, 8101])[1] / 1.96) ** 2 + (mci(pd[40, 80, 8102])[1] / 1.96) ** 2)
print('  K40->80, seed 8101 minus seed 8102: %+.3f, SE %.3f, z = %.2f' % (m4080, se4080, m4080 / se4080))

# ---- committed points of the curve (Section 4.1/4.2 rows marked "committed"), needed for conclusion (b)
print('\n[2b] Committed files of full/search_pooled (the K <= 40 part of the curve)')
com = {(5, 1001): G(COM + '/seed1001/g_E2_MCI5_vs_3H1.csv'), (5, 7102): G(COM + '/fresh/g_MCI5.csv'),
       (5, 7103): G(COM + '/fresh/g_MCI5_on7103.csv'),
       (10, 1001): G(COM + '/seed1001/g_E2_MCI10_vs_3H1.csv'), (10, 7103): G(COM + '/fresh/g_MCI10.csv'),
       (20, 1001): G(COM + '/seed1001/g_E2_MCI20_vs_3H1.csv'), (20, 7104): G(COM + '/fresh/g_MCI20.csv'),
       (40, 1001): G(COM + '/seed1001/g_E2_MCI40_vs_3H1.csv'), (40, 7105): G(COM + '/fresh/g_MCI40.csv')}
cl = {5: (0.72, 0.22, 6000), 10: (2.38, 0.22, 6000), 20: (4.02, 0.29, 3000), 40: (5.33, 0.44, 1300)}
compool = {}
for K in (5, 10, 20, 40):
    x = []
    for (k, s), g in sorted(com.items()):
        if k == K:
            x += g.edge()
    compool[K] = x
    check('committed MCI:%d pooled' % K, mci(x), *cl[K])
p510 = [b - a for a, b in zip(com[5, 1001].edge(1500), com[10, 1001].edge(1500))] + \
       [b - a for a, b in zip(com[5, 7103].edge(3000), com[10, 7103].edge(3000))]
p1020 = [b - a for a, b in zip(com[10, 1001].edge(1000), com[20, 1001].edge(1000))]
p2040 = [b - a for a, b in zip(com[20, 1001].edge(300), com[40, 1001].edge(300))]
check('committed K=5 -> 10 paired', mci(p510), 1.70, 0.25, 4500)
check('committed K=10 -> 20 paired', mci(p1020), 1.58, 0.49, 1000)
check('committed K=20 -> 40 paired', mci(p2040), 1.11, 0.91, 300)
print('      committed identical-deal checks: K5 vs K10 seed 1001: %d of 1500 games differ in the baseline; '
      'seed 7103: %d of 3000; K10 vs K20 seed 1001: %d of 1000; K20 vs K40 seed 1001: %d of 300'
      % (same_baseline(com[5, 1001], com[10, 1001], 1500), same_baseline(com[5, 7103], com[10, 7103], 3000),
         same_baseline(com[10, 1001], com[20, 1001], 1000), same_baseline(com[20, 1001], com[40, 1001], 300)))
# unpaired view of the whole curve (independent deal sets only: committed K<=20 against fresh K>=40)
print('  concavity ("bent"): gain per doubling below K=20 against gain per doubling from 40 to 160')
lo = mci(p510)
hi = mci(pd[40, 160, 0])
hi_per = (hi[0] / 2, hi[1] / 2)
for nm, a in (('5->10 (4500 committed games)', mci(p510)), ('10->20 (1000 committed games)', mci(p1020))):
    dlt = a[0] - hi_per[0]
    se = math.sqrt((a[1] / 1.96) ** 2 + (hi_per[1] / 1.96) ** 2)
    print('      %s %+.3f +- %.3f  minus  (40->160)/2 %+.3f +- %.3f  =  %+.3f +- %.3f, z = %.2f, two-sided p = %.4f'
          % (nm, a[0], a[1], hi_per[0], hi_per[1], dlt, 1.96 * se, dlt / se, pnorm2(dlt / se)))
for nm, a in (('5->10', mci(p510)), ('10->20', mci(p1020))):
    b = mci(pd[80, 160, 0])
    dlt = a[0] - b[0]
    se = math.sqrt((a[1] / 1.96) ** 2 + (b[1] / 1.96) ** 2)
    print('      %s minus the last doubling 80->160 alone: %+.3f +- %.3f, z = %.2f, p = %.3f' % (nm, dlt, 1.96 * se, dlt / se, pnorm2(dlt / se)))
    b = mci(pd[40, 80, 0])
    dlt = a[0] - b[0]
    se = math.sqrt((a[1] / 1.96) ** 2 + (b[1] / 1.96) ** 2)
    print('      %s minus 40->80 alone: %+.3f +- %.3f, z = %.2f, p = %.4f' % (nm, dlt, 1.96 * se, dlt / se, pnorm2(dlt / se)))
z = mci(pd[80, 160, 0])
print('  "not flattened": last doubling z = %.2f, two-sided p = %.1e; 40->80 z = %.2f, p = %.1e'
      % (z[0] / (z[1] / 1.96), pnorm2(z[0] / (z[1] / 1.96)), mci(pd[40, 80, 0])[0] / (mci(pd[40, 80, 0])[1] / 1.96),
         pnorm2(mci(pd[40, 80, 0])[0] / (mci(pd[40, 80, 0])[1] / 1.96))))
f40 = mci(pool1[40]); c40 = mci(compool[40])
print('  fresh K=40 (%+.3f +- %.3f) against committed K=40 (%+.3f +- %.3f): difference %+.3f, SE %.3f'
      % (f40[0], f40[1], c40[0], c40[1], f40[0] - c40[0], math.sqrt((f40[1] / 1.96) ** 2 + (c40[1] / 1.96) ** 2)))

# ====================================================================== claim 6 (per-round files)
print('\n[6] CLAIM 6: by bidding position and by hand size, from the raw per-round files t1/rounds_*.csv.gz')


def load_rounds(K, s):
    """returns per game: list over r=1..15 of (seat, focal_score, base_score) and consistency counters"""
    hdr, rows = rd('%s/rounds_MCI%d_s%d.csv.gz' % (T1, K, s))
    assert hdr == ['deal', 'table', 'r', 'trump', 'upcard', 'seat', 'phys', 'player', 'bid', 'tricks', 'score'], hdr
    foc, bas, deck, btab = {}, {}, {}, {}
    for row in rows:
        d, tab, r, seat, ph = int(row[0]), int(row[1]), int(row[2]), int(row[5]), int(row[6])
        key = (d, r)
        tu = (row[3], row[4])
        if tab == 0:
            assert deck.setdefault(key, tu) == tu
        else:
            assert deck.get(key) == tu, ('trump/upcard differ between the two tables', K, s, key)
            btab[d, r, seat] = (ph, row[7], int(row[8]), int(row[9]), int(row[10]))
            assert row[7] == 'H1'
        if ph == 0:
            if tab == 0:
                assert row[7] == 'MCI:%d' % K
                foc[key] = (seat, int(row[10]))
            else:
                bas[key] = (seat, int(row[10]))
        elif tab == 0:
            assert row[7] == 'H1'
        # score rule: 20 + 10*tricks if the bid is made, else -10 per trick of difference
        b, w, sc = int(row[8]), int(row[9]), int(row[10])
        assert sc == (20 + 10 * w if b == w else -10 * abs(b - w)), row
    ng = 1 + max(d for d, r in foc)
    out = []
    for d in range(ng):
        g = []
        for r in range(1, NR + 1):
            assert foc[d, r][0] == bas[d, r][0], 'focal and baseline player are not in the same bidding position'
            # physical seat 0 in round r of game d: dealer = (d + r - 1) mod 4, seat = (0 - dealer - 1) mod 4 + 1
            assert foc[d, r][0] == (-(d + r - 1) - 1) % 4 + 1
            g.append((foc[d, r][0], foc[d, r][1], bas[d, r][1]))
        out.append(g)
    return out, deck, btab


rounds = {}
for K in (40, 80, 160):
    for s in (8101, 8102):
        rounds[K, s] = load_rounds(K, s)
        rr, g = rounds[K, s][0], t1[K, s]
        assert len(rr) == g.n
        bad = sum(1 for d in range(g.n) if abs(sum(x[1] for x in rr[d]) / NR - g.rows[d][0]) > 6e-6
                  or abs(sum(x[2] for x in rr[d]) / NR - g.rows[d][6]) > 6e-6)
        print('  rounds_MCI%d_s%d: %d games; per-round sums against the per-game file: %d games disagree'
              % (K, s, len(rr), bad))
print('  identical-deal check on the per-round level (trump, upcard of every round; every bid, trick count and score')
print('  of all four seats of the all-H1 table), across K on one seed:')
for s in (8101, 8102):
    for Ka, Kb in ((40, 80), (80, 160)):
        n = min(t1[Ka, s].n, t1[Kb, s].n)
        da, db = rounds[Ka, s][1], rounds[Kb, s][1]
        ba, bb = rounds[Ka, s][2], rounds[Kb, s][2]
        nd = sum(1 for d in range(n) for r in range(1, NR + 1) if da[d, r] != db[d, r])
        nb = sum(1 for d in range(n) for r in range(1, NR + 1) for st in range(1, 5) if ba[d, r, st] != bb[d, r, st])
        print('      seed %d, K=%d vs K=%d, %d games: %d of %d rounds differ in trump/upcard, %d of %d baseline seat-rounds differ'
              % (s, Ka, Kb, n, nd, n * NR, nb, n * NR * 4))


def cluster_ratio(games, sel):
    """mean of (focal - base) over the rounds selected by sel(seat, r); SE clustered by game (linearised ratio).
    returns mean, 95% half-width, number of rounds, naive half-width (rounds treated as independent)"""
    S, N, vals = [], [], []
    for g in games:
        v = [f - b for r, (seat, f, b) in enumerate(g, 1) if sel(seat, r)]
        S.append(sum(v)); N.append(len(v)); vals += v
    Gn, Nt = len(games), sum(N)
    m = sum(S) / Nt
    var = Gn / (Gn - 1.0) * math.fsum((s_ - m * n_) ** 2 for s_, n_ in zip(S, N)) / Nt ** 2
    naive = 1.96 * sd(vals) / math.sqrt(len(vals))
    return m, 1.96 * math.sqrt(var), Nt, naive


claims6p = {40: ((4.51, 1.12), (5.87, 1.14), (5.77, 1.09), (5.61, 1.14)),
            80: ((5.22, 1.12), (6.75, 1.15), (6.62, 1.10), (6.24, 1.08)),
            160: ((6.37, 1.38), (8.08, 1.42), (7.72, 1.37), (6.72, 1.38))}
allg = {}
for K in (40, 80, 160):
    allg[K] = rounds[K, 8101][0] + rounds[K, 8102][0]
    for p in (1, 2, 3, 4):
        m, ci, n, naive = cluster_ratio(allg[K], lambda seat, r, p=p: seat == p)
        ok = check('K=%d position %d (clustered by game)' % (K, p), (m, ci, n), *claims6p[K][p - 1])
        print('      rounds treated as independent would give +- %.4f' % naive)
claims6h = (((1, 3), 0.95, 0.59), ((4, 7), 3.82, 1.03), ((8, 11), 8.36, 1.49), ((12, 14), 13.28, 2.03), ((15, 15), 16.90, 3.56))
for (lo_, hi_), cm, cc in claims6h:
    m, ci, n, naive = cluster_ratio(allg[160], lambda seat, r, lo_=lo_, hi_=hi_: lo_ <= r <= hi_)
    check('K=160 hand size %d to %d (clustered by game)' % (lo_, hi_), (m, ci, n), cm, cc)
    print('      rounds treated as independent would give +- %.4f' % naive)
# intra-game dependence: game-level variance of the edge against the sum of per-round variances
for K in (160,):
    tot = [sum(f - b for _, f, b in g) / NR for g in allg[K]]
    vr = sum(sd([g[r][1] - g[r][2] for g in allg[K]]) ** 2 for r in range(NR)) / NR ** 2
    print('  K=%d: variance of the per-game edge %.3f; sum of per-round variances / 15^2 = %.3f (ratio %.3f; 1 = rounds independent)'
          % (K, sd(tot) ** 2, vr, sd(tot) ** 2 / vr))


# ---- tests of the position effect at K = 160 (conclusion d)
def position_tests(games, label):
    Gn = len(games)
    m, Np, infl = [], [], []
    for p in (1, 2, 3, 4):
        S = [sum(f - b for seat, f, b in g if seat == p) for g in games]
        N = [sum(1 for seat, f, b in g if seat == p) for g in games]
        mp = sum(S) / sum(N)
        m.append(mp); Np.append(sum(N))
        infl.append([(s_ - mp * n_) / sum(N) for s_, n_ in zip(S, N)])
    V = [[Gn / (Gn - 1.0) * math.fsum(a * b for a, b in zip(infl[i], infl[j])) for j in range(4)] for i in range(4)]
    # contrasts: position i minus position 4, i = 1..3
    c = [m[i] - m[3] for i in range(3)]
    W = [[V[i][j] - V[i][3] - V[3][j] + V[3][3] for j in range(3)] for i in range(3)]
    det = (W[0][0] * (W[1][1] * W[2][2] - W[1][2] * W[2][1]) - W[0][1] * (W[1][0] * W[2][2] - W[1][2] * W[2][0])
           + W[0][2] * (W[1][0] * W[2][1] - W[1][1] * W[2][0]))
    inv = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            a = [[W[x][y] for y in range(3) if y != i] for x in range(3) if x != j]
            inv[i][j] = (-1) ** (i + j) * (a[0][0] * a[1][1] - a[0][1] * a[1][0]) / det
    wald = sum(c[i] * inv[i][j] * c[j] for i in range(3) for j in range(3))
    print('  %s: positions %s; omnibus Wald test of equal gains, chi2(3) = %.2f, p = %.3f'
          % (label, ', '.join('%+.2f' % x for x in m), wald, chi2sf3(wald)))
    # position 1 against the mean of the other three
    w = [1.0, -1 / 3.0, -1 / 3.0, -1 / 3.0]
    est = sum(w[i] * m[i] for i in range(4))
    se = math.sqrt(sum(w[i] * w[j] * V[i][j] for i in range(4) for j in range(4)))
    print('      position 1 minus mean of positions 2-4: %+.3f +- %.3f, z = %.2f, p = %.3f (p not corrected for choosing the contrast after seeing the data)'
          % (est, 1.96 * se, est / se, pnorm2(est / se)))
    w = [0.5, -0.5, -0.5, 0.5]
    est = sum(w[i] * m[i] for i in range(4))
    se = math.sqrt(sum(w[i] * w[j] * V[i][j] for i in range(4) for j in range(4)))
    print('      (positions 1 and 4) minus (positions 2 and 3): %+.3f +- %.3f, z = %.2f, p = %.3f' % (2 * est, 2 * 1.96 * se, est / se, pnorm2(est / se)))
    print('      largest correlation between two position estimates: %.3f'
          % max(abs(V[i][j]) / math.sqrt(V[i][i] * V[j][j]) for i in range(4) for j in range(4) if i != j))


position_tests(allg[160], 'K=160, 500 games')
position_tests(allg[80], 'K=80, 800 games')
position_tests(allg[40], 'K=40, 800 games')
# the report's side remark "H1 itself scored 22.1 +- 1.0 in position 1 in this 800-game sample"
bgames = [[(seat, b, 0.0) for seat, f, b in g] for g in allg[40]]
b1 = cluster_ratio(bgames, lambda seat, r: seat == 1)
check('H1 (baseline, focal chair) in position 1, 800 games; clustered by game', (b1[0], b1[1], b1[2]), 22.1, 1.0, tol=0.051)
print('      the same with rounds treated as independent: +- %.4f' % b1[3])
# games per value of (game index mod 4), which fixes which hand sizes meet which position
print('  K=160 games by (game index mod 4), both seeds: %s' % [sum(1 for s in (8101, 8102) for d in range(250) if d % 4 == q) for q in range(4)])

# ====================================================================== claim 3
print('\n[3] CLAIM 3: heuristics, 10,000 games per seed (H1@2 = H1 code with table set 2)')
heur = {}
for v in ('h2', 'c', 'h2e', 'ce'):
    for s in (9201, 9202):
        heur[v, 'in', s] = G('%s/g_%s_vs_3H1_s%d.csv.gz' % (T2, v, s))      # variant among three H1
        heur[v, 'out', s] = G('%s/g_H1_vs_3%s_s%d.csv.gz' % (T2, v, s))     # H1 among three of the variant
        a, b = heur[v, 'in', s], heur[v, 'out', s]
        assert (a.focal, a.field, b.focal, b.field) == ('H1@2', 'H1', 'H1', 'H1@2') and a.n == b.n == 10000
claims3 = {('h2', 'in'): ((-0.10, 0.13), (-0.12, 0.12), (-0.11, 0.09)), ('h2', 'out'): ((0.11, 0.13), (0.15, 0.12), (0.13, 0.09)),
           ('c', 'in'): ((-0.03, 0.08), (-0.09, 0.08), (-0.06, 0.06)), ('c', 'out'): ((0.01, 0.08), (0.07, 0.08), (0.04, 0.06)),
           ('h2e', 'in'): ((-0.21, 0.13), (-0.24, 0.13), (-0.22, 0.09)), ('h2e', 'out'): ((0.31, 0.13), (0.31, 0.13), (0.31, 0.09)),
           ('ce', 'in'): ((-0.11, 0.09), (-0.17, 0.09), (-0.14, 0.06)), ('ce', 'out'): ((0.10, 0.09), (0.18, 0.09), (0.14, 0.06))}
NM = {'h2': 'H2', 'c': 'C', 'h2e': 'H2e', 'ce': 'Ce'}
for v in ('h2', 'c', 'h2e', 'ce'):
    for d in ('in', 'out'):
        lab = ('%s among three H1' if d == 'in' else 'H1 among three %s') % NM[v]
        x = []
        for i, s in enumerate((9201, 9202)):
            e = heur[v, d, s].edge()
            x += e
            check('%s, seed %d' % (lab, s), mci(e), *claims3[v, d][i], claim_n=10000)
        check('%s, pooled' % lab, mci(x), *claims3[v, d][2], claim_n=20000)
        if v == 'h2':
            m = mci(x)
            print('      z = %.2f, two-sided p = %.4f' % (m[0] / (m[1] / 1.96), pnorm2(m[0] / (m[1] / 1.96))))
# all-H1 baseline of "X among three H1" must be the same table for every X on one seed (same deals)
for s in (9201, 9202):
    print('  seed %d: all-H1 baseline tables of the h2/c/h2e/ce tournaments: games that differ from the h2 file: %s'
          % (s, [same_baseline(heur['h2', 'in', s], heur[v, 'in', s], 10000) for v in ('c', 'h2e', 'ce')]))
# all-H2 table against all-H1 table on the same deals (report: four H2 score 0.25 +- 0.06 less)
x = []
for s in (9201, 9202):
    a, b = heur['h2', 'in', s], heur['h2', 'out', s]
    x += [b.rows[d][8] - a.rows[d][8] for d in range(10000)]
check('four H2 minus four H1 per player, same deals', mci(x), -0.25, 0.06, 20000)
x = []
for s in (9201, 9202):
    a, b = heur['c', 'in', s], heur['c', 'out', s]
    x += [b.rows[d][8] - a.rows[d][8] for d in range(10000)]
check('four C minus four H1 per player, same deals', mci(x), -0.03, 0.05, 20000)
# the two directions use the same deals: dependence between the two H2 contrasts
a = heur['h2', 'in', 9201].edge() + heur['h2', 'in', 9202].edge()
b = heur['h2', 'out', 9201].edge() + heur['h2', 'out', 9202].edge()
print('  correlation game by game between "H2 among H1" and "H1 among H2" edges (same deals): %.3f' % corr(a, b))
dd = [u - v for u, v in zip(b, a)]
print('  (H1 among H2) minus (H2 among H1), paired: %s' % fmt(mci(dd)))

# ====================================================================== claim 4
print('\n[4] CLAIM 4: search edge over its own model population, generation 1 (committed) against generation 2')


def chunks(tag, s, n):
    return G(['%s/g_%s_s%d_c%d.csv' % (T2, tag, s, c) for c in range(n)])


g2 = {(10, 1001): chunks('MCI10g2_vs_3H2', 1001, 3), (10, 7103): chunks('MCI10g2_vs_3H2', 7103, 3),
      (20, 1001): chunks('MCI20g2_vs_3H2', 1001, 2), (20, 7104): chunks('MCI20g2_vs_3H2', 7104, 2)}
g2h1 = {(10, 1001): chunks('MCI10g2_vs_3H1', 1001, 3), (10, 7103): chunks('MCI10g2_vs_3H1', 7103, 3),
        (20, 1001): chunks('MCI20g2_vs_3H1', 1001, 2), (20, 7104): chunks('MCI20g2_vs_3H1', 7104, 2)}
g1h2 = {(10, 1001): chunks('MCI10g1_vs_3H2', 1001, 2), (10, 7103): chunks('MCI10g1_vs_3H2', 7103, 2)}
gc = {(10, 1001): chunks('MCI10gc_vs_3C', 1001, 2), (10, 7103): chunks('MCI10gc_vs_3C', 7103, 2)}
for (K, s), g in sorted(g2.items()):
    assert (g.focal, g.field) == ('MCI:%d@2' % K, 'H1@2') and g.n == (1500 if K == 10 else 1000)
    h = g2h1[K, s]
    assert (h.focal, h.field) == ('MCI:%d@2' % K, 'H1') and h.n == g.n
print('  identical-deal checks:')
for (K, s), h in sorted(g2h1.items()):
    print('      K=%d seed %d: all-H1 baseline of "MCI:K(H2) among three H1" against the committed generation-1 file: %d of %d games differ'
          % (K, s, same_baseline(h, com[K, s], h.n), h.n))
print('      all-H2 baseline, seed 1001: K=10 file against K=20 file: %d of 1000 games differ; against "MCI:10(H1) among three H2": %d of 1000'
      % (same_baseline(g2[10, 1001], g2[20, 1001], 1000), same_baseline(g2[10, 1001], g1h2[10, 1001], 1000)))
print('      all-H2 baseline, seed 7103: K=10 file against "MCI:10(H1) among three H2": %d of 1000 games differ'
      % same_baseline(g2[10, 7103], g1h2[10, 7103], 1000))
for s in (9201,):
    pass
claims4 = {(10, 1001): ((1.97, 0.42), (2.47, 0.41), (0.50, 0.56)), (10, 7103): ((2.51, 0.44), (2.56, 0.42), (0.05, 0.57)),
           (10, 0): ((2.24, 0.30), (2.52, 0.29), (0.28, 0.40)),
           (20, 1001): ((3.59, 0.50), (4.48, 0.51), (0.89, 0.69)), (20, 7104): ((4.52, 0.50), (4.03, 0.51), (-0.49, 0.68)),
           (20, 0): ((4.06, 0.36), (4.26, 0.36), (0.20, 0.48))}
gen = {}
for K, seeds in ((10, (1001, 7103)), (20, (1001, 7104))):
    A, B, D = [], [], []
    for s in seeds:
        n = g2[K, s].n
        a, b = com[K, s].edge(n), g2[K, s].edge(n)
        d = [y - x for x, y in zip(a, b)]
        A += a; B += b; D += d
        check('K=%d seed %d generation 1 (committed, first %d games)' % (K, s, n), mci(a), *claims4[K, s][0], claim_n=n)
        check('K=%d seed %d generation 2' % (K, s), mci(b), *claims4[K, s][1], claim_n=n)
        check('K=%d seed %d generation 2 minus 1 (paired)' % (K, s), mci(d), *claims4[K, s][2], claim_n=n)
    gen[K] = (A, B, D)
    check('K=%d pooled generation 1' % K, mci(A), *claims4[K, 0][0], claim_n=len(A))
    check('K=%d pooled generation 2' % K, mci(B), *claims4[K, 0][1], claim_n=len(B))
    check('K=%d pooled generation 2 minus 1 (paired)' % K, mci(D), *claims4[K, 0][2], claim_n=len(D))
    un = 1.96 * math.sqrt((mci(A)[1] / 1.96) ** 2 + (mci(B)[1] / 1.96) ** 2)
    m = mci(D)
    print('      correlation of the two edges game by game %.3f; unpaired half-width would be %.3f; lower 95%% limit %+.3f; '
          'one-sided 95%% lower limit %+.3f; as a share of the generation-1 edge %.0f%%'
          % (corr(A, B), un, m[0] - m[1], m[0] - 1.645 * m[1] / 1.96, 100 * (m[0] - m[1]) / mci(A)[0]))
# K=10 and K=20 share the first 1000 deals of seed 1001
d10 = [y - x for x, y in zip(com[10, 1001].edge(1000), g2[10, 1001].edge(1000))]
d20 = [y - x for x, y in zip(com[20, 1001].edge(1000), g2[20, 1001].edge(1000))]
print('  seed 1001, first 1000 games, K=10 difference %s, K=20 difference %s; correlation game by game %.3f'
      % (fmt(mci(d10)), fmt(mci(d20)), corr(d10, d20)))
print('  seed 1001 baselines: H1 in the focal chair (all-H1 table) %s; H2 in the focal chair (all-H2 table) %s'
      % ('%.3f' % mci(com[10, 1001].basechair(1500))[0], '%.3f' % mci(g2[10, 1001].basechair(1500))[0]))
# the committed generation-1 files have more games than were used; the full committed samples:
print('  full committed generation-1 samples (not only the games paired here): K=10 seed 1001 %s, seed 7103 %s; K=20 seed 7104 %s'
      % (fmt(mci(com[10, 1001].edge())), fmt(mci(com[10, 7103].edge())), fmt(mci(com[20, 7104].edge()))))
# without seed 1001 (the report's own sensitivity)
check('K=10 difference without seed 1001', mci([y - x for x, y in zip(com[10, 7103].edge(1500), g2[10, 7103].edge(1500))]), 0.05, 0.57)
check('K=20 difference without seed 1001', mci([y - x for x, y in zip(com[20, 7104].edge(1000), g2[20, 7104].edge(1000))]), -0.49, 0.68)
# control C
xc = gc[10, 1001].edge() + gc[10, 7103].edge()
check('control: MCI:10(C) among three C', mci(xc), 2.09, 0.38, 2000)
x1 = com[10, 1001].edge(1000) + com[10, 7103].edge(1000)
check('control minus generation 1, same games', mci([a - b for a, b in zip(xc, x1)]), -0.22, 0.47, 2000)
x2 = g2[10, 1001].edge(1000) + g2[10, 7103].edge(1000)
check('generation 2 minus control, same games', mci([a - b for a, b in zip(x2, xc)]), 0.46, 0.51, 2000)
# Section 5.4 and cross-table cells that use these files
claims54 = {(10, 1001): ((1.56, 0.41), (-0.41, 0.41)), (10, 7103): ((2.27, 0.43), (-0.25, 0.42)), (10, 0): ((1.91, 0.30), (-0.33, 0.29)),
            (20, 1001): ((3.07, 0.52), (-0.52, 0.50)), (20, 7104): ((4.46, 0.51), (-0.06, 0.47)), (20, 0): ((3.76, 0.36), (-0.29, 0.34))}
for K, seeds in ((10, (1001, 7103)), (20, (1001, 7104))):
    A, D = [], []
    for s in seeds:
        n = g2h1[K, s].n
        a = g2h1[K, s].edge(n)
        d = [x - y for x, y in zip(a, com[K, s].edge(n))]
        A += a; D += d
        check('MCI:%d(H2) among three H1, seed %d' % (K, s), mci(a), *claims54[K, s][0], claim_n=n)
        check('  minus MCI:%d(H1), same deals and opponents, seed %d' % (K, s), mci(d), *claims54[K, s][1], claim_n=n)
    check('MCI:%d(H2) among three H1, pooled' % K, mci(A), *claims54[K, 0][0], claim_n=len(A))
    check('  minus MCI:%d(H1), pooled' % K, mci(D), *claims54[K, 0][1], claim_n=len(D))
x = g1h2[10, 1001].edge() + g1h2[10, 7103].edge()
check('MCI:10(H1) among three H2', mci(x), 2.39, 0.37, 2000)
check('MCI:10(H2) minus MCI:10(H1) among three H2', mci([a - b for a, b in zip(x2, x)]), 0.16, 0.35, 2000)

# ====================================================================== claim 5
print('\n[5] CLAIM 5: one seat among three MCI:10; the field\'s own player from an all-MCI:10 run on the same seed')


def self_ppr(paths, n):
    out = {}
    for p in paths:
        hdr, rows = rd(p)
        assert hdr[:6] == ['deal', 'table', 'score_phys0', 'score_phys1', 'score_phys2', 'score_phys3'], hdr
        for row in rows:
            assert row[1] == '0' and row[6:] == ['MCI:10'] * 4, row
            d = int(row[0])
            assert d not in out
            out[d] = [int(v) / float(NR) for v in row[2:6]]
    assert sorted(out)[:n] == list(range(n)), paths
    return out


selfp = {1003: self_ppr([ROOT + '/full/mc_selfplay_games.csv'], 400),
         7203: self_ppr(['%s/games_MCI10g1_self_s7203_c%d.csv' % (T2, c) for c in (0, 1)], 400)}
print('  all-MCI:10 runs: seed 1003 from full/mc_selfplay_games.csv (%d games, first 400 used), seed 7203 from t2 (%d games)'
      % (len(selfp[1003]), len(selfp[7203])))


def gsp(tag, s):
    out = {}
    foc = None
    for c in (0, 1):
        hdr, rows = rd('%s/gsp_%s_s%d_c%d.csv' % (T2, tag, s, c))
        assert hdr[0] == 'deal' and hdr[4] == 'ppr_MCI:10' and len(hdr) == 7, hdr
        foc = hdr[1][4:]
        for row in rows:
            d = int(row[0]); assert d not in out
            out[d] = (float(row[1]), float(row[4]))
    assert sorted(out) == list(range(400))
    return foc, out


claims5 = {'H1': ('H1', (-0.76, 0.84), (-0.64, 0.82), (-0.70, 0.59)),
           'H2': ('H1@2', (-0.53, 0.92), (-0.71, 0.87), (-0.62, 0.63)),
           'MCI10g2': ('MCI:10@2', (-0.78, 0.82), (-0.81, 0.78), (-0.79, 0.57)),
           'MCI20g2': ('MCI:20@2', (0.83, 0.87), (0.88, 0.82), (0.86, 0.60))}
f5 = {}
for tag in ('H1', 'H2', 'MCI10g2', 'MCI20g2'):
    x = []
    for i, s in enumerate((1003, 7203)):
        foc, g = gsp(tag + '_vs_3MCI10g1', s)
        assert foc == claims5[tag][0], (foc, tag)
        e = [g[d][0] - selfp[s][d][0] for d in range(400)]
        f5[tag, s] = e
        x += e
        check('%s among three MCI:10, seed %d' % (foc, s), mci(e), *claims5[tag][1 + i], claim_n=400)
    f5[tag, 0] = x
    check('%s among three MCI:10, pooled' % claims5[tag][0], mci(x), *claims5[tag][3], claim_n=800)
    m = mci(x); z = m[0] / (m[1] / 1.96)
    print('      z = %.2f, two-sided p = %.4f; Bonferroni for the four exploiters tried against this field: p = %.4f; '
          'lower limit %+.3f unadjusted, %+.3f with the four-way adjustment (z = 2.498)'
          % (z, pnorm2(z), min(1.0, 4 * pnorm2(z)), m[0] - m[1], m[0] - 2.498 * m[1] / 1.96))
# the committed figure for H1 among three MCI:10 (seed 1003, 800 games): -0.94 +- 0.61
hdr, rows = rd(ROOT + '/full/h1_among_mc.csv')
print('  committed: %s' % rows[0])
# unpaired opponents: do the three MCI:10 opponents use the same policy in both runs? yes by construction; the
# pairing is on deals and random-number streams only.  Paired contrasts quoted in Section 6:
check('H2 minus H1 among three MCI:10 (paired)', mci([a - b for a, b in zip(f5['H2', 0], f5['H1', 0])]), 0.08, 0.57, 800)
check('MCI:10(H2) minus H2 among three MCI:10 (paired)', mci([a - b for a, b in zip(f5['MCI10g2', 0], f5['H2', 0])]), -0.17, 0.62, 800)
check('MCI:20(H2) minus MCI:10(H2) among three MCI:10 (paired)', mci([a - b for a, b in zip(f5['MCI20g2', 0], f5['MCI10g2', 0])]), 1.65, 0.60, 800)
print('  correlation game by game between the focal score and the all-MCI:10 score in the same chair (what the pairing buys): %s'
      % ', '.join('%s %.2f' % (t, corr([gsp(t + '_vs_3MCI10g1', s)[1][d][0] for s in (1003, 7203) for d in range(400)],
                                        [selfp[s][d][0] for s in (1003, 7203) for d in range(400)])) for t in ('H1', 'MCI20g2')))

# ====================================================================== referee's own robustness analyses
print('\n[R] REFEREE ANALYSES THAT ARE NOT IN THE REPORT')
import random

# R1: normal approximation of claim 1 (bootstrap over games, stratified by seed)
rng = random.Random(20261214)
a, b = t1[160, 8101].edge(), t1[160, 8102].edge()
bs = []
for _ in range(4000):
    bs.append((math.fsum(rng.choices(a, k=len(a))) + math.fsum(rng.choices(b, k=len(b)))) / (len(a) + len(b)))
bs.sort()
x = pool1[160]
m3 = math.fsum((t - mci(x)[0]) ** 3 for t in x) / len(x) / sd(x) ** 3
print('  R1 K=160 gain: bootstrap (4000 resamples of games within seed) 2.5%%, 5%%, 97.5%% points: %+.3f, %+.3f, %+.3f; '
      'skewness of the per-game edge %.2f; per-game sd %.2f' % (bs[99], bs[199], bs[3899], m3, sd(x)))

# R2: control variate.  The long-run score of H1 in an all-H1 table by hand size and bidding position is known from
# 100,000 committed self-play games (full/position.csv, seed 101).  The all-H1 baseline table of Task 1 is such a
# table, so (baseline score - long-run mean) has expectation zero and measures the luck of the sampled deals.
mu, muci = {}, {}
hdr, rows = rd(ROOT + '/full/position.csv')
for row in rows:
    if row[0] == 'H1' and row[1].isdigit():
        mu[int(row[1]), int(row[2])] = float(row[4]); muci[int(row[1]), int(row[2])] = float(row[5])
assert len(mu) == 60
print('  R2 long-run H1 self-play score by position (full/position.csv, 100,000 games, mean over hand sizes): %s; all %.3f'
      % (', '.join('%.2f' % (sum(mu[r, p] for r in range(1, 16)) / 15) for p in (1, 2, 3, 4)), sum(mu.values()) / 60))
# cross-check against the ladder agent's own 20,000-game table (seed 8101)
hdr, rows = rd(LAD + '/validation/poscheck_pos.csv')
chi = 0.0; pc = {}
for row in rows:
    r, st, cnt, ssum, ssq = int(row[2]), int(row[3]), float(row[4]), float(row[5]), float(row[6])
    mean = ssum / cnt; se = math.sqrt((ssq / cnt - mean ** 2) / cnt)
    pc[r, st] = mean
    chi += ((mean - mu[r, st]) / math.sqrt(se ** 2 + (muci[r, st] / 1.96) ** 2)) ** 2
print('     agent\'s validation/poscheck_pos.csv (20,000 games, seed 8101) by position: %s; chi-square against the committed table over 60 cells = %.1f'
      % (', '.join('%.2f' % (sum(pc[r, p] for r in range(1, 16)) / 15) for p in (1, 2, 3, 4)), chi))


def cv(games, label):
    D, B = [], []
    for g in games:
        for r, (seat, f, bsc) in enumerate(g, 1):
            D.append(f - bsc); B.append(bsc - mu[r, seat])
    n = len(D); mD, mB = math.fsum(D) / n, math.fsum(B) / n
    beta = math.fsum((d - mD) * (q - mB) for d, q in zip(D, B)) / math.fsum((q - mB) ** 2 for q in B)
    rho = corr(D, B)
    # per-game adjusted edge
    adj = [sum((f - bsc) - beta * (bsc - mu[r, seat]) for r, (seat, f, bsc) in enumerate(g, 1)) / NR for g in games]
    raw = [sum(f - bsc for seat, f, bsc in g) / NR for g in games]
    luck = [sum(bsc - mu[r, seat] for r, (seat, f, bsc) in enumerate(g, 1)) / NR for g in games]
    print('  R2 %s: baseline (H1 in the focal chair) minus its long-run mean %s; slope of the edge on that luck %.3f (corr %.2f)'
          % (label, fmt(mci(luck)), beta, rho))
    print('     overall gain raw %s; adjusted for the luck of the deals %s' % (fmt(mci(raw)), fmt(mci(adj))))
    res = []
    for p in (1, 2, 3, 4):
        S = [sum((f - bsc) - beta * (bsc - mu[r, seat]) for r, (seat, f, bsc) in enumerate(g, 1) if seat == p) for g in games]
        L = [sum(bsc - mu[r, seat] for r, (seat, f, bsc) in enumerate(g, 1) if seat == p) for g in games]
        Bs = [sum(bsc for r, (seat, f, bsc) in enumerate(g, 1) if seat == p) for g in games]
        N = [sum(1 for seat, f, bsc in g if seat == p) for g in games]
        Gn, Nt = len(games), sum(N)
        m = sum(S) / Nt
        ci = 1.96 * math.sqrt(Gn / (Gn - 1.0) * math.fsum((s_ - m * n_) ** 2 for s_, n_ in zip(S, N)) / Nt ** 2)
        ml = sum(L) / Nt
        cil = 1.96 * math.sqrt(Gn / (Gn - 1.0) * math.fsum((s_ - ml * n_) ** 2 for s_, n_ in zip(L, N)) / Nt ** 2)
        mb = sum(Bs) / Nt
        cib = 1.96 * math.sqrt(Gn / (Gn - 1.0) * math.fsum((s_ - mb * n_) ** 2 for s_, n_ in zip(Bs, N)) / Nt ** 2)
        raw_p = cluster_ratio(games, lambda seat, r, p=p: seat == p)
        res.append((m, ci))
        print('     position %d: H1 baseline %.2f +- %.2f (long-run %.2f, luck %+.2f +- %.2f); gain raw %+.2f +- %.2f, adjusted %+.2f +- %.2f'
              % (p, mb, cib, mb - ml, ml, cil, raw_p[0], raw_p[1], m, ci))
    # tests on the adjusted values
    adjgames = [[(seat, (f - bsc) - beta * (bsc - mu[r, seat]), 0.0) for r, (seat, f, bsc) in enumerate(g, 1)] for g in games]
    position_tests(adjgames, '   adjusted, ' + label)
    return beta


cv(allg[160], 'K=160, 500 games')
cv(allg[80], 'K=80, 800 games')
cv(allg[40], 'K=40, 800 games')

# R3: the first (undamped) fit of H2, which the report replaced, and the one search chunk run with it
hu = {}
for d, pat in (('in', '%s/g_h2u_vs_3H1_s%d.csv.gz'), ('out', '%s/g_H1_vs_3h2u_s%d.csv.gz')):
    hu[d] = G(pat % (T2, 9201)).edge() + G(pat % (T2, 9202)).edge()
check('R3 first fit: H2u among three H1 (report: "the same values")', mci(hu['in']), -0.10, 0.09, 20000)
print('     H1 among three H2u: %s' % fmt(mci(hu['out'])))
gu = G(T2 + '/undamped/g_MCI10g2u_vs_3H2u_s1001_c0.csv')
e1, e2, eu = com[10, 1001].edge(500), g2[10, 1001].edge(500), gu.edge(500)
print('  R3 seed 1001, games 0-499, K=10: generation 1 %s; generation 2 with the first (undamped) tables %s; with the final tables %s'
      % (fmt(mci(e1)), fmt(mci(eu)), fmt(mci(e2))))
print('     first-fit minus generation 1 %s; final minus generation 1 %s'
      % (fmt(mci([u - v for u, v in zip(eu, e1)])), fmt(mci([u - v for u, v in zip(e2, e1)]))))
# R4: average of the K=10 and K=20 differences with the shared seed-1001 deals accounted for (game-level, by deal set)
#     seed 1001 games 0-999 carry both; 1000-1499 only K=10; seed 7103 only K=10; seed 7104 only K=20.
d10a = [y - x for x, y in zip(com[10, 1001].edge(1500), g2[10, 1001].edge(1500))]
d10b = [y - x for x, y in zip(com[10, 7103].edge(1500), g2[10, 7103].edge(1500))]
d20a = [y - x for x, y in zip(com[20, 1001].edge(1000), g2[20, 1001].edge(1000))]
d20b = [y - x for x, y in zip(com[20, 7104].edge(1000), g2[20, 7104].edge(1000))]
m10, m20 = mci(d10a + d10b), mci(d20a + d20b)
# covariance of the two pooled means: only the 1000 shared games contribute
cov = (corr(d10a[:1000], d20a) * sd(d10a[:1000]) * sd(d20a)) * 1000 / (3000.0 * 2000.0)
v = (m10[1] / 1.96) ** 2 + (m20[1] / 1.96) ** 2
print('  R4 generation 2 minus 1: K=10 %+.3f (SE %.3f), K=20 %+.3f (SE %.3f); correlation of the two pooled estimates through the shared seed-1001 deals %.2f;'
      % (m10[0], m10[1] / 1.96, m20[0], m20[1] / 1.96, cov / math.sqrt((m10[1] / 1.96) ** 2 * (m20[1] / 1.96) ** 2)))
print('     mean of the two %+.3f +- %.3f (ignoring the shared deals one would write +- %.3f)'
      % ((m10[0] + m20[0]) / 2, 1.96 * math.sqrt(v + 2 * cov) / 2, 1.96 * math.sqrt(v) / 2))
# R6: claim 4 with the luck of the baseline chair regressed out.
#     Expected baseline score of the focal chair (physical seat 0) in game g of an all-H1 table: the mean over the
#     15 rounds of the long-run H1 score at (hand size r, position of seat 0 in round r of game g).
def mu1(gidx):
    return sum(mu[r, (-(gidx + r - 1) - 1) % 4 + 1] for r in range(1, NR + 1)) / NR


# long-run difference all-H2 table minus all-H1 table (points per round and player), 20,000 games, seeds 9201/9202
dl = []
for s in (9201, 9202):
    a_, b_ = heur['h2', 'in', s], heur['h2', 'out', s]
    dl += [b_.rows[d][8] - a_.rows[d][8] for d in range(10000)]
delta = mci(dl)
h1all = mci([heur['h2', 'in', s].rows[d][8] for s in (9201, 9202) for d in range(10000)])
print('  R6 long-run all-H1 table: %.3f (100,000 committed games), %.3f +- %.3f (20,000 games of seeds 9201/9202); all-H2 minus all-H1 %+.3f +- %.3f'
      % (sum(mu.values()) / 60, h1all[0], h1all[1], delta[0], delta[1]))
for K, seeds in ((10, (1001, 7103)), (20, (1001, 7104))):
    E1, C1, E2, C2, lab = [], [], [], [], []
    for s in seeds:
        n = g2[K, s].n
        E1 += com[K, s].edge(n); C1 += [com[K, s].rows[d][6] - mu1(d) for d in range(n)]
        E2 += g2[K, s].edge(n); C2 += [g2[K, s].rows[d][6] - mu1(d) - delta[0] for d in range(n)]
        lab += [s] * n
    def slope(E, C):
        me, mc_ = math.fsum(E) / len(E), math.fsum(C) / len(C)
        return math.fsum((e - me) * (c - mc_) for e, c in zip(E, C)) / math.fsum((c - mc_) ** 2 for c in C)
    b1, b2 = slope(E1, C1), slope(E2, C2)
    A1 = [e - b1 * c for e, c in zip(E1, C1)]
    A2 = [e - b2 * c for e, c in zip(E2, C2)]
    DA = [y - x for x, y in zip(A1, A2)]
    extra = abs(b2) * delta[1] / 1.96          # uncertainty of the long-run H2 level, added in quadrature
    for s in seeds:
        idx = [i for i, t in enumerate(lab) if t == s]
        print('     K=%d seed %d: baseline-chair luck generation 1 %+.3f, generation 2 %+.3f; raw difference %+.3f; adjusted edges %+.3f and %+.3f, adjusted difference %s'
              % (K, s, mci([C1[i] for i in idx])[0], mci([C2[i] for i in idx])[0], mci([E2[i] - E1[i] for i in idx])[0],
                 mci([A1[i] for i in idx])[0], mci([A2[i] for i in idx])[0], fmt(mci([DA[i] for i in idx]))))
    m = mci(DA)
    ci = 1.96 * math.sqrt((m[1] / 1.96) ** 2 + extra ** 2)
    print('     K=%d pooled: slopes %.3f, %.3f; adjusted generation 1 %s, generation 2 %s; adjusted difference %+.4f +- %.4f (raw %+.4f +- %.4f); lower limit %+.3f = %.0f%% of the adjusted generation-1 edge'
          % (K, b1, b2, fmt(mci(A1)), fmt(mci(A2)), m[0], ci, mci([y - x for x, y in zip(E1, E2)])[0], mci([y - x for x, y in zip(E1, E2)])[1],
             m[0] - ci, 100 * (m[0] - ci) / mci(A1)[0]))
# R7: claim 5.  All four cells of the search-field column subtract the SAME all-MCI:10 scores of physical seat 0, so
#     they share that noise.  Zero-mean control without outside information: (score of seat 0) - (mean of the four
#     seats) in the all-MCI:10 table (the four seats are exchangeable over a number of games divisible by four).
Cc = [selfp[s][d][0] - sum(selfp[s][d]) / 4.0 for s in (1003, 7203) for d in range(400)]
B0 = [selfp[s][d][0] for s in (1003, 7203) for d in range(400)]
Ball = [sum(selfp[s][d]) / 4.0 for s in (1003, 7203) for d in range(400)]
print('  R7 all-MCI:10 tables, the 800 games used: seat 0 %s; mean of the four seats %s; seat 0 minus table mean %s'
      % (fmt(mci(B0)), fmt(mci(Ball)), fmt(mci(Cc))))
tags5 = ('H1', 'H2', 'MCI10g2', 'MCI20g2')
for t in tags5:
    e = f5[t, 0]
    me, mc_ = math.fsum(e) / 800, math.fsum(Cc) / 800
    beta = math.fsum((x - me) * (c - mc_) for x, c in zip(e, Cc)) / math.fsum((c - mc_) ** 2 for c in Cc)
    adj = mci([x - beta * c for x, c in zip(e, Cc)])
    print('     %-9s raw %s; slope on the control %.3f (corr %.2f); adjusted %s; z = %.2f; four-way adjusted lower limit %+.3f'
          % (t, fmt(mci(e)), beta, corr(e, Cc), fmt(adj), adj[0] / (adj[1] / 1.96), adj[0] - 2.498 * adj[1] / 1.96))
print('     correlations between the four cells game by game: %s'
      % ', '.join('%s/%s %.2f' % (a_, b_, corr(f5[a_, 0], f5[b_, 0])) for i, a_ in enumerate(tags5) for b_ in tags5[i + 1:]))
# R8: the same within-table control for Task 1 (cross-check of R2, which used the committed long-run table)
for K in (160, 80, 40):
    e, c = [], []
    for s in (8101, 8102):
        g = t1[K, s]
        e += g.edge(); c += [g.rows[d][6] - g.rows[d][8] for d in g.deals]     # 6: baseline in the focal chair, 8: ppr_base (four chairs)
    me, mc_ = math.fsum(e) / len(e), math.fsum(c) / len(c)
    beta = math.fsum((x - me) * (q - mc_) for x, q in zip(e, c)) / math.fsum((q - mc_) ** 2 for q in c)
    print('  R8 K=%d: focal chair minus table mean in the all-H1 table %s; gain adjusted with this control %s (raw %s)'
          % (K, fmt(mci(c)), fmt(mci([x - beta * q for x, q in zip(e, c)])), fmt(mci(e))))
# R5: selection among the three K of Task 1 (largest of three estimates), Bonferroni one-sided 97.5% lower limit
m = mci(pool1[160])
print('  R5 K=160 lower limit if K=160 is regarded as picked from three candidates (z = 2.394): %+.3f' % (m[0] - 2.394 * m[1] / 1.96))

print('\n' + '=' * 110)
print('figures compared with the report: %d match after rounding to two decimals, %d do not' % (NOK[0], NOK[1]))
