#!/usr/bin/env python3
"""analyze.py -- turns the raw simulator output in out/ into the CSV tables quoted in REPORT.md.
Usage: python3 analyze.py <step> ...   steps: round1check cards position bidsum joint skill tournaments
       bidrules humanfit humaneval variant othern all
No simulation happens here; every number is an aggregate of files written by wizsim."""
import sys, re, math, os
import numpy as np, pandas as pd

O = 'out'
RANKS = ['A', 'K', 'Q', 'J', '10', '9', '8', '7', '6', '5', '4', '3', '2']
BANDS = [('1-3', 1, 3), ('4-7', 4, 7), ('8-11', 8, 11), ('12-15', 12, 15)]
LEN = {0: '1', 1: '2', 2: '3', 3: '4-5', 4: '6+'}

def band_of(r):
    for name, a, b in BANDS:
        if a <= r <= b: return name
    return 'other'

def ci_bin(p, n):
    return 1.96 * np.sqrt(np.clip(p * (1 - p), 0, None) / np.maximum(n, 1))

# ---------------------------------------------------------------- validation helper
def round1check():
    def parse(fn):
        out = {}; n = None
        for line in open(fn):
            m = re.match(r'n=(\d)', line.strip())
            if m: n = int(m.group(1)); continue
            m = re.match(r'\s*seat (\d): Wiz ([\d.]+) Jes ([\d.]+) \| trumpK ([\d.]+) trump2 ([\d.]+) \| offA ([\d.]+) offQ ([\d.]+) \| ntA ([\d.]+) nt2 ([\d.]+)', line)
            if m and n: out[(n, int(m.group(1)))] = [float(x) for x in m.groups()[1:]]
        return out
    a = parse('logs/test_full.log'); b = parse('logs/test_engine_ref.log')
    N = 2e6
    pc = [4/60, 4/60, (1/60)*0.22, (1/60)*0.22, (4/60)*0.71, (4/60)*0.71, (4/60)*4/59, (4/60)*4/59]   # approx. cell frequencies
    names = ['Wiz', 'Jes', 'trumpK', 'trump2', 'offA', 'offQ', 'ntA', 'nt2']
    mz = 0; worst = None; cells = 0; mad = 0
    for k in sorted(a):
        for i, (x, y) in enumerate(zip(a[k], b[k])):
            p = (x + y) / 2; se = math.sqrt(max(p * (1 - p), 1e-6) / (N * pc[i]) * 2); z = abs(x - y) / se; cells += 1
            mad = max(mad, abs(x - y))
            if 0.001 < p < 0.999 and z > mz: mz = z; worst = (k, names[i], x, y)
    print(f"round-1 win probabilities, wizsim vs shared/test_engine (2,000,000 deals each, independent RNGs): "
          f"{cells} cells, max abs difference {mad:.4f}, max |z| = {mz:.2f} at {worst}")

# ---------------------------------------------------------------- E1 card values
def load_cards(tag):
    d = pd.read_csv(f'{O}/agg_{tag}_cards.csv')
    d['kind'] = d['class'].str.split('_').str[0]
    d['rank'] = d['class'].str.split('_').str[1].fillna('')
    return d

def cards():
    rows = []; rows_len = []; rows_seat = []
    for player, tag in [('H1', 'H1_n4'), ('MCI10', 'MCI10_n4')]:
        if not os.path.exists(f'{O}/agg_{tag}_cards.csv'): continue
        d = load_cards(tag)
        # per hand size
        g = d.groupby(['r', 'class'], as_index=False)[['count', 'wins']].sum()
        g['p'] = g.wins / g['count']; g['ci95'] = ci_bin(g.p, g['count'])
        for x in g.itertuples():
            rows.append(dict(player=player, hand_size=str(x.r), card=x[2], n=int(x.count), p_win=round(x.p, 4), ci95=round(x.ci95, 4)))
        # bands: unweighted mean of the per-hand-size probabilities (each hand size counts once)
        g['band'] = g.r.map(band_of); g['var'] = (g.ci95 / 1.96) ** 2
        gb = g.groupby(['band', 'class']).agg(n=('count', 'sum'), p=('p', 'mean'), v=('var', 'sum'), k=('p', 'size')).reset_index()
        for x in gb.itertuples():
            rows.append(dict(player=player, hand_size=x.band, card=x[2], n=int(x.n), p_win=round(x.p, 4), ci95=round(1.96 * math.sqrt(x.v) / x.k, 4)))
        # by own length of the card's suit (bands)
        gl = d.groupby(['r', 'class', 'lenbucket'], as_index=False)[['count', 'wins']].sum()
        gl['band'] = gl.r.map(band_of)
        gl2 = gl.groupby(['band', 'class', 'lenbucket'], as_index=False)[['count', 'wins']].sum()
        gl2['p'] = gl2.wins / gl2['count']; gl2['ci95'] = ci_bin(gl2.p, gl2['count'])
        for x in gl2.itertuples():
            if x[2] in ('Wizard', 'Jester'): continue
            rows_len.append(dict(player=player, hand_size=x.band, card=x[2], own_suit_length=LEN[x.lenbucket], n=int(x.count), p_win=round(x.p, 4), ci95=round(x.ci95, 4)))
        # by seat (bands)
        gs = d.groupby(['r', 'seat', 'class'], as_index=False)[['count', 'wins']].sum()
        gs['band'] = gs.r.map(band_of)
        gs2 = gs.groupby(['band', 'seat', 'class'], as_index=False)[['count', 'wins']].sum()
        gs2['p'] = gs2.wins / gs2['count']; gs2['ci95'] = ci_bin(gs2.p, gs2['count'])
        for x in gs2.itertuples():
            rows_seat.append(dict(player=player, hand_size=x.band, seat=x.seat, card=x[3], n=int(x.count), p_win=round(x.p, 4), ci95=round(x.ci95, 4)))
    pd.DataFrame(rows).to_csv(f'{O}/card_values_n4.csv', index=False)
    pd.DataFrame(rows_len).to_csv(f'{O}/card_values_n4_by_length.csv', index=False)
    pd.DataFrame(rows_seat).to_csv(f'{O}/card_values_n4_by_seat.csv', index=False)
    cv = pd.DataFrame(rows)
    for player in cv.player.unique():
        print(f'\n== E1 card values, {player} self-play, n=4: P(card wins the trick it is played in), by hand-size band')
        x = cv[(cv.player == player) & cv.hand_size.isin([b[0] for b in BANDS])]
        order = ['Wizard', 'Jester'] + [f'trump_{k}' for k in RANKS] + [f'side_{k}' for k in RANKS] + [f'notrump_{k}' for k in RANKS]
        t = x.pivot(index='card', columns='hand_size', values='p_win').reindex(order)[[b[0] for b in BANDS]]
        c = x.pivot(index='card', columns='hand_size', values='ci95').reindex(order)[[b[0] for b in BANDS]]
        print(pd.concat([t.round(3), c.round(3).add_prefix('ci_')], axis=1).to_string())

# ---------------------------------------------------------------- E4 position
def position():
    rows = []
    for player, tag in [('H1', 'H1_n4'), ('MCI10', 'MCI10_n4'), ('H1_variant', 'H1_n4_variant')]:
        fn = f'{O}/agg_{tag}_pos.csv'
        if not os.path.exists(fn): continue
        d = pd.read_csv(fn)
        d['mean'] = d.score_sum / d['count']; d['var'] = (d.score_sumsq / d['count'] - d['mean'] ** 2) / (d['count'] - 1) * d['count'] / d['count']
        d['se'] = np.sqrt(np.clip(d.score_sumsq / d['count'] - d['mean'] ** 2, 0, None) / d['count'])
        d['hit'] = d.hits / d['count']
        for x in d.itertuples():
            rows.append(dict(player=player, hand_size=str(x.r), seat=x.seat, rounds=int(x.count), mean_score=round(x.mean, 3), ci95=round(1.96 * x.se, 3),
                             hit_rate=round(x.hit, 4), hit_ci95=round(float(ci_bin(x.hit, x.count)), 4), mean_bid=round(x.bid_sum / x.count, 3),
                             mean_tricks=round(x.tricks_sum / x.count, 3), zero_bid_share=round(x.zero_bids / x.count, 4)))
        d['band'] = d.r.map(band_of)
        for label, sel in [(b[0], d.band == b[0]) for b in BANDS] + [('all (per round of a game)', d.r > 0)]:
            s = d[sel].groupby('seat').agg(mean=('mean', 'mean'), v=('se', lambda z: (z ** 2).sum()), k=('se', 'size'), hit=('hit', 'mean'), cnt=('count', 'sum'),
                                             bid=('bid_sum', 'sum'), tr=('tricks_sum', 'sum'), zero=('zero_bids', 'sum')).reset_index()
            for x in s.itertuples():
                rows.append(dict(player=player, hand_size=label, seat=x.seat, rounds=int(x.cnt), mean_score=round(x.mean, 3), ci95=round(1.96 * math.sqrt(x.v) / x.k, 3),
                                 hit_rate=round(x.hit, 4), hit_ci95=round(float(ci_bin(x.hit, x.cnt)), 4), mean_bid=round(x.bid / x.cnt, 3),
                                 mean_tricks=round(x.tr / x.cnt, 3), zero_bid_share=round(x.zero / x.cnt, 4)))
    out = pd.DataFrame(rows); out.to_csv(f'{O}/position.csv', index=False)
    for player in out.player.unique():
        x = out[(out.player == player) & ~out.hand_size.str.isdigit()]
        print(f'\n== E4 position, {player} self-play: mean round score (95% CI) and hit rate by bidding position')
        t = x.pivot(index='hand_size', columns='seat', values='mean_score'); c = x.pivot(index='hand_size', columns='seat', values='ci95'); h = x.pivot(index='hand_size', columns='seat', values='hit_rate')
        print(pd.concat([t.add_prefix('score_seat'), c.add_prefix('ci_seat'), h.add_prefix('hit_seat')], axis=1).to_string())

# ---------------------------------------------------------------- E5 bid sums
def bidsum():
    rows = []
    for player, tag in [('H1', 'H1_n4'), ('MCI10', 'MCI10_n4')]:
        fn = f'{O}/agg_{tag}_bidsum.csv'
        if not os.path.exists(fn): continue
        d = pd.read_csv(fn); n = 4
        d['cat'] = np.where(d.bidsum_minus_r < 0, 'under', np.where(d.bidsum_minus_r == 0, 'even', 'over'))
        d['band'] = d.r.map(band_of)
        def summarize(sub, label):
            tot = sub.rounds.sum()
            rec = dict(player=player, hand_size=label, rounds=int(tot), mean_bidsum_minus_r=round((sub.bidsum_minus_r * sub.rounds).sum() / tot, 3))
            for cat in ['under', 'even', 'over']:
                s = sub[sub.cat == cat]; rr = s.rounds.sum()
                rec[f'p_{cat}'] = round(rr / tot, 4)
                if rr > 0:
                    m = s.roundmean_score_sum.sum() / rr; v = max(s.roundmean_score_sumsq.sum() / rr - m * m, 0)
                    rec[f'hit_{cat}'] = round(s.player_hits.sum() / (rr * n), 4); rec[f'score_{cat}'] = round(m, 2); rec[f'score_{cat}_ci95'] = round(1.96 * math.sqrt(v / rr), 2)
                else:
                    rec[f'hit_{cat}'] = np.nan; rec[f'score_{cat}'] = np.nan; rec[f'score_{cat}_ci95'] = np.nan
            rec['p_all_hit'] = round(sub.all_hit.sum() / tot, 4); rec['p_all_hit_ci95'] = round(float(ci_bin(sub.all_hit.sum() / tot, tot)), 4)
            ev = sub[sub.cat == 'even']
            rec['p_all_hit_given_even'] = round(ev.all_hit.sum() / max(ev.rounds.sum(), 1), 4)
            for k in range(-3, 4):
                if k == -3: c = sub[sub.bidsum_minus_r <= -3].rounds.sum(); name = 'p_d_le_-3'
                elif k == 3: c = sub[sub.bidsum_minus_r >= 3].rounds.sum(); name = 'p_d_ge_3'
                else: c = sub[sub.bidsum_minus_r == k].rounds.sum(); name = f'p_d_{k}'
                rec[name] = round(c / tot, 4)
            return rec
        for r in sorted(d.r.unique()): rows.append(summarize(d[d.r == r], str(r)))
        for b in BANDS: rows.append(summarize(d[d.band == b[0]], b[0]))
        rows.append(summarize(d, 'all'))
    out = pd.DataFrame(rows); out.to_csv(f'{O}/bidsum.csv', index=False)
    cols = ['player', 'hand_size', 'rounds', 'mean_bidsum_minus_r', 'p_under', 'p_even', 'p_over', 'hit_under', 'hit_even', 'hit_over', 'score_under', 'score_even', 'score_over', 'p_all_hit', 'p_all_hit_given_even']
    print('\n== E5 bid sums'); print(out[cols].to_string(index=False))

# ---------------------------------------------------------------- E9 joint distribution
def joint():
    for player, tag in [('MCI10', 'MCI10_n4'), ('H1', 'H1_n4')]:
        fn = f'{O}/agg_{tag}_joint.csv'
        if not os.path.exists(fn): continue
        d = pd.read_csv(fn)
        g = d.groupby(['r', 'bid', 'tricks'], as_index=False)['count'].sum()
        g['p'] = g['count'] / g.groupby('r')['count'].transform('sum')
        g.insert(0, 'player', player); g.insert(1, 'n', 4)
        g.rename(columns={'r': 'hand_size'}).round({'p': 6}).to_csv(f'{O}/bid_tricks_joint{"" if player == "MCI10" else "_H1"}.csv', index=False)
        gs = d.rename(columns={'r': 'hand_size'}); gs.insert(0, 'player', player)
        gs.drop(columns=['tag']).to_csv(f'{O}/bid_tricks_joint_by_seat{"" if player == "MCI10" else "_H1"}.csv', index=False)
        h = g.assign(hit=g.bid == g.tricks, miss=(g.bid - g.tricks).abs())
        s = h.groupby('r').apply(lambda z: pd.Series(dict(player_rounds=z['count'].sum(), mean_bid=(z.bid * z['count']).sum() / z['count'].sum(),
                                                         hit_rate=(z.hit * z['count']).sum() / z['count'].sum(), over_tricks=((z.tricks > z.bid) * z['count']).sum() / z['count'].sum(),
                                                         under_tricks=((z.tricks < z.bid) * z['count']).sum() / z['count'].sum(), mean_abs_miss=(z.miss * z['count']).sum() / z['count'].sum())), include_groups=False)
        print(f'\n== E9 joint (bid, tricks), {player} self-play'); print(s.round(3).to_string())


# ---------------------------------------------------------------- E2 tournaments
def _wide(d):
    rows = []
    for tag, g in d.groupby('tag', sort=False):
        players = [p for p in g.player.unique() if p not in ('first_minus_second', 'baseline', 'run')]
        def val(player, metric, col='value'):
            x = g[(g.player == player) & (g.metric == metric)]
            return float(x[col].iloc[0]) if len(x) else np.nan
        f = players[0]; fld = players[1] if len(players) > 1 else ''
        rec = dict(tag=tag, n=int(g.n.iloc[0]), deals=int(g.deals.iloc[0]), tables_per_deal=int(g.tables_per_deal.iloc[0]), rounds_per_game=int(g.rounds_per_game.iloc[0]),
                   variant=int(g.variant.iloc[0]), focal=f, field=fld,
                   focal_ppr=val(f, 'points_per_round'), focal_ppr_ci=val(f, 'points_per_round', 'ci95'),
                   field_ppr=val(fld, 'points_per_round') if fld else np.nan, field_ppr_ci=val(fld, 'points_per_round', 'ci95') if fld else np.nan,
                   focal_minus_field=val('first_minus_second', 'points_per_round'), fmf_ci=val('first_minus_second', 'points_per_round', 'ci95'),
                   focal_minus_baseline=val(f, 'ppr_minus_baseline'), fmb_ci=val(f, 'ppr_minus_baseline', 'ci95'),
                   field_minus_baseline=val(fld, 'ppr_minus_baseline') if fld else np.nan, fldmb_ci=val(fld, 'ppr_minus_baseline', 'ci95') if fld else np.nan,
                   focal_hit=val(f, 'hit_rate'), focal_hit_ci=val(f, 'hit_rate', 'ci95'), field_hit=val(fld, 'hit_rate') if fld else np.nan,
                   focal_win_share=val(f, 'win_share_per_player'), win_ci=val(f, 'win_share_per_player', 'ci95'),
                   focal_points_per_game=val(f, 'points_per_game'), ppg_ci=val(f, 'points_per_game', 'ci95'),
                   focal_mean_bid=val(f, 'mean_bid'), field_mean_bid=val(fld, 'mean_bid') if fld else np.nan,
                   cpu_s=val('run', 'cpu_seconds'), mc_worlds=val('run', 'mc_worlds'), mc_void_info=val('run', 'mc_worlds_with_void_info'),
                   mc_rejection_failed=val('run', 'mc_rejection_failed'), mc_voids_ignored=val('run', 'mc_voids_ignored'))
        rows.append(rec)
    return pd.DataFrame(rows)

def tournaments():
    d = pd.read_csv(f'{O}/tournaments_raw.csv').drop_duplicates(subset=['tag', 'player', 'metric'], keep='first')
    w = _wide(d); w.round(4).to_csv(f'{O}/tournaments.csv', index=False)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
    show = w[['tag', 'deals', 'focal_ppr', 'focal_ppr_ci', 'field_ppr', 'focal_minus_field', 'fmf_ci', 'focal_minus_baseline', 'fmb_ci', 'focal_hit', 'field_hit', 'focal_win_share', 'win_ci', 'focal_points_per_game', 'cpu_s']]
    print('\n== E2 tournaments (points per round; focal = first-named player)'); print(show.round(3).to_string(index=False))
    b = pd.read_csv(f'{O}/tournaments_byr_raw.csv').drop_duplicates(subset=['tag', 'r', 'player'], keep='first'); b['band'] = b.r.map(band_of)
    b.round(4).to_csv(f'{O}/tournaments_by_handsize.csv', index=False)
    foc = b[(b.ppr_minus_baseline != 0) | (b.pmb_ci95 != 0)]
    first = foc.groupby('tag', sort=False).player.first()
    foc = foc[foc.apply(lambda x: x.player == first[x.tag], axis=1)]
    bb = foc.groupby(['tag', 'band']).agg(d=('ppr_minus_baseline', 'mean'), v=('pmb_ci95', lambda z: (z ** 2).sum()), k=('r', 'size')).reset_index()
    bb['ci'] = np.sqrt(bb.v) / bb.k
    t = bb.pivot(index='tag', columns='band', values='d')[[x[0] for x in BANDS]]; c = bb.pivot(index='tag', columns='band', values='ci')[[x[0] for x in BANDS]]
    res = pd.concat([t.round(2), c.round(2).add_prefix('ci_')], axis=1).reindex(first.index)
    res.to_csv(f'{O}/tournaments_by_band.csv')
    print('\n== focal player minus baseline (same seats, same deals), points per round, by hand-size band'); print(res.to_string())

# ---------------------------------------------------------------- E6 skill versus luck
def _equal_table_stats(sc, B=300, seed=1):
    rng = np.random.default_rng(seed); G = len(sc)
    def stats(x):
        srt = np.sort(x, axis=1); margin = srt[:, -1] - srt[:, -2]; rng_ = srt[:, -1] - srt[:, 0]
        dev = x - x.mean(axis=1, keepdims=True)
        return np.array([x.mean(), x.std(ddof=1), dev.std(ddof=1), margin.mean(), margin.std(ddof=1), np.median(margin), (margin <= 20).mean(), (margin == 0).mean(),
                         rng_.mean(), srt[:, -1].mean(), srt[:, 0].mean(), np.corrcoef(x[:, 0], x[:, 1])[0, 1]])
    est = stats(sc); bs = np.array([stats(sc[rng.integers(0, G, G)]) for _ in range(B)])
    names = ['mean_final_score', 'sd_final_score', 'sd_score_minus_table_mean', 'mean_winner_margin', 'sd_winner_margin', 'median_winner_margin', 'p_margin_le_20', 'p_tie_for_first',
             'mean_top_minus_bottom', 'mean_winner_score', 'mean_last_score', 'corr_two_players']
    return [(n, e, 1.96 * s) for n, e, s in zip(names, est, bs.std(axis=0, ddof=1))]

def skill():
    rows = []
    for player, fn in [('H1', f'{O}/games_H1_n4.csv'), ('MCI10', f'{O}/games_MCI10_n4.csv')]:
        if not os.path.exists(fn): continue
        g = pd.read_csv(fn); sc = g[[c for c in g.columns if c.startswith('score_phys')]].to_numpy(float)
        if len(sc) > 20000: sc_bs = sc[:20000]
        else: sc_bs = sc
        for name, e, ci in _equal_table_stats(sc_bs):
            rows.append(dict(setting=f'four equal {player} players', games=len(sc_bs), metric=name, value=round(float(e), 4), ci95=round(float(ci), 4)))
    # one stronger player among three weaker ones: single game and m-game matches (cumulative score)
    for label, fn, focal_phys in [('MCI10 vs 3 H1', f'{O}/games_MCI10_vs_3H1.csv', 0), ('H1 vs 3 MCI10', f'{O}/games_H1_vs_3MCI10.csv', 0)]:
        if not os.path.exists(fn): continue
        g = pd.read_csv(fn); g = g[g.table == 0]
        sc = g[[c for c in g.columns if c.startswith('score_phys')]].to_numpy(float); G = len(sc)
        mx = sc.max(axis=1); win = (sc[:, focal_phys] == mx) / (sc == mx[:, None]).sum(axis=1)
        rows.append(dict(setting=label, games=G, metric='p_focal_wins_single_game', value=round(float(win.mean()), 4), ci95=round(float(1.96 * win.std(ddof=1) / math.sqrt(G)), 4)))
        others = np.delete(sc, focal_phys, axis=1)
        d = sc[:, [focal_phys]] - others
        rows.append(dict(setting=label, games=G, metric='focal_minus_one_opponent_points_per_game', value=round(float(d.mean()), 2), ci95=round(float(1.96 * d.mean(axis=1).std(ddof=1) / math.sqrt(G)), 2)))
        rows.append(dict(setting=label, games=G, metric='sd_of_focal_minus_one_opponent_per_game', value=round(float(d.std(ddof=1)), 2), ci95=np.nan))
        rows.append(dict(setting=label, games=G, metric='focal_final_score_mean', value=round(float(sc[:, focal_phys].mean()), 2), ci95=round(float(1.96 * sc[:, focal_phys].std(ddof=1) / math.sqrt(G)), 2)))
        rows.append(dict(setting=label, games=G, metric='opponent_final_score_mean', value=round(float(others.mean()), 2), ci95=round(float(1.96 * others.mean(axis=1).std(ddof=1) / math.sqrt(G)), 2)))
        rng = np.random.default_rng(7); R = 20000
        for m in [1, 3, 5, 10, 20, 50, 100]:
            idx = rng.integers(0, G, (R, m)); tot = sc[idx].sum(axis=1); mxm = tot.max(axis=1)
            w = ((tot[:, focal_phys] == mxm) / (tot == mxm[:, None]).sum(axis=1)).mean()
            # sampling error of the bootstrap estimate itself: repeat on B resampled game sets (cheap version: jackknife over 10 blocks)
            blocks = np.array_split(rng.permutation(G), 10); ws = []
            for bl in blocks:
                keep = np.setdiff1d(np.arange(G), bl); idx2 = keep[rng.integers(0, len(keep), (4000, m))]; t2 = sc[idx2].sum(axis=1); m2 = t2.max(axis=1)
                ws.append(((t2[:, focal_phys] == m2) / (t2 == m2[:, None]).sum(axis=1)).mean())
            ws = np.array(ws); se = math.sqrt(9 / 10 * ((ws - ws.mean()) ** 2).sum())
            rows.append(dict(setting=label, games=G, metric=f'p_focal_has_highest_total_after_{m}_games', value=round(float(w), 4), ci95=round(1.96 * se, 4)))
    out = pd.DataFrame(rows); out.to_csv(f'{O}/skill_luck.csv', index=False)
    print('\n== E6 skill versus luck'); print(out.to_string(index=False))

# ---------------------------------------------------------------- E3 bid rules
def bidrules():
    d = pd.read_csv(f'{O}/tournaments_raw.csv').drop_duplicates(subset=['tag', 'player', 'metric'], keep='first'); w = _wide(d); rows = []
    sp = {t.replace('E3_selfplay_', ''): (r.focal_ppr, r.focal_ppr_ci, r.focal_hit, r.focal_mean_bid) for t, r in w[w.tag.str.startswith('E3_selfplay_')].set_index('tag').iterrows()}
    bc = pd.read_csv(f'{O}/bidcmp.csv') if os.path.exists(f'{O}/bidcmp.csv') else None
    for rule, name in [('H1', '(i) expected-score maximizing'), ('H1mean', '(ii) rounded mean'), ('H1median', '(iii) median'), ('H1mode', '(iv) mode')]:
        rec = dict(rule=name, player=rule)
        x = w[w.tag == f'E3_{rule}_vs_3H1']
        if len(x):
            x = x.iloc[0]; rec.update(deals=int(x.deals), deviator_minus_EV_rule_ppr=round(x.focal_minus_baseline, 4), ci95=round(x.fmb_ci, 4),
                                      deviator_hit_rate=round(x.focal_hit, 4), deviator_mean_bid=round(x.focal_mean_bid, 4), effect_on_each_opponent_ppr=round(x.field_minus_baseline, 4), opp_ci95=round(x.fldmb_ci, 4))
        else: rec.update(deals=np.nan, deviator_minus_EV_rule_ppr=0.0, ci95=0.0)
        if rule in sp: rec.update(all_four_use_rule_ppr=round(sp[rule][0], 3), all_four_ci95=round(sp[rule][1], 3), all_four_hit_rate=round(sp[rule][2], 4), all_four_mean_bid=round(sp[rule][3], 4))
        if bc is not None:
            col = {'H1': 'h1_ev', 'H1mean': 'h1_mean', 'H1median': 'h1_median', 'H1mode': 'h1_mode'}[rule]
            rec['share_of_hands_bid_differs_from_EV_rule'] = round(float((bc[col] != bc.h1_ev).mean()), 4)
            rec['mean_bid_minus_EV_bid'] = round(float((bc[col] - bc.h1_ev).mean()), 4)
        rows.append(rec)
    out = pd.DataFrame(rows); out.to_csv(f'{O}/bidrule_ablation.csv', index=False)
    print('\n== E3 bid-rule ablation inside H1'); print(out.to_string(index=False))
    b = pd.read_csv(f'{O}/tournaments_byr_raw.csv').drop_duplicates(subset=['tag', 'r', 'player'], keep='first'); b = b[b.tag.str.startswith('E3_') & b.player.isin(['H1mean', 'H1median', 'H1mode'])]
    t = b.pivot(index='r', columns='player', values='ppr_minus_baseline'); c = b.pivot(index='r', columns='player', values='pmb_ci95')
    res = pd.concat([t.round(3), c.round(3).add_prefix('ci_')], axis=1); res.to_csv(f'{O}/bidrule_ablation_by_handsize.csv')
    print(res.to_string())

# ---------------------------------------------------------------- E8 variant
def variant():
    p = pd.read_csv(f'{O}/position.csv'); rows = []
    a = p[p.player == 'H1'].set_index(['hand_size', 'seat']); b = p[p.player == 'H1_variant'].set_index(['hand_size', 'seat'])
    for key in a.index:
        if key not in b.index: continue
        x, y = a.loc[key], b.loc[key]
        rows.append(dict(hand_size=key[0], seat=key[1], role='dealer (bids last)' if key[1] == 4 else 'non-dealer', standard_score=x.mean_score, variant_score=y.mean_score,
                         difference=round(y.mean_score - x.mean_score, 3), ci95=round(math.sqrt(x.ci95 ** 2 + y.ci95 ** 2), 3), standard_hit=x.hit_rate, variant_hit=y.hit_rate,
                         standard_mean_bid=x.mean_bid, variant_mean_bid=y.mean_bid))
    out = pd.DataFrame(rows); out.to_csv(f'{O}/variant_dealer.csv', index=False)
    print('\n== E8 always-on rule "the dealer may not make the bids sum to r" (H1 self-play, same deals)')
    print(out[~out.hand_size.str.isdigit()].to_string(index=False))


# ---------------------------------------------------------------- E7 human rule
GN = ['Wizard', 'Jester', 'trump A', 'trump K', 'trump Q', 'trump J', 'trump 10', 'trump 9-6', 'trump 5-2', 'side A', 'side K', 'side Q', 'side J', 'side 10-2',
      'no-trump A', 'no-trump K', 'no-trump Q', 'no-trump J', 'no-trump 10-2']
FN = ['you lead the first trick (seat 1)', 'you are the dealer', 'void side suits (holding trump)', 'singleton side suits (holding trump)', 'side A/K in a 4+ card suit',
      'bids made before you minus par (par = r x seats before you / 4)', 'each trump beyond the third', 'no trump card in hand']
KEEP = [0, 5, 6]          # the three adjustments of the human rule

def humanfit():
    d = pd.read_csv(f'{O}/hands_H1_n4.csv')
    G = [f'g{i}' for i in range(19)]; F = [f'f{i}' for i in KEEP]
    d['band'] = np.where(d.r <= 3, 0, np.where(d.r <= 7, 1, np.where(d.r <= 11, 2, 3)))
    lines = ['# human bidding rule, n=4, fitted on H1 self-play (analyze.py humanfit); v band group value / f band feature coefficient / thr band threshold']
    rows = []; diag = []
    for b in range(4):
        x = d[d.band == b]; X = x[G + F].to_numpy(float); y = x.tricks.to_numpy(float)
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        v = np.round(beta[:19] / 0.05) * 0.05; c = np.round(beta[19:] / 0.05) * 0.05
        if b == 0: c[2] = 0.0
        m = x[G].to_numpy(float) @ v + x[F].to_numpy(float) @ c
        best = None
        for thr in np.arange(0.30, 0.71, 0.05):
            bid = np.clip(np.floor(m + thr), 0, x.r.to_numpy()); agree = (bid == x.bid.to_numpy()).mean()
            if best is None or agree > best[1]: best = (thr, agree, bid)
        thr, agree, bid = best
        for i in range(19): lines.append(f'v {b} {i} {v[i]:.2f}'); rows.append(dict(band=BANDS[b][0], item=GN[i], value=round(float(v[i]), 2), unrounded=round(float(beta[i]), 3)))
        for j, k in enumerate(KEEP): lines.append(f'f {b} {k} {c[j]:.2f}'); rows.append(dict(band=BANDS[b][0], item='adjustment: ' + FN[k], value=round(float(c[j]), 2), unrounded=round(float(beta[19 + j]), 3)))
        lines.append(f'thr {b} {thr:.2f}'); rows.append(dict(band=BANDS[b][0], item='bid = floor(sum + threshold); threshold', value=round(float(thr), 2), unrounded=np.nan))
        diag.append(dict(band=BANDS[b][0], hands=len(x), rmse_tricks_human_rule=round(float(np.sqrt(((y - m) ** 2).mean())), 3), rmse_tricks_unrounded_regression=round(float(np.sqrt(((y - X @ beta) ** 2).mean())), 3),
                         rmse_tricks_H1_table=round(float(np.sqrt(((y - x.m1) ** 2).mean())), 3), sd_tricks=round(float(y.std()), 3),
                         agree_with_H1_bid=round(float(agree), 4), within_one_of_H1_bid=round(float((np.abs(bid - x.bid.to_numpy()) <= 1).mean()), 4), mean_human_bid=round(float(bid.mean()), 3), mean_H1_bid=round(float(x.bid.mean()), 3)))
    open('human_rule.txt', 'w').write('\n'.join(lines) + '\n')
    t = pd.DataFrame(rows); t.to_csv(f'{O}/human_rule.csv', index=False)
    pd.DataFrame(diag).to_csv(f'{O}/human_rule_fit.csv', index=False)
    print('\n== E7 human rule (values per card, by hand-size band)'); print(t.pivot(index='item', columns='band', values='value').reindex(list(dict.fromkeys(t.item)))[[b[0] for b in BANDS]].to_string())
    print(pd.DataFrame(diag).to_string(index=False))

def humaneval():
    rows = []
    fn = f'{O}/bidcmp.csv'
    if os.path.exists(fn):
        b = pd.read_csv(fn); b['band'] = b.r.map(band_of)
        for label, sub in [(x[0], b[b.band == x[0]]) for x in BANDS] + [('all', b)]:
            n = len(sub); rec = dict(hand_size=label, hands=n)
            for name, col, ev in [('human', 'hum', 'ev_hum_bid'), ('H1', 'h1_ev', 'ev_h1_bid'), ('H0', 'h0', 'ev_h0_bid')]:
                ag = (sub[col] == sub.mc).mean(); rec[f'{name}_agrees_with_MC'] = round(float(ag), 4); rec[f'{name}_agree_ci95'] = round(float(ci_bin(ag, n)), 4)
                rec[f'{name}_within_one'] = round(float(((sub[col] - sub.mc).abs() <= 1).mean()), 4)
                rec[f'{name}_mean_bid_minus_MC'] = round(float((sub[col] - sub.mc).mean()), 3)
                dlt = sub[ev] - sub.ev_mc_bid; rec[f'{name}_model_score_minus_MC_bid'] = round(float(dlt.mean()), 3); rec[f'{name}_model_ci95'] = round(float(1.96 * dlt.std(ddof=1) / math.sqrt(n)), 3)
            rows.append(rec)
        out = pd.DataFrame(rows); out.to_csv(f'{O}/human_rule_vs_mc_bids.csv', index=False)
        print('\n== E7 agreement of bids with the Monte Carlo bid (same hands)'); print(out.T.to_string())
    # tournament: same deals, same seat, same (H1) card play; only the focal player's bidder differs
    res = []
    runs = {'human rule': 'g_E2_HUM_vs_3H1.csv', 'MC bid (MCIbid:40)': 'g_E2_MCIbid40_vs_3H1.csv', 'H0 bid': 'g_E2_H0bid_vs_3H1b.csv'}
    dat = {}
    for k, f in runs.items():
        if os.path.exists(f'{O}/{f}'):
            g = pd.read_csv(f'{O}/{f}'); dat[k] = pd.DataFrame({'deal': g.deal, 'focal': g.iloc[:, 1], 'base': g.iloc[:, 7]})
    for k, g in dat.items():
        dlt = g.focal - g.base
        res.append(dict(comparison=f'{k} minus H1 bid', deals=len(g), points_per_round=round(float(dlt.mean()), 3), ci95=round(float(1.96 * dlt.std(ddof=1) / math.sqrt(len(g))), 3)))
    if 'human rule' in dat and 'MC bid (MCIbid:40)' in dat:
        m = dat['human rule'].merge(dat['MC bid (MCIbid:40)'], on='deal', suffixes=('_h', '_m')); dlt = m.focal_h - m.focal_m
        res.append(dict(comparison='human rule minus MC bid (paired, same deals)', deals=len(m), points_per_round=round(float(dlt.mean()), 3), ci95=round(float(1.96 * dlt.std(ddof=1) / math.sqrt(len(m))), 3)))
    if res:
        out = pd.DataFrame(res); out.to_csv(f'{O}/human_rule_tournament.csv', index=False)
        print('\n== E7 tournament: focal bidder with H1 card play against three H1 (points per round)'); print(out.to_string(index=False))


# ---------------------------------------------------------------- other table sizes
def othern():
    rows = []; prow = []; brow = []; srow = []
    for n, bands in [(3, [('1-5', 1, 5), ('6-10', 6, 10), ('11-15', 11, 15), ('16-20', 16, 20)]), (4, BANDS), (6, [('1-3', 1, 3), ('4-6', 4, 6), ('7-10', 7, 10)])]:
        fn = f'{O}/agg_H1_n{n}_cards.csv'
        if not os.path.exists(fn): continue
        def bnd(r):
            for name, a, b in bands:
                if a <= r <= b: return name
        d = pd.read_csv(fn); g = d.groupby(['r', 'class'], as_index=False)[['count', 'wins']].sum()
        g['p'] = g.wins / g['count']; g['var'] = g.p * (1 - g.p) / g['count']; g['band'] = g.r.map(bnd)
        gb = g.groupby(['band', 'class']).agg(cnt=('count', 'sum'), p=('p', 'mean'), v=('var', 'sum'), k=('p', 'size')).reset_index()
        for x in gb.itertuples(): rows.append(dict(n=n, player='H1', hand_size=x.band, card=x[2], cards=int(x.cnt), p_win=round(x.p, 4), ci95=round(1.96 * math.sqrt(x.v) / x.k, 4)))
        p = pd.read_csv(f'{O}/agg_H1_n{n}_pos.csv'); p['mean'] = p.score_sum / p['count']; p['se'] = np.sqrt(np.clip(p.score_sumsq / p['count'] - p['mean'] ** 2, 0, None) / p['count']); p['hit'] = p.hits / p['count']
        s = p.groupby('seat').agg(mean=('mean', 'mean'), v=('se', lambda z: (z ** 2).sum()), k=('se', 'size'), hit=('hit', 'mean'), bid=('bid_sum', 'sum'), cnt=('count', 'sum')).reset_index()
        for x in s.itertuples(): prow.append(dict(n=n, player='H1', seat=x.seat, rounds=int(x.cnt), mean_score=round(x.mean, 3), ci95=round(1.96 * math.sqrt(x.v) / x.k, 3), hit_rate=round(x.hit, 4), mean_bid=round(x.bid / x.cnt, 3)))
        b = pd.read_csv(f'{O}/agg_H1_n{n}_bidsum.csv'); tot = b.rounds.sum()
        under = b[b.bidsum_minus_r < 0]; even = b[b.bidsum_minus_r == 0]; over = b[b.bidsum_minus_r > 0]
        brow.append(dict(n=n, player='H1', rounds=int(tot), mean_bidsum_minus_r=round((b.bidsum_minus_r * b.rounds).sum() / tot, 3), p_under=round(under.rounds.sum() / tot, 4), p_even=round(even.rounds.sum() / tot, 4),
                         p_over=round(over.rounds.sum() / tot, 4), hit_under=round(under.player_hits.sum() / (under.rounds.sum() * n), 4), hit_even=round(even.player_hits.sum() / (even.rounds.sum() * n), 4),
                         hit_over=round(over.player_hits.sum() / (over.rounds.sum() * n), 4), p_all_hit=round(b.all_hit.sum() / tot, 4)))
        gm = pd.read_csv(f'{O}/games_H1_n{n}.csv'); sc = gm[[c for c in gm.columns if c.startswith('score_phys')]].to_numpy(float)[:20000]
        for name, e, ci in _equal_table_stats(sc, B=200): srow.append(dict(n=n, player='H1', games=len(sc), metric=name, value=round(float(e), 4), ci95=round(float(ci), 4)))
    cv = pd.DataFrame(rows); cv.to_csv(f'{O}/card_values_other_n.csv', index=False)
    pd.DataFrame(prow).to_csv(f'{O}/position_other_n.csv', index=False); pd.DataFrame(brow).to_csv(f'{O}/bidsum_other_n.csv', index=False); pd.DataFrame(srow).to_csv(f'{O}/skill_luck_other_n.csv', index=False)
    sel = ['Wizard', 'trump_A', 'trump_K', 'trump_Q', 'trump_J', 'trump_10', 'trump_7', 'trump_2', 'side_A', 'side_K', 'side_Q', 'side_J', 'side_10', 'notrump_A', 'notrump_K']
    for n in sorted(cv.n.unique()):
        x = cv[cv.n == n]; t = x.pivot(index='card', columns='hand_size', values='p_win').reindex(sel)
        cols = sorted(t.columns, key=lambda z: int(z.split('-')[0])); print(f'\n== card values, H1 self-play, n={n}'); print(t[cols].round(3).to_string())
    print(pd.DataFrame(prow).to_string(index=False)); print(pd.DataFrame(brow).to_string(index=False))
    sr = pd.DataFrame(srow); print(sr[sr.metric.isin(['mean_final_score', 'sd_final_score', 'mean_winner_margin', 'sd_winner_margin', 'p_margin_le_20'])].to_string(index=False))


# ---------------------------------------------------------------- returns to search, and H1 among Monte Carlo players
def _gload(tag):
    fn = f'{O}/g_{tag}.csv'
    if not os.path.exists(fn): return None
    g = pd.read_csv(fn); cols = list(g.columns)
    out = pd.DataFrame({'deal': g.deal, 'focal': g.iloc[:, 1], 'focal_hit': g.iloc[:, 2], 'focal_win': g.iloc[:, 3]})
    if any(c.startswith('base_ppr_seats_of_') for c in cols): out['base'] = g[[c for c in cols if c.startswith('base_ppr_seats_of_')][0]]
    return out

def kcurve():
    d = pd.read_csv(f'{O}/tournaments_raw.csv').drop_duplicates(subset=['tag', 'player', 'metric'], keep='first'); w = _wide(d).set_index('tag'); rows = []
    for name, tag, K, Kb, informed in [('MC:10 (uniform worlds)', 'E2_MCU10_vs_3H1', 10, 40, 0), ('MCI:5', 'E2_MCI5_vs_3H1', 5, 20, 1), ('MCI:10', 'E2_MCI10_vs_3H1', 10, 40, 1),
                                       ('MCI:20', 'E2_MCI20_vs_3H1', 20, 80, 1), ('MCI:40', 'E2_MCI40_vs_3H1', 40, 160, 1),
                                       ('MCIplay:10 (H1 bid, MC play)', 'E2_MCIplay10_vs_3H1', 10, 0, 1), ('MCIbid:40 (MC bid, H1 play)', 'E2_MCIbid40_vs_3H1', 0, 40, 1)]:
        if tag not in w.index: continue
        x = w.loc[tag]
        rows.append(dict(player=name, K_play=K, K_bid=Kb, bid_informed_sampling=informed, deals=int(x.deals), ppr_minus_H1_in_same_seat=round(x.focal_minus_baseline, 4), ci95=round(x.fmb_ci, 4),
                         ppr_minus_table_opponents=round(x.focal_minus_field, 4), fmf_ci95=round(x.fmf_ci, 4), effect_on_each_opponent=round(x.field_minus_baseline, 4), opp_ci95=round(x.fldmb_ci, 4),
                         hit_rate=round(x.focal_hit, 4), win_share=round(x.focal_win_share, 4), win_ci95=round(x.win_ci, 4), cpu_ms_per_game=round(1000 * x.cpu_s / x.deals, 1)))
    out = pd.DataFrame(rows); out.to_csv(f'{O}/strength_vs_K.csv', index=False)
    print('\n== E2 strength versus K: one Monte Carlo player against three H1'); print(out.to_string(index=False))
    # paired differences on common deals
    pr = []
    pairs = [('E2_MCI10_vs_3H1', 'E2_MCI5_vs_3H1'), ('E2_MCI20_vs_3H1', 'E2_MCI10_vs_3H1'), ('E2_MCI40_vs_3H1', 'E2_MCI20_vs_3H1'), ('E2_MCI40_vs_3H1', 'E2_MCI10_vs_3H1'), ('E2_MCI20_vs_3H1', 'E2_MCI5_vs_3H1'),
             ('E2_MCI10_vs_3H1', 'E2_MCU10_vs_3H1'), ('E2_MCI10_vs_3H1', 'E2_MCIplay10_vs_3H1'), ('E2_MCIplay10_vs_3H1', 'E2_MCIbid40_vs_3H1')]
    for a, b in pairs:
        ga, gb = _gload(a), _gload(b)
        if ga is None or gb is None: continue
        m = ga.merge(gb, on='deal', suffixes=('_a', '_b')); dlt = m.focal_a - m.focal_b
        pr.append(dict(first=a.replace('E2_', '').replace('_vs_3H1', ''), second=b.replace('E2_', '').replace('_vs_3H1', ''), common_deals=len(m),
                       first_minus_second_ppr=round(float(dlt.mean()), 4), ci95=round(float(1.96 * dlt.std(ddof=1) / math.sqrt(len(m))), 4)))
    if pr:
        o2 = pd.DataFrame(pr); o2.to_csv(f'{O}/strength_vs_K_paired.csv', index=False); print('\n   paired on common deals (same seat, same opponents):'); print(o2.to_string(index=False))

def h1_among_mc():
    fa, fb = f'{O}/games_H1_vs_3MCI10.csv', f'{O}/games_MCI10_n4.csv'
    if not (os.path.exists(fa) and os.path.exists(fb)): return
    a = pd.read_csv(fa); a = a[a.table == 0]; b = pd.read_csv(fb); b = b[b.table == 0]
    m = a.merge(b, on='deal', suffixes=('_h', '_m')); G = len(m)
    rows = []
    d0 = (m.score_phys0_h - m.score_phys0_m) / 15.0
    rows.append(dict(contrast='H1 in a seat minus MCI:10 in the same seat (three MCI:10 opponents, same deals)', deals=G, points_per_round=round(float(d0.mean()), 3), ci95=round(float(1.96 * d0.std(ddof=1) / math.sqrt(G)), 3)))
    opp = (m[['score_phys1_h', 'score_phys2_h', 'score_phys3_h']].to_numpy(float) - m[['score_phys1_m', 'score_phys2_m', 'score_phys3_m']].to_numpy(float)).mean(axis=1) / 15.0
    rows.append(dict(contrast='each MCI:10 opponent when one MCI:10 is replaced by H1', deals=G, points_per_round=round(float(opp.mean()), 3), ci95=round(float(1.96 * opp.std(ddof=1) / math.sqrt(G)), 3)))
    sc = m[['score_phys0_h', 'score_phys1_h', 'score_phys2_h', 'score_phys3_h']].to_numpy(float); mx = sc.max(axis=1); win = (sc[:, 0] == mx) / (sc == mx[:, None]).sum(axis=1)
    rows.append(dict(contrast='share of games won by the single H1 (chance 0.25)', deals=G, points_per_round=round(float(win.mean()), 4), ci95=round(float(1.96 * win.std(ddof=1) / math.sqrt(G)), 4)))
    wi = (sc[:, 0] - sc[:, 1:].mean(axis=1)) / 15.0
    rows.append(dict(contrast='H1 minus the mean of its three MCI:10 opponents (same table)', deals=G, points_per_round=round(float(wi.mean()), 3), ci95=round(float(1.96 * wi.std(ddof=1) / math.sqrt(G)), 3)))
    out = pd.DataFrame(rows); out.to_csv(f'{O}/h1_among_mc.csv', index=False)
    print('\n== E2 one H1 among three MCI:10'); print(out.to_string(index=False))


# ---------------------------------------------------------------- copy the final tables next to REPORT.md
def publish():
    import shutil
    same = ['card_values_n4.csv', 'card_values_n4_by_length.csv', 'card_values_n4_by_seat.csv', 'card_values_other_n.csv', 'tournaments.csv', 'tournaments_by_band.csv',
            'tournaments_by_handsize.csv', 'strength_vs_K.csv', 'strength_vs_K_paired.csv', 'h1_among_mc.csv', 'bidrule_ablation.csv', 'bidrule_ablation_by_handsize.csv',
            'position.csv', 'position_other_n.csv', 'bidsum.csv', 'bidsum_other_n.csv', 'skill_luck.csv', 'skill_luck_other_n.csv', 'human_rule.csv', 'human_rule_fit.csv',
            'human_rule_vs_mc_bids.csv', 'human_rule_tournament.csv', 'variant_dealer.csv', 'bid_tricks_joint.csv', 'bid_tricks_joint_by_seat.csv', 'bid_tricks_joint_H1.csv',
            'bid_tricks_joint_by_seat_H1.csv']
    renamed = {'bidcmp.csv': 'bid_comparison_hands.csv', 'rounds_MCI10_n4.csv': 'mc_selfplay_rounds.csv', 'games_MCI10_n4.csv': 'mc_selfplay_games.csv'}
    n = 0
    for f in same:
        if os.path.exists(f'{O}/{f}'): shutil.copyfile(f'{O}/{f}', f); n += 1
        else: print('missing', f)
    for a, b in renamed.items():
        if os.path.exists(f'{O}/{a}'): shutil.copyfile(f'{O}/{a}', b); n += 1
        else: print('missing', a)
    print(f'published {n} tables next to REPORT.md')

if __name__ == '__main__':
    steps = sys.argv[1:] or ['all']
    for st in steps:
        if st == 'all':
            for f in (cards, position, bidsum, joint, tournaments, kcurve, h1_among_mc, skill, bidrules, variant): f()
        else:
            globals()[st]()
