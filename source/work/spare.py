import pickle,os,re,collections
os.chdir('C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp')
def joaat(s):
    h=0
    for c in s.lower().encode():h=((h+c)*1025)&0xffffffff;h^=h>>6
    h=(h*9)&0xffffffff;return ((h^(h>>11))*32769)&0xffffffff
H=lambda x:int(x,16) if x.lower().startswith('0x') else joaat(x)
T={H(k):v for k,v in pickle.load(open('gen3.pkl','rb')).items()};C=pickle.load(open('gen5.pkl','rb'))
used=collections.Counter(H(y) for S in(T,C) for t in S.values() for y in t['sub'] or [])
print('16144520 users',used[0x16144520])
for h,t in C.items():
    if used[h]:continue
    s={H(k):v for k,v in t['sl'].items()}
    if 0x5FBD8E4D in s and len(s)>=4:print('%08X'%h,'subs',t['sub'],{('%08X'%k):[(a,b) for a,b in v] if len(v)<4 else len(v) for k,v in s.items()})
