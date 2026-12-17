"""High streets, offices and service spaces above the three wings.
The long axis links the two actual maze doors. The floor beneath elevated
crossings is accessible so that a missed jump doesn't end a run.
"""
from suite import *
from threshold import arch

UPPER=Catalog()
CANE='P_Vegetation.Bamboo_01.S_Bamboo_01'

@UPPER.plan('Broadcast','The listening post',912,413,'Gold')
def post(c):
    # Lit studios behind a real continuous slot too shallow to climb through.
    # Three studios share one long desk. Each has the same empty swivel chair.
    d,r,m,h=c.D,c.R,c.mid,c.H
    a,b=m-655,m+655
    c.counter(a,156,b,211,113,cap='Oak')
    c.box(a,156,188,b,211,h)
    for i in range(4):
        x=a+(b-a)*i/3
        c.wall(x-24,156,x+24,r)
        if i==3:break
        x+=(b-a)/6
        c.lamp(x,517,.90,MOON,True,1.45)
        c.prop(DESK,x,558,0,.91,180,material=DESK_PAINT)
        c.prop(MONITOR,x,542,80,.97,180)
        c.prop(CASTER,x,372,0,.89,(0,24,-14)[i])
        c.fill(x,421,231,.67,545,(185,222,255))
        c.clock(x,r,204,N,26)
        c.sign(x,156,219,N,66,16,'Unit')
    c.wall(m-257,-r,m+272,-293)
    c.door(m,-293,S,mat='Linen')
    for x in (a-102,b+102):
        c.lamp(x,-137,.54)
    c.lamp(m,-119,.227,WARM,True)
    c.sound(m,399,137,ELECTRIC,.25,.867)
    c.mark('Slot',m-521,-167,0,55,-122)

@UPPER.plan('Canal','The high tide line',802,546,'Oat','Damp')
def rafts(c):
    d,r,m=c.D,c.R,c.mid
    # Broken platforms from one end of the room to the other with aquamarine
    # overflow marks at catwalk height, including across the sealed doors.
    for i in range(5):
        x=365+i*(d-730)/4
        y=(-120,-88,42,162,135)[i]
        z=(75,142,176,142,75)[i]
        c.island(x-89,y-103,x+89,y+103,z,top='Carpet',mat='Linen')
        c.box(x-92,y-106,z-18,x+92,y+106,z-10,'Iron',False,False,faces=HD)
        c.lamp(x,y,.87,COLD,False,1.11)
    for j in (-1,1):
        y=j*r;face=N if j>0 else S
        for i in (-1,1):c.door(m+i*394,y,face,mat='Cloud')
        c.panel(m,y,182,face,d-62,8,'Iron',off=10)
        c.counter(m-108,min(y,j*331),m+108,max(y,j*331),175,mat='Cloud')
        c.light(m,j*493,373,.67,GREEN)
    c.sound(m,-r+36,70,PIPES,.22,.61)
    c.mark('Aisle',190,-110,0,7,-88)

@UPPER.plan('Fold','Concertina',686,467,'Linen','Carpet')
def fold(c):
    # Suspended acoustic fins descend almost to the floor. Two sidesteps
    # keep an upright route around the low slot down the middle.
    r,m,h=c.R,c.mid,c.H
    for i in range(-4,5):
        x=m+i*153;d=1 if i>1 else -1
        z=127+abs(i)*47
        y,Y=sorted((d*r,-d*163))
        c.box(x-42,y,z,x+42,Y,h,'Oat')
        c.box(x-43,y,z-3,x+43,Y,z,'Bone',False)
        c.lamp(x,d*268,.245 if i!=1 else 0,WHITE,False,.91,z=z-3)
        if i%2==0:c.lamp(x,-d*388,.72,WARM,False)
    c.lamp(188,0,.61);c.lamp(c.D-188,0,.61)
    c.sound(m-50,74,189,DUCT,.23,.79)
    c.mark('Pleat',m-757,221,0,8,989)

@UPPER.plan('Static','Ceiling reception',958,447,'Paper','Carpet')
def static(c):
    m,r,h=c.mid,c.R,c.H
    # Copy an entire waiting room, including the queue rail, onto the lid.
    # A single chair misses its reflection by one complete row.
    c.counter(m+478,-372,m+567,401,99,cap='Oak')
    c.box(m+478,-372,h-99,m+567,401,h,'Paper')
    c.box(m+476,-374,h-101,m+569,403,h-95,'Oak')
    c.prop(HANDSET,m+522,83,99,1.23,57)
    for i in (-1,0,1):
        x=m-173+i*195
        c.fill(x,-239,203,.73,667)
        c.fill(x,266,257,.71,687)
        for j in (-2,-1,0,1,2):
            y=j*112
            c.seat(x,y,h-111,1,-90,True,False)
            if i==0 and j==1:
                c.seat(x,534,0,1,79)
            elif j!=0:c.seat(x,y,0,1,-90)
    for j in (-1,1):
        c.wall(m-113,j*623-68,m+28,j*623+68)
        c.clock(m-113,j*623,211,W,35)
        for i in (-1,1):c.lamp(m+i*483,j*568,.91,WHITE,False)
    for x in (173,m-489,m+307,c.D-168):c.lamp(x,0,.49,turn=False)
    c.sound(m+482,81,122,CLOCK,.25,.738)
    c.mark('Above',m-799,-342,0,19,2396)

@UPPER.plan('Train','The carpet line',877,428,'Cloud','VCT')
def train(c):
    m,r,h=c.mid,c.R,c.H
    # A disconnected strip of subway, still inside a furnished office.
    # Both carpet platforms have ramps at their ends. Tracks go into the wall.
    for j in (-1,1):
        y,Y=sorted([j*112,j*r])
        c.island(m-409,y,m+409,Y,83,top='Damp')
        for a,b,t,u in ((m-640,m-409,0,83),(m+409,m+640,83,0)):
            c.slope(a,b,y,Y,t,u,'Damp')
            # Keep the sloping fascia entirely inside the floor sandwich.
            # Short vertical boards meet the lip behind its overhang.
            for i in range(1,10):
                x=a+(b-a)*(i if u>t else 9-i)/10
                c.box(x,y,0,x+(b-a)/10,Y,8.3*i,'Iron',faces=[S,N])
            c.s.quad('Iron',c.at(a if j*c.k>0 else b,j*112,t if j*c.k>0 else u),
                     (0,0,-11),((b-a)*j*c.k,0,(u-t)*j*c.k),solid=True)
        c.box(m-407,j*126-8,83,m+407,j*126+8,84,'Bone',False)
        c.box(m-648,j*72-4,1,m+648,j*72+4,12,'Nickel')
        for x in (m-248,m+248):
            c.prop(BENCH,x,j*577,83,1.41,180 if j>0 else 0)
            c.fill(x,j*429,246,.71,628)
            c.lamp(x,j*398,.91,WHITE)
        c.prop(TRANSIT,m,j*351,h-12,.92,0 if j<0 else 180,False)
        c.wall(m-54,j*689-51,m+54,j*689+51,83)
        c.clock(m-54,j*689,255,W)
    c.box(m-649,-111,.08,m+649,111,2,'Rubber',False)
    for i in range(-6,7):c.box(m+i*96-12,-93,2,m+i*96+12,93,6,'Iron',False)
    for x in (170,m-511,m,m+511,c.D-170):c.lamp(x,0,.59,GREEN)
    c.sound(m,-80,9,PIPE2,.23,.73)
    c.mark('Station',m-769,26,0,7,111)

@UPPER.plan('Cars','Out of service',814,462,'Oat','VCT')
def car(c):
    m,r,h=c.mid,c.R,c.H
    # Lift interiors stranded far from the shafts. Walk through the cars
    # left ajar or take the two lobbies around the outside.
    for i in (-1,1):
        x=m+i*397
        y=i*125
        c.wall(x-211,y-236,x+211,y-203,mat='Nickel',foot='Iron')
        c.wall(x-211,y+203,x+211,y+236,mat='Nickel',foot='Iron')
        c.box(x-215,y-203,264,x+215,y+203,h,'Nickel')
        c.box(x-213,y-203,.02,x+213,y+203,.95,'Iron',False,False,faces=[UP])
        for j in (-1,1):
            a=x+j*196;d=W if j<0 else E
            c.box(a-15,y-205,0,a+15,y-108,264,'Iron')
            c.box(a-15,y+92,0,a+15,y+205,264,'Iron')
            c.box(a-15,y-108,222,a+15,y+92,264,'Iron')
            c.sign(a+j*15,y+137,127,d,23,37,'LiftPanel')
            c.sign(a+j*15,y,241,d,83,17,'Dial')
        c.sign(x,y+203,114,N,39,99,'LiftPanel')
        c.lamp(x,y,.7,WHITE,False,1,z=264)
        c.lamp(x,-i*471,.51)
        c.sound(x,y,173,DRONE,.23,.631+i*.05)
        c.door(m-i*318,i*r,N if i>0 else S,mat='Nickel')
    for x in (175,m,c.D-175):c.lamp(x,0,.91,WARM,False)
    c.mark('Lift',m-849,-180,0,8)

@UPPER.plan('Bank','Borrowed light',944,666,'Linen','Carpet')
def bank(c):
    # Daylight from a bank of tall, deep, frosted windows. From the far
    # end every one of them is eclipsed by a solid fin.
    m,r,h=c.mid,c.R,c.H
    for i in range(7):
        x=m+(i-3)*213
        c.wall(x-86,-r,x-38,-r+354+i*56)
        c.sign(x+39,-r,311,S,124,535,'Mist','Bone')
        c.light(x+43,-r+52,232,1.52,MOON,1173,(-62,68))
        c.light(x+43,-r+61,477,1.12,COLD,1231,(-59,52))
    c.wall(m-529,225,m-408,r)
    c.wall(m+413,188,m+533,r)
    c.counter(m-408,518,m+413,637,73,cap='Bone')
    c.seat(m+42,359,0,1.24,180)
    c.fill(m,305,194,.88,765,(213,233,255))
    for x in (206,m,c.D-206):c.lamp(x,36,.42,WARM,False)
    c.sound(m,-r+261,132,DUCT2,.29,.66)
    c.mark('Flare',m-793,123,0,-33,1362)

@UPPER.plan('Choir','The closed recital',1020,595,'Paper')
def choir(c):
    m,r,D=c.mid,c.R,c.D
    # A terraced hall with an empty little stage and no screen.
    c.island(m-481,-r,m+481,-r+352,76,top='Oak',mat='Oak')
    c.seat(m,-r+168,76,1.05)
    c.fill(m,-r+264,243,.84,611)
    for i in range(6):
        z=(i+1)*41
        y=161+i*(r-161)/6
        c.island(m-570,y,m+570,y+(r-161)/6,z,top='Damp')
        if i%2:
            for j in (-1,0,1):
                x=m+j*373
                c.prop(BENCH,x,y+82,z,.96,180)
                c.fill(x,y-20,z+124,.36,477)
    for j in (-1,1):
        x=m+j*626
        c.wall(x-47,-r,x+47,-r+414)
        c.box(x-47,-r+414,338,x+47,r,c.H)
        c.lamp(x,-57,.45,turn=False,z=338)
        c.lamp(x,526,.45,turn=False,z=338)
    for i in (-1,0,1):
        c.lamp(m+i*296,-r+337,1.3,HONEY,False,reach=1350)
        c.lamp(m+i*371,r-201,.31,WARM)
    c.sound(m,r-36,311,CREAK,.27,.85)
    c.mark('Seat',m+70,r-346,164,-93,-1613)

@UPPER.plan('Cane','Bamboo switchback',1143,733,'Cloud','VCT')
def cane(c):
    m,r=c.mid,c.R
    for j in (-1,1):
        x=m+j*424
        y,Y=sorted([j*286,j*r])
        c.counter(x-244,y,x+244,Y,65,mat='Cloud',cap='Bone')
        for i in range(3):
            b=j*(462+i*232)
            c.box(x-192,b-103,65,x+192,b+103,66,'Damp',False)
            c.prop(CANE,x,b,65,(.72,.926,.81)[i],i*31,False,
                   material=['P_Vegetation.Bamboo_01.M_Bamboo_01'+t for t in ('_Concrete','','_Foliage')])
            c.fill(x-22,b-j*134,366,.152,636,(203,235,208))
            shadow(c.s,*c.at(x,b,66),84,84,57)
            c.lamp(x,b,1.35,SICK,True,1.55,reach=1396)
        c.counter(m-84,-r if j<0 else 312,m+84,-312 if j<0 else r,148,mat='Linen',cap='Oak')
        c.light(m+j*203,0,366,.85,WHITE,951)
        c.wall(x-78,-r if j>0 else 171,x+78,-171 if j>0 else r)
        c.sign(x,-171*j,167,S if j>0 else N,64,58,'Vent')
    for x in (202,m,c.D-201):c.lamp(x,0,.89,COLD,False,1.42,reach=1524)
    c.sound(m,-r+165,185,PIPES,.35,.736)
    c.mark('Leaf',m-817,-99,0,-38,2074)

@UPPER.plan('Spinner','Room temperature',790,584,'Oat','Carpet')
def fan(c):
    from machinery import ceiling,WHIR
    m,r,h=c.mid,c.R,c.H
    for i in (-1,0,1):
        x=m+i*570
        y=(192 if i else -188)
        size=1.48 if i else 1.93
        ceiling(c.s,*c.at(x,y,h),191 if i else 116,size,38*i+19,3.24 if i else 5.13)
        c.fill(x-94,y,238,.214,584)
        c.sign(x,-r,190,S,260,165,'Louvre','Bone')
        c.lamp(x,-458,1.17,WHITE,True,1.41,reach=1250)
        c.lamp(x,493,.63,GREEN,False,1.21,reach=1247)
    c.island(m-251,166,m+251,r,52,top='Carpet')
    c.prop(CHAIR,m,466,52,1.49,180)
    c.fill(m,321,215,.87)
    c.sound(m,-187,325,WHIR,.26,.739)
    c.mark('Blades',m-811,-357,0,23,2781)

@UPPER.plan('Still','Flyover',944,655,'Gold','Carpet')
def flyover(c):
    # A split-level footbridge crosses the way in. At the far end,
    # a second crossing has fallen short by a running jump.
    m,r,d=c.mid,c.R,c.D
    for j in (-1,1):
        x=m+j*497
        c.island(x-111,-r,x+111,r,292,252,top='Carpet')
        for y in (-r+86,r-86):
            c.wall(x-41,y-66,x+41,y+66,h=252)
        c.lamp(x,0,.35,WHITE,False,z=252)
        for y in (-419,419):
            c.lamp(x,y,.67,turn=False)
        c.wall(m-144,min(j*(r-311),j*236),m+144,max(j*(r-311),j*236))
    c.island(m-387,-128,m-106,128,292,252)
    c.island(m+146,-128,m+387,128,292,252)
    c.stair(m-386,m+359,-r+36,-r+233,292,0,18)
    c.stair(m-359,m+386,r-233,r-36,0,292,18)
    # Clear side aisles lead around the support wall to each flight.
    c.lamp(m,0,.68,WHITE)
    for j in (-1,1):
        c.lamp(m,j*(r-135),.76,turn=True)
        c.door(m+j*497,-r,S,z=292,number=False)
    c.sound(m,0,462,CREAK,.26,.815)
    c.mark('Above',m-495,-372,292,41,-1247)
    c.mark('Below',m-785,51,0,9,2134)

@UPPER.plan('Height','One seat left',1098,849,'Oat','Carpet')
def plinth(c):
    m,r,h=c.mid,c.R,c.H
    # A single empty place high over an otherwise empty room.
    # The bottom three shadow lines are actual steps.
    for i in range(3):
        w=391-i*67
        c.island(m-w,-w,m+w,w,17*(i+1),17*i,top='VCT',mat='Bone')
    c.island(m-153,-153,m+153,153,475,51,top='Oak',mat='Paper')
    c.seat(m,7,475,1.36,90)
    c.fill(m-143,45,638,1.,683)
    c.lamp(m,0,1.64,WHITE,False,1.26,reach=1200)
    for j in (-1,1):
        for x in (m-598,m+598):
            c.lamp(x,j*621,2.11,WARM,True,1.95,reach=1921)
            c.light(x,j*529,312,.44,WARM)
        c.door(m,j*r,N if j>0 else S,w=79,h=157,number=False)
        c.light(m,j*(r-151),236,.11,HONEY)
    c.sound(m,141,426,CLOCK,.28,.677)
    c.mark('High',m-790,46,0,-4,3438)

@UPPER.plan('Aisle','The organ pipes',826,524,'Paper','Damp')
def arcade(c):
    # Three halls change from a single broad arch to two off-centre,
    # overlapping arcades. Banks of pipes flank the two intervening bays.
    m,r,h=c.mid,c.R,c.H
    for i in (-1,0,1):
        x=m+i*487-33
        openings=[(-341,171),(249,236)] if i else [(-58,279)]
        if i==1:openings=[(-249,236),(341,171)]
        y=-r
        for b,w in openings:
            c.wall(x,y,x+66,b-w)
            arch(c.s,*c.at(x,b)[:2],w,c.z+209,c.z+h,66,'Paper')
            y=b+w
        c.wall(x,y,x+66,r)
        for d in (-1,1):
            c.lamp(x-151,d*318,.87 if i or d==1 else .12,HONEY,False,1.22,reach=1203)
    for x in (m-251,m+251):
        for j in (-1,1):
            for i in range(5):
                z=216+49*i
                u=x+(i-2)*55
                c.tube((u,j*(r-38),0),(u,j*(r-38),z),20,'Nickel',10)
                c.box(u-17,j*(r-38)-18,z-10,u+17,j*(r-38)+18,z-.15,'Black',False)
            c.light(x,j*(r-185),189,.48,WHITE)
    c.lamp(c.D-196,0,.77)
    c.sound(m,r-37,149,DUCT2,.31,.67)
    c.mark('Arches',m-818,-304,0,9,1213)

@UPPER.plan('Map','The unmarked border',873,423,'Cloud','VCT')
def maproom(c):
    # A miniature, inaccessible-looking office maze in a ring of real
    # office walls. Take it in two vaults or follow the tiny corridors.
    m,r=c.mid,c.R
    a=m-549
    for j in (-1,1):
        c.wall(m-686,j*531-44,m+686,j*531+44,mat='Paper')
        c.wall(m-35,min(j*531,j*r),m+35,max(j*531,j*r),mat='Gold')
        c.door(m+j*337,j*487,N if j>0 else S,mat='Oak',w=91,h=128,number=False)
        c.lamp(m+256*j,j*(r-138),.55)
        c.lamp(m-277*j,j*(r-138),.35)
    for x,y,X,Y in [(0,-472,32,183),(244,-211,276,477),(32,-53,127,-20),
                     (498,151,529,484),(382,122,529,151),(511,-487,544,-131),
                     (762,-236,794,184),(544,-236,627,-203),(1048,-471,1080,168),
                     (770,379,1080,412)]:
        c.counter(a+x,y,a+X,Y,88,mat='Paper',cap='Oak')
    c.clock(m,-487,251,S,74)
    for j in (-1,1):
        for i in (-1,0,1):c.lamp(m+i*513,j*257,.79,WHITE)
    c.sound(m,-399,133,CLOCK,.17,.935)
    c.mark('Low',m-737,332,0,-19,-1603)

@UPPER.plan('Midnight','The row of night doors',630,508,'Linen','Damp')
def midnight(c):
    # A narrow hotel corridor where the doors have climbed the stair
    # but the floor remains flat. The floor lamps climb with them.
    m,d,r,h=c.mid,c.D,c.R,c.H
    for j in (-1,1):
        for i in range(6):
            b=m+(i-2.5)*246
            y=j*(r-36-61*i)
            z=(5-i if j<0 else i)*52
            c.wall(b-123,min(y,j*r),b+123,max(y,j*r))
            f=N if j>0 else S
            c.door(b,y,f,z,mat='Oak',w=114,h=208)
            c.sign(b-92,y,z+165,f,14,49,'Fatigue','Bone')
            c.light(b-92,y-j*24,z+165,.35,HONEY,559,(-9,19))
        c.lamp(m-673,j*226,.51,WARM)
    for i in (-1,0,1):c.lamp(m+i*553,0,.28 if i!=0 else .53)
    c.sound(m+437,156,294,CREAK,.28,.712)
    c.mark('Doors',m-821,14,0,-15,1309)

assert len(UPPER)==15 and len(set(v[0] for v in UPPER.values()))==15
