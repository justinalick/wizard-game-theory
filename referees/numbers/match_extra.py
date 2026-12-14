import numpy as np, csv, glob
import os
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','match','')  # was the original absolute location
def load(prefix,seed):
    d={}
    for r in list(csv.reader(open(f'{M}{prefix}_s{seed}_games.csv')))[1:]:
        d.setdefault(int(r[0]),{})[int(r[1])]=[int(x) for x in r[2:6]]
    return d
def win(sc,i):
    m=max(sc); return (sc[i]==m)/sum(1 for x in sc if x==m)
D=[];same=0;tot=0
for seed in (101,202):
    a=load('L1',seed); b=load('L3',seed)
    for g in b:
        if g in a and 0 in a[g] and 0 in b[g]:
            tot+=1
            if a[g][1]==b[g][1]: same+=1   # baseline tables identical => same deals
            D.append(win(b[g][0],0)-win(a[g][0],0))
D=np.array(D)
print("L3 vs L1 common games:",tot,"baseline tables identical in",same)
print("win share L3 - L1 on common deals: %+.4f +- %.4f"%(D.mean(),1.96*D.std(ddof=1)/np.sqrt(len(D))))
# lead stats: deficit > 90 after round 14
a=np.genfromtxt(M+'h1_rounds.csv',delimiter=',',skip_header=1,usecols=(0,2,6,10),dtype=np.int64)
G=a[:,0].max()+1; print("games in h1_rounds:",G)
sc=np.zeros((G,15,4),dtype=np.int64); sc[a[:,0],a[:,1]-1,a[:,2]]=a[:,3]
cum=sc.cumsum(axis=1); final=cum[:,-1,:]
mx=final.max(axis=1,keepdims=True); w=(final==mx)/(final==mx).sum(axis=1,keepdims=True)
c=cum[:,13,:]; deficit=c.max(axis=1,keepdims=True)-c
for thr,name in ((90,'>90'),(89,'>=90')):
    m=deficit>thr
    print(f"deficit {name} before round 15: share of players {m.mean():.4f}; P(win) {w[m].mean():.5f} = {w[m].sum():.2f} wins of {m.sum()} player-games")
m=deficit>=150; print("deficit >=150: share %.4f ; >150: %.4f"%(m.mean(),(deficit>150).mean()))
# gap to best opponent (own - best other) <= -150 as in L1 table
print("sd of round score r=1: %.3f  r=15: %.3f ; final mean %.2f sd %.2f"%(sc[:,0,:].std(),sc[:,14,:].std(),final.mean(),final.std()))
srt=np.sort(final,axis=1); marg=srt[:,-1]-srt[:,-2]
print("share of games decided by <=20 points: %.4f ; <20: %.4f; mean margin %.1f"%((marg<=20).mean(),(marg<20).mean(),marg.mean()))
# position (seat) ppr and bid-surplus stats from this 20k sample for a cross-check
b=np.genfromtxt(M+'h1_rounds.csv',delimiter=',',skip_header=1,usecols=(0,2,5,8,9,10),dtype=np.int64)
for s in range(1,5): print("seat",s,"ppr %.2f"%b[b[:,2]==s][:,5].mean(), end='; ')
print()
key=b[:,0]*100+b[:,1]
order=np.argsort(key,kind='stable'); bb=b[order].reshape(-1,4,6)
D_=bb[:,:,3].sum(axis=1)-bb[:,0,1]; hit=(bb[:,:,3]==bb[:,:,4]); msc=bb[:,:,5].mean(axis=1)
for nm,m in (('under',D_<0),('even',D_==0),('over',D_>0)):
    print(nm,"share %.3f hit %.3f mean score %.1f allhit %.3f"%(m.mean(),hit[m].mean(),msc[m].mean(),hit[m].all(axis=1).mean()))
print("all four hit overall %.3f"%hit.all(axis=1).mean())
