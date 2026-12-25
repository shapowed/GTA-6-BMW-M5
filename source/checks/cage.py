"""Where the game really puts a joint: flag 1 in its record means 'cell of the crash-damage grid + three fractions', not the coordinates next to it.
cage.py          test on the stock Jugular, list the joints of our car that still stand on their old place
cage.py go       write the new places into stream/jugular.zft (only the far file holds the full grid)"""
import os,struct,sys,itertools,numpy as np
from pathlib import Path
sys.path.insert(0,'checks')
def load(f):
    raw=Path(f).read_bytes();o=16 if raw[:4]==b'RSC8' else 0;d=memoryview(raw)[o:];q=lambda a:struct.unpack_from('<Q',d,a)[0]-0x50000000;h=lambda a:struct.unpack_from('<H',d,a)[0]
    r=q(160);T=lambda f,n,t,w:np.frombuffer(d,t,n*w,q(r+f)).reshape(n,w)
    n,g,p,c=h(r+40),h(r+56),h(r+72),h(r+104)
    return dict(d=d,off=o,rec=q(r+32),n=n,zones=T(48,g,'<u2',11),pts=T(64,p,'<f4',3),cells=T(96,c,'<u2',16),R=np.frombuffer(d,'<u2',24*n,q(r+32)).reshape(n,24),P=np.array([struct.unpack_from('<3f',d,q(r+32)+48*i+16) for i in range(n)]))
def place(C,cell,uvw,order):
    K=C['pts'][C['cells'][cell][:8]][order].reshape(2,2,2,3);u=np.asarray(uvw,float)
    for t in u:K=K[0]*(1-t)+K[1]*t
    return K
def solve(C,cell,p,order):
    u=np.full(3,.5)
    for _ in range(40):
        e=place(C,cell,u,order)-p;J=np.stack([(place(C,cell,u+np.eye(3)[k]*1e-4,order)-place(C,cell,u-np.eye(3)[k]*1e-4,order))/2e-4 for k in range(3)],1)
        try:u=u-np.linalg.lstsq(J,e,rcond=None)[0]
        except Exception:break
        u=np.clip(u,-3,4)
        if abs(e).max()<1e-6:break
    return u
O=list(range(8))
# The light sources of the rear lamps stand deeper inside the car than the lamp glass: in the middle of the lamp they show only as dots (seen in the game 2026-12-25)
LIGHT={}
for sg,a,b in((-1,'l','1'),(1,'r','2')):LIGHT.update({'taillight_'+a:(sg*.65,-2.20,.44),'brakelight_'+a:(sg*.65,-2.22,.46),'indicator_%sr'%a:(sg*.656,-2.217,.452),'taillight_m'+b:(sg*.444,-2.32,.42),'brakelight_m'+b:(sg*.437,-2.32,.43)})
def world(f):
    from reader import read
    F=read(Path(f));return F.names,F.piv,F.parent
if __name__=='__main__':
    S=load('stock/jugular.raw');J=[i for i in range(S['n']) if S['R'][i,0]&1 and S['R'][i,4]<len(S['cells'])]
    e=max(np.linalg.norm(place(S,S['R'][i,4],S['R'][i,5:8]/65535,O)-S['P'][i]) for i in J);print('stock: %d joints in the grid, worst miss %.5f m'%(len(J),e));assert e<1e-3
    f='stream/jugular.zft';C=load(f);names,piv,par=world(f);raw=bytearray(Path(f).read_bytes());left=0
    for i in range(C['n']):
        if not(C['R'][i,0]&1) or C['R'][i,4]>=len(C['cells']):continue
        aim=np.array(LIGHT.get(names[i],piv[i]),float);old=place(C,C['R'][i,4],C['R'][i,5:8]/65535,O);gap=np.linalg.norm(old-aim)
        if gap<.0015:continue
        n=names[i]
        g=int(C['R'][i,2]);z=C['zones'][g];first,total=int(z[5]),int(z[4]);opts=[]
        for c in range(first,first+total):
            u=solve(C,c,aim,O);v=np.clip(u,0,1);opts.append((np.linalg.norm(place(C,c,v,O)-aim),c,v))
        miss,c,v=min(opts,key=lambda t:t[0]);left+=1
        print('%-24s flags %#x zone %d stands %.1f mm off, cell %d -> %d, afterwards %.2f mm'%(n,C['R'][i,0],g,gap*1000,C['R'][i,4],c,miss*1000), 'HELD BY ITS _parent' if n+'_parent' in names else '')
        if 'go' in sys.argv:
            a=C['off']+C['rec']+48*i;struct.pack_into('<4H',raw,a+8,c,*[int(round(t*65535)) for t in v])
            assert np.allclose(struct.unpack_from('<3f',raw,a+16),piv[i],atol=2e-4),n   # the coordinates next to it were already moved
    if 'go' in sys.argv:Path(f).write_bytes(raw)
    print('joints off their place',left,'written' if 'go' in sys.argv else '')
