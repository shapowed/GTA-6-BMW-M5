import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');W,H=800,428
im=draw(F,(.01,-4.6,.42),(0,-2.4,.36),fov=15,W=W,H=H);g=Image.open('game-test/shots/pl_back.s.jpg').convert('RGB').resize((W,H))
o=Image.new('RGB',(W,H*2));o.paste(im,(0,0));o.paste(g,(0,H));o.crop((200,60,600,H+320)).resize((1000,int(1000*(H+260)/400))).save('work/plate.png')
P=np.concatenate([s.pos[s.T].reshape(-1,3) for s in F.sec if s.level==0 and s.n>1]);k=(abs(P[:,0])<.2)&(P[:,1]<-2.3)&(P[:,2]>.24)&(P[:,2]<.5);print(k.sum())
i=F.names.index('plate_r') if 'plate_r' in F.names else None;print('plate_r',i)
for s in F.sec:
    if s.level or s.n<2:continue
    c=s.pos[s.T].mean(1);q=(abs(c[:,0])<.19)&(c[:,1]<-2.3)&(c[:,2]>.24)&(c[:,2]<.52)
    if 40<q.sum():t=s.pos[s.T[q]].reshape(-1,3);print(s.mat,F.tex.get(s.mat),q.sum(),t.min(0).round(4),t.max(0).round(4))
