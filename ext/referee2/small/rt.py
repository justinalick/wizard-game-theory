#!/usr/bin/env python3
"""rt.py LABEL cmd args... : run a command under `nice -n 5` and append
   label,user+sys CPU s,wall s,max RSS MB,exit code,command   to cpu_ledger.csv in this directory (the referee's CPU record)."""
import sys, os, subprocess, resource, time
label = sys.argv[1]; cmd = sys.argv[2:]
t0 = time.time()
rc = subprocess.call(["nice", "-n", "5"] + cmd)
ru = resource.getrusage(resource.RUSAGE_CHILDREN)
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "cpu_ledger.csv"), "a") as f:
    f.write("%s,%.1f,%.1f,%.0f,%d,%s\n" % (label, ru.ru_utime + ru.ru_stime, time.time() - t0, ru.ru_maxrss / 1024.0, rc, " ".join(cmd)))
sys.exit(rc)
