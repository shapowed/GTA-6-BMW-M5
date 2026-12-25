import sys;sys.path.insert(0,'checks');from car import *
from pathlib import Path
for suf in('_hi','_mid',''):
    F=load(suf);D=read(Path('stock','jugular%s.raw'%suf))
    for nm,X in(('M5',F),('stock',D)):
        run=set()
        for c in('lf','rf','lr','rr'):
            i=X.names.index('wheel_'+c)
            while X.parent[i]>0 and X.parent[i]!=65535 and X.parent[X.parent[i]]!=65535:i=X.parent[i]
            run|=set(chain(X,X.names[i]))
        run=np.array(list(run))
        for lv in sorted({s.level for s in X.sec}):
            T=[];J=[];K=[]
            for s in X.sec:
                if s.n<2 or s.level!=lv: continue
                k=~np.isin(s.js,run)[s.T].any(1);T.append(s.pos[s.T][k]);J.append(s.js[s.T[k,0]]);c=s.ch[24][s.T[k,0],-1] if s.w[24]==4 else np.zeros(k.sum());K+=[(s.fam,int(v)) for v in c]
            T=np.concatenate(T);J=np.concatenate(J);out=[]
            for c in('lf','rf','lr','rr'):
                m=T-X.piv[X.names.index('wheel_'+c)];p=np.concatenate([m,(m+np.roll(m,1,1))/2,m.mean(1,keepdims=True)],1);worst=0;hit=set()
                for a in(range(-35,36,5) if c[1]=='f' else[0]):
                    t=np.radians(a);x=p[...,0]*np.cos(t)+p[...,1]*np.sin(t);r=(p*p).sum(2)-x*x;h=((abs(x)<.135)&(r<.353**2)).any(1);worst=max(worst,h.sum());hit|=set(np.nonzero(h)[0])
                kinds=Counter((X.names[J[i]],)+K[i] for i in hit).most_common(3);out.append('%s %d %s'%(c,worst,kinds if nm=='M5' and suf!='' else ''))
            print(nm,suf or 'far',lv,'tris',len(T),*out)
    if suf=='_hi':
        for b in('plate_r','plate_f','mirrorglass_l','wiper_arm_lf','interior','brake','seat_base_lf','mirror'):
            i=D.names.index(b);n=sum((s.js==i).sum() for s in D.sec);print('stock points on',b,n)
