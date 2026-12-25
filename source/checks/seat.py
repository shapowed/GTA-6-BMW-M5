import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');D=read(Path('stock','jugular_hi.raw'))
for n in('seat_dside_f','seat_pside_f','seat_dside_r','seat_pside_r','steeringwheel','gas','brake'):print(n,D.piv[D.names.index(n)].round(3))
def tris(X):return np.concatenate([s.pos[s.T] for s in X.sec if s.level==0 and s.n>1])
def rayz(T,x,y,lo,hi):
    a,b,c=T[:,0],T[:,1],T[:,2];d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);d=np.where(abs(d)<1e-12,1e-12,d)
    u=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(y-a[:,1]))/d;v=((b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/d;k=(u>=0)&(v>=0)&(u+v<=1);z=(a[:,2]+u*(b[:,2]-a[:,2])+v*(c[:,2]-a[:,2]))[k];z=z[(z>lo)&(z<hi)];return round(float(z.max()),3) if len(z) else None
TF,TD=tris(F),tris(D)
for nm,x,ys in(('front seat',-.38,(.1,0,-.1,-.2,-.3,-.4,-.5,-.6)),('back seat',-.38,(-.6,-.7,-.8,-.9,-1.,-1.1,-1.2))):
    print(nm,'y',ys);print('  stock cushion/back top below the roof',[rayz(TD,x,y,-.1,.84) for y in ys]);print('  M5                                   ',[rayz(TF,x,y,-.1,.84) for y in ys])
for y in(.3,0,-.3,-.6,-.9,-1.2):
    f=lambda T:rayz(-T[:,:,[0,1,2]]*[-1,-1,1],-.38,y,-1.3,-.80)
    print('roof underside y',y,'stock',f(TD),'M5',f(TF))
