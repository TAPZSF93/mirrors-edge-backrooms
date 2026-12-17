"""Twenty additional approaches to reception. All use the same physical
connector as the original six. A seed chooses the floor plan, its reflection
and the details within it. Local forward is always increasing x.
"""
from suite import *
from bore import through,ring
from misplaced import leak,stranded,AC,WIRE,POLE,VENT,AERIAL,FLAG
EXTRA=[]

def arrival(name,hint,D,R,H,wall='Paper',rug='Carpet',offset=0,cut=0):
    def bind(f):
        EXTRA.append((name,hint,D,R,H,wall,rug,offset,cut,f))
        return f
    return bind

def build(s,X,y):
    name,hint,d,r,h,mat,rug,off,base,draw=EXTRA[s.front-6]
    rng=random.Random((s.seed*1777+12489)^0x83aa12)
    a=X-458
    c=Suite(s,'Arrival',name,(a-d,y,0),rng.choice((-1,1)),d,r,h,mat,rug,rng.getrandbits(32))
    c.entry=off
    c.wall(-30,-r,0,r,base,ends=[E])
    c.wall(0,-r-24,d,-r,base,ends=[S])
    c.wall(0,r,d,r+24,base,ends=[N])
    c.portal(d,d+32,0,-r,r,117,231)
    c.lid(0,-r,d,r)
    if not base:c.slab(0,-r,d,r)
    s.player=view(*c.at(172,off))
    s.mark('Start',*c.at(172,off),0,'F1')
    s.frontdoor=(c.x,y,a)
    c.sound(444,off,238,HUM,.199,.894)
    draw(c)
    c.stop=len(s.solid);c.last=len(s.props)
    s.arrival=c
    s.floor(a,y-117,X,y+117)
    s.lid(a,y-117,X,y+117,231)
    for b in (y-148,y+117):s.wall(a+32,b,X,b+31,h=231)
    s.lamp(a+236,y,231,True,.245,GREEN,'Fatigue')
    s.sound((a+115,y,212),DUCT,.21,.815)

@arrival('Roof access','Turn at each fence. The narrow gap beyond the last one leads indoors again.',2840,724,425,'Oat','VCT',-302)
def roof(c):
    # Three chain-link gates, a strip of office carpet and no sky.
    for i in range(3):
        x=701+i*719;d=(-1)**i
        c.wall(x-51,-724 if d==1 else 551,x+51,-551 if d==1 else 724)
        c.prop(WIRE,x,-d*551,0,1.,-d*90)
        c.prop(WIRE,x,-d*33,0,1.,-d*90)
        c.fill(x-182,-d*122,243,.68,800)
        c.lamp(x,d*573,.92,WHITE)
    c.prop(AC,948,-394,0,1.22,13)
    c.prop(AC,1683,391,0,1.13,86)
    c.lamp(244,-314,.53,MOON);c.lamp(2491,-98,.49)
    c.sound(982,-391,152,FRIDGE,.39,.83)
    c.mark('Look',878,587,turn=-37)

@arrival('Drained baths','Follow the crossing strips of carpet or climb the far steps out of the empty pool.',3140,1150,441,'Linen','Carpet',-351,-187)
def pool(c):
    c.slab(0,-1150,c.D,1150,-187,'VCT')
    c.island(0,-1150,566,1150,0,-187)
    c.island(2554,-1150,c.D,1150,0,-187)
    c.island(566,-462,1456,-240,0,-187)
    c.island(1456,-943,1684,842,0,-187)
    c.island(1684,257,2554,483,0,-187)
    for y in (551,-903):
        c.stair(566,934,y,y+288,0,-187,11,'VCT')
        c.stair(2186,2554,y,y+288,-187,0,11,'VCT')
    # The central spine stops short of both banks and the waterline is dry.
    for y,side in ((-1150,S),(1150,N)):
        for x in range(841,2511,400):c.panel(x,y,-87,side,124,28,'Grate')
    c.seat(1923,-711,-187,1.1,144)
    c.fill(1853,-524,59,.56,607)
    c.grid(6,4,.81,WHITE,False,missing=((3,1),(5,0)))
    c.sound(1533,-781,-91,PIPES,.32,.63)
    c.mark('Look',1521,-797,turn=52,tilt=-2632)

@arrival('Balcony tenants','Stay on the open floor below the offices. Go around the wide wall beneath the last pair.',2980,1020,834,'Oat')
def tenants(c):
    for d in (-1,1):
        y,Y=sorted((581*d,1020*d));f=S if d<0 else N
        c.island(0,y,c.D,Y,282,0,'Carpet','Linen')
        c.box(0,y,554,c.D,Y,834,'Linen')
        for j in range(5):
            x=280+605*j
            if j:c.wall(x-311,y,x-276,Y,282,554)
            c.counter(x-279,y if d>0 else Y-23,x+276,y+23 if d>0 else Y,368,282)
            c.lamp(x,796*d,0 if (j+d)%3==0 else .71,MOON if j==3 else WHITE,z=554,size=.77)
            c.door(x,d*1020,f,282,'Oak',number=False)
            if j%2==0:
                c.seat(x+118,d*754,282,.93,23*d)
                c.fill(x-72,664*d,421,.46,443)
    c.wall(2201,-327,2441,356)
    for i in range(6):
        c.lamp(219+489*i,0,1.41,WARM,False,size=1.39,reach=1570)
    for i in range(3):
        c.light(322+1131*i,0,232,.52,WARM,793)
    c.sound(2311,691,417,CLOCK,.18,.91)
    c.mark('Look',2003,135,turn=-131,tilt=2944)

@arrival('Hold music','Follow the queue around the dividers or vault over the low returns and cut straight across.',2310,964,344,'Gold','Carpet',336)
def telephone(c):
    for i in range(5):
        x=386+i*360
        c.prop(BOOTH,x,-859,0,1,0)
        c.fill(x,-611,155,.56,571)
    for j in range(3):
        x=583+j*536
        c.counter(x,-964 if j%2==0 else -431,x+44,523 if j%2==0 else 964,88)
        c.wall(x-51,-121-j*63,x+95,84-j*63)
    c.clock(2310,-362,209,W)
    for i in range(6):
        c.lamp(222+i*370,-628,.64,WHITE,False)
        c.lamp(222+i*370,511,.53 if i!=3 else .14,WARM)
    c.sound(1473,-764,160,ELECTRIC,.18,.63)
    c.mark('Look',2049,49,turn=-144)

@arrival('Air lock','Head through the round opening or vault onto the raised sill beside it.',2470,802,408)
def airlock(c):
    x=801;X=1261
    c.wall(x,-802,X,-497);c.wall(x,-195,X,133)
    c.wall(x,537,X,802)
    ring(c.s,0,*c.at(x,-346),460,c.H,151,'Paper','Linen',0,'Bone')
    c.island(x,133,X,537,122)
    c.box(x,133,354,X,537,408)
    c.light(1040,-346,219,.289,GREEN,348)
    c.light(1040,345,292,.254,WARM,334)
    c.wall(1261,-85,1890,85)
    c.lamp(481,292,.85);c.lamp(512,-402,.75)
    c.lamp(1659,-331,.73,MOON);c.lamp(2190,167,.8)
    c.sound(1084,-283,113,DUCT2,.32,.65)
    c.mark('Look',2012,-137,turn=-159)

@arrival('The long return','Go up the slope, turn back on yourself at the tall wall and descend the other side.',2860,822,654,'Paper','Carpet',-632)
def switchback(c):
    # A raised, S-shaped passage. Short landings before both reversals.
    c.wall(0,-422,1910,-350)
    c.wall(527,61,2385,139)
    c.wall(2385,-822,2441,139)
    c.slope(554,1484,-822,-422,0,256)
    c.island(1484,-822,1910,-422,256)
    c.island(1910,-822,2385,61,256)
    c.island(0,-350,1910,61,256)
    c.island(0,61,527,822,256)
    c.slope(527,1461,139,822,256,0)
    for y in (-600,-150,464):
        for i in range(5):
            x=286+i*567
            c.lamp(x,y,.809 if i!=2 else .212,WHITE if y==-150 else WARM,True,1.,reach=1280)
    # Last exit is on the return side of the dividing wall.
    c.wall(2205,139,2263,468)
    c.seat(2080,682,0,1.,80);c.fill(2022,556)
    c.mark('Look',2105,-141,256,180)

@arrival('Missing teeth','Slip through the alternating gaps in the columns. The last gap is low enough to vault.',3220,642,401,'Oat',offset=244)
def teeth(c):
    for j in range(7):
        x=550+j*361;side=(-1)**j;gap=side*(357-36*j)
        for i,(y,Y) in enumerate(((-642,gap-121),(gap+121,642))):
            if (i+j)%4==2:c.counter(x,y,x+140,Y,99)
            else:c.wall(x,y,x+140,Y)
        c.lamp(x+71,gap,.74 if j!=3 else .24,SICK,False,.91)
    c.lamp(239,-156,.5);c.lamp(2977,126,.71)
    c.counter(2716,20,2856,262,81)
    c.sound(2091,288,290,CREAK,.218,.69)
    c.mark('Look',1246,-81,turn=-18)

@arrival('Landing minus one','Take either stair down to the closed doors, then use the opposite flight back up.',2965,782,304,'Paper','Damp',-307,-224)
def half(c):
    c.island(0,-782,561,782,0,-224)
    c.island(2421,-782,c.D,782,0,-224)
    c.slab(561,-782,2421,782,-224)
    for i in (0,1):
        y=(-782,121)[i]
        c.stair(561,1003,y,y+661,0,-224,14)
        c.stair(1979,2421,y,y+661,-224,0,14)
        c.lamp(299,y+333,.63)
        c.lamp(1486,y+320,1.22,WHITE,size=1.3,reach=1260)
        c.lamp(2631,y+333,.598)
        for j in range(4):c.door(1203+196*j,782 if i else -782,N if i else S,-224,'Oak',number=False)
    c.wall(557,-121,1003,121,-224)
    c.wall(1979,-121,2426,121,-224)
    c.lamp(1490,0,.761,MOON,False)
    c.sound(1501,643,-12,DRONE,.21,.7)
    c.mark('Look',1308,-185,-224,turn=74,tilt=1050)

@arrival('Box within a box','Circle the lit room on either side. Its only door faces the wrong way.',2730,936,338,'Oat')
def display(c):
    for d in (-1,1):
        a,b=sorted((d*462,d*504))
        c.island(633,a,2041,b,85)
        c.box(633,a,183,2041,b,338)
        for j in range(5):
            x=633+j*342
            c.wall(x,a,x+40,b,85,183)
        # Solid waist-height dividers leave narrow sealed viewing slots.
        c.lamp(744,d*708,.44)
        c.lamp(1612,d*708,.77,WARM)
    c.portal(633,693,0,-462,462,164,91,95)
    c.island(633,-164,693,164,95)
    c.wall(633,-462,693,-164,0,95);c.wall(633,164,693,462,0,95)
    c.wall(1978,-462,2041,462)
    c.door(1978,0,W)
    c.clock(2041,-80,179,E)
    c.seat(1216,0,0,1.,184)
    c.seat(1216,0,329,1.,3,True,False)
    c.lamp(1068,176,.97,WHITE);c.lamp(1616,-189,.87,WHITE)
    c.fill(1040,119,205,.831,664)
    c.lamp(251,0,.27);c.lamp(2420,81,.51)
    c.sound(1371,12,168,CLOCK,.32,.71)
    c.mark('Look',1515,708,turn=-105)

@arrival('Two missing spans','Jump the two breaks in the long strip. If you miss, there are stairs at both ends of the trench.',3520,580,366,'Gold','Carpet',0,-183)
def spans(c):
    c.slab(0,-580,c.D,580,-183,'Damp')
    c.island(0,-580,871,580,0,-183)
    c.island(2650,-580,c.D,580,0,-183)
    c.island(1170,-154,1601,154,0,-183)
    c.island(1601,-154,2270,262,0,-183)
    for y in (-544,306):
        c.stair(871,1201,y,y+238,0,-183,11)
        c.stair(2320,2650,y,y+238,-183,0,11)
    for i in range(8):
        c.lamp(212+435*i,0,.824 if i not in (2,5) else .22,WARM,True)
    for d in (-1,1):
        c.door(1736,d*580,S if d<0 else N,-183,'Linen')
    c.sound(1292,348,-54,PIPE2,.23,.73)
    c.mark('Look',921,211,-183,turn=12)

@arrival('Audience of none','Go up between the rows. Turn through either end of the back wall and take the side stairs down.',2940,1120,594,'Paper','Carpet')
def auditorium(c):
    c.island(1570,-1120,2044,1120,266)
    for i in range(7):
        x=464+i*158
        c.stair(x,x+158,-200,200,38*i,38*(i+1),3)
        for d in (-1,1):
            a,b=sorted((200*d,1120*d))
            c.island(x,a,x+158,b,38*(i+1))
            for j in range(5):
                if i==4 and j<3:continue
                c.seat(x+86,d*(302+167*j),38*(i+1),.97,c.r.uniform(-2,2))
            c.fill(x-61,d*622,174+38*i,.22,513)
    c.wall(1974,-602,2044,602,266)
    c.stair(2044,2524,-1120,1120,266,0,16)
    c.grid(5,5,.991,WARM,False,missing=((1,0),(3,2),(3,3)))
    c.light(536,0,300,.5,WARM,931)
    c.sound(1811,-866,510,HUM,.23,.75)
    c.mark('Look',1830,-366,266,turn=164,tilt=-3457)

@arrival('Raised mail slot','Vault the counter and climb through the opening above it. Take the sloping corridor back down.',2520,531,487,'Oat')
def mail(c):
    c.counter(726,-360,967,42,78)
    c.island(967,-365,1590,47,153)
    c.portal(967,1104,-159,-531,531,206,224,153)
    c.wall(967,-531,1104,-365,0,153)
    c.wall(967,47,1104,531,0,153)
    c.wall(1104,-414,1590,-365);c.wall(1104,47,1590,104)
    c.slope(1590,2160,-365,47,153,0)
    for x in (263,701,1309,1839,2320):c.lamp(x,-147,.89,WHITE,x<967,reach=1020)
    c.prop(FILING,556,399,0,1.,170)
    c.fill(437,236,218,.62,668)
    c.sound(1239,-71,331,DUCT,.25,.77)
    c.mark('Look',1405,-146,153,turn=13,tilt=-2512)

@arrival('Platform zero','Stay on the near platform to the last bench and cross the sunken track at the far end.',3700,993,488,'Linen','VCT',-499,-126)
def platform(c):
    c.slab(0,-993,c.D,993,-126,'Damp')
    for d in (-1,1):
        a,b=sorted((d*348,d*993))
        c.island(0,a,3130,b,0,-126,'VCT','Linen')
        for i in range(6):
            x=373+i*487
            c.lamp(x,609*d,1.03,WHITE,True,reach=1150)
            if i%2:
                c.prop(BENCH,x,877*d,0,1.,180 if d>0 else 0)
                c.fill(x-83,662*d,209,.55)
            else:c.wall(x-44,min(673*d,809*d),x+64,max(673*d,809*d))
        c.sign(1346,993*d,191,N if d>0 else S,293,73,'Directory')
    c.island(3130,-993,c.D,993,0,-126,'VCT')
    c.stair(2847,3130,-348,348,-126,0,8,'VCT')
    c.island(1752,-348,2061,348,0,-126,'VCT')
    c.lamp(3428,0,.95,HONEY);c.lamp(1918,0,.84,MOON)
    c.sound(1277,32,-11,DRONE,.26,.62)
    c.mark('Look',1808,128,turn=-29)

@arrival('Above the partitions','Follow the tops of the low walls or cut through the offices on the carpet below.',3070,865,443,'Paper','Carpet',0,-196)
def rooftops(c):
    c.slab(0,-865,c.D,865,-196,'Damp')
    c.island(0,-865,334,865,0,-196)
    c.island(334,-529,671,529,0,-196)
    c.island(2821,-865,c.D,865,0,-196)
    c.island(2484,-529,2821,529,0,-196)
    for i in range(4):
        x=671+i*445;d=(-1)**i
        c.island(x,-529 if d>0 else -416,x+(169 if i<3 else 478),439 if d>0 else 529,0,-196)
        if i<3:c.island(x+169,d*204-84,x+445,d*204+84,0,-196)
        if i<3:c.seat(x+262,-339*d,-196,.97,-44*d)
        c.fill(x+293,-262*d,64,.64,565)
    for y in (-865,529):
        c.stair(334,671,y,y+272,0,-196,11)
        c.stair(2484,2821,y,y+272,-196,0,11)
    c.grid(6,4,.81,WARM,True,missing=((3,1),(2,2)))
    c.sound(1682,664,41,CREAK,.24,.68)
    c.mark('Look',1316,-222,0,turn=7,tilt=-2140)

@arrival('Paper valley','Run down toward the low light. Turn across the bottom and follow the other incline to the exit.',2990,590,277,'Paper','Damp',-263,-213)
def valley(c):
    c.island(0,-590,574,590,0,-213)
    c.island(2368,-590,c.D,590,0,-213)
    c.slope(574,1247,-590,12,0,-213)
    c.slab(1247,-590,1694,590,-213)
    c.slope(1694,2368,-12,590,-213,0)
    c.wall(574,12,1247,590,-213)
    c.wall(1694,-590,2368,-12,-213)
    c.box(1247,-590,32,1694,590,277,'Paper',faces=(W,E,DOWN))
    for i,(x,y) in enumerate(((297,-242),(804,-242),(1473,64),(2138,265),(2708,0))):
        c.lamp(x,y,.42 if i==2 else .567,MOON if i==2 else WARM,z=32 if i==2 else 277)
    c.sound(1484,-124,-25,ELECTRIC,.17,.68)
    c.mark('Look',1430,-266,-213,turn=56)

@arrival('Twin vents','One tunnel ends at a screen. The other leads into the office. There is a cross passage behind the openings.',2780,736,346,'Gold')
def twin(c):
    for x,t in ((784,298),(1640,263)):
        c.wall(x,-736,x+t,-495);c.wall(x,495,x+t,736)
        c.wall(x,-195,x+t,195)
        for y in (-345,345):
            ring(c.s,0,*c.at(x,y),t,c.H,150,'Gold','Linen',0,'Bone')
            c.light(x+124,y,219,.226 if y<0 else .184,WARM,296)
    c.wall(1903,-72,2261,72)
    c.wall(2261,72,2318,736)
    c.panel(2261,350,158,W,190,164,'Louvre')
    c.lamp(383,0,.84,WHITE,False)
    c.lamp(1325,-330,.57);c.lamp(1331,330,.32,GREEN)
    c.lamp(2114,381,.36,MOON,False)
    c.lamp(2416,-314,.82)
    c.sound(2190,330,162,FRIDGE,.32,.85)
    c.mark('Look',1174,-212,turn=14)

@arrival('Desk height','Vault the first bar and slide under the next two beams. There is a walking route along the edges.',3160,790,336,'Oat')
def duck(c):
    for j in range(5):
        x=646+j*463
        end=(-1)**(j//2)
        y,Y=((-790,464) if end==1 else (-464,790))
        if j in (1,3):
            c.box(x,y,122,x+153,Y,336,'Linen')
            c.box(x,y,122,x+153,Y,125,'Oak',False,False,faces=[E,W,S,N])
        else:c.counter(x,y,x+91,Y,91)
        c.lamp(x-128,53,.751,WHITE,False)
        c.lamp(x+81,end*625,.52,WARM)
    c.lamp(2796,-128,.68)
    c.sound(1294,540,183,DUCT2,.19,.74)
    c.mark('Look',1340,-133)

@arrival('Aperture floor','Pass through the round wall, then follow the balcony down. The stairs at the back also lead out.',3650,1110,498,'Paper','Carpet',0,-278)
def aperture(c):
    # The passage breaks out above a cross street, with its own stairs up.
    c.island(0,-1110,1398,1110,0,-278)
    c.slab(1398,-1110,3650,1110,-278,'Damp')
    through(c,938,460,0,176,0,'Linen')
    c.island(1398,-294,1899,294,0,-29)
    c.island(1899,-294,2225,991,0,-29)
    c.island(2225,610,3142,991,0,-29)
    c.island(3142,-1110,3650,1110,0,-278)
    c.stair(2616,3142,-981,-333,-278,0,16)
    c.wall(2433,-475,2526,-144,-278,498,'Oat')
    c.wall(1674,-986,1826,-727,-278,498)
    for j in range(3):
        c.door(1398,390+254*j,E,-278,'Oak',number=False)
    c.seat(2690,724,0,1.,172)
    c.fill(2801,664,202,.67)
    c.lamp(327,-413,.69);c.lamp(327,413,.69)
    c.light(1172,0,271,.268,WHITE,430)
    for i in range(4):
        for j in (-1,0,1):
            if (i,j)==(0,-1):continue
            c.lamp(1578+526*i,j*694,.88 if j else .77,WHITE if j<0 else WARM,True,reach=1190)
    c.light(1658,638,-70,.59,HONEY,653)
    c.light(2833,-695,-10,.48,MOON,718)
    c.sound(1912,881,-135,PIPE2,.22,.61)
    c.mark('Look',1684,-101,turn=24,tilt=-2271)
    c.mark('Under',1558,962,-278,turn=-71)

@arrival('Service canopy','Keep going between the tall columns and cross behind the last one. The light near the floor marks the opening.',3260,891,704,'Linen','VCT',-248)
def canopy(c):
    for i in range(4):
        x=661+583*i
        y=(1 if i%2==0 else -1)*260
        c.wall(x-146,y-217,x+146,y+217)
        c.box(x-233,-891,487,x+233,891,704,'Oat')
        c.lamp(x-224,-y,1.12,WHITE,False,1.3,z=487,reach=1176)
        c.lamp(x+113,728 if y>0 else -728,.64,MOON,z=487)
        c.prop(POLE,x+211,y,-64,.59,0,True)
        c.fill(x+100,y+161,291,.65,775)
    c.lamp(3010,124,1.02,WARM,reach=1301)
    c.box(2798,-891,286,3260,465,704,'Linen')
    c.lamp(3022,-149,.529,WARM,False,z=286)
    c.sound(2151,418,409,DUCT2,.24,.58)
    c.mark('Look',1513,-454,turn=16,tilt=1727)

@arrival('Vanishing point','Step through the smaller and smaller openings. The last one opens back out on a bare corridor.',3300,1250,709,'Paper')
def diminishing(c):
    # Successive portals shrink faster than their perspective suggests.
    for i,(f,h) in enumerate(((978,628),(671,504),(413,372),(247,287),(122,207))):
        x=567+i*488
        c.portal(x,x+132,0,-1250,1250,f,h)
        c.lamp(x-177,0,1.16-i*.118,WARM,False,1.27-i*.1,z=709,reach=1470)
        if i>0:c.lamp(x+64,0,.571,MOON if i==4 else WHITE,False,.73,z=h)
        c.light(x-251,51,min(376,h-54),.365,WARM,831)
    c.lamp(2982,37,1.29,WHITE,False,reach=1489)
    c.sound(2642,-36,150,HUM,.22,.64)
    c.mark('Look',2860,17,turn=180)
