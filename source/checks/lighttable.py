import json,os,zlib,hashlib,sys
import re
t=open('C:/Users/YOURNAME/Desktop/Output/OASIS-Easy/source/src/compiler/40-lamp-index.js',encoding='utf8').read()
def grab(k):  # the bracketed value after a key
    a=re.search(r'"?%s"?\s*:\s*'%re.escape(k),t).end();n=0
    for b in range(a,len(t)):
        n+=(t[b] in '[{')-(t[b] in ']}')
        if n==0:return json.loads(t[a:b+1])
d={'names':grab('names'),'row':grab('jugular')};d['cat']=grab(d['row'][0]);r=d['row'];json.dump(d,open('work/lights/index.json','w'))
print(r[0],r[1],'layout',r[4] if len(r)>4 else None);print('groups',[(d['names'][x[0]],x[1]) for x in r[3]])
off,size,pages,sha=d['cat'];tot=sum((abs(n)+15)//16*16 for n in pages);print('table at',hex(off),'size',size,'pages',len(pages),'stored',tot)
V=os.environ['LOCALAPPDATA']+'/VODKA/cars/'
for c in os.listdir(V):
    n=[l.split()[1:3] for l in open(V+c+'/patches.txt',encoding='utf8') if l[:1]!='#' and len(l.split())>3 and l.split()[0]=='levels.rpf' and int(l.split()[1],16)<off+tot and int(l.split()[1],16)+int(l.split()[2])>off];print(c,'overlaps',n)
f=open('C:/Games/Grand Theft Auto VI/game/levels.rpf','rb');at=off;o=bytearray()
for n in pages:
    f.seek(at);b=f.read(abs(n));o+=b if n<0 else zlib.decompressobj().decompress(b);at+=(abs(n)+15)&~15
print(len(o),hashlib.sha256(o).hexdigest(),sha);open('work/lights/stock.zmt','wb').write(o)
