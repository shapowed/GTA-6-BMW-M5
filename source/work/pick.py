import pickle,re,os
IT,RC=pickle.load(open('work/paints.pkl','rb'));B='C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp/cv/packs.rpf/323df7ea46ec4c21.rpf/'
c=open(B+'d5ad9b21ad36303a.zmt.xml',encoding='utf8').read();
def joaat(s):
    h=0
    for q in s.lower().encode():h=((h+q)*1025)&0xffffffff;h^=h>>6
    h=(h*9)&0xffffffff;return ((h^(h>>11))*32769)&0xffffffff
H=lambda x:int(x,16) if x.lower().startswith('0x') else joaat(x)
RGB={H(a):int(b) for a,b in re.findall(r'<name>(\w+)</name>\s*<_0x8D7D1121>(\d+)<',c)}
for m in re.finditer(r'<Item type="_0xF1379639">\s*<name>(\w+)</name>(.{0,400})',c,re.S):
    q=re.search(r'<_0x5BDC13E3>(\d+)<',m[2])
    if q:RGB[H(m[1])]=int(q[1])
o=[]
for i,(s,p) in IT.items():
    if s==0x4FDCEC19 and p and p[0] in RC:
        r=RC[p[0]];h=H(r[2]);v=RGB.get(h)
        if v is None:continue
        x=[v>>16&255,v>>8&255,v&255]
        if max(x)-min(x)<14 and 70<x[0]<235:o.append((x,r[3][0][2],'%08X'%i,r[3][3]))
for x in sorted(o):print(x)
