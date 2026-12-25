from pathlib import Path
import struct as st, numpy as np, os, collections
from types import SimpleNamespace as B
from collections import Counter
def read(file):
 d=file.read_bytes(); v=None
 if d[:4]==b'RSC8': v=st.unpack_from('<I',d,8)[0]&~15; assert len(d)==16+v+(st.unpack_from("<I",d,12)[0]&~15); d=d[16:]
 h=lambda o:st.unpack_from('<H',d,o)[0]
 i=lambda o:st.unpack_from('<I',d,o)[0]
 q=lambda o:st.unpack_from('<Q',d,o)[0]
 p=lambda o:q(o)-0x50000000
 dr=p(24); sk=p(dr+24); group=p(dr+16); bones=p(sk+40)
 def string(o):return d[o:d.index(b'\0',o)].decode('ascii')
 names=[string(p(bones+k*80+48)) for k in range(h(sk+108))]
 parent=[h(bones+k*80+70) for k in range(len(names))]
 matx=np.frombuffer(d,'<f4',16*len(names),p(sk+48)).reshape(-1,4,4).copy(); matx[:,:,3]=[0,0,0,1]
 piv=np.linalg.inv(matx)[:,3,:3]
 sec=[]
 for level in range(4):
  lv=p(dr+80+8*level)
  if lv<0: continue
  for m in range(h(lv+8)):
   mo=p(p(lv)+8*m)
   for j in range(h(mo+16)):
    ge=p(p(mo+8)+8*j); vb=p(ge+8); de=p(vb+64); mat=h(p(mo+32)+2*j)
    mask=int.from_bytes(d[p(mo+40)+144*j:p(mo+40)+144*(j+1)],'little')
    n=q(de+312)>>10; width=d[de+208:de+260]; fmt=d[de+260:de+312]; off=[i(de+4*k) for k in range(52)]
    if v is None:
     ofs=q(vb+24)-0x60000000
     v=next(u for u in range(65536,min(len(d),2097152),16) if i(u+ofs)==off[0]*128+0x42 and {o for o,w in zip(off,width) if w} <= {x//256*2 for x in st.unpack_from('<20I',d,u+ofs)})
    at=v+q(vb+24)-0x60000000
    head=st.unpack_from('<24I',d,at)
    assert all(t in [2*(r>>8) for r in head] for k,t in enumerate(off) if width[k])
    channels={k:np.frombuffer(d,'u1',w*n,at+off[k]).reshape(n,w) for k,w in enumerate(width) if w}
    bw=width[20]
    J=channels[20].view('u'+str(1 if bw in (1,4) else 4 if bw==16 else 2)) if bw else np.zeros((n,1),int)
    js=J[:,0]; W=channels.get(16,None)
    if W is not None: js=J[np.arange(n),np.argmax(W,axis=1)]
    x,y=channels[0].view('<u4').astype('int64').T; orig=np.frombuffer(d,'<f4',3,at+96); order=[(2,1,0),(2,0,1),(0,1,2)][i(at+108)]; steps=np.frombuffer(d,'<f4',3,at+112); pos=np.empty((n,3))
    pos[:,order]=np.column_stack((x>>8,(y&65535)<<8|x&255,y>>16))*steps+orig
    ib=p(p(ge+64)); base=v+q(ib+24)-0x60000000; ng=h(base); nf=i(base+4); nv=i(base+8)
    g=np.frombuffer(d,'<u2',ng*8,base+12).reshape(ng,8).astype(int)
    tri=np.frombuffer(d,'<u4',nf,base+12+16*ng).astype(int)
    ix=np.frombuffer(d,'<u2',nv,base+12+16*ng+4*nf); start=g[tri>>21,2]
    T=np.stack([ix[start+(tri>>s&127)] for s in (0,7,14)],1).astype(int)
    assert T.max()<n
    sec.append(B(k=len(sec),level=level,m=m,j=j,mat=mat,fam=hex(i(p(p(group+16)+8*mat))),ge=ge,vb=vb,de=de,mask=mask,n=n,w=width,f=fmt,off=off,at=at,head=head,ch=channels,bw=bw,J=J,js=js,W=W,pos=pos,T=T,mo=mo,ng=ng,ibflags=i(base)>>16,ih=d[p(ge+64)+8:p(ge+64)+16],base=base,size=i(ib+8)*4,ngv=nv,group=g,indices=ix,tri=tri))
 return B(d=d,v=v,names=names,parent=parent,piv=piv,sec=sec,dr=dr,sk=sk)

def chain(F,root):
 b=F.names.index(root); out={b}
 for j,p in enumerate(F.parent):
  if p in out: out.add(j)
 return list(out)
