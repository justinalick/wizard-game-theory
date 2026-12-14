#!/usr/bin/env python3
"""cpu_summary.py -- CPU seconds by stage from cpu_ledger.csv (written by bin/cpu.py). Writes cpu_summary.txt."""
import csv, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
groups = [
 ("build, tests, validation, timing", r"^(build_pristine|test_pristine.*|validate40|speed.*|xval.*|rebuild_xval|refcheck|poscheck|spcheck1003|fitdiag)$"),
 ("task 1: MCI:40 vs 3 H1 (2 x 400 games)", r"^t1_MCI40_"), ("task 1: MCI:80 vs 3 H1 (2 x 400 games)", r"^t1_MCI80_"),
 ("task 1: MCI:160 vs 3 H1 (2 x 250 games)", r"^t1_MCI160_"),
 ("calibration sample: MCI:10 self-play, 46,000 rounds", r"^pop_MCI10_"),
 ("fits (incl. H1 self-play sample; the first, undamped fit and the damped one)", r"^fit_all$"),
 ("heuristic tournaments (run twice: undamped tables, then damped)", r"^heur$"),
 ("MCI:10(H2) vs 3 H2 (chunks of 500; one chunk with the undamped tables)", r"^MCI10g2_vs_3H2_"),
 ("MCI:10(H2) vs 3 H1 (chunks of 500)", r"^MCI10g2_vs_3H1_"),
 ("MCI:20(H2) vs 3 H2 (chunks of 500)", r"^MCI20g2_vs_3H2_"), ("MCI:20(H2) vs 3 H1 (chunks of 500)", r"^MCI20g2_vs_3H1_"),
 ("MCI:10(H1) vs 3 H2 (chunks of 500)", r"^MCI10g1_vs_3H2_"),
 ("all-MCI:10 table, seed 7203 (chunks of 200)", r"^MCI10g1_self_"),
 ("MCI:20(H2) vs 3 MCI:10 (chunks of 200)", r"^MCI20g2_vs_3MCI10g1_"), ("MCI:10(H2) vs 3 MCI:10 (chunks of 200)", r"^MCI10g2_vs_3MCI10g1_"),
 ("H2 vs 3 MCI:10 (chunks of 200)", r"^H2_vs_3MCI10g1_"), ("H1 vs 3 MCI:10 (chunks of 200)", r"^H1_vs_3MCI10g1_"),
 ("control: MCI:10(C) vs 3 C (chunks of 500)", r"^MCI10gc_vs_3C_"),
 ("job killed by hand (CPU estimated)", r"^KILLED"),
]
S = {g: [0, 0.0, 0.0] for g, _ in groups}; other = [0, 0.0, 0.0]; tot = 0.0; wall = 0.0
with open(os.path.join(HERE, "cpu_ledger.csv")) as f:
    for x in csv.DictReader(f):
        c = float(x["cpu_s"]); w = float(x["wall_s"]); tot += c; wall += w
        for g, pat in groups:
            if re.search(pat, x["label"]): S[g][0] += 1; S[g][1] += c; S[g][2] += w; break
        else: other[0] += 1; other[1] += c; other[2] += w
lines = ["%-78s %5s %9s %9s" % ("stage", "jobs", "CPU s", "wall s")]
for g, _ in groups:
    if S[g][0]: lines.append("%-78s %5d %9.1f %9.1f" % (g, S[g][0], S[g][1], S[g][2]))
if other[0]: lines.append("%-78s %5d %9.1f %9.1f" % ("other", other[0], other[1], other[2]))
lines.append("%-78s %5s %9.1f %9.1f   = %.1f CPU-minutes" % ("TOTAL", "", tot, wall, tot / 60))
open(os.path.join(HERE, "cpu_summary.txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
