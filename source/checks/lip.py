import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');w=F.piv[F.names.index('wheel_lf')];print('wheel',w.round(3))
for s in F.sec:
    if s.level or s.n<2 or s.fam!='0x4aa38282' or s.w[24]!=4: continue
    c=s.ch[24][s.T[:,0],-1];P=s.pos[s.T];m=P.mean(1)-w;r=np.hypot(m[:,1],m[:,2]);x=P.mean(1)[:,0]
    f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(f,axis=1)+1e-12;into=-(f[:,1]*m[:,1]+f[:,2]*m[:,2])/(l*r);out=-f[:,0]/l
    k=(c==0)&(x<-.5)&(r<.45)&(r>.3)&(m[:,2]>-.15)
    if not k.any(): continue
    for j in np.unique(s.js[s.T[k,0]]):
        q=k&(s.js[s.T[:,0]]==j);print('mat',s.mat,F.names[j],'tris',q.sum(),'area %.4f'%(l[q].sum()/2))
        for lo in np.arange(-1,-.5,.04):
            z=q&(x>=lo)&(x<lo+.04)
            if z.any():print('   x %.2f n %d r %.3f..%.3f into %.2f..%.2f outward %.2f..%.2f'%(lo,z.sum(),r[z].min(),r[z].max(),into[z].min(),into[z].max(),out[z].min(),out[z].max()))
