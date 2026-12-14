import numpy as np, sys, glob, csv
def games(prefix):
    W=[];B=[];S=[];SB=[]
    for f in sorted(glob.glob(prefix+'_s*_games.csv')):
        rows=list(csv.reader(open(f)))[1:]
        d={}
        for r in rows:
            d.setdefault(int(r[0]),{})[int(r[1])]=[int(x) for x in r[2:6]]
        for deal,t in d.items():
            if 0 not in t or 1 not in t: continue
            def win(sc,i):
                m=max(sc); return (sc[i]==m)/sum(1 for x in sc if x==m)
            W.append(win(t[0],0)); B.append(win(t[1],0)); S.append(t[0][0]); SB.append(t[1][0])
    W=np.array(W);B=np.array(B);S=np.array(S);SB=np.array(SB); n=len(W)
    ci=lambda x:1.96*x.std(ddof=1)/np.sqrt(len(x))
    print(f"{prefix}: games={n}")
    print(f"   win share, match-aware bidder: {W.mean():.4f} +- {ci(W):.4f}   | heuristic in the same seat on the same deals: {B.mean():.4f} +- {ci(B):.4f}")
    print(f"   paired difference in win share: {(W-B).mean():+.4f} +- {ci(W-B):.4f}")
    print(f"   final score: {S.mean():.1f} vs {SB.mean():.1f}; paired difference {(S-SB).mean():+.2f} +- {ci(S-SB):.2f} points per game")
    return n,W.mean(),ci(W),(W-B).mean(),ci(W-B),(S-SB).mean(),ci(S-SB)
def log(prefix):
    a=[]
    for f in sorted(glob.glob(prefix+'_s*.log')):
        a+= [l.strip().split(',') for l in open(f)]
    a=np.array(a,dtype=float)
    rnd,r,seat,gap,h1,b,ph1,pb,evh1,evb=a.T
    dev=b!=h1
    print(f"   decisions logged: {len(a)}; bid differs from the expected-score bid in {dev.mean():.3f}; up {((b>h1)).mean():.3f}, down {((b<h1)).mean():.3f}")
    print(f"   model win probability: expected-score bid {ph1.mean():.4f}, chosen bid {pb.mean():.4f} (gain {pb.mean()-ph1.mean():+.4f}); model round score {evh1.mean():.2f} -> {evb.mean():.2f}")
    print("   by score gap to the best opponent before the round (own - best other):")
    out=[]
    for lo,hi in [(-10**6,-150),(-150,-90),(-90,-50),(-50,-20),(-20,0),(0,20),(20,50),(50,90),(90,150),(150,10**6)]:
        m=(gap>lo)&(gap<=hi)
        if m.sum()<30: continue
        row=(lo,hi,m.mean(),dev[m].mean(),(b[m]-h1[m]).mean(),(b[m]>h1[m]).mean(),(b[m]<h1[m]).mean(),ph1[m].mean(),pb[m].mean(),(evb[m]-evh1[m]).mean())
        out.append(row)
        print(f"     gap ({lo if lo>-10**6 else '-inf'},{hi if hi<10**6 else 'inf'}]: share {row[2]:.3f} | deviates {row[3]:.3f} (up {row[5]:.3f}, down {row[6]:.3f}) mean shift {row[4]:+.2f} | model P(win) {row[7]:.3f} -> {row[8]:.3f} | model score change {row[9]:+.2f}")
    return out
for p in sys.argv[1:]:
    g=games(p); l=log(p)
