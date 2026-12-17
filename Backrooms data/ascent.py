"""Entrances to the office maze and local fall recovery."""
from threshold import *
from arrivals import EXTRA,build as new_entrance

FRONTS=('The sockets','Claim windows','Short ceiling','The copy room','Transfer ramp','Assembly')+tuple(e[0] for e in EXTRA)
def configure(s):
    s.front=approach(signature(s.seed))
    s.nets=[];s.probes=[]

def deck(s,x,y,X,Y,z=0,b=-434,mat='Paper',top='Carpet',step=None):
    s.box((x,y,b,X,Y,z),[mat]*4+[top,'Linen'],step=step)

def endwall(s,x,lo,hi,h,y,f=117,t=231,mat='Paper'):
    s.wall(x,lo,x+32,y-f,h=h,mat=mat)
    s.wall(x,y+f,x+32,hi,h=h,mat=mat)
    s.beam(x,y-f,x+32,y+f,t,h,mat)

def net(s,x,y,X,Y,px,py,z=0,angle=0):
    s.nets.append(((.5*(x+X),.5*(y+Y),-350),math.hypot(X-x,Y-y)*.5+32,(px,py,z+97),angle))

def start(s,X,y):
    if s.front>=6:return new_entrance(s,X,y)
    r=random.Random(s.seed*1777+12489)
    k=s.front
    d=r.choice((-1,1))
    L,R,H=[(2660,920,335),(2430,880,353),(3040,479,397),(3110,1020,386),
           (3380,962,552),(9160,3780,714)][k]
    a=X-458;x=a-L
    lo,hi=y-R,y+R
    s.player=view(x+153,y,0,0)
    s.mark('Start',x+153,y,0,0,'F1')
    s.frontdoor=(x,y,a)
    lower=-480 if k==0 else 0
    s.lid(x,lo,a,hi,H,step=32 if k==5 else None)
    if k!=4:s.floor(x,lo,a,hi,lower,'Black' if k==0 else 'Carpet',step=34 if k==5 else None)
    s.wall(x-32,lo,x,hi,h=H,ends=[E])
    for b,side in ((lo-32,S),(hi,N)):
        s.wall(x,b,a,b+32,lower,H-lower,ends=[side])
    endwall(s,a,lo,hi,H,y)
    s.floor(a,y-117,X,y+117)
    s.lid(a,y-117,X,y+117,231)
    for b in (y-148,y+117):s.wall(a+32,b,X,b+31,h=231)
    s.lamp(a+236,y,231,True,.245,GREEN,'Fatigue')
    s.sound((a+115,y,212),DUCT,.21,.815)
    s.sound((x+508,y,288),HUM,.25,.927)
    if k==0:
        # Twenty real openings. A single sheet over the grid would catch the
        # runner's feet. Build the cross pieces separately with dark reveals.
        pitch=r.choice((345,360,375));band=r.choice((106,125,137))
        b=x+520;q=y-2*pitch
        deck(s,x,lo,b,hi,mat='Gold')
        for i in range(5):
            p=b+i*pitch
            if i:deck(s,p-band,lo,p,hi,mat='Gold')
            for j in range(5):
                v=q+j*pitch
                deck(s,p,v-band/2 if j else lo,p+pitch-band,v+band/2 if j!=4 else hi,mat='Gold')
        end=b+5*pitch-band
        deck(s,end,lo,a,hi,mat='Gold')
        net(s,b,lo,end,hi,x+228,y)
        for sign in (-1,1):
            for i in range(3):
                s.column(b+pitch*i*2.0-band*.5,y+sign*(R-78),91,154,h=H)
        for i in range(7):
            for j in (-1,0,1):
                s.lamp(x+232+i*360,y+j*540,H,False,.63 if i!=5 or j else .14)
        s.sound((b+535,y+387,-88),PIPES,.168,.72)
        s.probes.append(('Grid',b-94,y,0,0,-3810))
    elif k==1:
        # Two offset rows of arched teller windows. All but one per
        # row have been papered over just behind the counter.
        for i in range(2):
            p=x+756+i*851
            openbay=2 if not i else 2+d
            for j in range(5):
                v=y+(j-2)*352
                s.wall(p,v-176,p+56,v-131,h=H)
                s.wall(p,v+131,p+56,v+176,h=H)
                arch(s,p,v,131,212,H)
                s.partition(p-21,v-131,p+74,v+131,h=92,cap='Oak' if i else 'Bone')
                if j!=openbay:
                    s.wall(p+79,v-136,p+115,v+136,h=H,mat='Gold',skirt=False)
                else:
                    s.light(p+230,v,188,.27,WHITE,(-28,55),505)
        for i in range(5):
            for j in (-1,0,1):
                s.lamp(x+182+i*489,y+j*520,H,False,.71 if i!=2 or j else .25)
        stool(s,a-173,y-d*639,0,a=d*86)
        soft(s,a-278,y-d*673)
        s.sound((x+780,y-640,130),CLOCK,.17,.85)
    elif k==2:
        # A normal hallway squeezed through two low slots with a
        # full-height stride and a vault in the dark break between.
        for i in range(3):
            p=x+611+i*854
            if i==1:
                s.partition(p,lo,p+59,hi,h=99,cap='Oak')
            else:
                s.beam(p,lo,p+264,hi,137 if i else 147,H,'Oat')
                s.light(p+282,y,111,.196,WARM,(20,40),408)
        for i in range(8):
            p=x+194+i*366
            s.lamp(p,y,H,True,.84 if i not in (2,3,4,6) else .13,GREEN if i==3 else WARM)
            for sign in (-1,1):
                w=(i%4)*32+124
                s.column(p,y+sign*(R-w/2),71,w,h=H)
        s.sound((x+1017,y-256,210),DUCT2,.13,.781)
    elif k==3:
        # A forest of partial columns. On alternate rows the base
        # and the ceiling exchange places, leaving a different silhouette.
        for i in range(5):
            p=x+631+i*480
            for j in range(-2,3):
                v=y+j*398
                w=154+(2-abs(j))*26
                if j==0 or (i+j)%3==0:
                    if i%2==0:s.partition(p-42,v-w/2,p+42,v+w/2,h=91+i*7,cap='Oak')
                    else:s.beam(p-75,v-w/2,p+87,v+w/2,146,H)
                else:s.column(p,v,123,w,h=H)
            for j in (-1,0,1):
                s.lamp(p-243,y+j*602,H,True,.93 if i!=3 else .29)
        s.lamp(a-222,y,H,True,.685)
        s.door(a,y-608,W,119)
    elif k==4:
        # The carpet goes up to meet a low slot. The other side is a high
        # service hatch looking across the room at the only chair.
        u=x+490;v=u+1010;p=v+399;z=302
        s.floor(x,lo,u,hi)
        s.quad('Carpet',(u,lo,0),(v-u,0,z),(0,hi-lo,0),solid=True)
        for i in range(20):
            shadow(s,u+(i+.5)*50.5,y,-18,50.5,hi-lo,18+z*i/20)
        deck(s,v,lo,p,hi,z,-22)
        s.beam(p-249,lo,p,hi,z+148,H,'Gold')
        for b,c in [(lo,y-155),(y+155,hi)]:s.wall(p-249,b,p,c,z,148,skirt=False)
        s.floor(p,lo,a,hi)
        deck(s,p,y-340,p+316,y+340,153,-18)
        for i in range(3):
            s.lamp(x+315+i*508,y,H,True,1.27-i*.29,reach=1225)
            for sign in (-1,1):
                s.lamp(x+315+i*508,y+sign*507,H,True,.81,reach=1204)
        for i in range(3):
            for j in range(-2,3):
                s.lamp(p+188+485*i,y+j*390,H,False,.89,reach=1240)
        stool(s,a-485,y+d*214,0,1.1,177)
        soft(s,a-588,y+d*211)
        s.probes.append(('Aperture',p-383,y,z,0,-1300))
    else:
        # No pillars, focal point or plausible reason for the square footage.
        # A single training chair is kept at normal scale.
        for i in range(19):
            for j in range(-7,8):
                s.lamp(x+260+480*i,y+480*j,H,True,1.09,WHITE if i%7==5 else WARM,
                       size=1.23,reach=1530)
        stool(s,x+3550,y+d*138,0,a=174)
        soft(s,x+3390,y+d*143)
        s.sound((x+4440,y-961,619),DRONE,.218,.67)
        s.probes.append(('Assembly',x+2920,y,0,d*3,356))

def events(s,g):
    for center,r,point,a in s.nets:
        g.touch(center,r,136,[g.warp(point,yaw(a))],once=False,cooldown=.18)

    for volume,target,facing in s.resets:
        warp=g.warp(target,yaw(facing))
        for p,r in volume:g.touch(p,r,135,[warp],once=False,cooldown=.25)
