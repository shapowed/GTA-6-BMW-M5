"""White BMW letters (user's wish 2026-12-25).
 M5: rims/logo_wheel.png = the maker's steering wheel roundel plus white letters (Tidy.cs puts it in; bonnet and boot letters are 3D shapes and are recoloured there)
 M2: ../M2-F87-Cypher/v11-white-letters/ffff6a96d0f4126d.dgtex = the M2's logo sheet with the grey letters of all eight roundels made white"""
import os,sys,numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage
P5=Path(__file__).resolve().parents[1];M2=P5.parent/'M2-F87-Cypher';sys.path[:0]=[str(M2/'v9-2026-12-25/src/wheel-data')]
from dg import dec,X,Y
# ---- letters as a mask, from the maker's own sheet: distance from the middle in units of the inner disc's radius
L=np.array(Image.open(P5/'work/wheel_tex/logo_bmw_m.png').convert('RGB')).astype('f4');h=L.shape[0];gy,gx=np.mgrid[:h,:h];CX,CY,R=255.4,255.7,135.0   # inner disc of that sheet, checked below
G=L.max(2)/205;r=np.hypot(gx-CX,gy-CY)/R;MASK=np.where((r>1.07)&(r<1.69)&(gy<CY),G,0).clip(0,1)
def letters(cx,cy,rad,shape,flip=False,ss=4):
    """coverage of the letters on a picture whose inner disc has this middle and radius"""
    H,W=shape;o=np.zeros((H,W),'f4')
    for a in range(ss):
        for b in range(ss):
            y,x=np.mgrid[:H,:W].astype('f4');dx=(x+(b+.5)/ss-.5-cx)/rad;dy=(y+(a+.5)/ss-.5-cy)/rad;dy=-dy if flip else dy
            u=dx*R+CX;v=dy*R+CY;ok=(u>=0)&(v>=0)&(u<h-1)&(v<h-1);i=v.clip(0,h-2).astype(int);j=u.clip(0,h-2).astype(int);fu=u.clip(0,h-2)-j;fv=v.clip(0,h-2)-i
            o+=ok*((MASK[i,j]*(1-fu)+MASK[i,j+1]*fu)*(1-fv)+(MASK[i+1,j]*(1-fu)+MASK[i+1,j+1]*fu)*fv)
    return o/ss/ss
if __name__=='__main__':
    im=Image.open(P5/'work/near_tex/bmw logo.png').convert('RGBA').resize((1024,1024),Image.LANCZOS);a=np.array(im).astype('f4');d=a[...,:3].max(2)>40;ys,xs=np.nonzero(d);cx,cy,rad=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,(xs.max()-xs.min()+1)/2
    print('wheel roundel',cx,cy,rad,(ys.max()-ys.min()+1)/2);m=letters(cx,cy,rad,(1024,1024))[...,None];a[...,:3]=a[...,:3]*(1-m)+255*m;Image.fromarray(a.round().astype('u1')).save(P5/'rims/logo_wheel.png')
    # ---- M2
    src=M2/'v9-2026-12-25/install/mods/textures/VI-Workshop/ffff6a96d0f4126d.dgtex';raw=src.read_bytes();A=dec(src);N=A.astype('f4').copy();blue=(A[...,2].astype(int)-A[...,0]>60)&(A[...,0]<70)&(A[...,1]<130)
    B=[]   # (x0,y0,x1,y1) rough boxes round the roundels: seven on the badge sheets, one for the steering wheel
    for x0,y0 in [(1040+260*k-(k>0)*2,1510) for k in range(3)]+[(4+259*k,1769) for k in range(4)]:B.append((x0+12,y0+112,x0+146,y0+246))
    B.append((8,1518,68,1578));out=[]
    for x0,y0,x1,y1 in B:
        s=A[y0:y1,x0:x1].astype(int);H,W=s.shape[:2]
        w=s[...,:3].min(2)>190;b=(s[...,2]-s[...,0]>50);yy,xx=np.mgrid[:H,:W];k=np.hypot(xx-W/2,yy-H/2)<W*.33;q=(w|b)&k;ys,xs=np.nonzero(q);cx,cy,rad=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,((xs.max()-xs.min()+1)+(ys.max()-ys.min()+1))/4
        out.append((x0+cx,y0+cy,rad));m=letters(cx,cy,rad,(H,W),True)
        if rad>20:   # the badge sheets: whiten the grey letters where they are, so they keep to their relief
            g=s[...,:3].max(2).astype('f4');rr=np.hypot(xx-cx,yy-cy)/rad;ring=np.median(g[(rr>1.1)&(rr<1.45)&(yy<cy)]);z=(rr>1.05)&(rr<1.56)&(yy>cy);old=np.percentile(g[z&(g>ring+5)],70);m=np.where(z,((g-ring-2)/(old-ring-4)).clip(0,1),0);lab,k3=ndimage.label(m>.25);big=np.argsort(ndimage.sum(m,lab,range(1,k3+1)))[-3:]+1;m=np.where(ndimage.binary_dilation(np.isin(lab,big)),m,0);print('  ring',ring,'letters',old,'covered',m.sum().round())
        m=m[...,None];N[y0:y1,x0:x1,:3]=N[y0:y1,x0:x1,:3]*(1-m)+240*m
    print('M2 roundels',[tuple(round(float(v),1) for v in o) for o in out]);N=N.round().astype('u1');n=2048//128;p=N.copy().view('<u4').reshape(2048,2048);d=np.concatenate([p[t//n*128+Y,t%n*128+X] for t in range(n*n)]).tobytes();O=M2/'v11-white-letters';O.mkdir(exist_ok=True);new=raw[:512]+d;assert len(new)==len(raw);(O/src.name).write_bytes(new);c=(dec(O/src.name)!=A).any(2);print('changed pixels',c.sum())
    S=Image.new('RGB',(1950,1300));S.paste(Image.open(P5/'rims/logo_wheel.png').convert('RGB').resize((640,640)),(0,0))
    for k,(x0,y0,x1,y1) in enumerate((B[0],B[2],B[4],B[7])):S.paste(Image.fromarray(N[y0:y1,x0:x1,:3]).resize((640,640),Image.LANCZOS),((k+1)%3*650,(k+1)//3*650))
    S.save(P5/'work/white.jpg',quality=92)
