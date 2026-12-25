# the number plates' joint and the game's second table (4 x 4 part frames) must agree in all three files
import struct,sys
from pathlib import Path
sys.path.insert(0,'checks');from reader import *
ok=True
for f,o in(('',0x44e90),('_mid',0x257e0),('_hi',0x24890)):
    d=Path('out/jugular%s.raw'%f).read_bytes();F=read(Path('out/jugular%s.raw'%f))
    for n,k in(('plate_r',o),('plate_f',o+0x80)):
        t=struct.unpack_from('<3f',d,k+48);j=F.piv[F.names.index(n)];g=max(abs(a-b) for a,b in zip(t,j));ok&=g<2e-4;print(f or 'base',n,[round(x,4) for x in t],'gap %.5f'%g)
print('PLATE TABLE OK' if ok else 'PLATE TABLE WRONG')
