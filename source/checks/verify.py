import os
import sys;sys.path.insert(0,"checks")
from reader import *
import hashlib,re,json
def check_header(F,s):
 flags=s.ibflags
 assert (st.unpack_from('<Q',F.d,s.ge+48)[0]&511)==0
 assert s.base>=F.v and s.base+s.size<=len(F.d) and s.size%16==0
 assert s.at>=F.v and s.at+st.unpack_from('<I',F.d,s.vb+8)[0]*4<=len(F.d)
 assert st.unpack_from('<HH',s.ih)==(s.ng,len(s.T))
 assert int.from_bytes(s.ih[5:7],'little')==s.ngv
 assert (s.ih[7]==128)==bool(flags&0x4000)
 assert s.ih[4] in (0,128) and s.ih[7] in (0,128)
 if s.ih[4]==128:
  assert s.W is None
  if flags>>13==7:
   assert s.bw==0
   s.js=np.full(s.n,(flags>>1)&4095)
  else:
   assert flags in (0xc000,0xc002)
   width=1 if flags==0xc000 else 2
   assert width==s.bw and s.f[20]=={1:62,2:57}[width]
   assert np.array_equal(s.js,np.frombuffer(s.ch[20],'<u'+str(width)))
 else:
  assert flags in (0x8000,0xc000) and s.W is not None
  assert s.bw=={0x25:4,0x4a:8,0x8c:16}[s.head[8]&255]
  assert s.f[20]=={4:30,8:12,16:3}[s.bw]
  assert (s.W.sum(1)==255).all()
 assert np.all(s.js<len(F.names))
 used=s.js if s.W is None else s.J[s.W>0]
 assert all(int(j)<len(F.names) and (s.mask>>int(j))&1 for j in np.unique(used))
 if s.bw: assert (s.bw in [2,8,16])==(s.mask.bit_length()>256)
 g=s.group
 n=(g[:,0]&127)+1
 t=((g[:,0]>>7)&127)+1
 assert np.array_equal(g[:,2],n.cumsum()-n) and n.sum()==s.ngv
 assert np.array_equal(g[:,3],t.cumsum()-t) and t.sum()==len(s.T)
 assert np.array_equal(s.tri>>21,np.repeat(np.arange(s.ng),t))
 assert s.indices.max()<s.n
 for sh in (0,7,14):assert np.all((s.tri>>sh&127)<n[s.tri>>21])
 end=12+16*s.ng+4*len(s.T)+2*s.ngv
 if flags&0x4000:
  tags=np.frombuffer(F.d,'<u2',s.ng,s.base+end)
  end+=s.ng*2
  a=s.js[s.indices].astype(int)
  if s.W is not None: a[s.W[s.indices].max(1)!=255]=65535
  low=np.minimum.reduceat(a,g[:,2]);high=np.maximum.reduceat(a,g[:,2])
  assert np.array_equal(tags,np.where(low==high,low,65535))
 assert (end+15)//16*16==s.size
 assert not any(F.d[s.base+end:s.base+s.size])
 assert np.isfinite(s.pos).all()
 return s.ng if flags&0x4000 else 0
def pose(F,s,actions):
 p=s.pos.copy()
 for name,deg in actions.items():
  origin=F.piv[F.names.index(name)]
  axis=np.array([1.,0,0] if name in ('bonnet','boot') else [0.,1,.4] if name=='steeringwheel' else [0.,0,1])
  axis/=np.linalg.norm(axis)
  ids=chain(F,name)
  sel=np.isin(s.js,ids)
  if s.W is not None: assert np.all((np.isin(s.J,ids)==sel[:,None])|(s.W==0))
  assert not np.ptp(sel[s.T].astype(int),axis=1).any()
  if not sel.any(): continue
  c=np.cos(np.radians(deg));sn=np.sin(np.radians(deg))
  v=p[sel]-origin
  p[sel]=origin+c*v+np.cross(axis,v)*sn+(v@axis)[:,None]*axis*(1-c)
 return p
def edges(p,t):
 q=p[t];return np.linalg.norm(q-np.roll(q,1,axis=1),axis=2)
Path('stream').mkdir(exist_ok=True)
rec=re.findall(r'made (jugular\w*) virt (\d+) total (\d+)',Path('out/build.log').read_text(errors='replace'))
assert sorted(x[0] for x in rec)==['jugular','jugular_hi','jugular_mid']
report={}
for name,v,total in rec:
 v=int(v);d=Path('out',name+'.raw').read_bytes();assert len(d)==int(total) and v%65536==len(d)%65536==0
 dest=Path('stream',name+'.zft');dest.write_bytes(st.pack('<4sIII',b'RSC8',0x1f62,v|6,(len(d)-v)|2)+d)
 if name=='jugular':                                  # joints that the game places by the crash-damage grid get their new place there too
  import subprocess;r=subprocess.run([sys.executable,'checks/cage.py','go'],capture_output=True,text=True);assert r.returncode==0,r.stderr[-400:]
  r=subprocess.run([sys.executable,'checks/cage.py'],capture_output=True,text=True);print(r.stdout.strip().split('\n')[-1]);assert os.environ.get('LAMPTEST') or 'joints off their place 0' in r.stdout
 F=read(dest);S=read(Path('stock',name+'.raw'));assert S.names==F.names and S.parent==F.parent and np.isfinite(F.piv).all()
 moved=[(n,np.round(b-a,3).tolist()) for n,a,b in zip(F.names,S.piv,F.piv) if np.abs(a-b).max()>1e-4]
 S0=[sum(1 for s in S.sec if s.level==l) for l in range(4)];F0=[sum(1 for s in F.sec if s.level==l) for l in range(4)]
 for s in F.sec:
  try:check_header(F,s)
  except AssertionError:print('FAILED section',name,s.k,s.n,s.bw,hex(s.ibflags),s.ih.hex());raise
  if s.bw: assert (s.bw in(2,8,16))==(s.mask.bit_length()>256)
 poses={'door_dside_f':-62,'door_pside_f':62,'door_dside_r':-62,'door_pside_r':62,'boot':-62,'bonnet':50,'steeringwheel':145};err=0;cnt={}
 for l in sorted({s.level for s in F.sec}):
  for n in poses:
   ids=chain(F,n);cnt[l,n]=sum(int(np.isin(s.js[s.T[:,0]],ids).sum()) for s in F.sec if s.level==l and s.n>1)
  for s in F.sec:
   if s.level==l and s.n>1:
    ref=edges(s.pos,s.T)
    for a in(1,.45):err=max(err,float(abs(edges(pose(F,s,{k:x*a for k,x in poses.items()}),s.T)-ref).max()))
 print(name,'%.1f MB'%(dest.stat().st_size/1e6),'sections stock',S0,'ours',F0,'stretch %.1e'%err,'parts',{'%d %s'%k:c for k,c in cnt.items()});print('   moved joints:',moved[:40])
 assert err<1e-6
 report[name]=dict(sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),bytes=dest.stat().st_size)
Path('verified.json').write_text(json.dumps(report,indent=1));print('ALL CHECKS PASSED')
