import sys;sys.path.insert(0,'checks');from view import *
a=np.fromfile('work/near.bin','f4').reshape(-1,3,9);g=a[:,0,0].astype(int);P=a[:,:,1:4].astype(float)
rows=[l.rstrip('\n').split('\t') for l in open('work/near.txt',encoding='utf8')]
pal={'white02':(255,255,255),'lights04':(255,120,255),'vehicle_generic_mesh2':(120,120,255),'ygd':(80,255,255),'zxd':(255,150,0),'vehiclelights128':(255,255,80),'satin':(190,190,190),'?black':(60,60,60),'wdddd':(255,0,0),'car_bmw_f90_2017_light_seta_d':(255,120,120),'red_lightpls':(120,0,0),'revers':(200,255,200),'m5c_sign_1':(60,110,140)}
c=P.mean(1);sheet=Image.new('RGB',(1600,1000))
gl=np.array([r[2]=='Glass' for r in rows])[g]
col=np.array([pal.get(r[4],(95,95,95)) for r in rows],float)[g]
lamp=np.array([bool(r[5]) for r in rows])[g]
def one(sel,d,at,W,S):
    im,_=shade(P[sel],col[sel],d,W,S);sheet.paste(im,at)
f=(~gl)&(c[:,0]<-.35)&(c[:,1]>1.8)&(c[:,2]>-.08)&(c[:,2]<.16);r=(~gl)&(c[:,0]<-.3)&(c[:,1]<-1.95)&(c[:,2]>.12)&(c[:,2]<.35)
one(f,(-.35,1,.1),(0,0),800,500);one(f&lamp,(-.35,1,.1),(800,0),800,500);one(r,(-.35,-1,.1),(0,500),800,500);one(r&lamp,(-.35,-1,.1),(800,500),800,500)
sheet.save('work/lights.png')
