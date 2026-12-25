import sys,struct;sys.path[:0]=['.','pylib']
from zdr import *
from scipy.spatial import cKDTree
import fast_simplification as fs
P5=Path('C:/Users/YOURNAME/Desktop/Output/CarMods/M5-F90-Jugular');OUT=P5/'rims/out';OUT.mkdir(exist_ok=True,parents=True);SLOT='rim_highend_016'
W=np.load(P5/'work/wheel.npz');V,N,U,T,l=(W[k] for k in('V','N','U','T','l'))      # l: 0 roundel, 1 M stripes, 2 black, 3 machined face
R0=np.hypot(V[:,1],V[:,2]).max();K=.4975/R0;SH=-.2485-V[:,0].min()*K
X=V*K;X[:,0]+=SH;hi=X[:,0].max();k=X[:,0]>.05;X[k,0]=.05+(X[k,0]-.05)*(.249-.05)/(hi-.05);Nn=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
r=np.hypot(X[:,1],X[:,2]);f=np.minimum(1,.4995/np.maximum(r,1e-9));X[:,1:]*=f[:,None];X[:,0]=X[:,0].clip(-.2499,.2499)
CAPR=np.hypot(X[T[l==0].ravel(),1],X[T[l==0].ravel(),2]).max();print('scale',K,'shift',SH,'cap radius',CAPR)
# where a point sits on the cap picture: the roundel in the middle, the M stripes in its empty corner (1/8 of the picture)
CU=np.zeros((len(V),2));q=np.unique(T[l==0]);CU[q]=np.stack([.5-X[q,1]/CAPR*.5,.5-X[q,2]/CAPR*.5],1);q=np.unique(T[l==1]);u=U[q];CU[q]=.008+(u-u.min(0))/(u.max(0)-u.min(0))*.112;MUV=(u.min(0),u.max(0))
t=X[T];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ar=np.linalg.norm(fn,axis=1);ok=ar>1e-10;c=t.mean(1);rr=np.hypot(c[:,1],c[:,2])
area=np.where(l==3,240,244);area[l<2]=251
T,area,l,fn=T[ok],area[ok],l[ok],fn[ok]/ar[ok][:,None]
flip=(fn*Nn[T].sum(1)).sum(1)<0;print('triangles',len(T),'turned round',flip.mean(),{int(a):int((area==a).sum()) for a in np.unique(area)})
def soup(T,area,X,Nv,Cu=None):              # corner lists -> unique points (position, normal, area)
    c=T.ravel();P=X[c];M=Nv;A=np.repeat(area,3);Q=np.zeros((len(c),2)) if Cu is None else Cu[c];key=np.c_[np.round(P*1e6),np.round(M*200),A,np.round(Q*8192)].astype('i8');u,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);return P[i],M[i],A[i],inv.reshape(-1,3),Q[i]
def full():
    n=Nn[T].reshape(-1,3).copy();g=np.repeat(fn,3,0);bad=(n*g).sum(1)<.2;n[bad]=g[bad];return soup(T,area,X,n,CU)
def lod(target,whole=(0,1)):
    global T,area,fn,l
    w=np.isin(l,whole);sv=(T,area,fn,l);T,area,fn=T[w],area[w],fn[w];a=full();T,area,fn,l=sv[0][~w],sv[1][~w],sv[2][~w],sv[3][~w];b=lod1(target-int(w.sum()));T,area,fn,l=sv
    k=len(a[0]);return np.r_[a[0],b[0]],np.r_[a[1],b[1]],np.r_[a[2],b[2]],np.r_[a[3],b[3]+k],np.r_[a[4],b[4]]
def lod1(target):
    q=np.round(X*2e5).astype('i8');u,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();P=X[ix].astype('f4');t=inv[T];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    p,t=fs.simplify(P,t.astype('i4'),target_count=max(target,4),agg=7 if target<1500 else 3)[:2];t=np.asarray(t).astype(int);p=np.asarray(p).astype(float)
    p[:,0]=p[:,0].clip(-.2499,.2499);r=np.hypot(p[:,1],p[:,2]);p[:,1:]*=np.minimum(1,.4995/np.maximum(r,1e-9))[:,None]
    c=p[t];g=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]);a=np.linalg.norm(g,axis=1);k=a>1e-9;t,c,g=t[k],c[k],g[k]/a[k][:,None]
    src=X[T].mean(1);_,j=cKDTree(np.c_[src,fn*.03]).query(np.c_[c.mean(1),g*.03]);ar2=area[j]
    # smooth normals inside each area, 40 degree crease
    n=np.zeros((len(t),3,3));from collections import defaultdict
    at=defaultdict(list);[at[v].append(i) for i,x in enumerate(t) for v in x]
    for i,x in enumerate(t):
        for m,v in enumerate(x):
            z=[w for w in at[v] if g[w]@g[i]>.76];q=(g[z]*(np.linalg.norm(np.cross(c[z][:,1]-c[z][:,0],c[z][:,2]-c[z][:,0]),axis=1)[:,None])).sum(0);n[i,m]=q/np.linalg.norm(q)
    return soup(t,ar2,p,n.reshape(-1,3))
def order(T,P):                     # local triangle order so groups stay compact
    adj={};[adj.setdefault(v,[]).append(i) for i,x in enumerate(T) for v in x];done=np.zeros(len(T),bool);out=[];c=P[T].mean(1)
    seed=np.lexsort((np.arctan2(c[:,1],c[:,2]),))
    from collections import deque
    for s in seed:
        if done[s]:continue
        d=deque([s]);done[s]=1
        while d:
            i=d.popleft();out.append(i)
            for v in T[i]:
                for j in adj[v]:
                    if not done[j]:done[j]=1;d.append(j)
    return T[out]
def groups(T,P):
    W=[];R=[];B=[];loc={};base=0
    def close(end):
        st=len(R)-len(loc);x=P[R[st:]];q=np.round((x.min(0)+x.max(0))*4095/512+2047.5).astype(int);c=(q-2047.5)*256/4095;rad=np.sqrt(((x-c)**2).sum(1).max())+.075
        e=int(np.floor(np.log2(rad)));h=(e+14)*1024+int(np.ceil(rad*2.**(10-e)));B.append(((len(loc)-1)|(end-base-1)<<7|h<<16,st|base<<16,int(q[0])|int(q[1])<<12,int(q[2])))
    for i,x in enumerate(T):
        if i-base==128 or len(loc)+sum(v not in loc for v in x)>128:close(i);loc={};base=i
        o=0
        for k,v in enumerate(x):
            if v not in loc:loc[v]=len(loc);R.append(v)
            o|=loc[v]<<7*k
        W.append(o|len(B)<<21)
    close(len(T));assert len(R)<65536
    by=struct.pack('<III',0x80000000|len(B),len(W),len(R))+b''.join(struct.pack('<4I',*b) for b in B)+np.array(W,'<u4').tobytes()+np.array(R,'<u2').tobytes();return by+bytes(-len(by)%16),len(B),len(W),len(R)
def q10(x):return np.clip(np.round(511.5*(x+1)),0,1023).astype('u4')
def attrs(P,M,A,names,Q):
    n=M/np.linalg.norm(M,axis=1,keepdims=True);o=n/np.abs(n).sum(1,keepdims=True);u,v=o[:,0].copy(),o[:,1].copy();z=o[:,2]<0
    u2=(1-abs(v))*np.where(u>=0,1,-1);v2=(1-abs(u))*np.where(v>=0,1,-1);u[z],v[z]=u2[z],v2[z]
    h=np.where(abs(n[:,:1])<.9,np.array([[1.,0,0]]),np.array([[0,1.,0]]));tg=np.cross(h,n);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    r=np.hypot(P[:,1],P[:,2]);j=np.where(r<.265,names.index('rim_offset_mover_lf'),names.index('rim_non_dmg_lf'));j[(P[:,0]>.1)&(r>.4)]=names.index('rim_inside_edge_lf')
    k=len(P);col=lambda *c:np.tile(np.array(c,'u1'),(k,1));uv=lambda a,b:np.stack([np.broadcast_to(a,k),np.broadcast_to(b,k)],1).astype('<i2')
    J=np.zeros((k,4),'u1');J[:,0]=j;c24=col(0,0,0,0);c24[:,3]=A
    c25,c26,u30=col(128,128,128,63),col(255,0,0,0),uv(0,8191);cap=A==251;c25[cap]=(128,128,128,252);c26[cap]=(255,0,55,55)
    u30[cap]=np.round(Q[cap].clip(0,1)*8192)
    return {4:(q10(u)|q10(v)<<10|511<<20|2<<30).astype('<u4'),9:(q10(tg[:,0])|q10(tg[:,1])<<10|q10(tg[:,2])<<20|np.uint32(3<<30)).astype('<u4'),16:col(255,0,0,0),20:J,24:c24,25:c25,26:c26,28:uv(49,7981),29:uv(np.round((P[:,1]+.5)*8191),np.round((P[:,2]+.5)*8191)),30:u30,31:uv(0,8191)}
def build(name,meshes,big=True):
    F=rim(name);d=bytearray(F.d[:F.v]);phys=bytearray();I=lambda o,v:struct.pack_into('<I',d,o,v);Q=lambda o,v:struct.pack_into('<Q',d,o,v);q=lambda o:struct.unpack_from('<Q',F.d,o)[0]
    assert len(meshes)==len(F.sec)
    for s,(P,M,A,T,Q_) in zip(F.sec,meshes):
        T=order(T,P);use,inv=np.unique(T,return_inverse=True)
        first=np.full(len(P),-1);seq=list(dict.fromkeys(T.ravel().tolist()));P,M,A,Q_=P[seq],M[seq],A[seq],Q_[seq];mp={v:i for i,v in enumerate(seq)};T=np.vectorize(mp.get)(T)
        n=len(P);C=attrs(P,M,A,F.names,Q_);al=65536 if big else 16
        phys+=bytes(-len(phys)%al);vat=len(phys)
        # keep the stock header block (scale, order, defaults), then new lanes
        head=bytearray(F.d[s.at:s.at+128]);lo=struct.unpack_from('<3f',head,96);od=[(2,1,0),(2,0,1),(0,1,2)][struct.unpack_from('<I',head,108)[0]];st_=np.array(struct.unpack_from('<3f',head,112),'f8')
        if (P[:,od]<np.array(lo)).any() or (P[:,od]>np.array(lo)+st_*[2**24-1,2**24-1,65535]).any():
            lo=(P[:,od].min(0)-1e-4).astype('f4').tolist();st_=((P[:,od].max(0)+1e-4-lo)/[2**24-2,2**24-2,65534]).astype('f4').astype('f8');struct.pack_into('<3f',head,96,*lo);struct.pack_into('<3f',head,112,*st_)
        qv=np.round((P[:,od]-np.array(lo))/st_).astype('i8');assert (qv>=0).all() and qv[:,:2].max()<1<<24 and qv[:,2].max()<1<<16,(qv.min(0),qv.max(0))
        x=(qv[:,0]<<8|qv[:,1]&255);y=(qv[:,1]>>8|qv[:,2]<<16);pos=np.stack([x,y],1).astype('<u4')
        at=128;hd=list(struct.unpack_from('<24I',head));body=b''
        for c in s.ch:
            w=s.w[c];by=pos.tobytes() if c==0 else (np.repeat(C[c].reshape(n,1,-1),2,1) if w==2*C[c].nbytes//n else C[c]).tobytes();assert len(by)==w*n
            old=s.off[c];i=[k for k in range(20) if hd[k] and 2*(hd[k]>>8)==old];assert len(i)==1,(c,old,i);struct.pack_into('<I',head,4*i[0],at//2<<8|hd[i[0]]&255);I(s.de+4*c,at);body+=by;at+=len(by);assert at%2==0
        vb=bytes(head)+body;assert len(vb)%4==0;phys+=vb
        ib,ng,nf,nr=groups(T,P);phys+=bytes(-len(phys)%al);iat=len(phys);phys+=ib
        stride=sum(s.w[k] for k in s.ch);Q(s.de+312,n*1024+1+4*stride);I(s.vb+8,len(vb)//4);Q(s.vb+24,0x60000000+vat)
        me=q(s.ge+64)-0x50000000;sb=q(me)-0x50000000;I(sb+8,len(ib)//4);Q(sb+24,0x60000000+iat);struct.pack_into('<HHI',d,me+8,ng,nf,(0x80000000 if False else 0)|nr<<8|nf>>16)
        import hashlib;Q(s.ge+48,int.from_bytes(hashlib.blake2b(vb+ib,digest_size=8).digest(),'little'))
    # small stock tables (192 colours) that lie among the big buffers: carry them over. Left behind, their address points
    # into other data or past the end, and the game then stops when the rim is fitted (seen 2026-12-25 with rim 029).
    done={x for s in F.sec for x in(s.vb+24,q(q(s.ge+64)-0x50000000)-0x50000000+24)};kept=0
    for o in range(24,F.v-7,8):
        x=q(o)
        if o in done or not 0x60000000<=x<0x60000000+len(F.d)-F.v:continue
        n,k=struct.unpack_from('<II',F.d,o-16);assert k==0x80004 and n==192,(name,hex(o),n,hex(k))
        phys+=bytes(-len(phys)%256);Q(o,0x60000000+len(phys));phys+=F.d[F.v+x-0x60000000:F.v+x-0x60000000+4*n];kept+=1
    assert kept==1,(name,kept)
    phys+=bytes(-len(phys)%(65536 if len(phys)>65536 else 256));assert len(d)%16==0   # every stock car part over 64 KB comes in 64 KB steps; past 512 KB the game shows nothing otherwise
    raw=struct.pack('<4I',0x38435352,0x1fb1,len(d)|0xb,len(phys)|1)+bytes(d)+bytes(phys);(OUT/(name+'.zdr')).write_bytes(raw);print(name,len(raw),[(len(m[0]),len(m[3])) for m in meshes])
if __name__=='__main__':
    # rim_highend_029 carries the full wheel; 'try' also writes lighter ones into two other unused slots, for one test in the game
    # the maker's full wheel close up; 'try' puts lighter ones in other unused slots, for one test in the game
    H=full();todo=[('rim_highend_006',H)]
    if 'try' in sys.argv:todo+=[('rim_highend_029',lod(13900)),('rim_highend_037',lod(9000))]
    M=[lod(9000),lod(2600)];Z=[lod(900,())]
    for SLOT,h in todo:build(SLOT+'_hi',[h]);build(SLOT+'_mid',M);build(SLOT,Z,big=False)
