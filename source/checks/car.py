# Draws the finished game files with back faces hidden, as the game does. The colours are only a guide; the wheels are the game's own.
import sys,os;sys.path.insert(0,'checks')
from pathlib import Path
from reader import *
from view import fill
from PIL import Image,ImageDraw
OPEN={'door_dside_f':('z',-62),'door_pside_f':('z',62),'door_dside_r':('z',-62),'door_pside_r':('z',62),'bonnet':('x',50),'boot':('x',-62)}
def load(suf,folder='out'):
    F=read(Path(folder,'jugular%s.raw'%suf)); tex={}
    for l in open('out/build.log',encoding='utf8',errors='replace'):
        w=l.rstrip('\n').split('|')
        if w[0]=='MAP' and w[1]==(suf or ''):
            if w[3]=='c8e8c282': tex[int(w[2])]=w[4]
    F.tex=tex;return F
def pose(F,s,act):
    P=s.pos.copy()
    for b,(ax,deg) in act.items():
        if b not in F.names: continue
        if not hasattr(F,'ch'):F.ch={}
        if b not in F.ch:F.ch[b]=np.array(chain(F,b))
        m=np.isin(s.js,F.ch[b])
        if not m.any(): continue
        t=np.radians(deg);c,q=np.cos(t),np.sin(t);R=np.array([[c,-q,0],[q,c,0],[0,0,1]]) if ax=='z' else np.array([[1,0,0],[0,c,-q],[0,q,c]])
        P[m]=(P[m]-F.piv[F.names.index(b)])@R.T+F.piv[F.names.index(b)]
    return P
CODE={0:(150,28,34),9:(26,27,30),0x0a:(190,192,196),0x2c:(42,42,46),0x2d:(34,35,38),0x2e:(52,46,44),0x12:(150,150,155)}
IMG={}
def image(n):
    if n not in IMG:
        f='work/near_tex/%s.png'%n; IMG[n]=np.asarray(Image.open(f).convert('RGBA')) if os.path.exists(f) else None
    return IMG[n]
def draw(F,cam,at,fov=30,W=1000,H=584,act={},level=0,cull=True,glass=True,only=None,bg=(118,128,140),hide=()):
    Ts=[];Us=[];Cs=[];Ms=[];names=[]
    for s in F.sec:
        if s.level!=level or s.n<2: continue
        P=pose(F,s,act)[s.T];n=len(P);code=s.ch[24][s.T[:,0],-1] if 24 in s.ch and s.w[24]==4 else np.zeros(n,int)
        c=np.tile([70,72,78],(n,1)).astype(float);kind=0;t=-1
        if s.fam in('0x4aa38282','0x476ac73a'):
            for k,v in CODE.items(): c[code==k]=v
        elif s.fam=='0xfa9cc069': kind=1;c[:]=(70,110,120)
        elif s.fam=='0x389206d1' and np.ptp(s.pos[:,0])>1.2: kind=1;c[:]=(200,210,220)
        elif s.fam=='0x389206d1': c[:]=(235,240,250);c[P[:,:,1].mean(1)<0]=(230,30,25)
        elif s.mat in F.tex:
            nm=F.tex[s.mat]
            if nm.startswith('flat_'): c[:]=[int(x) for x in nm.split('_')[1:4]]
            else:
                t=len(names);names.append(nm)
                if s.fam=='0x412da645': kind=2
        u=s.ch.get(28);
        if u is None: uv=np.zeros((s.n,2))
        elif u.shape[1]==8: uv=u.copy().view('<f4').astype(float)
        else: uv=u.copy().view('<i2')/8192.
        if kind and not glass: continue
        Ts.append(P);Us.append(uv[s.T]);Cs.append(c);Ms.append(np.stack([np.full(n,kind),np.full(n,t),np.full(n,s.k)],1))
    T=np.concatenate(Ts);U=np.concatenate(Us);C=np.concatenate(Cs);M=np.concatenate(Ms)
    cam=np.array(cam,float);at=np.array(at,float);d=at-cam;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    k=((T-cam)@d>.05).all(1)
    if cull: k&=((T[:,0]-cam)*N).sum(1)<0
    T,U,C,M,N=T[k],U[k],C[k],M[k],N[k];q=T-cam;z=q@d;f=H/2/np.tan(np.radians(fov/2))
    o=np.stack([W/2+f*(q@r)/z,H/2-f*(q@u)/z,1/z],-1);img=np.empty((H,W,3));img[:]=bg
    L=np.array([.35,.5,.8]);L/=np.linalg.norm(L);S=.42+.38*np.clip(N@L,0,1)+.28*np.abs((N*((cam-T[:,0])/np.linalg.norm(cam-T[:,0],axis=1,keepdims=True))).sum(1))
    for kind in (0,2,1):
        w=np.nonzero(M[:,0]==kind)[0];zb=np.full((H,W),-1e9) if kind==0 else zb;ids=np.full((H,W),-1,np.int64);o2=o[w].copy();o2[:,:,2]*=(1.0004 if kind==2 else 1);fill(zb if kind!=2 else zb.copy(),ids,o2,H,W);yy,xx=np.nonzero(ids>=0);t=w[ids[yy,xx]];col=C[t].copy()
        if kind!=1:
            A=np.ones(len(t));a,b,c=o[t,0],o[t,1],o[t,2];X,Y=xx+.5,yy+.5;ar=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
            w0=((b[:,0]-X)*(c[:,1]-Y)-(c[:,0]-X)*(b[:,1]-Y))/ar;w1=((c[:,0]-X)*(a[:,1]-Y)-(a[:,0]-X)*(c[:,1]-Y))/ar;w2=1-w0-w1
            w0,w1,w2=w0*a[:,2],w1*b[:,2],w2*c[:,2];ws=w0+w1+w2;uv=(w0[:,None]*U[t,0]+w1[:,None]*U[t,1]+w2[:,None]*U[t,2])/ws[:,None]
            for i,nm in enumerate(names):
                m=M[t,1]==i
                if not m.any(): continue
                im=image(nm)
                if im is None: continue
                h,wd=im.shape[:2];px=im[(np.floor(uv[m,1]%1*h).astype(int))%h,(np.floor(uv[m,0]%1*wd).astype(int))%wd];col[m]=px[:,:3]
                if kind==2:A[m]=px[:,3]/255.
            img[yy,xx]=img[yy,xx]*(1-A[:,None])+A[:,None]*np.clip(col*S[t][:,None],0,255)
        else: img[yy,xx]=img[yy,xx]*.62+col*S[t][:,None]*.38
    return Image.fromarray(img.astype('u1'))
def sheet(items,fn,cols=2,w=800,h=467):
    o=Image.new('RGB',(cols*w,-(-len(items)//cols)*h))
    for i,(t,im) in enumerate(items): o.paste(im.resize((w,h),Image.LANCZOS),((i%cols)*w,i//cols*h));ImageDraw.Draw(o).text((i%cols*w+8,i//cols*h+6),t,fill='white')
    o.save(fn)
