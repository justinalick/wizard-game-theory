#!/usr/bin/env python3
"""crosscheck_c_vs_python_m6.py  -- run the C program (laststate_m6, doubles; the code used for M9) on every last-round
state of M6 and compare with the exact-rational Python results in m6_check_shipped_dump.log (12 printed decimals)."""
import subprocess, re, sys
log = open('m6_check_shipped_dump.log').read()
rows = re.findall(r'^r2 (\S+)\s+v (\S+) (\S+) (\S+) \| br (\S+) (\S+) (\S+)', log, re.M)
worst = 0.0; n = 0
for st, *vals in rows:
    S = [int(x) // 10 for x in st.split(',')]
    out = subprocess.run(['./laststate_m6', 'dumps/m6_main_dump_shipped.txt'] + [str(x) for x in S], capture_output=True, text=True).stdout
    v = re.search(r'^VALUE .*?: (\S+) (\S+) (\S+)', out, re.M).groups(); b = re.search(r'^BRVAL .*?: (\S+) (\S+) (\S+)', out, re.M).groups()
    d = max(abs(float(a) - float(c)) for a, c in zip(list(v) + list(b), vals))
    worst = max(worst, d); n += 1
    print("state %-12s C value %s br %s | max |C - exact Python| %.1e" % (st, ' '.join(v), ' '.join(b), d))
print("states compared %d; largest difference between the C program (doubles) and the exact Python recomputation: %.1e (both printed with 12 decimals)" % (n, worst))
sys.exit(0 if worst < 1e-9 else 1)
