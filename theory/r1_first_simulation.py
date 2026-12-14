import random, collections, sys
W,J='W','J'
def deck():
    d=[(s,r) for s in range(4) for r in range(2,15)]+[(W,0)]*4+[(J,0)]*4
    return d
def winner(cards,trump):
    for i,c in enumerate(cards):
        if c[0]==W: return i
    nj=[i for i,c in enumerate(cards) if c[0]!=J]
    if not nj: return 0
    led=cards[nj[0]][0]
    best=None
    for i in nj:
        s,r=cards[i]
        key=(2 if s==trump else 1 if s==led else 0, r)
        if best is None or key>best[0]: best=(key,i)
    return best[1]
def sim(n,N=400000,seed=1):
    random.seed(seed)
    stats=collections.defaultdict(lambda:[0,0])
    for _ in range(N):
        d=deck(); random.shuffle(d)
        hand=d[:n]; up=d[n]
        if up[0]==J: trump=None
        elif up[0]==W:
            dc=hand[n-1]; trump=dc[0] if dc[0] not in (W,J) else random.randrange(4)
        else: trump=up[0]
        w=winner(hand,trump)
        for seat,c in enumerate(hand):
            if c[0]==W: cat='Wiz'
            elif c[0]==J: cat='Jes'
            elif trump is None: cat=('NT',c[1])
            elif c[0]==trump: cat=('T',c[1])
            else: cat=('O',c[1])
            st=stats[(seat,cat)]; st[0]+=1; st[1]+=(w==seat)
    return stats
for n in (3,4,5,6):
    st=sim(n)
    print(f"\n=== {n} players (seat 1 = left of dealer, leads; seat {n} = dealer) ===")
    tot=[0,0]
    for seat in range(n):
        def q(cat):
            a=st[(seat,cat)]; return a[1]/a[0] if a[0] else float('nan')
        # threshold: lowest rank with q>3/7
        def thr(t):
            for r in range(2,15):
                if q((t,r))>3/7: return r
            return None
        name=lambda r: {11:'J',12:'Q',13:'K',14:'A'}.get(r,str(r)) if r else 'never'
        print(f"seat {seat+1}: trump bid1 from {name(thr('T')):>5} | offsuit bid1 from {name(thr('O')):>5} | no-trump bid1 from {name(thr('NT')):>5} | qA_off={q(('O',14)):.2f} qK_T={q(('T',13)):.2f}")
