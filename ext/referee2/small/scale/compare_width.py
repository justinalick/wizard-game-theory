#!/usr/bin/env python3
"""compare_width.py -- Part B item 7: compares the 64-bit build as shipped (tmp/w24_r0.*) with the 32-bit build
(tmp/w24_w32_r0.*) and the high-bit 64-bit build (tmp/w24_hi_r0.*): every printed number that is not a CPU time or a
memory figure, and the saved strategy tables bit for bit."""
import json, hashlib, csv, sys
def md5(fn): return hashlib.md5(open(fn, 'rb').read()).hexdigest()
TIMING = {'cpu_cfr', 'cpu_maint', 'cpu_eval', 'cpu_total', 'maxrss_MB', 'cpu_sec'}
base = 'w24_r0'; ok_all = True
for v, name in (('w24_w32_r0', '32-bit card sets (src/wz2_w32.c)'), ('w24_hi_r0', '64-bit card sets, cards on bits 40..63 (src/wz2_hi.c)')):
    print("== 64-bit build as shipped  vs  %s" % name)
    a = list(csv.DictReader(open('tmp/%s.log.csv' % base))); b = list(csv.DictReader(open('tmp/%s.log.csv' % v)))
    first = None; n = 0
    if len(a) != len(b): first = "number of evaluations %d vs %d" % (len(a), len(b))
    for ra, rb in zip(a, b):
        for k in ra:
            if k in TIMING: continue
            n += 1
            if ra[k] != rb[k] and first is None: first = "log.csv iteration %s column %s: %s vs %s" % (ra['iter'], k, ra[k], rb[k])
    print("   log.csv: %d evaluations, %d printed numbers compared (iteration, NashConv, conditional NashConv, 3 values, 3 gains, nc_cur): %s" % (len(a), n, "all identical" if first is None else "FIRST DIFFERENCE " + first))
    ok_all &= first is None
    ja = json.load(open('tmp/%s.result.json' % base)); jb = json.load(open('tmp/%s.result.json' % v))
    d = [k for k in ja if k not in TIMING and ja[k] != jb.get(k)]
    print("   result.json: %d non-timing fields: %s" % (len([k for k in ja if k not in TIMING]), "all identical" if not d else "DIFFER " + str({k: (ja[k], jb.get(k)) for k in d})))
    ok_all &= not d
    for c in ('cert', 'cert_fast'):
        ca = open('out/%s_%s.json' % (base, c)).read(); cb = open('out/%s_%s.json' % (v, c)).read()
        print("   %-9s (eval of its own saved profile, %s terminal evaluation): %s" % (c, 'mask-based' if c == 'cert' else 'fast', "byte-identical: " + ca.strip() if ca == cb else "DIFFER\n     %s     %s" % (ca, cb)))
        ok_all &= ca == cb
    ma, mb = md5('tmp/%s.avg.strat' % base), md5('tmp/%s.avg.strat' % v)
    print("   saved average strategy (6,388,161 doubles): md5 %s vs %s: %s" % (ma, mb, "bit-identical" if ma == mb else "DIFFERENT"))
    ok_all &= ma == mb
print("OVERALL:", "exact agreement everywhere" if ok_all else "DIFFERENCES FOUND")
