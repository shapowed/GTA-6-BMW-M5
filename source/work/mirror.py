import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');W,H=800,450
sheet([('front left',draw(F,(-2.2,2.6,.75),(-1.0,.75,.55),fov=16,W=W,H=H)),('outside',draw(F,(-3.6,.75,.6),(-1.0,.75,.55),fov=14,W=W,H=H)),('top',draw(F,(-1.05,.8,3),(-1.0,.75,.55),fov=14,W=W,H=H)),('front right',draw(F,(2.2,2.6,.75),(1.0,.75,.55),fov=16,W=W,H=H))],'work/mirror.png')
for s in F.sec:
    if s.level or s.n<2:continue
    c=s.pos[s.T].mean(1);q=(abs(c[:,0])>.93)&(c[:,1]>.45)&(c[:,1]<1.1)&(c[:,2]>.42)&(c[:,2]<.85)
    if q.sum()>10:t=s.pos[s.T[q]].reshape(-1,3);r=t[t[:,0]<0];print(s.mat,F.tex.get(s.mat),q.sum(),sorted({F.names[j] for j in s.js})[:6] if hasattr(s,'js') else '',r.min(0).round(3) if len(r) else '',r.max(0).round(3) if len(r) else '')
