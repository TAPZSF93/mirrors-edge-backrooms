"""An indoor street whose addresses all lead back to the office.
The gables, stoops and pickets use the map's existing structural finishes.
Moving through the street does not require any of the decorative meshes.
"""
from interior import *
from threshold import prop,shadow,soft
from annex import tube
from rooms import sign

ROLLUP='P_Generic.Doors.S_DoorGarage_01'
MAIL='P_Streets.Mailbox_02.S_Mailbox_02'
POT='P_Vegetation.Flowerpot_02.S_Flowerpot_02'

def joist(s,a,b,width,deep,mat):
    """Rectangular fascia, oriented in the plane of a gable."""
    u=sub(b,a)
    v=(0,deep,0)
    w=mul(unit(cross(u,v)),width)
    p=sub(a,mul(add(v,w),.5))
    for o,i,j in ((p,w,v),(add(p,u),v,w),(p,u,w),(add(p,v),w,u),(p,v,u),(add(p,w),u,v)):
        s.quad(mat,o,i,j,step=23)

def gable(s,x,y,side,half,eave,rise,length,mat):
    facing=S if side<0 else N
    # Lap siding makes the triangular end and covers the space between
    # the narrow steel fascia and the wooden door trim.
    courses=math.ceil(rise/10)
    for i in range(courses):
        w=half*(1-(i+.5)/courses)
        s.block(x,y,eave+(i+.5)*rise/courses,facing,2*w,rise/courses+.08,6.8,mat,
                off=.35 if i%2 else 0,cast=False,step=17,gain=.98 if i%2 else .89)
    s.plaque(x,y,eave+rise*.38,facing,61,33,'Louvre','Bone',9,4)
    s.block(x,y,eave,facing,2*half+52,11,13,'Bone',step=17)
    # An actual roof plane with an overhang. Its slope ends inside the
    # yellow wall, never in open sky.
    for d in (-1,1):
        h=half+30
        a=(x,y-side*37,eave+rise)
        b=(x+h*d,y-side*37,eave-rise*30/half)
        g=sub(b,a);v=(0,side*(length+37),0)
        u,w=(g,v) if d*side==1 else (v,g)
        s.quad('Rubber',a,u,w,solid=True,step=20)
        s.quad('Siding',sub(a,(0,0,8)),w,u,solid=True,step=20)
        joist(s,a,b,23,17,'Bone')
        joist(s,add(a,(0,0,12)),add(b,(0,0,12)),6,19,'Iron')
        s.box((b[0]-9,min(b[1],b[1]+v[1]),b[2]-11,b[0]+9,max(b[1],b[1]+v[1]),b[2]+8),'Bone',solid=False,step=19)
    shadow(s,x,y+side*length*.42,eave-5,half*1.08,length*.84,rise*.55)

def picket(s,x,y,side,width):
    # Both crosspieces are solid and vaultable. Narrow gap between pickets.
    for h in (31,83):
        s.box((x-width/2,y-4,h,x+width/2,y+4,h+9),'Bone',step=22)
    for j in range(0,int(width//18)+1):
        q=x-width/2+width*j/int(width//18)
        v=y-6*side
        k=103 if j%6 else 118
        s.box((q-5,v-2,8,q+5,v+2,k),'Linen',solid=False,cast=False,step=17)
        s.box((q-3.3,v-1.9,k,q+3.3,v+1.9,k+5),'Linen',solid=False,cast=False,step=19)

def building(s,r,x,y,side,width,n,garage,R):
    d=S if side<0 else N
    offset=r.choice((687,733,772)) if garage else r.choice((823,857))
    t=y+side*offset
    near,far=sorted((t,y+side*R))
    eave=r.choice((292,312,338)) if garage else 297
    half=width*.5
    mat=('Cloud','Oak','Siding','Linen')[n%4]
    # The end wall covers the back of the house. Entrances are intentionally
    # blanks, like the residential doors in the rest of the maze.
    s.wall(x-half,near,x+half,far,0,eave,mat,False,[E,W,d])
    for j in range(16,math.floor(eave),20):
        s.block(x,t,j,d,width,2.4,1.43,'Skirt',gain=.66,step=40)
    for k in (-1,1):
        s.block(x+k*(half-7),t,eave*.5,d,14,eave,10,'Bone')
    if garage:
        g=width-101;h=eave-53
        t0=t-side*14
        angle=180 if side>0 else 0
        tint='P_Generic.Doors.MI_DoorGarage_01_Blue' if n%3==0 else None
        prop(s,ROLLUP,(x+g/2*(-side),t0,9),(g/540,1.,h/600),angle,False,material=tint)
        for k in (-1,1):
            s.block(x+k*(g/2+9),t,h*.5+9,d,18,h+7,27,'Bone')
        s.block(x,t,h+19,d,g+36,20,25,'Bone')
        # A continuous inset strip of clerestory panes.
        for j in range(6):
            c=x+(j-2.5)*g/6.53
            s.block(c,t,h-37,d,g*.134,32,3,'Iron',24)
            for i in (-1,1):
                s.block(c+i*g*.031,t,h-37,d,g*.056,24,2,'Black',27)
        soft(s,x,t-side*287,193,.818,740,(255,240,212))
        gable(s,x,t,side,half,eave,r.choice((109,136,153)),far-near,mat)
    else:
        s.door(x-49,t,d,8,'Linen',104,221,number=False)
        s.plaque(x+99,t,155,d,82,103,'Louvre','Bone',7,6)
        # Shallow projecting porch with a pitched shed roof and two posts.
        edge=t-198*side
        a=(x-half-14,min(t,edge),246 if side>0 else eave)
        s.quad('Rubber',a,(width+28,0,0),(0,198,(eave-246)*side),solid=True)
        s.quad('Linen',add(a,(0,0,-9)),(0,198,(eave-246)*side),(width+28,0,0),solid=True)
        s.block(x,edge,241,d,width+28,19,11,'Bone')
        for k in (-1,1):s.column(x+k*(half-24),edge+side*22,14,14,8,235,'Linen',skirt=False)
        picket(s,x+half*.48,edge-side*41,side,half)
        if n%2:
            prop(s,MAIL,(x-half+53,edge-side*69,8),.76,-90*side,True)
        else:
            prop(s,POT,(x-half+88,edge-side*43,8),.81,-90*side,True)
        s.light(x,edge+side*42,203,.264,(1.,.745,.41),(32,36),425)
        soft(s,x,edge-side*148,207,.71,608)
        gable(s,x,t,side,half,eave,83,far-near,mat)

def avenue(room):
    s,r=room.s,room.r
    x,y,X,H,R=room.x,room.y,room.X,room.H,room.R
    length=room.length
    # The road ends at a solid wall. Turn through the narrow slot beyond
    # the last porch to get back to wallpaper and normal-height hallways.
    end=length-497
    s.box((x,y-R,-26,X,y+R,0),'Cloud',[UP],step=17,gain=.822)
    room.wall(end,-R,end+48,692)
    room.wall(end,962,end+48,R)
    a,b=sorted((room.point(0,692)[1],room.point(0,962)[1]))
    s.beam(x+end,a,x+end+48,b,237,H,'Paper')
    s.lid(x+end+48,y-R,X-39,y+R,286)
    s.lamp(X-247,y+325*room.d,286,True,.45,GREEN)
    s.lamp(X-247,y-538*room.d,286,True,.12)
    room.way((end-267,0),(end-267,820),(length-212,820),(length-212,0))
    for i in (-1,1):
        # Thin faded road lines run into the wall with the stop sign.
        s.quad('Gold',(x+213,y+i*12-4,1.34),(end-251,0,0),(0,8,0),gain=1.16)
        v,V=sorted((y+i*454,y+i*R))
        s.box((x+39,v,0,x+end-431,V,8),'Siding',[W,E,UP,N if i>0 else S],step=21)
        for j in range(1,12):
            s.quad('Iron',(x+301*j,v,8.6),(2,0,0),(0,V-v,0),step=31,gain=.57)
        # Vary lot widths and alternate the rhythm on the other side of the road.
        widths=r.choice(((674,492,657,693,502),(508,683,687,498,662),
                         (661,655,532,676,511),(686,532,676,487,662)))
        start=r.choice((196,253,298))
        for j,w in enumerate(widths):
            building(s,r,x+start+w/2,y,i,w,j+int(i>0)+room.n,w>600,R)
            start+=w+47
        # Exposed section where the facade ends, before the dogleg.
        v0=y+i*(R-34)
        s.column(x+end-476,v0,94,64,0,H,'Oat')
        tube(s,(x+end-550,v0-i*56,1),(x+end-550,v0-i*56,H),5.25,'Bone')
    sign(s,x+end-134,y,1.02,-3,room.d*2,room.n==1,power=.459)
    s.sound((x+end-191,y-45,189),DRONE,.243,.696)
    # A ceiling fan with a long, impossible drop tube. Illuminate the native
    # fixture separately so it reads against the grid far above the houses.
    u=x+1860+room.n*143
    from machinery import ceiling
    ceiling(s,u,y,H,174,1.85,11,5.13)
    soft(s,u-187,y,H-315,.362,702)
    s.sound((u,y,H-280),DUCT2,.36,.747)
    for i in range(10):
        a=220+395*i
        for j in range(-3,4):
            b=j*303
            watts=1.974 if abs(j)<2 else 1.56
            if i==8 and j>1:watts=.09
            room.lamp(a,b,watts,WARM,True,1.29,2404)
    for q in (576,1790,3120):
        s.sound((x+q,y+481,H-97),HUM,.348,.809+.005*q/100)
    room.shot(312,28,-2,2229)
    s.mark('Lane',x+1335,y-22,0,13)
    s.tilt['Lane']=1447
    s.mark('StreetEnd',x+end-409,y+124,0,177)
    s.tilt['StreetEnd']=1752
