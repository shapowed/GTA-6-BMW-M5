# the unused option table B9DC00D3 in the raw file: where its slots and options lie
import struct,pickle
c=open('C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp/cat9.bin','rb').read();C,M,use=pickle.load(open('work/tables.pkl','rb'))
f=struct.pack
for t in(0xB9DC00D3,0x89A993B9,0x2646E31C,0xB12C7A80):
    print('##%08X'%t,'users',use.get(t),{'%08X'%s:[('%08X'%a,b) for a,b in v] for s,v in C[t]['sl'].items()},'sub',C[t]['sub'])
    p=-1
    while (p:=c.find(f('<I',t),p+1))>=0:print('  at',hex(p),[hex(x) for x in struct.unpack_from('<24I',c,p)][:24])
    for s,v in C[t]['sl'].items():
        o=b''.join(f('<If',a,b) for a,b in v);i=c.find(o);n=c.count(o);print('  slot %08X'%s,'options at',hex(i),'times',n)
