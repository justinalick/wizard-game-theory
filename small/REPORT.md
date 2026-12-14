# Reduced-deck Wizard: certified equilibria and exploitability (condensed report)

This is the coordinator's condensed copy of the small-games agent's report (the agent returned its report as a
message). Every number is from exact enumeration, no sampling. Machine-readable record: `out/summary.json` and the
other files in `out/`. One command per result: `reproduce.sh`.

## Games and sizes

Three players, general-sum, public sequential bids, payoff = round score. Rules exactly as `../shared/RULES.md`;
all trick, legality and scoring logic calls `../shared/wizard.h`. Seat 3 is the dealer.

| instance | deck | deals | terminal histories | information sets | of which play sets |
|---|---|---|---|---|---|
| W11 r=1 | 3x3 + 1W + 1J | 7,920 | 74,880 | 920 | 0 |
| W11 r=2 | 3x3 + 1W + 1J | 207,900 | 40,619,880 | 1,034,325 | 1,026,675 |
| W16 r=1 | 3x4 + 2W + 2J | 43,680 | 436,800 | 1,498 | 0 |
| W16 r=2 | 3x4 + 2W + 2J | 7,207,200 | 1,585,915,200 | 4,904,356 | 4,887,000 |
| W20 r=2 | 4x4 + 2W + 2J | 48,837,600 | not counted | 19,514,400 | 19,475,532 |

Conventions: the Wizards are indistinguishable, and so are the Jesters; a player holding two identical cards has one action.

## Method

Public-tree counterfactual regret minimization with alternating updates (vanilla, CFR+, DCFR and linear CFR available;
linear CFR used for the main runs), reach probabilities as vectors over private hands. Certificate: NashConv = sum over
seats of (exact best-response value minus own value) for the average strategy, by full traversal.
On W11 r=2 after 400 iterations: vanilla 0.024, CFR+ 0.024 (non-monotone), DCFR 0.011, linear CFR 0.00094.

## Sanity checks (all passed)

- Two-player zero-sum W11: NashConv 3.1e-5 (r=1), 8.0e-5 (r=2).
- r=1 against the analytic posterior rule (bid 1 iff posterior win probability > 3/7): W11 0 mismatches at 410 reachable
  information sets, values 15.6212 / 18.9697 / 20.7689; W16 0 mismatches at 657 sets, values 16.1172 / 18.5962 / 20.1918.
  The dealer who turns up a Wizard names his own suit for every suited card on these decks.
- Independent brute-force validator (`naive.c`, every deal, no symmetry): agrees to 8 decimals on a 5-card deck, W11 r=1,
  W11 r=2, a 10-card deck, and on W16 r=2 (7,207,200 deals: identical values, best-response values, NashConv 0.00048470).
- PIMC re-derived from its definition in Python: 878 sampled information sets, 0 mismatches.

## Certificates

| instance | iterations | CPU-s | NashConv | gain by seat | values by seat |
|---|---|---|---|---|---|
| W11 r=2 | 1500 | 109 | 0.000371 | 0.00016 / 0.00014 / 0.00007 | 18.1976 / 20.5732 / 23.7480 |
| W16 r=2 | 1283 | 409 | 0.000485 | 0.00017 / 0.00027 / 0.00005 | 17.2063 / 19.9736 / 23.3895 |
| W20 r=2 | 142 | 132 | 0.005876 | 0.0021 / 0.0024 / 0.0014 | 15.829 / 19.416 / 22.160 |

NashConv trajectory, W16 r=2: 2.89 (1), 0.0144 (50), 0.0094 (100), 0.0051 (200), 0.0025 (400), 0.0014 (600),
0.00089 (800), 0.00061 (1000), 0.00048 (1283). r=3 was not attempted.

## Multiplicity

W16 r=2: linear CFR uniform start 0.00048 -> 17.2063 / 19.9736 / 23.3895; random start 1: 0.00102 -> 17.0183 / 19.9113 /
23.3351; random start 2: 0.00267 -> 16.9770 / 19.8795 / 23.3350; DCFR uniform: 0.00066 -> 17.1987 / 19.9367 / 23.3849.
Value ranges 0.229 / 0.094 / 0.055. Reach-weighted L1 distances (max 2): bidding 0.008-0.035, play 0.129-0.262.

W11 r=2: eight certified runs (NashConv 0.0004-0.009), value ranges 0.258 / 0.214 / 0.110.
Fixing the convention at "kingmaker" information sets (the card cannot change the mover's own trick count) and
re-solving W11: uniform 18.198 / 20.573 / 23.748; weaker card first 18.160 / 20.687 / 23.784; stronger card first
18.096 / 20.600 / 23.868.

## Structure at r=2 (linear-CFR uniform profile)

| | W16 | W11 |
|---|---|---|
| expected score, seat 1 / 2 / 3 | 17.21 / 19.97 / 23.39 | 18.20 / 20.57 / 23.75 |
| bid 0/1/2, seat 1 | .417 / .483 / .099 | .341 / .493 / .166 |
| bid 0/1/2, seat 2 | .454 / .451 / .095 | .465 / .439 / .096 |
| bid 0/1/2, seat 3 | .430 / .451 / .119 | .467 / .419 / .114 |
| sum of bids below r / equal / above | .159 / .658 / .182 | .118 / .669 / .214 |
| all three hit | .589 | .609 |
| hit rate, seat 1 / 2 / 3 | .754 / .838 / .912 | .755 / .854 / .929 |

Mixing (W16): bids mixed in 0.00% / 0.12% / 0.09% of decisions; payoff-relevant play mixed in 2.1% / 1.1% / 0.06%.
Regularities (W16, deals with a trump): first bidder bids 2 with Wizard + trump, 1 with Wizard + side card or Jester,
1 with Jester + trump, 2 with two trumps only if they are the top two; nobody bids 0 with a Wizard; the dealer bids the
residual (two middling trumps: 2 after (0,0); 1 after (1,0), (0,1), (0,2); 0 after (1,1), (2,0)). Leader with one
Wizard and own bid 1 leads the Wizard with probability 1.00 beside a side ace, 0.73 beside a low side card, 0.95 beside
a Jester, 0.00 beside a trump; with Wizard + low side card he leads the low card after bids (1,1,0) and (1,0,0) and the
Wizard after (1,0,1) and (1,1,1). Zero-bidders shed their stronger card under a Wizard 92% (seat 2) and 99% (seat 3).

## Baselines (exact NashConv when all three seats use the strategy)

| | RANDOM | MYOPIC-H | PIMC | PIMC-B (worlds weighted by bids) | CFR profile |
|---|---|---|---|---|---|
| W11 r=2 | 54.20 | 18.66 | 5.35 | 1.39 | 0.00037 |
| W16 r=2 | 51.73 | 15.76 | 7.27 | 2.50 | 0.00048 |
| W20 r=2 | 49.26 | 17.23 | 7.57 | not run | 0.0059 |

W16 by seat 1 / 2 / 3:

| strategy | best-response gain | own value | gain from bid-only deviations |
|---|---|---|---|
| RANDOM | 14.92 / 17.49 / 19.33 | 0.48 / 0.11 / -0.06 | 12.91 / 14.60 / 15.52 |
| MYOPIC-H | 4.81 / 4.35 / 6.60 | 11.59 / 14.22 / 15.86 | 1.64 / 1.98 / 5.03 |
| PIMC | 1.55 / 1.76 / 3.96 | 15.27 / 17.33 / 19.19 | 0.79 / 1.16 / 3.33 |
| PIMC-B | 1.35 / 0.71 / 0.44 | 16.18 / 19.08 / 22.49 | 0.82 / 0.40 / 0.21 |

PIMC self-play on W16: all three hit in 39.2% of deals (58.9% for the CFR profile); sum of bids below r in 32.5%.
PIMC = exhaustive perfect-information Monte Carlo: all worlds consistent with the public history, uniform weights,
max^n in each world (ties among own-optimal moves averaged), remaining bids inside the perfect-information game.
MYOPIC-H = independent-card bid values and target-seeking play.

## Cross-play (W16, exact)

PIMC among two equilibrium players: 16.45 / 18.09 / 19.45 (equilibrium 17.21 / 19.97 / 23.39).
Equilibrium player among two PIMC players: 16.25 / 18.78 / 22.57 (PIMC self-play 15.27 / 17.33 / 19.19).
PIMC-B among two equilibrium players: 16.35 / 19.12 / 22.60. Equilibrium among two PIMC-B: 16.99 / 19.48 / 22.42.

## Inference

Loss of an exact best responder who may not condition on the other players' bids, against the CFR profile:

| | seat | blind everywhere | blind when bidding only | blind when playing only |
|---|---|---|---|---|
| W16 | 1 | 0.205 | 0 | 0.205 |
| W16 | 2 | 1.636 | 1.117 | 0.498 |
| W16 | 3 | 4.032 | 3.518 | 0.418 |
| W11 | 1 | 0.237 | 0 | 0.237 |
| W11 | 2 | 1.746 | 1.100 | 0.588 |
| W11 | 3 | 3.710 | 3.003 | 0.467 |

About 62% of the dealer's 6.18-point edge over seat 1 on W16 is information from bids. Weighting PIMC's worlds by the
bids removes 66% (W16) and 74% (W11) of its NashConv.

## Limitations

No convergence guarantee for CFR with three players; all claims rest on the a-posteriori exact certificates, in double
precision. The structure section describes one equilibrium among several. r=3 not attempted. W20 run for 142
iterations only. About 36 CPU-minutes in total.
