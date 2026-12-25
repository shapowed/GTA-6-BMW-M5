import pickle,sys,os
os.chdir('C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp')
H=lambda x:int(x,16) if x.lower().startswith('0x') else None
def joaat(s):
    h=0
    for c in s.lower().encode():h=((h+c)*1025)&0xffffffff;h^=h>>6
    h=(h*9)&0xffffffff;return ((h^(h>>11))*32769)&0xffffffff
H=lambda x:int(x,16) if x.lower().startswith('0x') else joaat(x)
T={H(k):v for k,v in pickle.load(open('gen3.pkl','rb')).items()};C=pickle.load(open('gen5.pkl','rb'))
W={0x5FBD8E4D:'RIM',0x7589180F:'grp1',0x4FDCEC19:'col1',0x8AC08784:'fin1',0xB4E0AA5F:'base1',0xD4993132:'grp2',0xDD63A61F:'col2',0xB73A280D:'grp3',0x37F76518:'col3'}
print('merged tables',len(T),'catalogue tables',len(C))
seen={}
def show(x,d):
    src='merged' if x in T else 'cat' if x in C else 'MISSING';t=T.get(x) or C.get(x)
    print('  '*d+'%08x'%x,src,{W.get(H(k),k):len(v) for k,v in t['sl'].items()} if t else '', '(seen)' if x in seen else '')
    if not t or x in seen:return
    seen[x]=1
    for y in t['sub'] or []:show(H(y),d+1)
for name in('jugular','cypher'):
    print('==',name)
    for n,t in T.items():
        if H(t['w'])==joaat(name):show(n,0)
print('=====USERS')
w={H(t['n']):t['w'] for t in T.values()}
def users(x,seen=()):
    r=set()
    for S in(T,C):
        for n,t in S.items():
            if any(H(y)==x for y in t['sub'] or []) and n not in seen:r.add(n)
    return r
def tops(x,seen=None):
    seen=seen if seen is not None else set()
    if x in seen:return set()
    seen.add(x);o=set()
    if x in w:o.add('%08X'%H(w[x]))
    for u in users(x):o|=tops(u,seen)
    return o
for x in(0xb12c7a80,0x8811adac,0xd466601e,0xef7264e8,0xec0220b8):print('%08x'%x,'used by',['%08x'%u for u in users(x)],'cars',sorted(tops(x)))
t=C[0xb12c7a80];print('slots',t['sl'],'pos',t['pos'],'subs',t['sub']);print('8811adac',C[0x8811adac]['sl'])
