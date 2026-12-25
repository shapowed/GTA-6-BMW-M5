import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');Z=dict(np.load('work/lights/points.npz'));W,H=800,467
def pic(cam,at,fov):
    im=draw(F,cam,at,fov=fov,W=W,H=H);g=ImageDraw.Draw(im);cam=np.array(cam,float);d=np.array(at,float)-cam;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);f=H/2/np.tan(np.radians(fov/2))
    for n,P in Z.items():
        c=(255,170,0) if 'indic' in n else (255,255,255) if 'brakelight' in n else (0,255,120) if 'revers' in n or 'plate' in n else (90,200,255) if P[:,1].mean()>0 else (255,90,200)
        for p in P:
            v=p-cam;z=v@d
            if z>0 and (P[:,1].mean()>0)==(cam[1]>0):x,y=W/2+f*(v@r)/z,H/2-f*(v@u)/z;g.ellipse([x-2,y-2,x+2,y+2],fill=c)
    return im
sheet([('rear left',pic((-1.6,-4.2,.9),(-.55,-2.3,.45),16)),('rear right',pic((1.6,-4.2,.9),(.55,-2.3,.45),16)),('front left',pic((-1.6,4.2,.7),(-.65,2.0,.25),16)),('rear, whole',pic((0.01,-5.5,1.1),(0,-2.3,.55),26))],'work/lightpic.png')
