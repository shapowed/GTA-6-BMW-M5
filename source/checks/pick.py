import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');w=F.piv[F.names.index('wheel_lf')]
T=[];K=[]
for s in F.sec:
    if s.level or s.n<2: continue
    c=s.ch[24][s.T[:,0],-1] if s.w[24]==4 else np.zeros(len(s.T),int);T.append(s.pos[s.T]);K+=[(s.mat,s.fam,F.names[j],int(v)) for j,v in zip(s.js[s.T[:,0]],c)]
T=np.concatenate(T)
def pick(cam,at,fov,px,py,W=800,H=467):
    cam=np.array(cam);d=np.array(at)-cam;d=d/np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);f=H/2/np.tan(np.radians(fov/2))
    q=d+r*(px-W/2)/f+u*(H/2-py)/f;e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];p=np.cross(q,e2);det=(e1*p).sum(1);ok=abs(det)>1e-14;det=np.where(ok,det,1);t0=cam-T[:,0];a=(t0*p).sum(1)/det;Q=np.cross(t0,e1);b=(Q@q)/det;t=(e2*Q).sum(1)/det
    N=np.cross(e1,e2);k=np.nonzero(ok&(a>=0)&(b>=0)&(a+b<=1)&(t>0)&(N@q<0))[0];k=k[np.argsort(t[k])][:3];return [(i,cam+q*t[i]) for i in k]
seen=set()
for nm,cam,at,fov,box in(('close',(-2.6,2.9,.45),(-.85,1.35,.15),22,(440,540,180,350)),('inside',(-2.2,.6,.0),(-.85,1.6,.2),28,(1075-800,1130-800,240,430))):
    for py in range(box[2],box[3],8):
        row=[]
        for px in range(box[0],box[1],1):
            h=pick(cam,at,fov,px,py)
            if h and K[h[0][0]][3]==0 and K[h[0][0]][1]=='0x4aa38282':
                i,p=h[0];m=p-w;r=np.hypot(m[1],m[2])
                if r<.425 and i not in seen: seen.add(i);n=np.cross(T[i][1]-T[i][0],T[i][2]-T[i][0]);n/=np.linalg.norm(n);c=T[i].mean(0)-w;print(nm,px,py,K[i],'hit x %.3f r %.3f'%(p[0],r),'centre x %.3f r %.3f ang %d'%(T[i].mean(0)[0],np.hypot(c[1],c[2]),np.degrees(np.arctan2(c[2],c[1]))),'n',n.round(2),'size %.3f'%np.ptp(T[i],0).max())
