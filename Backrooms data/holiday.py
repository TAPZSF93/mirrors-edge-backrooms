"""A sealed imitation of the seaside, occasionally in either office tier."""
from suite import *

WAVES='A_Ambience_Harbour.Waves.Waves_general'

def resort(s,x,y,z,sy,opening,salt):
    D,R,H=1680,548,335
    c=Suite(s,'Resort','Low season',(x,y,z),sy,D,R,H,'Paper','Carpet',salt+81)
    f,h=opening
    a,b=292,D-292
    c.slab(0,-f,a,f);c.slab(b,-f,D,f)
    c.slab(a,-R,b,R)
    c.lid(a,-R,b,R,mat='Canopy',step=11)
    for j in (-1,1):
        A,B=(0,a-30) if j<0 else (b+30,D)
        c.lid(A,-f,B,f,z=h)
        for side in (-f-24,f):
            c.wall(A,side,B,side+24,h=h)
        c.lamp((A+B)/2,0,.297 if j==1 else .51,WARM,False,z=h)
        U=a if j<0 else b
        c.portal(a-30 if j<0 else b,a if j<0 else b+30,0,-R,R,f,h)
        # Keep the horizon exactly aligned even above the opening. One print
        # per wall. Texture grain follows the ink all the way into the corner.
        for y1,y2,z1 in ((-R,-f,0),(-f,f,h),(f,R,0)):
            y0=(y1+y2)/2
            u=.5+j*sy*y0/(2*R)
            du=(y2-y1)/(4*R)
            c.panel(U,y0,(H+z1)/2,E if j<0 else W,y2-y1,H-z1,'Island',2.3,1.13,(u-du,0,u+du,1-z1/H))
        side=S if j<0 else N
        c.wall(a,-R-25 if j<0 else R,b,-R if j<0 else R+25,ends=[side])
        c.panel(c.mid,j*R,H/2,side,b-a,H,'Island',2.3,1.13)
        P,Q=(a,a+28) if j<0 else (b-28,b)
        c.box(P,-R,H-24,Q,R,H,'Bone',False)
        c.box(P,-R,H-26,Q,R,H-23,'Linen',False)
        v,V=sorted([j*R,j*(R-28)])
        c.box(a+28,v,H-24,b-28,V,H,'Bone',False)
        c.box(a+28,v,H-26,b-28,V,H-23,'Linen',False)
    for i in (-1,1):
        for j in (-1,1):
            c.lamp(c.mid+i*297,j*287,.828,COLD,True,1.26)
    c.lamp(c.mid,0,.73,WHITE,True,1.22)
    c.sound(c.mid,-R+23,111,WAVES,.186,.824)
    c.sound(c.mid,R-22,H-72,HUM,.16,.87)
    c.mark('',a+143,51,0,-14,385)
    c.mark('Island',a+142,292,0,-38,124)
    c.mark('Paper',b-119,-322,0,135,280)
    c.mark('Out',D-112,0,0,180)
    c.done()
    return c
