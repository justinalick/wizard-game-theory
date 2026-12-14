from fractions import Fraction as F
from math import comb
print("2a: seat-1 inequality C(54-H,n-1)/C(58,n-1) > 3/7")
for n in (3,4,5,6):
    ok=[H for H in range(0,13) if F(comb(54-H,n-1),comb(58,n-1))>F(3,7)]
    print(n,"max H bidding:",max(ok), "values at boundary:",[ (H,float(F(comb(54-H,n-1),comb(58,n-1)))) for H in (max(ok),max(ok)+1) if H<=12])
# n=4 chart: trump averaged over turn-up rank (12 other ranks of trump suit equally likely as turn-up)
print("n=4 trump, averaged over turn-up rank (turn-up is one of the other 12 trumps, uniform):")
RN=["2","3","4","5","6","7","8","9","10","J","Q","K","A"]
for n in (4,):
    for r in range(13):
        tot=F(0)
        for u in range(13):
            if u==r: continue
            H=(12-r)-(1 if u>r else 0)
            tot+=F(comb(54-H,n-1),comb(58,n-1))
        print(RN[r], "%.6f"%float(tot/12), end="; ")
    print()
# side suit on lead, suited turn-up, seat 1, n players: I lead rank r in a non-trump suit.
# unseen 58: 4 W, 4 J, 12 trumps (turn-up is a trump), 12 others of my suit, 26 of the two other suits.
# seat 1 wins iff none of the other n-1 cards is a Wizard, a trump, or a higher card of my suit.
def side_lead(n,r):
    bad=4+12+(12-r)
    return F(comb(58-bad,n-1),comb(58,n-1))
print("side suit on lead n=4:",[ "%.4f"%float(side_lead(4,r)) for r in range(13)])
print("side suit on lead n=3:",[ "%.4f"%float(side_lead(3,r)) for r in range(13)])
print("side suit on lead n=5 A, n=6 A:", float(side_lead(5,12)), float(side_lead(6,12)))
# seat 2 side suit, suited turn-up, n=4: enumerate ordered (c1,c3,c4) by classes -> do by brute force simple enumeration
import itertools
def brute_seat(n,seat,mycard,U,trump):
    cards=[c for c in range(60) if c not in (mycard,U)]
    win=0;tot=0
    def winner(cs):
        best=-1;bk=-1;led=-1
        for i,x in enumerate(cs):
            if 52<=x<56: return i
            if x>=56: continue
            s,r=divmod(x,13)
            if led<0: led=s
            k=(32 if s==trump else (16 if s==led else 0))+r
            if k>bk: bk=k;best=i
        return 0 if best<0 else best
    for others in itertools.permutations(cards,n-1):
        cs=list(others[:seat])+[mycard]+list(others[seat:])
        tot+=1
        if winner(cs)==seat: win+=1
    return F(win,tot)
# n=4 seat 2 side-suit 2 and A (trump suit 0 turn-up = 7 of suit 0 ; my card suit 1)
for r in (0,12):
    print("n=4 seat2 side", RN[r], float(brute_seat(4,1,13+r,5,0)))
print("n=4 seat1 side A:", float(brute_seat(4,0,13+12,5,0)), " seat1 side 2:", float(brute_seat(4,0,13,5,0)))
q=side_lead(4,12); print("cost of bidding 1 on side Ace n=4: EV0-EV1 =", float((20-30*q)-(40*q-10)))
# 3/7 extension thresholds
print([ "%.4f"%((3+k)/(7+2*k)) for k in range(5)])
# deal counts
from math import factorial
for n in (3,4,5,6):
    R=60//n
    row=[]
    for r in (1,2,3,R):
        rest=60-n*r-1
        d=factorial(60)//(factorial(r)**n * (factorial(rest) if rest>=0 else 1))
        row.append("%.1e"%d)
    print(n,row)
