import os,re,pickle,sys,collections
os.chdir('C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp');sys.path.insert(0,'.')
from rimtab import N
B='cv/packs.rpf/323df7ea46ec4c21.rpf/'
def joaat(s):
    h=0
    for c in s.lower().encode():h=((h+c)*1025)&0xffffffff;h^=h>>6
    h=(h*9)&0xffffffff;return ((h^(h>>11))*32769)&0xffffffff
H=lambda x:int(x,16) if x.lower().startswith('0x') else joaat(x)
c=open(B+'d5ad9b21ad36303a.zmt.xml',encoding='utf8').read();m=open(B+'6c515f365f7bdf08.zmt.xml',encoding='utf8').read()
def tabs(s):
    o={}
    for x in re.split(r'(?=<Item type="_0xFC1C7000">)',s)[1:]:
        n=H(re.search(r'<name>(\S+?)</name>',x)[1]);w=H(re.search(r'<_0xFB1F80FF>(\S+?)<',x)[1])
        ex=[H(q) for y in re.findall(r'<_0x47B64A77 n="[1-9]\d*">(.*?)</_0x47B64A77>',x,re.S) for q in re.findall(r'<Item>(\w+)</Item>',y)]
        i=x.find('<_0x59A59C3E');sub=[H(q) for q in re.findall(r'<Item>(\w+)</Item>',x[:i])];sl={}
        for y in re.split(r'(?=<slot>)',x[i:])[1:]:
            sl[H(re.search(r'<slot>(\S+?)<',y)[1])]=[(H(a),float(b)) for a,b in re.findall(r'<_0x8E6612BF>(\S+?)</_0x8E6612BF>\s*<probability>(\S+?)<',y)]
        o[n]=dict(w=w,sub=sub,ex=ex,sl=sl)
    return o
C,M=tabs(c),tabs(m);use=collections.defaultdict(set)
for S in(C,M):
    for n,t in S.items():
        for y in t['sub']+t['ex']:use[y].add(n)
def cars(x,seen=None):
    seen=set() if seen is None else seen
    if x in seen:return set()
    seen.add(x);o=set()
    if x in M and M[x]['w']:o.add(M[x]['w'])
    for u in use[x]:o|=cars(u,seen)
    return o
pickle.dump((C,M,dict(use)),open('C:/Users/YOURNAME/Desktop/Output/CarMods/M5-F90-Jugular/work/tables.pkl','wb'))
# colours: layer items by swatch
SW={}
for s in(c,):
    for x in re.finditer(r'<Item type="_0x0CAEF606">\s*<name>(\w+)</name>\s*<slot>(\w+)</slot>(.*?)</_0x61E1E572>',s,re.S):SW[H(x[1])]=(H(x[2]),[H(q) for q in re.findall(r'<Item>(\w+)</Item>',x[3].split('<_0x61E1E572')[-1])])
P={H(x[1]):(x[2],x[3]) for x in re.finditer(r'<Item type="_0xB94308F5">\s*<name>(\w+)</name>\s*<Group>(\w+)</Group>\s*<_0x7A84E7BF>(\w+)<',c)}
print('records',len(C),len(M),'paints',len(P))
for t in(0x0E151D03,0x2646E31C,0xB31BFF27,0x6EE9A2EC,0x22970512,0x16144520):
    z=C.get(t) or M.get(t);print('%08X'%t,'cars',sorted('%08X'%q for q in cars(t))[:8],len(cars(t)),None if not z else ({'%08X'%k:[(N.get(a,'%08X'%a),round(b)) for a,b in v] for k,v in z['sl'].items()},['%08X'%q for q in z['sub']]))
for a in(0x254143C4,0x3C196669,0x24A4D1D4,0x58D54461,0x74670862,0x3CB09BB8,0x65D2BC40,0x70D8EDEF):print('%08X'%a,N.get(a),SW.get(a) and [('%08X'%q,P.get(q)) for q in SW[a][1]])
J=joaat('jugular');pr=[n for n in C if cars(n)=={J}];print('only the Jugular:',[('%08X'%n,{'%08X'%k:len(v) for k,v in C[n]['sl'].items()}) for n in pr if any(k in(0x4FDCEC19,0xDD63A61F,0x37F76518,0x07BE9004,0x5FBD8E4D) for k in C[n]['sl'])])
print('users of 2A78348B',sorted('%08X'%q for q in cars(0x2A78348B)))
