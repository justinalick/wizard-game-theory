"""Partial n=5 check: selected real configurations enumerated by brute.c (600 million ordered deals each)."""
import sys, glob
from validate_brute import *
p, _, conv, _ = fixed_point(5); assert conv
for fn in sorted(glob.glob('brute_n5_U*.txt')):
    if not open(fn).read(1): print(fn, 'not finished yet'); continue
    print(fn, end=': ')
    compare(5, fn, p)
