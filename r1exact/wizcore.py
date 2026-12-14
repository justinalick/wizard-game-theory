"""wizcore.py -- thin ctypes wrapper around wizcount.c plus card helpers (round 1 of Wizard)."""
import ctypes, os
_here = os.path.dirname(os.path.abspath(__file__))
_lib = ctypes.CDLL(os.path.join(_here, "libwizcount.so"))
_U64x6 = ctypes.c_uint64 * 6
_I64x60 = ctypes.c_int64 * 60
_lib.seat_tables.argtypes = [ctypes.c_int, ctypes.c_int, _U64x6, ctypes.c_void_p, ctypes.c_int, _I64x60, _I64x60]
_lib.seat_tables.restype = None

ALL = (1 << 60) - 1
WIZ = 0xF << 52
JES = 0xF << 56
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

def is_wiz(c): return 52 <= c < 56
def is_jes(c): return c >= 56
def suit(c): return c // 13
def rank(c): return c % 13

def seat_tables(n, trump, T, w, seat):
    """cnt[c], win[c] for every own card c of `seat` (see wizcount.c)."""
    Tc = _U64x6(*([int(t) for t in T] + [0] * (6 - n)))
    cnt = _I64x60(); win = _I64x60()
    if w is None:
        _lib.seat_tables(n, trump, Tc, None, seat, cnt, win)
    else:
        assert max(w) < 10**6 and min(w) >= 0          # keeps every intermediate product far below 2^63
        wc = _I64x60(*w)
        _lib.seat_tables(n, trump, Tc, ctypes.cast(wc, ctypes.c_void_p), seat, cnt, win)
    return list(cnt), list(win)

# ---------------------------------------------------------------- independent pure-Python trick rule
def winner(cards, trump):
    """index of the trick winner; cards in play order (independent re-implementation of the rule)."""
    for i, c in enumerate(cards):
        if is_wiz(c): return i
    nj = [i for i, c in enumerate(cards) if not is_jes(c)]
    if not nj: return 0
    led = suit(cards[nj[0]])
    best = None
    for i in nj:
        key = (2 if suit(cards[i]) == trump else 1 if suit(cards[i]) == led else 0, rank(cards[i]))
        if best is None or key > best[0]: best = (key, i)
    return best[1]

def seat_tables_slow(n, trump, T, w, seat):
    """same contract as seat_tables, by direct enumeration (testing only)."""
    import itertools
    cnt = [0] * 60; win = [0] * 60
    others = [j for j in range(n) if j != seat]
    for c in range(60):
        if not (T[seat] >> c) & 1: continue
        lists = [[d for d in range(60) if (T[j] >> d) & 1 and d != c] for j in others]
        for tup in itertools.product(*lists):
            if len(set(tup)) < len(tup): continue
            cards = [None] * n; cards[seat] = c
            for j, d in zip(others, tup): cards[j] = d
            wt = 1 if (w is None or seat == n - 1) else w[cards[n - 1]]
            if wt == 0: continue
            cnt[c] += wt
            if winner(cards, trump) == seat: win[c] += wt
    return cnt, win
