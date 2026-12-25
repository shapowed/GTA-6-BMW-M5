import sys;sys.path.insert(0,'checks')
from gtawheel import *
p=next(Path('source/unpacked').rglob('2019M5_hi.yft'));r=R7(p);dr=r.P(0x30);M=mats(r,dr);ch=r.P(r.P(r.P(0xf0)+0x10)+0xd0);d=r.P(r.P(ch+8*16)+0xa0)
V=[];N=[];U=[];T=[];L=[];n=0
for m,P,Nn,UV,Tr in geoms(r,d,0):
    t=M[m][1][0];k={'bmw logo':0,'logo_bmw_m':1,'black':2,'grey':3}.get(t)
    if k is None:print('left out (the game has its own):',t);continue
    V.append(P);N.append(Nn);U.append(UV);T.append(Tr+n);L.append(np.full(len(Tr),k));n+=len(P)
np.savez('work/wheel.npz',V=np.concatenate(V).astype(float),N=np.concatenate(N).astype(float),U=np.concatenate(U).astype(float),T=np.concatenate(T),l=np.concatenate(L));print('points',n,'triangles',sum(map(len,T)))
