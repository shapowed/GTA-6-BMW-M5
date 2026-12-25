import os,re,pickle,struct,json
os.chdir('C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp')
import sys;sys.path.insert(0,'.')
from rimtab import N
B='cv/packs.rpf/323df7ea46ec4c21.rpf/'
def joaat(s):
    h=0
    for c in s.lower().encode():h=((h+c)*1025)&0xffffffff;h^=h>>6
    h=(h*9)&0xffffffff;return ((h^(h>>11))*32769)&0xffffffff
SL={}
for f in('94ef40627afefa42','d5ad9b21ad36303a'):
    s=open(B+f+'.zmt.xml',encoding='utf8').read()
    for m in re.finditer(r'<Item type="_0x0CAEF606">\s*<name>(\w+)</name>\s*<slot>(\w+)</slot>',s):SL.setdefault(int(m[1],16) if m[1][:2]=='0x' else joaat(m[1]),m[2])
print('0x143F399D slot',SL.get(0x143F399D),'0xCB6ADCBC',SL.get(0xCB6ADCBC),'E37716CD',SL.get(0xE37716CD),N.get(0xE37716CD))
m=open(B+'6c515f365f7bdf08.zmt.xml',encoding='utf8').read()
import collections
for car in('jugular','cypher'):
    key='0x%08X'%joaat(car);n=0
    for x in re.split(r'(?=<Item type="_0x51019114">)',m)[1:]:
        k=re.search(r'<_0x7204A391>(\S+?)</',x);
        if not k or N.get(('k',int(k[1],16)))!=car:continue
        n+=1;nm=re.search(r'<name>(\S+?)</name>',x)[1];L=[int(q,16) for q in re.findall(r'<Item>(0x\w+)</Item>',re.search(r'<_0xE89B8540.*?</_0xE89B8540>',x,re.S)[0])]
        W=[(hex(q),N.get(q,''),SL.get(q)) for q in L if SL.get(q) in('0x5FBD8E4D','0xCD3C05E8',SL.get(0x143F399D),'0x39D5E253','0x90C4FF07','0x7589180F','0x4FDCEC19','0xDD63A61F','0x37F76518','0xB4E0AA5F','0xD4993132','0xB73A280D') or 'Cap' in N.get(q,'')]
        if n<3 or car=='jugular':print(car,nm,len(L),W)
    print(car,'presets',n)
caps=[(hex(k),v,SL.get(k)) for k,v in N.items() if isinstance(k,int) and 'Center Cap' in v];print(len(caps),caps[:4]);

C=pickle.load(open('gen5.pkl','rb'))
for t in(0x2A78348B,0x0872B9C4,0x8811ADAC,0x13E0E559):print('%08X'%t,{k:[(a,N.get(int(a,16),''),b) for a,b in v] for k,v in C[t]['sl'].items()},C[t]['sub'])
