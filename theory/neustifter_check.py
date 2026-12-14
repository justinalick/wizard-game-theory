#!/usr/bin/env python3
"""Cross-check of the first-round probabilities in Neustifter (2016) against this repository.

R. Neustifter, "Wie man bei Wizard und anderen Kartenspielen gewinnen kann", diploma thesis, University of
Vienna, 2016, section 4.2: three players, one card each, red is trump and the red 5 is turned up. The thesis
tabulates the chance that a given card wins the trick when its holder plays first, second or third.
AMIGO ranks 1..13 are ranks 2..A here (0..12 in this script).

Three computations are compared:
  thesis   the values as printed (read through a web-fetch rendering of the PDF, not from the page images)
  exact    direct enumeration of the two other cards (58 * 57 ordered pairs), with the trick rule written out below
  solver   the exact round-1 solver's output, r1exact/chart_all_n.csv (side-suit cards only: its trump column is
           averaged over the turned-up rank, the thesis fixes it)
The last block rebuilds the thesis's third-seat values by leaving out one case.
"""
import csv, os
from fractions import Fraction as F
from itertools import permutations

HERE = os.path.dirname(os.path.abspath(__file__))
TRUMP, MINE = 0, 1                      # suit 0 is trump, suit 1 is the holder's side suit
TURNUP = ("s", TRUMP, 3)                # the 5 of trumps (rank index 3)
DECK = [("s", s, r) for s in range(4) for r in range(13)] + [("W", None, i) for i in range(4)] + [("J", None, i) for i in range(4)]

def winner(cards):
    """Index of the winning card. First Wizard; else highest trump; else highest card of the led suit; all Jesters: the first."""
    for i, c in enumerate(cards):
        if c[0] == "W":
            return i
    suited = [(i, c) for i, c in enumerate(cards) if c[0] == "s"]
    if not suited:
        return 0
    trumps = [(c[2], i) for i, c in suited if c[1] == TRUMP]
    if trumps:
        return max(trumps)[1]
    led = suited[0][1][1]
    return max((c[2], i) for i, c in suited if c[1] == led)[1]

def p_win(card, pos, skip=None):
    """Exact chance that `card`, played in position pos (0, 1, 2), wins. skip(x, y) drops deals from the count of wins."""
    rest = [c for c in DECK if c != card and c != TURNUP]
    assert len(rest) == 58
    wins = total = 0
    for x, y in permutations(rest, 2):
        total += 1
        cards = [x, y]
        cards.insert(pos, card)
        if winner(cards) == pos and not (skip and skip(x, y)):
            wins += 1
    return F(wins, total)

def solver(rank_name, seat):
    with open(os.path.join(HERE, "..", "r1exact", "chart_all_n.csv")) as f:
        for r in csv.DictReader(f):
            if r["n"] == "3" and r["seat"] == str(seat) and r["own_rank"] == rank_name:
                return float(r["p_win_offsuit_suited_turnup"])

pct = lambda q: f"{100 * float(q):6.2f}"
worst = 0.0
print("Side-suit card, three players, suited turn-up. Percent chance of winning the trick.")
print("card   seat   thesis    exact   solver")
THESIS_SIDE = {(0, "2"): (26.32, 3.51, 0.36), (6, "8"): (38.11, 10.59, 2.72), (12, "A"): (52.09, 19.84, 7.26)}
for (rank, name), vals in THESIS_SIDE.items():
    for pos in range(3):
        e = p_win(("s", MINE, rank), pos); s = solver(name, pos + 1)
        assert abs(float(e) - s) < 5e-7, (name, pos, float(e), s)
        flag = "" if abs(100 * float(e) - vals[pos]) < 0.006 else "   <-- differs"
        if pos < 2:
            worst = max(worst, abs(100 * float(e) - vals[pos]))
        print(f"{name:>4}   {pos + 1}     {vals[pos]:6.2f}   {pct(e)}   {100 * s:6.2f}{flag}")

print("\nTrump card, the 5 of trumps turned up (the same in every seat).")
print("card   thesis    exact")
for rank, name, t in ((0, "2", 54.63), (6, "8", 68.24), (12, "A", 86.57)):
    vals = [p_win(("s", TRUMP, rank), pos) for pos in range(3)]
    assert vals[0] == vals[1] == vals[2]
    worst = max(worst, abs(100 * float(vals[0]) - t))
    print(f"{name:>4}   {t:6.2f}   {pct(vals[0])}")
print(f"\nLargest difference, suited cards in seats 1 and 2 and trump cards: {worst:.3f} percentage points.")

print("\nThird seat, side-suit card: the thesis's values are the exact count without the deals in which the")
print("second player holds a plain card of a third suit (neither trump nor the holder's suit).")
third_suit = lambda x, y: y[0] == "s" and y[1] not in (TRUMP, MINE)
print("card   thesis    exact   exact without those deals")
for (rank, name), vals in THESIS_SIDE.items():
    e = p_win(("s", MINE, rank), 2); u = p_win(("s", MINE, rank), 2, skip=third_suit)
    assert abs(100 * float(u) - vals[2]) < 0.006, (name, float(u), vals[2])
    print(f"{name:>4}   {vals[2]:6.2f}   {pct(e)}   {pct(u)}   ({e.numerator * (3306 // e.denominator)} and {u.numerator * (3306 // u.denominator)} of 3306 deals)")

print("\nSpecial cards (not part of the claim in the paper).")
j = p_win(("J", None, 0), 0)
print(f"Jester on lead:      thesis   0.18   exact {pct(j)}")
for pos, t in ((0, 100.00), (1, 94.93), (2, 89.83)):
    w = p_win(("W", None, 0), pos)
    note = "" if abs(100 * float(w) - t) < 0.011 else "   <-- differs by %.2f, unexplained (misprint or misreading)" % abs(100 * float(w) - t)
    print(f"Wizard in seat {pos + 1}:    thesis {t:6.2f}   exact {pct(w)}{note}")
