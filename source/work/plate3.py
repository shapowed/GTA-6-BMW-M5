import sys;sys.path.insert(0,'checks');from car import *
import inspect
from reader import read
for t,p in(('ours','stream/jugular_hi.zft'),('stock','stock/jugular_hi.raw')):
    try:F=load('_hi') if t=='ours' else read(__import__('pathlib').Path(p))
    except Exception as e:print(t,e);continue
    i=F.names.index('plate_r');print(t,'plate_r',F.piv[i].round(4),'parent',F.names[F.parent[i]],F.piv[F.parent[i]].round(4))
    d=F.d;P=lambda o:__import__('struct').unpack_from('<Q',d,o)[0]-0x50000000
    m=np.frombuffer(d,'<f4',16*len(F.names),P(F.sk+48)).reshape(-1,4,4);print(m[i].round(4).tolist());b=np.frombuffer(d,'<f4',20,P(F.sk+40)+80*i);print('local',b.round(4)[:12])
