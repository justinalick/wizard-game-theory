import sys
NSU=52; NW=4
def suit(c): return c//13 if c<NSU else ('W' if c<NSU+NW else 'J')
def rank(c): return c%13
def winner(cards,trump):
    for i,c in enumerate(cards):
        if suit(c)=='W': return i
    nj=[i for i,c in enumerate(cards) if suit(c)!='J']
    if not nj: return 0
    led=suit(cards[nj[0]])
    best=None
    for i in nj:
        s=suit(cards[i]); key=(2 if s==trump else 1 if s==led else 0, rank(cards[i]))
        if best is None or key>best[0]: best=(key,i)
    return best[1]
bad=0;tot=0
for line in sys.stdin:
    v=list(map(int,line.split())); n,trump=v[0],v[1]; cards=v[2:2+n]; led,w=v[2+n],v[3+n]
    tot+=1
    if winner(cards,trump)!=w: bad+=1; print("MISMATCH",line.strip())
print("tricks checked",tot,"mismatches",bad)
