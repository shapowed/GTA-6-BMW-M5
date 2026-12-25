# how much of every lamp can be seen from behind / in front, and what covers the rest
import sys;sys.path.insert(0,'checks');from car import *
from collections import Counter
def run(F,label,cams):
    T=[];K=[];J=[]
    for k,s in enumerate(F.sec):
        if s.level or s.n<2:continue
        T.append(s.pos[s.T]);K+=[k]*len(s.T);J.append(s.js[s.T[:,0]])
    T=np.concatenate(T);K=np.array(K);J=np.concatenate(J);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);rng=np.random.default_rng(2)
    for i,n in enumerate(F.names):
        if not n.endswith('_glass') and '_glass' not in n or not any(a in n for a in('taillight','brakelight','indicator_lr','indicator_rr')):continue
        for cn,cam in cams.items():
            m=np.nonzero(J==i)[0]
            if not len(m):continue
            m=m[[F.sec[K[a]].fam=='0x389206d1' for a in m]]
            if not len(m):continue
            C=T[m].mean(1);v=cam-C;f=(N[m]*v).sum(1)>0;ar=np.linalg.norm(N[m],axis=1);w=ar*f
            if w.sum()<=0:print(label,n,cn,'faces away');continue
            pick=rng.choice(len(m),60,p=w/w.sum());seen=0;cov=Counter();dist=[]
            near=np.nonzero((abs(T.mean(1)-C.mean(0))<[.45,.5,.35]).all(1)&((N*(cam-T.mean(1))).sum(1)>0))[0];A,B,D=T[near,0],T[near,1]-T[near,0],T[near,2]-T[near,0]
            for a in pick:
                o=C[a];d=cam-o;h=np.cross(d,D);det=(B*h).sum(1);det=np.where(abs(det)<1e-14,1e-14,det);s=o-A;u=(s*h).sum(1)/det;q=np.cross(s,B);vv=(d*q).sum(1)/det;t=(D*q).sum(1)/det
                hit=(u>=0)&(vv>=0)&(u+vv<=1)&(t>3e-4)&(near!=m[a]);hh=near[hit]
                own=[x for x in hh if J[x]!=i]
                if not own:seen+=1
                else:
                    x=max(own,key=lambda x:t[np.nonzero(near==x)[0][0]]);
                    for x in set(own):cov[(int(K[x]),F.sec[K[x]].fam,str(F.tex.get(F.sec[K[x]].mat)) if hasattr(F,'tex') else '')]+=1
                    dist.append(max(t[hit])*np.linalg.norm(d))
            print(label,'%-22s'%n,cn,'seen %3d%%'%(100*seen/60),'covered by',cov.most_common(4),'cover stands %.0f mm in front'%(1000*np.median(dist)) if dist else '')
run(load('_hi'),'M5',{'back':np.array([-1.1,-5.6,.9])} )
B=read(Path('stock','jugular_hi.raw'));run(B,'stock',{'back':np.array([-1.1,-5.6,.9])})
