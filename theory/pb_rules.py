import random, math
from fractions import Fraction as Fr
def score(b,x): return 20+10*b if b==x else -10*abs(b-x)
def pmf(qs):
    p=[1.0]
    for q in qs:
        p=[ (p[k] if k<len(p) else 0)*(1-q) + (p[k-1]*q if k>0 else 0) for k in range(len(p)+1)]
    return p
def EV(p,b): return sum(pk*score(b,k) for k,pk in enumerate(p))
# generalized 3/7 rule: k sure tricks + one card with prob q
print("threshold with k sure tricks:",[(k,str(Fr(3+k,7+2*k)),round((3+k)/(7+2*k),4)) for k in range(0,8)])
random.seed(11)
def trial(r,gen,N=20000):
    agree={'round_half_up':0,'round_half_down':0,'floor':0,'median':0,'mode':0}; loss={k:0.0 for k in agree}; opt_ev=0
    for _ in range(N):
        qs=[gen() for _ in range(r)]; p=pmf(qs); m=sum(qs)
        evs=[EV(p,b) for b in range(r+1)]; b=max(range(r+1),key=lambda x:evs[x]); opt_ev+=evs[b]
        F=0
        for k in range(r+1):
            F+=p[k]
            if F>=0.5: med=k;break
        cand={'round_half_up':math.floor(m+0.5),'round_half_down':math.ceil(m-0.5),'floor':math.floor(m),'median':med,'mode':max(range(r+1),key=lambda k:p[k])}
        for name,c in cand.items():
            agree[name]+=(c==b); loss[name]+=evs[b]-evs[c]
    return opt_ev/N,{k:(agree[k]/N,loss[k]/N) for k in agree}
# card win probabilities: mostly low, some high (bimodal), a crude stand-in for real hands
gen=lambda: random.betavariate(0.45,0.9)
for r in (1,2,3,5,8,12,15):
    ev,res=trial(r,gen)
    print(f"r={r:2d} optimal EV={ev:6.2f} | "+" | ".join(f"{k}: agree {a:.3f} loss {l:.2f}" for k,(a,l) in res.items()))
