import re,pickle,colorsys
IT,RC=pickle.load(open('paints.pkl','rb'));C,M,use=pickle.load(open('tables.pkl','rb'))
B='C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp/cv/packs.rpf/323df7ea46ec4c21.rpf/'
c=open(B+'d5ad9b21ad36303a.zmt.xml',encoding='utf8').read()
import sys;sys.path.insert(0,'C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp')
for h in('0x860C6A8C','0x7CBF57F2'):
    m=re.search(r'<name>%s</name>'%h,c);print(h,re.sub(r'\s*\n\s*','',c[m.start()-40:m.start()+700]) if m else None)
    q=IT.get(int(h,16));print(q and '%08X'%q[0],[RC.get(x,'%08X'%x) for x in (q or (0,[]))[1]])
    for x in (q or (0,[]))[1][:4]:
        for m in list(re.finditer('<name>0x%08X</name>'%x,c))[:1]:print('   ',re.sub(r'\s*\n\s*','',c[m.start()-40:m.start()+500]))
# all layer-1 colours: hash -> fields; how do names look
import collections
L1={i:RC[p[0]] for i,(s,p) in IT.items() if s==0x4FDCEC19 and p and p[0] in RC};print(len(L1),'layer 1 paints; main colour hashes',collections.Counter(v[2] for v in L1.values()).most_common(6),'metal',collections.Counter((v[3][0][1],v[3][0][2]) for v in L1.values()).most_common(12))
# where is a colour hash explained?
for h in('0xBBF9A904','0xA2A7A8AF','0x1BBB7EB7'):
    for m in re.finditer(h,c):
        i=c.rfind('<Item type=',0,m.start());t=c[i:i+40]
        if '84F5099B' not in t and 'FDA9DCBC' not in t:print(h,re.sub(r'\s*\n\s*','',c[i:i+400]));break
