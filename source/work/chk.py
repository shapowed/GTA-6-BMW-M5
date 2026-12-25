import struct as st,json,zlib,os,sys
sys.argv=['x']
src=open('checks/mklights.py').read();ns={};exec(src[src.index('def stamp'):src.index('d=bytearray')],ns);stamp=ns['stamp']
def show(n,d):print(n,len(d),'%08x'%st.unpack_from('>I',d,len(d)-8)[0],'%08x'%stamp(d,True),d[-24:].hex())
show('M2 installed',open(os.environ['LOCALAPPDATA']+'/VODKA/mods/stream/m2_cypher/vehicles_cars_coupe.zmt','rb').read())
off,size,pages,sha=json.load(open('work/lights/index.json'))['cat'];p='C:/Games/Grand Theft Auto VI/game/levels.rpf';print('levels.rpf size',os.path.getsize(p),'expected 76155065056, changed',__import__('time').ctime(os.path.getmtime(p)));f=open(p,'rb');at=off;o=b''
for n in pages:
    f.seek(at);b=f.read(abs(n))
    if n<0:x=b;e='stored'
    else:z=zlib.decompressobj();x=z.decompress(b);e='eof %s unused %d'%(z.eof,len(z.unused_data))
    print(n,len(x),e,'starts',len(o));o+=x;at+=(abs(n)+15)&~15
show('sport from levels.rpf',o)
