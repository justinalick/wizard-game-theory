# Referee: exhaustive search of the Section 4.5 position (own code). No trump, 2 tricks left, C leads.
# cards: (suit, rank); A: SA, D3 needs 1; B: HA, D4 needs 2; C: S2, H2 needs 0.
import itertools
hands={'A':[('S',14),('D',3)],'B':[('H',14),('D',4)],'C':[('S',2),('H',2)]}
need={'A':1,'B':2,'C':0}
def legal(hand,led):
    if led is None: return list(hand)
    f=[c for c in hand if c[0]==led]
    return f if f else list(hand)
def winner(trick):  # list of (player, card), no trump
    led=trick[0][1][0]
    best=max((c for p,c in trick if c[0]==led), key=lambda c:c[1])
    return [p for p,c in trick if c==best][0]
def outcomes(hands,leader,order,taken,trick=None):
    """return set of all terminal trick-count vectors reachable (all lines), plus per-line record"""
    res=[]
    def rec(hands,leader,taken,trick,line):
        if all(len(h)==0 for h in hands.values()) and not trick:
            res.append((tuple(line),dict(taken))); return
        idx=order.index(leader)
        seq=order[idx:]+order[:idx]
        p=seq[len(trick)]
        led=trick[0][1][0] if trick else None
        for c in legal(hands[p],led):
            h2={k:[x for x in v if not (k==p and x==c)] for k,v in hands.items()}
            t2=trick+[(p,c)]
            if len(t2)==3:
                w=winner(t2); tk=dict(taken); tk[w]+=1
                rec(h2,w,tk,[],line+[(p,c)])
            else: rec(h2,leader,taken,t2,line+[(p,c)])
    rec(hands,leader,taken,[],[])
    return res
def miss(p,tk): return abs(tk[p]-need[p])
# max^n: each player minimises own miss (score is decreasing in miss; making the bid is best)
def solve(hands,leader,order,taken,trick,forced_first=None):
    if all(len(h)==0 for h in hands.values()) and not trick:
        return [dict(taken)]   # list of equilibrium outcomes (set-valued under ties)
    idx=order.index(leader); seq=order[idx:]+order[:idx]; p=seq[len(trick)]
    led=trick[0][1][0] if trick else None
    opts={}
    for c in legal(hands[p],led):
        if forced_first is not None and not trick and p=='C' and len(hands['C'])==2 and c!=forced_first: continue
        h2={k:[x for x in v if not (k==p and x==c)] for k,v in hands.items()}
        t2=trick+[(p,c)]
        if len(t2)==3:
            w=winner(t2); tk=dict(taken); tk[w]+=1
            sub=solve(h2,w,order,tk,[])
        else: sub=solve(h2,leader,order,taken,t2)
        opts[c]=sub
    # player's value of an option = worst and best miss across sub-equilibria; keep options whose miss is minimal (using all sub outcomes must agree for p)
    best=min(min(miss(p,o) for o in sub) for sub in opts.values())
    out=[]
    for c,sub in opts.items():
        if min(miss(p,o) for o in sub)==best:
            out+= [o for o in sub if miss(p,o)==best] if False else sub
    return out
for order in (['C','A','B'],['C','B','A']):
    for lead in hands['C']:
        outs=solve(hands,'C',order,{'A':0,'B':0,'C':0},[],forced_first=lead)
        s=set(tuple(sorted((p,miss(p,o)) for p in 'ABC')) for o in outs)
        print('order',order,'C leads',lead,'-> equilibrium outcomes (player, tricks off bid):',s)
