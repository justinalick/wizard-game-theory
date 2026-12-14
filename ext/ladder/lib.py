#!/usr/bin/env python3
"""lib.py -- helpers shared by the analysis scripts of ext/ladder.
Per-game files (`--gcsv`): one row per game; the focal player is the first player group (physical seat 0).
  focal ppr      = first column whose name starts with 'ppr_'
  focal games won = first column whose name starts with 'win_'   (1, a share of a tie, or 0)
  field ppr      = first column whose name starts with 'base_ppr_seats_of_'
                   (the baseline player in the focal chair on the same deals, with baseline players in the other seats)
  table mean     = column 'ppr_base': mean points per round of the four baseline players on the same deals
All intervals are 1.96 standard errors of the per-game values (the same formula as full/search_pooled/pool.py)."""
import csv, glob, gzip, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))

def load_g(paths):
    """paths: one file or a list of chunk files of the same run.  Returns {deal: dict(f=focal ppr, b=baseline ppr in
    the focal chair, w=games won, h=hit rate)}"""
    if isinstance(paths, str): paths = [paths]
    out = {}
    for path in paths:
        with (gzip.open(path, "rt") if path.endswith(".gz") else open(path)) as f:
            r = csv.reader(f); h = next(r)
            ip = [i for i, c in enumerate(h) if c.startswith("ppr_") and c != "ppr_base"][0]
            ih = [i for i, c in enumerate(h) if c.startswith("hit_") and c != "hit_base"][0]
            iw = [i for i, c in enumerate(h) if c.startswith("win_")][0]
            ibl = [i for i, c in enumerate(h) if c.startswith("base_ppr_seats_of_")]
            ipb = h.index("ppr_base") if "ppr_base" in h else -1      # mean of all four seats of the baseline table
            for x in r:
                if len(x) < len(h): continue
                d = int(x[0]); assert d not in out, "duplicate deal %d in %s" % (d, path)
                out[d] = dict(f=float(x[ip]), b=float(x[ibl[0]]) if ibl else float("nan"), w=float(x[iw]), h=float(x[ih]),
                              pb=float(x[ipb]) if ipb >= 0 else float("nan"))
    return out

def chunks(pattern):
    fs = sorted(glob.glob(pattern))
    assert fs, "no files match " + pattern
    return fs

def ms(v):
    n = len(v); m = sum(v) / n
    s = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1)) if n > 1 else float("nan")
    return n, m, 1.96 * s / math.sqrt(n)

def first(d, n):
    """the games 0..n-1 of a run (they must all be present)"""
    assert all(g in d for g in range(n)), "games missing"
    return {g: d[g] for g in range(n)}

class Out:
    """prints, and collects machine-readable rows for results.csv"""
    def __init__(self): self.rows = []; self.lines = []
    def p(self, s=""): print(s); self.lines.append(s)
    def row(self, section, item, seed, games, value, ci, unit="points per round"):
        self.rows.append((section, item, str(seed), games, value, ci, unit))
    def stat(self, section, item, seed, v, unit="points per round", fmt="%+.2f"):
        n, m, ci = ms(v); self.row(section, item, seed, n, m, ci, unit)
        return n, m, ci
    def save(self, txt, csvf):
        with open(txt, "w") as f: f.write("\n".join(self.lines) + "\n")
        with open(csvf, "w") as f:
            f.write("section,item,seed,games,value,ci95,unit\n")
            for r in self.rows: f.write("%s,%s,%s,%d,%.4f,%.4f,%s\n" % r)
