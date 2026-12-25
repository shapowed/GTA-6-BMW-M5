import glob,os,numpy as np
from PIL import Image,ImageDraw
fs=sorted(glob.glob('work/near_tex/*.raw'));T=150;sh=Image.new('RGB',(T*10,(T+14)*((len(fs)+9)//10)),(60,90,60));d=ImageDraw.Draw(sh);i=0
for f in fs:
    n,wh,fm,_=os.path.basename(f).rsplit('.',3);w,h=map(int,wh.split('x'));b=open(f,'rb').read()
    if fm!='87':
        import struct
        four={'71':b'DXT1','74':b'DXT3','77':b'DXT5'}.get(fm)
        if not four: continue
        hd=b'DDS '+struct.pack('<7I44x',124,0x1007,h,w,0,0,0)+struct.pack('<2I4s5I',32,4,four,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0);import io
        try: im=Image.open(io.BytesIO(hd+b)).convert('RGBA')
        except Exception as e: print(n,e);continue
    else: im=Image.fromarray(np.frombuffer(b[:w*h*4],'u1').reshape(h,w,4)[:,:,[2,1,0,3]],'RGBA')
    a=np.asarray(im);print(n,fm,w,h,'mean',a.reshape(-1,4).mean(0).round().astype(int).tolist())
    im.save('work/near_tex/%s.png'%n);im=im.resize((T,T));sh.paste(im,((i%10)*T,(i//10)*(T+14)),im);d.text(((i%10)*T+2,(i//10)*(T+14)+T),n[:24],fill='white');i+=1
sh.save('work/tex.png')
