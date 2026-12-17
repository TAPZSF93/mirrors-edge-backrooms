"""Spatial discontinuities, concourse and departure room."""
from wings import *
from checks import reach
from math import atan2,degrees

# Duplicate runs of this passage align to the same floor, light and ceiling seams.
FOLD=3360
PASSAGE=2520
CONCOURSE=3360

def transfer(s,A,B):
    H=263
    for mirror in range(2):
        x=A+mirror*FOLD;y=B
        s.group='switchback'
        s.floor(x,y-120,x+PASSAGE,y+540)
        s.lid(x,y-120,x+PASSAGE,y+540,H)
        s.wall(x,y-152,x+2040,y-120,0,H,'Paper',ends=[S])
        s.wall(x,y+120,x+1756,y+152,0,H,'Paper',ends=[N])
        s.wall(x+1756,y+120,x+1790,y+540,0,H,'Paper',ends=[E,W,N])
        s.wall(x+2040,y-152,x+2074,y+300,0,H,'Paper',ends=[W,S])
        s.wall(x+2074,y+266,x+PASSAGE,y+300,0,H,'Paper',ends=[S])
        s.wall(x+1756,y+540,x+PASSAGE,y+572,0,H,'Paper',ends=[N])
        if mirror:
            s.wall(x-32,y-120,x,y+120,0,H,'Paper',ends=[E])
            s.door(x,y,E)
            s.screen(x,y,241,E,font='ExitRev')
            s.light(x+168,y,200,.135,(.34,.74,.272),(-8,18),388,1.)
        else:
            s.wall(x+PASSAGE,y+300,x+PASSAGE+34,y+540,0,H,'Paper',ends=[W])
        for j,X in enumerate([180,600,1020,1440,1860,2280]):
            Y=y+(390 if j==5 else -30)
            s.lamp(x+X,Y,H,True,(.34,.29,.0,.265,.36,.21)[j],WHITE if j in (0,4) else WARM,'Fluor' if j in (1,4) else 'Fatigue')
            if j in (0,3):
                s.beam(x+X+160,y-120,x+X+203,y+120,225,H,'Linen')
        s.door(x+487,y-120,S,mat='Oak',high=211)
        s.plaque(x+1178,y+120,214,N,73,42,'Louvre','Nickel',2.5,1.1)
        s.outlet(x+1390,y-120,S)
        s.vent(x+1650,y+30,H,mat='Grate')
        s.clock(x+2040,y+9,189,W,'Clock2' if mirror else 'Clock',r=23)
        # Warm emergency light stays on during the transfer.
        s.light(x+1964,y+265,239,.154,(1.,.367,.082),(-14,21),428,1.)
        s.sound((x+610,y-33,H-29),HUM,.42,.834)
        s.sound((x+1402,y+50,H-29),HUM,.34,.92)
        s.sound((x+1945,y+94,213),FRIDGE,.148,.794,'hall')
        s.group=''
    s.mark('Transfer',A+179,B,0,0,'K')
    s.mark('Threshold',A+1016,B,0,0,'U')
    s.mark('Reverse',A+FOLD+891,B,0,180,'I')
    s.mark('Bend',A+FOLD+1912,B,0,89,'O')
    s.fold=(A,B)
    return A+FOLD+PASSAGE,B+420

def stairs(s,x,y,width,n,tread,rise,z=0,mat='Carpet',side='Bone',trim='Iron',reverse=False,bottom=None):
    """Flight along X. Risers are collidable. Trim and tread nosings are decorative."""
    top=z+n*rise
    bottom=bottom if bottom is not None else z-16
    for i in range(n):
        lo=(n-1-i if reverse else i)*tread+x
        a=z+i*rise
        b=a+rise
        sideMat=[side,side,side,side,mat,side]
        s.box((lo,y,bottom,lo+tread,y+width,b),sideMat,[E if reverse else W,N,S,UP],step=10)
        edge=lo+tread-5 if reverse else lo
        s.quad(trim,(edge+5,y,b+.53),(0,width,0),(-5,0,0),step=26,gain=1.1)
        if (i+1)%4==0:
            for yy in [y+14,y+width-24]:
                s.place(lo+tread if reverse else lo,yy,b-6.8,E if reverse else W,12,2,'Line',.86)
    return top

def hovel(s,x,y):
    # A carpeted drop, interrupted by the remains of an upper floor.
    first=len(s.faces)
    H=686;z=-165
    X=x+CONCOURSE;Y=y+1260;a=y-1260
    s.floor(x,a,X,Y,z,'Damp')
    s.lid(x,a,X,Y,H,'Tile')
    from branches import concourse
    drop_side,near=concourse(s,x,y,H,'Oat',36,z,'loft')
    for cx,d in ((x,E),(X,W)):
        # The opening continues into the narrower wing outside the vestibule.
        px=cx+(34 if d==E else -34)
        q=min(cx,px);r=max(cx,px)
        s.wall(q,a,r,y-117,0,H,'Paper',ends=[d,S])
        s.wall(q,y+117,r,Y,0,H,'Paper',ends=[d,N])
        s.beam(q+.37,y-117,r-.37,y+117,231,H,'Linen')
        s.plaque(px,y,266,d,52,19,'Dial','Nickel',3.4,2.7)
        for v in (-1,1):
            s.block(px,y+123*v,116,d,14,232,5,'Nickel')
        s.block(px,y,234,d,261,12,5.1,'Nickel')
        s.plaque(px,y+182,118,d,14,29,'LiftPanel','Iron',2.7,1.2)
        s.light(px+NORMAL[d][0]*93,y,282,.44,COLD,(-20,37),583)
    # The ledges on both sides provide a continuous, low-pressure route.
    for p,q in [(x,x+660),(X-660,X)]:
        s.box((p,a,z,q,Y,0),['Paper']*4+['Carpet','Paper'],[W,E,UP])
    for p in (a,Y-235):
        s.box((x+660,p,z,X-660,p+235,0),['Paper']*4+['Carpet','Paper'],[N,S,UP])
    # Long side stairs climb back to the ledge on each bank.
    stairs(s,x+660,y-945,445,11,36,15,z,reverse=True,bottom=z)
    stairs(s,X-1056,y+500,445,11,36,15,z,bottom=z)
    # Three landings at sprinting distance. Short falls lead to a second way through.
    for k,(lo,hi,width,offset,height) in enumerate([(888,1268,273,-14,0),(1508,1852,257,31,24),(2105,2480,282,-11,0)]):
        a1,b1=x+lo,y+offset-width*.5
        a2,b2=x+hi,y+offset+width*.5
        s.wall(a1,b1,a2,b2,z,height-z-9,'Paper')
        s.box((a1-2,b1-2,height-9,a2+2,b2+2,height),['Oak']*4+['Carpet','Oak'],[*HD,UP])
        s.block(a1,y+offset,height-43,W,62,9,3,'Iron')
        s.place(a1,y+offset,height-43,W,51,3.5,'Line',3.42)
        s.light(a1-21,y+offset,height-54,.093,(1.,.434,.138),(-5,12),187)
    # Tiled ring, inset gallery and the same door repeated one story too high.
    for side,yy,sgn in [(S,a,1),(N,Y,-1)]:
        s.block(x+1680,yy,304,side,CONCOURSE,54,63,'Oak',0,True,True)
        s.block(x+1680,yy,338,side,CONCOURSE,17,73,'Bone',0,True,True)
        s.block(x+1680,yy,290,side,CONCOURSE,9,67,'Iron')
        for j in range(5):
            xx=x+480+j*600
            s.door(xx,yy,side,347,mat='Oak',high=227)
            s.light(xx,yy+sgn*142,592,.642,WARM if j!=2 else COLD,(-25,32),550)
            if j%2==0:
                s.plaque(xx+142,yy,492,side,47,48,'Plate','Iron',3,1)
                s.plaque(xx,yy,143,side,180,65,'Louvre','Iron',3,1.8)
            else:
                s.door(xx,yy,side,0,mat='Oak',high=217,number=True)
        for j in range(4):
            pos=x+780+j*600
            s.column(pos,yy+sgn*69,69,75,0,H,'Oat')
        if -sgn==drop_side:
            s.plaque(X-275 if near else x+275,yy,166,side,70,52,'Directory','Nickel',3,2)
    # Tall carpeted uprights and floating banks of fixtures.
    for xx in (x+493,X-493):
        for dy in (-646,646):
            s.column(xx,y+dy,112,108,0,H,'Paper')
            s.outlet(xx-56,y+dy,W)
    for xx in (x+1180,X-1180):
        for dy in (-702,702):
            s.column(xx,y+dy,103,103,z,H-z,'Paper')
    for yy in (y-699,y+699):
        s.beam(x+40,yy-57,X-40,yy+57,588,H,'Linen')
    for xx in range(x+240,X,480):
        for dy in [-1020,-420,420,1020]:
            s.lamp(xx,y+dy+30,H,True,.78 if abs(dy)>500 else .56,WARM if dy<0 else GREEN,'Fatigue',reach=1186)
    for k,xx in enumerate([x+360,x+1020,x+1680,x+2340,x+3000]):
        s.group='row'+str(k)
        dz=372 if k%2 else 390
        for dy in (-122,122):
            s.box((xx-2,y+dy-2,dz+20,xx+2,y+dy+2,H),'Iron',HD,False,False,step=48)
        s.box((xx-56,y-164,dz,xx+56,y+164,dz+22),'Bone',[*HD,UP,DOWN],False,True,step=18)
        for dy in (-96,96):
            s.lamp(xx,y+dy,dz,False,.54,WHITE,'Fluor',size=1.32)
        s.sound((xx,y,dz-65),HUM,.25,.949+.007*k)
        s.group=''
    # Red standby glow along the two stairwells.
    for xx,yy,side in ((x+660,y-305,E),(X-660,y+305,W)):
        s.plaque(xx,yy,-53,side,64,12,'Emergency','Iron',4,2)
        s.light(xx+NORMAL[side][0]*59,yy,-33,.23,RED,(-15,11),487)
    for xx in (x+240,X-240):
        for dy in (-555,555):s.light(xx,dy+y,239,.52,WARM,(-26,26),664)
    for xx,yy,tone in [(x+1680,a+100,DUCT),(x+1300,Y-400,CREAK),(x+2290,y-150,PIPE2)]:
        s.sound((xx,yy,100),tone,.263,.814)
    s.mark('Gallery',x+109,y,0,0,'Y')
    s.mark('Runway',x+494,y-97,0,8,'Z')
    s.mark('Pit',x+1398,y+426,z,-35,'Semicolon')
    s.mark('Ledge',x+585,y-1130,0,29,'LeftBracket')
    s.mark('Bridge',x+1665,y+11,24,13,'RightBracket')
    s.mark('GalleryEnd',X-382,y,0,177,'Backslash')
    s.concourse=(x,y)
    for face in s.faces[first:]:
        if face.group:continue
        cx,cy,cz=face.center()
        if abs(cy-y)<1050 and cz<550:
            bank=max(0,min(4,round((cx-x-360)/660)))
            face.group='row'+str(bank)
    return X,y

def departure(s,x,y):
    # An ordinary through-car lift without a visible shaft.
    h=249;w=177;t=600
    s.lid(x,y-w,x+t,y+w,h,'Siding')
    s.floor(x,y-w,x+t,y+w,0,'VCT')
    for u,d in [(y-w,S),(y+w,N)]:
        s.wall(x,min(u,u-NORMAL[d][1]*26),x+t,max(u,u-NORMAL[d][1]*26),0,h,'Oak',ends=[d],foot='Nickel')
        s.block(x+t/2,u,102,d,t-8,8,9,'Nickel')
        s.block(x+t/2,u,107,d,t-8,1.8,10,'Iron')
        s.block(x+t/2,u,236,d,t-2,11,5,'Nickel')
        for k in [145,290,435]:s.block(x+k,u,120,d,2.7,225,1.2,'Iron')
    s.plaque(x+80,y-w,151,S,21,42,'LiftPanel','Nickel',4,2)
    s.plaque(x+80,y-w,196,S,24,9,'Dial','Iron',4,1)
    s.plaque(x+495,y+w,160,N,24,32,'Inspect','Iron',2,1)
    s.lamp(x+180,y-90,h,True,.369,COLD,'Neon')
    s.lamp(x+420,y+90,h,True,.294,COLD,'Neon')
    s.vent(x+330,y-90,h,'Grate')
    s.sound((x+324,y+90,h-12),FRIDGE,.244,.82)
    for X,side in ((x+38,E),(x+t-3,W)):
        for m in [-1,1]:
            s.block(X,y+145*m,116,side,64,232,7,'Nickel',solid=True)
            s.block(X,y+110*m,113,side,6,226,9,'Iron')
        s.block(X,y,238,side,355,22,8,'Iron',solid=True)
        s.place(X,y,238,side,39,13,'Dial',8.24)
        s.box((X-12,y-w,.1,X+12,y+w,.64),'Nickel',[UP],False,False)
    A=x+600;B=A+3600;Y=y+1800;a=y-1800
    H=932
    s.lid(A,a,B,Y,H,'Siding',step=18)
    s.floor(A,a,B,Y,mat='Carpet')
    s.wall(A,a,A+42,y-108,0,H,'Oat',ends=[E,S])
    s.wall(A,y+108,A+42,Y,0,H,'Oat',ends=[E,N])
    s.beam(A,y-108,A+42,y+108,226,H,'Linen')
    s.wall(A,a-42,B,a,0,H,'Oat',ends=[S])
    s.wall(A,Y,B,Y+42,0,H,'Oat',ends=[N])
    s.wall(B,a,B+43,Y,0,H,'Oat',ends=[W])
    s.screen(A+42,y,271,E,font='ExitRev')
    # Windows above eye level. The lowest banks glow with the color of a hazy sky.
    for j in range(6):
        for d in [N,S,W]:
            if d==W:xx,yy=B,a+300+j*600
            else:xx,yy=A+300+j*600,a if d==S else Y
            # A proper opening in the trim keeps the window well separated
            # from its backing at the depth precision of a long UE3 sightline.
            for sign in (-1,1):
                X,P,_=add((xx,yy,0),mul(RIGHT[d],sign*241))
                s.block(X,P,504,d,14,511,23,'Nickel')
                s.block(xx,yy,504+sign*248,d,470,14,22.8,'Nickel')
            s.place(xx,yy,504,d,476,492,'Mist',15)
            s.block(xx,yy,504,d,11,494,24,'Nickel')
            s.block(xx,yy,404,d,477,13,27,'Nickel')
            s.block(xx,yy,244,d,513,21,36,'Bone')
            p=add((xx,yy,442),mul(NORMAL[d],65))
            s.light(*p,1.62,(.653,.833,1),(-88,88),1308,1.)
            s.light(p[0],p[1],656,1.19,(.747,.91,1),(-88,88),1083,1.)
    # A final island of carpet. A narrow flight climbs away from a perfectly flat room.
    for i in range(1,6):
        for j in range(-2,3):
            if not j:continue
            cx=A+600*i;cy=y+j*600
            s.column(cx,cy,119,119,h=H,mat='Linen',foot='Nickel')
            s.column(cx,cy,143,143,h=47,mat='Linen',foot='Nickel')
            s.box((cx-72,cy-72,46,cx+72,cy+72,51),'Bone',[*HD,UP])
            s.beam(cx-83,cy-83,cx+83,cy+83,H-139,H,'Linen')
            if i%2 and j<0:s.outlet(cx-59.5,cy,W,z=87)
    for i in range(6):
        for j in range(-3,3):
            cx=A+300+i*600;cy=y+300+j*600
            s.lamp(cx,cy+30,H,True,1.738,WHITE,'Fluor',reach=1664,size=1.98)
    # One low floating fixture draws the eye into the central aisle.
    for xx in (A+419,B-359):
        for sign in (-1,1):
            yy=y+sign*129
            s.box((xx-1.3,yy-1.3,312,xx+1.3,yy+1.3,H),'Iron',HD,False,False,step=39)
        s.box((xx-46,y-149,292,xx+46,y+149,313),'Linen',solid=False)
        for yy in (y-62,y+62):
            s.lamp(xx,yy,292,False,.658,COLD,'Neon')
    floor=A+1124;w=282
    high=stairs(s,floor,y-w/2,w,18,37,16,0,'Carpet','Oat','Bone',bottom=-4)
    landing=floor+18*37;portal=landing+312
    s.box((landing,y-w/2,0,portal+62,y+w/2,high),['Oat']*4+['Carpet','Oat'],[E,N,S,UP])
    s.box((portal,y-122,high,portal+30,y+122,high+307),'Linen')
    for m in [-1,1]:
        s.block(portal,y+94*m,high+121,W,14,242,9,'Nickel')
        s.block(portal,y+104*m,high+121,W,4,242,14,'Bone')
    s.block(portal,y,high+241,W,202,12,9,'Nickel')
    s.place(portal,y,high+118,W,176,236,'White',9.51)
    s.screen(portal,y,high+269,W)
    s.light(portal-46,y,high+162,2.4,(.98,1.,.795),(-34,79),788,1.)
    s.light(portal-212,y,high+313,1.163,WHITE,(-68,79),873,1.)
    s.light(floor+104,y,high+182,1.418,WARM,(-39,107),1094,1.)
    s.light(portal+82,y,high+211,.82,COLD,(-55,70),540,1.)
    s.door(portal+30,y,E,high,'Oak',101,218,True,True)
    s.sound((portal-50,y,high+211),HUM,.436,.69)
    s.sound((A+619,y-466,151),DUCT2,.235,.832)
    s.departure=(portal,y,high)
    s.mark('Car',x+159,y,0,0,'One')
    s.mark('Day',A+153,y,0,0,'Two')
    s.mark('Flight',floor-213,y+75,0,-4,'Three')
    s.mark('Doorway',landing+68,y,high,0,'Four')
    s.mark('Exit',portal-78,y,high,0,'Five')
    s.mark('Rear',B-429,y+238,0,190,'Six')
    s.mark('Oblique',A+654,y+915,0,-35,'Seven')
    s.mark('Return',A+842,y+124,0,189,'Eight')
    return B,y
