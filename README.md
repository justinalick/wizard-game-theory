# The game theory of Wizard

Paper, code and data for an analysis of the trick-taking card game Wizard: what optimal play means in a game with
three to six players and hidden hands, how much of it can be computed, and what the computation says.

**Paper:** [paper/wizard-game-theory.pdf](paper/wizard-game-theory.pdf) (44 pages, appendix included). The PDF predates the corrections of December 21, 2026; `paper/paper.md` and `paper/appendix.md` are current (see [Corrections](#corrections)).

## Status

- **Wizard is not solved here.** "Solved" has a settled meaning only for two-player zero-sum games. With three or
  more players there is no game value and no single optimal strategy to find: equilibria differ in value, and this
  repository holds exact examples of that. The full 60-card game is also far beyond exact methods. Section 10 of the
  paper says, result by result, what is proved, what is certified numerically and what is only measured.
- **The furthest point reached on the real deck** is round 2 at a table of three: a certified near-equilibrium after
  56 of the 60 possible turn-ups, in which no seat can gain more than 0.0016 points per round. No separate program has
  checked it, the Wizard turn-up was not run, and it says nothing about four players or about later rounds.
- **This was produced by AI.** The text, the code and the checks were produced by an AI model (Claude, by Anthropic)
  coordinating AI agents, at Justin Alick's request, on December 13 and 14, 2026. No human has checked the proofs or
  the code. Nothing here is peer reviewed.
- **Errors were found repeatedly.** AI referee passes caught mistakes in the first draft and in the second round of
  work, and an AI council audit on December 21, 2026 found statements that went beyond their data, all listed under
  [Corrections](#corrections). Read the rest with that in mind, and rerun what matters to you: everything is seeded.

## Results and the evidence behind them

| Result | Evidence | Where |
|---|---|---|
| Raising a bid from b to b+1 pays exactly when a marginal condition holds; a single doubtful trick is worth bidding when it is more than 3/7 likely | proved; the 3/7 case has long been known to players | Section 4, `theory/` |
| Round 1 for three to six players: every seat's bid after every sequence of earlier bids, and the suit the dealer names after a Wizard turn-up | exact rational arithmetic, checked by brute force; the outcome is unique for 56 of 60 turn-ups; the same construction for one-card Oh Hell is earlier work (Taylor, 2021) | Section 5, `r1exact/` |
| After a Wizard turn-up, round 1 has a continuum of equilibria with different seat values at every table size | the continuum is proved (Proposition 7); that seat values differ along it is shown by exact segments with identical bids and changing values at every table size (three players: seat 1 from 1823645/97527 to 1822030/97527, `ext/referee2/r1/step5_segments.log`); twelve profiles for three to six players confirmed by three referee programs | Section 5.3, Appendix A, `ext/theory2/`, `ext/referee2/r1/` |
| Rounds with card play have exact Nash equilibria with different seat values after the same turn-up, on decks of 7, 8 and 11 cards | exact arithmetic, confirmed by a referee's own programs; plain Nash equilibria only, and seven pairs survive the removal of threats that are not credible | Section 6.6, `ext/theory2/`, `ext/referee2/play/` |
| Three-player near-equilibria at hand size two on eight decks of 11 to 36 cards | exact best-response computation: total gain 0.0004 to 0.0061 points per round; confirmed by separate code on the 11-, 16- and 20-card decks, on a 24-card deck with four Wizards and four Jesters (D24) and on W24, each in all three turn-up classes, and on the suited and Jester turn-ups of W28, not on the Wizard turn-up of W28 or on 32 and 36 cards; different runs reach different near-equilibria | Sections 6.1 to 6.7, `small/`, `ext/scale/`, `ext/referee2/small/` |
| Round 2 of the real 60-card game for three players, after a suited card or a Jester is turned up (56 of 60 turn-ups) | the solver's own exact best response: total gain 0.0028 and 0.0039 points per round; no check by separate code; the Wizard turn-up needs 17 GB and was not run | Sections 6.7 and 9.7, `ext/scale/` |
| Hand size three: every round of a nine-card game | exact best response, total gain 0.0012 points over the three rounds, the last two rounds confirmed by a referee's evaluator; regret minimization did not converge | Section 6.8, `ext/mini/`, `ext/referee2/small/` |
| Open-hand search can be exploited on the 16-card deck: one seat gains 1.5 to 4.0 points per round against it | exact | Section 6.4 |
| Full game, four players: a search player that reads the bids beats a calibrated heuristic by 2.4 to 7.2 points per round as its sample grows from 10 to 160 deals, so the heuristic can be exploited by at least that much | simulation with 95% intervals, recomputed by a referee from the per-game files; relative to these players only, and no upper bound exists | Sections 7.2 and 7.8, `full/`, `ext/ladder/`, `ext/referee2/ladder/` |
| Bidding for the win in the final round raises a player's share of games won from 24.6% to 27.5% | simulation of one deviating player | Section 8, `match/` |
| Equilibria of the match itself, where every player maximizes his chance of winning, on decks of six and nine cards | exact gain over the whole match, summed over the three starting positions: 0.0001 and 0.08 percentage points of win probability (at most 0.00005 and 0.03 for any one position); the six-card match confirmed in exact arithmetic, the nine-card match by an independent evaluator over all 315 score states, in double precision | Section 8.6, Appendix D, `ext/matchgame/`, `ext/referee2/match/` |

## Quick checks

Requirements: gcc (C11) and Python 3. None of the checks below needs numpy; some other scripts do (`full/search_pooled/series.py`, `full/analyze.py`, `full/make_report.py`, `small/analyze.py`, `match/analyze_*.py`, `match/lead_stats.py`, `ext/scale/realdeck*.py`, `ext/scale/rules.py`, `ext/scale/scaling.py`, `ext/referee2/r1/probe_grid.py`, `ext/ladder/compare_tables.py`, the scripts of `referees/`). Each check runs in seconds, except the round-1 conventions check, which takes about a minute.

```
# the shared rules engine's trick winner against an independent Python implementation of the trick rule
cd shared && gcc -O3 -o test_engine test_engine.c && ./test_engine tricks 300000 | python3 crosscheck.py

# the propositions, the kingmaker position and the deal counts
cd ../theory && python3 theory_checks.py

# three exact round-1 equilibria after a Wizard turn-up, three players (about a minute)
python3 r1_wizard_turnup_conventions.py

# the tables of Section 7.2 and Appendix C from the included per-game files
cd ../full/search_pooled && python3 pool.py && python3 paired.py

# second round: two exact Nash equilibria of an 8-card deck with different seat values after a Jester turn-up
# (19.22 / 21.44 / 23.92 against 18.37 / 21.05 / 23.46; the profiles with the dominated cards corrected)
cd ../../ext/theory2 && python3 verify_ne.py ../referee2/play/repaired/ne8_p_uJ1_m0_0.txt && python3 verify_ne.py ../referee2/play/repaired/ne8_p_uJ1_m0_1.txt

# second round: the tournament figures of Section 7.8, recomputed by the referee's script from the per-game files
cd ../referee2/ladder && python3 -I referee.py | diff - results_referee.txt
```

The full runs take longer and are listed below. Everything ran on two CPU cores; the real-deck run needs 4 GB of
memory.

## Contents

| Directory | Contents | How to run |
|---|---|---|
| `paper/` | `wizard-game-theory.pdf`; its text, `paper.md` and `appendix.md`, exported from the document the paper was written in (the two charts appear there as captions; the charts themselves are in the PDF); `SOURCES.md`, which maps each section's numbers to the files below | |
| `paper/pdf/` | The scripts that typeset the PDF: `build_pdf.py` (Markdown to LaTeX through pandoc; it changes typography only: plain-text formulas become typeset ones, tables get column widths, the two charts become figures), `make_figures.py` (the two charts as vector figures, from the rows in `data/`, which match `r1exact/chart_n4.csv` and the H1 rows of `full/card_values_n4.csv`), and the generated `build/wizard.tex` with its two figure files | `sh build.sh` (needs matplotlib, pandoc 3 and pdflatex); with LaTeX alone, run `pdflatex wizard.tex` three times in `build/` |
| `shared/` | `wizard.h`: the one rule implementation used by every component (deck size set by -DWIZ_NS/-DWIZ_NR/-DWIZ_NW/-DWIZ_NJ); `RULES.md`; `test_engine.c` (round-1 Monte Carlo and a trick dump); `crosscheck.py` (independent Python implementation of the trick rule; it checks the trick winner only, and the legality of plays is checked exhaustively by the referee's `ext/referee2/small/mini/rw_rules.h`) | see Quick checks |
| `theory/` | Numerical checks of the propositions: `theory_checks.py` (bid formula, convexity, kingmaker position, deal counts), `pb_rules.py` (bidding rules on model hands), `dealer_trump_check.py` (dealer's trump choice on prior beliefs), `r1_prior_exact.c` and `r1_pbe_check.c` (independent brute-force replication of round 1 for 3 and 4 players), `r1_wizard_turnup_conventions.py` (three exact round-1 equilibria after a Wizard turn-up, 3 players, and one convention that is not an equilibrium; output in the `.txt` beside it), `neustifter_check.py` (first-round probabilities of a 2016 thesis against the exact solver) | `python3 theory_checks.py`; `gcc -O3 -o r1_pbe_check r1_pbe_check.c && ./r1_pbe_check 4`; `python3 r1_wizard_turnup_conventions.py` |
| `r1exact/` | Exact round-1 solver (`wizcount.c`, `r1lib.py`, `r1solve.py`, `enum_rules.py`), validators (`brute.c`, `mc.c`, `validate_*.py`), full results (`REPORT.md`, CSV, `equilibrium_n*.json`) | `bash run_all.sh` (about 16 minutes; `QUICK=1` skips the brute force) |
| `small/` | Reduced-deck solver and exact best response (`wz.c`), independent brute-force evaluator (`naive.c`), baselines, analysis scripts, results in `out/` and `REPORT.md` | `sh reproduce.sh` (about 36 CPU-minutes; needs about 5 GB of disk for strategy files) |
| `full/` | Full-deck engine and players (`engine.h`, `h1.h`, `mc.h`, `players.h`, `main.c`), calibrated tables (`tables/`), results (`REPORT.md`, CSV), score-aware bidder hook (`hook.h`) | `make && ./wizsim test && ./run_all.sh h1` (stages listed in `run_all.sh`; about 39 CPU-minutes in total) |
| `full/search_pooled/` | The search-against-heuristic tournaments on two or three independent sets of deals: per-game files of the original seed-1001 runs (`seed1001/`) and of the fresh seeds 7101 to 7107 (`fresh/`), `run_fresh.sh`, and the scripts behind Section 7.2, Section 7.6 and Appendix C: `pool.py`, `paired.py`, `series.py` (outputs in the `.txt`/`.csv` beside them) | `python3 pool.py; python3 paired.py; python3 series.py` re-derive the tables from the included per-game files (series.py takes about 2 minutes); `sh run_fresh.sh A` to `E` re-run the fresh tournaments (about 23 CPU-minutes, needs `make` in `full/` first) |
| `match/` | Match-level experiments built on the full-deck engine: `hook_match.c` (bids for the win in the last L rounds), `lead_stats.py`, `analyze_match.py`, `analyze_all.py`, logs and per-game results | see below |
| `lit/` | `REPORT.md`: rules verification table, prior work, verified reference list | |
| `referees/` | The referee agents' own code and outputs: `numbers/` (round 1 by brute force, small-game certificates, fresh-seed tournaments, match-level scripts), `theory/` (proposition checks, the Wizard turn-up equilibria) and `final_check/` (the last check of the corrected text: pooling, series intervals, an independent round-1 checker). Large intermediate files are left out | see the scripts; several in `numbers/` expect the build products of `small/` and `full/` |

The second round of work (December 14, 2026) is under `ext/`, one directory per agent, each with its own `REPORT.md`:

| Directory | Contents | How to run |
|---|---|---|
| `ext/lit2/` | Second literature pass: whether Wizard was ever called solved, prior art for the paper's own results, expert strategy writing; `search_log.tsv` and `api_queries.tsv` record the searches | |
| `ext/theory2/` | Round 1 after a Wizard turn-up for three to six players (`r1eq.c` finder, `r1verify.c` brute-force verifier, twelve profiles `prof_n*.txt`), the map of three-player equilibria (`r1grid.c`, `grid_n3_D*.txt`), the segments behind Proposition 7 (`task4_segments.log`), and exact pure Nash equilibria at hand size two on 7, 8 and 11 cards (`wz2.c` finder, `verify_ne.py` exact verifier, profiles in `ne7/`, `ne8/`, `ne11/`) | `./run_task1.sh`, `./scan_conventions.sh`, `./run_task2.sh`, `./run_task3.sh`, `./verify_task3.sh`, `./run_task4.sh`, `./negative_controls.sh` (about 4 CPU-minutes together) |
| `ext/mini/` | Complete small games at any hand size (`mz.c`, brute force `naive.c`): the nine-card deck in all three rounds, a twelve-card deck in two, a ten-card deck, and exact exploitability of simple strategies; results in `out/` (`tables.txt`, `summary.json`) | `sh build.sh`, then the stages of `run_all.sh` and `run_extra.sh` listed in its report (about 30 CPU-minutes) |
| `ext/matchgame/` | The match objective on six and nine cards: solver with an exact best response over the whole match (`mg.c`), independent brute force for the six-card game (`bf_check.py`), all outputs in `runs/` | `sh run_m6.sh` (about 200 CPU-seconds), `sh run_m9.sh` (about 19 CPU-minutes) |
| `ext/scale/` | Hand size two on larger decks and on the real deck: the modified solver (`wz2.c`, generated from `wz_orig.c` by `mkwz2.py`), brute force (`naive.c`, `naive_sub.c`), certificates and bid tables in `out/` (`r60_*` are the real deck), cost measurements, `cpu_ledger.csv` | build lines in Section 6 of its report, then `sh reproduce.sh` (about 50 CPU-minutes; 4 GB of memory and about 2 GB of temporary disk for the real deck). Strategy files are not kept: each is 1.8 GB and `real_root.sh` regenerates it |
| `ext/ladder/` | Full-game tournaments: search with 40, 80 and 160 sampled deals against the heuristic (`t1/`), a second-generation heuristic refitted to search play (`gen2/`), and its tournaments (`t2/`); `src/` is a copy of `full/` as of December 14 (`full/` has since gained opt-in players only), `srcx/` the extended engine (`srcx.diff`) | `sh reproduce.sh <stage>`, stages and CPU seconds in Section 8 of its report (about 45 CPU-minutes) |
| `ext/sampler/` | Fourth round (December 21, 2026): the search players' sampler conditioned on the trump named after a Wizard turn-up, exact void sampling, paired ablations (`results.txt`), unit tests (`test_sampler.c`) | `sh run_all.sh <stage>`, one stage at a time (build, identity, unittest, games, wtu, wtuv, uni, analyze; about 50 CPU-minutes) |
| `ext/referee2/` | Five referees' own programs, logs and reports: `r1/` (round-1 equilibria, with three engines of its own), `play/` (the exact equilibria with card play; `repaired/` holds the profiles with the dominated cards corrected), `small/` (small games and the 24-card deck, with its own evaluator `refeval.c`), `match/` (the match game) and `ladder/` (the tournaments) | each has a run script (`run.sh`, `run_all.sh` or `reproduce.sh`); about 33 CPU-minutes together. Several expect the build products of the package they check, so build that first |

Left out of `ext/` because one documented command regenerates them: compiled programs, the referees' strategy dumps
(about 640 MB, md5 sums in `ext/referee2/small/LARGE_FILES_MANIFEST.txt`) and the finer grids of `ext/referee2/r1/`
(`./fam N > cells_N.txt` for N from 36 to 96).

Reports written by the agents call their instructions "the brief". Ten of the eleven second-round reports were
returned as text by the agent and filed by the coordinating model; each says so in its first line. The report of
`ext/scale/` is generated by its own script, `mkreport.py`.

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
  reproducibility table of Appendix D (Appendix E since the second round).
- The literature review had missed earlier work: equilibria computed for two-player relatives of Oh Hell (Littman et
  al., 2006; Waitman, 2025) and a 2016 thesis with first-round probabilities (Neustifter). Section 3 had said no
  earlier work computes an equilibrium for Wizard or Oh Hell; it now cites all three and limits the claim to Wizard
  and to exact-bid games with hidden hands and three or more players. The thesis's values agree with this project's
  wherever they should (`theory/neustifter_check.py`). Details are in the addendum of `lit/REPORT.md`. More may be
  missing: these turned up in a plain web search.
- For publication: workspace paths in comments and in the scripts of `referees/final_check/` were made relative (those
  scripts reproduce their saved outputs unchanged), `lit/REPORT.md` lost its hand-over note and its list of local
  working files, and a credit for the random-number algorithm was added to `full/engine.h`.

Second round (December 14, 2026). Corrections to what the first version said:

- The rule that a single doubtful trick is worth bidding above 3/7 was presented as a result. It has been on
  Wikipedia since March 2012 and the paper now says it has long been known to players (`ext/lit2/REPORT.md`).
- That optimal play is not unique with three or more players was presented as a finding. It is a known property of
  such games (Luckhardt and Irani, 1986; Sturtevant, 2003; Szafron et al., 2013). The paper now cites that work and
  claims only the Wizard examples.
- The words "solved numerically" were removed. Section 10 now says what "solved" means and why it does not apply.
- The 20-card near-equilibrium (0.006, no independent check) is replaced by one at 0.0009 that agrees with brute force.

Changes the second-round referees made to the new results before they entered the paper:

- Round 1, three players: the dealer's largest value over the family of equilibria is 799220/32509 = 24.5846, not
  24.5784. The agent's search grid had missed the maximum. Proposition 7 gained the condition that every suit is named
  by at least n of the dealer's possible cards, and a halfway mixture of two of the equilibria is not an equilibrium.
- Exact equilibria with card play: as found, every one has the dealer play a strictly dominated card at information
  sets off the path, and the pair first put forward, on the 7-card deck, exists only because of such a card. 25 of the
  48 remain equilibria once those cards are corrected. The paper reports only the seven pairs that survive.
- Tournaments: an apparent effect of bidding position was an artifact of the baseline. The gain of 0.9 against search
  players is the best of four exploiters tried, and the second-generation search edge differs from the first by +0.28 ± 0.40 (10 deals) and +0.20 ± 0.48 (20 deals), paired on the same deals: no reduction in exploitability was detected.
- Match game: what playing for points costs depends on what the points strategy does at decisions it never reaches
  among points players, from 1.7 to 10.9 points of win probability in the six-card game. The bid that is not meant to
  be made wins 15.7% against 9.7% for the honest bid, not against 6.7%.

Not checked by separate code: the real-deck computation, the Wizard turn-up of W28 and the decks of 32 and 36 cards (the Wizard and Jester turn-ups of W24 and the suited and Jester turn-ups of W28 were checked on December 21, 2026, `ext/referee2/small/x2/`).
The nine-card match game was checked beyond one score position on December 21, 2026 (`ext/referee2/match/x9/`). The last step of Section 6.6 (an equilibrium of the game without the dominated cards is
an equilibrium of the game with them) was added after the referee reports and was not refereed.

For publication, workspace paths in eight scripts and three logs of `ext/referee2/ladder/` and `ext/referee2/small/`
were made relative. The five ladder scripts reproduce their saved outputs unchanged. The two comparison scripts in
`small/` need the regenerated dumps and were not rerun.

Third set of corrections (December 14, 2026), after an audit of the public repository:

- The novelty claim of Section 3 is narrowed to Wizard and to equilibria. It had said no earlier work computes an
  equilibrium, a best response or an exploitability number for Wizard, or for any exact-bid game with hidden hands
  and three or more players. Taylor (2021, [pjt33/oh_hell_analysis](https://github.com/pjt33/oh_hell_analysis))
  analyses the one-card round of Oh Hell for three to seven players, every bid sequence included, by the same
  seat-by-seat recursion as Section 5, and the 2012 first-bidder thresholds on Wikipedia are a best response for the
  first seat of round 1. Section 3 now says only that no earlier equilibrium computation for Wizard was found, credits
  Taylor (2021), and says what Section 5 adds for Wizard. Sections 1 and 3 cite it and the abstract mentions it.
- Snelleman (2020) was described as reporting results against rule-based and random players only. The thesis also
  plays four matches against three human players, and its Monte Carlo player, which samples deals, is a precursor of
  the search players of Section 7. Section 3 now says so.
- "Solved" and "solution" no longer describe results of this paper: the title says "exact opening-round equilibrium",
  and the abstract, Sections 1, 5, 6, 8, 9 and 12 and Appendices B and D say "equilibrium" or "computed".
- `paper.md` lost two artifacts of its export (an "@" in the byline, and HTML placeholders for the two charts, now
  captions), `lit/REPORT.md` has a second addendum, two scratch files and an unused backup file were removed, the
  quick check of Section 6.6 uses the 8-card pair, whose values differ visibly, and a license was added. The PDF was
  rebuilt; no number changed.

Fourth set of corrections (December 21, 2026), after an audit by an AI council (several AI models proposing, criticizing and checking one another; no human has checked it). It compared the text with the data behind it and found no code error that changes a published number, but many statements that went beyond their data. The text now says what the data say:

- The table of Section 9.7 (first bidder's bids in round 2) was checked row by row against `ext/scale/out/r60_seat1_bids_suited.csv`. Three rows were wrong. Two side cards in different suits: a Jack bids 1 beside a 7 or better, not a 6 (with a 6 it depends on the suits). Two side cards in one suit: Jack and 10 bids 1 in every suit, Jack and 9 in only two of three. Two trumps: the second-lowest with the sixth-lowest of the twelve unseen trumps mixes 1 (0.31) and 2 (0.69), which the row omitted. The paper now lists the three kinds of hand at which the computed profile is not symmetric across the side suits; all are near-ties.
- "0.08" (M9) and "0.0001" (M6), described as the gain open to one deviating player in the match game, are sums over the three starting positions. M9: 0.0277 + 0.0240 + 0.0243 = 0.0760; M6: 0.0000139 + 0.0000488 + 0.0000244 = 0.0000871. At most 0.03 and 0.00005 for any one.
- "Beyond 150 points either way nothing is left to decide" is an observation about the simulated bidder, not a bound: a 15-trick final round can swing a score by 320 points (+170 against -150).
- In Section 8.6 and Appendix D, "bid differs" is the total-variation distance between the two bid distributions, weighted by how often the decision is reached; "higher" and "lower" are probabilities for independent draws. The text had read them all as shares of decisions. The tie conventions (Proposition 6 counts a tie as a loss; the simulations and the match solver split it) are now stated.
- The abstract and introduction gave "0.003" for the real deck. The figures are 0.0028 after a suited card and 0.0039 after a Jester; 0.0029 is their weighted average over the 56 turn-ups.
- The round-1 continuum after a Wizard turn-up is proved (Proposition 7), but the proposition does not show that seat values differ along it. Exact segments with identical bids and changing values at three to six players do (`ext/referee2/r1/step5_segments.log`; Appendix A now cites them).
- "Confirmed by separate code up to 24 cards" is now stated as coverage: the 11-, 16- and 20-card decks, a 24-card deck with four Wizards and four Jesters (all three turn-up classes) and the suited turn-up of W24. The new checks below extend it to all of W24 and to two of the three turn-up classes of W28.
- "As the bid-dependent bonus predicts" (the expected-score bid is one above the median or the mode) is an observation about 2,400 simulated hands, not a theorem: for (0.46, 0.04, 0.05, 0.45) the mode is 0, the median 1 and the best bid 3.
- "The second-generation comparison holds to within 0.3 points" is now the paired differences, +0.28 ± 0.40 (10 deals) and +0.20 ± 0.48 (20 deals); no reduction in exploitability was detected.
- "Against heuristic players that assumption is exactly right" (Section 7.2) was false. The search player's sampler conditions on hand sizes, known voids and, when reading bids, a Gaussian likelihood of the bids. It does not condition on the trump the dealer named after a Wizard turn-up (4 of 60 turn-ups), and a fallback can drop known voids (1,876 of 33.2 million sampled worlds in `full/logs/stage_mc1.log`). The margins are results for the player as it ran.
- The dealer's maximum in round 1 after a Wizard turn-up, three players, is 799220/32509 = 24.5846. `ext/theory2/REPORT.md` and `ext/theory2/task2_ranges.txt` still listed the grid maximum 24.5784; both now carry an erratum and `paper/SOURCES.md` points to the referee's exact figure.
- README: the conventions quick check takes about a minute, not 15 seconds; `shared/crosscheck.py` checks the trick winner only (legality is checked exhaustively by `ext/referee2/small/mini/rw_rules.h`); none of the quick checks needs numpy, and the scripts that do are listed.

These changes are in `paper/paper.md`, `paper/appendix.md` and `paper/pdf/build/wizard.tex`.

New work in the same pass (December 21, 2026), each package with its own `REPORT.md`:

- `ext/sampler/`: an opt-in corrected sampler for the search players (new player specs `MCIT`, `MCIV`, `MCIC`, `MCC`
  in `full/`; the published players are unchanged and reproduce their committed per-game files byte for byte).
  Conditioning on the named trump raises the 10-deal player's edge over the heuristic in rounds after a Wizard
  turn-up from 0.53 ± 0.34 to 2.66 ± 0.32 points per round when it is not the dealer, about 0.1 points per round
  over a whole game (0.100 ± 0.015, projected from those rounds for the 10-deal player; a direct 3,000-game
  comparison, +0.01 ± 0.28, cannot resolve it). Exact sampling of known voids changed nothing measurable on its own,
  but added to the trump fix it cost 0.37 ± 0.19 in those rounds, for a reason not established. Section 7.2 reports it.
- `ext/referee2/small/x2/`: the referee's evaluator on the Wizard and Jester turn-ups of W24 and the suited and
  Jester turn-ups of W28. All agree with the solver's certificates to 7 × 10^-8 points in each game (5.2 × 10^-9 weighted by
  the turn-up's probability); a perturbed profile on W11 is caught. The W28 Wizard turn-up, W32 and W36 remain unchecked.
- `ext/referee2/r1/x1/`: the six ends of the three-player family of round-1 equilibria after a Wizard turn-up, exact
  (an exact linear program over the ten regions of rules), each attained by a profile that two exact verifiers
  accept. The family is the rules at which no posterior is exactly 3/7; mixed bids at such ties are outside it. Section 5.3 and Appendix A had five of them from grids only.
- `ext/referee2/match/x9/`: an independent backward-induction check of the nine-card match game over all 315 score
  states, using none of the solver's values. It reproduces the whole-match gains 0.0277, 0.0240 and 0.0243 percentage
  points and every state's values to 5 × 10^-13 (double precision). Perturbed bids raise the deviator's gain as predicted exactly; the looser thresholds fixed
  before the first run (a tenfold rise) were missed, because the perturbed hands are rare, and the report says so. The paper had it
  checked at one score position.
- Reproduction: `ext/ladder/reproduce.sh` read rounds files committed only as `.csv.gz` and failed; the referee's
  `ext/referee2/ladder/run_all.sh` called binaries its build stage does not make. Both now run from a checkout of the
  tracked files. The real-deck scripts of `ext/scale/` wrote two 1.84 GB strategy files to `/tmp` and deleted the
  directory afterwards; they now use `$WIZ_TMP` (default `$HOME/wizard-scratch/real60`) and remove only their own
  files. The solver reported success when a strategy file could not be written; it now fails and writes atomically.

The PDF (`paper/wizard-game-theory.pdf`) was not rebuilt in this pass, because the machine had neither pandoc nor
LaTeX: it still shows the text of December 14. `paper/paper.md`, `paper/appendix.md` and the LaTeX source
`paper/pdf/build/wizard.tex`, which carries every change, are current; `cd paper/pdf/build && pdflatex wizard.tex`
(three times) rebuilds it.

## Notes

- None of the full-game players is an equilibrium strategy. Their strengths are relative to the players they were
  tested against.
- Wizard was created by Ken Fisher and is published by U.S. Games Systems and, in Germany, by AMIGO. This repository
  is independent work. It is not affiliated with or endorsed by the game's creator or its publishers, and it includes
  no copy of a rulebook and no card artwork. The rules are restated in `shared/RULES.md` and compared with the
  published rulebooks, quoted only in short phrases, in `lit/REPORT.md`.
- License: the code is under the MIT License (`LICENSE`); the paper (`paper/`) and the data and reports are under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
