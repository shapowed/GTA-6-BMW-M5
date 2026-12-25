# M5 light points: every point of the Jugular's groups goes to the same relative place on the M5's lamp of that name
import sys;sys.path.insert(0,'checks')
import sys;sys.path.insert(0,'checks');from cage import LIGHT
from lightdec import *;from car import *
import struct as st
def stamp(b,seal):
    h=0x3fac7125 if seal else 0;L=len(b)
    for i,v in enumerate(b):
        if seal:
            if L-12<=i<L-4:v=0
            v=v-256 if v>127 else v
        h=((h+v)*1025)&0xffffffff;h^=h>>6
    h=h*9&0xffffffff;return ((h^(h>>11))*32769)&0xffffffff
d=bytearray(open('work/lights/stock.zmt','rb').read());a,b=st.unpack_from('>I',d,len(d)-8)[0],stamp(d,True);print('own checksum','%08x'%a,'computed %08x'%b,'length ok',st.unpack_from('>I',d,len(d)-12)[0]==len(d))
import json
R=json.load(open('work/lights/index.json'));g0=groups(d);bad=[R['names'][i] for i,n,h in R['row'][3] if g0[joaat(R['names'][i])][1]!=n or stamp(d[g0[joaat(R['names'][i])][0]:g0[joaat(R['names'][i])][0]+16*n],False)!=h]
print('Jugular light groups that are not the original ones:',bad or 'none')   # another mod (SF90) changed other cars here without renewing the checksum
if bad:raise SystemExit('stop')
if len(sys.argv)<2:raise SystemExit
F=load('_hi');N={joaat(n):n for n in F.names};src=bytes(d);G=groups(d)
def lamp(n):
    n={'platelight1_glass':'platelight_glass1'}.get(n,n)
    if n.startswith('reversinglight'):   # pictures on the lid
        sg=-1 if '_l_' in n else 1;i=F.names.index('boot');T=[s.pos[s.T[s.js[s.T[:,0]]==i]] for s in F.sec if s.level==0 and s.n>1 and F.tex.get(s.mat)=='revers'];T=np.concatenate(T) if T else np.zeros((0,3,3));T=T[T[:,:,0].mean(1)*sg>0];return T if len(T) else None
    if n not in F.names:return None
    i=F.names.index(n);T=[s.pos[s.T[s.js[s.T[:,0]]==i]] for s in F.sec if s.level==0 and s.n>1 and s.fam=='0x389206d1' and (s.js==i).any()];return np.concatenate(T) if T else None
# groups the M5 has no lamp of its own for: the brake lights on the lid use the lid's tail light bars
like={'brakelight_m1':'taillight_m1','brakelight_m2':'taillight_m2'};out=[]
for h,(p,n) in G.items():
    nm=N[h];T=lamp((like.get(nm,nm))+'_glass');A=np.frombuffer(src,'<f4',4*n,p).reshape(n,4).copy()
    if T is None:print('%-18s keeps its place'%nm,A[:,:3].mean(0).round(3).tolist());out.append((nm,A[:,:3]));continue
    P=T.reshape(-1,3);lo,hi=P.min(0),P.max(0);ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)
    if n==1:X=((T.mean(1)*ar[:,None]).sum(0)/ar.sum())[None]
    else:
        # points spread over the lamp's surface, equal areas, in the order of the original (left to right, then up)
        rng=np.random.default_rng(1);k=rng.choice(len(T),4000,p=ar/ar.sum());u=rng.random((4000,2));f=u.sum(1)>1;u[f]=1-u[f];S=T[k,0]+u[:,:1]*(T[k,1]-T[k,0])+u[:,1:]*(T[k,2]-T[k,0])
        C=S[rng.choice(4000,n,replace=False)]
        for _ in range(12):
            j=((S[:,None]-C[None])**2).sum(2).argmin(1);C=np.array([S[j==i].mean(0) if (j==i).any() else C[i] for i in range(n)])
        C=S[((S[:,None]-C[None])**2).sum(2).argmin(0)]
        from scipy.optimize import linear_sum_assignment as lsa
        o=A[:,:3];q=lambda v:(v-v.min(0))/np.maximum(np.ptp(v,0),1e-3);r,c=lsa(((q(o)[:,None]-q(C)[None])**2*[1,.2,1]).sum(2));X=np.empty_like(o);X[r]=C[c]
    # the dots hang on the light source: where that stands deeper than its joint (checks/cage.py, LIGHT) the dots are written that much further out
    away=np.array(LIGHT[nm],float)-F.piv[F.names.index(nm)] if nm in LIGHT else np.zeros(3)
    A[:,:3]=X-away;d[p:p+16*n]=A.astype('<f4').tobytes();D=np.sqrt(((X[:,None]-T.mean(1)[None])**2).sum(2)).min(1).max();out.append((nm,X));print('%-18s %3d points'%(nm,n),'mid',((X.min(0)+X.max(0))/2).round(3).tolist(),'size',np.ptp(X,0).round(3).tolist(),'worst distance to the lamp %.3f'%D)
st.pack_into('>I',d,len(d)-8,stamp(d,True));open('stream/vehicles_cars_sport.zmt','wb').write(d);diff=np.nonzero(np.frombuffer(bytes(d),'u1')!=np.frombuffer(src,'u1'))[0]
ok=np.zeros(len(d),bool)
for p,n in G.values():
    for i in range(n):ok[p+16*i:p+16*i+12]=1
ok[-8:-4]=1;print('bytes changed',len(diff),'outside the Jugular lights',int((~ok[diff]).sum()),'checksum ok',st.unpack_from('>I',d,len(d)-8)[0]==stamp(d,True))
np.savez('work/lights/points.npz',**{n:x for n,x in out})
