#!/usr/bin/env python3
"""x1_verify.py -- X1: rebuild every witness of x1_witnesses.txt as a full 59-card profile and
verify it with two existing exact verifiers:
  (1) the referee's: `rv build` (forward induction), `rv m1`, `rv m2` (plain enumeration of all
      ordered deals), `rv m3` (tables must be byte-identical), then ../judge.py (exact);
  (2) theory2's ext/theory2/r1verify.c, default and naive (all cards enumerated) modes.
Checks: equilibrium, no exact tie, seat values equal to the exact extremes of x1_extremes.py.
Negative controls: for each witness, the closest-to-3/7 bid is flipped (must be rejected by
both verifiers), and the dealer-maximum witness with the Wizard holder moved to a suit of lower
Wizard-holder value must be rejected (dealer gain > 0).

  BIN=<dir with rv and r1verify> python3 -I x1_verify.py
Exit status 0 only if every witness is verified and every negative control is rejected.
"""
import os, sys, subprocess, resource, re
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.dirname(HERE)
sys.path.insert(0, R1)
import judge
from fractions import Fraction as Fr
from math import lcm

BIN = os.environ.get("BIN", "/home/jhasole/wizard-scratch/exact/bin")
WORK = os.environ.get("WORK", "/home/jhasole/wizard-scratch/exact/work")
os.makedirs(WORK, exist_ok=True)
CPU = os.path.join(HERE, "cpu.log")


def run(label, args, out=None):
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    p = subprocess.run(["nice", "-n", "5"] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    with open(CPU, "a") as f:
        f.write("%s %.3f %.3f rc=%d\n" % (label, r1.ru_utime - r0.ru_utime, r1.ru_stime - r0.ru_stime, p.returncode))
    if out:
        with open(out, "w") as f: f.write(p.stdout)
    return p


def write_rule(path, D, X):
    with open(path, "w") as f:
        f.write("3 %d\n" % D)
        for row in X:
            assert sum(row) == D and min(row) >= 0
            f.write("%d %d %d %d\n" % tuple(row))


def rule_rows(w, j):
    D = 1
    for v in list(w) + list(j): D = lcm(D, v.denominator)
    X = [[D if t == c // 13 else 0 for t in range(4)] if c < 52 else ([int(x * D) for x in w] if c < 55 else [int(x * D) for x in j]) for c in range(59)]
    return D, X


def rv_verify(name, prof):
    tabs = []
    for e in ("m1", "m2", "m3"):
        t = os.path.join(WORK, "%s.%s" % (name, e))
        p = run("%s.%s" % (name, e), [os.path.join(BIN, "rv"), e, prof], t)
        assert p.returncode == 0, p.stderr
        tabs.append(open(t, "rb").read())
    same = tabs[0] == tabs[1] == tabs[2]
    P = judge.load_profile(prof)
    res, vals = judge.judge(P, judge.load_tables(os.path.join(WORK, "%s.m1" % name), P[0]))
    return same, res, vals


def t2_verify(name, prof):
    out = {}
    for mode in ("agg", "naive"):
        args = [os.path.join(BIN, "r1verify"), prof] + (["naive"] if mode == "naive" else [])
        p = run("%s.r1verify.%s" % (name, mode), args)
        txt = p.stdout
        m = re.search(r"exact:\s*(\S+)\s+(\S+)\s+(\S+)", txt)
        t = re.search(r"exact ties at 3/7: (\d+)", txt)
        # a crash or a missing verdict is neither acceptance nor rejection: both need exit status 0 and an explicit verdict
        out[mode] = dict(verdict=p.returncode == 0 and "VERDICT: EQUILIBRIUM (exact)" in txt,
                         rejected=p.returncode == 0 and "VERDICT: NOT an equilibrium" in txt, values=[Fr(x) for x in m.groups()] if m else None,
                         ties=int(t.group(1)) if t else None, rc=p.returncode, text=txt)
    return out


def short(res):
    return "equilibrium=%s (bids not optimal %d+%d, ties %d, dealer's largest gain %s, reachability mismatches %d, min |posterior-3/7| %s)" % (
        res["equilibrium"], len(res["bid_violations_others"]), len(res["bid_violations_dealer"]), len(res["ties"]),
        res["dealer_largest_gain"], res["reachability_mismatches"], res["min_margin"])


allok = True
lines = [l for l in open(os.path.join(HERE, "x1_witnesses.txt")) if not l.startswith("#")]
for l in lines:
    head, ws, js = l.split("|")
    label, seat, sense, val, att = head.split()
    seat = int(seat); val = Fr(val)
    w = [Fr(x) for x in ws.split()]; j = [Fr(x) for x in js.split()]
    D, X = rule_rows(w, j)
    rule = os.path.join(WORK, label + ".rule"); prof = os.path.join(WORK, label + ".prof")
    write_rule(rule, D, X)
    p = run("%s.build" % label, [os.path.join(BIN, "rv"), "build", rule], prof)
    assert p.returncode == 0, p.stderr
    ties_b = int(p.stderr.strip().split("exact ties:")[1])
    same, res, vals = rv_verify(label, prof)
    t2 = t2_verify(label, prof)
    ok = (same and res["equilibrium"] and not res["ties"] and ties_b == 0 and Fr(vals[seat - 1]) == val
          and all(t2[m]["verdict"] and t2[m]["ties"] == 0 and t2[m]["values"] == [Fr(v) for v in vals] for m in t2))
    allok &= ok
    print("%s: extreme %s = %.6f; witness D = %d, w = (%s), j = (%s)" % (label, val, float(val), D, ", ".join(map(str, w)), ", ".join(map(str, j))))
    print("   referee rv build (ties %d) + m1 = m2 = m3 byte-identical: %s; judge: %s" % (ties_b, same, short(res)))
    print("   seat values (judge): %s = %s" % ("  ".join(map(str, vals)), "  ".join("%.6f" % float(Fr(v)) for v in vals)))
    for m in ("agg", "naive"):
        print("   theory2 r1verify %-5s: verdict %s, ties %s, values %s" % (m, "EQUILIBRIUM" if t2[m]["verdict"] else "NOT", t2[m]["ties"],
              "equal to the judge's" if t2[m]["values"] == [Fr(v) for v in vals] else t2[m]["values"]))
    print("   seat %d value equals the exact extreme: %s  -> %s" % (seat, Fr(vals[seat - 1]) == val, "VERIFIED" if ok else "FAILED"))

    # negative control 1: flip the bid at the information set closest to 3/7
    n, D2, X2, M = judge.load_profile(prof)
    at = str(res["min_margin_at"])
    mt = re.match(r"suit (\d+) named, (?:seat (\d+)|dealer), history bits (\d+), card (\d+)", at)
    t = int(mt.group(1)); i = int(mt.group(2)) - 1 if mt.group(2) else n - 1; h = int(mt.group(3)); c = int(mt.group(4))
    neg = os.path.join(WORK, label + ".neg1.prof")
    M2 = dict(M); M2[(t, i, h)] ^= (1 << c)
    with open(neg, "w") as f:
        f.write("%d %d\n" % (n, D2))
        for row in X2: f.write("%d %d %d %d\n" % tuple(row))
        for tt in range(4):
            for ii in range(n):
                for hh in range(1 << ii):
                    f.write("%d %d %d %x\n" % (tt, ii, hh, M2[(tt, ii, hh)]))
    same_n, res_n, _ = rv_verify(label + ".neg1", neg)
    t2n = t2_verify(label + ".neg1", neg)
    rej = (not res_n["equilibrium"]) and all(t2n[m]["rejected"] for m in t2n)
    allok &= rej
    print("   negative control: bid flipped at (suit %d, seat %d, history %d, card %d): judge %s; r1verify agg %s, naive %s -> %s"
          % (t, i + 1, h, c, "rejects" if not res_n["equilibrium"] else "ACCEPTS",
             "rejects" if not t2n["agg"]["verdict"] else "ACCEPTS", "rejects" if not t2n["naive"]["verdict"] else "ACCEPTS",
             "OK" if rej else "CONTROL FAILED"))

# negative control 2: dealer-maximum witness profile with its bids kept, but the Wizard holder now names
# suit 0 (Wizard-holder value 45130/1653 there) instead of suit 3 (2380/87); bids are NOT rebuilt
for l in lines:
    head, ws, js = l.split("|")
    if not head.startswith("seat3_max"): continue
    n, D2, X2, M = judge.load_profile(os.path.join(WORK, "seat3_max.prof"))
    X3 = [list(r) for r in X2]
    for c in (52, 53, 54): X3[c] = [D2, 0, 0, 0]
    prof = os.path.join(WORK, "neg2.prof")
    with open(prof, "w") as f:
        f.write("%d %d\n" % (n, D2))
        for row in X3: f.write("%d %d %d %d\n" % tuple(row))
        for tt in range(4):
            for ii in range(n):
                for hh in range(1 << ii):
                    f.write("%d %d %d %x\n" % (tt, ii, hh, M[(tt, ii, hh)]))
    same, res, vals = rv_verify("neg2", prof)
    t2 = t2_verify("neg2", prof)
    rej = (not res["equilibrium"]) and all(t2[m]["rejected"] for m in t2)
    allok &= rej
    print("negative control 2: dealer-maximum profile, bids kept, Wizard holder names suit 0 instead of suit 3: judge %s (bids not optimal %d+%d, dealer's largest gain %s); r1verify agg %s, naive %s -> %s"
          % ("rejects" if not res["equilibrium"] else "ACCEPTS", len(res["bid_violations_others"]), len(res["bid_violations_dealer"]), res["dealer_largest_gain"],
             "rejects" if not t2["agg"]["verdict"] else "ACCEPTS", "rejects" if not t2["naive"]["verdict"] else "ACCEPTS", "OK" if rej else "CONTROL FAILED"))
print("ALL WITNESSES VERIFIED AND ALL CONTROLS REJECTED: %s" % allok)
sys.exit(0 if allok else 1)
