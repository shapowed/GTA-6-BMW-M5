import sys;sys.path.insert(0,'checks');from car import *
def emis(X):
    a=st.unpack_from('<Q',X.d,X.sk+80)[0]-0x50000000
    return a, X.d[a:a+64].hex() if 0<=a<len(X.d) else None
def desc(X,s,m,c):
    a=s.ch[c][m];u=np.unique(a,axis=0);w=a.shape[1]
    if len(u)<=2: return ' / '.join(x.tobytes().hex() for x in u)
    if c in(3,4,14,15,28) and w in(4,8):
        f=a.copy().view('<f4') if w==8 else a.copy().view('<i2')/8192.
        return '%d vals %s..%s'%(len(u),f.min(0).round(3).tolist(),f.max(0).round(3).tolist())
    return '%d vals'%len(u)
for suf in('_hi','_mid'):
    F=load(suf);D=read(Path('stock','jugular%s.raw'%suf));print('=====',suf,'emissive list',emis(D)[0],emis(F)[0],emis(D)[1]==emis(F)[1])
    for b in [n for n in D.names if n.endswith('_glass') or 'platelight_glass' in n]:
        i=D.names.index(b)
        for nm,X in(('stock',D),('M5',F)):
            for s in X.sec:
                if s.level or s.n<2: continue
                m=s.js==i
                if not m.any(): continue
                P=s.pos[m];ta=s.T[m[s.T[:,0]]];ar=np.linalg.norm(np.cross(s.pos[ta[:,1]]-s.pos[ta[:,0]],s.pos[ta[:,2]]-s.pos[ta[:,0]]),axis=1).sum()/2
                print(b if nm=='stock' else ' '*len(b),nm,'mat',s.mat,s.fam,'n',m.sum(),'mid',((P.min(0)+P.max(0))/2).round(2).tolist(),'area %.4f'%ar,{c:desc(X,s,m,c) for c in sorted(s.ch) if c not in(0,16,20,5,6,7,8,1,2)} if suf=='_hi' and b in('headlight_l_glass','drlight_lf_glass','taillight_l_glass','indicator_lf_glass','taillight_m1_glass','headlight_hi_l_glass') else '')
