#!/usr/bin/env python3
"""analyze.py -- paired ablation of the opt-in sampler fix (pure Python, no numpy).  Run from this directory:
    python3 analyze.py > results.txt
Reads
  ../../full/search_pooled/fresh/g_MCI10.csv        per-game file of the published arm (seed 7103, 3000 games;
                                                    the rerun of games/MCI10.log reproduced it byte for byte)
  games/g_MCIC10.csv                                per-game file of the fixed arm on the same deals
  games/focal_MCI10.csv.gz, games/focal_MCIC10.csv.gz  the focal chair's rounds of the same runs (reduce.py)
  wtu/wtu_*.csv                                     single rounds after a Wizard turn-up (wtu_rounds.c)
  wtu_v/wtuv_*.csv                                  the same kind of rounds, seed 8201, MCI:10 against MCIV:10
  uni/uni_*.csv                                     ordinary single rounds (wtu_rounds.c --uniform 1)
Intervals are 95% normal intervals (1.96 standard errors); in the full games the unit is the game (rounds of a
game are pooled, ratio estimator with the standard error clustered by game)."""
import csv, glob, gzip, math, os
HERE = os.path.dirname(os.path.abspath(__file__))

def mean_ci(xs):
    n = len(xs); m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, 1.96 * math.sqrt(v / n), n

def ratio_ci(S, N):
    """sum S_g / sum N_g over clusters g, clustered standard error"""
    G = len(S); tS = sum(S); tN = sum(N); m = tS / tN
    v = G / (G - 1) * sum((s - m * k) ** 2 for s, k in zip(S, N)) / tN ** 2
    return m, 1.96 * math.sqrt(v), tN

def load_g(f):
    with open(f) as fh: return {int(r["deal"]): r for r in csv.DictReader(fh)}

def load_focal(f):
    out = {}
    with gzip.open(f, "rt") as fh:
        for r in csv.DictReader(fh): out[(int(r["deal"]), int(r["r"]))] = r
    return out

def p(*a): print(*a)

p("== Full games: MCI:10 (published sampler) and MCIC:10 (sampler conditioned on the named trump, exact void deal)")
p("   four players, one search seat among three H1, all-H1 baseline table on the same deals; seed 7103, the deals of")
p("   full/search_pooled/fresh/g_MCI10.csv; the published arm reproduces that file (see REPORT.md)")
gA = load_g(os.path.join(HERE, "..", "..", "full", "search_pooled", "fresh", "g_MCI10.csv")); gB = load_g(os.path.join(HERE, "games", "g_MCIC10.csv"))
assert set(gA) == set(gB)
deals = sorted(gA)
for nm, g, key in (("MCI:10", gA, "MCI:10"), ("MCIC:10", gB, "MCIC:10")):
    m, c, n = mean_ci([float(g[d]["ppr_" + key]) - float(g[d]["base_ppr_seats_of_" + key]) for d in deals])
    p("   %-8s points per round minus the all-H1 baseline in the same chair: %+.3f +- %.3f  (%d games)" % (nm, m, c, n))
m, c, n = mean_ci([float(gB[d]["ppr_MCIC:10"]) - float(gA[d]["ppr_MCI:10"]) for d in deals])
p("   paired difference MCIC:10 - MCI:10, all rounds:  %+.3f +- %.3f points per round  (%d games)" % (m, c, n))
for d in deals: assert gA[d]["ppr_base"] == gB[d]["ppr_base"], "baseline tables differ"

fA = load_focal(os.path.join(HERE, "games", "focal_MCI10.csv.gz")); fB = load_focal(os.path.join(HERE, "games", "focal_MCIC10.csv.gz"))
assert set(fA) == set(fB)
def sel(cond):
    S = {d: 0.0 for d in deals}; N = {d: 0 for d in deals}; SA = dict(S); SB = dict(S)
    for k, a in fA.items():
        b = fB[k]
        assert a["upcard"] == b["upcard"] and a["base_score"] == b["base_score"]
        if not cond(a): continue
        d = k[0]; N[d] += 1
        S[d] += int(b["focal_score"]) - int(a["focal_score"])
        SA[d] += int(a["focal_score"]) - int(a["base_score"]); SB[d] += int(b["focal_score"]) - int(b["base_score"])
    L = lambda D: [D[d] for d in deals]
    return ratio_ci(L(S), L(N)), ratio_ci(L(SA), L(N)), ratio_ci(L(SB), L(N))
wiz = lambda r: 52 <= int(r["upcard"]) <= 55
for lab, cond in (("rounds with a Wizard turned up", wiz),
                  ("  of which the search seat is not the dealer", lambda r: wiz(r) and r["seat"] != "4"),
                  ("other rounds", lambda r: not wiz(r))):
    (m, c, n), (ma, ca, _), (mb, cb, _) = sel(cond)
    p("   %-44s %5d rounds: MCIC - MCI %+.3f +- %.3f; margin over H1: MCI %+.3f +- %.3f, MCIC %+.3f +- %.3f"
      % (lab, n, m, c, ma, ca, mb, cb))

p("")
p("== Single rounds after a Wizard turn-up (wtu_rounds.c): every round dealt with a Wizard turned up, hand sizes 1-14")
p("   equally often, the search seat in each of the four positions equally often; same deal and random streams in")
p("   every arm; baseline = the all-H1 table on the same deal")
rows = []
for f in sorted(glob.glob(os.path.join(HERE, "wtu", "wtu_*.csv"))):
    with open(f) as fh: rows += list(csv.DictReader(fh))
items = [int(r["item"]) for r in rows]; assert len(set(items)) == len(items), "duplicate items"
if not rows: raise SystemExit("no wtu/wtu_*.csv files")
arms = [k[6:] for k in rows[0] if k.startswith("score_")]
p("   %d rounds; arms %s" % (len(rows), ", ".join(arms)))
def block(lab, R):
    if len(R) < 2: return
    out = []
    for a in arms:
        m, c, _ = mean_ci([int(r["score_" + a]) - int(r["base_score"]) for r in R]); out.append("%s %+.3f +- %.3f" % (a, m, c))
    diffs = []
    for i in range(1, len(arms)):
        for a0 in arms[:i]:
            a = arms[i]
            m, c, _ = mean_ci([int(r["score_" + a]) - int(r["score_" + a0]) for r in R]); diffs.append("%s - %s %+.3f +- %.3f" % (a, a0, m, c))
    p("   %s (%d rounds)\n      over H1 in the same seat: %s\n      paired: %s" % (lab, len(R), "; ".join(out), "; ".join(diffs)))
block("all", rows)
block("search seat not the dealer", [r for r in rows if r["seat"] != "4"])
block("search seat is the dealer", [r for r in rows if r["seat"] == "4"])
for st in "123":
    block("search seat bids %s%s" % (st, {"1": "st", "2": "nd", "3": "rd"}[st]), [r for r in rows if r["seat"] == st])
for lo, hi in ((1, 1), (2, 3), (4, 7), (8, 14)):
    block("hand size %s, not the dealer" % (str(lo) if lo == hi else "%d-%d" % (lo, hi)), [r for r in rows if lo <= int(r["r"]) <= hi and r["seat"] != "4"])
block("dealer holds no suited card (named suit drawn at random), not the dealer", [r for r in rows if r["dealer_no_suited"] == "1" and r["seat"] != "4"])

rows_wtu = rows

p("")
p("== A second set of single rounds after a Wizard turn-up (seed 8201): MCIV:10 (exact constrained deal for known voids,")
p("   no conditioning on the named trump) against MCI:10")
rows = []
for f in sorted(glob.glob(os.path.join(HERE, "wtu_v", "wtuv_*.csv"))):
    with open(f) as fh: rows += list(csv.DictReader(fh))
if rows:
    items = [int(r["item"]) for r in rows]; assert len(set(items)) == len(items), "duplicate items"
    arms = [k[6:] for k in rows[0] if k.startswith("score_")]
    p("   %d rounds; arms %s" % (len(rows), ", ".join(arms)))
    block("all", rows)
    block("search seat not the dealer", [r for r in rows if r["seat"] != "4"])
    block("search seat is the dealer", [r for r in rows if r["seat"] == "4"])
    block("hand size 8-14", [r for r in rows if int(r["r"]) >= 8])

p("")
p("== Ordinary single rounds (wtu_rounds.c --uniform 1): no Wizard forced, hand sizes 1-15 equally often, the search")
p("   seat in each position equally often.  MCIV:10 has the exact constrained deal for known voids and nothing else")
rows = []
for f in sorted(glob.glob(os.path.join(HERE, "uni", "uni_*.csv"))):
    with open(f) as fh: rows += list(csv.DictReader(fh))
if rows:
    items = [int(r["item"]) for r in rows]; assert len(set(items)) == len(items), "duplicate items"
    arms = [k[6:] for k in rows[0] if k.startswith("score_")]
    p("   %d rounds; arms %s" % (len(rows), ", ".join(arms)))
    block("all", rows)
    for lo, hi in ((1, 3), (4, 7), (8, 11), (12, 15)):
        block("hand size %d-%d" % (lo, hi), [r for r in rows if lo <= int(r["r"]) <= hi])
rows = rows_wtu; arms = [k[6:] for k in rows[0] if k.startswith("score_")]

p("")
p("== Implied effect on the full-game margin: rounds with a turned-up card are 14 of the 15 rounds of a four-player game,")
p("   and a Wizard is turned up in 4 of 60 of them, so these rounds are 14/15 * 4/60 = 6.2% of all rounds")
w = 14 / 15 * 4 / 60
for i in range(1, len(arms)):
    m, c, _ = mean_ci([int(r["score_" + arms[i]]) - int(r["score_" + arms[0]]) for r in rows])
    p("   %s - %s: %+.3f +- %.3f points per round of a whole game" % (arms[i], arms[0], w * m, w * c))
