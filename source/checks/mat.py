import sys;sys.path.insert(0,'checks');from car import *
D=read(Path('stock','jugular_hi.raw'));d=D.d
p=lambda o:st.unpack_from('<Q',d,o)[0]-0x50000000
g=p(D.dr+16)
def name(o):
    try:
        e=d.index(b'\0',o);return d[o:e].decode('latin1')
    except Exception: return '?'
for m in sorted({s.mat for s in D.sec if s.fam=='0x389206d1'}|{s.mat for s in D.sec if s.fam=='0x4aa38282'}):
    r=p(p(g+16)+8*m);inf=p(r+32);sl=p(r+16);print('mat',m,hex(st.unpack_from('<I',d,r)[0]),'bucket',d[r+57],'slots',d[inf+1],'params',d[inf+4])
    for k in range(d[inf+4]):
        key,x=st.unpack_from('<II',d,inf+8+8*k)
        if x&3: continue
        t=p(sl+8*(x>>2))
        if t<0: continue
        c=p(t+48);print('   %08x'%key,'slot',x>>2,'dims',st.unpack_from('<HH',d,t+16) if t>0 else '',d[t:t+80].hex()[:64],name(p(c)) if c>0 else '',name(c+0) if c>0 else '', name(c+5) if c>0 else '')
