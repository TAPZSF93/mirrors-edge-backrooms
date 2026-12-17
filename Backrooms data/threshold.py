"""Rooms at the boundaries of the three wings. Furnishings are references
to stock packages. Distances are cm, and the entire walk is continuous."""
from fixtures import *
from landmarks import stairs
from annex import tube

STOP='P_StreetSigns.StopSign_01.S_StopSign_01'
WAY='P_StreetSigns.SignDirectional_03.S_SignDirectional_03'
STOOL='P_SP06.TrainingFacilityChair_01.S_SP06_TrainingFacilityInteriorChair_01'
CASTER='P_Office.ChairOffice_01.S_ChairOffice_01'
SOFA='P_SP05.SP05_Couch.S_Couch_01'

def signature(seed):
    # The launcher uses the same reversible 32-bit mix to compare the
    # entrance, concourse and first room without building a whole level.
    n=seed+56591
    n=((n^(n>>16))*0x7feb352d)&0xffffffff
    n=((n^(n>>15))*0x846ca68b)&0xffffffff
    return n^(n>>16)

def approach(sig):
    return (16,21,2,3,25,17,6,7,8,9,10,11,12,13,14,15,0,5,18,19,20,1,22,23,24,4)[sig%26]

def choose(s):
    r=random.Random(s.seed*147723+39)
    variant=signature(s.seed)%90
    s.lobby=variant%6
    s.hall=variant//6%3
    r.randrange(6)
    pick=r.randrange(10)
    s.elbow=None if pick<2 else (1-pick%2)
    s.change=None if pick<6 else s.elbow
    # Keep the position of the hidden return independent of room dimensions.
    pool=['heap','stop','arrows','distance','rows']
    others=r.sample(pool,3)
    from rooms import choose_rooms
    choose_rooms(s,signature(s.seed),others)
    r.randrange(3)
    s.returnkind=('frame' if (r.randrange(2)^int(s.change==1)) else 'paper')
    s.walks=[];s.stages=[];s.changed=[];s.structures=[]
    s.furnish=[]

def prop(s,key,p,k=1,angle=0,solid=True,roll=0,pitch=0,material=None):
    args=(key,p,k,angle,solid,0,roll,pitch)
    s.props.append(args+(False,material) if material else args)

def soft(s,x,y,z=192,power=.46,radius=480,color=(255,236,207)):
    s.fill.append(((x,y,z),color,power,radius))

def shadow(s,x,y,z,w,d,h):
    s.box((x-w/2,y-d/2,z,x+w/2,y+d/2,z+h),'Iron',(),False,True)

def arch(s,x,y,r,spring,H,t=56,mat='Paper'):
    # Tangent panels around a semicircular opening. Keep a clear rectangle
    # to spring height. The two reveal faces share each point of the soffit.
    n=24
    assert spring>196 and spring+r<H
    arc=[(x,y-r*math.cos(j*math.pi/n),spring+r*math.sin(j*math.pi/n)) for j in range(n+1)]
    for a,b in zip(arc,arc[1:]):
        across=sub(b,a)
        rise=(0,0,H-min(a[2],b[2])+.1)
        s.quad(mat,a,rise,across,step=10)
        s.quad(mat,add(a,(t,0,0)),across,rise,step=10)
        s.quad(mat,a,across,(t,0,0),solid=True,step=10)
        shadow(s,x+t/2,(a[1]+b[1])/2,max(a[2],b[2]),t,b[1]-a[1],H-max(a[2],b[2]))

def stop(s,x,y,z=0,k=1,angle=0):
    # This particular mesh reads from the local -X side. Reflect its width.
    prop(s,STOP,(x,y,z-.3),(1.13*k,-1.32*k,k),angle)
    shadow(s,x,y,z,5,5,218*k)
    shadow(s,x,y,z+195*k,7,59*k,51*k)
    soft(s,x-166*math.cos(math.radians(angle)),y-166*math.sin(math.radians(angle)),216*k,.52,425)

def stool(s,x,y,z,k=1,a=0,flip=False,tilt=0,solid=True):
    # Training chairs have a pivot at one foot rather than the seat centre.
    pos=linearpos((x,y,z+.3*k),a,23.34*k,(-25 if flip else 25)*k,(110.9 if flip else 0)*k)
    prop(s,STOOL,pos,k,a,solid,180 if flip else 0,tilt)
    shadow(s,x,y,z+39*k,41*k,42*k,19*k)

def lobby(w):
    s=w.s;X=w.x;Y=w.a;h=w.h;k=s.lobby
    mat=w.wallmat
    px,py,look=266,0,0
    def post(x,y,b=92,d=92):
        s.column(X+x,Y+y,b,d,h=h,mat=mat)
    def wall(a,b,c,d):
        s.wall(X+a,Y+b,X+c,Y+d,h=h,mat=mat)
    def lamp(x,y,p=.65,t=WARM,turn=True):
        s.lamp(X+x,Y+y,h,turn,p,t,'Fatigue' if p<.38 else 'Fluor')
    if k==1:
        # A dentist's waiting area cut into lanes by waist-high dividers.
        px,py,look=258,560,-19
        for i in range(3):
            dx=520+510*i
            s.partition(X+dx,Y-796,X+dx+52,Y+(-24 if i!=1 else 189),h=97+i*14,mat=mat)
            post(dx+26,-771,70,82)
            lamp(dx-180,-471,.52,WHITE,False)
            lamp(dx-60,461,.81)
        wall(1230,540,1750,607)
        post(763,720,140,102)
        lamp(240,731,.31);lamp(1860,747,.25);lamp(1800,-104,.39)
    elif k==2:
        # A column grid with a single gap along a diagonal.
        px,py,look=224,-679,31
        for i in range(4):
            for j in range(4):
                x=552+379*i;y=-686+j*453
                if i==j:lamp(x,y,.71);continue
                post(x,y,103 if j%2 else 68,124)
                if (i+j)%2:lamp(x-169,y+94,.34,GREEN,False)
        lamp(269,120,.6);lamp(1840,-51,.28)
    elif k==3:
        # Displaced slices of the same wall.
        px,py,look=231,117,-5
        for i in range(3):
            x=626+i*520;offset=(73,-144,118)[i]
            wall(x,-791,x+69,offset-156)
            wall(x,offset+156,x+69,791)
            lamp(x-151,offset,.79 if i!=1 else .14)
            lamp(x+173,(-1 if i%2 else 1)*604,.72,WHITE,False)
            lamp(x+199,(-1 if not i%2 else 1)*541,.22)
        lamp(235,-556,.36);lamp(170,656,.54)
    elif k==4:
        # An empty central room with one backwards traffic sign.
        px,py,look=251,-82,6
        wall(674,-782,755,-410);wall(674,410,755,782)
        s.beam(X+674,Y-410,X+755,Y+410,252,h,mat)
        for i in (-1,1):
            post(1586,i*563,57,58)
            lamp(326,568*i,.72);lamp(930,671*i,.23)
            lamp(1789,786*i,.116)
        lamp(403,-32,.81)
        lamp(1242,48,0);lamp(1787,-98,.235,GREEN)
        stop(s,X+1174,Y+16,k=.977,angle=4)
        s.customKeep=(X+1156,Y-28,0,X+1192,Y+60,252)
    else:
        # Start in a pocket, with one strong light at the far end.
        px,py,look=347,-685,81
        wall(536,-832,614,272);wall(61,648,912,705)
        wall(1100,-412,1161,737)
        post(1664,-681,118,142);post(1530,163,203,81)
        for x,y,p in [(302,-542,.28),(335,199,.61),(337,492,.81),(825,45,.34),
                      (836,-647,.72),(1330,-590,.22),(1803,378,.81),(1442,803,.38)]:
            lamp(x,y,p,GREEN if p<.4 else WARM,False)
    s.player=view(X+px,Y+py,0,look)
    s.sound((X+30,Y,214),CLOCK,.223,.947,'timing')
    s.outlet(X,Y+371,E)
    s.vent(X+116,Y-233,h)
    s.sound((X+313,Y-402,h-21),HUM,.343,.889)
    s.sound((X+1420,Y+483,h-24),DRONE,.22,1.06)
    s.mark('Start',*s.player[0],look,key='F1')
    if hasattr(s,'customKeep'):w.keepout.append(s.customKeep)

def heap(s,x,y,h,spin=0):
    # Support the loose chairs with three different heights of storage.
    # Every seat uses a native static mesh. Only the base tier blocks movement.
    def xy(a,b,z=0):return linearpos((x,y,z),spin,a,b)
    def addseat(key,u,v,z,k,turn,roll=0,pitch=0):
        prop(s,key,xy(u,v,z),k,turn+spin,z<5,roll,pitch)
    addseat(SOFA,22,6,0,1.17,87)
    addseat(CHAIR,-116,104,0,.91,-71)
    addseat(CHAIR,153,112,0,1.03,-142)
    addseat(CASTER,-168,-71,0,1.14,-35)
    for u,v,k,a in [(-85,-31,1.02,94),(126,-45,1.25,-7),(41,-159,.83,6),(-19,170,.71,-37)]:
        p=xy(u,v)
        prop(s,FILING,linearpos(p,a+spin,64*k,32*k),k,a+spin,True)
        shadow(s,*p,70*k,71*k,130*k)
    shadow(s,*xy(0,0),180,190,93)
    shadow(s,*xy(-118,95),79,85,53)
    shadow(s,*xy(160,116),80,83,57)
    addseat(CHAIR,23,44,178,1.10,22,180,-13)
    addseat(CASTER,-96,-53,146,.93,37,3,-7)
    addseat(CASTER,50,20,171,1,13,77,6)
    addseat(CASTER,115,-27,171,.86,23,-6,8)
    # Lay a short sofa on its back between the two cabinet tops. Its
    # cushions carry the weight of the high, overturned dining chairs.
    addseat(SOFA,-2,-33,178,.876,4,91,8)
    addseat(CHAIR,-7,108,138,.97,158,-54,23)
    addseat(CASTER,136,106,86,.89,86,19,-24)
    addseat(CHAIR,93,-131,117,.89,-35,11,17)
    shadow(s,*xy(0,-20,119),145,113,117)
    for a,b,z,k,turn,flip,tilt in [(-87,90,51,1.06,3,False,-18),(80,-120,129,.87,8,True,13),
        (-24,-45,90,.92,-52,False,5),(31,101,130,.87,-29,True,11),
        (67,0,199,.94,35,False,-12),(-48,-124,1,1,-29,False,-12),
        (-164,191,0,.94,51,False,0),(217,5,0,.9,-27,False,0),(-6,164,91,.79,12,False,10)]:
        stool(s,*xy(a,b,z),k,turn+spin,flip,tilt,z<5)
    if h>391:
        stool(s,*xy(-32,-29,199),1.07,spin+39,True,-22,False)
        stool(s,*xy(35,-5,253),.91,spin+88,True,14,False)
    for a,b in [(-278,48),(165,-240),(129,204)]:
        soft(s,*xy(a,b,267),.62,541)
    s.sound(xy(0,-34,156),CREAK,.178,.687,'furniture')

def stage(s,x,y,which,number):
    """Side passages share a room with its original through-route."""
    rng=random.Random(s.seed*1303+number*61+797)
    if which not in ('stop','arrows','heap','distance','rows'):
        from rooms import build
        return build(s,x,y,which,number,rng)
    version=(signature(s.seed)>>(9+number*6))%4
    s.vignettes.append((which,version,1))
    span,half,H,mat={
        'stop':(2510,850,332,'Paper'),
        'arrows':(1700,738,323,'Cloud'),
        'heap':(2470,1080,414,'Gold'),
        'distance':(3080,519,299,'Paper'),
        'rows':(2560,1070,383,'Oat')}[which]
    X=x+span;lo=y-half;hi=y+half
    s.stages.append((which,x,y,X,half,H))
    s.floor(x,lo,X,hi,mat='VCT' if which=='arrows' else 'Carpet')
    s.lid(x,lo,X,hi,H,mat='Siding' if which=='arrows' else 'Tile')
    from branches import stage_walls
    stage_walls(s,x,y,span,half,H,mat,38,number,which)
    for xx,d in [(x,E),(X-39,W)]:
        s.wall(xx,lo,xx+39,y-117,h=H,mat=mat,ends=[d,S])
        s.wall(xx,y+117,xx+39,hi,h=H,mat=mat,ends=[d,N])
        s.beam(xx,y-117,xx+39,y+117,231,H,mat)
    s.outlet(X-39,y-245,W)
    s.outlet(x+39,y+329,E)
    s.sound((x+234,y+107,H-25),HUM,.26,.81+.22*rng.random())
    s.mark('Room'+str(number),x+138,y,0,0,'H' if not number else 'J')
    path=[(x-49,y),(x+223,y)]
    tag='Big'+str(number)
    if which=='stop':
        # Light ends abruptly on the far side of the papered arch.
        for a,b in [(232,-477),(319,422),(682,-36),(632,592),(719,-540)]:
            s.lamp(x+a,y+b,H,True,.76,WARM)
        d=x+865
        rad=(118,107,104,124)[version]
        for p,q in [(lo,y-rad),(y+rad,hi)]:s.wall(d,p,d+70,q,h=H,mat=mat)
        arch(s,d,y,rad,204,H,70,mat)
        if version==1:
            # Only the rear sign is legible from the other side of the arch.
            stop(s,x+1394,y-38,k=.72)
            stop(s,x+1867,y-12,k=1.21,angle=180)
        elif version==2:
            from rooms import sign
            sign(s,x+1596,y+19,1.16,6,16,True,power=.39)
            s.door(X-39,y-472,W,mat='Oak',number=False)
        else:stop(s,x+1496,y-4,k=1.035 if version==0 else .57)
        s.partition(x+1370,y-489,x+1754,y-396,h=126)
        s.partition(x+1297,y-502,x+1382,y-283,h=87)
        s.column(x+1834,y+550,54,54,h=H,mat='Oak')
        s.lamp(x+1283,y+103,H,True,0)
        s.lamp(x+2194,y-513,H,True,.143,GREEN,'Fatigue')
        s.light(x+1440,y-17,268,.091,WARM,(-19,14),524)
        s.plaque(X-39,y+341,64,W,111,78,'Louvre')
        s.sound((x+1830,y+604,141),DUCT2,.18,.696)
        path.extend([(x+1111,y),(x+1111,y+223),(X-193,y+223)])
        s.mark(tag,x+453,y,0,0)
    elif which=='heap':
        side=rng.choice([-1,1])
        for a in [239,692,1118,1549,2047]:
            for b in [-786,-342,98,576,906]:
                s.lamp(x+a,y+b,H,True,.72 if b!=576 else .26,WARM)
        for b in (-759,759):
            s.column(x+839+version*94,y+b,163,147,h=H,mat=mat)
        # In one version the entire pile has been pushed to the wall.
        # Only its perfect line of empty chairs remains in the middle.
        shift=(48,-597,-130,-309)[version]
        heap(s,x+1392,y+shift*side,H,rng.choice([0,13,-29,158]))
        if version==1:
            for i in range(5):
                stool(s,x+811+i*251,y+82*side,0,1.,90*side)
                soft(s,x+811+i*251,y-67*side,141,.23,314)
        elif version==2:
            s.partition(x+748,y+238*side-29,x+1681,y+238*side+29,h=97,mat='Linen')
            stool(s,x+1065,y+238*side,97,.83,8)
        elif version==3:
            for j in range(4):
                k=x+1091+209*j
                s.door(k,y+half*side,N if side>0 else S,50*j,'Oak',85,183-j*9,False)
        for a,b,t in [(728,306,49),(938,-235,108),(1988,721,230),(2102,-213,178)]:
            if version==1 and b<0:continue
            stool(s,x+a,y+b*side,0,1,t)
            soft(s,x+a-76,y+b*side)
        s.wall(x+1873,lo,x+1947,lo+286,h=H,mat=mat)
        path.extend([(x+498,y),(x+498,y+525*side),(X-193,y+525*side)])
        s.mark(tag,x+794,y-99*side,0,13*side)
    elif which=='arrows':
        # Cool reflected light, two different directions on a single wayfinder.
        s.door(X-39,y-443,W,mat='Linen')
        for a in (348,854,1370):
            for b in (-413,429):
                s.lamp(x+a,y+b,H,False,.74,(.34,.689,1.),'Neon')
        for b in (-1,1):
            for a in (452,1206):
                s.light(x+a,y+599*b,193,.671,(.092,.57,1.),(-52,34),622)
        array=[(382,-253,1.28,107),(591,451,.58,64),(827,174,.92,127),
               (967,-428,.45,96),(1299,291,1.14,86),(1132,-220,.71,70),(528,-575,.79,130)]
        if version==1:array=[(388+174*i,(-1)**i*197,1.32-.141*i,90) for i in range(6)]
        if version==2:array=[(924,-342,1.37,95),(487,288,.63,43),(1237,434,.5,63)]
        if version==3:array=[(a,-b,k,180-t) for a,b,k,t in array]
        for a,b,k,t in array:
            prop(s,WAY,(x+a,y+b,0),k,t,True,12 if version==3 else 0)
            shadow(s,x+a,y+b,0,32*k,88*k,214*k)
            soft(s,x+a-174,y+b,183,.34,413,(210,235,255))
        s.mark(tag,x+284,y+3,0,6)
        s.sound((X-215,y-441,235),FRIDGE,.22,.842)
    elif which=='distance':
        # Repeating bays hide a second passage behind the last chair.
        for j in range(6):
            a=x+401+404*j
            b=(117,164,202-15*j,104)[version]*(1 if j%2==version%2 else -1)
            p,q=(lo,y-b) if b>0 else (y-b,hi)
            s.wall(a,p,a+73,q,h=H,mat=mat)
            if version==1 and j%2==0:s.door(a,y+312,W,mat='Oak',number=False)
            if version==3 and j in (1,3):s.beam(a,y-103,a+73,y+103,214,H,mat)
            s.lamp(a-142,y,H,True,.62 if j<4 else .37,GREEN,'Fatigue')
            if j==3:s.outlet(a,y+172,W)
        s.wall(X-253,lo,X-186,y+91,h=H,mat=mat)
        stool(s,X-331,y-22,0,.98,(6,159,34,14)[version])
        if version==2:
            stool(s,X-331,y-22,113,.83,187,True)
        soft(s,X-510,y-28,176,.51,360)
        s.lamp(X-118,y+371,H,False,.134)
        path.extend([(X-505,y),(X-505,y+265),(X-106,y+265),(X-106,y)])
        s.mark(tag,x+1300,y,0,0)
    else:
        # A bypass through a series of arches. Each opening loses height.
        for j in range(4):
            a=x+493+j*531
            r=(148-16*j,100+j*16,128,146 if j%2 else 102)[version]
            center=y+((1 if j%2 else -1)*42 if version in (2,3) else 0)
            for p,q in [(lo+311,center-r),(center+r,hi-306)]:
                s.wall(a,p,a+64,q,h=H,mat=mat)
            arch(s,a,center,r,218-4*j,H,64,mat)
            if version==2 and j in (1,3):
                stool(s,a+197,y+457,0,1,75)
                soft(s,a+123,y+419,148,.32,356)
            s.lamp(a-161,y+28,H,True,.745 if j!=2 else 0)
            for b in (-835,850):
                s.lamp(a+114,y+b,H,False,.41 if b>0 else .21,GREEN,'Fatigue')
                if j%2==0:s.door(a,y+(448 if b>0 else -448),W)
        for j,b in enumerate([-655,-432,417,727]):
            stool(s,X-184,y+b,0,.86,(-1 if b>0 else 1)*90)
        s.mark(tag,x+264,y,0,0)
        s.sound((x+1733,y-680,223),CLOCK,.231,.835)
    if which!='distance':path.append((X-193,y))
    path.append((X+54,y))
    s.walks.append((which,path))
    return X,y

def branch(s,x,y,h):
    """The join between two pieces of wallpaper is the only moving part.
    The room beyond is always physically present. Its approach is optional."""
    # x,y at the front face of the passage wall, looking -Y.
    framed=s.returnkind=='frame'
    z=247 if framed else 235
    t=68 if framed else 109
    end=y-1661
    s.floor(x-128,end,x+128,y)
    s.lid(x-128,end,x+128,y-32,z)
    for a in (x-159,x+128):
        s.wall(a,end,a+31,y-32,h=z)
    for a,b in ((x-159,x-t),(x+t,x+159)):
        s.wall(a,y-32,b,y,h=h)
    s.beam(x-t,y-32,x+t,y,z,h)
    if framed:
        s.jamb=(x,y-16,0)
        for d in (-1,1):
            s.block(x+d*71,y,123.5,S,6,247,2.8,'Iron')
        s.block(x,y,249.5,S,148,5,3,'Iron')
        s.lamp(x,y-273,z,True,.28,GREEN,'Fatigue')
    mid=y-481 if framed else y
    s.group='partition'
    half=128 if framed else t
    s.wall(x-half,mid-32,x+half,mid,h=z)
    if framed:
        s.clock(x,mid,174,S,'Clock2',30)
        s.outlet(x-74,mid,S)
    s.group=''
    # This marker is embedded in the panel, for pre/post collision tests.
    s.mark('InsideJoin',x,mid-16,0,-90,'Eight')
    s.mark('Before',x,y+184,0,-90,'One')
    s.mark('PastJoin',x,mid-289,0,-90,'Six')
    s.mark('SecondLook',x,mid+226 if framed else y+195,0,-90,'Seven')
    s.mark('Face',x,y+65,0,-90,'Four')
    s.changed.append((x-half,mid-32,x+half,mid))
    for j,dy in enumerate((689,1121,1510)):
        s.lamp(x,y-dy,z,False,(.193,0,.429)[j],GREEN,'Fatigue')
    # A tight, dim throat opens into a disproportionately bright cul-de-sac.
    far=end-1720;low=x-628;high=x+851;H=401
    s.floor(low,far,high,end)
    s.lid(low,far,high,end,H)
    s.wall(low-35,far,low,end,h=H,mat='Gold')
    s.wall(high,far,high+35,end,h=H,mat='Gold')
    s.wall(low,far-35,high,far,h=H,mat='Gold')
    s.wall(low,end,x-128,end+32,h=H,mat='Gold')
    s.wall(x+128,end,high,end+32,h=H,mat='Gold')
    s.beam(x-128,end,x+128,end+32,z,H,'Gold')
    s.sound((x,end-745,362),DRONE,.325,.71)
    s.sound((x+128,end-1122,218),CLOCK,.264,.83)
    for j in range(4):
        for b in (-371,82,622):
            s.lamp(x+b,end-203-416*j,H,True,.608 if b!=622 else .32,GREEN if j==2 else WARM)
    s.mark('Found',x,end-86,0,-87,'Three')
    k=s.acts[2]
    if k=='heap':
        heap(s,x+77,end-968,H,-86)
        stool(s,x-318,end-512,0,.97,90)
        stool(s,x+583,end-1174,0,.87,-46)
    elif k=='stop':
        stop(s,x,far+656,k=1.26,angle=-90)
        s.door(x,far,S)
        for i in (-1,1):s.column(x+425*i,far+546,92,209,h=H,mat='Gold')
    elif k=='arrows':
        for j in range(7):
            a,b=x+206*((j%3)-1),end-457-149*j
            prop(s,WAY,(a,b,0),1.33-.144*j,12 if j%2 else -12)
            soft(s,a,b+133)
    else:
        for j in range(8):
            a=x-489+167*j
            if k=='rows':
                s.door(a,far,S,40*j,mat='Oak',width=90,high=204-j*13)
                stool(s,a,far+316,0,.98,90)
            else:
                prop(s,CASTER,(a,far+292+114*(j%2),0),1.39-j*.147,-90)
                soft(s,a,far+526,214,.29,364)
        s.clock(x,far,343,S,'Clock',33)
    s.branch=(x,y,mid,end)

def passage(s,x,y,n):
    """One changing elbow at most. Other crossings stay physically unchanged."""
    h=263 if not n else 259
    f=120 if not n else 117
    if s.elbow==n:
        # Blind dogleg. The reveal can't be seen from the far trigger, even
        # looking backwards. Crossing the same trigger again has no effect.
        cx=x+731
        B=x+1380
        Y=y+923+((s.seed//47)%4)*98
        X=B+693
        s.floor(x,y-f,B+f,y+f)
        s.floor(B-f,y+f,B+f,Y-f)
        s.floor(B-f,Y-f,X,Y+f)
        s.lid(x,y-f,B+f,y+f,h)
        s.lid(B-f,y+f,B+f,Y-f,h)
        s.lid(B-f,Y-f,X,Y+f,h)
        s.wall(x,y-f-32,cx-159,y-f,h=h)
        s.wall(cx+159,y-f-32,B+f+32,y-f,h=h)
        s.wall(x,y+f,B-f,y+f+32,h=h)
        s.wall(B-f-32,y+f,B-f,Y+f,h=h)
        s.wall(B+f,y-f,B+f+32,Y-f,h=h)
        s.wall(B+f,Y-f-32,X,Y-f,h=h)
        s.wall(B-f-32,Y+f,X,Y+f+32,h=h)
        if s.change is not None:
            branch(s,cx,y-f,h)
        else:
            s.wall(cx-159,y-f-32,cx+159,y-f,h=h)
        s.observe=(cx,y,130)
        s.commit=(B,Y-278,136)
        s.mark('Beyond',B,Y-278,0,90,'Two')
        s.mark('Recall',B-153,y,0,196,'Five')
        s.mark('Turn',B,Y-51,0,0,'Nine')
        s.mark('Entry',x+105,y,0,0,'Zero')
        s.walks.append(('bend',[(x-46,y),(B,y),(B,Y),(X+76,Y)]))
        for a,b,on in [(282,0,.49),(705,0,.35),(1228,0,.31),(1380,398,.19),(1380,Y-y,.54),(1811,Y-y,.29)]:
            s.lamp(x+a,y+b,h,True,on,WARM,'Fluor' if on>.3 else 'Fatigue')
        s.clock(B+f,y,177,W,'Clock2',19)
        s.outlet(B-f,y+542,E)
        s.sound((B+68,Y-473,207),DUCT,.231,.79)
    else:
        X=x+395;Y=y
        s.floor(x,y-f,X,y+f)
        s.lid(x,y-f,X,y+f,h)
        for a in (y-f-32,y+f):s.wall(x,a,X,a+32,h=h)
        s.lamp(x+207,y,h,True,.23,GREEN,'Fatigue')
        s.walks.append(('inlet',[(x-48,y),(X+77,y)]))
    if n:s.beam(x,y-f,x+38,y+f,231,h,'Paper')
    a,b=stage(s,X,Y,s.acts[n],n)
    high=263 if not n else 231
    s.floor(a,b-f,a+398,b+f)
    s.lid(a,b-f,a+398,b+f,high)
    from branches import outlet,draft
    outlet(s,n,a,b,f,high)
    s.lamp(a+178,b,high,True,.211,WHITE,'Fatigue')
    s.walks.append(('outlet',[(a-56,b),(a+449,b)]))
    return draft(s,a+398,b,n)

def change(s,g):
    if s.change is None:return
    if hasattr(s,'jamb'):door(g,s.jamb,0)
    actors=s.circuits['partition'][0]
    assert actors
    clear=g.action('SeqAct_ChangeCollision',actors,g.m.enum('CollisionType','COLLIDE_NoCollision'),v=5)
    out,deps=g.outputs([('Out',[g.toggle(actors,0,True),clear],0.)])
    gate=g.node('SeqAct_Gate',g.m.boolean('bOpen',False)+out,deps)
    g.touch(s.observe,147,178,[(gate,1)])
    g.touch(s.commit,149,182,[gate])

def court(s,x,y):
    # A walkable section through three offices, or an upstairs landing lit
    # by an empty stairwell. Both leave the two outside bypasses open.
    well=s.hall==2
    X=x+3360;lo=y-1260;hi=y+1260
    H=398 if well else 737
    bottom=-640 if well else 0
    s.concourse=x,y
    s.lid(x,lo,X,hi,H)
    s.floor(x,lo,X,hi,bottom,'Carpet')
    from branches import concourse
    concourse(s,x,y,H,'Paper',37,bottom,'well' if well else 'landing')
    for a,d in [(x,E),(X-39,W)]:
        px=a+(39 if d==E else 0)
        s.wall(a,lo,a+39,y-117,bottom,H-bottom,'Oat',ends=[d,S])
        s.wall(a,y+117,a+39,hi,bottom,H-bottom,'Oat',ends=[d,N])
        if well:s.wall(a,y-117,a+39,y+117,bottom,-bottom,'Oat',ends=[d])
        s.beam(a,y-117,a+39,y+117,231,H,'Oat')
        s.plaque(px,y,265,d,66,23,'Dial','Iron',2,2)
        s.light(px+NORMAL[d][0]*112,y,263,.471,COLD,(-23,32),478)
        s.plaque(px,y-165,146,d,24,37,'LiftPanel','Iron',2,1)
    def slab(a,b,A,B,z):
        s.box((x+a,y+b,z-37,x+A,y+B,z),['Iron']*4+['Carpet','Linen'],step=17)
    def post(a,b,h0,h1):
        s.column(x+a,y+b,68,68,h0,h1-h0,'Linen',foot='Iron')
    def railing(a,b,wide,z,n,rise,tread):
        for u in [b+6,b+wide-6]:
            for j in range(0,n,2):
                cx=x+a+(j+.5)*tread
                tube(s,(cx,y+u,z+(j+1)*rise),(cx,y+u,z+84+(j+1)*rise),2.8,'Oak')
            tube(s,(x+a,y+u,z+84+rise*.5),(x+a+n*tread,y+u,z+84+rise*(n+.5)),5.8,'Oak',12)
    def flight(a,b,w,z):
        # Twenty 16 cm rises, open underside above the lower floor.
        for i in range(20):
            x0=x+a+36*i;h0=z+16*i
            s.box((x0,y+b,h0-21,x0+36,y+b+w,h0+16),['Bone']*4+['Carpet','Linen'],step=12)
            s.quad('Oak',(x0+5,y+b,h0+16.45),(0,w,0),(-5,0,0),step=17)
        s.structures.append((x+a,y+b+w*.5,z))
    if well:
        for z in (-320,0):
            slab(0,-1260,682,1260,z);slab(2678,-1260,3360,1260,z)
            for b in (-1260,846):slab(682,b,2678,b+414,z)
        for j,z in enumerate([-640,-320]):
            b=586 if j else -833
            slab(682,b,1320,b+243,z)
            slab(2040,b,2678,b+243,z+320)
            flight(1320,b,243,z)
            for sg in (-1,1):
                q=y+sg*1260;d=S if sg<0 else N
                for i in range(5):
                    cx=x+458+i*593
                    if i%2:s.door(cx,q,d,z,mat='Oak')
                    else:s.plaque(cx,q,z+156,d,61,54,'Vent','Iron')
                    s.lamp(cx,q-sg*199,z+283,False,.29+.085*j,WARM,'Fatigue')
                    if i!=2:s.wall(cx+215,q-387 if sg>0 else q,cx+263,q if sg>0 else q+387,z,283,'Gold')
            for u in [310,3020]:
                for v in (-657,64,676):
                    s.lamp(x+u,y+v,z+283,True,.41 if j else .27,WARM)
                s.door(x+(39 if u<500 else 3321),y,E if u<500 else W,z,'Oak')
            s.sound((x+2166,y-960,z+190),PIPES,.221,.826)
        for a in (602,2758):
            for b in (-874,874):post(a,b,-640,H)
        for j in range(4):
            for sign in (-1,1):
                a=x+837+j*531
                s.door(a,y+1260*sign,N if sign>0 else S,0,'Oak',99,214)
        # A flight that meets the suspended ceiling, with its top buried.
        for i in range(27):
            u=x+742+i*37;z=i*15
            s.box((u,y-1024,z-16,u+37,y-858,z+15),['Bone']*4+['Carpet','Linen'])
        stool(s,x+2527,y-931,0,.95,131)
        soft(s,x+2400,y-953)
        s.light(x+1610,y,-280,.592,(1.,.831,.527),(-170,132),1230,1)
        s.mark('Overlook',x+568,y+56,0,0,'LeftBracket')
        s.tilt['Overlook']=-4670
        s.mark('Under',x+537,y+18,-640,-15,'RightBracket')
        s.tilt['Under']=2862
    else:
        slab(1768,-1260,3360,1260,320)
        for b in (-1260,803):slab(0,b,1768,b+457,320)
        flight(1048,-141,282,0)
        railing(1048,-141,282,0,20,16,36)
        for u in [312,893,1778,2580,3046]:
            for v in (-817,817):post(u,v,0,320)
        for v in (-452,452):post(1808,v,0,320)
        for b in (-1055,1055):
            for u in (382,979,1557,2181,2814):
                s.lamp(x+u,y+b,283,True,.384,WARM)
                s.door(x+u,y+1260*(1 if b>0 else -1),N if b>0 else S,320,'Oak')
        for u in (2123,2872):
            for v in (-444,444):s.lamp(x+u,y+v,283,False,.286,GREEN,'Fatigue')
        # A single waiting chair at the head of the stairs, facing the player.
        stool(s,x+2452,y+29,320,1.27,3)
        soft(s,x+2256,y+36,532,.67,577)
        s.clock(X-39,y,514,W,'Clock2',49)
        for b in (-464,464):
            for u in (664,1226):
                prop(s,'P_Lights.LightCeiling_01.S_LightCeiling_01',(x+u,y+b,399),.79,90,False)
                for d in (-52,52):
                    tube(s,(x+u,y+b+d,398),(x+u,y+b+d,H),1.45,'Iron')
                s.light(x+u,y+b,376,.772,WARM,(16,57),706,1)
        s.mark('Overlook',x+437,y+642,0,-27,'LeftBracket')
        s.tilt['Overlook']=1141
        s.mark('Under',x+2111,y+136,320,167,'RightBracket')
        s.tilt['Under']=-1825
    for j in range(5):
        s.group='row'+str(j)
        cx=x+328+671*j
        for dy in (-1008,-530,0,508,974):
            s.lamp(cx,y+dy,H,True,.581 if well else .885,WARM if dy!=508 else GREEN,reach=1210)
        s.sound((cx,y-270,H-26),HUM,.247,.82+.041*j)
    s.group=''
    s.sound((x+1720,y+978,167),DUCT2,.24,.751)
    s.mark('Gallery',x+155,y,0,1,'Y')
    s.mark('GalleryEnd',X-271,y-25,0,178,'Backslash')
    return X,y
