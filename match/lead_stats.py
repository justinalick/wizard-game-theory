import numpy as np, csv, sys
a=np.genfromtxt('h1_rounds.csv',delimiter=',',skip_header=1,usecols=(0,2,6,10),dtype=np.int64)
G=a[:,0].max()+1
sc=np.zeros((G,15,4),dtype=np.int64)
sc[a[:,0],a[:,1]-1,a[:,2]]=a[:,3]
cum=sc.cumsum(axis=1)                 # after round t (index t-1)
final=cum[:,-1,:]
# per-round score mean/sd by hand size
print("r, mean, sd of round score:")
ms=[];
for r in range(15):
    x=sc[:,r,:].ravel(); ms.append((x.mean(),x.std()))
print(" ".join(f"{r+1}:{m:.1f}/{s:.1f}" for r,(m,s) in enumerate(ms)))
print("final mean %.1f sd %.1f"%(final.mean(),final.std()))
# who wins (ties split)
mx=final.max(axis=1,keepdims=True); win=(final==mx)/ (final==mx).sum(axis=1,keepdims=True)
# P(leader after round t wins), leader = unique max
print("\nafter round t: P(sole leader exists), P(leader wins), mean lead over 2nd, P(win) by lead bucket")
buckets=[(0,10),(10,30),(30,50),(50,80),(80,120),(120,200),(200,10**6)]
rows=[]
for t in (3,5,8,10,11,12,13,14):
    c=cum[:,t-1,:]; srt=np.sort(c,axis=1); lead=srt[:,-1]-srt[:,-2]
    leader=c.argmax(axis=1); sole=lead>0
    pw=win[np.arange(G),leader]
    out=[f"t={t:2d} sole={sole.mean():.3f} P(leader wins)={pw[sole].mean():.3f} meanlead={lead[sole].mean():5.1f}"]
    for lo,hi in buckets:
        m=sole&(lead>lo)&(lead<=hi)
        out.append(f"({lo},{hi if hi<10**6 else 'inf'}]:{pw[m].mean():.2f}/{m.mean():.2f}" if m.sum()>50 else f"({lo},..]:n/a")
        rows.append((t,lo,hi,pw[m].mean() if m.sum()>50 else float('nan'),m.mean(),int(m.sum())))
    print(" ".join(out))
with open('lead_safety.csv','w') as f:
    f.write("after_round,lead_gt,lead_le,p_leader_wins,share_of_games,n\n")
    for r in rows: f.write(",".join(str(x) for x in r)+"\n")
# trailing players: P(win) by deficit to leader after round 12 and 14
for t in (12,14):
    c=cum[:,t-1,:]; lead=c.max(axis=1,keepdims=True)-c
    print(f"\nafter round {t}: P(win) by deficit to the leader (all non-leaders):")
    for lo,hi in [(0,20),(20,40),(40,60),(60,90),(90,130),(130,200),(200,10**6)]:
        m=(lead>lo)&(lead<=hi)
        print(f"   deficit ({lo},{hi if hi<10**6 else 'inf'}]: P(win)={win[m].mean():.3f}  share of player-games={m.mean():.3f}")
# rank position after round 12 -> P(win)
for t in (10,12,14):
    c=cum[:,t-1,:]; rk=(-c).argsort(axis=1).argsort(axis=1)
    print(f"after round {t}: P(win) by rank 1..4:", " ".join(f"{win[rk==k].mean():.3f}" for k in range(4)))
# last round: distribution of round-15 score, P(hit) by bid
x=sc[:,14,:].ravel(); print("\nround 15 score: mean %.1f sd %.1f; share negative %.3f"%(x.mean(),x.std(),(x<0).mean()))
np.save('per_round_ms.npy',np.array(ms))
