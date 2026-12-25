# cap picture: the maker's roundel, and his M stripes in the corner a round cap never shows
import os,sys,struct,numpy as np
from pathlib import Path
from PIL import Image
P5=Path('C:/Users/YOURNAME/Desktop/Output/CarMods/M5-F90-Jugular');W=np.load(P5/'work/wheel.npz');V,U,T,l=(W[k] for k in 'VUTl')
os.chdir('C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp');sys.path[:0]=['.','pylib']
from dg import *;from pool import P as POOL
S=512;SS=4;n=S*SS;R0=np.hypot(V[:,1],V[:,2]).max();q=np.unique(T[l==0]);CAP=np.hypot(V[q,1],V[q,2]).max()
A=np.linalg.lstsq(np.c_[V[q,1:],np.ones(len(q))],U[q],rcond=None)[0]           # place on the wheel -> maker's picture
g=(np.arange(n)+.5)/n;u,v=np.meshgrid(g,g);yz=np.stack([-(u-.5)*2*CAP,-(v-.5)*2*CAP,np.ones_like(u)],-1);src=yz@A
def sample(im,uv,wrap):
    a=np.array(im).astype('f4');h,w=a.shape[:2];x=uv[...,0]*w-.5;y=uv[...,1]*h-.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[...,None];fy=(y-y0)[...,None]
    f=(lambda i,m:i%m) if wrap else (lambda i,m:i.clip(0,m-1));G=lambda yy,xx:a[f(yy,h),f(xx,w)]
    return (G(y0,x0)*(1-fx)+G(y0,x0+1)*fx)*(1-fy)+(G(y0+1,x0)*(1-fx)+G(y0+1,x0+1)*fx)*fy
o=np.zeros((n,n,4),'f4');rr=np.hypot(u-.5,v-.5);logo=Image.open(P5/'work/wheel_tex/bmw logo.png').convert('RGBA');# his wheel picture leaves the letters to the shine map; the same roundel with letters is on his logo sheet
im=sample(Image.open(P5/'work/wheel_tex/logo_bmw_m.png').convert('RGBA'),np.stack([.5+(u-.5)*.95,.5+(v-.5)*.95],-1),False);blue=np.clip((im[...,2]-im[...,0])/255,0,1)[...,None];im[...,:3]=im[...,:3]*(1-blue)+np.array([0,102,177])*blue;lt=(rr>.300)&(rr<.478)&(v<.5);im[...,:3]=np.where(lt[...,None],(im[...,:3]*255/205).clip(0,255),im[...,:3]);im[...,3]=255*(rr<.497);d=rr<.505;o[d]=im[d]
q=np.unique(T[l==1]);a,b=U[q].min(0),U[q].max(0);m=Image.open(P5/'work/wheel_tex/logo_bmw_m.png').convert('RGBA');k=(u<.13)&(v<.13);uv=a+(np.stack([u,v],-1)-.008)/.112*(b-a);z=sample(m,uv,True);z[...,3]=255;o[k]=z[k]
o=o.reshape(S,SS,S,SS,4);al=o[...,3:].mean((1,3));rgb=(o[...,:3]*o[...,3:]).sum((1,3))/np.maximum(o[...,3:].sum((1,3)),1);col=np.concatenate([rgb,al],-1).round().clip(0,255).astype('u1')
Image.fromarray(col).save(P5/'rims/cap.png')
O=P5/'rims/tex';O.mkdir(exist_ok=True);key=0x967355e5d465dca1;f=[f for f,(m,a,c) in POOL.items() if m.find(struct.pack('<Q',key))>0];print('pool',f,'opaque',(al>250).mean());(O/('%016x.dgtex'%key)).write_bytes(enc(col,key,'color','data\\ttdb\\vehicles\\'+f[0],1));print([(p.name,p.stat().st_size) for p in O.iterdir()])
bg=Image.new('RGBA',(S,S),(150,150,150,255));bg.alpha_composite(Image.fromarray(col));w=Image.new('RGB',(S*2,S));w.paste(bg.convert('RGB'),(0,0));w.paste(m.convert('RGB').resize((S,S)),(S,0));w.save(P5/'rims/cap_view.png')
