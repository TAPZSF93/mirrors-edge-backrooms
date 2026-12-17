"""Fifteen lower-floor offices. A low lid stays continuous under the
upstairs maze. Open terrain descends into the foundation instead.
"""
from suite import *

LOWER=Catalog()
BOLLARD='P_SP07.BoatMooringBollard_01.S_BoatMooringBollard_01'
METER='P_Parkingdeck.Parkingmeter_02.S_Parkingmeter_02'
VENDOR='P_Streets.VendingMachine_01.S_VendingMachine_01'
POT='P_Vegetation.FlowerPot_04.S_FlowerPot_04'
FERN='G_Vegetation.S_BushFpot_04'

@LOWER.plan('Tide','Low water',885,335,'Linen','VCT','cut')
def tide(c):
    # A dry swimming basin. At the shallow end all the lane marks stop.
    D,R,H,M=c.D,c.R,c.H,c.mid
    a,b=368,D-368;z=-170;edge=R-221
    c.slab(0,-R,a,R)
    c.slab(b,-R,D,R)
    for y,Y in [(-R,-edge),(edge,R)]:c.island(a,y,b,Y,0,z-9,'VCT','Cloud')
    c.island(a,-edge,a+15,edge,0,z-9,'VCT','Cloud')
    c.island(b-15,-edge,b,edge,0,z-9,'VCT','Cloud')
    c.slab(a+15,-edge,b-15,edge,z,'Cloud')
    # Accessible from both ends even backwards.
    c.stair(a+15,a+335,-edge,-edge+259,0,z,10,'VCT')
    c.stair(b-335,b-15,edge-259,edge,z,0,10,'VCT')
    for j in (-1,0,1):
        y=j*185
        c.box(a+145,y-7,z,b-145,y+7,z+.7,'Iron',False,False,faces=[UP])
        for x in (a+143,b-149):
            c.box(x,y-46,z,x+6,y+46,z+.87,'Iron',False,False,faces=[UP])
        c.s.quad('Grate',c.at(M-26,y-26*c.k,z+1),(52,0,0),(0,52,0))
    for d in (-1,1):
        for x in (M-38,M+38):
            c.tube((x,d*(edge-21),z),(x,d*(edge-21),48),2.6,'Nickel')
            c.tube((x,d*(edge-21),48),(x,d*(edge+51),48),2.6,'Nickel')
            c.tube((x,d*(edge+51),48),(x,d*(edge+51),1),2.6,'Nickel')
        for h in range(-154,2,27):c.tube((M-38,d*(edge-21),h),(M+38,d*(edge-21),h),1.8,'Nickel')
    c.grid(5,3,.87,COLD,missing={(2,0),(2,1)})
    c.sound(M,0,z+35,PIPES,.36,.69)
    c.mark('Basin',a-109,-252,0,17,-3100)
    c.mark('Inside',M-308,78,z,10,1357)

@LOWER.plan('Call','Wrong number',680,334,'Oat')
def call(c):
    # The call booths on the carpet face one another across a blank column.
    m,D,R=c.mid,c.D,c.R
    c.wall(m-90,-101,m+90,101)
    for j in (-1,1):
        for i in range(3):
            x=m+(i-1)*416;y=j*(R-108)
            c.prop(BOOTH,x,y,0,.88,180 if j>0 else 0)
            shadow(c.s,*c.at(x,y,0),256,84,213)
            c.lamp(x,y-j*121,.58,COLD,True)
            c.fill(x,y-j*151,180,.58,530,(205,234,255))
        c.wall(m+j*571-24,-260 if j>0 else -R,m+j*571+24,R if j>0 else 260)
    c.prop(HANDSET,m-180,46,0,1.5,-29)
    c.fill(m-204,74,120)
    for x in (206,m-308,m+304,D-200):c.lamp(x,36,.48)
    c.sound(m-129,0,104,ELECTRIC,.24,.876)
    c.mark('Bank',m-361,-173,0,-62)

@LOWER.plan('Files','Closing time',842,327,'Paper')
def files(c):
    m,R=c.mid,c.R
    # Dense files take the shape of a book seen edge-on. Two cross-aisles.
    for i in range(-2,3):
        x=m+i*280
        d=(-1)**i
        scale=.87 if abs(i)==2 else 1.
        for j in range(5):
            y=d*(R-97-j*(128*scale+3))
            for k in (0,1):
                if k and abs(i)==2 and j>2:continue
                c.prop(FILING,x,y,k*140*scale,scale,90 if d>0 else -90)
        c.fill(x-115,d*(R-382),226,.93,597)
        shadow(c.s,*c.at(x,d*(R-339),1),57,545,249*scale)
        c.lamp(x,-d*196,.51,turn=False)
    for x in (180,c.D-180):c.lamp(x,0,.728)
    for i in (0,1,2):
        c.prop(PAPER_STACK,m-231,140+i*39,0,.9+i*.18,10*i)
    c.sound(m,R-65,144,CREAK,.22,.723)
    c.mark('Row',m-139,-375,0,93)

@LOWER.plan('Pack','Unclaimed baggage',860,345,'Oat','VCT')
def pack(c):
    R,M,H=c.R,c.mid,c.H
    # A rubber belt comes out of a small opening and disappears again.
    for j in (-1,1):
        x=M+j*376
        y,Y=sorted([j*R,-j*172])
        c.box(x-89,y,0,x+89,Y,68,'Iron')
        c.box(x-84,y,68,x+84,Y,75,'Rubber')
        for d in (-1,1):
            c.box(x+d*88-4,y,68,x+d*88+4,Y,82,'Nickel')
        for i in range(12):
            b=j*(R-32-i*74)
            c.box(x-84,b-1,75,x+84,b+1,75.4,'Iron',False,False,faces=[UP])
        c.sign(x,j*R,164,N if j>0 else S,192,184,'Dark','Nickel')
        c.box(x-112,j*R-154 if j>0 else -R,249,x+112,R if j>0 else -R+154,272,'Iron')
        c.lamp(x,j*(R-85),.51,COLD,True,z=249)
        for i in range(3):
            c.prop(CARTON,x+(i-1)*31,j*(R-169-i*146),75,1.05,13*i)
        c.fill(x-180,j*(R-302))
    c.grid(4,3,.55,WARM,missing={(2,1),(1,1)})
    c.sound(M+376,0,70,PIPE2,.195,.734)
    c.mark('Belt',M-71,184,0,27,-1712)

@LOWER.plan('Lock','Lost and found',682,337,'Gold')
def lock(c):
    # A full-size bank of lockers descends in scale around a corner.
    D,R,H=c.D,c.R,c.H
    x=246
    for i in range(11):
        k=1.09-.077*i
        x+=64*k
        c.prop(LOCKERS,x,-R+34*k,0,k,180,material=LOCKER_PAINT)
        shadow(c.s,*c.at(x,-R+34*k,0),126*k,61*k,247*k)
        if i%2==0:c.fill(x,-R+152,145,.72,535)
        x+=64*k+8
    c.counter(c.mid-436,-R+413,c.mid+430,-R+481,102)
    c.wall(c.mid-221,117,c.mid+216,R)
    c.door(c.mid,117,N,w=87,h=148,number=False)
    for j in (-1,1):c.prop(BENCH,c.mid+470*j,353,0,.84,-90*j)
    c.lamp(D-242,0,.61);c.lamp(170,0,.73)
    for i in range(5):
        c.lamp(317+i*(D-634)/4,-R+248,.69 if i!=3 else .11,GREEN)
    c.lamp(c.mid,-78,.45)
    c.sound(c.mid+268,117,93,CLOCK,.18,.774)
    c.mark('Bank',205,-R+192,0,-4)

@LOWER.plan('Off','Off air',751,351,'Oat','Damp')
def off(c):
    # One living-room island faces a wall of blank TV sets. The carpet
    # keeps going straight through the gap between the two installations.
    M,R,D=c.mid,c.R,c.D
    for i in range(5):
        x=M+(i-2)*238
        c.box(x-114,-R,22,x+114,-R+42,286,'Black')
        for j in (0,1):
            glow=(i,j) in ((0,1),(1,1),(3,0),(4,1))
            c.panel(x,-R+42,96+j*123,S,212,108,'Mist' if glow else 'Dark',1.6)
            if glow:c.light(x,-R+78,96+j*123,.52,MOON,619)
            c.panel(x+95,-R+42,37+j*123,S,3,2,'Green',2)
    for n,x in enumerate((M-307,M,M+307)):
        c.prop(SOFA,x,244,0,1.23,180 if n!=1 else 0,material=(.26,.16,.07))
        shadow(c.s,*c.at(x,244,1),253,109,83)
        c.fill(x,101,179,.66,532,(205,224,248))
    c.wall(M-261,406,M+302,R)
    c.prop(RADIO,M-122,-94,0,1.16,-22)
    for x in (216,D-216):
        c.lamp(x,0,.488)
    for i in (-1,0,1):c.lamp(M+i*429,-127,.11,MOON)
    c.sound(M,-R+126,183,ELECTRIC,.213,.71)
    c.mark('Screen',M+181,86,0,-98,-426)

@LOWER.plan('Flood','Sunken registry',915,351,'Paper','Carpet','cut')
def registry(c):
    M,R,D=c.mid,c.R,c.D
    # A continuous sunken carpet, lit desks behind the level of the floor.
    a,b=325,D-325;h=-144
    c.slab(0,-R,a,R);c.slab(b,-R,D,R)
    for y,Y in [(-R,-302),(302,R)]:
        c.box(a,y,h,b,Y,0,[c.wallmat]*4+['Carpet','Tile'])
    c.slope(a,a+393,-302,302,0,h)
    c.slope(b-393,b,-302,302,h,0)
    c.slab(a+393,-302,b-393,302,h,'Damp')
    for j in (-1,1):
        y=j*488
        for i in (-1,0,1):
            x=M+i*361
            c.prop(DESK,x,y,0,.85,180 if j<0 else 0,material=DESK_PAINT)
            c.prop(MONITOR,x,y,75,.94,180 if j<0 else 0)
            shadow(c.s,*c.at(x,y,0),201,130,72)
            c.fill(x,y-j*110,189,.82,651)
            c.lamp(x,y-j*96,.79,WHITE)
        for x in (a+48,b-48):
            c.wall(x-26,min(j*302,j*R),x+26,max(j*302,j*R))
    c.sound(M,196,-51,DUCT2,.31,.717)
    c.lamp(M,0,.43)
    c.mark('Dip',a+461,0,h,14,1638)

@LOWER.plan('Garage','Fifteen minutes',967,352,'Cloud','Carpet')
def garage(c):
    # A parking deck with carpet, meters and no car entrances.
    D,M,R=c.D,c.mid,c.R
    for j in (-1,1):
        y,Y=sorted([j*233,j*(R-15)])
        for i in range(-2,3):
            x=M+i*346
            c.box(x-4,y,.12,x+4,Y,.68,'Bone',False,False,faces=[UP])
            if i==2:continue
            c.box(x+36,min(j*(R-148),j*(R-103)),0,x+314,max(j*(R-148),j*(R-103)),22,'Nickel')
            c.prop(METER,x+159,j*(R-53),0,.98,90*j)
            shadow(c.s,*c.at(x+159,j*(R-53),1),16,16,132)
            c.fill(x+137,j*(R-288),186,.49,580)
        for x in (M-519,M+519):
            a=y if j<0 else Y-95
            c.wall(x-52,a,x+52,a+95,mat='Cloud',foot='Iron')
        c.lamp(M,j*587,.42,COLD)
    for i in range(6):c.lamp(172+(D-344)*i/5,0,.85,COLD,False,1.18)
    c.sound(M-350,-R+131,122,DUCT,.31,.615)
    c.mark('Meter',M-816,283,0,30,-1218)

@LOWER.plan('Hour','Time office',680,323)
def hour(c):
    # The trim and clock stay the same size as the jambs get smaller.
    D,R,H=c.D,c.R,c.H
    for i in range(4):
        x=413+i*(D-826)/3
        y=(1 if i%2 else -1)*(196-i*38)
        gap=276-i*42
        c.portal(x,x+62,y,-R,R,gap,260-i*13,trim='Oak')
        d=1 if y<0 else -1
        c.clock(x, y+d*(gap+119),164,W,45,'Clock' if i==2 else 'Clock2')
        c.lamp(x-175,y,.645 if i!=1 else .067)
        c.lamp(x+92,-d*(R-122),.29,HONEY,False)
    c.lamp(D-178,0,.34)
    c.sound(417,168,172,CLOCK,.34,.958)
    c.sound(D-415,-128,172,CLOCK,.27,.733)

@LOWER.plan('Wick','Night garden',817,355,'Oat','VCT')
def wick(c):
    D,M,R=c.D,c.mid,c.R
    # Three indoor dividers each carry the same hedge. One pot is empty.
    for i,j in enumerate((-1,1,-1)):
        x=M+(i-1)*501
        y,Y=sorted((j*(R-47),-j*106))
        c.counter(x-89,y,x+89,Y,69,mat='Linen',cap='Bone')
        for n in range(6):
            b=j*(R-137-135*n)
            c.prop(POT,x,b,69,.82,90)
            if not (n==5 and i==1):
                c.prop(FERN,x,b,69,.82,90,solid=False,material=['G_Vegetation.M_BushA_Leaves_01'])
            shadow(c.s,*c.at(x,b,70),53,102,62)
        c.fill(x-125,j*257,184,.28,677)
        c.fill(x+91,j*416,185,.31,536)
        c.lamp(x,j*371,.947,SICK,False,1.86)
        c.lamp(x,-j*396,.36)
    c.lamp(198,0,.525);c.lamp(D-166,0,.525)
    c.sound(M,42,91,PIPES,.204,.91)
    c.mark('Row',M-240,394,0,-36,-590)

@LOWER.plan('Laundry','Spin cycle',638,311,'Cloud','VCT')
def laundry(c):
    # Stacked, glass-fronted drums. Alternate iron bezels and dead bulbs.
    M,D,R=c.mid,c.D,c.R
    for j in (-1,1):
        f=N if j>0 else S
        y,Y=sorted([j*R,j*(R-109)])
        c.box(M-669,y,0,M+669,Y,253,'Nickel')
        xs=range(-4,5) if j<0 else range(-3,4)
        for i in xs:
            x=M+i*145
            c.sign(x,j*(R-109),211,f,130,48,'Louvre','Iron')
            side=j*(R-116)
            c.box(x-63,min(side,side-j*12),36,x+63,max(side,side-j*12),171,'Bone',False)
            c.panel(x,side-j*12,103,f,102,103,'Dark',1)
            # A rectangular bezel with an erratically lit timer.
            c.panel(x+43,side,181,f,14,6,'Green' if (i+j)%5==0 else 'Iron',1)
            c.box(x-30,min(side-j*24,side-j*14),39,x+30,max(side-j*24,side-j*14),46,'Iron',False)
        c.lamp(M-403,j*(R-242),.59,GREEN)
        c.lamp(M+396,j*(R-242),.673,GREEN)
    c.counter(M-292,-64,M+295,64,94,mat='Cloud',cap='Nickel')
    c.prop(PAPER_STACK,M+139,0,94,1.16,14)
    c.fill(M-36,62)
    c.grid(5,1,.48,COLD,False,missing={(3,0)})
    c.sound(M, R-129,115,FRIDGE,.35,.682)
    c.mark('Run',M-698,-266,0,-8)

@LOWER.plan('Mole','The low road',771,335,'Gold')
def mole(c):
    D,R,H,M=c.D,c.R,c.H,c.mid
    # A zigzag between low vaultable rails. The straight line is a
    # continuous series of vaults. Outside it are two full-height turns.
    for j in (-1,1):
        x=M+j*419
        y,Y=sorted((j*R,-j*177))
        c.counter(x-45,y,x+45,Y,107 if j>0 else 91,cap='Nickel')
        c.wall(x-51,min(j*R,j*457),x+51,max(j*R,j*457))
        c.sign(x-51,j*603,155,W,78,49,'Vent')
    c.box(M-119,132,139,M+141,R,H)
    c.box(M-119,-R,139,M+141,-132,H)
    c.lamp(M,0,.51)
    for x in (M-693,M-227,M+243,M+694):
        c.lamp(x,0,.72)
        c.lamp(x,485 if x<M else -485,.29,GREEN)
    c.sound(M,255,198,DUCT2,.33,.713)
    c.mark('Vault',M-817,57,0,-7,-1269)

@LOWER.plan('Station','The last machine',822,322,'Paper','Damp')
def station(c):
    D,R,M=c.D,c.R,c.mid
    # One vending machine has its own tiny, over-lit lobby. The service
    # corridor wraps all the way behind it.
    c.wall(M+249,-R,M+313,272)
    c.wall(M-311,-R,M-255,-115)
    c.box(M-256,-R,240,M+249,268,c.H,'Linen')
    for x in (M-187,M,M+187):c.lamp(x,-R+179,.62,COLD,False,z=240)
    c.prop(VENDOR,M,-R+89,0,1.,-90)
    c.fill(M,-R+266,148,1.16,604,(201,244,255))
    c.counter(M-254,201,M-38,266,92)
    c.counter(M+202,201,M+249,266,92)
    for i in (-1,1):
        x=M+i*516
        c.lamp(x,-201,.22,HONEY,False)
        c.lamp(x,534,.42)
        c.door(x,R,N,mat='Linen',number=False)
    c.lamp(M,R-232,.79,WHITE)
    c.sound(M,-R+119,111,FRIDGE,.38,.832)
    c.mark('Light',M+79,497,0,-91,-540)

@LOWER.plan('Pier','The mooring',1042,361,'Oat','Damp','cut')
def pier(c):
    M,D,R=c.mid,c.D,c.R
    a,b=398,D-398
    # An unreasonably narrow jetty, with a walkable lower strip and
    # stairs on opposite sides at either end. There is no water.
    c.slab(0,-R,a,R);c.slab(b,-R,D,R)
    c.slab(a,-R,b,R,-208,'Damp')
    # Continue the perimeter below the normal floor all the way to the
    # lower carpet. Both side aisles have real collision at the perimeter.
    c.wall(a,-R-24,b,-R,-208,0,'Oat',ends=[S])
    c.wall(a,R,b,R+24,-208,0,'Oat',ends=[N])
    for x in (a,b-25):
        c.island(x,-R,x+25,R,0,-211)
    c.island(a+25,-83,b-25,83,0,-213,'Oak','Iron')
    c.stair(a+25,a+494,196,498,0,-208,13,'Oak')
    c.stair(b-494,b-25,-498,-196,-208,0,13,'Oak')
    for i in range(5):
        x=a+64+(b-a-128)*i/4
        for j in (-1,1):
            c.island(x-37,j*772-37,x+37,j*772+37,34,-245,'Iron','Oak')
            c.prop(BOLLARD,x,j*772,34,.72)
            if i%2==0:c.fill(x-82,j*692,138,.36,530)
    c.grid(5,3,.53,WHITE,False,missing={(2,0),(2,2),(3,2)})
    c.sound(M,742,-90,PIPES,.36,.721)
    c.mark('Walk',a-124,0,0,7,-2188)

@LOWER.plan('Foyer','Steps to nowhere',819,316,'Gold')
def foyer(c):
    M,R,D,H=c.mid,c.R,c.D,c.H
    # The left and right flights interlock in plan, both crossing the lid.
    for j in (-1,1):
        y,Y=sorted([j*162,j*536])
        c.stair(M-365,M+365,y,Y,*((0,H+1) if j<0 else (H+1,0)),20,'Carpet')
        for edge in (y+8,Y-8):
            a=M+j*365
            c.tube((a,edge,75),(a-j*730*(H-75)/(H+1),edge,H),3.5,'Oak')
            for i in (0,4,8,12,16,19):
                x=a-j*(19+36.5*i)
                h=6+(H+1)*abs(x-a)/730
                if h-14<H:c.tube((x,edge,h-14),(x,edge,min(h+69,H)),1.61,'Nickel')
        c.lamp(M+j*594,j*384,.66)
        c.lamp(M-j*606,j*353,.879,HONEY)
    for i in (-1,0,1):c.lamp(M+286*i,0,.57,WHITE)
    c.door(M,-R,S,w=123)
    c.sound(M,-R+43,191,CLOCK,.23,.871)
    c.mark('Divide',M-707,-40,0,-21,612)

assert len(LOWER)==15
