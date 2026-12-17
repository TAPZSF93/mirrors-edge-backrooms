"""Small, infrequent scenes on the walk between the office wings.
Coordinates below are relative to the centre line of the entrance.
"""
from interior import *
from threshold import (prop,shadow,soft,stool,arch,STOP,SOFA,CASTER,CHAIR,approach)
from ascent import net
from annex import tube

# The first draw is shared with the launcher. A repeated idea can vary in
# staging, but two clusters of signs or two hole fields don't share a walk.
FIRST=('stop','rows','couches','distance','heap','arrows','sockets','lean',
       'chair','steps','street','intake','twins','elbow','procession','rows')
SECOND=('steps','sockets','chair','elbow','procession','couches','twins','street')
SIGNS={'stop','lean','elbow','procession','intake','twins','arrows'}
FURNITURE={'heap','couches','chair','distance'}
WELLS={'steps','sockets','chair'}
def choose_rooms(s,sig,others):
    front=approach(sig)
    first=FIRST[(sig>>5)%len(FIRST)]
    # A perforated entrance and a 91 metre assembly hall are memorable
    # enough once. Don't immediately repeat their geometry in the wings.
    if front==0 and first=='sockets':first='rows'
    if front==5 and first=='street':first='intake'
    second=SECOND[(sig>>21)%len(SECOND)]
    r=random.Random(8488+s.seed*65737)
    def distinct(k):
        if (front==0 and k=='sockets') or (front==5 and k=='street'):return False
        return k!=first and not any(k in group and first in group for group in (SIGNS,FURNITURE,WELLS))
    if not distinct(second) or ((sig>>25)%4==1 and first not in ('heap','stop','distance','arrows','rows') and second!='street'):
        candidates=[k for k in FIRST[:15] if distinct(k) and k!='street']
        second=r.choice(candidates)
    third=next(k for k in others if k not in (first,second))
    s.acts=[first,second,third]
    s.section=front!=5 and (sig>>13)%6==4 and 'street' not in s.acts
    s.vignettes=[]
    s.shafts=[]

# Length, half width, ceiling. A narrower approach is part of the room.
SIZES={'elbow':(1490,513,297),'lean':(1660,539,316),
       'intake':(2370,841,335),'procession':(2660,954,372),
       'twins':(3220,649,335),'sockets':(2590,908,309),
       'steps':(2400,916,383),'couches':(2230,331,301),
       'chair':(3480,1220,476),'street':(4530,1194,946)}
def build(s,x,y,which,number,r):
    room=Room(s,x,y,which,number,r)
    if which=='street':
        from street import avenue
        avenue(room)
    else:getattr(room,which)()
    return room.close()

def sign(s,x,y,k=1,angle=0,tilt=0,reverse=False,tip=0,power=.37,kind=STOP):
    # The stock sign normally reads from local -X. Roll about that axis
    # so that the whole post leans with the octagon, rooted at carpet level.
    scale=(1.09*k,(-1 if reverse else 1)*1.34*k,k) if kind==STOP else k
    prop(s,kind,(x,y,-.55),scale,angle,True,tilt,tip)
    far=217*k
    a=math.radians(angle);b=math.radians(tilt);u=math.radians(tip)
    dx=-math.sin(b)*math.sin(a)-math.cos(b)*math.sin(u)*math.cos(a)
    dy=math.sin(b)*math.cos(a)-math.cos(b)*math.sin(u)*math.sin(a)
    dz=math.cos(b)*math.cos(u)
    for j in range(4):
        f=far*j/4
        shadow(s,x+dx*f,y+dy*f,dz*f,5,5,far*dz/4)
    shadow(s,x+dx*far,y+dy*far,dz*far-32*k,11*k,57*k,56*k)
    if kind==STOP:
        tube(s,(x,y,-1),(x+dx*7,y+dy*7,dz*7),3.83,'Iron',10)
        s.box((x-5.2,y-5.2,-1,x+5.2,y+5.2,1.2),'Iron',solid=False,gain=.42)
    soft(s,x-134,y+dy*far,far*dz,power*.69,376)

class Room:
    def __init__(self,s,x,y,kind,num,r):
        self.s=s;self.x=x;self.y=y;self.r=r;self.kind=kind
        self.d=r.choice((-1,1))
        self.n=r.randrange(3)
        self.tag='Big'+str(num)
        width,R,H=SIZES[kind]
        if kind=='street':H+=60*(self.n-1)
        elif kind=='twins':R+=self.n*102
        elif kind=='couches':R+=self.n*21
        elif kind=='lean':R+=self.n*72
        elif kind=='steps':H+=self.n*15
        self.length=width;self.H=H;self.R=R
        X=self.X=x+width;lo=y-R;hi=y+R
        self.mat=mat='Gold' if kind in ('twins','lean') else ('Oat' if kind in ('couches','chair') else 'Paper')
        rug='Damp' if kind in ('lean','elbow') else 'Carpet'
        self.path=[(x-49,y),(x+175,y)]
        s.stages.append((kind,x,y,X,R,H))
        s.vignettes.append((kind,self.n,self.d))
        if kind not in ('steps','chair','sockets','street'):
            s.floor(x,lo,X,hi,mat=rug)
        s.lid(x,lo,X,hi,H,mat='Linen' if kind=='couches' else 'Tile',step=21 if H>670 else None)
        from branches import stage_walls
        stage_walls(s,x,y,width,R,H,mat,36,num,kind)
        for p,d in ((x,E),(X-39,W)):
            s.wall(p,lo,p+39,y-117,h=H,mat=mat,ends=[d,S])
            s.wall(p,y+117,p+39,hi,h=H,mat=mat,ends=[d,N])
            s.beam(p,y-117,p+39,y+117,231,H,mat)
        s.outlet(x+39,y-232,E)
        s.mark('Room'+str(num),x+138,y,0,0)
        s.sound((x+188,y-61,H-28),HUM,.225,.855+.18*r.random())
    def close(self):
        self.path.extend([(self.X-149,self.y),(self.X+54,self.y)])
        self.s.walks.append((self.kind,self.path))
        return self.X,self.y
    def point(self,a,b):return self.x+a,self.y+b*self.d
    def way(self,*points):self.path.extend(self.point(*p) for p in points)
    def shot(self,a,b,deg=0,pitch=0):
        self.s.mark(self.tag,*self.point(a,b),0,deg*self.d)
        self.s.tilt[self.tag]=pitch
    def wall(self,a,b,A,B,H=None,mat=None):
        lo,hi=sorted((self.y+self.d*b,self.y+self.d*B))
        self.s.wall(self.x+a,lo,self.x+A,hi,h=H or self.H,mat=mat or self.mat)
    def lamp(self,a,b,watts=.72,tone=WARM,turn=True,size=1,reach=1000):
        self.s.lamp(*self.point(a,b),self.H,turn,watts,tone,'Fatigue' if watts<.28 else 'Fluor',size,reach)
    def post(self,a,b,k=1,angle=0,tilt=0,reverse=False,tip=0,power=.37,kind=STOP):
        sign(self.s,*self.point(a,b),k,self.d*angle,self.d*tilt,reverse,tip,power,kind)
    def elbow(self):
        s,x,y=self.s,self.x,self.y
        # The expected route ends in a sign. Turn past it, turn again.
        self.wall(39,176,841,self.R)
        self.wall(39,-self.R,422,-163)
        self.wall(812,-194,861,self.R)
        self.wall(860,146,1084,self.R)
        self.post(713,33,.87 if self.n else .96,self.n*5-4,0,True)
        s.screen(*self.point(812,118),251,W,font='ExitRev')
        s.door(*self.point(422,-322),E,mat='Linen',number=False)
        for a,b,p in ((251,7,.57),(655,-304,.18),(1073,-159,.33),(1285,282,.07)):self.lamp(a,b,p)
        s.plaque(*self.point(812,-117),55,W,65,49,'Grate')
        s.sound((*self.point(811,121),252),ELECTRIC,.142,.74)
        self.way((564,0),(564,-313),(1215,-313),(1215,0))
        self.shot(408,-28,7,-310)
    def lean(self):
        # Do not set the signs on a square grid. A few present their backs.
        s=self.s
        self.wall(1080,331,1155,self.R)
        self.wall(385,-self.R,495,-348)
        side=self.n-1
        items=[(428,181,.88,5,11),(704,-256,.74,1,-19),(857,272,1.11,181,-20),
               (1247,-210,.98,31,17),(1044,-392,.91,-29,-12),(1356,284,.84,162,-14)]
        for i,(a,b,k,o,t) in enumerate(items[:4+self.n]):
            self.post(a,b,k,o+side*8,t+side*4,i==1,tip=(i%3-1)*6,power=.159)
        self.lamp(607,132,.36,(1.,.79,.446),False,.55,689)
        self.lamp(1166,-307,.096,GREEN)
        self.lamp(233,-272,0)
        s.light(*self.point(699,183),193,.189,(1.,.71,.32),(30,30),522)
        s.sound((*self.point(1217,374),102),DRONE,.246,.614)
        self.shot(289,11,-3,-596)
    def procession(self):
        s=self.s
        map_sign='P_StreetSigns.SignStreet_01.S_SignStreet_01'
        garage='P_StreetSigns.SignGarage_01.S_SignGarage_01'
        other='P_StreetSigns.SignDirectional_04.S_SignDirectional_04'
        for j in range(6):
            for b in (-601,-23,562):
                self.lamp(210+j*426,b,.51 if j<3 else (.22 if j==4 else .094))
        for a,b in ((848,-717),(1603,745),(2123,-545)):
            self.wall(a,b-113,a+110,b+113)
        self.wall(1876,367,1948,self.R)
        items=[(641,-414,1.,-16,STOP),(906,453,.85,27,STOP),(1012,-217,1.23,8,garage),
               (1227,189,.93,-10,STOP),(1423,-461,.89,10,map_sign),
               (1448,376,1.03,9,other),(1726,-166,.86,-13,STOP),(822,613,.86,8,map_sign)]
        for j,(a,b,k,deg,m) in enumerate(items[:6+self.n]):
            self.post(a,b,k,deg+(self.n-1)*6,(-8 if j==3 else 0),j==1,kind=m)
        stool(s,*self.point(1867,-279),0,1,70*self.d)
        soft(s,*self.point(1729,-267),185,.267)
        s.plaque(*self.point(1876,504),168,W,52,72,'Inspect')
        s.sound((*self.point(1631,-403),181),DUCT,.17,1.106)
        self.shot(341,64,-4,-841)
    def twins(self):
        # Last two panels stop one whole lit bay before the pair.
        s=self.s;d=self.d
        for j in range(5):
            for b in (-265,265):
                self.lamp(256+383*j,b,.978 if j<3 else (.53 if j==3 else 0),WARM,True,1.26)
        self.wall(1804,398,1967,self.R)
        self.wall(1804,-self.R,1967,-398)
        self.wall(2621,-self.R,2695,255)
        self.post(2242,-181,1.07,-13,18+self.n*3,self.n==0,0,.339)
        self.post(2349,181,.94,18,-23-self.n*3,self.n==2,0,.261)
        self.lamp(2376,493,0)
        self.lamp(2931,421,.148,GREEN,False)
        s.sound((*self.point(2621,151),198),DUCT2,.233,.762)
        self.way((2490,0),(2490,391),(2950,391),(2950,0))
        self.shot(847,15,0,-301)
    def intake(self):
        # One serving hatch and one full-height opening into the same
        # unwired room. The sign is exactly on the axis of the opening.
        s,x,y,H=self.s,self.x,self.y,self.H
        a=886;A=a+62
        for b,B in ((-self.R,-555),(-305,-205),(205,self.R)):self.wall(a,b,A,B)
        lo,hi=sorted((self.point(0,-555)[1],self.point(0,-305)[1]))
        s.partition(x+a-6,lo,x+A,hi,h=102,cap='Oak')
        s.beam(x+a,lo,x+A,hi,221,H,self.mat)
        s.beam(x+a,y-205,x+A,y+205,265,H,self.mat)
        for i in (228,635):
            for j in (-526,0,509):self.lamp(i,j,.845,WHITE,False)
        self.post(1483,0,1.035,3-self.n*2,0,self.n==1,power=.448)
        self.wall(1795,-self.R,1861,75)
        l,k=sorted((self.point(0,-460)[1],self.point(0,-393)[1]))
        s.partition(x+1230,l,x+1620,k,h=116,cap='Oak')
        self.lamp(1302,0,0);self.lamp(2083,507,.195,GREEN)
        s.light(*self.point(1198,16),234,.091,WARM,(29,66),545)
        s.vent(*self.point(1660,393),H)
        s.plaque(*self.point(1795,-216),55,W,81,52,'Grate')
        self.way((1167,0),(1167,264),(2110,264),(2110,0))
        self.shot(306,-137,6,391)
    def apertures(self,holes):
        """Cut carpet into contiguous bands. Even the smallest shaft has
        real walls and a local recovery trigger, never a black decal."""
        s,x,y=self.s,self.x,self.y
        rectangles=[]
        for a,b,w in holes:
            u,v=self.point(a,b)
            rectangles.append((u-w/2,v-w/2,u+w/2,v+w/2))
        cuts=sorted({x,self.X,*[k for a,_,A,_ in rectangles for k in (a,A)]})
        for a,A in zip(cuts,cuts[1:]):
            near=y-self.R
            for v,V in sorted((b,B) for u,b,U,B in rectangles if u<=a and U>=A):
                s.floor(a,near,A,v)
                near=V
            s.floor(a,near,A,y+self.R)
        for a,b,A,B in rectangles:
            for lo,hi,dx,dy,d in ((a-19,b,a,B,E),(A,b,A+19,B,W),(a,b-19,A,b,S),(a,B,A,B+19,N)):
                s.wall(lo,hi,dx,dy,-636,636,self.mat,False,[d])
            s.floor(a,b,A,B,-620,'Black')
            s.shafts.append((a,b,A,B))
        a,b,A,B=rectangles[0]
        s.sound(((a+A)*.5,(b+B)*.5,-210),DUCT,.211,.663)
        net(s,min(r[0] for r in rectangles),min(r[1] for r in rectangles),
              max(r[2] for r in rectangles),max(r[3] for r in rectangles),x+227,y)
    def sockets(self):
        # Rows vary in number, spacing, missing cells and squareness of
        # the remaining walk. The outer bank always goes all the way round.
        s=self.s
        cols,rows,gap,pitch=((5,4,169,285),(6,4,137,249),(5,5,151,257))[self.n]
        start=(self.length-(cols-1)*pitch)/2
        holes=[(start+i*pitch,(j-(rows-1)/2)*pitch,gap)
                for i in range(cols) for j in range(rows)
                if self.n!=1 or (i,j) not in ((1,2),(3,1),(4,3))]
        self.apertures(holes)
        for i in range(6):
            for b in (-554,-11,568):
                self.lamp(216+i*432,b,.52 if i!=2 or b>=0 else .14,GREEN if self.n==1 else WARM)
        for i in (539,1557):
            self.wall(i,-self.R,i+127,-641)
        self.wall(2003,795,2208,self.R)
        s.outlet(*self.point(1557,-714),W)
        self.way((383,0),(383,695),(2314,695),(2314,0))
        self.shot(235,161,-4,-2160)
    def steps(self):
        s,x,y,H=self.s,self.x,self.y,self.H
        self.apertures([(908,247,274+24*self.n)])
        r=110
        self.wall(1443,-self.R,1530,-r)
        self.wall(1443,r,1530,self.R)
        arch(s,x+1443,y,r,212,H,87)
        self.wall(729,-454,1106,-365)
        l,k=sorted((self.point(0,-self.R)[1],self.point(0,-454)[1]))
        for j in range(math.ceil(H/16)):
            a=x+421+32*j
            s.box((a,l,0,a+32,k,16*(j+1)),['Bone']*4+['Carpet','Linen'],[W,E,UP,S,N])
        s.outlet(*self.point(1443,494),W)
        s.vent(*self.point(1208,-62),H)
        for j in (237,686,1080,1327,1873,2208):
            self.lamp(j,-76,.63 if j<=1327 else .18,WARM,False)
        self.lamp(304,-709,.45);self.lamp(1138,664,.374,GREEN)
        self.wall(1988,-self.R,2054,-236)
        self.lamp(1855,579,.41)
        self.shot(164,-132,-13,-1721)
    def chair(self):
        # An empty field of carpet. The inclined return disappears into
        # an impossibly short recess with its own low door in the back.
        s,x,y,H=self.s,self.x,self.y,self.H
        self.apertures([(1336,357,139+21*self.n)])
        a,b=self.point(1793,-219)
        if self.n==0:prop(s,CASTER,(a,b,0),1.17,157)
        elif self.n==1:prop(s,CHAIR,(a,b,0),1.04,257,material='P_Office.ChairLobby_01.MI_ChairLobby_01_Blue')
        else:stool(s,a,b,0,1.22,184)
        soft(s,a-166,b,227,.34,468)
        shadow(s,a,b,1,63,61,51)
        s.sound((a,b,114),CREAK,.124,.613)
        D=x+1740;E0=x+2800;U=216
        T,V=sorted((self.point(0,558)[1],self.point(0,self.R)[1]))
        s.quad('Carpet',(D,T,0),(E0-D,0,U),(0,V-T,0),solid=True,step=11)
        for i in range(10):
            shadow(s,D+(i+.5)*106,(T+V)*.5,-22,106,V-T,20+U*i/10)
        s.floor(E0,T,self.X-39,V,U)
        self.wall(1740,448,self.length-39,558)
        s.beam(D,T,self.X-39,V,352,H,'Paper')
        s.door(self.X-39,(T+V)*.5,W,U,'Oak',74,128,False)
        s.lamp(E0+216,(T+V)*.5,352,True,.077,GREEN,'Fatigue')
        self.wall(2793,-self.R,2910,-232)
        for j in range(8):
            for i in range(-3,4):
                if i>1 and j>=4:continue
                self.lamp(252+417*j,324*i,.63 if j<6 else .38,WARM,False,1.04,1422)
        s.vent(*self.point(1021,-732),H)
        s.light(D+279,(T+V)/2,305,.231,WARM,(41,62),697)
        self.shot(731,-42,1,-611)
    def couches(self):
        # One native couch, repeated until only a crooked aisle remains.
        # A few are stood on end. Keep both ends of the aisle in shadow.
        s=self.s
        for side in (-1,1):
            for j in range(5):
                x,y=self.point(333+416*j,side*self.R)
                o=90 if side*self.d<0 else -90
                prop(s,'P_Lights.LightWallMounted_01.S_LightWallMounted_01',(x,y,208),1.21,o,False)
                prop(s,'P_Lights.LightWallMounted_01.S_LightWallMounted_lampshade_01',(x,y,208),1.21,o,False)
                if (side,j)!=(1,3):
                    s.light(x,y-side*self.d*36,224,.491,(1.,.694,.419),(17,9),579)
                    soft(s,x,y-side*self.d*127,196,.16,443,(252,131,74))
        def couch(a,b,angle,k=1,tip=0,z=0,roll=0):
            x,y=self.point(a,b)
            # Slightly different ages of the same sun-faded upholstery.
            colors=((.288,.064,.028),(.167,.034,.018),(.375,.114,.051))
            tint=colors[(round(a/167)+self.n+(b<0))%3]
            prop(s,SOFA,(x,y,z),k,self.d*angle,True,roll*self.d,tip,tint)
            if abs(tip)>60:
                shadow(s,x,y,0,70*k,72*k,189*k)
            else:
                across=abs(math.cos(math.radians(angle)))<.62
                shadow(s,x,y,max(0,z),85*k if across else 180*k,180*k if across else 85*k,64*k)
        for j in range(7):
            a=428+j*247
            for b in (-1,1):
                if (j,b) in ((2,1),(4,-1)):continue
                slant=self.r.choice((-7,-2,2,6))
                couch(a+b*46,b*(self.R-83),slant+90*(b-1),self.r.uniform(.94,1.105))
        for a,b,o,k in [(427,-151,12,.91),(742,155,162,1.11),
                         (1225,-163,36,1.01),(1648,142,-9,.94),(1827,-142,156,1.07)]:
            couch(a,b,o+3*self.n,k)
        couch(933,-171,43,1.14,-83,118)
        couch(958,155,12,1.,0)
        couch(1403,-127,1,.94)
        couch(1441,206,161,1.1,87,115)
        couch(1852,213,23,1.03,29,102,8)
        couch(1408,-225,19,.96,9,98,-52)
        if self.n>0:couch(631,-244,-26,1.05,83,115,8)
        if self.n==2:couch(811,238,159,1.03,18,97,7)
        for j in range(5):s.vent(*self.point(270+435*j,106),self.H,'Vent',34)
        s.sound((*self.point(1177,-191),96),CREAK,.285,.68)
        self.lamp(2119,-73,.199,(1.,.84,.633))
        self.shot(245,-39,2,-1670)
