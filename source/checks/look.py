import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');z=.25
L=[('front',(-5,7.5,2.2),{}),('rear',(5,-7.5,2.4),{}),('side',(-10,0,1.2),{}),('all open',(-6.4,7.3,3.6),OPEN),('all open rear',(6.4,-7.3,3.6),OPEN),('doors open, side',(-9.5,-2.5,2.4),OPEN)]
sheet([(t,draw(F,c,(0,0,z),fov=32,act=a)) for t,c,a in L],'work/look.png')
