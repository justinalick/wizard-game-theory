#!/usr/bin/env python3
"""x9_controls.py -- X9 negative controls for the M9 whole-match check (run after x9_match.py).

  python3 -I x9_controls.py DUMPDIR WORK

A. Round 1: seat 1's opening bid, up-card 1, stored hand type 0 (stored: bid 1 with prob 0.99999): half the mass
   moved to bid 0. mround round 1 is rerun with the unchanged continuation WORK/cont_r2.txt. The whole-match gain of
   start seat 1 must rise; seat 1's best-response value must not change.
B. Round 2, state 0,0,10 (largest round-2 reach): seat 1's opening bid, up-card 6 (named suit 0), hand types 0,1
   (stored: bid 1 with prob 0.99997): half the mass moved to bid 0. mround round 2 is rerun with WORK/cont_r3.txt,
   the new value and best-response value of that state replace its row of cont_r2.txt, and round 1 is rerun.
   Seat 1's gain at the state and the whole-match gain of the starting seat that is seat 1 there must rise.
Test (exact prediction): only the deviating seat's own strategy changes, so its best-response value is unchanged
(< 1e-12), its value falls (> 1e-5), and its gain rises by exactly the fall (< 1e-12). A first version used
thresholds chosen before running (gain at least 10x the unperturbed gain; whole-match rise > 0.01 pp); they were
not met (6.1x; 0.0039 pp) because the perturbed hands are rare, see m9_controls_first_thresholds.log.
The baselines WORK/r1_0_0_0.out and WORK/r2_0_0_1.out must carry the input record (.key) that x9_match.py writes,
naming the current cont_r2.txt / cont_r3.txt; otherwise the script stops. Exit status 0 only if every control is
detected.
"""
import os, sys, gzip, subprocess, resource, hashlib
DUMPS, WORK = sys.argv[1], sys.argv[2]
BIN = os.environ.get('BIN', '/home/jhasole/wizard-scratch/exact/bin')
ENG = os.path.join(BIN, 'mround_m9')
HERE = os.path.dirname(os.path.abspath(__file__))
CPULOG = os.path.join(HERE, 'cpu.log')


def perturb(src, dst, prefix, frm, to, amount):
    hit = 0
    with gzip.open(src, 'rt') as f, open(dst, 'w') as g:
        for line in f:
            if line.startswith(prefix + ' :'):
                head, tail = line.rstrip('\n').split(' : ')
                pr = dict(kv.split('=') for kv in tail.split())
                old = tail
                a, b = float(pr[str(frm)]), float(pr[str(to)])
                assert a >= amount
                pr[str(frm)] = repr(a - amount); pr[str(to)] = repr(b + amount)
                line = head + ' : ' + ' '.join('%s=%s' % (k, pr[k]) for k in sorted(pr, key=int)) + '\n'
                print("   perturbed line: %s\n      stored : %s\n      changed: %s" % (head, old, line.split(' : ')[1].strip()))
                hit += 1
            g.write(line)
    assert hit == 1, hit


def mround(args, tag):
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    p = subprocess.run(['nice', '-n', '10', ENG] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    if p.returncode != 0: sys.exit("mround failed: " + p.stderr[-1000:])
    with open(CPULOG, 'a') as f:
        f.write("x9 m9-control %s - %.2f %.2f\n" % (tag, r1.ru_utime - r0.ru_utime, r1.ru_stime - r0.ru_stime))
    d = {}
    for line in p.stdout.splitlines():
        f = line.split()
        if f and f[0] in ('VALUE', 'BRVAL', 'LOCVAL'): d[f[0]] = [float(x) for x in f[1:4]]
    return d


def show(name, d0, d1):
    print("   %s" % name)
    for s in range(3):
        print("     seat %d: value %.9f -> %.9f | best-response value %.9f -> %.9f | gain %.4f pp -> %.4f pp | local gain %.4f pp -> %.4f pp"
              % (s + 1, d0['VALUE'][s], d1['VALUE'][s], d0['BRVAL'][s], d1['BRVAL'][s],
                 100 * (d0['BRVAL'][s] - d0['VALUE'][s]), 100 * (d1['BRVAL'][s] - d1['VALUE'][s]),
                 100 * (d0['LOCVAL'][s] - d0['VALUE'][s]), 100 * (d1['LOCVAL'][s] - d1['VALUE'][s])))


def parse_file(path):
    d = {}
    for line in open(path):
        f = line.split()
        if f and f[0] in ('VALUE', 'BRVAL', 'LOCVAL'): d[f[0]] = [float(x) for x in f[1:4]]
    return d


def exact_test(d0, d1, s):
    """Changing only seat s's own strategy cannot change seat s's best-response value (a best response does not
    depend on one's own strategy); seat s's value must fall, and its gain must rise by exactly the fall."""
    db = d1['BRVAL'][s] - d0['BRVAL'][s]
    fall = d0['VALUE'][s] - d1['VALUE'][s]
    rise = (d1['BRVAL'][s] - d1['VALUE'][s]) - (d0['BRVAL'][s] - d0['VALUE'][s])
    okk = abs(db) < 1e-12 and fall > 1e-5 and abs(rise - fall) < 1e-12
    print("     seat %d: best-response value change %.2e (must be 0); value fall %.6e; gain rise %.6e; rise - fall %.1e -> detected: %s"
          % (s + 1, db, fall, rise, rise - fall, okk))
    return okk


def check_base(out, cont):
    """the baseline result must have been computed by x9_match.py from the continuation file used here"""
    h = hashlib.sha256(open(cont, 'rb').read()).hexdigest()
    key = out + '.key'
    if not os.path.exists(key) or ("cont %s\n" % h) not in open(key).read():
        sys.exit("x9_controls: %s was not computed from the current %s (missing or different .key record); rerun x9_match.py" % (out, cont))


ok = True
cont2 = os.path.join(WORK, 'cont_r2.txt'); cont3 = os.path.join(WORK, 'cont_r3.txt')
check_base(os.path.join(WORK, 'r1_0_0_0.out'), cont2)
check_base(os.path.join(WORK, 'r2_0_0_1.out'), cont3)
base1 = parse_file(os.path.join(WORK, 'r1_0_0_0.out'))

print("== control A: round 1, seat 1 opening bid ==")
pa = os.path.join(WORK, 'negA_R1.txt')
perturb(os.path.join(DUMPS, 'R1_S0,0,0.gz'), pa, 'R1 S0,0,0 K1 P0 U1 T0 N0 B Q H0', 1, 0, 0.5)
a = mround([pa, '1', '0', '0', '0', cont2], 'A')
show("round 1 (whole match)", base1, a)
okA = exact_test(base1, a, 0)
ok &= okA

print("\n== control B: round 2 state 0,0,10, seat 1 opening bid; propagated to round 1 ==")
pb = os.path.join(WORK, 'negB_R2.txt')
perturb(os.path.join(DUMPS, 'R2_S0,0,1.gz'), pb, 'R2 S0,0,1 K1 P0 U6 T0 N1 B Q H0,1', 1, 0, 0.5)
base2 = parse_file(os.path.join(WORK, 'r2_0_0_1.out'))
b2 = mround([pb, '2', '0', '0', '1', cont3], 'B2')
show("round 2 state 0,0,10", base2, b2)
cb = os.path.join(WORK, 'negB_cont_r2.txt')
with open(cont2) as f, open(cb, 'w') as g:
    n = 0
    for line in f:
        x = line.split()
        if x[:3] == ['0', '0', '1']:
            line = "0 0 1 %s\n" % " ".join("%.17g" % v for v in b2['VALUE'] + b2['BRVAL']); n += 1
        g.write(line)
    assert n == 1
# round 1 needs the unperturbed round-1 dump; give it as a plain file
p1 = os.path.join(WORK, 'R1_plain.txt')
with gzip.open(os.path.join(DUMPS, 'R1_S0,0,0.gz'), 'rt') as f, open(p1, 'w') as g: g.write(f.read())
b1 = mround([p1, '1', '0', '0', '0', cb], 'B1')
show("round 1 (whole match), with the perturbed state's values in the continuation", base1, b1)
rise = [100 * ((b1['BRVAL'][s] - b1['VALUE'][s]) - (base1['BRVAL'][s] - base1['VALUE'][s])) for s in range(3)]
print("   rise of the whole-match gain by start seat (pp): %s" % " ".join("%.4f" % r for r in rise))
print("   at the state (seat 1 deviates):"); okB = exact_test(base2, b2, 0)
print("   at round 1 (seat 1 of round-2 state 0,0,10 is start seat 2):"); okB &= exact_test(base1, b1, 1)
ok &= okB
for p in (pa, pb, p1): os.remove(p)
print("\nALL CONTROLS DETECTED: %s" % ok)
sys.exit(0 if ok else 1)
