import numpy as np, glob
A=[]
for f in sorted(glob.glob('ALL_s*_rounds.csv')):
    a=np.genfromtxt(f,delimiter=',',skip_header=1,usecols=(0,1,2,5,6,8,9,10),dtype=np.int64)
    a[:,0]+= 100000*len(A); A.append(a)
a=np.vstack(A)
for tb,name in ((0,'all four bid for the win in round 15'),(1,'all four maximize expected score')):
    x=a[a[:,1]==tb]
    deals=np.unique(x[:,0]); idx={d:i for i,d in enumerate(deals)}
    G=len(deals); sc=np.zeros((G,15,4)); bid=np.zeros((G,15,4)); tr=np.zeros((G,15,4))
    gi=np.array([idx[d] for d in x[:,0]])
    sc[gi,x[:,2]-1,x[:,4]]=x[:,7]; bid[gi,x[:,2]-1,x[:,4]]=x[:,5]; tr[gi,x[:,2]-1,x[:,4]]=x[:,6]
    before=sc[:,:14,:].sum(axis=1); final=sc.sum(axis=1)
    d=bid[:,14,:].sum(axis=1)-15
    hit=(bid[:,14,:]==tr[:,14,:])
    srt=np.sort(before,axis=1); lead=srt[:,-1]-srt[:,-2]; leader=before.argmax(axis=1); sole=lead>0
    mx=final.max(axis=1,keepdims=True); win=(final==mx)/(final==mx).sum(axis=1,keepdims=True)
    pw=win[np.arange(G),leader]
    se=lambda v: 1.96*np.std(v,ddof=1)/np.sqrt(len(v))
    print(f"{name}: games={G}")
    print(f"   round 15: mean bid sum - 15 = {d.mean():+.3f} +- {se(d):.3f}; under/even/over = {(d<0).mean():.3f}/{(d==0).mean():.3f}/{(d>0).mean():.3f}")
    print(f"   round 15: hit rate {hit.mean():.3f} +- {se(hit.mean(axis=1)):.3f}; mean score {sc[:,14,:].mean():.2f} +- {se(sc[:,14,:].mean(axis=1)):.2f}; mean bid {bid[:,14,:].mean():.3f}")
    print(f"   leader before round 15 wins: {pw[sole].mean():.3f} +- {se(pw[sole]):.3f}; final score mean {final.mean():.1f}")
    for lo,hi in [(0,30),(30,80),(80,10**6)]:
        m=sole&(lead>lo)&(lead<=hi); print(f"      lead ({lo},{hi if hi<10**6 else 'inf'}]: leader wins {pw[m].mean():.3f} (n={m.sum()})")
    if tb==0: W0=pw.copy(); S0=sole.copy()
    else: print(f"   paired difference (win-seeking minus expected-score) in P(leader wins): {(W0[S0&sole]-pw[S0&sole]).mean():+.4f} +- {se(W0[S0&sole]-pw[S0&sole]):.4f}")
