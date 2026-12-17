"""Connect two carpet levels across an interrupted corridor, or lengthen an
ordinary break in a wider office. The poles are native TdSwingVolumes.
All spacing is measured against the retail player's movement in centimetres.
"""
from interior import *
from swing import suspend
from threshold import shadow
from ascent import deck

def shape(c,combo):
    r=random.Random(c.salt^375207)
    c.combo=combo
    if combo=='pair':
        c.lead=r.choice((335,338,340,345))
        c.tail=r.choice((333,338,340,345))
        c.hand=r.choice((236,238,241))
        c.delta=r.choice((0,0,0,6,9))
        c.pitch=r.choice((501,508,518,526,530,535))
        c.span=c.before+c.after+c.lead+c.pitch+c.tail
        c.height=max(c.height,362)
    else:
        # Long enough that a running jump through the middle misses the
        # grip. The uninterrupted side walls deliver the pawn to the rod.
        c.lead,c.hand,c.tail,c.rise=r.choice((
            (638,224,315,90),(652,227,315,97),(686,228,319,112),
            (706,223,300,78),(730,231,318,126)))
        c.near=r.choice((330,354,372,388))
        c.side=r.choice((-1,1))
        # The retail grab check has a limited reach from the pole centre.
        # Keep BOTH wallrun lines inside it. Longer poles can look correct
        # even though the runner passes right underneath their ends.
        c.width=max(c.near+330,r.choice((700,716,744,752,760)))
        c.before=max(1800,c.before)
        c.ramp=c.rise*r.choice((5,6,7))
        c.high=r.choice((1880,2060,2240))
        c.after=c.high+c.ramp+r.choice((824,1138,1440))
        c.top=c.rise+16*math.ceil((375-c.rise)/16)
        c.height=c.top+r.choice((264,312,336))
        c.span=c.before+c.after+c.lead+c.tail

def build(c,s,x,y,f,h):
    r=random.Random(c.salt+258)
    X=x+c.span
    a=x+c.before;b=a+c.lead+c.tail
    z=c.rise;p=b+c.high;q=p+c.ramp
    Z=c.top;H=c.height;d=c.side
    L=x+57;R=X-93
    u=c.near;v=u-c.width
    pocket=r.choice((254,297,347))
    outer=v-34-pocket
    def line(t):return y+d*t
    def pair(i,j):return sorted((line(i),line(j)))
    def slab(i,j,t,T,z0,z1,mat='Paper',cap='Carpet'):
        l,k=pair(t,T)
        deck(s,i,l,j,k,z1,z0,mat,cap)
    def panel(i,j,t,T,z0,z1,mat='Paper',skirt=False):
        l,k=pair(t,T)
        s.wall(i,l,j,k,z0,z1-z0,mat,skirt)
    lo,hi=pair(v,u)
    c.x,c.X,c.y,c.out_y=x,X,y,y
    c.a,c.b,c.lo,c.hi=a,b,lo,hi
    c.first=len(s.solid);c.strips=[(lo,hi,b)]
    c.mark='Line'+str(len(s.crossings))
    wall=('Oat','Paper','Paper','Gold')[c.style%4]
    rug='Damp' if c.style in (1,5) else 'Carpet'
    # The joins at both ends match the original narrow passages exactly.
    for i,j in ((x,L),(R,X)):
        s.floor(i,y-f,j,y+f,mat=rug);s.lid(i,y-f,j,y+f,h)
        for yy in (y-f-21,y+f):s.wall(i,yy,j,yy+21,h=h,mat=wall)
    for i,edge in ((L,outer),(R-33,v)):
        panel(i,i+33,edge,-f,0,H,wall,True)
        panel(i,i+33,f,u,0,H,wall,True)
        s.beam(i,y-f,i+33,y+f,h,H,wall)
    # A walkable wall on both sides. Keep moulding, doors, window ledges
    # and all decorative collision out of the contact surface.
    panel(L,R,u,u+30,-843,H,wall)
    panel(L,p,outer-29,outer,0,H,wall,True)
    panel(p,p+33,outer,v,0,H,wall)
    panel(p,R,v-34,v,0,H,wall)
    l,k=pair(outer,v)
    s.lid(L,l,p,k,H,step=16)
    s.lid(L,lo,R,hi,H,step=16)
    # The tilt of the carpet leads back into the existing maze at the
    # far end of a full-length raised hall, past the return stairs.
    slab(L,a,outer,u,-833,0,wall,rug)
    slab(b,p,outer,u,-833,z,wall,rug)
    slab(q,R,v,u,-28,0,wall,rug)
    s.quad(rug,(p,lo,z),(q-p,0,-z),(0,hi-lo,0),solid=True,step=10)
    for i in range(7):
        shadow(s,p+(i+.5)*c.ramp/7,(lo+hi)/2,-24,c.ramp/7,hi-lo,z*(6-i)/7+22)
    s.floor(a,lo,b,hi,-817,'Damp',step=24)
    # Return is a one-way walk OVER the void. The lower wall never breaks
    # between the takeoff and the raised landing. The slot above the sill
    # frames the actual swing from inside a separate strip of the maze.
    lip=a-r.choice((720,875,969))
    foot=b+1060;n=(Z-z)//16;top=foot-36*n
    mid=line((outer+v-34)*.5)
    slab(lip,top,outer,v-34,0,Z,'Paper',rug)
    panel(lip,foot,v-34,v,-842,Z+98,wall)
    panel(lip,foot,v-34,v,Z+168,H,wall)
    panel(lip,a-197,v-34,v,Z+98,Z+168,wall)
    panel(b+212,foot,v-34,v,Z+98,Z+168,wall)
    nslots=r.choice((3,4,5))
    for i in range(1,nslots):
        t=a-197+(b-a+409)*i/nslots
        panel(t-26,t+26,v-34,v,Z+98,Z+168,wall)
    slab(a-197,b+212,v-36,v+1,Z+94,Z+98,'Oak','Oak')
    # Only the stair tread tops meet the direction of travel. No teleports.
    for i in range(n):
        j=foot-36*i
        slab(j-36,j,outer,v-34,z-27,z+16*(i+1),'Bone',rug)
    c.gallery=(lip,foot,top,mid,p,q)
    # A second strip of tiled ceiling cuts low over one end. At the
    # takeoff it stops well before either arm can reach the grip.
    drop=r.choice((312,341,378))
    e=a-r.choice((405,590,729));end=b+r.choice((705,900,1050))
    soffit=[wall]*4+['Tile','Tile']
    s.beam(L,lo,e,hi,drop,H,soffit)
    s.beam(end,lo,R,hi,drop+z,H,soffit)
    # The side bay remains visible on entry and after the jump.
    s.door((L+lip)*.5,line(outer),S if d>0 else N,0,'Oak',number=False)
    s.clock(p,mid,z+177,W,'Clock2',27)
    s.outlet(p,mid+57,W,z+33)
    for key,pos in (('Step',(p-180,mid,z,180)),('Look',(a+146,mid,Z,74*d))):
        s.mark(c.mark+key,*pos)
    s.tilt[c.mark+'Look']=-2610
    if c.style in (0,2,4,7):
        s.door((a+b)*.5,line(outer),S if d>0 else N,Z,'Oak',number=False)
    else:
        s.plaque(a+313,line(outer),Z+128,S if d>0 else N,116,74,'Louvre')
    for i in range(6):
        k=lip+125+(top-lip-222)*i/5
        s.lamp(k,mid,H,True,.35 if i%3!=1 else .105,GREEN if i%2 else WARM,'Fatigue')
    s.lamp(foot+277,mid,H,True,1.24,WARM,reach=1390)
    s.lamp((lip+L)/2,mid,H,True,.58,WARM,reach=1580)
    s.lamp(foot-258,mid,H,True,.52)
    # The lights continue with the same cadence before and beyond the cut.
    tone=WHITE if c.style in (1,6) else WARM
    stride=r.choice((360,420,480))
    for i in range(-7,13):
        k=a+c.lead+i*stride
        if not L+119<k<R-150 or min(abs(k-e),abs(k-end))<94:continue
        roof=drop if k<e else (drop+z if k>end else H)
        for row,t in enumerate((u-172,v+173)):
            watts=1.29 if roof==H else .67
            if (row+i+c.style)%6==0:watts*=.18
            s.lamp(k,line(t),roof,False,watts,tone,'Fluor' if watts>.5 else 'Fatigue',reach=roof*3)
    s.light(a-140,y,H-85,.52,WARM,(70,149),1543)
    s.light(b+144,y,H-75,.65,WARM,(85,176),1503)
    s.light(q+67,y,drop+z-39,.214,WARM,(80,66),761)
    # A glimpse of offices in the slice underneath the entry carpet.
    for fac,xx,sgn in ((E,a,1),(W,b,-1)):
        for t in (-660,-323):
            if t==-660:s.door(xx,y,fac,-817,'Linen')
            else:s.plaque(xx,y,t,fac,129,59,'Louvre')
            s.light(xx+sgn*119,y,t+54,.274,GREEN,(24,102),638)
        s.block(xx,(lo+hi)/2,(0 if fac==E else z)-8,fac,c.width,14,1.3,'Iron',gain=.71)
    for k in (a-785,b+804,q+177):s.sound((k,y,drop-25),HUM,.226,.845+.16*r.random())
    s.sound(((a+b)*.5,mid,Z+147),DUCT2,.175,.783)
    s.sound(((a+b)*.5,y,-451),PIPES,.188,.776)
    c.bar=(a+c.lead,(lo+hi)*.5,c.hand)
    c.grip=c.width-10
    c.poles=(c.bar,)
    suspend(s,c.bar,c.grip,H)
    for name,i,t,k,deg in [('',a-1210,y,0,0),('Close',a-390,y,0,0),
        ('Back',b+1179,y,z,180),('Down',a-79,y,0,0),('Fall',a+143,y,-188,0),
        ('Return',x+93,y,0,0),('Other',X-83,y,0,180)]:
        s.mark(c.mark+name,i,t,k,deg)
    s.tilt[c.mark+'Down']=-4220
    s.walks.append((c.mark+' approach',[(x-48,y),(a-75,y)]))
    s.walks.append((c.mark+' exit',[(q+62,y),(X+49,y)]))
    c.last=len(s.solid)
    s.crossings.append(c)
    return X,y
