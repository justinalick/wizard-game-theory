#!/usr/bin/env python3
"""sizes.py -- exact size of the hand-size-two game for a deck NS x NR + NW Wizards + NJ Jesters and n players.
Deals: NC!/(2!^n (NC-2n-1)!).  Information sets: type level (Wizards identical, Jesters identical), every upcard counted
(the "full game" count of small/REPORT.md).  Table entries: what the solver allocates for the three distinct upcard
roots (one suited upcard, the Wizard upcard with NS trump branches, the Jester upcard).
Checked against the solver's own count for W11, W16 and W20 (see the assertions at the bottom).
usage: sizes.py            -> out/sizes.csv and a table on stdout"""
from math import comb, factorial
from itertools import product
import csv, sys

def deals(NC, n):
    d = NC
    for p in range(n): d *= comb(NC - 1 - 2 * p, 2)
    return d

def n_hands(NSU_avail, w_left, j_left):
    """number of type-level two-card hands given the remaining multiplicities"""
    c = comb(NSU_avail, 2)
    if w_left >= 1: c += NSU_avail
    if j_left >= 1: c += NSU_avail
    if w_left >= 2: c += 1
    if j_left >= 2: c += 1
    if w_left >= 1 and j_left >= 1: c += 1
    return c

def n_play(NSU_avail, w_left, j_left, k):
    """number of (ordered k-tuple of types already played, type-level hand of the mover) combinations"""
    tot = 0
    for prev in product('SWJ', repeat=k):
        pw, pj, ps = prev.count('W'), prev.count('J'), prev.count('S')
        if pw > w_left or pj > j_left or ps > NSU_avail: continue
        ways = 1
        for i in range(ps): ways *= (NSU_avail - i)
        tot += ways * n_hands(NSU_avail - ps, w_left - pw, j_left - pj)
    return tot

def infosets(NS, NR, NW, NJ, n=3):
    """type-level information sets of the full game (all upcards), hand size 2, n players"""
    NSU = NS * NR; tot = 0; parts = {}
    for cls, n_up, trumps, a, w, j in (('suited', NSU, 1, NSU - 1, NW, NJ), ('wizard', 1 if NW else 0, NS, NSU, NW - 1, NJ), ('jester', 1 if NJ else 0, 1, NSU, NW, NJ - 1)):
        if n_up == 0: continue
        c = 0
        if cls == 'wizard': c += n_hands(a, w, j)                       # the dealer names trump
        for k in range(n): c += trumps * 3 ** k * n_hands(a, w, j)      # bids
        for k in range(n): c += trumps * 3 ** n * n_play(a, w, j, k)    # plays to trick 1
        parts[cls] = c; tot += n_up * c
    return tot, parts

def table_entries(NS, NR, NW, NJ, n=3):
    """entries of one strategy table as the solver allocates it, per root: suited (1 branch), Wizard (NS branches), Jester (1)"""
    NSU = NS * NR; NT = NSU + 2
    NTH = comb(NSU, 2) + 2 * NSU + (1 if NW >= 2 else 0) + (1 if NJ >= 2 else 0) + 1
    per_branch = sum(3 ** k * NTH * 3 for k in range(n)) + sum(3 ** n * NT ** k * NTH * 2 for k in range(n))
    return {'suited': per_branch, 'wizard': NS * per_branch + NTH * NS, 'jester': per_branch}, NTH

DECKS = [('W11', 3, 3, 1, 1), ('W16', 3, 4, 2, 2), ('W20', 4, 4, 2, 2), ('W24', 4, 5, 2, 2), ('W28', 4, 6, 2, 2), ('W32', 4, 7, 2, 2),
         ('W36', 4, 8, 2, 2), ('W40', 4, 9, 2, 2), ('W44', 4, 10, 2, 2), ('W48', 4, 11, 2, 2), ('W52', 4, 12, 2, 2), ('W56', 4, 13, 2, 2),
         ('D24', 4, 4, 4, 4), ('REAL60', 4, 13, 4, 4)]
if __name__ == '__main__':
    assert infosets(3, 3, 1, 1)[0] == 1034325 and infosets(3, 4, 2, 2)[0] == 4904356 and infosets(4, 4, 2, 2)[0] == 19514400, "infoset count disagrees with small/REPORT.md"
    assert deals(11, 3) == 207900 and deals(16, 3) == 7207200 and deals(20, 3) == 48837600
    rows = []
    for name, NS, NR, NW, NJ in DECKS:
        NC = NS * NR + NW + NJ; te, NTH = table_entries(NS, NR, NW, NJ); isf, parts = infosets(NS, NR, NW, NJ)
        rows.append(dict(deck=name, NS=NS, NR=NR, NW=NW, NJ=NJ, cards=NC, deals_3p=deals(NC, 3), infosets_3p=isf, type_hands=NTH,
                         entries_suited_root=te['suited'], entries_wizard_root=te['wizard'], entries_jester_root=te['jester'],
                         entries_3roots=sum(te.values()), deals_4p=deals(NC, 4), infosets_4p=infosets(NS, NR, NW, NJ, 4)[0],
                         entries_4p_wizard_root=table_entries(NS, NR, NW, NJ, 4)[0]['wizard']))
    with open('out/sizes.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    for r in rows: print("%-7s cards %2d  deals(3p) %.4g  infosets(3p) %.4g  entries: suited %.4g wizard %.4g  | 4p: deals %.3g infosets %.3g wizard-root entries %.3g" % (
        r['deck'], r['cards'], r['deals_3p'], r['infosets_3p'], r['entries_suited_root'], r['entries_wizard_root'], r['deals_4p'], r['infosets_4p'], r['entries_4p_wizard_root']))
