# The game theory of Wizard

Paper, code and data for an analysis of the trick-taking card game Wizard: what optimal play means in a game with
three to six players and hidden hands, how much of it can be computed, and what the computation says.

**Paper:** [paper/wizard-game-theory.pdf](paper/wizard-game-theory.pdf) (29 pages, appendix included).

## Status

- **Wizard is not solved here.** With three or more players there is no single optimal strategy to find, and the
  full 60-card game is far beyond exact methods. Section 10 of the paper says, result by result, what is proved, what
  is certified numerically and what is only measured.
- **This was produced by AI.** The text, the code and the checks were produced by an AI model (Claude, by Anthropic)
  coordinating AI agents, at Justin Alick's request, on December 13 and 14, 2026. No human has checked the proofs or
  the code. Nothing here is peer reviewed.
- **Errors were found once already.** AI referee passes caught mistakes in the first draft, listed under
  [Corrections](#corrections). Read the rest with that in mind, and rerun what matters to you: everything is seeded.

## Results and the evidence behind them

| Result | Evidence | Where |
|---|---|---|
| Raising a bid from b to b+1 pays exactly when a marginal condition holds; a single doubtful trick is worth bidding when it is more than 3/7 likely | proved | Section 4, `theory/` |
| Round 1 for three to six players: every seat's bid after every sequence of earlier bids, and the suit the dealer names after a Wizard turn-up | exact rational arithmetic, checked by brute force; the outcome is unique for 56 of 60 turn-ups, and after a Wizard turn-up it depends on how an indifferent dealer breaks ties | Section 5, `r1exact/` |
| Three-player near-equilibria at hand size two on decks of 11, 16 and 20 cards | exact best-response computation: total gain 0.0004 to 0.0005 points per round on 11 and 16 cards, 0.006 on 20 cards without an independent check; different runs reach different near-equilibria | Section 6, `small/` |
| Open-hand search can be exploited on the 16-card deck: one seat gains 1.5 to 4.0 points per round against it | exact | Section 6.4 |
| Full game, four players: a search player that reads the bids beats a calibrated heuristic by 2.4 to 5.3 points per round | simulation with 95% intervals, pooled over independent sets of deals; relative to these players only | Section 7, `full/` |
| Bidding for the win in the final round raises a player's share of games won from 24.6% to 27.5% | simulation of one deviating player | Section 8, `match/` |

## Quick checks

Requirements: gcc (C11) and Python 3 with numpy. Each of these runs in seconds.

```
# the shared rules engine against an independent Python implementation of the trick rule
cd shared && gcc -O3 -o test_engine test_engine.c && ./test_engine tricks 300000 | python3 crosscheck.py

# the propositions, the kingmaker position and the deal counts
cd ../theory && python3 theory_checks.py

# three exact round-1 equilibria after a Wizard turn-up, three players (about 15 seconds)
python3 r1_wizard_turnup_conventions.py

# the tables of Section 7.2 and Appendix C from the included per-game files
cd ../full/search_pooled && python3 pool.py && python3 paired.py
```

The full runs take longer and are listed below. Everything ran on two CPU cores.

## Contents

| Directory | Contents | How to run |
|---|---|---|
| `paper/` | `wizard-game-theory.pdf`; its text, `paper.md` and `appendix.md`, exported from the document the paper was written in (the two charts appear there as placeholders); `SOURCES.md`, which maps each section's numbers to the files below | |
| `paper/pdf/` | The scripts that typeset the PDF: `build_pdf.py` (Markdown to LaTeX through pandoc; it changes typography only: plain-text formulas become typeset ones, tables get column widths, the two charts become figures), `make_figures.py` (the two charts as vector figures, from the rows in `data/`, which match `r1exact/chart_n4.csv` and the H1 rows of `full/card_values_n4.csv`), and the generated `build/wizard.tex` with its two figure files | `sh build.sh` (needs matplotlib, pandoc 3 and pdflatex); with LaTeX alone, run `pdflatex wizard.tex` three times in `build/` |
| `shared/` | `wizard.h`: the one rule implementation used by every component (deck size set by -DWIZ_NS/-DWIZ_NR/-DWIZ_NW/-DWIZ_NJ); `RULES.md`; `test_engine.c` (round-1 Monte Carlo and a trick dump); `crosscheck.py` (independent Python trick rule) | see Quick checks |
| `theory/` | Numerical checks of the propositions: `theory_checks.py` (bid formula, convexity, kingmaker position, deal counts), `pb_rules.py` (bidding rules on model hands), `dealer_trump_check.py` (dealer's trump choice on prior beliefs), `r1_prior_exact.c` and `r1_pbe_check.c` (independent brute-force replication of round 1 for 3 and 4 players), `r1_wizard_turnup_conventions.py` (three exact round-1 equilibria after a Wizard turn-up, 3 players, and one convention that is not an equilibrium; output in the `.txt` beside it), `neustifter_check.py` (first-round probabilities of a 2016 thesis against the exact solver) | `python3 theory_checks.py`; `gcc -O3 -o r1_pbe_check r1_pbe_check.c && ./r1_pbe_check 4`; `python3 r1_wizard_turnup_conventions.py` |
| `r1exact/` | Exact round-1 solver (`wizcount.c`, `r1lib.py`, `r1solve.py`, `enum_rules.py`), validators (`brute.c`, `mc.c`, `validate_*.py`), full results (`REPORT.md`, CSV, `equilibrium_n*.json`) | `bash run_all.sh` (about 16 minutes; `QUICK=1` skips the brute force) |
| `small/` | Reduced-deck solver and exact best response (`wz.c`), independent brute-force evaluator (`naive.c`), baselines, analysis scripts, results in `out/` and `REPORT.md` | `sh reproduce.sh` (about 36 CPU-minutes; needs about 5 GB of disk for strategy files) |
| `full/` | Full-deck engine and players (`engine.h`, `h1.h`, `mc.h`, `players.h`, `main.c`), calibrated tables (`tables/`), results (`REPORT.md`, CSV), score-aware bidder hook (`hook.h`) | `make && ./wizsim test && ./run_all.sh h1` (stages listed in `run_all.sh`; about 39 CPU-minutes in total) |
| `full/search_pooled/` | The search-against-heuristic tournaments on two or three independent sets of deals: per-game files of the original seed-1001 runs (`seed1001/`) and of the fresh seeds 7101 to 7107 (`fresh/`), `run_fresh.sh`, and the scripts behind Section 7.2, Section 7.6 and Appendix C: `pool.py`, `paired.py`, `series.py` (outputs in the `.txt`/`.csv` beside them) | `python3 pool.py; python3 paired.py; python3 series.py` re-derive the tables from the included per-game files (series.py takes about 2 minutes); `sh run_fresh.sh A` to `E` re-run the fresh tournaments (about 23 CPU-minutes, needs `make` in `full/` first) |
| `match/` | Match-level experiments built on the full-deck engine: `hook_match.c` (bids for the win in the last L rounds), `lead_stats.py`, `analyze_match.py`, `analyze_all.py`, logs and per-game results | see below |
| `lit/` | `REPORT.md`: rules verification table, prior work, verified reference list | |
| `referees/` | The referee agents' own code and outputs: `numbers/` (round 1 by brute force, small-game certificates, fresh-seed tournaments, match-level scripts), `theory/` (proposition checks, the Wizard turn-up equilibria) and `final_check/` (the last check of the corrected text: pooling, series intervals, an independent round-1 checker). Large intermediate files are left out | see the scripts; several in `numbers/` expect the build products of `small/` and `full/` |

Reports written by the agents call their instructions "the brief".

## Match-level experiments

```
cd match
gcc -O3 -march=native -std=gnu11 -o wizsim_match ../full/main.c hook_match.c -lm
T=../full/tables
# lead statistics (20,000 heuristic self-play games)
../full/wizsim play --n 4 --games 20000 --seed 4242 --players H1 --tables $T --rounds-csv h1_rounds.csv --games-csv h1_games.csv
python3 lead_stats.py
# one match-aware bidder against three heuristic players, last round only (2 x 10,000 games)
for s in 101 202; do HOOK_L=1 HOOK_K=200 HOOK_LOG=L1_s$s.log ./wizsim_match play --n 4 --games 10000 --seed $s \
  --players HOOK,H1,H1,H1 --baseline H1 --tables $T --out L1_s$s.csv --games-csv L1_s${s}_games.csv --tag L1_s$s; done
# the same in the last three rounds (2 x 4,000 games): HOOK_L=3, prefix L3
python3 analyze_match.py L1 L3
# all four players match-aware in the last round (2 x 1,500 games): --players HOOK,HOOK,HOOK,HOOK --rounds-csv ALL_s<seed>_rounds.csv, prefix ALL
python3 analyze_all.py
```

The logs and per-game files of the runs reported in the paper are included (`L1_s*`, `L3_s*`, `ALL_s*`); the large
per-round files (`h1_rounds.csv`, `ALL_s*_rounds.csv`) are not and are regenerated by the commands above.

## Corrections

Found by the AI referees after the first draft (December 13, 2026):

- The search tournaments of Section 7.2 had all been run on one set of deals (seed 1001), on which every player tested
  sat about half a point low. They are now pooled over two or three independent sets (`full/search_pooled/`). One
  conclusion changed: uniform search does beat the heuristic, by a small margin.
- Round 1 is unique only when a suited card or a Jester is turned up. After a Wizard turn-up the equilibrium depends
  on how an indifferent dealer breaks ties (`theory/r1_wizard_turnup_conventions.py`). The first draft claimed
  uniqueness for every turn-up.
- NashConv figures are sums over the three seats; the paper now also gives the gain of a single seat. The first draft
  read the sum as one player's gain.
- The 20-card near-equilibrium has a total best-response gain of 0.006 points per round, not the 0.0005 first stated,
  and no independent check.

Added on December 14, 2026:

- The PDF edition of the paper (`paper/wizard-game-theory.pdf`, sources in `paper/pdf/`). Every number in it was
  compared with the text it was typeset from.
- `theory/r1_wizard_turnup_conventions.py` now also checks the third equilibrium reported in Appendix A
  (convention C).
- Three wording changes in the text, none of them numerical: "several equilibria" in the introduction and Section 4.5,
  "Section 5.3 and Appendix A verify two other conventions" in Section 10, and "three round-1 equilibria" in the
  reproducibility table of Appendix D.
- The literature review had missed earlier work: equilibria computed for two-player relatives of Oh Hell (Littman et
  al., 2006; Waitman, 2025) and a 2016 thesis with first-round probabilities (Neustifter). Section 3 had said no
  earlier work computes an equilibrium for Wizard or Oh Hell; it now cites all three and limits the claim to Wizard
  and to exact-bid games with hidden hands and three or more players. The thesis's values agree with this project's
  wherever they should (`theory/neustifter_check.py`). Details are in the addendum of `lit/REPORT.md`. More may be
  missing: these turned up in a plain web search.
- For publication: workspace paths in comments and in the scripts of `referees/final_check/` were made relative (those
  scripts reproduce their saved outputs unchanged), `lit/REPORT.md` lost its hand-over note and its list of local
  working files, and a credit for the random-number algorithm was added to `full/engine.h`.

## Notes

- None of the full-game players is an equilibrium strategy. Their strengths are relative to the players they were
  tested against.
- Wizard was created by Ken Fisher and is published by U.S. Games Systems and, in Germany, by AMIGO. This repository
  is independent work. It is not affiliated with or endorsed by the game's creator or its publishers, and it includes
  no copy of a rulebook and no card artwork. The rules are restated in `shared/RULES.md` and compared with the
  published rulebooks, quoted only in short phrases, in `lit/REPORT.md`.
- No license has been chosen for this repository yet.
