# the maker's own wheel, straight out of the GTA 5 file (fragment children keep the wheels)
import struct,zlib,sys,numpy as np
from pathlib import Path
class R7:
    def __init__(s,p):
        b=Path(p).read_bytes();assert b[:4]==b'RSC7';s.ver,v,g=struct.unpack_from('<3I',b,4)
        def sz(f):
            n=((f>>27)&1)|((f>>26)&1)<<1|((f>>25)&1)<<2|((f>>24)&1)<<3;n+=((f>>17)&0x7f)<<4;n+=((f>>11)&0x3f)<<5;n+=((f>>7)&0xf)<<6;n+=((f>>5)&3)<<7;n+=((f>>4)&1)<<8;return n*(0x200<<(f&0xf))
        d=zlib.decompress(b[16:],-15);s.V=d[:sz(v)];s.G=d[sz(v):sz(v)+sz(g)]
    def u(s,f,o):return struct.unpack_from('<'+f,s.V,o)[0]
    def P(s,o):
        q=s.u('Q',o);return q-0x50000000 if 0x50000000<=q<0x50000000+len(s.V) else -1
    def D(s,o):
        q=s.u('Q',o)
        if 0x60000000<=q<0x60000000+len(s.G):return s.G,q-0x60000000
        return s.V,q-0x50000000
    def T(s,o):return '' if o<0 else s.V[o:s.V.index(b'\0',o)].decode('latin1')
def mats(r,dr):
    sg=r.P(dr+16)
    if sg<0:return None
    l=r.P(sg+16);o=[]
    for i in range(r.u('H',sg+0x18)):
        s=r.P(l+8*i);par=r.P(s);n=r.V[s+16];tx=[r.T(r.P(r.P(par+16*k+8)+0x28)).lower() for k in range(n) if r.V[par+16*k]==0 and r.P(par+16*k+8)>=0];o.append(('%08x'%r.u('I',s+8),tx))
    return o
def geoms(r,dr,lv):
    q=r.P(dr+0x50+8*lv);o=[]
    if q<0:return o
    for mi in range(r.u('H',q+8)):
        mo=r.P(r.P(q)+8*mi);gs=r.P(mo+8);mp=r.P(mo+0x20)
        for i in range(r.u('H',mo+16)):
            g=r.P(gs+8*i);vb,ib=r.P(g+0x18),r.P(g+0x38);st=r.u('H',vb+8);n=r.u('I',vb+0x18);inf=r.P(vb+0x30);vd,va=r.D(vb+16);idd,ia=r.D(ib+16);ni=r.u('I',ib+8)
            fl=r.u('I',inf);ty=r.u('Q',inf+8);off={};a=0
            for k in range(16):
                if fl>>k&1:
                    t=ty>>(4*k)&15;off[k]=(a,t);a+=[0,4,4,8,4,8,12,16,4,4,4,0,0,0,8,8][t]
            B=np.frombuffer(vd,'u1',st*n,va).reshape(n,st)
            def f(k,c):return np.ascontiguousarray(B[:,off[k][0]:off[k][0]+4*c]).view('<f4').copy()
            def h(k,c):return np.ascontiguousarray(B[:,off[k][0]:off[k][0]+2*c]).view('<f2').astype('f4')
            P=f(0,3) if off[0][1]!=3 else h(0,3)
            if 3 in off:
                t=off[3][1]
                if t in(6,7):N=f(3,3)
                elif t==3:N=h(3,3)
                else:
                    w=np.ascontiguousarray(B[:,off[3][0]:off[3][0]+4]).view('<i4').ravel();N=np.stack([(w<<22)>>22,(w<<12)>>22,(w<<2)>>22],1)/511
            else:N=None
            UV=None if 6 not in off else (h(6,2) if off[6][1]==1 else f(6,2))
            o.append((r.u('H',mp+2*i) if mp>=0 else 0,P,N,UV,np.frombuffer(idd,'<u2',ni,ia).reshape(-1,3).astype(int)))
    return o
if __name__=='__main__':
    for p in Path('source/unpacked').rglob('2019M5*.yft'):
        r=R7(p);print('##',p,r.ver,len(r.V),len(r.G));dr=r.P(0x30);M=mats(r,dr)
        lod=r.P(r.P(0xf0)+0x10);ch=r.P(lod+0xd0);bt={}
        sk=r.P(dr+0x18);bo=r.P(sk+0x20)
        for i in range(r.u('H',sk+0x5e)):bt[r.u('H',bo+80*i+0x44)]=(r.T(r.P(bo+80*i+0x38)),struct.unpack_from('<3f',r.V,bo+80*i+16))
        for i in range(r.V[lod+0x11c+0] if False else 200):
            c=r.P(ch+8*i)
            if c<0:break
            nm=bt.get(r.u('H',c+0x12),('?',));d=r.P(c+0xa0)
            if d<0:continue
            g=[geoms(r,d,l) for l in range(4)]
            if not any(g):continue
            print(i,nm,'own mats' if mats(r,d) else '',[sum(len(x[4]) for x in y) for y in g])
            for m,P,N,UV,T in next(y for y in g if y):print('   ',m,(mats(r,d) or M)[m],len(P),len(T),P.min(0).round(3),P.max(0).round(3),'uv',None if UV is None else (UV.min(0).round(2),UV.max(0).round(2)))
