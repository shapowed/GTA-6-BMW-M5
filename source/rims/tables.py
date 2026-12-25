# The Jugular's defaults: M5 rim, grey faces on black, BMW cap. Starts from the files the M2 already uses, so the M2 keeps its own.
import os,sys,struct,re,hashlib,numpy as np
from pathlib import Path
P5=Path('C:/Users/YOURNAME/Desktop/Output/CarMods/M5-F90-Jugular');os.chdir('C:/Users/YOURNAME/.claude/jobs/69fc7535/tmp');sys.path[:0]=['.','pylib']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):import mkpre2 as K,zone,blk
from rimtab import N
B='cv/packs.rpf/323df7ea46ec4c21.rpf/';BASE=0x300060
RIM,CAP,GREY=0x5ACB7D60,0xD01DD6FB,0x24A4D1D4;SIZE=0xE37716CD
SL={}
for f in('94ef40627afefa42','d5ad9b21ad36303a'):
    for m in re.finditer(r'<Item type="_0x0CAEF606">\s*<name>(0x\w+)</name>\s*<slot>(0x\w+)</slot>',open(B+f+'.zmt.xml',encoding='utf8').read()):SL[int(m[1],16)]=int(m[2],16)
# bolt-on parts made for the Jugular's body (hood, bumpers, canards, diffuser, exhaust, roof scoop, skirts, splitter, wing, tow hooks, roof lights): the M5 gets none
NONE=0x3ADB3357;BOLT={0x659DA09B,0xE7A4B1F5,0x8D48FD33,0xB32AEA33,0xE646752C,0x80116E55,0xA44B452A,0x5A4394AB,0x473DDC0C,0x8CB81681,0x8D608FF1,0x2D2F5CAB,0x253270AB}
# wheels of a real M5: 4 cm narrower and 2 cm further in than the Jugular's, level with the body (seen in the game 2026-12-25); no larger tyres, no moved rims
FIT={0x5B3D6626:0x1B001D9B,0x3E67C803:0xCEBDCCBB,0x45331854:0x4ECB3B89,0x7C20A488:0x67363815};PLAIN={0xAFF34718,0x2709D15C,0x011A656D,0xF58F0E57,0x70CC453C,0x6132676B,0x53C722E4,0x3DB98196}
CS=[0x4FDCEC19,0xDD63A61F,0x37F76518];can=[GREY if SL[h]==CS[0] else h for h in K.can];cs={SL.get(h) for h in can};zones,RZ=K.zones,K.RZ;RS,CAPS=0x5FBD8E4D,0x07BE9004
print('fixed set',[(N.get(h,'%08X'%h)) for h in can],len(can));assert SL[GREY]==CS[0] and SL[CAP]==CAPS and SL[RIM]==RS
src=open('merged9.bin','rb').read();live=Path(os.environ['LOCALAPPDATA'])/'VODKA/cars/M2-F87-Cypher/car';assert (live/'a934010.bin').read_bytes()==src or (P5/'rims/out/a934010.bin').exists()
xml=open(B+'6c515f365f7bdf08.zmt.xml',encoding='utf8').read();names=[];SM={int(a_,16):int(b_,16) for f_ in('94ef40627afefa42','d5ad9b21ad36303a','6c515f365f7bdf08') for a_,b_ in re.findall(r'<Item type="_0x\w+">\s*<name>(0x\w+)</name>\s*<slot>(0x\w+)</slot>',open(B+f_+'.zmt.xml',encoding='utf8').read())}
for x in re.split(r'(?=<Item type="_0x51019114">)',xml)[1:]:
    k=re.search(r'<_0x7204A391>(\S+?)</',x)
    if k and N.get(('k',int(k[1],16)))=='jugular':names.append((int(re.search(r'<name>(\S+?)</name>',x)[1],16),[int(q,16) for q in re.findall(r'<Item>(0x\w+)</Item>',re.search(r'<_0xE89B8540.*?</_0xE89B8540>',x,re.S)[0])]))
d=bytearray(src);S=[]
for n,L in names:                                     # find each setup's record: name, equal counts, pointer to exactly this list
    p=-1;hit=[]
    while (p:=src.find(struct.pack('<I',n),p+1))>=0:
        if p+0x38<=len(src) and struct.unpack_from('<II',src,p+0x18)==(len(L),len(L)):
            q=struct.unpack_from('<Q',src,p+0x20)[0];a=BASE+(q>>20)
            if a+4*len(L)<=len(src) and list(struct.unpack_from('<%dI'%len(L),src,a))==L:hit.append((p,a,q&0xfffff))
    assert len(hit)==1,(hex(n),hit);S.append((n,L,*hit[0]))
short=0;drop=[h for h in can if N.get(h) in('Factory Wheel Layout 14','Factory Wheel Layout 11')];new=[];cc=[h for h in can if h not in drop]
for n,L,p,a,t in S:
    bolt=lambda x:SM.get(x) in BOLT
    ok=lambda x:not bolt(x) and SL.get(x) not in cs and SL.get(x) not in(RS,CAPS) and not(zones(x) and zones(x)<=RZ)
    w=[x for x in L if ok(x)]+[RIM,CAP]+cc;gone=[N.get(x,'%08X'%x) for x in L if x not in w];assert len(w)==len(set(w))
    if n in(0xBB1EE719,0x06EE3FA1):              # too little room: keep its own wheel layout, only swap rim, cap and colours
        sw={RS:RIM,CAPS:CAP,CS[0]:GREY,CS[1]:0x3C196669,CS[2]:0x72F28DE2};w=[sw.get(SL.get(x),x) for x in L if not bolt(x)];lz=[(N.get(x),[(zone.M[e][0],z) for e in zone.IT['0x%08X'%x][1] if e in zone.M for z in zone.Zs.get(zone.M[e][1],[]) if z in(239,240,244)]) for x in L if '0x%08X'%x in zone.IT]
        if n==0xBB1EE719:
            add=[h for h in can if N.get(h) in('Factory Wheel Layout 7','Factory Wheel Layout 2','Factory Paints Dependant 35')];assert len(add)==3 and not {SL[h] for h in add}&{SL.get(x) for x in w};w+=add
        print('kept layout %08X'%n,[q for q in lz if q[1]]);assert len(w)==len(set(w))
    if n==0xFEF2CB4C:print('usual layout',[q for q in [(N.get(x),[(zone.M[e][0],z) for e in zone.IT['0x%08X'%x][1] if e in zone.M for z in zone.Zs.get(zone.M[e][1],[]) if z in(239,240,244)]) for x in w if '0x%08X'%x in zone.IT] if q[1]])
    w=[x for x in w if SM.get(x) not in PLAIN and SM.get(x) not in FIT]+list(FIT.values())
    new.append((n,w));print('%08X'%n,len(L),'->',len(w),'odd removals',[g for g in gone if not re.search('Rim|Layout|Wheel|Center|Factory Paints|Coffin|Donk|Fives|Slowflakes|Organic|Successors',g)][:9])
# lists and second lists lie behind one another: repack them
o=sorted(range(len(S)),key=lambda i:S[i][3]);seg=[]
for i in o:
    n,L,p,a,t=S[i];k,_=struct.unpack_from('<II',src,p+0x28);b=BASE+(struct.unpack_from('<Q',src,p+0x30)[0]>>20) if k else None;seg.append((a,4*len(L),b,4*k))
print('regions',[(hex(a),l,hex(b) if b else None,k) for a,l,b,k in seg][:4]);at=seg[0][0]
for a,l,b,k in seg:assert a==at and (k==0 or b==a+l),(hex(a),hex(at));at=a+l+k
end=at;tot=sum(4*len(new[i][1])+seg[j][3] for j,i in enumerate(o));print('needed',tot,'room',end-seg[0][0]);assert tot<=end-seg[0][0]
at=seg[0][0];d[at:end]=bytes(end-at)
for j,i in enumerate(o):
    n,L,p,a,t=S[i];w=new[i][1];k=seg[j][3];struct.pack_into('<%dI'%len(w),d,at,*w);struct.pack_into('<II',d,p+0x18,len(w),len(w));struct.pack_into('<Q',d,p+0x20,t|(at-BASE)<<20);at+=4*len(w)
    if k:d[at:at+k]=src[seg[j][2]:seg[j][2]+k];struct.pack_into('<Q',d,p+0x30,struct.unpack_from('<Q',src,p+0x30)[0]&0xfffff|(at-BASE)<<20);at+=k
for (n,L,p,a,t),(_,w) in zip(S,new):
    c,=struct.unpack_from('<I',d,p+0x18);q,=struct.unpack_from('<Q',d,p+0x20);assert list(struct.unpack_from('<%dI'%c,d,BASE+(q>>20)))==w
    k,=struct.unpack_from('<I',src,p+0x28)
    if k:f=lambda b:struct.unpack_from('<%dI'%k,b,BASE+(struct.unpack_from('<Q',b,p+0x30)[0]>>20));assert f(d)==f(src)
# the same for the Jugular's own spawn tables: every option of those slots becomes 'none'
u=lambda n_:struct.unpack_from('<%dI'%n_[1],src,n_[0]);OB_=src.find(struct.pack('<IfIf',0xA795A526,100.,0x5D677F34,100.))-0x33690;own=set();cnt={}
slot_ids=set()
for q_ in re.finditer(re.escape(struct.pack('<IIIQ',0xF5CC1166,0xF38C4245,0,0x910B1F8191B0BE04)),src):
    p_=q_.start()-4;n_,n2_,ptr=struct.unpack_from('<IIQ',src,p_+0x28);assert n_==n2_ and ptr&0xfffff==0x67;miss=dict(FIT);todo=[];who='%08X'%struct.unpack_from('<I',src,p_)[0]
    for k_ in range(n_):
        o_=0x60+(ptr>>20)+64*k_;s_,_,c_,c2_,r_=struct.unpack_from('<4IQ',src,o_);assert c_==c2_ and r_&0xfffff==0x4f
        if s_ not in BOLT and s_ not in FIT and s_ not in PLAIN:continue
        assert src.count(struct.pack('<Q',r_))==1;e_=OB_+(r_>>20);it_=[struct.unpack_from('<If',src,e_+8*j_) for j_ in range(c_)];assert abs(sum(v_ for _,v_ in it_)-100)<.01 and all(SM.get(a_)==s_ or a_==NONE for a_,_ in it_),(who,hex(s_),it_)
        todo.append([o_,s_,s_,c_,e_]);miss.pop(s_,None)
    for t_ in todo:                                   # a wheel setting this table does not have yet takes the place of a bolt-on slot
        if t_[1] in BOLT and miss and t_[3]>0:t_[2]=next(iter(miss));miss.pop(t_[2])
    print('spawn table',who,'slots',n_,'wheel settings that found no place',[hex(x) for x in miss],'moved',[(hex(t_[1]),hex(t_[2])) for t_ in todo if t_[1]!=t_[2]])
    for o_,s_,ns_,c_,e_ in todo:
        if ns_!=s_:struct.pack_into('<I',d,o_,ns_);slot_ids.add(o_)
        for j_ in range(c_):struct.pack_into('<I',d,e_+8*j_,FIT.get(ns_,NONE));own.add(e_+8*j_)
        cnt[who]=cnt.get(who,0)+1
print('bolt-on slots emptied per table',cnt)
x=np.nonzero(np.frombuffer(src,'u1')!=np.frombuffer(bytes(d),'u1'))[0];ins=(x>=seg[0][0])&(x<end)
for _,_,p,_,_ in S:ins|=(x>=p+0x18)&(x<p+0x38)
for e_ in own|slot_ids:ins|=(x>=e_)&(x<e_+4)
assert not any(bolt_ in BOLT for n_,w_ in new for bolt_ in [SM.get(v_) for v_ in w_]);print('merged file: bytes changed',len(x),'outside the Jugular',int((~ins).sum()));assert ins.all()
# option tables only the Jugular uses: B12C7A80 (rim, size) and 2A78348B (cap)
c0=open('cat9.bin','rb').read();c=bytearray(c0);R=[]
def once(old,new_,what):
    i=c0.find(old);assert i>=0 and c0.find(old,i+1)<0,(what,c0.count(old));c[i:i+len(old)]=new_;R.append((what,hex(i)))
f=struct.pack
rims=[0x25E39081,0xD99CF7F5,0xA1D504AE,0x097F5BB7,0xB2A8A80F];once(b''.join(f('<If',r,20.) for r in rims),f('<If',RIM,20.)*5,'rims')
ex=[0x0E151D03,0x2646E31C,0xB31BFF27,0x6EE9A2EC,0x6EE9A2EC];once(f('<5I',*ex),f('<5I',*[0xB9DC00D3]*5),'extra tables')
# colours: table B9DC00D3 is used by nothing in the game; its three slots become the three rim paints
q=struct.unpack_from('<Q',c0,0x6c2168+0x30)[0];assert q&0xfffff==0x93 and struct.unpack_from('<I',c0,0xf6008)[0]==0xB9DC00D3 and struct.unpack_from('<I',c0,0x6c2168)[0]==0xB12C7A80
g=lambda o:struct.unpack_from('<III',c0,o)[::2];spare=struct.unpack_from('<Q',c0,0xf6008+0x30)[0]>>20;fit=[];p_=-1
while (p_:=c0.find(f('<IIII',0x5FBD8E4D,0,5,5),p_+1))>=0:
    b_=p_-(q>>20)
    if b_>0 and struct.unpack_from('<I',c0,p_+64)[0]==0x39D5E253 and [g(b_+spare+64*i) for i in range(3)]==[(0xE3BFB1AC,5),(0x9377C44B,1),(0x69916BD7,1)]:fit.append((b_,p_))
assert len(fit)==1;SB,rs=fit[0];rp=struct.unpack_from('<Q',c0,rs+16)[0];ro=c0.find(b''.join(f('<If',r,20.) for r in(0x25E39081,0xD99CF7F5,0xA1D504AE,0x097F5BB7,0xB2A8A80F)));assert ro>0
OB=ro-(rp>>20)
q=struct.unpack_from('<Q',c0,0xf6008+0x30)[0];assert q&0xfffff==0x93;sb=SB+(q>>20);m=struct.unpack_from('<Q',c0,0x6c2168+0x30)[0]
assert struct.unpack_from('<I',c0,SB+(m>>20)+64)[0]==0x39D5E253                         # the base is right: the Jugular's own second slot is 'size'
want={0xE3BFB1AC:(CS[0],GREY),0x9377C44B:(CS[1],0x3C196669),0x69916BD7:(CS[2],0x72F28DE2)}
for i in range(3):
    o=sb+64*i;sl,_,n,n2,ptr=struct.unpack_from('<IIIIQ',c0,o);assert sl in want and n==n2;ns,it=want[sl];struct.pack_into('<I',c,o,ns);assert ptr&0xfffff==rp&0xfffff;oo=OB+(ptr>>20)
    old=[struct.unpack_from('<If',c0,oo+8*k) for k in range(n)];assert abs(sum(x[1] for x in old)-100)<.01
    blk_=c0[oo:oo+8*n];print('slot %08X -> %08X'%(sl,ns),'options',n,[hex(x[0]) for x in old])
    for k in range(n):struct.pack_into('<I',c,oo+8*k,it)
    assert SL[it]==ns
cp=[0x560827DA,0x5DB71791,0xACD24F2A];pr=struct.unpack('<f',f('<f',33.333332))[0];once(b''.join(f('<If',r,pr) for r in cp),f('<If',CAP,pr)*3,'caps')
print(R,'catalogue bytes changed',sum(a!=b for a,b in zip(c0,c)))
O=P5/'rims/out';(O/'a934010.bin').write_bytes(d);cat=bytes(c);n=16252928;(O/'9ae6010.bin').write_bytes(cat[:n]);print('last changed byte inside the served part',max(i for i in range(len(c0)) if c0[i]!=c[i])<n,'M2 catalogue equals live',(live/'9ae6010.bin').read_bytes()==c0[:n])
