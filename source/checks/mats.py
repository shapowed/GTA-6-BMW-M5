import sys;sys.path.insert(0,'checks');from view import *
import colorsys
a=np.fromfile('work/near.bin','f4').reshape(-1,3,9);g=a[:,0,0].astype(int);P=a[:,:,1:4].astype(float)
rows=[l.rstrip('\n').split('\t') for l in open('work/near.txt',encoding='utf8')]
key=[r[4]+'|'+r[3].replace('vehicle_','') for r in rows];names=sorted(set(key),key=lambda k:-sum(int(r[6]) for r,q in zip(rows,key) if q==k))
kid=np.array([names.index(k) for k in key]);tk=kid[g]
c=np.array([[255*v for v in colorsys.hsv_to_rgb((i*.381966)%1,.35+.6*((i*7)%3)/2,.65+.35*((i*5)%3)/2)] for i in range(len(names))])
part=np.array([r[1] for r in rows])[g];role=np.array([r[2] for r in rows])[g]
noglass=role!='Glass'
sheet=Image.new('RGB',(1800,1500),'black')
for i,v in enumerate(['fq','rq','left','top','front','rear']):
    im,ids=shade(P,c[tk],VIEWS[v],900,400);sheet.paste(im,((i%2)*900,(i//2)*400))
dr=ImageDraw.Draw(sheet)
for i,n in enumerate(names[:64]):
    x=(i//11)*300+6;y=1205+(i%11)*26;dr.rectangle((x,y,x+18,y+18),fill=tuple(int(v) for v in c[i]));dr.text((x+22,y+4),n[:44],fill='white')
sheet.save('work/mats.png')
# unknown ones alone, over a grey car
base=np.full((len(P),3),95.)
def only(sel,fn,views=('fq','rq','top','under')):
    s=Image.new('RGB',(1600,900))
    for i,v in enumerate(views):
        im,_=shade(P[sel],np.tile([[235.,170,60]],(sel.sum(),1)),VIEWS[v],800,450,box=None);s.paste(im,((i%2)*800,(i//2)*450))
    s.save(fn)
for fn,k in (('black_mesh','?black|mesh'),('black_detail','?black|detail2'),('black_glass','?black|vehglass'),('bw00a','bw00a|detail2')): only(tk==names.index(k),'work/m_%s.png'%fn)
