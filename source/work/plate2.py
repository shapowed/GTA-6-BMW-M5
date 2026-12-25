import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi')
print([a for a in dir(F) if not a.startswith('_')])
def hits(x,z):      # where a line from behind meets the car
    o=[]
    for s in F.sec:
        if s.level or s.n<2:continue
        t=s.pos[s.T].astype(float);k=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z)&(t[:,:,1].max(1)<-2.2)
        for q in t[k]:
            a,b,c=q[:,[0,2]];d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(d)<1e-14:continue
            u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(z-a[1]))/d;v=((b[0]-a[0])*(z-a[1])-(x-a[0])*(b[1]-a[1]))/d
            if u>=0 and v>=0 and u+v<=1:o.append((round(float(q[0,1]+u*(q[1,1]-q[0,1])+v*(q[2,1]-q[0,1])),4),s.mat))
    return sorted(o)[:2]
for z in np.arange(.28,.49,.01):print('%.3f'%z,'x=0',hits(.02,z),'x=.10',hits(.10,z),'edge',hits(.1475,z))
