# the plate frame straight on, with the game's plate drawn where it will sit (0.291 x 0.146, its middle on the joint)
import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');a=np.radians(14.33);j=F.names.index('plate_r');J=F.piv[j];print('joint',J.round(4));T=[]
for s in F.sec:
    if s.level or s.n<2:continue
    t=s.pos[s.T];c=t.mean(1);q=(abs(c[:,0])<.2)&(c[:,1]<-2.40)&(c[:,2]>.28)&(c[:,2]<.50);col=(26,27,30) if s.k==35 else (150,28,34)
    if q.any():T+=[(x,col) for x in t[q]]
P=np.array([x for x,_ in T]);C=[c for _,c in T];d=P-J;uvw=np.stack([d[...,0],d[...,2]*np.cos(a)+d[...,1]*np.sin(a),-d[...,1]*np.cos(a)+d[...,2]*np.sin(a)],-1)
S=3600;W,H=1300,760;cx,cy=650,380;Z=np.full((H,W),-9.);I=np.zeros((H,W,3),'u1');yy,xx=np.mgrid[:H,:W];pu=(xx-cx)/S;pv=(cy-yy)/S
m=(abs(pu)<.1455)&(abs(pv)<.073);Z[m]=.001;I[m]=(235,238,245);m2=m&(((abs(pv-.0585)<.0115)&(abs(pu-.123)<.015))|((abs(pv+.0475)<.005)&(abs(pu)<.075)));I[m2]=(240,170,30)
for t,c in zip(uvw,C):
    n=np.cross(t[1]-t[0],t[2]-t[0]);
    if n[2]<=0:continue
    x=cx+t[:,0]*S;y=cy-t[:,1]*S;x0,x1,y0,y1=max(int(x.min()),0),min(int(x.max())+2,W),max(int(y.min()),0),min(int(y.max())+2,H)
    if x0>=x1 or y0>=y1:continue
    X,Y=xx[y0:y1,x0:x1],yy[y0:y1,x0:x1];D=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
    if abs(D)<1e-9:continue
    b=((X-x[0])*(y[2]-y[0])-(x[2]-x[0])*(Y-y[0]))/D;g=((x[1]-x[0])*(Y-y[0])-(X-x[0])*(y[1]-y[0]))/D;k=(b>=-1e-6)&(g>=-1e-6)&(b+g<=1+1e-6);w=t[0,2]+b*(t[1,2]-t[0,2])+g*(t[2,2]-t[0,2]);k&=w>Z[y0:y1,x0:x1]
    sh=.6+.4*n[2]/np.linalg.norm(n)+.9*n[1]/np.linalg.norm(n);Z[y0:y1,x0:x1][k]=w[k];I[y0:y1,x0:x1][k]=np.clip(np.array(c)*sh*(1.6 if c[0]<50 else 1),0,255)
Image.fromarray(I).save('work/frame.png')
