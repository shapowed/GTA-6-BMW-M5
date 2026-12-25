import sys;sys.path.insert(0,'checks');from car import *
from reader import read
from pathlib import Path
for t in('ours','stock'):
    F=load('_hi') if t=='ours' else read(Path('stock/jugular_hi.raw'))
    print('##',t)
    for n in('mirror_l','indicator_lm_parent','indicator_lm','indicator_lm_glass','mirrorglass_l','door_dside_f'):
        i=F.names.index(n);p=F.parent[i];k=0
        for s in F.sec:
            if s.level==0 and s.n>1:
                J=getattr(s,'ji',None)
        print('%-20s'%n,F.piv[i].round(3),'parent',F.names[p],F.piv[p].round(3))
    if t=='stock':
        for s in F.sec:
            if s.level or s.n<2:continue
            c=s.pos;q=(c[:,0]<-.9)&(c[:,1]>.35)&(c[:,1]<1.1)&(c[:,2]>.4)&(c[:,2]<.85)
            if q.sum()>30:print('  sec',s.mat,q.sum(),[n for n in {F.names[j] for j in s.js} if 'mirror' in n or '_lm' in n or 'door_ds' in n])
