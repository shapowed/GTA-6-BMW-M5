import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');G=load('_mid');D={k:OPEN[k] for k in('door_dside_f',)}
A=[('behind front wheel',F,(-1.9,1.5,.0),(-.85,1.1,-.1),26,0,{}),('arch close',F,(-2.6,2.9,.45),(-.85,1.35,.15),22,0,{}),('arch from behind',F,(-3.0,-.6,.3),(-.85,1.45,.1),20,0,{}),('right arch',F,(2.2,.6,.2),(.85,1.45,.1),26,0,{}),('phone',F,(-.35,-.1,.75),(.05,.4,.02),30,0,{}),('money in the door',F,(.1,.2,.3),(-.75,.25,-.08),40,0,{}),('hood badge',F,(-.25,2.9,.95),(0,2.15,.36),16,0,{}),('mid badge',G,(.3,-3.2,.7),(0,-2.35,.55),16,0,{})]
sheet([(t,draw(X,c,a,fov=f,level=l,act=x)) for t,X,c,a,f,l,x in A],'work/look5.png')
