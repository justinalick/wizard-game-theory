"""Random test of the counting primitive (Moebius/SDR method) against direct enumeration."""
import random, sys
from wizcore import *
random.seed(12345)
ntest = 0
for n in (2, 3, 4):
    reps = {2: 300, 3: 200, 4: 25}[n]
    for rep in range(reps):
        trump = random.choice([-1, 0, 1, 2, 3])
        U = random.randrange(60)
        avail = ALL ^ (1 << U)
        T = []
        for j in range(n):
            mode = random.random()
            if mode < 0.3: T.append(avail)
            else:
                dens = random.choice([0.05, 0.2, 0.5, 0.9]) if n < 4 else random.choice([0.05, 0.15, 0.3])
                m = 0
                for c in range(60):
                    if random.random() < dens: m |= 1 << c
                # make sure specials are well represented
                if random.random() < 0.5: m |= random.getrandbits(8) << 52
                T.append(m & avail)
        w = None if random.random() < 0.4 else [random.choice([0, 0, 1, 3, 4, 12]) for _ in range(60)]
        seat = random.randrange(n)
        a = seat_tables(n, trump, T, w, seat)
        b = seat_tables_slow(n, trump, T, w, seat)
        assert a == (b[0], b[1]), (n, trump, U, seat, T, w)
        ntest += 1
print("primitive OK on", ntest, "random instances (n = 2, 3, 4; random sets, trumps, weights)")
# n = 5, 6 with small sets (direct enumeration stays feasible)
ntest = 0
for n in (5, 6):
    for rep in range(40 if n == 5 else 25):
        trump = random.choice([-1, 0, 1, 2, 3])
        U = random.randrange(60)
        avail = ALL ^ (1 << U)
        T = []
        for j in range(n):
            m = 0
            k = random.choice([4, 6, 8]) if n == 5 else random.choice([3, 5, 6])
            # bias towards Jesters / Wizards / one or two suits so that winning deals actually occur
            pool = list(range(52, 60)) * 2 + list(range(0, 13)) + list(range(13, 26)) + random.sample(range(26, 52), 6)
            for c in random.sample(pool, k): m |= 1 << c
            T.append(m & avail)
        w = None if random.random() < 0.4 else [random.choice([0, 1, 3, 4, 12]) for _ in range(60)]
        seat = random.randrange(n)
        a = seat_tables(n, trump, T, w, seat)
        b = seat_tables_slow(n, trump, T, w, seat)
        assert a == (b[0], b[1]), (n, trump, U, seat, T, w)
        ntest += 1 if sum(b[1]) > 0 else 0
print("primitive OK on n = 5, 6 small-set instances; instances with a non-zero win count:", ntest)
