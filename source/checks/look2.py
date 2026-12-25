import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');D={k:OPEN[k] for k in('door_dside_f','door_dside_r')};R={'door_dside_r':OPEN['door_dside_r']}
L=[('front lights',(-2.6,4.6,1.0),(-.45,2.1,.25),24,{}),('rear lights',(-2.4,-4.8,1.1),(-.35,-2.3,.4),24,{}),
('rear door hinge',(-3.2,1.1,1.5),(-.85,-.35,.35),30,R),('both left doors',(-4.6,-3.2,1.6),(-.8,-.1,.35),32,D),
('driver view',(-.38,-.42,.86),(-.2,1.2,.5),75,{}),('back seats',(.0,.75,.95),(0,-1.5,.3),75,{}),
('engine',(-1.8,4.6,2.6),(0,1.6,.35),26,{'bonnet':OPEN['bonnet']}),('boot',(1.2,-5.2,1.9),(0,-2,.35),26,{'boot':OPEN['boot']})]
sheet([(t,draw(F,c,a,fov=f,act=x)) for t,c,a,f,x in L],'work/look2.png')
