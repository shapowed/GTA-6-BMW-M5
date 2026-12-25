import sys;sys.path[:0]=['.','pylib']
from rcol import *
import zdr
from pathlib import Path
O=Path('C:/Users/YOURNAME/Desktop/Output/CarMods/M5-F90-Jugular/rims/out')
def cv(s):
    a=s.ch[24][:,3][s.T[:,0]].astype(int);C=np.zeros((len(a),3))+[.16,.16,.17];C[a==240]=[.72,.73,.75];C[a==239]=[.10,.10,.11];uv=(s.ch[30].copy().view('<i2')[s.T].mean(1)/8192);k=a==251
    Cc=np.zeros((len(a),3));Cc[:]=[.8,.85,.95];q=uv-.5;Cc[(q[:,0]*q[:,1]>0)&(np.hypot(*q.T)<.36)]=[.1,.4,.8];Cc[np.hypot(*q.T)>.38]=[.05,.05,.05];Cc[(uv<.13).all(1)]=[.8,.1,.1];C[k]=Cc[k];return C
rows=[]
for nm in('rim_highend_016_hi','rim_highend_016_mid','rim_highend_016'):
    F=read(O/(nm+'.zdr'));S=rim(nm)
    for i,s in enumerate(F.sec):
        T=s.pos[s.T].astype(float);print(nm,i,'level',s.level,len(s.T),T.min((0,1)).round(3),T.max((0,1)).round(3),sorted({F.names[j] for j in s.js}))
        rows.append(np.concatenate([view(T,cv(s),0,380),view(T,cv(s),35,380),view(T,cv(s),180,380)],1))
T,s=flat(rim('rim_highend_016_hi'));rows.append(np.concatenate([view(T,cv(s),0,380),view(T,cv(s),35,380),view(T,cv(s),180,380)],1))
Image.fromarray((np.concatenate([np.concatenate(rows[:2],0),np.concatenate([rows[2],rows[-1]],0)],1)*255).astype('u1')).save(O.parent/'rim.png')
