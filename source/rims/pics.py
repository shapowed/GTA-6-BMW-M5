# the pictures of the maker's car, from its .yft and .ytd
import sys,struct,io;sys.path.insert(0,'checks')
from gtawheel import R7,Path
from PIL import Image
def dds(w,h,cc,data,lv=1):
    return b'DDS '+struct.pack('<7I',124,0x81007,h,w,0,0,1)+bytes(44)+struct.pack('<2I4s5I',32,4,cc,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+data
def pictures(r,at,want=None):
    o={}
    if at<0:return o
    l=r.P(at+0x30)
    for i in range(r.u('H',at+0x38)):
        t=r.P(l+8*i);n=r.T(r.P(t+0x28)).lower();w,h,f=r.u('H',t+0x50),r.u('H',t+0x52),r.u('I',t+0x58)
        if want and n not in want:continue
        d,a=r.D(t+0x70)
        if f in(21,22):
            im=Image.frombytes('RGBA',(w,h),bytes(d[a:a+4*w*h]),'raw','BGRA')
            if f==22:im.putalpha(255)
        else:
            cc=struct.pack('<I',f);sz=max(1,(w+3)//4)*max(1,(h+3)//4)*(8 if cc in(b'DXT1',b'ATI1') else 16)
            if cc==b'BC7 ':b=dds(w,h,b'DX10',struct.pack('<5I',98,3,0,1,0)+bytes(d[a:a+sz]))
            else:b=dds(w,h,cc,bytes(d[a:a+sz]))
            im=Image.open(io.BytesIO(b));im.load();im=im.convert('RGBA')
        o[n]=im
    return o
def load(want):
    o={}
    for p in sorted(Path('source/unpacked').rglob('2019M5*')):
        r=R7(p)
        if p.suffix=='.ytd':o.update(pictures(r,0,want))
        elif p.suffix=='.yft':dr=r.P(0x30);sg=r.P(dr+16);o.update(pictures(r,r.P(sg+8),want))
    return o
if __name__=='__main__':
    P=load({'bmw logo','logo_bmw_m','black','grey','bmw logo_nrm','rimdirt','brake','michelin wheel'});Path('work/wheel_tex').mkdir(exist_ok=True)
    for n,i in P.items():print(n,i.size,[round(x) for x in __import__('numpy').array(i).reshape(-1,4).mean(0)]);i.save('work/wheel_tex/%s.png'%n)
