import random, itertools, math
from fractions import Fraction as Fr

def score(b,x): return 20+10*b if b==x else -10*abs(b-x)
def EV(p,b): return sum(pk*score(b,k) for k,pk in enumerate(p))

# 1. marginal formula check on random distributions
random.seed(7)
maxerr=0
for _ in range(20000):
    r=random.randint(1,8); w=[random.random()**random.choice([1,3]) for _ in range(r+1)]; s=sum(w); p=[x/s for x in w]
    for b in range(r):
        F=sum(p[:b+1]); d=(30+10*b)*p[b+1]-(20+10*b)*p[b]+10*(1-2*F)
        maxerr=max(maxerr,abs(d-(EV(p,b+1)-EV(p,b))))
print("1. marginal-gain formula max abs error:",maxerr)

# examples used in the text
p=[.10,.42,.40,.08]; print("   example p=",p,[round(EV(p,b),2) for b in range(4)])
for q in (Fr(3,7),):
    print("   round-1 indifference at q=3/7:", 20-30*q, 40*q-10)

# hit-rate exchange rate under miss-by-one approximation: EV = (30+10b)h - 10
print("   exchange rates h_{b+1}/h_b needed:",[ (b, round((3+b)/(4+b),3)) for b in range(0,7)])

# 2. convexity of V(p)=max_b EV(p,b): check Jensen numerically
viol=0
for _ in range(20000):
    r=random.randint(1,6)
    def rp():
        w=[random.random() for _ in range(r+1)]; s=sum(w); return [x/s for x in w]
    a,b_=rp(),rp(); lam=random.random(); m=[lam*x+(1-lam)*y for x,y in zip(a,b_)]
    V=lambda p: max(EV(p,b) for b in range(r+1))
    if V(m)>lam*V(a)+(1-lam)*V(b_)+1e-9: viol+=1
print("2. convexity violations:",viol)

# 3. is the optimal bid always >= floor(median)-? : search for extremes
worst=0; ex=None
for _ in range(200000):
    r=random.randint(2,6); w=[random.random()**random.choice([1,2,4]) for _ in range(r+1)]; s=sum(w); p=[x/s for x in w]
    best=max(range(r+1),key=lambda b:EV(p,b))
    F=0; med=None
    for k in range(r+1):
        F+=p[k]
        if F>=0.5: med=k; break
    mode=max(range(r+1),key=lambda k:p[k])
    if med-best>worst: worst=med-best; ex=(p,best,med,mode)
print("3. largest (median - optimal bid) found:",worst, ex)

# 4. Kingmaker position: no trump, two tricks left, C on lead.
# A: SA, D3 ; B: HA, D4 ; C: S2, H2.  Needs (tricks still required): A 1, B 2, C 0.
S,H,D=0,1,2
hands={'A':[(S,14),(D,3)],'B':[(H,14),(D,4)],'C':[(S,2),(H,2)]}
order=['C','A','B']
need={'A':1,'B':2,'C':0}
def winner(cards):  # list of (player,(suit,rank)); no trump, no specials
    led=cards[0][1][0]; best=None
    for pl,(s,r) in cards:
        if s==led and (best is None or r>best[1]): best=(pl,r)
    return best[0]
def legal(hand,led):
    f=[c for c in hand if led is not None and c[0]==led]
    return f if f else list(hand)
def payoff(tr): # round-score consequence relative to need: hit bonus if exact
    return {p:(0 if tr[p]==need[p] else -10*abs(tr[p]-need[p])) for p in tr}  # relative scale: 0 = hit
def solve(hands,leader,tr,trick):
    # returns list of (payoff dict, line) outcomes that are consistent with each player choosing own-optimal moves;
    # indifferent players: all tied moves are kept (set-valued backward induction)
    if not any(hands.values()) and not trick: return [(payoff(tr),[])]
    idx=order.index(leader); seq=[order[(idx+i)%3] for i in range(3)]
    pl=seq[len(trick)]
    led=trick[0][1][0] if trick else None
    res=[]
    for c in legal(hands[pl],led):
        h2={k:[x for x in v if not (k==pl and x==c)] for k,v in hands.items()}
        t2=trick+[(pl,c)]
        if len(t2)==3:
            w=winner(t2); tr2=dict(tr); tr2[w]+=1
            sub=solve(h2,w,tr2,[])
        else:
            sub=solve(h2,leader,tr,t2)
        for pay,line in sub: res.append((pay,[(pl,c)]+line))
    # keep outcomes following moves that are optimal for pl under pessimistic/optimistic? -> report per first move
    best=max(pay[pl] for pay,_ in res)
    # a move is rational for pl if its worst continuation... continuation sets are already filtered recursively,
    # so each move maps to a set of outcomes; keep moves whose outcome set contains pl's best achievable value
    bymove={}
    for pay,line in res: bymove.setdefault(line[0],[]).append((pay,line))
    keep=[]
    for mv,outs in bymove.items():
        if max(p[pl] for p,_ in outs)==best: keep+=outs
    return keep
names={0:'S',1:'H',2:'D'}
for lead in hands['C']:
    h2={k:[x for x in v if not (k=='C' and x==lead)] for k,v in hands.items()}
    outs=solve(h2,'C',{'A':0,'B':0,'C':0},[('C',lead)])
    print("4. C leads",names[lead[0]]+str(lead[1]),"-> outcomes (0 = hits bid, negative = misses):",sorted({tuple(sorted(p.items())) for p,_ in outs}))

# 5. game size
def deals(n,r):
    rest=60-n*r
    x=math.factorial(60)//(math.factorial(r)**n)
    return x//math.factorial(rest-1) if rest>=1 else x
for n in (3,4,5,6):
    R=60//n
    tot=sum(deals(n,r) for r in range(1,R+1))
    print(f"5. n={n}: deals r=1: {deals(n,1):.3e}, r=2: {deals(n,2):.3e}, r=3: {deals(n,3):.3e}, r=5: {deals(n,5):.3e}, last round r={R}: {deals(n,R):.3e}; first-bidder info sets in last round C(60,{R})={math.comb(60,R):.3e}")
