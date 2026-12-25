import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi')
for w in('lf','rf'):
    o=F.piv[F.names.index('wheel_'+w)];sg=-1 if o[0]<0 else 1;P=[]
    for s in F.sec:
        if s.level or s.n<2 or s.fam!='0x4aa38282' or s.w[24]!=4: continue
        k=s.ch[24][s.T[:,0],-1]==0;q=s.pos[s.T[k]]
        a=np.concatenate([q.reshape(-1,3),((q+np.roll(q,1,1))/2).reshape(-1,3),q.mean(1)]);P.append(a)
    P=np.concatenate(P)-o;x=P[:,0]*sg;r=np.hypot(P[:,1],P[:,2]);an=np.degrees(np.arctan2(P[:,2],P[:,1]))%360;print(w,o.round(3))
    for lo in list(range(-40,220,10)):
        k=((an-lo)%360<10)&(r<.44)&(r>.33)&(x>-.1);print('%4d n %3d  r min %.3f  outer edge dx %.3f  dx at lip %.3f'%(lo,k.sum(),r[k].min() if k.any() else 0,x[k].max() if k.any() else 0,x[k&(r<r[k].min()+.012)].max() if k.any() else 0),end=' | ' if (lo//10)%2 else '\n')
