import re,pickle
B='C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp/cv/packs.rpf/323df7ea46ec4c21.rpf/'
c=open(B+'d5ad9b21ad36303a.zmt.xml',encoding='utf8').read()
for h in('0x2D7C42ED','0x37992E94'):
    for m in list(re.finditer(h,c))[:4]:
        i=c.rfind('<Item type=',0,m.start());print(h,re.sub(r'\s*\n\s*',' ',c[i:i+520]))
C,M,use=pickle.load(open('tables.pkl','rb'))
Q={0x4FDCEC19,0xDD63A61F,0x37F76518,0x8AC08784,0x5DEA4CAC,0x838441F1,0xB4E0AA5F,0x815F9AAD,0xDB0D6047,0x7589180F,0xD4993132,0xB73A280D,0x9377C44B,0xE3BFB1AC,0x69916BD7}
n=0
for k,t in C.items():
    if t['sl'] and set(t['sl'])<=Q and 0x4FDCEC19 in t['sl']:
        n+=1
        if n<12:print('%08X'%k,{'%08X'%a:[('%08X'%x,round(y)) for x,y in v][:4] for a,v in t['sl'].items()})
print(n,'colour-only tables')
un=[k for k in C if not use.get(k)];print('unused',len(un),[('%08X'%k,{'%08X'%a:len(v) for a,v in C[k]['sl'].items()}) for k in un if len(C[k]['sl'])>=3 and 0x5FBD8E4D not in C[k]['sl']][:12])
