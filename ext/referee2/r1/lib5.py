#!/usr/bin/env python3
"""lib5.py -- helpers for the step 5 / step 6 scripts: write dealer rules and
profiles, call `rv` (build, engines), call the exact judge, log CPU time."""
import os, subprocess, sys, resource, time
from fractions import Fraction as Fr
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
T2 = os.path.join(HERE, "..", "..", "theory2")
sys.path.insert(0, HERE)
import judge

WORK = os.path.join(HERE, "work")
os.makedirs(WORK, exist_ok=True)


def lcm(a, b):
    return a * b // gcd(a, b)


def scale(X, D, D2):
    assert D2 % D == 0
    return [[x * (D2 // D) for x in row] for row in X]


def mix(X0, D0, X1, D1, lam):
    """dealer rule (1-lam)*X0/D0 + lam*X1/D1 as integers over a common denominator"""
    lam = Fr(lam)
    D = lcm(lcm(D0, D1) * lam.denominator, 1)
    rows = []
    for r0, r1 in zip(X0, X1):
        row = [(1 - lam) * Fr(a, D0) + lam * Fr(b, D1) for a, b in zip(r0, r1)]
        rows.append(row)
    D = 1
    for row in rows:
        for v in row:
            D = lcm(D, v.denominator)
    return [[int(v * D) for v in row] for row in rows], D


def write_rule(path, n, D, X):
    with open(path, "w") as f:
        f.write("%d %d\n" % (n, D))
        for row in X:
            assert sum(row) == D and min(row) >= 0
            f.write("%d %d %d %d\n" % tuple(row))


def write_profile(path, n, D, X, M):
    with open(path, "w") as f:
        f.write("%d %d\n" % (n, D))
        for row in X:
            f.write("%d %d %d %d\n" % tuple(row))
        for t in range(4):
            for i in range(n):
                for h in range(1 << i):
                    f.write("%d %d %d %x\n" % (t, i, h, M[(t, i, h)]))


def _run(label, out, args):
    """runs rv under nice, appends user+sys CPU seconds of the child to cpu.log"""
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    with open(out, "w") as f:
        p = subprocess.run(["nice", "-n", "5", os.path.join(HERE, "rv")] + args, stdout=f, stderr=subprocess.PIPE, text=True)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    with open(os.path.join(HERE, "cpu.log"), "a") as f:
        f.write("%s %.3f %.3f rc=%d\n" % (label, r1.ru_utime - r0.ru_utime, r1.ru_stime - r0.ru_stime, p.returncode))
    if p.returncode != 0:
        raise RuntimeError("rv failed: %s" % p.stderr)
    return p.stderr


def build(name, n, D, X, tie1=False):
    """forward induction for the dealer rule X/D; returns profile path and number of ties"""
    rule = os.path.join(WORK, name + ".rule")
    prof = os.path.join(WORK, name + ".prof")
    write_rule(rule, n, D, X)
    err = _run("build.%s" % name, prof, ["build1" if tie1 else "build", rule])
    ties = int(err.strip().split("exact ties:")[1])
    return prof, ties


def tables(name, prof, engines):
    """count tables by each engine; all must be byte-identical; returns the path of the first"""
    paths = []
    for e in engines:
        p = os.path.join(WORK, "%s.%s" % (name, e))
        _run("%s.%s" % (name, e), p, [e, prof])
        paths.append(p)
    first = open(paths[0], "rb").read()
    for p in paths[1:]:
        if open(p, "rb").read() != first:
            raise RuntimeError("engines disagree on %s" % name)
    return paths[0]


def verify(name, prof, engines):
    tab = tables(name, prof, engines)
    P = judge.load_profile(prof)
    res, vals = judge.judge(P, judge.load_tables(tab, P[0]))
    return res, vals, P


def engines_for(n):
    return {3: ["m1", "m2", "m3"], 4: ["m1", "m2", "m3"], 5: ["m1", "m3"], 6: ["m1", "m3"]}[n]


def short(res):
    return "equilibrium=%s (bids not optimal %d+%d, ties %d, dealer's largest gain %s, reachability mismatches %d, min |posterior-3/7| %s)" % (
        res["equilibrium"], len(res["bid_violations_others"]), len(res["bid_violations_dealer"]), len(res["ties"]),
        res["dealer_largest_gain"], res["reachability_mismatches"], res["min_margin"])
