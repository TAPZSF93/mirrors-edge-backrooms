"""Lateral routes. Room walls are cut when the room is built. The old
through-route is never replaced. +y points out of the host, on either side.
"""
from suite import *
from bore import ring
from misplaced import leak,KINDS,stranded,AC,AERIAL,POLE,WIRE,VENT,FLAG
from threshold import signature

def configure(s):
    s.routes=[];s.sides={};s.falls=[];s.openings=[];s.stranded=[]
    s.spill=random.Random(883982+52613*s.seed).sample(KINDS,len(KINDS))
    # A bank of powered impellers is occasional, not a mandatory interlude.
    u=signature(s.seed)
    s.fan_floor=((u>>17)&1) if (u>>25)%5==2 else None
    s.short=(u>>12)&1
    if s.acts[s.short]=='couches':s.short^=1
    s.second_drop=(u>>18)%7<3
    s.fan_room=None;s.links14=[]

def annex(s,name,x,y,d,D,H,mat,seed):
    return Suite(s,name,name,(x,y,0),d,D,0,H,mat,'Carpet',seed)

def mouth(c,x,style='low',level=0,f=None):
    # The third coordinate is always the playable walking surface at the
    # throat. A jump-up has a full landing behind the lip for the pull-up.
    if style=='high':level+=c.r.choice((106,118,132))
    if style=='circle':
        f=f or min(c.r.choice((134,144,149)),(c.H-level-12)//2)
        height=2*f
    else:
        f=f or c.r.choice((99,109,116))
        height=min(c.r.choice((218,231,246)),c.H-level-10)
    assert height>=202 and x-f>=8 and x+f<=c.D-8,(c.tag,x,level,f,c.D,c.H)
    return (x,f,level,height,style)

def boundary(c,t,ports,base=0,skirt=True,cap=True):
    # Host wall at y=0, facing inward. Fill the entire lower storey even
    # when the opening itself is upstairs. Match the host's ceiling.
    H=c.H
    c.thickness=t
    c.ports=ports
    left=0
    for x,f,z,h,kind in sorted(ports):
        a,b=x-f,x+f
        assert left<a
        c.wall(left,0,a,t,base,H,ends=[N,E,W],foot='Skirt' if skirt else 'Iron')
        if z>base:c.box(a,0,base,b,t,z,[c.wallmat]*4+[c.rug,c.wallmat],faces=[N,S,UP])
        else:c.slab(a,0,b,t,z)
        # Close the back of the lintel above the host when the ceiling rises.
        if cap:c.box(a,t-9,H,b,t,max(1321,H+40),c.wallmat,faces=[S])
        if kind=='circle':
            assert h>=247
            ring(c.s,1,min(c.at(x,0)[1],c.at(x,t)[1]),c.x+x,c.z+z,t,H-z,f,c.wallmat,'Linen',0,'Bone')
        else:c.box(a,0,z+h,b,t,H,c.wallmat,faces=[N,S,DOWN])
        distance=113 if c.tag.startswith('Joint') or c.D==398 else 232 if not cap else 301
        c.mark('Mouth'+str(len(c.s.openings)),x,-distance,0 if kind=='high' else z,90,147 if kind!='high' else 1540)
        c.s.openings.append((c.tag,c.at(x,0,z),c.k,t,f,h,kind))
        left=b
    c.wall(left,0,c.D,t,base,H,ends=[N,W])

def register(c,kind):
    c.stop=len(c.s.solid);c.last=len(c.s.props)
    c.form=kind
    c.s.routes.append(c)

def plain(c,t,A,B,return_y=None,cross_floor=False):
    """Bridge around an occupied room. May descend back to ground level
    beside the next corridor, or connect two storeys of the same court."""
    a,f,z,_,_=A;b,g,Z,_,_=B
    x,X=a-f,b+g
    p,P=a+f,b-g
    y=t if return_y is None else return_y
    r=c.r
    assert p<P
    variant=r.randrange(4)
    L=r.choice((436,588,781,1060))
    w=r.choice((363,458,647,810)) if P-p>700 else 396
    Q=L+w
    H=max(z,Z)+r.choice((317,346,393))
    c.R=Q
    c.H=H
    ha,hb=(z+263,Z+263) if cross_floor else (H,H)
    c.wall(x-24,t,x,L,z,ha,ends=[E])
    c.wall(x-24,L,x,Q,z,H,ends=[E])
    c.wall(p,t,p+24,L,z,ha,ends=[W])
    c.wall(P-24,y,P,L,Z,hb,ends=[E])
    c.wall(X,y,X+24,L,Z,hb,ends=[W])
    c.wall(X,L,X+24,Q,Z,H,ends=[W])
    if ha<H:c.box(x,L-27,ha,p,L,H,faces=[S])
    if hb<H:c.box(P,L-27,hb,X,L,H,faces=[S])
    c.slab(x,t,p,Q,z)
    c.slab(P,y,X,Q,Z)
    c.lid(x,t,p,L,ha)
    c.lid(P,y,X,L,hb)
    c.lid(x,L,X,Q)
    c.wall(p,L-27,P,L,min(z,Z),H,ends=[S])
    c.wall(x,Q,X,Q+27,min(z,Z),H,ends=[N])
    length=P-p
    center=L+w*.5
    if Z!=z:
        assert length>2*abs(z-Z)
        c.slope(p,P,L,Q,z,Z)
    else:
        c.slab(p,L,P,Q,z)
        if length>1005:
            if variant==0 and w>401:
                for i,d in enumerate((1,-1,1)):
                    xx=p+length*(i+1)/4
                    c.wall(xx-37,L if d>0 else center-36,xx+37,center+36 if d>0 else Q)
            elif variant==1:
                c.portal(p+length*.47,p+length*.47+66,center,L,Q,107,228)
            elif variant==2:
                c.counter(p+169,L,p+263,Q-127,91)
                c.counter(P-264,L+127,P-169,Q,102)
            else:
                c.door((p+P)/2,L,S,0,'Oak',number=False)
                c.clock((p+P)/2,Q,164,N)
    left=math.ceil((L-t)/557)
    for i in range(left):c.lamp(a,t+(L-t)*(i+.5)/left,.49,WHITE,False,z=ha,reach=(ha-z)*2.91)
    for i in range(max(1,math.ceil((L-y)/556))):
        c.lamp(b,y+(L-y)*(i+.5)/math.ceil((L-y)/556),.55 if i%2==0 else .31,WARM,False,z=hb,reach=(hb-Z)*3.05)
    n=max(2,math.ceil((X-x)/493))
    for i in range(n):
        u=x+(X-x)*(i+.5)/n
        c.lamp(u,center,.75 if i!=n//2 else .284,GREEN if i==n//2 else WARM,z=H,reach=H*3.)
    if Z!=z and abs(Z-z)>200:
        c.light(a,center,z+225,.48,WARM,759)
        c.light(b,center,Z+225,.48,WARM,759)
    if Z==z==0 and length>=896 and w>=441 and (variant==3 or length<=1005):
        leak(c,p+.29*length,1,c.s.spill[2])
    c.mark('Bend',a,center,z,0,-405)
    c.sound(b,L-58,Z+181,DUCT,.18,r.uniform(.69,.88))
    c.bypass=(a,b,z,Z,center,t,y)
    register(c,'link' if cross_floor else 'shortcut' if return_y is not None else 'wrap')

def closed(c,t,A):
    # The light at the bend belongs to an ordinary wall. In the long
    # version the last few feet are obscured by a divider.
    a,f,z,h,_=A
    r=c.r
    p=a-f;q=a+f
    L=r.choice((514,658,961,1251))
    b=min(c.D-48,p+r.choice((1048,1337,1778)))
    if b-q<488: # the far corner, as in the indoor street
        p,q=a-f,a+f
        x,X=62,q
    else:x,X=p,b
    w=r.choice((391,549,671))
    Q=L+w;H=z+r.choice((298,332,386))
    c.H=H;c.R=Q
    c.slab(p,t,q,L,z);c.lid(p,t,q,L)
    c.wall(p-28,t,p,L,z,H,ends=[E])
    c.wall(q,t,q+28,L,z,H,ends=[W])
    if x<p:c.wall(x,L-27,p,L,z,H,ends=[S])
    if q<X:c.wall(q,L-27,X,L,z,H,ends=[S])
    c.slab(x,L,X,Q,z);c.lid(x,L,X,Q)
    c.wall(x-27,L,x,Q,z,H,ends=[E])
    c.wall(X,L,X+27,Q,z,H,ends=[W])
    c.wall(x,Q,X,Q+26,z,H,ends=[N])
    mid=L+w*.5
    c.lamp(a,t+(L-t)*.28,.54,WARM,False)
    if L>752:c.lamp(a,L-202,.281,WHITE,False)
    for i in range(math.ceil((X-x)/456)):
        u=x+(i+.5)*(X-x)/math.ceil((X-x)/456)
        c.lamp(u,mid,.57 if i else .42,SICK if i%3==2 else WARM)
    sign=1 if q<X else -1
    if X-x>945 and r.randrange(2):
        h=a+(X-x)*.44*sign
        c.wall(h-38,L,h+38,Q-247,z,H)
    far=(X-223 if q<X else x+223)
    if z==0:leak(c,far,1,c.s.spill[0])
    else:
        stranded(c,FLAG,far,Q-53,z+133,.837,25,-22,7)
        c.fill(far,Q-253,z+183)
    if r.randrange(2):
        c.clock(X if q<X else x,L+142,z+182,W if q<X else E,26)
        c.sound(far,mid,z+135,CLOCK,.22,.81)
    else:c.sound(far,mid,z+135,CREAK,.21,.85)
    c.mark('End',a,mid,z,0 if q<X else 180)
    c.blind=(a,t,L,mid,z,far)
    register(c,'blind')

def fallfield(c,x,y,X,Y,z,safe,angle):
    # Small coverage discs stay outside the host and cannot steal a fall
    # from a neighbouring room or return the player onto the wrong storey.
    nx=max(1,math.ceil((X-x)/712));ny=max(1,math.ceil((Y-y)/712))
    dx=(X-x)/nx;dy=(Y-y)/ny
    radius=math.hypot(dx,dy)*.5+23
    disks=[(c.at(x+(i+.5)*dx,y+(j+.5)*dy,z-390),radius)
            for i in range(nx) for j in range(ny)]
    c.s.falls.append((disks,c.at(safe[0],safe[1],safe[2]+96),c.k*angle))

def drop(c,t,A,large=True):
    """A broken gallery with a generous reverse line. The view beyond its
    last landing is of other galleries across an unbridgeable void."""
    r=c.r
    a,f,z,_,_=A
    v=r.randrange(4)
    # Leave both walls clean and straight along the flight. Small gaps
    # can be done standing. Longer ones have a full sprint approach.
    pattern=(((283,427,0),(329,471,0)),((248,429,46),(268,471,0),(301,366,0)),
             ((384,593,0),(272,414,37)),((257,491,25),(327,534,32),(258,402,0)))[v]
    H=z+416
    x,X=a-f,a+f
    p=r.choice((712,826,930));u=p
    U=p+sum(g+w for g,w,_ in pattern)
    L=U+264
    deep=z-1190
    c.wall(x-30,t,x,L,deep,H,ends=[E])
    c.wall(X,t,X+30,L,deep,H,ends=[W])
    c.lid(x,t,X,L,H)
    c.island(x,t,X,p,z,deep)
    c.lamp(a,329,.77,WARM,False,z=H)
    if v in (1,3):
        c.counter(x,369,X,448,z+79,z)
    c.jumps=[]
    for j,(g,w,dh) in enumerate(pattern):
        c.slab(x,u,X,u+g,deep,'Black')
        left,right=x,X
        if j<len(pattern)-1 and v==3:
            if j%2:left+=65
            else:right-=65
            c.slab(x,u+g,X,u+g+w,deep,'Black')
        height=z+dh
        c.island(left,u+g,right,u+g+w,height,deep)
        c.lamp(a,u+g+w*.34,.64 if j!=1 else .34,WHITE if v<2 else WARM,False,z=H)
        c.jumps.append((a,u,u+g,w,height))
        u+=g+w
    c.island(x,u,X,L,z,deep)
    c.light(a,699,z+282,.43,WHITE,638)
    c.sound(a,p+274,z-135,DUCT2,.288,.754)
    fallfield(c,x,p,X,U,z,(a,253,z),90)
    # The corridor walls end at the cut. Leave a narrow strip along the
    # near side so the player can walk right up to it and look both ways.
    width=c.D-2*48
    lo=48;hi=c.D-48
    lip=L+r.choice((342,445,546))
    far=lip+r.choice((2248,2686,3084,3567))
    top=z+(r.choice((876,1033,1176)) if large else r.choice((458,512,729)))
    pit=z-r.choice((4756,5493,6026))
    c.H=top
    for bottom,edge,finish in ((pit,z-2280,'Black'),(z-2280,z-1488,'Rubber'),(z-1488,top,'Gold')):
        c.box(lo-29,L,bottom,lo,far,edge,finish,faces=[E],step=35)
        c.box(hi,L,bottom,hi+29,far,edge,finish,faces=[W],step=35)
        if large or edge!=top:
            c.box(lo,far,bottom,hi,far+29,edge,finish if finish!='Gold' else 'Paper',faces=[N],step=31)
    c.box(lo,L-28,pit,x,L,top,'Oat',faces=[S],step=26)
    c.box(X,L-28,pit,hi,L,top,'Oat',faces=[S],step=26)
    c.box(x,L-28,H,X,L,top,'Oat',faces=[S],step=26)
    c.island(lo,L,hi,lip,z,pit,'Carpet','Paper')
    c.slab(lo,lip,hi,far,pit,'Black',step=54)
    c.lid(lo,L,hi,far,top,step=32)
    # A whole service floor on the other wall. Repeating ledges fall away
    # into darkness. A few lit bays and a chair give the gulf its scale.
    for j in range(5 if large else 0):
        k=z+116-412*j
        front=far-(362 if j%2 else 463)
        c.box(lo,front,k-36,hi,far,k,['Iron']*4+['Carpet','Linen'],step=22)
        for i in range(1,5):
            u=lo+i*width/5
            if i%2 or v==1:c.door(u,far,N,k,'Oak',number=False)
            if (j+i)%3:
                c.box(u-194,front+31,k,u-144,far,k+376,'Oat',step=22)
            if j<3 and i%2!=j%2:
                watts=(.75,.29,.109)[j]
                if j:c.lamp(u,far-184,watts,MOON if j==1 else WARM,False,z=k+376,reach=777)
                else:c.light(u,far-218,k+313,watts,WARM,717)
        if j==0:
            c.seat(c.mid+149,far-309,k,.99,93)
            c.fill(c.mid+33,far-372,k+164,.556)
    if large:
        for i in range(5):
            u=lo+(i+.5)*width/5
            c.lamp(u,far-412,1.4,WHITE,False,1.23,z=top,reach=1663)
            c.lamp(u,lip-137,1.24 if i%3!=2 else .31,WARM,False,1.28,z=top,reach=1814)
            c.light(u,L+159,z+239,.28,WARM,742)
    else:
        # The other half of this exact corridor is visible across the
        # chasm. Its lights recede to a point, well out of jump range.
        c.box(lo,far,z-1488,x,far+29,top,'Paper',faces=[E,N],step=25)
        c.box(X,far,z-1488,hi,far+29,top,'Paper',faces=[W,N],step=25)
        c.box(x,far,z-1488,X,far+29,z,'Paper',faces=[N])
        c.box(x,far,H,X,far+29,top,'Paper',faces=[N,DOWN])
        back=far+1945
        c.box(x,far-315,z-32,X,back,z,['Oat']*4+['Carpet','Linen'],step=15)
        c.wall(x-26,far+29,x,back,z,H,ends=[E])
        c.wall(X,far+29,X+26,back,z,H,ends=[W])
        c.wall(x,back,X,back+37,z,H,ends=[N])
        c.lid(x,far+29,X,back,H)
        for i in range(5):
            c.lamp(a,far+144+397*i,.846 if i!=3 else .192,WHITE,False,z=H)
        c.seat(a,far-157,z,1.12,-92)
        c.fill(a,far-281,z+143,.475)
        for i in range(6):
            u=lo+width*(i+.5)/6
            k=z-352-i*162
            c.door(u,far,N,k,'Oak',number=False)
            c.box(u-84,far-107,k-17,u+84,far,k,'Linen',step=17)
        for i in range(4):
            u=lo+(i+.5)*width/4
            c.lamp(u,L+201,.846,WARM,False,z=top,reach=1387)
            c.lamp(u,far-533,.84 if i!=1 else 0,WHITE,z=top,reach=1289)
    c.sound(c.mid,lip+169,z-226,PIPE2,.261,.56)
    c.sound(a,L+122,z+123,DRONE,.206,.814)
    # Missed jumps repeat the approach. Stepping off the final ledge
    # returns you safely to that ledge facing back toward the entrance.
    fallfield(c,lo,lip,hi,far,z,(a,L+173,z),-90)
    c.mark('Run',a,525,z,90,-1862)
    c.mark('Lip',a,L+145,z,90 if not large or abs(a-c.mid)<460 else (68 if a<c.mid else 112),-1351 if not large else -2383)
    c.mark('Void',c.mid,lip-70,z,90,-4426)
    c.abyss=(a,L,lip,far,lo,hi,z)
    register(c,'chasm')

def concourse(s,x,y,H,mat,t,base=0,which='loft'):
    # These corners are kept free on all versions of the large stair hall.
    # In the mezzanine version the second portal is upstairs.
    rng=random.Random(s.seed*81627+68)
    side=rng.choice((-1,1))
    near=rng.choice((True,False))
    gap=212
    for d in (side,-side):
        c=annex(s,'Rift' if d==side else 'Mezzanine',x,y+1260*d,d,3360,H,mat,rng.getrandbits(32))
        if d==side:
            p=gap if near else 3360-gap
            choice='circle' if which not in ('landing','loft') and rng.randrange(3)==0 else 'low'
            A=mouth(c,p,choice,f=133 if choice=='circle' else 116)
            boundary(c,t,[A],base)
            drop(c,t,A,True)
        else:
            height=320 if which=='landing' else 0
            A=mouth(c,gap,'low',f=109)
            B=mouth(c,3360-gap,'circle' if which!='loft' else 'low',height)
            boundary(c,t,[A,B],base)
            plain(c,t,A,B)
    return side,near

def stage_walls(s,x,y,D,R,H,mat,t,n,kind):
    seed=s.seed*31793+n*8513+988
    r=random.Random(seed)
    direction=r.choice((-1,1))
    linked=n==s.short
    s.sides[n]=None
    for side in (direction,-direction):
        tag=('Pass' if linked else 'Spur')+str(n) if side==direction else 'Breach'+str(n)
        c=annex(s,tag,x,y+side*R,side,D,H,mat,seed+side*27)
        if kind=='couches' or (side!=direction and not (s.second_drop and n==s.short and D>=2130)):
            c.wall(0,0,D,t,ends=[N])
            continue
        style='low'
        a=207
        if kind in ('street','elbow'):a=D-217
        if side==direction:
            if H>=345 and kind!='street' and D>1812 and r.random()<.63:style='high'
            elif H>=292 and kind!='street':style='circle'
        # Solid at the elbow blocks part of the near edge of the wall.
        if kind=='elbow':a=D-204;style='low'
        if kind=='lean':a=185
        f=132 if style=='circle' else 111
        A=mouth(c,a,style,f=f)
        boundary(c,t,[A])
        if side!=direction:drop(c,t,A,False)
        elif linked:
            s.sides[n]=(c,t,A)
        else:closed(c,t,A)

def outlet(s,n,a,b,f,h):
    side=s.sides[n]
    for sign in (1,-1):
        if side and side[0].k==sign:
            c,t,A=side
            B=(c.D+202,103,0,h,'low')
            # The inside of this opening is part of the existing passage.
            d=annex(s,'Joint'+str(n),a,b+f*sign,sign,398,h,'Paper',0)
            end=mouth(d,202,'low',f=103)
            boundary(d,32,[end])
            plain(c,t,A,B,(d.y-c.y)*sign+32)
        elif s.acts[n]=='couches' and sign==(-1 if signature(s.seed)%2 else 1):
            c=annex(s,'Spur'+str(n),a,b+f*sign,sign,398,h,'Paper',s.seed)
            A=mouth(c,196,'low',f=104)
            boundary(c,32,[A])
            # For a very narrow sofa passage continue into a blind alcove
            # occupying the free space directly alongside the host's wall.
            c.D=2170;c.x-=1772
            closed(c,32,(A[0]+1772,*A[1:]))
        else:
            q=b+(f if sign>0 else -f-32)
            s.wall(a,q,a+398,q+32,h=h)

def draft(s,x,y,n):
    if n!=s.fan_floor:return x,y
    from machinery import ceiling,WHIR
    r=random.Random(s.seed*113+195887)
    nx,ny=r.choice(((6,5),(7,5),(8,6),(7,6)))
    dx,dy=r.choice((476,523,571)),r.choice((443,486,527))
    D=nx*dx+212;R=(ny*dy+84)//2
    H=r.choice((521,572,634))
    sign=r.choice((-1,1))
    c=Suite(s,'Wind','Still air',(x,y,0),sign,D,R,H,'Paper','Carpet',s.seed)
    c.frame(0,0,(117,231),(117,231),sidewalls=False)
    c.wall(0,-R-32,D,-R,ends=[S])
    c.island(D*.5-145,-R,D*.5+127,-R+408,246,0,'Linen')
    c.counter(D*.5-445,-R+408,D*.5+127,-R+492,86)
    rail=annex(s,'Draft',x,y+sign*R,sign,D,H,'Paper',s.seed^3726)
    A=mouth(rail,235,'high')
    B=mouth(rail,D-325,'circle')
    boundary(rail,38,[A,B])
    plain(rail,38,A,B)
    size=min(dx,dy)/455
    slow=r.randrange(ny)
    dark=r.randrange(1,nx-1)
    # No light panel occupies the same bay as a suspension. A skipped
    # ceiling row lets the silhouettes stand out when seen from the door.
    for i in range(nx):
        xx=106+(i+.5)*dx
        for j in range(ny):
            yy=(j-(ny-1)*.5)*dy
            speed=5.43 if j==slow else (2.87,3.58,4.22)[(j+int(i>dark))%3]
            ceiling(s,*c.at(xx,yy,H),H-354+(j%3)*11,size,r.randrange(360),speed)
            c.fill(xx-117,yy-46,234,.17,601)
    for i in range(nx+1):
        xx=106+i*dx
        for j in range(ny-1):
            yy=(j-(ny-2)*.5)*dy
            if i==dark and j!=slow:continue
            c.lamp(xx,yy,.85 if i<nx else .48,WHITE if j==slow else WARM,False,1.13,reach=1351)
    for i,v in enumerate((.18,.51,.86)):
        c.sound(int(D*v),(-1)**i*R*.57,329,WHIR,.218,(.66,.77,.88)[i])
    c.mark('Ceiling',511,-R*.5,turn=14,tilt=3011)
    c.mark('Turn',D*.56,R-337,turn=-77,tilt=2592)
    c.mark('Rows',297,0,turn=0,tilt=1189)
    leak(c,int(D*.69),-1,s.spill[1])
    c.last=len(s.props);c.stop=len(s.solid)
    s.fan_room=c
    s.walks.append(('Still air',[(x-54,y),(x+D+63,y)]))
    return x+D,y

def events(s,g):
    for disks,target,turn in s.falls:
        reset=g.warp(target,yaw(turn))
        for pt,r in disks:g.touch(pt,r,141,[reset],once=False,cooldown=.3)
