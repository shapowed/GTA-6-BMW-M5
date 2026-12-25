import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');b=F.names.index('bonnet');
def nrm(s):
    a=s.ch[4]
    v=a.copy().view('<u4').ravel();o=np.stack([(v>>k&1023).astype(int) for k in(0,10,20)],1);o=np.where(o>511,o-1024,o)/511.;return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-9)
for s in F.sec:
    if s.level or s.n<2: continue
    m=(s.js==b)&(abs(s.pos[:,0])<.12)&(s.pos[:,1]>1.75)
    if not m.any(): continue
    ta=s.T[m[s.T].all(1)];
    if not len(ta): continue
    P=s.pos[ta];fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ar=np.linalg.norm(fn,axis=1);fn/=np.maximum(ar,1e-12)[:,None];n=nrm(s)[ta] if 4 in s.ch and s.w[4]==4 else None
    d=(n*fn[:,None]).sum(2) if n is not None else np.ones((1,3))
    print('mat',s.mat,s.fam,F.tex.get(s.mat),'code',sorted(set(s.ch[24][ta[:,0],-1].tolist())) if s.w[24]==4 else '','tris',len(ta),'y %.3f..%.3f z %.3f..%.3f'%(P[...,1].min(),P[...,1].max(),P[...,2].min(),P[...,2].max()),'normal off: >25deg %d >60 %d, worst %.0f'%((d<.906).any(1).sum(),(d<.5).any(1).sum(),np.degrees(np.arccos(np.clip(d.min(),-1,1)))))
