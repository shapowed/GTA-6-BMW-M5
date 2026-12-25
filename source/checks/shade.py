# how far the surface directions (what the shine follows) are from the real surface, on painted parts and badges
import sys;sys.path.insert(0,'checks');from car import *
def nrm(s,mode=None):
    v=s.ch[4].copy().view('<u4').ravel();a,b=(v&1023).astype(int),(v>>10&1023).astype(int);sg,sw,fl=mode or MODE
    q=(lambda k:np.where(k>511,k-1024,k)/511.) if sg else (lambda k:k/1023.*2-1)
    x,y=(q(b),q(a)) if sw else (q(a),q(b));z=1-abs(x)-abs(y);X=np.where(z<0,(1-abs(y))*np.where(x<0,-1,1),x);Y=np.where(z<0,(1-abs(x))*np.where(y<0,-1,1),y);o=np.stack([X,Y,z],1)*[1,1,-1 if fl else 1];return o/np.linalg.norm(o,axis=1,keepdims=True)
# find the right reading of the format on the game's own car
D=read(Path('stock','jugular_hi.raw'));S=max((s for s in D.sec if s.fam=='0x4aa38282' and s.level==0),key=lambda s:len(s.T));P=S.pos[S.T];f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);f/=np.maximum(np.linalg.norm(f,axis=1),1e-12)[:,None]
r={(a,b,c):float((nrm(S,(a,b,c))[S.T]*f[:,None]).sum(2).mean()) for a in(0,1) for b in(0,1) for c in(0,1)};MODE=max(r,key=r.get);print('reading',MODE,'agreement on the stock car %.3f'%r[MODE])
for suf in sys.argv[1:] or ['_hi','_mid']:
    F=load(suf)
    for part in('bonnet','boot','bodyshell','door_dside_f'):
        b=F.names.index(part);A=0;B=[0,0,0];lg=0
        for s in F.sec:
            if s.level or s.n<2 or s.fam not in('0x4aa38282','0x476ac73a') or s.w[24]!=4: continue
            k=(s.js[s.T[:,0]]==b)&(s.ch[24][s.T[:,0],-1]==0);t=s.T[k]
            if not len(t): continue
            P=s.pos[t];f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(f,axis=1);f/=np.maximum(l,1e-12)[:,None];d=np.degrees(np.arccos(np.clip((nrm(s)[t]*f[:,None]).sum(2).min(1),-1,1)))
            A+=l.sum()/2;lg+=len(t)
            for i,g in enumerate((15,30,60)):B[i]+=l[d>g].sum()/2
        print(suf,part,'paint tris',lg,'area %.2f m2'%A,'off by >15: %.2f%%  >30: %.2f%%  >60: %.2f%%'%tuple(100*x/A for x in B))
    print(suf,'badge triangles',{F.tex.get(s.mat):len(s.T) for s in F.sec if s.level==0 and s.n>1 and 'logo' in str(F.tex.get(s.mat)).lower()})
