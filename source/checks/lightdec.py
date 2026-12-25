import sys,struct as st,numpy as np;sys.path.insert(0,'checks')
def joaat(s):
    h=0
    for c in s.lower().encode():h=(h+c)&0xffffffff;h=(h+(h<<10))&0xffffffff;h^=h>>6
    h=(h+(h<<3))&0xffffffff;h^=h>>11;return (h+(h<<15))&0xffffffff
def groups(d,visual=18112):
    end=st.unpack_from('>I',d,4)[0];pos=8;B=[None]
    while pos+16<=end and st.unpack_from('<Q',d,pos+8)[0]==0xaaaaaaaaaaaaaaaa:B.append(list(st.unpack_from('<II',d,pos)));pos+=16
    pos=(pos+15)&~15
    for b in B[1:]:b.append(pos);pos+=(b[1]+15)&~15
    P=lambda p:(lambda r:B[r&0xfffff][2]+(r>>20))(st.unpack_from('<Q',d,p)[0])
    total,=st.unpack_from('<I',d,visual+112);banks,=st.unpack_from('<I',d,visual+160);pts=P(visual+120);sl=P(visual+168);G={}
    for i in range(1,17*banks):
        if i%17==0:continue
        h,_,a,n=st.unpack_from('<IIHH',d,sl+16*i)
        if h:G[h]=(pts+16*a,n)
    return G
if __name__=='__main__':
    from reader import *
    d=open('work/lights/stock.zmt','rb').read();G=groups(d);D=read(Path('stock','jugular_hi.raw'));N={}
    for n in D.names:
        for f in(joaat,):N.setdefault(f(n),n)
    print(len(G),'groups, named',sum(h in N for h in G))
    for h,(p,n) in G.items():
        a=np.frombuffer(d,'<f4',4*n,p).reshape(n,4);nm=N.get(h);w=D.piv[D.names.index(nm)].round(3).tolist() if nm else None
        g=nm and nm+'_glass' in D.names and D.names.index(nm+'_glass');s=[x.pos[x.js==g] for x in D.sec if x.level==0 and x.n>1 and (x.js==g).any()] if g else [];s=np.concatenate(s) if s else None
        print('%08x'%h,nm,n,'points mid',((a.min(0)+a.max(0))/2)[:3].round(3).tolist(),'size',np.ptp(a[:,:3],0).round(3).tolist(),'joint',w,'lamp mid',((s.min(0)+s.max(0))/2).round(3).tolist() if s is not None else None)
