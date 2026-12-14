#!/usr/bin/env python3
"""check_poplog.py STORED MINI I0 ROUNDS -- referee spot check of the calibration sample gen2/pop_MCI10.bin.
MINI was written by `wizsimx poplog --n 4 --players MCI:10 --rounds ROUNDS --i0 I0 --seed 51001`.  The stored file is
four chunks of 500 rounds per hand size (x6, x3, x2 for hand sizes 1, 2, 3), concatenated.  Record: r (1 byte),
deck seed (8 bytes), 4 bids, 4*r cards.  Every record of MINI must equal the record of the same (hand size, index)."""
import sys
def parse(path, n=4):
    buf = open(path, 'rb').read(); pos = 0; recs = []
    while pos < len(buf):
        r = buf[pos]; assert 1 <= r <= 15, pos
        L = 9 + n + n * r; recs.append(buf[pos:pos + L]); pos += L
    assert pos == len(buf)
    return recs
stored, mini, i0, rounds = parse(sys.argv[1]), parse(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
mult = lambda r: max(6 // r, 1)
per_chunk = sum(500 * mult(r) for r in range(1, 16))
assert len(stored) == 4 * per_chunk == 46000, len(stored)
off = {}; o = 0
for r in range(1, 16): off[r] = o; o += 500 * mult(r)
k = 0; bad = 0; cards = 0
for r in range(1, 16):
    for i in range(i0 * mult(r), (i0 + rounds) * mult(r)):
        c = (i // mult(r)) // 500
        rec = stored[c * per_chunk + off[r] + i - c * 500 * mult(r)]
        assert rec[0] == r
        bad += rec != mini[k]; cards += 4 * r; k += 1
assert k == len(mini)
print('poplog i0=%d rounds=%d: %d rounds (%d card plays, %d bids) compared with the stored sample, %d differ'
      % (i0, rounds, k, cards, 4 * k, bad))
