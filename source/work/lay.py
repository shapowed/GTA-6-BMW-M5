import pickle,re,sys,os
C,M,use=pickle.load(open('tables.pkl','rb'));IT,RC=pickle.load(open('paints.pkl','rb'))
os.chdir('C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp');sys.path.insert(0,'.')
import zone,io;N=zone.N;Z={}
for k,(sl,e) in zone.IT.items():Z[int(k,16)]=[(zone.M[x][0][2:6],sorted(int(z) for z in zone.Zs.get(zone.M[x][1],[]) if 236<int(z)<252)) for x in e if x in zone.M]
c=open('cv/packs.rpf/323df7ea46ec4c21.rpf/d5ad9b21ad36303a.zmt.xml',encoding='utf8').read()
P={0x9377C44B,0xE3BFB1AC,0x69916BD7,0xF58F0E57,0x4FDCEC19,0xDD63A61F,0x37F76518,0xB4E0AA5F}
T=[(k,t) for k,t in C.items() if t['sl'] and set(t['sl'])<=P and len(t['sl'])>1]
print(len(T),'paint tables')
for k,t in T:print('%08X'%k,'users',len(use.get(k,())),{'%08X'%s:[(N.get(a,'%08X'%a),Z.get(a) or '') if s==0x9377C44B else N.get(a,'%08X'%a) for a,b in v][:6] for s,v in t['sl'].items()})
show=lambda h:[re.sub(r'\s*\n\s*','',c[m.start()-45:m.start()+700]) for m in list(re.finditer('<name>0x%08X</name>'%h,c))[:1]]
lic=[a for t in C.values() for a,b in t['sl'].get(0xE3BFB1AC,[]) if N.get(a)=='Licorice'][:1];print('licorice %08X'%lic[0],['%08X'%x for x in IT[lic[0]][1]])
for x in IT[lic[0]][1]:print(show(x))
