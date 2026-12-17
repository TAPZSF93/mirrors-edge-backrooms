"""The two ways out of each wing. The last upper exit is independent."""
from suite import *
from east import TOP,MOUTHS

JOINS={'landing':'Common ground','bridge':'Overhead crossing','split':'Half landing','court':'Interior court'}

def hand(c,x,y,X,Y,z,Z,rail=80):
    n=math.ceil(math.hypot(X-x,Y-y)/150)
    c.tube((x,y,z+rail),(X,Y,Z+rail),3,'Oak')
    for i in range(n+1):
        a=x+(X-x)*i/n;b=y+(Y-y)*i/n;h=z+(Z-z)*i/n
        c.tube((a,b,h-7),(a,b,h+rail),2.27,'Nickel')

def merge(s,x,y0,Z,sy,T,idx,kind,D,salt):
    court=kind=='court'
    tag=kind.title()+str(idx)
    H=1830 if court else Z+(379 if kind=='split' else 341)
    lo={'landing':-586,'bridge':-742,'split':-525,'court':-1190}[kind]
    hi=max(T+405,1566) if court else T+332
    c=Suite(s,tag,JOINS[kind],(x,y0,0),sy,D,max(hi,-lo),H,
            'Cloud' if court else 'Paper','Cloud' if court else 'Carpet',salt)
    c.pair=(T,Z)
    c.lo,c.hi=lo,hi
    c.slab(0,lo,D,hi)
    c.lid(0,lo,D,hi,mat='Linen' if court else 'Tile',step=20 if court else 16)
    c.wall(0,lo-27,D,lo,ends=[S])
    c.portal(0,30,0,lo,hi,*MOUTHS[idx],top=Z)
    c.portal(0,30,T,lo,hi,*TOP,base=Z)
    c.portal(D-30,D,0,lo,hi,*MOUTHS[idx])
    if not court:c.wall(0,hi,D,hi+27,ends=[N])
    c.mark('',184,0,turn=4,tilt=951)
    c.mark('High',184,T,Z,-43,-1768)
    c.mark('Back',D-146,50,0,151,1719)
    if kind=='landing':
        # A continuous carpet slope. Side walls have a strip of high windows.
        y,Y=T-169,T+169
        c.island(0,y,371,Y,Z)
        c.slope(371,1321,y,Y,Z,0)
        c.wall(30,Y,1321,Y+40)
        c.island(31,y-43,1321,y,Z+28,top='Bone')
        for a in (98,492,887,1281):
            c.wall(a-27,y-43,a+27,y,Z+28)
        c.box(30,y-43,Z+227,1321,y,H)
        c.box(30,lo,304,1051,y-44,332,'Tile')
        # The office on top of the lower ceiling can only be seen through
        # the low sill at the top of the slope.
        c.prop(CHAIR,543,-85,332,1.04,171)
        c.fill(511,112,507,.59,568)
        c.lamp(541,-71,.47,WHITE,False)
        c.wall(848,lo,1051,-168,h=304)
        c.clock(848,-301,172,W)
        c.counter(434,209,572,y-43,93)
        c.lamp(236,0,.74,z=304)
        c.lamp(743,19,.76,z=304)
        for a in (185,595,1006,1446):c.lamp(a,T,.84,WARM,True,1.13,reach=1284)
        c.light(1157,T,224,.41,WHITE)
        c.light(1454,19,251,.57,WHITE)
        c.sound(981,y,362,DUCT2,.26,.76)
    elif kind=='bridge':
        # The stair landing turns over the walking route. Walk underneath
        # the bridge or use it as a viewpoint over both corridors.
        c.island(0,T-153,201,T+153,Z,Z-36)
        c.island(201,-585,513,T+153,Z,Z-36)
        c.stair(513,1503,-585,-280,Z,0,26,'Carpet')
        hand(c,512,-286,1482,-286,Z,11)
        for a in (208,506):hand(c,a,-266,a,T-159,Z,Z)
        for b in (-391,373,T):
            c.wall(268,b-62,446,b+62,h=Z-36)
        for j in range(3):
            b=T-j*(T+360)/2
            c.lamp(357,b,.72)
        c.lamp(358,0,.44,COLD,z=Z-36)
        c.wall(767,333,919,hi)
        c.door(919,T,E,w=123,h=245)
        for a in (954,1624):
            c.lamp(a,-241,.97,WHITE,True,1.46,reach=1541)
        for b in range(337,int(hi),598):
            c.lamp(1445,b,.64,HONEY,reach=1402)
            c.light(1285,b,286,.29,WARM)
        c.sound(1375,T,181,CLOCK,.212,.671)
    elif kind=='split':
        # A broad turn onto a second flight at half height, with the
        # floor of a miniature marooned office at the same height.
        t=T-441
        c.island(0,T-152,423,T+152,Z)
        c.stair(423,893,T-152,T+152,Z,Z/2,13,'VCT')
        c.island(893,t-148,1229,T+152,Z/2,top='VCT')
        c.stair(1229,1629,t-148,t+148,Z/2,0,13,'VCT')
        c.island(1229,t+203,1711,hi,Z/2,top='Damp')
        c.prop(CHAIR,1443,T+87,Z/2,1.24,94)
        c.fill(1354,T,391)
        c.clock(1440,hi,Z/2+162,N)
        c.wall(147,lo,737,-241)
        c.counter(523,-239,711,-181,87)
        c.wall(745,T+221,823,hi)
        for a,b in ((258,T),(948,T),(1549,T+82),(1231,t),(294,0),(1298,-85)):
            c.lamp(a,b,.97,WHITE,False,1.31,reach=1269)
        c.light(1057,18,224,.37,HONEY)
        c.sound(1445,T+118,352,CLOCK,.243,.731)
    else:
        atrium(c,T,Z,lo,hi)
    # The far green sign is only used in Returns. An ordinary office
    # plate distinguishes the two earlier routes.
    c.sign(D-30,0,MOUTHS[idx][1]+31,W,66,19,'Unit')
    c.light(D-122,0,257,.35,WARM,513)
    c.done()
    return c

def blind(c,x,y,z,d,w=171,h=132):
    # A single deep frame with a tiled curtain texture, warm behind a few.
    pick=c.r.randrange(17)
    mat='Blind' if pick>2 else 'LitBlind' if pick else 'CoolBlind'
    c.s.block(*c.at(x,y,z),c.side(d),w+14,h+15,8,'Black',front=False)
    c.panel(x,y,z,d,w+13,h+14,'Black',8.2)
    c.panel(x,y,z,d,w,h,mat,9.75)
    if pick in (1,2):
        p=add(c.at(x,y,z),mul(NORMAL[c.side(d)],45))
        c.s.light(*p,.245,HONEY,(-53,38),653)

def atrium(c,T,Z,lo,hi):
    # An indoor courtyard. A little real depth behind the windows in one
    # bank makes the blank windows elsewhere much harder to read.
    m,H,D=c.mid,c.H,c.D
    c.island(0,-594,428,T+185,Z,Z-39,top='VCT',mat='Cloud')
    for b in (-491,441,T+57):
        c.wall(249,b-54,358,b+54,h=Z-39,foot='Iron')
    c.stair(428,1514,T-137,T+154,Z,0,26,'VCT')
    hand(c,443,T-129,1506,T-129,Z,3)
    hand(c,409,-574,409,T-172,Z,Z)
    c.mark('Balcony',212,min(T-159,949),Z,-33,-928)
    c.mark('Lawn',2112,-521,0,148,3791)
    c.mark('Side',531,-922,0,34,2727)
    # Four inset strips and a round central paver beneath five whole floors.
    # The circle is a panel on the floor plane, not a collision step.
    cx,cy=1547,(T-227+lo+286)*.5
    for x,X in ((582,cx-103),(cx+103,D-290)):
        for y,Y in ((lo+286,cy-103),(cy+103,T-227)):
            c.box(x,y,.09,X,Y,.88,'Fern',False,False,faces=[UP])
    c.s.quad('Medallion',c.at(cx-216,cy-216*c.k,1.54),(432,0,0),(0,432,0))
    for n in range(5):
        z=197+n*337
        for i in range(6):
            x=299+i*437
            blind(c,x,lo,z,S)
            if n!=1:blind(c,x,hi,z,N)
        for i in range(6):
            b=lo+(hi-lo)*(i+.5)/6
            if n>0 or abs(b)>232:blind(c,D-30,b,z,W)
            if n and (n!=1 or abs(b-T)>237):blind(c,30,b,z,E)
    # A real, lit row of inaccessible offices. Each room is visible through
    # just one aperture. The ceiling lights are visible from ground level.
    c.wall(0,hi,D,hi+42,h=465)
    c.box(0,hi,603,D,hi+42,H)
    c.slab(0,hi+42,D,hi+585,465,mat='Damp')
    c.lid(0,hi+42,D,hi+585,776)
    c.wall(0,hi+585,D,hi+615,465,776,mat='Oat',ends=[N])
    for i in range(7):
        x=299+i*437
        a=0 if i==0 else x-437+86
        b=D if i==6 else x-86
        c.wall(a,hi,b,hi+42,465,603,mat='Cloud')
        k=min(D-30,max(0,x-218))
        c.wall(k,hi+42,k+30,hi+585,465,776,mat='Paper')
        if i==6:break
        for j in (-1,1):
            c.box(x+j*86-4,hi-5,461,x+j*86+4,hi+43,607,'Black',False)
            c.box(x-84,hi-5,534+j*69-4,x+84,hi+43,534+j*69+4,'Black',False)
        c.lamp(x,hi+262,(.8,.13,.52,.92,0,.19)[i],MOON if i in (0,2) else HONEY)
        if i in (1,3,5):
            c.door(x,hi+585,N,465,'Oak',number=False)
        elif i==2:c.clock(x,hi+585,568,N,38)
    for x in (535,m,2265):
        for y in (lo+404,hi-398):c.light(x,y,1401,1.35,MOON,1864,(-196,164))
        c.light(x,lo+741,619,.93,COLD,1553,(-108,127))
    for y in (418,T+11):
        c.light(669,y,760,.883,WHITE,1480,(-88,128))
        c.light(D-611,y,546,.96,WARM,1564,(-96,188))
    c.lamp(185,0,.33,WHITE,z=Z-39)
    c.lamp(312,T,Z*.00125,WHITE,True,1.52,reach=2192)
    c.sound(261,-435,111,FRIDGE,.29,.711)
    c.sound(m,hi-45,616,DUCT2,.235,.64)

def waiting_line(s,x,y,H,sy,salt,D):
    # Shared footprint only. Even on a seed with a mural upstairs, keep
    # the entire lower approach physically below that room and its exit.
    R=460
    c=Suite(s,'GroundLine','The night desk',(x,y,0),sy,D,R,min(308,H),'Oat','Damp',salt)
    c.frame(0,0,MOUTHS[2],MOUTHS[2])
    for a in range(408,D-285,545):
        c.counter(a-114,125,a+115,212,107,mat='Linen',cap='Oak')
        c.wall(a+101,216,a+139,R)
        c.box(a-123,127,220,a+139,R,c.H,'Oat')
        c.lamp(a,195,.29,WHITE,True,.74,z=220)
        c.sign(a,-R,168,S,87,68,'Directory')
        if a==408:
            c.prop(HANDSET,a,161,108,1.38,161)
            c.fill(a,64,156,.55)
        c.lamp(a,-156,.54 if a!=1498 else 0,WARM,False)
    c.s.screen(*c.at(D-30,0,276),W)
    c.lamp(D-184,0,.77,WHITE)
    c.sound(402,304,116,CLOCK,.236,.765)
    c.done()
    return c

def last(s,x,y,z,sy,salt,D):
    # Late-afternoon light in a blind hallway. One door burns white, just
    # like the one at the top of the stair in the other departure hall.
    r=702
    c=Suite(s,'HighLine','The missing floor',(x,y,z),sy,D,r,456,'Linen','Carpet',salt)
    c.slab(0,-r,D,r);c.lid(0,-r,D,r)
    c.portal(0,30,0,-r,r,*TOP)
    c.wall(0,-r-25,D,-r,ends=[S])
    c.wall(0,r,D,r+25,ends=[N])
    c.wall(D-45,-r,D,r,ends=[W])
    n=c.r.choice((3,4))
    for i in range(n):
        a=335+(D-1114)*i/(n-1)
        c.wall(a-59,-r,a+59,-212)
        c.sign(a,-212,218,S,84,382,'Mist','Bone')
        c.light(a,-153,137,.94,WHITE,965,(-58,83))
        c.light(a,-154,318,.847,HONEY,971,(-38,42))
    c.wall(399,179,D-739,r)
    c.clock(D-739,386,272,E,67)
    c.counter(D-341,-r,D-252,-116,98,mat='Linen')
    c.prop(CHAIR,D-561,-331,0,1.09,90)
    c.fill(D-601,-199,174,.91)
    P,B=D-45,304
    for j in (-1,1):
        s.block(*c.at(P,B+j*94,121),W,14,242,9,'Nickel')
        s.block(*c.at(P,B+j*104,121),W,4,242,14,'Bone')
    s.block(*c.at(P,B,241),W,202,12,9,'Nickel')
    s.place(*c.at(P,B,118),W,176,236,'White',9.51)
    s.screen(*c.at(P,B,269),W)
    c.light(P-58,B,167,2.4,WHITE,881,(-39,88))
    c.lamp(P-274,B,.88,WHITE,False)
    c.lamp(192,0,.61)
    c.sound(P-95,B,218,HUM,.403,.69)
    c.leave=B
    c.target=P,B
    c.mark('',153,0,0,3)
    c.mark('Door',P-477,B-157,0,17)
    c.mark('Front',P-290,B,0,0)
    c.mark('Exit',P-78,B,0,0)
    s.exits.append(c.at(P,B))
    c.done()
    return c
