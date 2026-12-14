#!/usr/bin/env python3
"""check_grid_sample.py FILE STEP -- independent check of the grid enumeration (r1grid.c, which works cell by cell):
for every STEP-th equilibrium listed in FILE, build the full profile with r1eq (fixed Jester and Wizard rules,
suited dealers on their own suit), verify it by brute force with r1verify, and compare the exact seat values."""
import subprocess, sys, os, re, tempfile
here = os.path.dirname(os.path.abspath(__file__))
lines = open(sys.argv[1]).read().split("\n"); lines = [l for l in lines if l]
step = int(sys.argv[2]); D = int(sys.argv[3]) if len(sys.argv) > 3 else 12
tmp = os.path.join(tempfile.gettempdir(), "t2_prof_%d.txt" % os.getpid())
n = bad = 0
sel = lines[::step] + [lines[-1]]
for l in sel:
    j, w, v1, v2, v3 = l.split()
    subprocess.run([os.path.join(here, "r1eq"), "3", "J=" + j, "W=" + w, "low=own", "D=%d" % D, "out=" + tmp, "quiet"], check=True, capture_output=True)
    out = subprocess.run([os.path.join(here, "r1verify"), tmp], check=True, capture_output=True, text=True).stdout
    ex = [x for x in out.split("\n") if x.strip().startswith("exact:")][0].split()[1:]
    ok = "VERDICT: EQUILIBRIUM (exact)" in out and ex == [v1, v2, v3]
    n += 1; bad += not ok
    if not ok: print("MISMATCH", l, ex)
os.remove(tmp)
print("%s: %d equilibria listed; %d sampled (every %dth and the last); brute-force verifier agrees on verdict and exact seat values for %d; disagreements: %d" % (os.path.basename(sys.argv[1]), len(lines), n, step, n - bad, bad))
