#!/usr/bin/env python3
"""x9_match.py -- X9: independent whole-match check of a miniature match profile (M9; M6 for validation) by backward
induction over score states, with mround (this directory) as the per-state engine.

  python3 -I x9_match.py DECK DUMPSRC SOLVER_OUT WORK [--budget CPUSEC] [--jobs N] [--tol T] [--full] [--adopt-last]

  DECK        m6 | m9
  DUMPSRC     a plain dump file holding every state (M6), or a directory of per-state files R<t>_S<a>,<b>,<c>.gz (M9)
  SOLVER_OUT  the solver's --precise output (STATEX lines: 12-decimal values and whole-match best-response values;
              STATE lines: reach, used ONLY to order the last-round states)
  WORK        directory for the per-state results (r<t>_<a>_<b>_<c>.out). Beside each result, r<...>.out.key records
              the sha256 of its inputs (engine binary, the state's dump, the continuation file). A result is reused
              only if its record matches the current inputs; otherwise the state is recomputed. So an earlier round
              is recomputed whenever its continuation changed (e.g. a resumed run checked more last-round states).
  --tol T     largest allowed |difference| to the solver's 12-decimal STATEX values (default 1e-11; observed 5e-13).
              Any larger difference, a state whose probability mass is not 1, or an information set with two
              disagreeing stored lines makes the exit status 1.
  --full      full-check mode: also exit 1 unless every last-round state was checked by mround (no solver number in
              any continuation).
  --adopt-last  accept last-round results without a .key record (written by x9_r3batch.py, or by this driver before
              records existed) if they are newer than their dump file and the engine binary; their record is then
              written. Earlier-round results without a record are always recomputed.

Last round: states are checked in decreasing order of the solver's reach until the CPU budget is spent. For a state
that was not checked, the solver's STATEX value and best-response value are used as its continuation (flagged).
Earlier rounds: EVERY state is recomputed by mround from the continuation values: the profile value, the
deviator's whole-match best response (his own best-response value at the next state as payoff) and the local best
response (profile value at the next state as payoff). Reach of every state is recomputed from mround's NEXT lines.
A second pass gives an upper bound that does not use the solver at all: every unchecked last-round state's
best-response value is replaced by 1.
"""
import math, os, sys, subprocess, time, json, re, resource, hashlib, threading
from concurrent.futures import ThreadPoolExecutor

args = sys.argv[1:]
opt = {}
pos = []
FLAGS = ('full', 'adopt-last')
VALOPTS = ('budget', 'jobs', 'tol')
i = 0
while i < len(args):
    if args[i].startswith('--'):
        k = args[i][2:]
        if k in FLAGS:
            opt[k] = True; i += 1
        elif k in VALOPTS and i + 1 < len(args):
            opt[k] = args[i + 1]; i += 2
        else:
            sys.exit("x9_match: unknown option or missing value: %s" % args[i])
    else:
        pos.append(args[i]); i += 1
if len(pos) != 4:
    sys.exit(__doc__)
DECK, DUMPSRC, SOLVER_OUT, WORK = pos
BUDGET = float(opt.get('budget', '1e9'))
JOBS = int(opt.get('jobs', '1'))
TOL = float(opt.get('tol', '1e-11'))
if not (math.isfinite(TOL) and TOL >= 0):
    sys.exit("x9_match: --tol must be a finite non-negative number")
FULL = opt.get('full', False)
ADOPT = opt.get('adopt-last', False)
BIN = os.environ.get('BIN', '/home/jhasole/wizard-scratch/exact/bin')
ENG = os.path.join(BIN, 'mround_' + DECK)
NR = {'m6': 2, 'm9': 3}[DECK]
os.makedirs(WORK, exist_ok=True)
CPULOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cpu.log')

# ---------------------------------------------------------------- solver numbers
statex, reach_solver = {}, {}
for line in open(SOLVER_OUT):
    f = line.split()
    if not f: continue
    if f[0] == 'STATEX':
        t = int(f[1]); S = tuple(int(x) // 10 for x in f[2:5])
        statex[(t, S)] = ([float(x) for x in f[5:8]], [float(x) for x in f[8:11]])
    elif f[0] == 'STATE' and f[1].isdigit():
        t = int(f[1]); S = tuple(int(x) // 10 for x in f[2:5])
        reach_solver[(t, S)] = float(f[5])
    elif f[0] == 'RESULT' and len(f) > 2 and f[1] == 'start':
        pass
states = {t: sorted(S for (tt, S) in statex if tt == t) for t in range(1, NR + 1)}
print("# x9_match: deck %s, %d rounds; solver STATEX lines: %s" % (DECK, NR, ", ".join("round %d: %d" % (t, len(states[t])) for t in states)))


def outname(t, S): return os.path.join(WORK, "r%d_%d_%d_%d.out" % ((t,) + S))


_sha, _sha_lock = {}, threading.Lock()


def sha_file(path):
    """sha256 of a file, cached by (path, size, mtime)"""
    st = os.stat(path)
    k = (os.path.abspath(path), st.st_size, st.st_mtime_ns)
    with _sha_lock:
        if k in _sha: return _sha[k]
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''): h.update(blk)
    with _sha_lock:
        _sha[k] = h.hexdigest()
    return _sha[k]


def dump_file(t, S):
    return os.path.join(DUMPSRC, "R%d_S%d,%d,%d.gz" % ((t,) + S)) if os.path.isdir(DUMPSRC) else DUMPSRC


def input_key(t, S, cont):
    """the record of a result's inputs: engine binary, the state's dump, the continuation file (if any)"""
    return "engine %s\ndump %s\ncont %s\n" % (sha_file(ENG), sha_file(dump_file(t, S)), sha_file(cont) if cont else '-')


def reusable(t, S, cont, out, adopt=False):
    """True if out holds a finished result computed from the current inputs"""
    if not (os.path.exists(out) and 'BRVAL' in open(out).read()):
        return False
    key = input_key(t, S, cont)
    if os.path.exists(out + '.key'):
        return open(out + '.key').read() == key
    if adopt and cont is None and os.path.getmtime(out) > max(os.path.getmtime(dump_file(t, S)), os.path.getmtime(ENG)):
        # provenance by modification time only: no record is written, so a later run without --adopt-last recomputes it
        adopted.append(S)
        return True
    return False


adopted = []


def parse_out(path):
    d = dict(next={})
    for line in open(path):
        f = line.split()
        if not f: continue
        if f[0] in ('VALUE', 'BRVAL', 'LOCVAL'): d[f[0]] = [float(x) for x in f[1:4]]
        elif f[0] == 'NEXT': d['next'][(int(f[1]), int(f[2]), int(f[3]))] = float(f[4])
        elif line.startswith('total probability mass'): d['mass'] = float(f[6])
        elif line.startswith('information sets hit'): d['notinv'] = int(re.search(r'NOT invariant: (\d+)', line).group(1))
        elif line.startswith('lookups'): d['used'] = re.search(r'stored lines used (\d+) of (\d+)', line).groups()
        elif line.startswith('# CPU seconds'): d['cpu'] = float(f[-1])
    return d


def run_state(t, S, cont=None, tag=''):
    out = outname(t, S) + tag
    if reusable(t, S, cont, out):
        return parse_out(out)
    key = input_key(t, S, cont)
    if os.path.exists(out + '.key'): os.remove(out + '.key')
    if os.path.isdir(DUMPSRC):
        src = os.path.join(DUMPSRC, "R%d_S%d,%d,%d.gz" % ((t,) + S))
        cmd = "zcat '%s' | nice -n 10 %s /dev/stdin %d %d %d %d %s" % (src, ENG, t, S[0], S[1], S[2], cont or '')
    else:
        cmd = "nice -n 10 %s '%s' %d %d %d %d %s" % (ENG, DUMPSRC, t, S[0], S[1], S[2], cont or '')
    r0 = time.time()
    p = subprocess.run(['/usr/bin/time', '-f', '%U %S %M', 'bash', '-c', cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        raise RuntimeError("mround failed on round %d state %s: %s" % (t, S, p.stderr[-2000:]))
    u, s_, m = p.stderr.strip().split('\n')[-1].split()
    with open(out + '.tmp', 'w') as f: f.write(p.stdout)
    os.replace(out + '.tmp', out)
    with open(out + '.key', 'w') as f: f.write(key)
    with open(CPULOG, 'a') as f:
        f.write("x9 %s r%d %s %s %s %s maxrss_kb=%s wall=%.1f\n" % (DECK, t, ",".join(map(str, S)), tag or '-', u, s_, m, time.time() - r0))
    return parse_out(out)


def cpu_used():
    tot = 0.0
    if os.path.exists(CPULOG):
        for line in open(CPULOG):
            f = line.split()
            if f and f[0] == 'x9' and f[1] == DECK: tot += float(f[5]) + float(f[6])
    return tot


# ---------------------------------------------------------------- last round, by reach
last = states[NR]
order = sorted(last, key=lambda S: -reach_solver.get((NR, S), 0.0))
res = {NR: {}}
cpu0 = cpu_used()
print("CPU already logged for %s before this run: %.0f s; budget for new last-round checks: %.0f s" % (DECK, cpu0, BUDGET))
todo = []
for S in order:
    if reusable(NR, S, None, outname(NR, S), ADOPT):
        res[NR][S] = parse_out(outname(NR, S))
    else:
        todo.append(S)
if adopted:
    print("adopted %d last-round results without an input record (newer than their dump and the engine); provenance by modification time only, no record written" % len(adopted))
if todo and BUDGET > 0:
    spent = [0.0]
    def job(S):
        if cpu_used() - cpu0 > BUDGET: return S, None
        return S, run_state(NR, S)
    with ThreadPoolExecutor(JOBS) as ex:
        for S, d in ex.map(job, todo):
            if d is not None: res[NR][S] = d
checked = set(res[NR])
print("last round: %d of %d states checked by mround" % (len(checked), len(last)))

# ---------------------------------------------------------------- continuation and earlier rounds
def cont_table(t, upper=False):
    """values of round t+1 for the continuation file: (v, b, source)"""
    rows = {}
    for S in states[t + 1]:
        if (t + 1) in res and S in res[t + 1]:
            d = res[t + 1][S]; rows[S] = (d['VALUE'], d['BRVAL'], 'mround')
        else:
            v, b = statex[(t + 1, S)]
            rows[S] = (v, [1.0, 1.0, 1.0] if upper else b, 'solver')
    return rows


def write_cont(path, rows):
    with open(path, 'w') as f:
        for S, (v, b, src) in sorted(rows.items()):
            f.write("%d %d %d %.17g %.17g %.17g %.17g %.17g %.17g\n" % (S + tuple(v) + tuple(b)))


def backward(tag, upper):
    for t in range(NR - 1, 0, -1):
        cf = os.path.join(WORK, "cont_r%d%s.txt" % (t + 1, tag))
        rows = cont_table(t, upper)
        write_cont(cf, rows)
        nsol = sum(1 for r in rows.values() if r[2] == 'solver')
        print("continuation for round %d%s: %d rows from mround, %d rows from the solver's STATEX lines"
              % (t, tag, len(rows) - nsol, nsol))
        res[t] = {}
        with ThreadPoolExecutor(JOBS) as ex:
            for S, d in zip(states[t], ex.map(lambda S: run_state(t, S, cf, tag), states[t])):
                res[t][S] = d


backward('', False)
main_res = {t: dict(res[t]) for t in res}

# reach under the profile, recomputed from NEXT lines
reach = {(1, (0, 0, 0)): 1.0}
for t in range(1, NR):
    for S in states[t]:
        r = reach.get((t, S), 0.0)
        for S2, p in main_res[t][S]['next'].items():
            reach[(t + 1, S2)] = reach.get((t + 1, S2), 0.0) + r * p

# ---------------------------------------------------------------- report
def fmt(x): return "%.12f" % x
mx_v = mx_b = 0.0; worst_v = worst_b = None; nonfinite = []
print("\n== every state: mround value / whole-match best-response value; difference to the solver's STATEX line ==")
print("   (round, scores by seat x10 relative to seat 1; reach under the profile recomputed here; src = where the last-round continuation came from)")
for t in range(1, NR + 1):
    for S in sorted(states[t], key=lambda S: -reach.get((t, S), 0.0)):
        if S not in main_res.get(t, {}):
            continue
        d = main_res[t][S]; sv, sb = statex[(t, S)]
        dv = max(abs(a - b) for a, b in zip(d['VALUE'], sv)); db = max(abs(a - b) for a, b in zip(d['BRVAL'], sb))
        if not (math.isfinite(dv) and math.isfinite(db)): nonfinite.append((t, S))
        if dv > mx_v: mx_v, worst_v = dv, (t, S)
        if db > mx_b: mx_b, worst_b = db, (t, S)
        print("r%d %-12s reach %.6f | v %s | br %s | gain pp %s | local pp %s | max|dv| %.1e max|dbr| %.1e%s"
              % (t, ",".join(str(10 * x) for x in S), reach.get((t, S), 0.0), " ".join(fmt(x) for x in d['VALUE']), " ".join(fmt(x) for x in d['BRVAL']),
                 " ".join("%.5f" % (100 * (b - v)) for b, v in zip(d['BRVAL'], d['VALUE'])),
                 " ".join("%.5f" % (100 * (b - v)) for b, v in zip(d['LOCVAL'], d['VALUE'])), dv, db,
                 "" if d.get('notinv', 0) == 0 else "  NOT-INVARIANT %d" % d['notinv']))
fail = []
if nonfinite:
    fail.append("non-finite value or difference at %d states, first %s" % (len(nonfinite), nonfinite[0]))
if not (mx_v <= TOL and mx_b <= TOL):
    fail.append("difference to the solver %.3e (value) / %.3e (best-response value) exceeds --tol %.1e" % (mx_v, mx_b, TOL))
print("COMPARE: %d states recomputed; max |value - solver| = %.3e (at %s); max |best-response value - solver| = %.3e (at %s)  (solver prints 12 decimals)"
      % (sum(len(main_res[t]) for t in main_res), mx_v, worst_v, mx_b, worst_b))
masses = [d['mass'] for t in main_res for d in main_res[t].values()]
if not all(abs(m - 1) <= 1e-9 for m in masses):
    fail.append("probability mass differs from 1 by up to %.3e" % max(abs(m - 1) for m in masses))
if sum(d.get('notinv', 0) for t in main_res for d in main_res[t].values()):
    fail.append("information sets with two disagreeing stored lines")
print("total probability mass per state: min %.15f max %.15f; information sets with two disagreeing stored lines: %d"
      % (min(masses), max(masses), sum(d.get('notinv', 0) for t in main_res for d in main_res[t].values())))

cov = sum(reach.get((NR, S), 0.0) for S in checked)
tot = sum(reach.get((NR, S), 0.0) for S in last)
print("\nCOVERAGE last round: %d of %d states checked by mround; reach mass covered %.6f of %.6f (%.4f%%); unchecked mass %.3e"
      % (len(checked), len(last), cov, tot, 100 * cov / tot, tot - cov))
r1 = main_res[1][(0, 0, 0)]
print("\nWHOLE MATCH (round 1, all totals level; seat s of round 1 = starting seat s):")
for s in range(3):
    print("start seat %d: win %.12f  whole-match best-response win %.12f  gain %.6e = %.4f pp  (local, round 1 only: %.3e)"
          % (s + 1, r1['VALUE'][s], r1['BRVAL'][s], r1['BRVAL'][s] - r1['VALUE'][s], 100 * (r1['BRVAL'][s] - r1['VALUE'][s]), r1['LOCVAL'][s] - r1['VALUE'][s]))

if len(checked) < len(last):
    backward('.ub', True)
    r1u = res[1][(0, 0, 0)]
    print("\nUPPER BOUND without any solver best-response value (every unchecked last-round state's best-response value set to 1):")
    for s in range(3):
        print("start seat %d: best-response win <= %.12f  gain <= %.6e = %.4f pp" % (s + 1, r1u['BRVAL'][s], r1u['BRVAL'][s] - r1['VALUE'][s], 100 * (r1u['BRVAL'][s] - r1['VALUE'][s])))
print("\nCPU logged for %s (mround runs, user+sys): %.0f s" % (DECK, cpu_used()))
if FULL and len(checked) < len(last):
    fail.append("--full: only %d of %d last-round states checked by mround" % (len(checked), len(last)))
for m in fail: print("FAIL: " + m)
print("VERDICT: %s%s" % ("FAIL" if fail else "PASS", " (%d last-round results adopted by modification time)" % len(adopted) if adopted and not fail else ""))
sys.exit(1 if fail else 0)
