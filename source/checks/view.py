import numpy as np,numba as nb,sys
from PIL import Image,ImageDraw
@nb.njit(cache=True)
def fill(z,ids,o,S,W):
    for t in range(o.shape[0]):
        a,b,c=o[t,0],o[t,1],o[t,2];ar=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(ar)<1e-9: continue
        x0=max(0,int(min(a[0],b[0],c[0])));x1=min(W-1,int(max(a[0],b[0],c[0]))+1);y0=max(0,int(min(a[1],b[1],c[1])));y1=min(S-1,int(max(a[1],b[1],c[1]))+1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                X=x+.5;Y=y+.5
                w0=((b[0]-X)*(c[1]-Y)-(c[0]-X)*(b[1]-Y))/ar;w1=((c[0]-X)*(a[1]-Y)-(a[0]-X)*(c[1]-Y))/ar;w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                d=w0*a[2]+w1*b[2]+w2*c[2]
                if d>z[y,x]: z[y,x]=d;ids[y,x]=t
VIEWS={'front':(0,1,0),'rear':(0,-1,0),'left':(-1,0,0),'right':(1,0,0),'top':(0,0,1),'under':(0,0,-1),'fq':(-.7,.8,.35),'rq':(.7,-.8,.35)}
def project(P,d,W,S,box=None,up=(0,0,1)):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.array([0,1.,0]) if abs(d[2])>.95 else np.array(up,float)
    r=np.cross(u,d);r/=np.linalg.norm(r);u=np.cross(d,r);q=np.stack([P@r,P@u,P@d],-1)
    if box is None: lo=q.reshape(-1,3).min(0);hi=q.reshape(-1,3).max(0)
    else: lo,hi=box
    k=min((W-20)/(hi[0]-lo[0]),(S-20)/(hi[1]-lo[1]));o=q.copy();o[...,0]=W/2+(q[...,0]-(lo[0]+hi[0])/2)*k;o[...,1]=S/2-(q[...,1]-(lo[1]+hi[1])/2)*k;o[...,2]=q[...,2]*k
    return o,d
def shade(P,col,d,W,S,cull=False,box=None):
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1,keepdims=True);n=n/np.maximum(l,1e-12);dd=np.array(d,float);dd/=np.linalg.norm(dd)
    if cull: k=n@dd>0;P=P[k];col=col[k];n=n[k]
    o,dd=project(P,d,W,S,box);z=np.full((S,W),-1e9);ids=np.full((S,W),-1,np.int64);fill(z,ids,o,S,W)
    f=.35+.65*np.abs(n@dd);img=np.full((S,W,3),(70,74,82),float);m=ids>=0;img[m]=col[ids[m]]*f[ids[m],None];return Image.fromarray(img.clip(0,255).astype('u1')),ids
