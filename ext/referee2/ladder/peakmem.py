#!/usr/bin/env python3
"""peakmem.py -- runs referee.py once and prints the peak resident memory of that process (for the 500 MB limit)."""
import resource, subprocess, sys
with open('results_referee.txt', 'w') as out:
    rc = subprocess.call(['nice', '-n', '5', sys.executable, '-I', 'referee.py'], stdout=out)
r = resource.getrusage(resource.RUSAGE_CHILDREN)
print('referee.py: exit %d, CPU %.1f s, peak resident memory %.0f MB' % (rc, r.ru_utime + r.ru_stime, r.ru_maxrss / 1024.0))
