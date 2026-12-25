import re,pickle,sys
B='C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp/cv/packs.rpf/323df7ea46ec4c21.rpf/'
c=open(B+'d5ad9b21ad36303a.zmt.xml',encoding='utf8').read()
def joaat(s):
    h=0
    for q in s.lower().encode():h=((h+q)*1025)&0xffffffff;h^=h>>6
    h=(h*9)&0xffffffff;return ((h^(h>>11))*32769)&0xffffffff
H=lambda x:int(x,16) if x.lower().startswith('0x') else joaat(x)
A=lambda s:re.sub(r'\s*\n\s*','',s)
IT={};RC={}
for x in re.split(r'(?=<Item type="_0x)',c):
    t=re.match(r'<Item type="_0x(\w+)"',x)
    if not t:continue
    n=re.search(r'<name>(\w+)</name>',x)
    if t[1]=='0CAEF606' and n:IT[H(n[1])]=(H(re.search(r'<slot>(\w+)<',x)[1]),[H(q) for q in re.findall(r'<Item>(\w+)</Item>',x)])
# paint records: own item then its children
for m in re.finditer(r'<Item type="_0x84F5099B">\s*<name>(\w+)</name>\s*<Group>(\w+)</Group>(.*?)</_0x413FDA43>',c,re.S):
    RC[H(m[1])]=(m[2],re.findall(r'<_0xA1F60489>(\w+)<',m[3])[0],re.search(r'<_0xB2E15619>(\w+)<',m[3])[1],[(a[:6],b,v) for a,b,v in re.findall(r'<_0xFE2CF67C>0x(\w+)</_0xFE2CF67C>\s*<_0xA1F60489>(\w+)</_0xA1F60489>\s*<_0x6CEF9D0B>(\S+?)<',m[3])])
print(len(IT),len(RC));pickle.dump((IT,RC),open('paints.pkl','wb'))
C,M,use=pickle.load(open('tables.pkl','rb'))
J=joaat('jugular')
def cars(x,seen=None):
    seen=set() if seen is None else seen
    if x in seen:return set()
    seen.add(x);o=set()
    if x in M and M[x]['w']:o.add(M[x]['w'])
    for u in use.get(x,()):o|=cars(u,seen)
    return o
for t in(0xAA209015,0x1E9DBCD6,0xF6802213,0x99EF40B1):print('%08X'%t,['%08X'%q for q in use.get(t,())],'cars',['%08X'%q for q in cars(t)])
show=lambda i:[(RC.get(q) or '%08X'%q) for q in IT.get(i,(0,[]))[1]]
for i in(0x254143C4,0x9A013C8B,0x8270757B,0xC9D4B663,0x502B23B2):print('%08X'%i,show(i))
print('Jugular alone:',[('%08X'%n,{'%08X'%k:len(v) for k,v in C[n]['sl'].items()}) for n in C if cars(n)=={J}])
