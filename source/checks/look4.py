import sys;sys.path.insert(0,'checks');from car import *
F=load('_hi');G=load('_mid')
A=[('arch close',F,(-2.6,2.9,.45),(-.85,1.35,.15),22,0),('arch inside',F,(-2.2,.6,.0),(-.85,1.6,.2),28,0),('arch from behind',F,(-3.0,-.6,.6),(-.85,1.45,.1),20,0),('right arch',F,(2.6,2.9,.45),(.85,1.35,.15),22,0),('mid further',G,(-5,7.5,2.2),(-.5,1,.1),10,1),('mid further rear',G,(5,-7.5,2.4),(.5,1,.1),10,1)]
sheet([(t,draw(X,c,a,fov=f,level=l)) for t,X,c,a,f,l in A],'work/look4.png')
