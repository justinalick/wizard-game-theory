#!/usr/bin/env python3
"""x9_r3batch.py -- X9: run mround on M9 last-round states in decreasing order of reach (as printed in the STATE
table of ext/matchgame/runs/m9_main.txt; used for ORDER only), as soon as each state's dump file is complete,
until a CPU budget is spent. Results go to WORK/r3_<a>_<b>_<c>.out (the names x9_match.py reads).

  python3 -I x9_r3batch.py STATE_SOURCE DUMPDIR WORK BUDGET_CPU_SECONDS JOBS [TOPK]
Only the TOPK states of highest reach are taken (default: all).
"""
import os, sys, subprocess, time, threading, hashlib, traceback
src, DUMPS, WORK, BUDGET, JOBS = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
BIN = os.environ.get('BIN', '/home/jhasole/wizard-scratch/exact/bin')
CPULOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cpu.log')
os.makedirs(WORK, exist_ok=True)
rows = []
for line in open(src):
    f = line.split()
    if len(f) > 6 and f[0] == 'STATE' and f[1] == '3':
        rows.append((float(f[5]), tuple(int(x) // 10 for x in f[2:5])))
rows.sort(key=lambda r: -r[0])
order = [S for _, S in rows][:int(sys.argv[6]) if len(sys.argv) > 6 else None]
lock = threading.Lock()
spent = [0.0]
taken = set()
failed = []


def out(S): return os.path.join(WORK, "r3_%d_%d_%d.out" % S)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''): h.update(blk)
    return h.hexdigest()


def input_key(p):
    # the same record x9_match.py writes and checks: engine binary, the state's dump, no continuation
    return "engine %s\ndump %s\ncont -\n" % (sha_file(os.path.join(BIN, 'mround_m9')), sha_file(p))


def complete(S):
    p = os.path.join(DUMPS, "R3_S%d,%d,%d.gz" % S)
    return os.path.exists(p) and subprocess.run(['gzip', '-t', p], stderr=subprocess.DEVNULL).returncode == 0


def worker():
    try:
        work()
    except Exception:
        traceback.print_exc()
        with lock: failed.append('exception')


def work():
    while True:
        with lock:
            if spent[0] >= BUDGET: return
            nxt = None; pending = False
            for S in order:
                if S in taken or (os.path.exists(out(S)) and 'BRVAL' in open(out(S)).read()): continue
                pending = True
                if complete(S): nxt = S; break
            if nxt is None and not pending: return
            if nxt is not None: taken.add(nxt)
        if nxt is None:
            time.sleep(20); continue
        S = nxt
        p = os.path.join(DUMPS, "R3_S%d,%d,%d.gz" % S)
        cmd = "zcat '%s' | nice -n 10 %s/mround_m9 /dev/stdin 3 %d %d %d" % (p, BIN, S[0], S[1], S[2])
        t0 = time.time()
        r = subprocess.run(['/usr/bin/time', '-f', '%U %S %M', 'bash', '-c', cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if r.returncode != 0:
            print("FAILED %s: %s" % (S, r.stderr[-500:]), flush=True)
            with lock: failed.append(S)
            continue
        u, s_, m = r.stderr.strip().split('\n')[-1].split()
        key = input_key(p)
        with open(out(S) + '.tmp', 'w') as f: f.write(r.stdout)
        os.replace(out(S) + '.tmp', out(S))
        with open(out(S) + '.key.tmp', 'w') as f: f.write(key)
        os.replace(out(S) + '.key.tmp', out(S) + '.key')
        with lock:
            spent[0] += float(u) + float(s_)
            with open(CPULOG, 'a') as f:
                f.write("x9 m9 r3 %s - %s %s maxrss_kb=%s wall=%.1f\n" % (",".join(map(str, S)), u, s_, m, time.time() - t0))
            print("done r3 %s cpu %.1f s (total %.0f s)" % (S, float(u) + float(s_), spent[0]), flush=True)


ts = [threading.Thread(target=worker) for _ in range(JOBS)]
for t in ts: t.start()
for t in ts: t.join()
print("batch finished: %.0f CPU-s spent, %d failed" % (spent[0], len(failed)))
sys.exit(1 if failed else 0)
