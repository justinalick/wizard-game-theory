#!/usr/bin/env python3
"""cpu.py LABEL -- command ...
Runs one CPU-bound command at a time (file lock), under `nice -n 10`, and appends the CPU seconds
(user + system of the child) to cpu_ledger.csv in the ext/ladder directory.  Exit code = the command's."""
import fcntl, os, resource, subprocess, sys, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def main():
    if len(sys.argv) < 4 or sys.argv[2] != "--":
        print(__doc__); return 2
    label, cmd = sys.argv[1], sys.argv[3:]
    lock = open(os.path.join(HERE, ".cpu.lock"), "w")
    fcntl.flock(lock, fcntl.LOCK_EX)                     # one CPU-bound process at a time
    t0 = time.time(); r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    rc = subprocess.call(["nice", "-n", "10"] + cmd)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN); t1 = time.time()
    cpu = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
    led = os.path.join(HERE, "cpu_ledger.csv")
    new = not os.path.exists(led)
    with open(led, "a") as f:
        if new: f.write("utc_start,label,wall_s,cpu_s,exit_code,command\n")
        f.write("%s,%s,%.1f,%.1f,%d,\"%s\"\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)), label, t1 - t0, cpu, rc,
                                                 " ".join(cmd).replace('"', "'")))
    fcntl.flock(lock, fcntl.LOCK_UN)
    return rc
if __name__ == "__main__":
    sys.exit(main())
