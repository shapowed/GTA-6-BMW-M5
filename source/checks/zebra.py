import sys;sys.path.insert(0,'checks');from car import *
def oct(s):
    v=s.ch[4].copy().view('<u4').ravel();q=lambda k:k/1023.*2-1
    x,y=q((v&1023).astype(int)),q((v>>10&1023).astype(int));z=1-abs(x)-abs(y);X=np.where(z<0,(1-abs(y))*np.where(x<0,-1,1),x);Y=np.where(z<0,(1-abs(x))*np.where(y<0,-1,1),y);o=np.stack([X,Y,z],1);return o/np.linalg.norm(o,axis=1,keepdims=True)
def zebra(F,cam,at,fov,W=800,H=467,level=0):
    T=[];N=[];C=[]
    for s in F.sec:
        if s.level!=level or s.n<2 or s.fam in('0xfa9cc069',): continue
        T.append(s.pos[s.T]);N.append(oct(s)[s.T] if 4 in s.ch and s.w[4]==4 else np.zeros((len(s.T),3,3)));c=s.ch[24][s.T[:,0],-1] if s.w[24]==4 else np.full(len(s.T),9);C.append((c==0)&(s.fam in('0x4aa38282','0x476ac73a')))
    T,N,C=map(np.concatenate,(T,N,C));cam=np.array(cam,float);d=np.array(at,float)-cam;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d)
    k=((T-cam)@d>.05).all(1)&(((T[:,0]-cam)*np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])).sum(1)<0);T,N,C=T[k],N[k],C[k];q=T-cam;z=q@d;f=H/2/np.tan(np.radians(fov/2));o=np.stack([W/2+f*(q@r)/z,H/2-f*(q@u)/z,1/z],-1)
    ids=np.full((H,W),-1,np.int64);fill(np.full((H,W),-1e9),ids,o,H,W);img=np.full((H,W,3),110.);yy,xx=np.nonzero(ids>=0);t=ids[yy,xx];a,b,c=o[t,0],o[t,1],o[t,2];X,Y=xx+.5,yy+.5
    ar=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);w0=((b[:,0]-X)*(c[:,1]-Y)-(c[:,0]-X)*(b[:,1]-Y))/ar;w1=((c[:,0]-X)*(a[:,1]-Y)-(a[:,0]-X)*(c[:,1]-Y))/ar;w2=1-w0-w1
    n=N[t,0]*w0[:,None]+N[t,1]*w1[:,None]+N[t,2]*w2[:,None];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);p=T[t,0]*w0[:,None]+T[t,1]*w1[:,None]+T[t,2]*w2[:,None];v=p-cam;v/=np.linalg.norm(v,axis=1,keepdims=True);R=v-2*(v*n).sum(1)[:,None]*n
    st_=np.sin(np.arctan2(R[:,0],R[:,2]+1.2)*28)*.5+.5;col=np.where(C[t],st_*235+10,70);img[yy,xx]=col[:,None];return Image.fromarray(img.astype('u1'))
if __name__=='__main__':
    old=load('_hi');import shutil
    V1=read(Path('work/hi_v1.zft'));V1.tex=old.tex
    v=[('hood',(-.9,4.0,1.3),(0,1.7,.4),24),('hood badge',(-.25,2.9,.95),(0,2.15,.36),20),('boot lid',(-.5,-3.7,.9),(0,-2.3,.5),24)]
    L=[]
    for n,c,a,f in v:L+=[('BEFORE '+n,zebra(V1,c,a,f)),('AFTER '+n,zebra(old,c,a,f))]
    sheet(L,'work/zebra.png')
