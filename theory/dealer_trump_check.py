# Independent check (prior beliefs only, no inference from bids): dealer holds club of rank rho, a Wizard is turned up.
# Compare naming clubs (own suit) vs naming hearts (another suit). Exact enumeration over ordered deals to seats 1..n-1.
import itertools, sys
from fractions import Fraction as Fr
def winner(cards,trump):
    for i,c in enumerate(cards):
        if c[0]=='W': return i
    nj=[i for i,c in enumerate(cards) if c[0]!='J']
    if not nj: return 0
    led=cards[nj[0]][0]; best=None
    for i in nj:
        s,r=cards[i]; key=(2 if s==trump else 1 if s==led else 0, r)
        if best is None or key>best[0]: best=(key,i)
    return best[1]
V=lambda q: max(20-30*q, 40*q-10)
for n in (3,4):
    print("n =",n)
    for rho in range(2,15):
        deck=[(s,r) for s in 'CHDS' for r in range(2,15)]+[('W',i) for i in range(3)]+[('J',i) for i in range(4)]
        own=('C',rho); deck.remove(own)
        res={}
        for trump in ('C','H'):
            win=tot=0
            for others in itertools.permutations(deck,n-1):
                tot+=1; win+= winner(list(others)+[own],trump)==n-1
            res[trump]=Fr(win,tot)
        qc,qh=res['C'],res['H']
        print(f"  club {rho:2d}: q(own suit trump)={float(qc):.4f} EV={float(V(qc)):6.2f} | q(other suit trump)={float(qh):.4f} EV={float(V(qh)):6.2f} -> name {'OWN' if V(qc)>V(qh) else 'OTHER'}")
