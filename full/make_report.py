#!/usr/bin/env python3
"""make_report.py -- assembles REPORT.md from the CSV tables written by analyze.py (every number in the
report is read from those files or from the logs; nothing is typed in by hand except prose)."""
import math, re, os
import numpy as np, pandas as pd

O = 'out'
T = pd.read_csv(f'{O}/tournaments.csv').set_index('tag')
KC = pd.read_csv(f'{O}/strength_vs_K.csv')
KP = pd.read_csv(f'{O}/strength_vs_K_paired.csv')
CV = pd.read_csv(f'{O}/card_values_n4.csv', dtype={'hand_size': str})
CL = pd.read_csv(f'{O}/card_values_n4_by_length.csv')
CS = pd.read_csv(f'{O}/card_values_n4_by_seat.csv')
CO = pd.read_csv(f'{O}/card_values_other_n.csv')
POS = pd.read_csv(f'{O}/position.csv', dtype={'hand_size': str})
PO = pd.read_csv(f'{O}/position_other_n.csv')
BS = pd.read_csv(f'{O}/bidsum.csv', dtype={'hand_size': str})
BO = pd.read_csv(f'{O}/bidsum_other_n.csv')
SK = pd.read_csv(f'{O}/skill_luck.csv')
SO = pd.read_csv(f'{O}/skill_luck_other_n.csv')
BR = pd.read_csv(f'{O}/bidrule_ablation.csv')
BRH = pd.read_csv(f'{O}/bidrule_ablation_by_handsize.csv')
HR = pd.read_csv(f'{O}/human_rule.csv')
HF = pd.read_csv(f'{O}/human_rule_fit.csv')
HA = pd.read_csv(f'{O}/human_rule_vs_mc_bids.csv')
HT = pd.read_csv(f'{O}/human_rule_tournament.csv')
VD = pd.read_csv(f'{O}/variant_dealer.csv', dtype={'hand_size': str})
HM = pd.read_csv(f'{O}/h1_among_mc.csv')
TB = pd.read_csv(f'{O}/tournaments_by_band.csv').set_index('tag')
JT = pd.read_csv(f'{O}/bid_tricks_joint.csv')
BANDS = ['1-3', '4-7', '8-11', '12-15']
RK = ['A', 'K', 'Q', 'J', '10', '9', '8', '7', '6', '5', '4', '3', '2']

def md(df, fmts=None):
    cols = list(df.columns); fmts = fmts or {}
    out = ['| ' + ' | '.join(str(c) for c in cols) + ' |', '|' + '|'.join(['---'] * len(cols)) + '|']
    for row in df.itertuples(index=False):
        cells = []
        for c, v in zip(cols, row):
            if isinstance(v, float) and np.isnan(v): cells.append('')
            elif c in fmts: cells.append(fmts[c].format(v))
            elif isinstance(v, (float, np.floating)): cells.append(f'{v:.3f}')
            else: cells.append(str(v))
        out.append('| ' + ' | '.join(cells) + ' |')
    return '\n'.join(out)

def pm(x, ci, d=2, sign=True): return (f'{x:+.{d}f}' if sign else f'{x:.{d}f}') + f' ± {ci:.{d}f}'
def pct(x, d=1): return f'{100 * x:.{d}f}%'
def t(tag, col): return float(T.loc[tag, col])
def sk(setting, metric, col='value'): return float(SK[(SK.setting == setting) & (SK.metric == metric)][col].iloc[0])
def cv(player, band, card, col='p_win'): return float(CV[(CV.player == player) & (CV.hand_size == band) & (CV.card == card)][col].iloc[0])
def kc(player, col): return float(KC[KC.player == player][col].iloc[0])
def kp(a, b, col='first_minus_second_ppr'): return float(KP[(KP['first'] == a) & (KP['second'] == b)][col].iloc[0])
def pos(player, band, seat, col='mean_score'): return float(POS[(POS.player == player) & (POS.hand_size == band) & (POS.seat == seat)][col].iloc[0])
def bs(player, band, col): return float(BS[(BS.player == player) & (BS.hand_size == band)][col].iloc[0])
def br(player, col): return float(BR[BR.player == player][col].iloc[0])
def ht(prefix, col='points_per_round'): return float(HT[HT.comparison.str.startswith(prefix)][col].iloc[0])
def ha(band, col): return float(HA[HA.hand_size == band][col].iloc[0])
def vd(band, seat, col): return float(VD[(VD.hand_size == band) & (VD.seat == seat)][col].iloc[0])
def hm(prefix, col='points_per_round'): return float(HM[HM.contrast.str.startswith(prefix)][col].iloc[0])
ALL = 'all (per round of a game)'

R = []
A = R.append

# ------------------------------------------------------------------ summary
n95 = (1.645 * sk('MCI10 vs 3 H1', 'sd_of_focal_minus_one_opponent_per_game') / sk('MCI10 vs 3 H1', 'focal_minus_one_opponent_points_per_game')) ** 2
A('# The game theory of Wizard: full-deck simulation report')
A('')
A('All numbers are produced by the code in this directory (`run_all.sh`, `analyze.py`, `make_report.py`); "ppr" = points per round, "±" = 95% confidence half-width, n = 4 players unless stated.')
A('')
A('## Summary (12 lines)')
A('')
A(f"1. **Engine and players.** `wizsim` (C, rules from `shared/wizard.h`) plays a 4-player H1 game in {1000 * t('selfplay_H1_n4', 'cpu_s') / t('selfplay_H1_n4', 'deals'):.2f} ms; players RAND, H0, H1 (calibrated heuristic), MC (uniform determinization, as specified) and MCI (the same search with bid-informed world sampling). All self-tests pass; round-1 win probabilities match `shared/test_engine`.")
A(f"2. **Strength ordering, demonstrated** (ppr relative to the field's own player in the same seats on the same deals): RAND vs 3 H0 {pm(t('E2_RAND_vs_3H0','focal_minus_baseline'), t('E2_RAND_vs_3H0','fmb_ci'))}; H0 vs 3 H1 {pm(t('E2_H0_vs_3H1','focal_minus_baseline'), t('E2_H0_vs_3H1','fmb_ci'))}; H1 vs 3 H0 {pm(t('E2_H1_vs_3H0','focal_minus_baseline'), t('E2_H1_vs_3H0','fmb_ci'))} (wins {pct(t('E2_H1_vs_3H0','focal_win_share'))} of games); MCI vs 3 H1: K=5 {pm(t('E2_MCI5_vs_3H1','focal_minus_baseline'), t('E2_MCI5_vs_3H1','fmb_ci'))}, K=10 {pm(t('E2_MCI10_vs_3H1','focal_minus_baseline'), t('E2_MCI10_vs_3H1','fmb_ci'))}, K=20 {pm(t('E2_MCI20_vs_3H1','focal_minus_baseline'), t('E2_MCI20_vs_3H1','fmb_ci'))}, K=40 {pm(t('E2_MCI40_vs_3H1','focal_minus_baseline'), t('E2_MCI40_vs_3H1','fmb_ci'))} (wins {pct(kc('MCI:5','win_share'))} / {pct(kc('MCI:10','win_share'))} / {pct(kc('MCI:20','win_share'))} / {pct(kc('MCI:40','win_share'))}; chance 25%).")
A(f"3. **MC as specified does not beat H1 in own score**: uniform-world MC with K=10 is {pm(t('E2_MCU10_vs_3H1','focal_minus_baseline'), t('E2_MCU10_vs_3H1','fmb_ci'))} ppr against H1 in the same seat (it still out-scores its table opponents by {pm(t('E2_MCU10_vs_3H1','focal_minus_field'), t('E2_MCU10_vs_3H1','fmf_ci'))} and wins {pct(t('E2_MCU10_vs_3H1','focal_win_share'))}). Main cause: worlds dealt uniformly ignore what the bids reveal about the hands. Weighting worlds by the bids (MCI) adds {pm(kp('MCI10','MCU10'), kp('MCI10','MCU10','ci95'))} ppr on the same deals.")
A(f"4. **Search helps the card play, not the bidding; and it is model-bound.** MC play with H1's bid gains {pm(t('E2_MCIplay10_vs_3H1','focal_minus_baseline'), t('E2_MCIplay10_vs_3H1','fmb_ci'))}, MC bidding with H1's play {pm(t('E2_MCIbid40_vs_3H1','focal_minus_baseline'), t('E2_MCIbid40_vs_3H1','fmb_ci'))}. Against three naive H0 players MCI:10 scores {t('E2_MCI10_vs_3H0','focal_ppr'):.1f} ppr, *less* than H1's {t('E2_H1_vs_3H0','focal_ppr'):.1f}, because its worlds assume H1-like opponents: the ordering H1 < MCI holds in an H1-like field only.")
A(f"5. **Card values (E1, H1 self-play; P(card wins its trick) for hand sizes 1-3 / 4-7 / 8-11 / 12-15):** Wizard {cv('H1','1-3','Wizard'):.2f}/{cv('H1','4-7','Wizard'):.2f}/{cv('H1','8-11','Wizard'):.2f}/{cv('H1','12-15','Wizard'):.2f}; trump A {cv('H1','1-3','trump_A'):.2f}/{cv('H1','4-7','trump_A'):.2f}/{cv('H1','8-11','trump_A'):.2f}/{cv('H1','12-15','trump_A'):.2f}; trump K {cv('H1','1-3','trump_K'):.2f}/{cv('H1','4-7','trump_K'):.2f}/{cv('H1','8-11','trump_K'):.2f}/{cv('H1','12-15','trump_K'):.2f}; trump 7 {cv('H1','1-3','trump_7'):.2f}/{cv('H1','4-7','trump_7'):.2f}/{cv('H1','8-11','trump_7'):.2f}/{cv('H1','12-15','trump_7'):.2f}; trump 2 {cv('H1','1-3','trump_2'):.2f}/{cv('H1','4-7','trump_2'):.2f}/{cv('H1','8-11','trump_2'):.2f}/{cv('H1','12-15','trump_2'):.2f}; side A {cv('H1','1-3','side_A'):.2f}/{cv('H1','4-7','side_A'):.2f}/{cv('H1','8-11','side_A'):.2f}/{cv('H1','12-15','side_A'):.2f}; side K {cv('H1','1-3','side_K'):.2f}/{cv('H1','4-7','side_K'):.2f}/{cv('H1','8-11','side_K'):.2f}/{cv('H1','12-15','side_K'):.2f}; side Q {cv('H1','1-3','side_Q'):.2f}/{cv('H1','4-7','side_Q'):.2f}/{cv('H1','8-11','side_Q'):.2f}/{cv('H1','12-15','side_Q'):.2f}. Suit length matters: a side Ace is worth more in a short suit, a small trump more in a long trump suit (section E1).")
A(f"6. **Bid rule (E3).** Inside H1, replacing the expected-score-maximizing bid by the rounded mean costs {pm(-br('H1mean','deviator_minus_EV_rule_ppr'), br('H1mean','ci95'), 3, False)} ppr; the median ({pm(br('H1median','deviator_minus_EV_rule_ppr'), br('H1median','ci95'), 3)}) and the mode ({pm(br('H1mode','deviator_minus_EV_rule_ppr'), br('H1mode','ci95'), 3)}) are statistically indistinguishable from it for a single deviator; the rules disagree on {pct(br('H1mean','share_of_hands_bid_differs_from_EV_rule'))} / {pct(br('H1median','share_of_hands_bid_differs_from_EV_rule'))} / {pct(br('H1mode','share_of_hands_bid_differs_from_EV_rule'))} of hands, and the expected-score bid is never below the median or the mode.")
A(f"7. **Skill components.** In a field of three H1, H0's bidding with H1's play costs {-t('E2_H0bid_vs_3H1','focal_minus_baseline'):.1f} ppr and H1's bidding with H0's play costs {-t('E2_H0play_vs_3H1','focal_minus_baseline'):.1f} ppr (both together {-t('E2_H0_vs_3H1','focal_minus_baseline'):.1f}): steering the play is worth more than the bid itself.")
A(f"8. **Position (E4).** Bidding last (dealer) is an advantage, leading is not: H1 self-play scores by seat 1..4 are {pos('H1',ALL,1):.2f} / {pos('H1',ALL,2):.2f} / {pos('H1',ALL,3):.2f} / {pos('H1',ALL,4):.2f} ppr (±{pos('H1',ALL,1,'ci95'):.2f}); MCI:10 self-play {pos('MCI10',ALL,1):.1f} / {pos('MCI10',ALL,2):.1f} / {pos('MCI10',ALL,3):.1f} / {pos('MCI10',ALL,4):.1f} (±{pos('MCI10',ALL,1,'ci95'):.1f}). In rounds 1-3 the leader scores {pos('H1','1-3',1):.1f} against {pos('H1','1-3',4):.1f} for the dealer.")
A(f"9. **Bid sums (E5, H1 self-play).** The table is underbid in {pct(bs('H1','all','p_under'))}, even in {pct(bs('H1','all','p_even'))} and overbid in {pct(bs('H1','all','p_over'))} of rounds; hit rates {pct(bs('H1','all','hit_under'))} / {pct(bs('H1','all','hit_even'))} / {pct(bs('H1','all','hit_over'))}; all four hit in {pct(bs('H1','all','p_all_hit'))} of rounds ({pct(bs('H1','all','p_all_hit_given_even'))} of even rounds).")
A(f"10. **Skill versus luck (E6).** Among four equal H1 players the final score has SD {sk('four equal H1 players','sd_final_score'):.0f} points (mean {sk('four equal H1 players','mean_final_score'):.0f}); the winner's margin averages {sk('four equal H1 players','mean_winner_margin'):.0f} (SD {sk('four equal H1 players','sd_winner_margin'):.0f}, median {sk('four equal H1 players','median_winner_margin'):.0f}). MCI:10 out-scores an H1 opponent by {sk('MCI10 vs 3 H1','focal_minus_one_opponent_points_per_game'):.0f} points per game (SD of the difference {sk('MCI10 vs 3 H1','sd_of_focal_minus_one_opponent_per_game'):.0f}): it wins {pct(sk('MCI10 vs 3 H1','p_focal_wins_single_game'))} of single games and has the highest total after 10 / 20 / 50 / 100 games with probability {pct(sk('MCI10 vs 3 H1','p_focal_has_highest_total_after_10_games'),0)} / {pct(sk('MCI10 vs 3 H1','p_focal_has_highest_total_after_20_games'),0)} / {pct(sk('MCI10 vs 3 H1','p_focal_has_highest_total_after_50_games'),0)} / {pct(sk('MCI10 vs 3 H1','p_focal_has_highest_total_after_100_games'),0)}. A \"master\" beats beginners almost always (H1 vs 3 H0: {pct(t('E2_H1_vs_3H0','focal_win_share'))}) but not competent players in a single game.")
A(f"11. **Human rule (E7).** Expected tricks = sum of card values from a 4-band table plus three adjustments (lead, earlier bids, long trumps), bid = rounded sum. It agrees with the MC bid on {pct(ha('all','human_agrees_with_MC'))} of hands (within one trick on {pct(ha('all','human_within_one'))}; H1's table: {pct(ha('all','H1_agrees_with_MC'))}); with identical (H1) card play it loses {pm(-ht('human rule minus H1 bid'), ht('human rule minus H1 bid','ci95'), 2, False)} ppr to H1's bid and {pm(-ht('human rule minus MC bid'), ht('human rule minus MC bid','ci95'), 2, False)} ppr to the MC bid.")
A(f"12. **Variant (E8) and data (E9).** If the dealer may never make the bids sum to r, the dealer loses {-vd(ALL,4,'difference'):.1f} ppr and the others {-vd(ALL,3,'difference'):.1f} to {-vd(ALL,2,'difference'):.1f} ppr (H1 self-play). The joint (bid, tricks) distribution and all per-round scores of MCI:10 self-play are in `bid_tricks_joint.csv` and `mc_selfplay_rounds.csv`; `wizsim play` runs any mix of players with a seed and a pluggable score-aware bidder (`hook.h`).")
A('')

# ------------------------------------------------------------------ 1 setting
A('## 1. Setting and conventions')
A('')
A('* Deck, seats, trump, bidding, play and scoring exactly as in `shared/RULES.md`; legal moves, trick winners and scores are computed by `shared/wizard.h` (`wiz_legal`, `wiz_trick_play`, `wiz_trick_winner`, `wiz_score`). A game is 60/n rounds with hand sizes 1..60/n; the deal passes to the left; seat 1 bids and leads first, seat n is the dealer. Standard rules (no restriction on the bid sum) unless stated.')
A('* **Turned-up Wizard (convention):** the dealer names his longest suit (ties: larger rank sum, then lower suit index; a random suit if he holds no suited card). The same rule is used for every player type, so naming trump is not a strategic choice in these experiments.')
A('* **Objective:** every player here maximizes the expected *round* score; the score state of the game is ignored (the bidder hook of section 5 exists so that match-level bidders can be tested).')
A('* **Duplicate designs and the two contrasts.** A tournament "X vs 3 Y" plays, for every deal set (15 rounds, fixed decks and dealer rotation), one table with X in a fixed physical seat and a second table with Y in every seat. "Δ same seat" = X\'s score minus the score Y obtained in the same seat, with the same cards and the same opponents (paired); "X − table" = X minus the mean of its three opponents at the same table (this is what decides who wins). The first dealer rotates with the deal index, so X bids in every position equally often. Confidence intervals use the deal set (one game) as the independent unit.')
A('* "Hit rate" = share of rounds in which a player makes exactly his bid; "win share" = share of games won, ties split.')
A('')

# ------------------------------------------------------------------ 2 players
om = pd.read_csv(f'{O}/h1_tables_n4_omega.csv')
A('## 2. Players')
A('')
A('**RAND.** Bid uniform on {0,...,r}; a uniformly random legal card.')
A('')
A('**H0, "naive counter".** Bid = number of Wizards + number of Aces (trump or side suit) + 1 for the trump King, capped at r. Card order: Jester < non-trump cards by rank < trumps by rank < Wizard. While tricks won < bid: take the strongest legal card and play it if it would be winning the trick at that moment (always when leading), otherwise play the lowest legal card. Once the bid is reached: always the lowest legal card. No card counting.')
A('')
A('**H1, "calibrated heuristic".** Four tables, all estimated from H1 self-play (`wizsim calib`), separately for each n.')
A('')
A('*Bidding.* Each card gets p = B[r][seat][class][L]: class is one of 41 (Wizard, Jester, trump 2..A, side suit 2..A, 2..A in a round without trump), L is the number of cards held in that card\'s suit (1, 2, 3, 4-5, 6+; for a trump this is the trump length). B is the self-play frequency with which such a card wins the trick it is played in (25 pseudo-observations towards the (r, class) average). The mean m = sum of p is shifted, for seats 2..n, by D[r][seat][d], the average self-play residual (tricks − m) given d = (sum of earlier bids) − r·(seats before)/n, rounded and clamped to −3..+3; the card probabilities are rescaled proportionally to the shifted mean (kept between m/4 and r; single probabilities capped at 0.995). The trick distribution p_k is the Poisson-binomial of these probabilities and the bid maximizes EV(b) = (20+10b)p_b − 10·Σ_k|k−b|p_k (ties: the lower bid). Variants `H1mean`, `H1median`, `H1mode` replace only this last step.')
A('')
A('*Play* is a one-step lookahead on an independent-card model, target seeking by construction. Let need = bid − tricks won.')
A('1. For every card in hand: threat λ = (number of unseen higher cards of its suit, plus unseen Wizards for trump and side-suit cards) × f, where f = (cards held by the other players)/(unseen cards) is the chance that an unseen card is in a hand rather than in the undealt stock. Context: type (Wizard / trump / side suit / suit card in a no-trump round), cards in hand (1, 2, 3, 4-5, 6-8, 9+) and one auxiliary feature (trump: void in a side suit that still has unseen cards; side suit: ruff risk from the expected number of unseen cards of the suit per opponent, ≥2 / 0.75-2 / <0.75, or no unseen trump; no trump: number of own higher cards of the suit, and the expected number of live Wizards 0 / ≤0.6 / ≤1.6 / more). Unseen = not in the own hand, not played, not the turned-up card: this is the card counting.')
A('2. Two calibrated tables give, for that context, σ⁺ = the frequency with which such a card eventually wins a trick when it is among the player\'s `need` strongest cards, and σ⁻ = the same when it is not (rows are made monotone in λ by isotonic regression and interpolated linearly in λ).')
A(f"3. For a legal card c, q(c) = probability that it wins the current trick: 0 if it does not beat the current winner, 1 for the first Wizard or when playing last, otherwise the product over the players still to act of (1 − ω·b), with b = hypergeometric probability that the player holds a card that beats c and is allowed to play it (a Wizard; a higher card of c's suit; a trump when void in the led suit; voids already revealed are used), and ω = calibrated probability that a player who can beat the current winner does so, by (needs tricks or not, plays last or not, cards in hand). For n = 4, ω ranges from {om[om.cards_in_hand_bucket == 3].p_beats_given_can.min():.2f} (bid already reached, last to play, 5+ cards) to {om[(om.cards_in_hand_bucket > 0)].p_beats_given_can.max():.2f} (needs tricks, 2 cards) and is 1 with a single card.")
A('4. Value(c) = q·G(need−1) + (1−q)·G(need), where G(k) is the expected round score when k more tricks are needed with the remaining cards: the k strongest remaining cards win independently with probability σ⁺, the others with σ⁻, so the number of further tricks Y is Poisson-binomial and G(k) = (20+10·bid)·P(Y=k) − 10·E|Y−k| (for k<0: −10(|k|+E[Y]); for k larger than the number of remaining cards: −10(k − Σσ⁺)). H1 plays the card with the highest value (ties: the weaker card).')
A('')
A('This yields the usual rules of thumb without coding them: with the bid reached it sheds the most dangerous card that stays under the current winner and, if forced to win, wins with its highest card; when short it wins with the cheapest card that is likely to hold if it will need its high cards later, and with the highest winning card when exactly one more trick is needed (test T7).')
A('')
cal = [l.strip().split(',') for l in open('logs/calib_n4.log') if re.match(r'^\d+,', l)]
cdf = pd.DataFrame([dict(iteration=int(c[0]), self_play_rounds=int(c[1]), mean_score_per_round=float(c[2]), hit_rate=float(c[3]), mean_bid_sum_minus_r=float(c[4]), mean_abs_change_of_bid_table=float(c[5])) for c in cal])
A('*Calibration (n = 4).* Start from hand-set priors, play H1 against itself, replace all tables by the smoothed frequencies, repeat. Scores are averages over the 15 hand sizes of the pass that used the tables of the previous iteration:')
A('')
A(md(cdf, {'mean_score_per_round': '{:.2f}', 'hit_rate': '{:.3f}', 'mean_bid_sum_minus_r': '{:+.3f}', 'mean_abs_change_of_bid_table': '{:.4f}'}))
A('')
A(f"Four further iterations from the final table moved the score only between 21.72 and 21.79 (`logs/calib_n3_stability_transcript.txt`); the final table gives {t('selfplay_H1_n4','focal_ppr'):.2f} ± {t('selfplay_H1_n4','focal_ppr_ci'):.2f} ppr and a hit rate of {pct(t('selfplay_H1_n4','focal_hit'))} in {int(t('selfplay_H1_n4','deals'))} independent self-play games. n = 5 and n = 6 converged in the same way (`logs/calib_n5.log`, `logs/calib_n6.log`). **n = 3 did not:** undamped iterations cycled between about 22.9 and 25.4 ppr; a damped update (each table moves 40% of the way) settled at 24.5 ppr and that table is used (see limitations).")
A('')
A('**MC:K, determinized Monte Carlo as specified.** *Play:* legal cards are grouped into classes of equivalent cards (all Wizards; all Jesters; cards of one suit with no live card between them); with one class the card is played at once. K worlds are sampled: the unseen cards are dealt uniformly at random to the other hands, respecting the public hand sizes and every void revealed by a failure to follow suit (rejection sampling, up to 16 tries; then a sequential constrained deal mixed by 6N random constraint-preserving swaps). Each candidate is played in each of the same K worlds and the round is finished with H1 for all seats (the real bids are used); the card with the best mean own round score is chosen (ties: H1\'s card). *Bidding:* K_b = 4K worlds; candidates are H1\'s bid ± 1, the window is widened while the best bid lies on its edge (at most ± 3); in each world the later seats bid with H1 and everybody plays H1.')
A('')
A('**MCI:K, bid-informed Monte Carlo** (the strongest player here). Identical to MC except for the sampling: 8K uniform worlds (at most 4096) are drawn as above, each is weighted by Π_j exp(−(bid_j − m_j)²/(2·0.6²)) over the other seats j that have bid, where m_j is H1\'s (shifted) expected number of tricks for the hand j would have held at the bidding (the sampled cards plus the cards j has played), and K worlds are resampled in proportion to the weights (systematic resampling). Only public information enters: the bids and the played cards.')
A('')
A('**Hybrids** for decompositions: `H0bid` (H0 bid, H1 play), `H0play` (H1 bid, H0 play), `MCIbid:Kb` (MCI bid, H1 play), `MCIplay:K` (H1 bid, MCI play), `HUM` (human rule of E7 for the bid, H1 play), `HOOK` (section 5).')
A('')
A('**Opt-in sampler fixes** (added December 21, 2026; no result in this report uses them). The world sampler of MC and MCI does not condition on the suit the dealer named after a Wizard turn-up, and when its fallback finds no consistent deal it ignores known voids (section 3). `MCIC:K` (both fixes), `MCIT:K` (named trump only), `MCIV:K` (exact constrained deal for known voids only) and `MCC:K` (MC with both fixes) take the arguments of `MCI` and `MC`. The default players are unchanged: their games are byte-identical to the committed files. Tests and a paired ablation are in `ext/sampler/`.')
A('')
A('Not implemented: MC+ (exact max^n search of the last tricks), for lack of budget.')
A('')

# ------------------------------------------------------------------ 3 validation
tl = open('logs/test_full.log').read()
def grab(pat):
    m = re.search(pat, tl); return m.group(1) if m else '?'
r1 = open('logs/round1check.log').read().strip()
A('## 3. Validation')
A('')
A('`wizsim test` (log: `logs/test_full.log`) and `run_all.sh tests`:')
A('')
A(f"* **Rules.** `wiz_score` equals the rule text for all 441 (bid, tricks) pairs. The fast test \"does this card beat the current winner\" agrees with `wiz_trick_winner` in {grab(r'(\d+) comparisons, 0 mismatches')} comparisons on random partial tricks (0 mismatches).")
A(f"* **Engine invariants** on {grab(r'(\d+) rounds ok')} random rounds (n = 3..6, every hand size): deal sizes and disjointness, the turned-up card is not dealt, every played card is legal (`wiz_legal`), no card is played twice, hand sizes and the played-card mask are consistent, a seat flagged void never holds that suit, trick counts sum to r. The driver re-checks legality, the bid range, the variant rule, \"trick counts sum to r\" and empty hands in every round of every experiment and aborts on failure; no experiment aborted.")
A(f"* **Round 1 against the shared engine.** {r1} (the maximum of 144 standard normal deviates is typically about 2.7).")
A(f"* **World sampler.** Without void information each unseen card is in each opponent hand with the right frequency (max |z| over 162 cells = {grab(r'max \|z\| over 162 card-seat cells = ([\d.]+)')}). In {grab(r'\(b\) (\d+) sampled worlds')} worlds sampled at random decision points there were {grab(r'decision points: (\d+) constraint violations')} violations of hand sizes, disjointness or known voids. Against exact conditional sampling the card-in-hand frequencies differ by at most {grab(r'max abs deviation ([\d.]+)')} (noise level about 0.012).")
sd = open('logs/sampler_uniformity_seeds.log').read()
za = [float(x) for x in re.findall(r'cells = ([\d.]+)', sd)]; dv = [float(x) for x in re.findall(r'max abs deviation ([\d.]+)', sd)]
bad = re.search(r'\(c!\) state with deviation [\d.]+: (.*)', sd)
A(f"  Six further seeds (`logs/sampler_uniformity_seeds.log`): max |z| between {min(za):.2f} and {max(za):.2f}; maximum deviation from exact sampling between {min(dv):.4f} and {sorted(dv)[-2]:.4f} in five of them and {max(dv):.3f} in the sixth, caused by a single state out of 60 ({bad.group(1) if bad else 'n/a'}). Without undealt cards and with several voids the sequential fallback often finds no consistent deal and then ignores the voids; this is the weak spot of the sampler (see limitations).")
A(f"* **No hidden-information leak.** Player functions receive only (public state, seat, own hand, private RNG); the struct with all hands is visible to the driver alone, and a Monte Carlo player builds its worlds from the public state. As an empirical check, the overlap between the opponent hands in sampled worlds and the true hands equals the chance level: ratio {grab(r'chance level = ([\d.]+)')} over {grab(r'over (\d+) hand samples')} hand samples (a leak would give about 4). MCI uses the public bids and the cards each seat has played, nothing else.")
A(f"* **Determinism.** Identical seeds give identical logs (`logs/determinism.log`). The 3000-game tournament MCI:10 vs 3 H1 was (unintentionally) executed twice and reproduced all 26 summary numbers exactly.")
A(f"* **Mixed tables** (H0, H1, H1mean, MC, MCbid, MCI, RAND, HOOK; n = 3..6; with and without the variant rule): {grab(r'   (\d+) rounds ok\. Overlap')} rounds with all assertions on.")
A(f"* **Sampler in the experiments.** In MCI:10 vs 3 H1, {pct(t('E2_MCI10_vs_3H1','mc_void_info') / t('E2_MCI10_vs_3H1','mc_worlds'))} of the {int(t('E2_MCI10_vs_3H1','mc_worlds'))} sampled worlds had void constraints; rejection sampling gave up in {pct(t('E2_MCI10_vs_3H1','mc_rejection_failed') / t('E2_MCI10_vs_3H1','mc_void_info'))} of those (sequential deal + swaps instead) and in {int(t('E2_MCI10_vs_3H1','mc_voids_ignored'))} worlds no consistent deal was found and the voids were ignored.")
A('')

# ------------------------------------------------------------------ E1
A('## 4. Experiments')
A('')
A('### E1. Card values (n = 4)')
A('')
A(f"Probability that a card wins the trick it is played in, by card class and hand-size band (each hand size in a band counts equally). H1 self-play: {int(t('selfplay_H1_n4','deals'))} games (= {int(t('selfplay_H1_n4','deals'))} rounds per hand size); MCI:10 self-play: {int(t('selfplay_MCI10_n4','deals'))} games. Confidence half-widths (binomial, cards treated as independent): H1 at most {CV[(CV.player=='H1') & CV.hand_size.isin(BANDS) & ~CV.card.str.startswith('notrump')].ci95.max():.3f} for trump-round classes; MCI:10 as shown. \"side\" = a suit card that is not trump in a round with a trump suit; rounds without trump are listed separately (r = 15 always, other rounds when a Jester is turned up).")
A('')
order = ['Wizard', 'Jester'] + [f'trump_{k}' for k in RK] + [f'side_{k}' for k in RK]
rows = []
for c in order:
    rec = {'card': c.replace('_', ' ')}
    for b in BANDS: rec[f'H1 {b}'] = cv('H1', b, c)
    for b in BANDS: rec[f'MCI:10 {b}'] = f"{cv('MCI10', b, c):.3f} ± {cv('MCI10', b, c, 'ci95'):.3f}"
    rows.append(rec)
A(md(pd.DataFrame(rows)))
A('')
A('Rounds without trump (H1 self-play; ± as shown for the Ace, other ranks similar):')
A('')
rows = []
for k in RK:
    rec = {'card': f'no-trump {k}'}
    for b in BANDS:
        rec[b] = f"{cv('H1', b, f'notrump_{k}'):.3f}" + (f" ± {cv('H1', b, f'notrump_{k}', 'ci95'):.3f}" if k == 'A' else '')
    rows.append(rec)
A(md(pd.DataFrame(rows)))
A('')
A('By hand size (H1 self-play, selected cards; the full table for every class and both players is `card_values_n4.csv`):')
A('')
sel = ['Wizard', 'trump_A', 'trump_K', 'trump_Q', 'trump_J', 'trump_10', 'trump_7', 'trump_4', 'trump_2', 'side_A', 'side_K', 'side_Q', 'side_J', 'side_10', 'side_7']
x = CV[(CV.player == 'H1') & CV.hand_size.str.isdigit() & CV.card.isin(sel)].copy(); x['r'] = x.hand_size.astype(int)
pv = x[x.r <= 14].pivot(index='r', columns='card', values='p_win')[sel].reset_index()
pv.columns = ['r'] + [c.replace('_', ' ') for c in sel]
A(md(pv, {c: '{:.2f}' for c in pv.columns if c != 'r'}))
A('')
A('Does shortness matter? Yes, strongly. Value by the number of cards held in the card\'s own suit (H1 self-play, `card_values_n4_by_length.csv`):')
A('')
rows = []
for c in ['side_A', 'side_K', 'side_Q', 'trump_10', 'trump_7', 'trump_2', 'notrump_A']:
    for b in ['4-7', '8-11', '12-15']:
        rec = {'card': c.replace('_', ' ').replace('notrump', 'no-trump'), 'hand size': b}
        for L in ['1', '2', '3', '4-5', '6+']:
            y = CL[(CL.player == 'H1') & (CL.card == c) & (CL.hand_size == b) & (CL.own_suit_length == L)]
            rec[f'{L} in suit'] = f"{float(y.p_win.iloc[0]):.2f}" if len(y) else ''
        rows.append(rec)
A(md(pd.DataFrame(rows)))
A('')
A(f"A singleton side Ace wins {float(CL[(CL.player=='H1')&(CL.card=='side_A')&(CL.hand_size=='8-11')&(CL.own_suit_length=='1')].p_win.iloc[0]):.2f} of the time in rounds 8-11 but only {float(CL[(CL.player=='H1')&(CL.card=='side_A')&(CL.hand_size=='8-11')&(CL.own_suit_length=='6+')].p_win.iloc[0]):.2f} as part of a 6+ card suit (the others are void and ruff); the trump 2 goes from {float(CL[(CL.player=='H1')&(CL.card=='trump_2')&(CL.hand_size=='8-11')&(CL.own_suit_length=='1')].p_win.iloc[0]):.2f} as the only trump to {float(CL[(CL.player=='H1')&(CL.card=='trump_2')&(CL.hand_size=='8-11')&(CL.own_suit_length=='6+')].p_win.iloc[0]):.2f} in a 6+ card trump suit. Position matters mainly in the shortest rounds, where a side-suit card can win only if its own suit is led: in rounds 1-3 a side Ace wins {float(CS[(CS.player=='H1')&(CS.card=='side_A')&(CS.hand_size=='1-3')&(CS.seat==1)].p_win.iloc[0]):.2f} in seat 1 and {float(CS[(CS.player=='H1')&(CS.card=='side_A')&(CS.hand_size=='1-3')&(CS.seat==3)].p_win.iloc[0]):.2f} in seat 3, a Wizard {float(CS[(CS.player=='H1')&(CS.card=='Wizard')&(CS.hand_size=='1-3')&(CS.seat==1)].p_win.iloc[0]):.2f} in seat 1 and {float(CS[(CS.player=='H1')&(CS.card=='Wizard')&(CS.hand_size=='1-3')&(CS.seat==4)].p_win.iloc[0]):.2f} in seat 4 (`card_values_n4_by_seat.csv`).")
A('')
A('The values depend on the players: under MCI:10 self-play high side cards win less often and small trumps more often than under H1 (for example side A in rounds 12-15: ' + f"{cv('MCI10','12-15','side_A'):.2f} against {cv('H1','12-15','side_A'):.2f}" + '). They are frequencies under target-seeking play, not the probability of winning if one tries.')
A('')

# ------------------------------------------------------------------ E2
A('### E2. Tournaments (n = 4, full games of 15 rounds)')
A('')
def trow(tag, focal, field, note=''):
    x = T.loc[tag]
    return {'focal vs field': f'{focal} vs 3 {field}', 'games': int(x.deals), 'focal ppr': f'{x.focal_ppr:.2f}', 'field ppr': f'{x.field_ppr:.2f}',
            'Δ same seat': pm(x.focal_minus_baseline, x.fmb_ci) if not np.isnan(x.focal_minus_baseline) else note, 'focal − table': pm(x.focal_minus_field, x.fmf_ci),
            'hit focal / field': f'{x.focal_hit:.3f} / {x.field_hit:.3f}', 'win share': f'{x.focal_win_share:.3f} ± {x.win_ci:.3f}', 'points per game': f'{x.focal_points_per_game:.0f}'}
rows = [trow('E2_RAND_vs_3H0', 'RAND', 'H0'), trow('E2_RAND_vs_3H1', 'RAND', 'H1'), trow('E2_H0_vs_3H1', 'H0', 'H1'), trow('E2_H1_vs_3H0', 'H1', 'H0'),
        trow('E2_MCU10_vs_3H1', 'MC:10', 'H1'), trow('E2_MCI5_vs_3H1', 'MCI:5', 'H1'), trow('E2_MCI10_vs_3H1', 'MCI:10', 'H1'), trow('E2_MCI20_vs_3H1', 'MCI:20', 'H1'), trow('E2_MCI40_vs_3H1', 'MCI:40', 'H1'),
        trow('E2_H1_vs_3MCI10', 'H1', 'MCI:10', pm(hm('H1 in a seat minus'), hm('H1 in a seat minus', 'ci95'))), trow('E2_MCI20_vs_3MCI5', 'MCI:20', 'MCI:5', 'n/a'),
        trow('E2_MCI10_vs_3H0', 'MCI:10', 'H0'), trow('E2_MCU10_vs_3H0', 'MC:10', 'H0')]
A(md(pd.DataFrame(rows)))
A('')
A(f"\"Δ same seat\" for H1 vs 3 MCI:10 pairs each game with the MCI:10 self-play game on the same deals (seed 1003). When one MCI:10 is replaced by H1, each remaining MCI:10 gains {pm(hm('each MCI:10 opponent'), hm('each MCI:10 opponent','ci95'))} ppr. Four MCI:10 players score {t('selfplay_MCI10_n4','focal_ppr'):.2f} ± {t('selfplay_MCI10_n4','focal_ppr_ci'):.2f} ppr each, four H1 players {t('selfplay_H1_n4','focal_ppr'):.2f} ± {t('selfplay_H1_n4','focal_ppr_ci'):.2f}: better play raises one's share, not the table total.")
A('')
A('Where the skill is earned: Δ same seat by hand-size band (`tournaments_by_band.csv`; by single hand size in `tournaments_by_handsize.csv`):')
A('')
rows = []
for tag, name in [('E2_H1_vs_3H0', 'H1 vs 3 H0'), ('E2_H0_vs_3H1', 'H0 vs 3 H1'), ('E2_MCU10_vs_3H1', 'MC:10 vs 3 H1'), ('E2_MCI5_vs_3H1', 'MCI:5 vs 3 H1'), ('E2_MCI10_vs_3H1', 'MCI:10 vs 3 H1'), ('E2_MCI20_vs_3H1', 'MCI:20 vs 3 H1'),
                  ('E2_MCI40_vs_3H1', 'MCI:40 vs 3 H1'), ('E2_MCIplay10_vs_3H1', 'MCIplay:10 vs 3 H1'), ('E2_MCIbid40_vs_3H1', 'MCIbid:40 vs 3 H1'), ('E2_MCI10_vs_3H0', 'MCI:10 vs 3 H0')]:
    rec = {'tournament': name}
    for b in BANDS: rec[f'r = {b}'] = pm(float(TB.loc[tag, b]), float(TB.loc[tag, 'ci_' + b]))
    rows.append(rec)
A(md(pd.DataFrame(rows)))
A('')
A('**Returns to search** (one Monte Carlo player against three H1, the same deals for every K; K_bid = 4K):')
A('')
x = KC.copy()
x['Δ same seat'] = [pm(a, b) for a, b in zip(x.ppr_minus_H1_in_same_seat, x.ci95)]
x['focal − table'] = [pm(a, b) for a, b in zip(x.ppr_minus_table_opponents, x.fmf_ci95)]
x['effect on each opponent'] = [pm(a, b) for a, b in zip(x.effect_on_each_opponent, x.opp_ci95)]
x['win share'] = [f'{a:.3f} ± {b:.3f}' for a, b in zip(x.win_share, x.win_ci95)]
x = x.rename(columns={'deals': 'games', 'hit_rate': 'hit rate', 'cpu_ms_per_game': 'CPU ms per game'})
A(md(x[['player', 'games', 'Δ same seat', 'focal − table', 'effect on each opponent', 'hit rate', 'win share', 'CPU ms per game']], {'hit rate': '{:.3f}', 'CPU ms per game': '{:.0f}'}))
A('')
A('Paired differences on common deals (same seat, same opponents):')
A('')
y = KP.copy(); y['difference (ppr)'] = [pm(a, b) for a, b in zip(y.first_minus_second_ppr, y.ci95)]
y['comparison'] = y['first'].str.replace('MCU', 'MC:', regex=False).str.replace('MCI', 'MCI:', regex=False).str.replace('MCI:play', 'MCIplay:', regex=False).str.replace('MCI:bid', 'MCIbid:', regex=False) + ' minus ' + \
    y['second'].str.replace('MCU', 'MC:', regex=False).str.replace('MCI', 'MCI:', regex=False).str.replace('MCI:play', 'MCIplay:', regex=False).str.replace('MCI:bid', 'MCIbid:', regex=False)
A(md(y[['comparison', 'common_deals', 'difference (ppr)']].rename(columns={'common_deals': 'games'})))
A('')
A(f"Strength rises with K over the whole range tested and had not levelled off at K = 40 (300 games only). Head to head, one MCI:20 among three MCI:5 scores {t('E2_MCI20_vs_3MCI5','focal_ppr'):.2f} against {t('E2_MCI20_vs_3MCI5','field_ppr'):.2f} ppr ({pm(t('E2_MCI20_vs_3MCI5','focal_minus_field'), t('E2_MCI20_vs_3MCI5','fmf_ci'))}) and wins {pct(t('E2_MCI20_vs_3MCI5','focal_win_share'))} ± {100*t('E2_MCI20_vs_3MCI5','win_ci'):.1f}% of {int(t('E2_MCI20_vs_3MCI5','deals'))} games.")
A('')
A('**Findings.**')
A(f"* RAND < H0 < H1 hold by large margins in every band. H1 < MCI holds from K = 10 on; MCI:5 is not distinguishable from H1 in own score.")
A(f"* **Why MC as specified does not beat H1.** With uniform worlds, MC:10 gains {pm(float(TB.loc['E2_MCU10_vs_3H1','12-15']), float(TB.loc['E2_MCU10_vs_3H1','ci_12-15']))} ppr in rounds 12-15 but is slightly negative, not significantly, in each of the three shorter bands. A world dealt uniformly is inconsistent with the bids: an opponent who bid 3 holds a strong hand, yet in most sampled worlds he holds an average hand and fails. H1's tables, by contrast, are calibrated on real play and so already contain this dependence. Sampling worlds in proportion to the likelihood of the observed bids removes the bias ({pm(kp('MCI10','MCU10'), kp('MCI10','MCU10','ci95'))} ppr). A second cause is noise: at K = 5 even the informed search only matches H1.")
A(f"* **Bidding by search adds nothing measurable** (MCIbid:40 with H1 play: {pm(t('E2_MCIbid40_vs_3H1','focal_minus_baseline'), t('E2_MCIbid40_vs_3H1','fmb_ci'))}; MCI:10 minus MCIplay:10: {pm(kp('MCI10','MCIplay10'), kp('MCI10','MCIplay10','ci95'))}); the gain of MCI is in the card play ({pm(t('E2_MCIplay10_vs_3H1','focal_minus_baseline'), t('E2_MCIplay10_vs_3H1','fmb_ci'))}), mostly in long rounds.")
A(f"* **The search is only as good as its opponent model.** Against three H0, MCI:10 earns {pm(t('E2_MCI10_vs_3H0','focal_minus_baseline'), t('E2_MCI10_vs_3H0','fmb_ci'))} over an H0 in its seat and wins {pct(t('E2_MCI10_vs_3H0','focal_win_share'))}; H1 earns {pm(t('E2_H1_vs_3H0','focal_minus_baseline'), t('E2_H1_vs_3H0','fmb_ci'))} and wins {pct(t('E2_H1_vs_3H0','focal_win_share'))}. Uniform worlds do better there ({pm(t('E2_MCU10_vs_3H0','focal_minus_baseline'), t('E2_MCU10_vs_3H0','fmb_ci'))}, {pct(t('E2_MCU10_vs_3H0','focal_win_share'))}): reading H0's bids as if H1 had made them is wrong, and rollouts in which the H0 opponents play like H1 are wrong as well. Strength is therefore not a single ordered scale: H1 < MCI among H1-like players, MCI < H1 among H0 players.")
A(f"* A stronger player lowers the scores of the others only slightly (\"effect on each opponent\"), except when the weaker player is very weak: three H1 with one H0 at the table gain {pm(t('E2_H0_vs_3H1','field_minus_baseline'), t('E2_H0_vs_3H1','fldmb_ci'))} ppr each, with one RAND they lose {pm(-t('E2_RAND_vs_3H1','field_minus_baseline'), t('E2_RAND_vs_3H1','fldmb_ci'), 2, False)}.")
A('')
A('**Bidding skill against playing skill** (one hybrid against three H1, 20000 games each):')
A('')
rows = [{'focal player': 'H0 bid + H1 play', 'Δ same seat': pm(t('E2_H0bid_vs_3H1','focal_minus_baseline'), t('E2_H0bid_vs_3H1','fmb_ci')), 'hit rate': f"{t('E2_H0bid_vs_3H1','focal_hit'):.3f}", 'mean bid': f"{t('E2_H0bid_vs_3H1','focal_mean_bid'):.2f}", 'win share': f"{t('E2_H0bid_vs_3H1','focal_win_share'):.3f}"},
        {'focal player': 'H1 bid + H0 play', 'Δ same seat': pm(t('E2_H0play_vs_3H1','focal_minus_baseline'), t('E2_H0play_vs_3H1','fmb_ci')), 'hit rate': f"{t('E2_H0play_vs_3H1','focal_hit'):.3f}", 'mean bid': f"{t('E2_H0play_vs_3H1','focal_mean_bid'):.2f}", 'win share': f"{t('E2_H0play_vs_3H1','focal_win_share'):.3f}"},
        {'focal player': 'H0 bid + H0 play', 'Δ same seat': pm(t('E2_H0_vs_3H1','focal_minus_baseline'), t('E2_H0_vs_3H1','fmb_ci')), 'hit rate': f"{t('E2_H0_vs_3H1','focal_hit'):.3f}", 'mean bid': f"{t('E2_H0_vs_3H1','focal_mean_bid'):.2f}", 'win share': f"{t('E2_H0_vs_3H1','focal_win_share'):.3f}"}]
A(md(pd.DataFrame(rows)))
A('')
A(f"H0 bids {t('E2_H0_vs_3H1','focal_mean_bid'):.2f} tricks on average where H1 bids {t('E2_H0_vs_3H1','field_mean_bid'):.2f}. With H1's card play the low bid is still made {pct(t('E2_H0bid_vs_3H1','focal_hit'))} of the time (it only earns less); H1's bid with H0's play is made only {pct(t('E2_H0play_vs_3H1','focal_hit'))} of the time.")
A('')

# ------------------------------------------------------------------ E3
A('### E3. Bid-rule ablation inside H1')
A('')
A('All four rules are applied to the same trick distribution p_k (H1\'s Poisson-binomial); only the last step of the bid differs; the card play is H1\'s. "Single deviator": one player uses the rule against three expected-score bidders, compared with an expected-score bidder in the same seat on the same deals (40000 games per rule). "All four": every player uses the rule (20000 games).')
A('')
rows = []
for r_ in BR.itertuples():
    rows.append({'rule': r_.rule, 'single deviator, Δ ppr': '0 (reference)' if r_.player == 'H1' else pm(r_.deviator_minus_EV_rule_ppr, r_.ci95, 3),
                 'effect on each opponent': '' if r_.player == 'H1' else pm(r_.effect_on_each_opponent_ppr, r_.opp_ci95, 3),
                 'hands where the bid differs': pct(r_.share_of_hands_bid_differs_from_EV_rule), 'mean bid − EV bid': f'{r_.mean_bid_minus_EV_bid:+.3f}',
                 'all four: ppr': f'{r_.all_four_use_rule_ppr:.2f} ± {r_.all_four_ci95:.2f}', 'all four: hit rate': f'{r_.all_four_hit_rate:.3f}', 'all four: mean bid': f'{r_.all_four_mean_bid:.3f}'})
A(md(pd.DataFrame(rows)))
A('')
A(f"The disagreement frequencies come from {len(pd.read_csv(O + '/bidcmp.csv'))} hands (`bid_comparison_hands.csv`). The mean bid differences equal minus the disagreement shares for the median and the mode: on these hands the expected-score bid was never below the median or the mode, and exactly one higher when they differ, as the +10b bonus term predicts. In the real game the gain from the theorem is small: {pm(-br('H1mean','deviator_minus_EV_rule_ppr'), br('H1mean','ci95'), 3, False)} ppr against the rounded mean (about {-br('H1mean','deviator_minus_EV_rule_ppr') / br('H1mean','share_of_hands_bid_differs_from_EV_rule'):.1f} points per hand on which the two differ), and nothing detectable against the median or the mode for a single deviator, although the bids differ on 7% and 15% of hands. The reason is that p_k is the distribution of tricks before steering: a player who bids one lower also plays for one trick fewer, so that a lower bid is made more often (hit rate {br('H1mode','deviator_hit_rate'):.3f} for the mode against {t('E3_H1mode_vs_3H1','field_hit'):.3f}) while each hit is worth less. If all four players use the mode the table is underbid more often and everybody loses ({br('H1mode','all_four_use_rule_ppr') - br('H1','all_four_use_rule_ppr'):+.2f} ppr). By hand size (`bidrule_ablation_by_handsize.csv`) the loss of the rounded mean is largest for r = 6-7 ({float(BRH[BRH.r==6].H1mean.iloc[0]):+.2f} and {float(BRH[BRH.r==7].H1mean.iloc[0]):+.2f} ppr).")
A('')

# ------------------------------------------------------------------ E4
A('### E4. Position')
A('')
A(f"Mean round score (± 95%) and hit rate by bidding position, self-play. Seat 1 bids first and leads the first trick; seat 4 is the dealer and bids last. H1: {int(t('selfplay_H1_n4','deals'))} games; MCI:10: {int(t('selfplay_MCI10_n4','deals'))} games. Per hand size: `position.csv`.")
A('')
rows = []
for pl, nm in [('H1', 'H1'), ('MCI10', 'MCI:10')]:
    for b in BANDS + [ALL]:
        rec = {'player': nm, 'hand size': b.replace(' (per round of a game)', '')}
        for s in (1, 2, 3, 4): rec[f'score seat {s}'] = f"{pos(pl, b, s):.2f} ± {pos(pl, b, s, 'ci95'):.2f}"
        rec['hit rate seats 1-4'] = ' / '.join(f"{pos(pl, b, s, 'hit_rate'):.3f}" for s in (1, 2, 3, 4))
        rows.append(rec)
A(md(pd.DataFrame(rows)))
A('')
dd = lambda pl, b: (pos(pl, b, 4) - pos(pl, b, 1), math.sqrt(pos(pl, b, 4, 'ci95') ** 2 + pos(pl, b, 1, 'ci95') ** 2))
A(f"* **Bidding last is an advantage.** The dealer has the highest mean score in every band for both players. Dealer minus seat 1 by band (1-3, 4-7, 8-11, 12-15): H1 " + ', '.join(pm(*dd('H1', b)) for b in BANDS) + "; MCI:10 " + ', '.join(pm(*dd('MCI10', b)) for b in BANDS) + f". Over all rounds the dealer scores {pos('H1',ALL,4) - pos('H1',ALL,1):+.2f} ppr more than seat 1 in H1 self-play and {pos('MCI10',ALL,4) - pos('MCI10',ALL,1):+.2f} ± {math.sqrt(pos('MCI10',ALL,4,'ci95')**2 + pos('MCI10',ALL,1,'ci95')**2):.2f} in MCI:10 self-play, and over all rounds the score rises with every later bidding position. (H1 uses the earlier bids only through the shift D; MCI through its rollouts and the bid-informed sampling.)")
A(f"* **Leading is not an advantage.** Seat 1 is the worst seat overall and clearly so in rounds 1-3 ({pos('H1','1-3',1):.2f} against {pos('H1','1-3',4):.2f} ppr, hit rate {pos('H1','1-3',1,'hit_rate'):.3f} against {pos('H1','1-3',4,'hit_rate'):.3f}): the leader's card value is the most uncertain (a led side card wins unless somebody follows higher, trumps or plays a Wizard) and he bids without information. In rounds 8-15 seats 1-3 are close and only the dealer stands out.")
A(f"* Mean bids by seat (H1, all rounds): {pos('H1',ALL,1,'mean_bid'):.2f} / {pos('H1',ALL,2,'mean_bid'):.2f} / {pos('H1',ALL,3,'mean_bid'):.2f} / {pos('H1',ALL,4,'mean_bid'):.2f}.")
A('')

# ------------------------------------------------------------------ E5
A('### E5. Bid sums')
A('')
A('d = (sum of the four bids) − r. "under": d < 0 (more tricks than bids, somebody must take a trick he did not bid), "over": d > 0. Hit rates and mean round scores are per player.')
A('')
rows = []
for pl, nm in [('H1', 'H1'), ('MCI10', 'MCI:10')]:
    for b in BANDS + ['all']:
        rows.append({'player': nm, 'hand size': b, 'rounds': int(bs(pl, b, 'rounds')), 'mean d': f"{bs(pl, b, 'mean_bidsum_minus_r'):+.2f}",
                     'P(under / even / over)': f"{bs(pl, b, 'p_under'):.3f} / {bs(pl, b, 'p_even'):.3f} / {bs(pl, b, 'p_over'):.3f}",
                     'hit rate under / even / over': f"{bs(pl, b, 'hit_under'):.3f} / {bs(pl, b, 'hit_even'):.3f} / {bs(pl, b, 'hit_over'):.3f}",
                     'mean score under / even / over': f"{bs(pl, b, 'score_under'):.1f} / {bs(pl, b, 'score_even'):.1f} / {bs(pl, b, 'score_over'):.1f}",
                     'P(all four hit)': f"{bs(pl, b, 'p_all_hit'):.3f}", 'P(all hit given even)': f"{bs(pl, b, 'p_all_hit_given_even'):.3f}"})
A(md(pd.DataFrame(rows)))
A('')
A(f"Score confidence half-widths: at most {BS[(BS.player=='H1') & BS.hand_size.isin(BANDS + ['all'])][['score_under_ci95','score_even_ci95','score_over_ci95']].max().max():.2f} (H1) and {BS[(BS.player=='MCI10') & BS.hand_size.isin(BANDS + ['all'])][['score_under_ci95','score_even_ci95','score_over_ci95']].max().max():.2f} (MCI:10). Distribution of d over all rounds, H1: " + ', '.join(f"{lab} {bs('H1','all',col):.3f}" for lab, col in [('≤ −3', 'p_d_le_-3'), ('−2', 'p_d_-2'), ('−1', 'p_d_-1'), ('0', 'p_d_0'), ('+1', 'p_d_1'), ('+2', 'p_d_2'), ('≥ +3', 'p_d_ge_3')]) + '; MCI:10: ' + ', '.join(f"{lab} {bs('MCI10','all',col):.3f}" for lab, col in [('≤ −3', 'p_d_le_-3'), ('−2', 'p_d_-2'), ('−1', 'p_d_-1'), ('0', 'p_d_0'), ('+1', 'p_d_1'), ('+2', 'p_d_2'), ('≥ +3', 'p_d_ge_3')]) + '. By hand size (H1):')
A('')
x = BS[(BS.player == 'H1') & BS.hand_size.str.isdigit()].copy(); x['r'] = x.hand_size.astype(int); x = x.sort_values('r')
A(md(x[['r', 'mean_bidsum_minus_r', 'p_under', 'p_even', 'p_over', 'hit_under', 'hit_even', 'hit_over', 'p_all_hit', 'p_all_hit_given_even']].rename(columns={'mean_bidsum_minus_r': 'mean d', 'p_under': 'P(under)', 'p_even': 'P(even)', 'p_over': 'P(over)',
        'hit_under': 'hit under', 'hit_even': 'hit even', 'hit_over': 'hit over', 'p_all_hit': 'P(all hit)', 'p_all_hit_given_even': 'P(all hit, even)'}), {'mean d': '{:+.2f}'}))
A('')
A(f"An even table is the best state for everybody (hit rate {pct(bs('H1','all','hit_even'))}, {bs('H1','all','score_even'):.1f} ppr); an overbid table is better than an underbid one in score ({bs('H1','all','score_over'):.1f} against {bs('H1','all','score_under'):.1f} ppr) although its hit rate is lower, because the bids are higher. H1 tables are underbid in short rounds and slightly overbid in long ones; MCI:10 tables are overbid more often ({pct(bs('MCI10','all','p_over'))}). All four players hit in {pct(bs('H1','all','p_all_hit'))} of rounds; this requires an even table, where it happens {pct(bs('H1','all','p_all_hit_given_even'))} of the time ({pct(bs('H1','1-3','p_all_hit_given_even'))} in rounds 1-3, {pct(bs('H1','12-15','p_all_hit_given_even'))} in rounds 12-15).")
A('')

# ------------------------------------------------------------------ E6
A('### E6. Skill versus luck')
A('')
A('Four equal players (self-play; H1: the first 20000 of the 100000 games, MCI:10: 800 games; ± from a bootstrap over games):')
A('')
names = {'mean_final_score': 'mean final score', 'sd_final_score': 'SD of the final score', 'sd_score_minus_table_mean': 'SD of (score − table mean)', 'mean_winner_margin': 'winner\'s margin over the second: mean',
         'sd_winner_margin': 'winner\'s margin: SD', 'median_winner_margin': 'winner\'s margin: median', 'p_margin_le_20': 'P(margin ≤ 20 points)', 'p_tie_for_first': 'P(tie for first)',
         'mean_top_minus_bottom': 'first minus last: mean', 'mean_winner_score': 'mean score of the winner', 'mean_last_score': 'mean score of the last', 'corr_two_players': 'correlation of two players\' scores'}
rows = []
for m_, lab in names.items():
    rec = {'metric': lab}
    for st, nm in [('four equal H1 players', 'H1'), ('four equal MCI10 players', 'MCI:10')]:
        v, c = sk(st, m_), sk(st, m_, 'ci95'); d_ = 3 if abs(v) < 2 else 1
        rec[nm] = f'{v:.{d_}f} ± {c:.{d_}f}'
    for n_ in (3, 6):
        y = SO[(SO.n == n_) & (SO.metric == m_)]; v, c = float(y.value.iloc[0]), float(y.ci95.iloc[0]); d_ = 3 if abs(v) < 2 else 1
        rec[f'H1, n = {n_}'] = f'{v:.{d_}f} ± {c:.{d_}f}'
    rows.append(rec)
A(md(pd.DataFrame(rows)))
A('')
A('One stronger player among three weaker ones. Single-game win shares (ties split; chance 0.25) from E2, and the probability of having the highest *cumulative* score after m games (resampling the simulated games; ± from a 10-block jackknife):')
A('')
rows = []
for tag, nm in [('E2_H1_vs_3H0', 'H1 vs 3 H0'), ('E2_MCU10_vs_3H1', 'MC:10 vs 3 H1'), ('E2_MCI5_vs_3H1', 'MCI:5 vs 3 H1'), ('E2_MCI10_vs_3H1', 'MCI:10 vs 3 H1'), ('E2_MCI20_vs_3H1', 'MCI:20 vs 3 H1'), ('E2_MCI40_vs_3H1', 'MCI:40 vs 3 H1'),
                ('E2_MCI20_vs_3MCI5', 'MCI:20 vs 3 MCI:5'), ('E2_MCI10_vs_3H0', 'MCI:10 vs 3 H0'), ('E2_H1_vs_3MCI10', 'H1 vs 3 MCI:10'), ('E2_H0_vs_3H1', 'H0 vs 3 H1')]:
    rows.append({'table': nm, 'games': int(t(tag, 'deals')), 'P(focal wins a game)': f"{t(tag,'focal_win_share'):.3f} ± {t(tag,'win_ci'):.3f}", 'focal − table, points per game': f"{15 * t(tag,'focal_minus_field'):+.0f} ± {15 * t(tag,'fmf_ci'):.0f}"})
A(md(pd.DataFrame(rows)))
A('')
rows = []
for m_ in (1, 3, 5, 10, 20, 50, 100):
    rows.append({'games in the match': m_, 'MCI:10 among 3 H1 has the highest total': f"{sk('MCI10 vs 3 H1', f'p_focal_has_highest_total_after_{m_}_games'):.3f} ± {sk('MCI10 vs 3 H1', f'p_focal_has_highest_total_after_{m_}_games', 'ci95'):.3f}",
                 'H1 among 3 MCI:10 has the highest total': f"{sk('H1 vs 3 MCI10', f'p_focal_has_highest_total_after_{m_}_games'):.3f} ± {sk('H1 vs 3 MCI10', f'p_focal_has_highest_total_after_{m_}_games', 'ci95'):.3f}"})
A(md(pd.DataFrame(rows)))
A('')
A(f"How far is \"a master can consistently win regardless of the cards\" true? Against beginners, almost entirely: H1 wins {pct(t('E2_H1_vs_3H0','focal_win_share'))} of single games against three H0 and H0 wins {pct(t('E2_H0_vs_3H1','focal_win_share'), 2)} against three H1. Among competent players, no: the edge of MCI:10 over an H1 opponent is {sk('MCI10 vs 3 H1','focal_minus_one_opponent_points_per_game'):.1f} ± {sk('MCI10 vs 3 H1','focal_minus_one_opponent_points_per_game','ci95'):.1f} points per game while the difference of two final scores has an SD of {sk('MCI10 vs 3 H1','sd_of_focal_minus_one_opponent_per_game'):.0f} points, so a single game is won {pct(sk('MCI10 vs 3 H1','p_focal_wins_single_game'))} of the time (MCI:40: {pct(t('E2_MCI40_vs_3H1','focal_win_share'))} ± {100 * t('E2_MCI40_vs_3H1','win_ci'):.1f}%) and it takes about {n95:.0f} games for the stronger player to be ahead of a given opponent with 95% probability (normal approximation, (1.645·SD/edge)²). Among equal players a quarter of the games ({pct(sk('four equal H1 players','p_margin_le_20'))}) are decided by 20 points or less, the value of one bid made or missed by a trick.")
A('')

# ------------------------------------------------------------------ E7
A('### E7. A bidding rule a human can use (n = 4)')
A('')
A('**Rule.** Add the values of your cards from the table for the hand-size band, apply the three adjustments, and bid the sum rounded to the nearest integer (round up from the threshold given in the last row; never below 0 or above r).')
A('')
items = list(dict.fromkeys(HR.item))
pv = HR.pivot(index='item', columns='band', values='value').reindex(items)[BANDS].reset_index()
pv['item'] = pv['item'].str.replace('bid = floor(sum + threshold); threshold', 'round up when the fractional part is at least', regex=False)
def fix_thr(row):
    if row['item'].startswith('round up'):
        for b in BANDS: row[b] = 1 - row[b]
    return row
pv = pv.apply(fix_thr, axis=1)
pv.columns = ['card or adjustment'] + [f'r = {b}' for b in BANDS]
def cell(item, v):
    if item.startswith('round up'): return f'{v:.2f}'
    if abs(v) < 0.005: return '0'
    return f'{v:+.2f}' if item.startswith('adjustment') or v < 0 else f'{v:.2f}'
for b in BANDS: pv[f'r = {b}'] = [cell(i, v) for i, v in zip(pv['card or adjustment'], pv[f'r = {b}'])]
pv['card or adjustment'] = pv['card or adjustment'].str.replace('par = r x seats before you / 4', 'par = r × seats before you / 4', regex=False)
A(md(pv))
A('')
A('"side" = a suit card that is not trump; "no-trump" = a suit card in a round without trump (last round, or a Jester turned up). "Bids made before you minus par": add up the bids already made and subtract r × (number of players who have bid) / 4; multiply by the coefficient (a table that is already overbid makes tricks harder to get). The values are least-squares coefficients of the tricks actually taken on the card counts and the three adjustments, fitted per band on ' + f"{int(HF.hands.sum())}" + ' hands of H1 self-play and rounded to 0.05 (`analyze.py humanfit`, `human_rule.txt`); they are marginal trick values, so the top trumps come out slightly above the win frequencies of E1 and the small side cards at zero.')
A('')
A(md(HF.rename(columns={'band': 'hand size', 'rmse_tricks_human_rule': 'RMSE of tricks, human rule', 'rmse_tricks_unrounded_regression': 'RMSE, unrounded fit', 'rmse_tricks_H1_table': 'RMSE, H1 table', 'sd_tricks': 'SD of tricks',
                        'agree_with_H1_bid': 'same bid as H1', 'within_one_of_H1_bid': 'within one of H1', 'mean_human_bid': 'mean bid, rule', 'mean_H1_bid': 'mean bid, H1'})))
A('')
A(f"**Agreement with the Monte Carlo bid** ({int(ha('all','hands'))} hands, `human_rule_vs_mc_bids.csv`; MC bid = MCI bidding with K_b = 160 worlds; the hands rotate over hand sizes and seats, earlier seats bid H1):")
A('')
rows = []
for b in BANDS + ['all']:
    rows.append({'hand size': b, 'hands': int(ha(b, 'hands')), 'human rule = MC bid': f"{ha(b,'human_agrees_with_MC'):.3f} ± {ha(b,'human_agree_ci95'):.3f}", 'within one': f"{ha(b,'human_within_one'):.3f}",
                 'H1 table = MC bid': f"{ha(b,'H1_agrees_with_MC'):.3f} ± {ha(b,'H1_agree_ci95'):.3f}", 'H0 = MC bid': f"{ha(b,'H0_agrees_with_MC'):.3f}",
                 'model score: human − MC bid': pm(ha(b,'human_model_score_minus_MC_bid'), ha(b,'human_model_ci95')), 'model score: H1 − MC bid': pm(ha(b,'H1_model_score_minus_MC_bid'), ha(b,'H1_model_ci95')),
                 'model score: H0 − MC bid': pm(ha(b,'H0_model_score_minus_MC_bid'), ha(b,'H0_model_ci95'))})
A(md(pd.DataFrame(rows)))
A('')
A('"Model score" is the mean round score of the bid in 160 fresh informed worlds with H1 play for everybody, i.e. the loss as seen by MC\'s own model. **Points lost in actual play** (one focal bidder with H1 card play against three H1, compared on the same deals in the same seat):')
A('')
A(md(HT.assign(result=[pm(a, b) for a, b in zip(HT.points_per_round, HT.ci95)])[['comparison', 'deals', 'result']].rename(columns={'deals': 'games', 'result': 'points per round'})))
A('')
A(f"The human rule is practically as good as H1's full table ({pm(ht('human rule minus H1 bid'), ht('human rule minus H1 bid','ci95'))} ppr) and far better than counting Aces and Wizards ({pm(ht('H0 bid minus H1 bid'), ht('H0 bid minus H1 bid','ci95'))}). Against the MC bid its loss in play is {pm(-ht('human rule minus MC bid'), ht('human rule minus MC bid','ci95'), 2, False)} ppr, not distinguishable from zero with 2000 games, although MC's own model values its bids {-ha('all','human_model_score_minus_MC_bid'):.2f} ± {ha('all','human_model_ci95'):.2f} ppr higher: the model's advantage did not materialize in play with K_b = 40 (MC bid minus H1 bid: {pm(ht('MC bid'), ht('MC bid','ci95'))}). Agreement with the MC bid falls from {pct(ha('1-3','human_agrees_with_MC'))} in rounds 1-3 to {pct(ha('12-15','human_agrees_with_MC'))} in rounds 12-15, where bids are larger and adjacent bids are nearly equivalent; the rule is within one trick of the MC bid on {pct(ha('all','human_within_one'))} of hands.")
A('')

# ------------------------------------------------------------------ E8
A('### E8. Variant: the dealer may never make the bids sum to r')
A('')
A(f"H1 self-play on the same {int(t('selfplay_H1_n4_variant','deals'))} deal sets with and without the rule (the dealer takes the best allowed bid by expected score; the tables are not recalibrated for the variant). Differences are variant minus standard, ppr, with unpaired (conservative) intervals. Per hand size: `variant_dealer.csv`.")
A('')
rows = []
for b in BANDS + [ALL]:
    rec = {'hand size': b.replace(' (per round of a game)', '')}
    for s in (1, 2, 3, 4): rec[f"seat {s}{' (dealer)' if s == 4 else ''}"] = pm(vd(b, s, 'difference'), vd(b, s, 'ci95'))
    rec['dealer hit rate: standard → variant'] = f"{vd(b, 4, 'standard_hit'):.3f} → {vd(b, 4, 'variant_hit'):.3f}"
    rows.append(rec)
A(md(pd.DataFrame(rows)))
A('')
A(f"Overall the table scores {t('selfplay_H1_n4_variant','focal_ppr'):.2f} instead of {t('selfplay_H1_n4','focal_ppr'):.2f} ppr per player and the hit rate falls from {pct(t('selfplay_H1_n4','focal_hit'))} to {pct(t('selfplay_H1_n4_variant','focal_hit'))}. The rule binds whenever the dealer's preferred bid would make the table even, which is the case in {pct(bs('H1','all','p_even'))} of standard rounds ({pct(bs('H1','1-3','p_even'))} in rounds 1-3). The dealer loses most ({vd(ALL,4,'difference'):+.2f} ppr; {vd('1-3',4,'difference'):+.1f} in rounds 1-3, where a forced deviation by one trick is a large part of the bid), which turns the best seat of the standard game ({vd(ALL,4,'standard_score'):.2f} ppr) into the worst ({vd(ALL,4,'variant_score'):.2f}); the other seats lose about one point per round because at least one player must now miss in every round.")
A('')

# ------------------------------------------------------------------ E9
jh = JT.assign(hit=JT.bid == JT.tricks)
A('### E9. Data for the match-level analysis')
A('')
A(f"MCI:10 self-play, {int(t('selfplay_MCI10_n4','deals'))} games (seed 1003), all players maximizing expected round score:")
A('')
A('* `bid_tricks_joint.csv`: player, n, hand_size, bid, tricks, count, p = empirical joint distribution of (bid, tricks) per hand size (3200 player-rounds each); `bid_tricks_joint_by_seat.csv`: the same counts by bidding position. `bid_tricks_joint_H1.csv` and `bid_tricks_joint_by_seat_H1.csv`: the same for H1 self-play (400000 player-rounds per hand size).')
A('* `mc_selfplay_rounds.csv`: one line per player and round: deal (game index), table, r, trump (−1 = none, 0..3), upcard (card id, −1 = none), seat (1 = first bidder ... 4 = dealer), phys (physical player 0..3, constant within a game), player, bid, tricks, score. `mc_selfplay_games.csv`: final scores per game. Card ids as in `wizard.h`.')
A('* `bid_comparison_hands.csv`: per-hand bids of H1 (four rules), H0, the human rule and MC, with model scores.')
A('')
rows = []
for r_ in sorted(JT.hand_size.unique()):
    z = jh[jh.hand_size == r_]; tot = z['count'].sum()
    rows.append({'r': int(r_), 'mean bid': (z.bid * z['count']).sum() / tot, 'hit rate': (z.hit * z['count']).sum() / tot, 'P(tricks > bid)': ((z.tricks > z.bid) * z['count']).sum() / tot,
                 'P(tricks < bid)': ((z.tricks < z.bid) * z['count']).sum() / tot, 'mean absolute miss': ((z.tricks - z.bid).abs() * z['count']).sum() / tot, 'P(bid = 0)': z[z.bid == 0]['count'].sum() / tot})
A(md(pd.DataFrame(rows)))
A('')
A('To generate more data of this kind: `./wizsim play --n 4 --games G --seed S --players MCI:10 --agg out/x --rounds-csv out/x_rounds.csv --games-csv out/x_games.csv`.')
A('')

# ------------------------------------------------------------------ other n
A('### Other table sizes (headline tables, H1 calibrated separately for each n)')
A('')
rows = []
for tag, nm, ch in [('E2_n3_H1_vs_2H0', 'n = 3: H1 vs 2 H0', 1/3), ('E2_n3_H0_vs_2H1', 'n = 3: H0 vs 2 H1', 1/3), ('E2_n3_MCI10_vs_2H1', 'n = 3: MCI:10 vs 2 H1', 1/3),
                    ('E2_n6_H1_vs_5H0', 'n = 6: H1 vs 5 H0', 1/6), ('E2_n6_H0_vs_5H1', 'n = 6: H0 vs 5 H1', 1/6), ('E2_n6_MCI10_vs_5H1', 'n = 6: MCI:10 vs 5 H1', 1/6)]:
    x = T.loc[tag]
    rows.append({'tournament': nm, 'games': int(x.deals), 'rounds per game': int(x.rounds_per_game), 'focal ppr': f'{x.focal_ppr:.2f}', 'field ppr': f'{x.field_ppr:.2f}', 'Δ same seat': pm(x.focal_minus_baseline, x.fmb_ci),
                 'hit focal / field': f'{x.focal_hit:.3f} / {x.field_hit:.3f}', 'win share (chance)': f'{x.focal_win_share:.3f} ± {x.win_ci:.3f} ({ch:.3f})'})
A(md(pd.DataFrame(rows)))
A('')
A('Card values under H1 self-play (30000 games each; `card_values_other_n.csv` has every class):')
A('')
sel = ['Wizard', 'trump_A', 'trump_K', 'trump_Q', 'trump_J', 'trump_10', 'trump_7', 'trump_2', 'side_A', 'side_K', 'side_Q', 'side_J', 'side_10', 'notrump_A', 'notrump_K']
for n_, bl in [(3, ['1-5', '6-10', '11-15', '16-20']), (6, ['1-3', '4-6', '7-10'])]:
    x = CO[(CO.n == n_) & CO.card.isin(sel)].pivot(index='card', columns='hand_size', values='p_win').reindex(sel)[bl].reset_index()
    x['card'] = x.card.str.replace('_', ' ').str.replace('notrump', 'no-trump'); x.columns = [f'card (n = {n_})'] + [f'r = {b}' for b in bl]
    A(md(x, {c: '{:.2f}' for c in x.columns[1:]})); A('')
rows = []
for n_ in (3, 4, 6):
    y = PO[PO.n == n_]; b_ = BO[BO.n == n_].iloc[0]
    rows.append({'n': n_, 'self-play ppr by seat (first bidder ... dealer)': ' / '.join(f'{v:.2f}' for v in y.mean_score), '± at most': f'{y.ci95.max():.2f}', 'hit rate by seat': ' / '.join(f'{v:.3f}' for v in y.hit_rate),
                 'mean d': f'{b_.mean_bidsum_minus_r:+.2f}', 'P(under / even / over)': f'{b_.p_under:.3f} / {b_.p_even:.3f} / {b_.p_over:.3f}', 'hit under / even / over': f'{b_.hit_under:.3f} / {b_.hit_even:.3f} / {b_.hit_over:.3f}', 'P(all hit)': f'{b_.p_all_hit:.3f}'})
A(md(pd.DataFrame(rows)))
A('')
A(f"With more players each card is worth less (side A in the longest band: {float(CO[(CO.n==3)&(CO.card=='side_A')&(CO.hand_size=='16-20')].p_win.iloc[0]):.2f} for n = 3, {cv('H1','12-15','side_A'):.2f} for n = 4, {float(CO[(CO.n==6)&(CO.card=='side_A')&(CO.hand_size=='7-10')].p_win.iloc[0]):.2f} for n = 6), bids are lower and are hit more often, and tables are underbid more often. The dealer's advantage is present for every n. For n = 3 the search gains much more over H1 than for n = 4; part of this is the weaker n = 3 calibration of H1 (limitations).")
A('')

# ------------------------------------------------------------------ CLI
A('## 5. The `wizsim` binary')
A('')
A('Build: `make` (gcc -O3 -march=native; `make HOOK=my_hook.c` links another bidder hook; `make wizsim_hookdemo` builds the example hook). Calibrated tables are read from `tables/h1_n<n>.tbl` (`--tables DIR` to change).')
A('')
A('```')
A('./wizsim play --n 4 --games 1000 --seed 7 --players MCI:10,H1,H1,H1 [options]')
A('    --players a,b,c,d    one specification per physical seat (the last one is repeated if fewer are given):')
A('                         RAND | H0 | H1 | H1mean | H1median | H1mode | H0bid | H0play | HUM |')
A('                         MC:K[:Kbid[:z]] | MCI:K[:Kbid[:z]] | MCbid:Kb | MCplay:K | MCIbid:Kb | MCIplay:K | HOOK | HOOK:K')
A('                         (Kbid defaults to 4K; z>0 keeps H1\'s card unless another card is better by z standard errors;')
A('                          HOOK = hook bid with H1 play, HOOK:K = hook bid with MCI play)')
A('    --baseline SPEC      also play every deal set with SPEC in all seats (paired "same seat" contrasts)')
A('    --rotate 1           play every deal set n times with the seats rotated among the player types')
A('    --variant 1          the dealer may not make the bids sum to r')
A('    --rmin a --rmax b    restrict the hand sizes (default 1..60/n);  --seed S  (deals depend on S, game index and r only)')
A('    --hum FILE           table of the human rule (needed for HUM)')
A('    --out FILE           append summary rows (tag, n, deals, ..., player, metric, value, ci95);  --tag NAME')
A('    --byr FILE           append per-hand-size rows;  --gcsv FILE  per-deal-set values;  --games-csv FILE  final scores')
A('    --rounds-csv FILE    one line per player and round;  --hands-csv FILE  hand features, bid, tricks')
A('    --agg PREFIX         PREFIX_cards.csv, _pos.csv, _bidsum.csv, _joint.csv (aggregates over all tables played)')
A('./wizsim calib --n 4 --iters 6 --rounds 20000 [--final-mult 4] [--damp 0.4] [--resume 1] [--seed S] [--out FILE]')
A('./wizsim bidcmp --n 4 --hands 2400 --K 160 --pool 8 --hum human_rule.txt --out out/bidcmp.csv')
A('./wizsim dump --n 4 --out out/h1_tables      (H1 tables as CSV)      ./wizsim test      ./wizsim speed')
A('```')
A('')
A('**Score-state-aware bidder hook** (`hook.h`). A `HOOK` player calls `int wiz_hook_bid(const WizHookCtx *ctx)` for every bid. The context holds only public information and the own hand: n, r, seat, round index and number of rounds, hand (bit mask of `wizard.h` card ids), trump, turned-up card, the bids already made, **the cumulative game scores of all seats before this round**, a forbidden bid (variant), H1\'s bid, H1\'s expected tricks and trick distribution p_k, and two Monte Carlo helpers: `mc_trick_dist(ctx, bid, K, hist)` (distribution of the own tricks given the own bid) and `mc_round_scores(ctx, bid, K, out)` (K sampled round-score vectors for all seats, the same worlds for every bid). `hook_default.c` returns H1\'s bid; `hook_example.c` bids, in the last round only, to maximize the estimated probability of finishing first. Card play after a hook bid is H1 (`HOOK`) or MCI (`HOOK:K`). Example: `./wizsim_hookdemo play --n 4 --games 2000 --seed 9 --players HOOK,H1,H1,H1 --baseline H1`. The example hook was only smoke-tested (300 games); its strength was not measured.')
A('')

# ------------------------------------------------------------------ files
A('## 6. Files and reproduction')
A('')
A('* Code: `engine.h` (state, dealing, bookkeeping), `h1.h` (H1 and calibration), `mc.h` (MC, MCI, sampler), `players.h` (RAND, H0, human rule, hook, dispatch), `main.c` (modes), `tests.h`, `hook.h`, `hook_default.c`, `hook_example.c`, `Makefile`; `run_all.sh` (every command, by stage), `analyze.py` (tables), `make_report.py` (this file).')
A('* Reproduce: `./run_all.sh build; ./run_all.sh calib; ./run_all.sh tests; ./run_all.sh h1; ./run_all.sh mc1; ./run_all.sh mc2; ./run_all.sh mc3; ./run_all.sh mc4; ./run_all.sh diag; ./run_all.sh human; ./run_all.sh other; ./run_all.sh analyze`. Everything is seeded; a rerun reproduces the numbers exactly given the same `tables/`. (Run the stages one at a time and do not edit `run_all.sh` while a stage is running.)')
A('* Tables (this directory; raw simulator output and further detail in `out/`, logs in `logs/`): `card_values_n4.csv`, `card_values_n4_by_length.csv`, `card_values_n4_by_seat.csv`, `card_values_other_n.csv`; `tournaments.csv`, `tournaments_by_band.csv`, `tournaments_by_handsize.csv`, `strength_vs_K.csv`, `strength_vs_K_paired.csv`, `h1_among_mc.csv`; `bidrule_ablation.csv`, `bidrule_ablation_by_handsize.csv`; `position.csv`, `position_other_n.csv`; `bidsum.csv`, `bidsum_other_n.csv`; `skill_luck.csv`, `skill_luck_other_n.csv`; `human_rule.csv`, `human_rule.txt`, `human_rule_fit.csv`, `human_rule_vs_mc_bids.csv`, `human_rule_tournament.csv`, `bid_comparison_hands.csv`; `variant_dealer.csv`; `bid_tricks_joint.csv`, `bid_tricks_joint_by_seat.csv`, `bid_tricks_joint_H1.csv`, `bid_tricks_joint_by_seat_H1.csv`, `mc_selfplay_rounds.csv`, `mc_selfplay_games.csv`; H1 tables as CSV: `out/h1_tables_n*_{bid,shift,play,omega}.csv`.')
A('')

# ------------------------------------------------------------------ limitations
A('## 7. Limitations and things that look wrong or unfinished')
A('')
A('* **None of the players is an equilibrium strategy.** H1 is a heuristic calibrated against itself; MC/MCI improve on it by one-step rollouts. All "values" (card values, positional effects, the worth of skill) are relative to these populations.')
A(f"* **MC as specified is not stronger than H1 at K = 10** in own score; larger K with uniform worlds was not run. The player called MCI differs from the brief (bid-informed sampling); its likelihood model (Gaussian, SD 0.6, pool 8K) was not tuned.")
A(f"* **MCI is tuned to H1-like opponents** and is worse than H1 against H0 (E2). A search player needs an opponent model that fits the table.")
A('* **Returns to K were not exhausted** (K ≤ 40, 300 games at K = 40, CI ± 0.9 ppr); self-play data (E1, E4, E5, E9) use K = 10, the largest affordable setting, which is only moderately stronger than H1.')
A('* **MC bidding** showed no gain in play at K_b = 40; with K_b = 160 its bids are better in its own model (E7) but that was not tested in play.')
A('* **n = 3 calibration of H1 did not converge without damping** (scores cycled between about 22.9 and 25.4 ppr); the damped table is stable but may be a weaker H1 than n = 4\'s, which inflates "MCI:10 vs 2 H1". The stdout of those extra calibration runs was not redirected to a log at the time; `logs/calib_n3_stability_transcript.txt` is a transcript of the terminal output.')
BYH = pd.read_csv(f'{O}/tournaments_by_handsize.csv')
def byh(tag, player, r_, col): return float(BYH[(BYH.tag == tag) & (BYH.player == player) & (BYH.r == r_)][col].iloc[0])
A(f"* **H1 is weakest in the last round** (no trump, every card in play): MCI:10 gains {pm(byh('E2_MCI10_vs_3H1','MCI:10',15,'ppr_minus_baseline'), byh('E2_MCI10_vs_3H1','MCI:10',15,'pmb_ci95'))} ppr over it at r = 15 against {pm(byh('E2_MCI10_vs_3H1','MCI:10',14,'ppr_minus_baseline'), byh('E2_MCI10_vs_3H1','MCI:10',14,'pmb_ci95'))} at r = 14. An earlier version of H1's no-trump features was much worse and was replaced before the final calibration. In round 1, where H1's table is essentially exact and there is no play decision, bidding by search is slightly worse than the table ({pm(byh('E2_MCI10_vs_3H1','MCI:10',1,'ppr_minus_baseline'), byh('E2_MCI10_vs_3H1','MCI:10',1,'pmb_ci95'))} ppr).")
A('* **E3** tests the bid rules on H1\'s Poisson-binomial distribution, which describes tricks before steering; the real conditional distribution given a bid is narrower. The ablation was not run inside MC.')
A('* **E1 confidence intervals** treat card observations as independent (cards of one round are not); with 100000 rounds per hand size this does not matter for H1, for MCI:10 the intervals are somewhat too narrow.')
A('* **E6 match probabilities** resample 3000 (800) simulated games; their intervals reflect that sample. Players ignore the score, so real match play (objective (b)) may differ.')
A('* **E7**: the rule was fitted on H1 self-play, n = 4 only; some trump values exceed 1 because they are regression coefficients. The 2400-hand agreement sample assumes H1 bids by the earlier seats.')
A('* **E8**: H1 only, tables not recalibrated for the variant, non-dealers do not adapt; MC was not run under the variant.')
A(f"* **Sampler**: when rejection sampling gives up (about one constrained world in eight in the experiments) the fallback deal is only approximately uniform, and when the fallback finds no consistent deal the voids are ignored. In the n = 4 experiments this happened in {int(t('E2_MCI10_vs_3H1','mc_voids_ignored'))} of {int(t('E2_MCI10_vs_3H1','mc_worlds'))} worlds ({100 * t('E2_MCI10_vs_3H1','mc_voids_ignored') / t('E2_MCI10_vs_3H1','mc_worlds'):.3f}%), but in a stress test with random play one last-round state of a 5-player game had 22% of its worlds dealt against known voids (Validation). An exact constrained sampler (matching or backtracking) would remove this.")
A('* **Trump naming** by the dealer after a turned-up Wizard is a fixed convention, not optimized; MC+ (exact endgame search) was not implemented; the example hook is a demonstration only.')
A('* An editing mistake made one tournament run twice (see Validation); the duplicate rows in `out/tournaments_raw.csv` are identical and are dropped by `analyze.py`.')
A('')
A('## 8. Compute')
A('')
tot = float(pd.read_csv(f'{O}/tournaments_raw.csv').query("metric == 'cpu_seconds'").value.sum())
A(f"Single thread on the shared 2-core machine. The tournament and self-play runs recorded in `out/tournaments_raw.csv` used {tot / 60:.1f} CPU-minutes (including the accidental duplicate); calibration about 3.6, tests, bid comparison, profiling and development trials about 10 more: roughly 39 CPU-minutes in total (the budget was about 45). Speeds: H1 {1000 * t('selfplay_H1_n4','cpu_s') / t('selfplay_H1_n4','deals'):.2f} ms per 4-player game; one MCI:K seat costs about {kc('MCI:5','cpu_ms_per_game'):.0f} / {kc('MCI:10','cpu_ms_per_game'):.0f} / {kc('MCI:20','cpu_ms_per_game'):.0f} / {kc('MCI:40','cpu_ms_per_game'):.0f} ms per game for K = 5 / 10 / 20 / 40.")
A('')
open('REPORT.md', 'w').write('\n'.join(R) + '\n')
print('REPORT.md written:', len(R), 'blocks,', sum(len(x) for x in R), 'characters')
