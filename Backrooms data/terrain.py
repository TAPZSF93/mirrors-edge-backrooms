"""Built-in-place circulation. u is distance down an office, v is right.
All ramps use traced triangles with positive Z normals. Each end has a
level turning pad, even when the only approach is through a side opening.
"""
from threshold import *
from layout import L
import hallways

class Bay:
    def __init__(self,w,t):
        self.w=w;self.s=w.s;self.t=t
        self.r=random.Random(t.salt)
        self.D=t.length*L;self.R=t.width*L//2
        self.a=374;self.b=self.D-374;self.m=self.D/2
        self.h=w.h;self.material=w.wallmat
        self.angle=(90*t.axis+180*(t.sign<0))%360
        self.flip=self.r.choice((-1,1))
        self.mat='Damp' if w.idx==1 else 'Carpet'
        self.walk=[];self.risky=False;self.lighted=[]
        self.tag='Port'+str(w.idx)+str(t.track)
        self.before=len(self.s.solid)
    def p(self,u,v,z):
        x,y=self.t.point(u,v)
        return self.w.x+x,self.w.y+y,z
    def bb(self,u,v,z,U,V,Z):
        a,b=self.p(u,v,z),self.p(U,V,Z)
        return tuple(map(min,a,b))+tuple(map(max,a,b))
    def vec(self,u,v,z):
        return sub(self.p(u,v,z),self.p(0,0,0))
    def face(self,angle):
        return (E,S,W,N)[int((self.angle+angle)%360//90)]
    def box(self,x,y,z,X,Y,Z,mat=None,cap=None,solid=True):
        m=mat or self.material
        if Z==self.h and z<Z and z>=0:self.lighted.append((x,X,y,Y,z,Z))
        self.s.box(self.bb(x,y,z,X,Y,Z),[m]*4+[cap or m,'Linen'],solid=solid)
    def slab(self,x,X,h=0,y=None,Y=None,z=None,mat=None,cap=None):
        y=-self.R if y is None else y
        Y=self.R if Y is None else Y
        self.box(x,y,h-29 if z is None else z,X,Y,h,mat,cap or self.mat)
        self.walk.append((x,X,y,Y,h,h))
    def bank(self,x,X,z,Z,y=None,Y=None):
        y=-self.R if y is None else y
        Y=self.R if Y is None else Y
        if z==Z:return self.slab(x,X,z,y,Y)
        assert 0<abs(Z-z)/(X-x)<=.52,(x,X,z,Z)
        o=self.p(x,y,z)
        u=self.vec(X-x,0,Z-z);v=self.vec(0,Y-y,0)
        self.s.quad(self.mat,o,u,v,solid=True,step=10)
        self.walk.append((x,X,y,Y,z,Z))
        self.s.slopes.append((o,u,v,self.t.name))
        # Only the sloping face can touch the pawn. These boxes just
        # approximate the occlusion beneath it for the lighting bake.
        for i in range(7):
            a=x+(X-x)*i/7
            top=z+(Z-z)*(i+(Z<z))/7
            self.s.box(self.bb(a,y,min(z,Z)-28,a+(X-x)/7,Y,top-1),'Iron',(),False,True)
    def contour(self,*nodes):
        for (a,z),(b,Z) in zip(nodes,nodes[1:]):self.bank(a,b,z,Z)
    def cap(self,a,b,low,y=None,Y=None,mat=None):
        self.box(a,-self.R if y is None else y,low,b,self.R if Y is None else Y,self.h,mat)
    def rail(self,x,h=94,w=47,y=None,Y=None,z=0):
        y=-self.R if y is None else y
        Y=self.R if Y is None else Y
        self.box(x,y,z,x+w,Y,h+z-4)
        self.box(x-1,y,h+z-4,x+w+1,Y,h+z,'Oak')
    def trim(self,x,X,v,z=0):
        self.s.quad('Oak',self.p(x,v-3,z+.5),self.vec(X-x,0,0),self.vec(0,6,0))
    def lamp(self,x,v,z,power=1,tint=WARM,turn=False):
        self.s.lamp(*self.p(x,v,z),bool(self.t.axis)^turn,power,tint,
                    'Fatigue' if power<.36 else 'Fluor',reach=max(840,z*2.55))
    def fall(self,x,X,y=None,Y=None,return_to=(202,0,0),angle=0):
        y=-self.R if y is None else y;Y=self.R if Y is None else Y
        self.risky=True
        u,v,_,U,V,_=self.bb(x,y,0,X,Y,1)
        self.s.floor(u,v,U,V,-557,'Black')
        # A tight array of trigger cylinders avoids resetting a player in
        # a sunken room on the other side of a paper-thin wall.
        nx=math.ceil((X-x)/274);ny=math.ceil((Y-y)/280)
        dx=(X-x)/nx;dy=(Y-y)/ny
        volumes=[(self.p(x+(i+.5)*dx,y+(j+.5)*dy,-409),math.hypot(dx,dy)*.5+3)
                 for i in range(nx) for j in range(ny)]
        self.s.resets.append((volumes,add(self.p(*return_to),(0,0,97)),self.angle+angle))
        self.s.sound(self.p((x+X)/2,(y+Y)/2,-247),DUCT2,.124,.715)
        if len(self.s.resets)<14:
            self.s.mark('Miss'+str(len(self.s.resets)),*self.p(x+dx/2,y+dy/2,65),self.angle)
    def frame(self,h):
        # Every room keeps its wing's wallpaper. Carry it above the
        # suspended ceiling or below the skirting where another floor shows.
        self.h=self.w.h if hallways.shared(self.t) else max(h,self.w.h)
        a,b,d,r=self.a,self.b,self.D,self.R
        if not hallways.shared(self.t):self.s.lid(*self.t.bounds(self.w),self.h)
        self.slab(0,a,z=-552)
        self.slab(b,d,z=-552)
        if self.h>self.w.h:
            for u,v,U,V in [(0,-r,d,-r+13),(0,r-13,d,r),(0,-r,13,r),(d-13,-r,d,r)]:
                self.box(u,v,self.w.h,U,V,self.h)
        for v in (-r,r-13):
            self.box(a,v,-560,b,v+13,0)
        # Close the small reveal between wall and raised ceiling.
        if self.h>self.w.h:
            for v in (-r+13,r-27):
                self.box(13,v,self.w.h,d-13,v+14,self.w.h+5,'Skirt')
        self.s.mark(self.tag,*self.p(151,0,0),self.angle)
        self.s.tilt[self.tag]=-1255
        self.s.mark(self.tag+'B',*self.p(self.D-155,0,0),self.angle+180)
        self.s.tilt[self.tag+'B']=-1422
    def ceiling(self):
        if hallways.lit(self.t):
            self.after=len(self.s.solid)
            return
        # Some banks are missing a fluorescent, or a single fixture is
        # still on below the elevation of the original offices.
        n=self.t.length
        h=self.h
        glow=self.r.choice((WARM,WARM,WHITE,GREEN))
        for i in range(n):
            x=200+i*420
            for v in ((-197,197) if self.R>300 else (self.r.choice((-37,0,37)),)):
                power=min(1.6,.64*(h/320)**1.18)*self.r.uniform(.85,1.13)
                if 0<i<n-1 and self.r.random()<.15:power*=.21
                if any(u-68<=x<=U+68 and y-55<=v<=Y+55 and z<h<=Z
                       for u,U,y,Y,z,Z in self.lighted):continue
                self.lamp(x,v,h,power,glow if i and i<n-1 else WARM,i%3!=0)
        if self.r.random()<.6:self.s.sound(self.p(self.m,0,h-54),HUM,.194,self.r.uniform(.72,1.01))
        self.after=len(self.s.solid)
    def side(self,x,z,v,sign=1,mat='Vent',w=64,h=43):
        self.s.plaque(*self.p(x,v,z),self.face(-90 if sign>0 else 90),w,h,mat,'Iron',2,.7)
    def wallrun(self,v,side):
        # One continuous collision plane runs from the approach into the
        # landing bank. No raised texture, baseboard or trim on this face.
        self.box(self.a,min(v,v+side*31),-552,self.b,max(v,v+side*31),self.h)
        self.s.mark(self.tag+'Run',*self.p(253,v-side*119,0),self.angle+side*6)
    def steps(self,a,b,y,Y,z,Z,n):
        assert abs(Z-z)/n<=32
        for i in range(n):
            h=z+(Z-z)*(i+(Z>z))/n
            x=a+(b-a)*i/n;X=a+(b-a)*(i+1)/n
            self.slab(x,X,h,y,Y,min(z,Z)-22)
            self.s.quad('Bone',self.p(x+.51,y,h+.51),self.vec(3.8,0,0),self.vec(0,Y-y,0))

def large(c,q):
    a,b,r,m,d,s=c.a,c.b,c.R,c.m,c.D,c.s
    c.frame([594,710,525,651,578,699,425,543][q])
    if q==0:
        # A stair rising toward a wall, a second flight falling away
        # alongside it. The last two missing steps create a diagonal jump.
        c.steps(a,1090,-r,-57,0,270,15)
        c.slab(1090,1281,270,-r,-57,-26)
        c.slab(1333,1518,242,57,r,-26)
        c.steps(1518,b,57,r,242,0,13)
        c.slab(a,1333,-139,57,r,-180)
        c.slab(1281,b,-139,-r,-57,-180)
        c.slab(a,b,-139,-57,57,-180)
        c.box(a,-54,-139,1022,54,c.h)
        c.box(1560,-54,-139,b,54,c.h)
        c.lamp(782,241,301,.49,WHITE)
        c.cap(a,941,301,57,r)
        c.cap(1650,b,301,-r,-57)
        c.lamp(1885,-204,301,.36)
    elif q==1:
        # The run-up disappears under the room the player needs to reach.
        # The side wall is solid at ground level and pierced above it.
        lip=1020;face=1328;z=350
        c.slab(a,face,0,-r,0,-528)
        c.slab(a,lip,z,-r,0,z-43)
        c.box(face,-r,-520,face+52,12,c.h)
        c.box(a,-15,-520,face,22,z)
        c.box(a,-15,z,503,22,c.h)
        c.box(lip-25,-15,z,face,22,c.h)
        c.box(a,-15,z-31,face,22,z)
        c.slab(a,lip,z,22,r,-521)
        c.cap(a-28,a,0,0,r)
        c.lamp(742,-202,z-43,.61)
        c.slab(1228,1531,237,47,r,-519)
        c.slab(1724,1941,117,12,r,-519)
        c.slab(1380,b,0,-r,12,-530)
        c.fall(lip,b,12,r,(718,208,z))
        c.box(1380,0,0,1852,12,c.h)
        c.s.mark(c.tag+'Top',*c.p(611,198,z),c.angle)
    elif q==2:
        near=m-451;far=m+451
        c.slab(a,near,z=-532);c.slab(far,b,z=-532)
        k=c.flip
        c.wallrun((r-34)*k,k)
        c.fall(near,far)
        for x in (near+129,m,far-129):
            y=-k*(r-29)
            c.box(x-45,min(y,y+k*138),-553,x+45,max(y,y+k*138),c.h,'Oat')
            s.clock(*c.p(x,y+k*138,82),c.face(90*k),'Clock2',24)
    elif q==3:
        # View of a familiar office beyond a window one floor too high.
        c.slab(a,a+308,117,z=-29)
        c.slab(a+308,m-237,228,z=-22)
        c.slab(m-237,m+239,328,z=-26)
        c.slab(m+239,b-312,207,z=-21)
        c.slab(b-312,b,95,z=-25)
        for v,V in ((-r,-151),(151,r)):c.box(m-65,v,328,m+62,V,c.h)
        c.cap(m-65,m+62,551,-151,151)
        for i in (-1,1):
            c.side(m+i*453,367,-r+24,-1,'Inspect',77,103)
    elif q==4:
        # Two halves of the same corridor have slipped vertically. The
        # continuous carpet rising on one side is a ceiling on the other.
        c.bank(a,1099,0,246,-r,-32)
        c.slab(1099,1276,246,-r,-32,-505)
        c.slab(1344,1501,194,32,r,-505)
        c.bank(1501,b,194,0,32,r)
        c.box(a,-32,-552,1035,32,c.h)
        c.box(1593,-32,-552,b,32,c.h)
        c.box(1035,-32,-552,1099,32,203)
        c.box(1501,-32,-552,1593,32,153)
        c.box(a,-r,-552,1099,-32,-3)
        c.box(1501,32,-552,b,r,-3)
        c.fall(a,1344,32,r);c.fall(1276,b,-r,-32)
        c.fall(1099,1501,-32,32)
        c.slab(a,951,-165,32,r,-509)
        c.slab(1614,b,-165,-r,-32,-509)
        c.cap(a,868,241,32,r)
        c.lamp(636,208,241,.387)
        c.cap(1693,b,241,-r,-32)
        c.lamp(1883,-207,241,.321)
    elif q==5:
        # A carpeted void sliced by a row of unfinished office balconies.
        c.fall(a,b)
        for j,(x,X,v,V,z) in enumerate([(a,688,-r,62,110),(875,1196,-73,r,214),
                (1388,1673,-r,82,226),(1854,b,-47,r,116)]):
            c.slab(x,X,z,v,V,z-57)
            y=v if j%2==0 else V-43
            c.box(x,y,z,X,y+43,c.h)
            c.lamp((x+X)/2,(v+V)/2,z-57,.18,GREEN)
        c.s.sound(c.p(1462,202,-238),PIPES,.173,.767)
    elif q==6:
        # The carpet is missing from the centers of identical bays.
        c.fall(a,b)
        span=(b-a)/4
        for i in range(4):
            x=a+i*span
            for v,V in [(-r,-286),(-68,68),(286,r)]:
                c.slab(x,x+span-126,0,v,V,-552)
            c.slab(x+span-126,x+span,0,-r,r,-552)
        for i in range(3):
            k=1 if i%2 else -1
            x=a+(i+.85)*span
            c.box(x-43,-64,-547,x+43,64,c.h)
            c.box(x-43,min(k*r,k*274),-547,x+43,max(k*r,k*274),c.h)
    else:
        # A turn hidden behind a tall strip of wallpaper.
        c.bank(a,923,0,151,-r,0)
        c.slab(923,1280,151,-r,0,-16)
        c.slab(1280,b,0,-r,0,-31)
        c.slab(a,1003,0,0,r,-31)
        c.slab(1003,1448,151,0,r,-24)
        c.bank(1448,b,151,0,0,r)
        c.box(a,-21,-18,961,21,c.h)
        c.box(1371,-21,-18,b,21,c.h)
        c.rail(1114,86,61,-r,14,151)
        c.rail(1268,86,61,18,r,151)
        c.cap(1555,1789,257,-r,0)
        c.cap(527,804,259,0,r)
        c.s.door(*c.p(1536,21,170)[:2],c.face(90),170,number=False,width=76,high=184)

def long(c,q):
    a,b,r,m=c.a,c.b,c.R,c.m
    c.frame([484,445,338,528,328,362,557,492][q])
    if q==0:
        z=math.floor((m-a-169)*.299)
        c.bank(a,m-169,0,z)
        c.bank(m+169,b,z,0)
        c.box(m-196,-r,-555,m-169,r,z-10)
        c.box(m+169,-r,-555,m+196,r,z-10)
        c.fall(m-169,m+169)
    elif q==1:
        near=m-432;far=m+432
        c.slab(a,near,z=-542);c.slab(far,b,z=-542)
        c.fall(near,far)
        c.wallrun((r-34)*c.flip,c.flip)
        for u in [m-295,m,m+295]:
            c.side(u,-96,-c.flip*(r-14),-c.flip,'Louvre',145,144)
        c.s.sound(c.p(m,0,-145),DUCT,.152,.661)
    elif q==2:
        c.contour((a,0),(m-205,-175),(m+205,-175),(b,0))
        for x,z in [(m-381,111),(m-88,-29),(m+257,100)]:
            c.cap(x,x+157,z)
        c.lamp(m,0,-29,.18,GREEN,True)
        c.side(m,149,r-23,1,'Grate',133,62)
    elif q==3:
        c.bank(a,m-276,0,158)
        c.slab(m-276,m+276,158,-72,72,-542)
        c.bank(m+276,b,158,0)
        for x in (m-276,m+246):
            c.box(x,-r,-548,x+30,r,158)
        c.fall(m-246,m+246)
        for v in (-68,68):c.trim(m-276,m+276,v,158)
    elif q==4:
        c.contour((a,0),(m-264,-158),(m+264,-158),(b,0))
        c.rail(m-256,91,46,z=-158)
        c.rail(m+203,101,47,z=-158)
        c.s.sound(c.p(m,0,-65),PIPES,.17,.816)
        for k in (-1,1):c.side(m,-63,k*(r-14),k,'Louvre',148,114)
    elif q==5:
        c.fall(a,b)
        c.slab(a+171,m-117,-105,-r,97,-541)
        c.slab(m+117,b-174,-97,-61,r,-541)
        c.cap(a+111,a+347,235,mat='Linen')
        c.cap(b-398,b-157,237,mat='Linen')
    elif q==6:
        c.fall(a,b)
        for i in range(3):
            x=a+(b-a)*i/3;z=(99,221,128)[i]
            v,V=(-r,86) if i!=1 else (-83,r)
            c.slab(x+62,x+(b-a)/3-62,z,v,V,-532)
        c.cap(m-68,m+67,287,-r,-113)
    else:
        rise=int((m-a-147)*.298)
        c.contour((a,0),(m-236,rise-51),(m+56,rise-51),(m+237,rise),(b,0))
        c.cap(m-166,m+34,rise+93)
        c.side(m-67,rise+51,r-24,1,'Socket',11,19)
        c.s.sound(c.p(m,-92,rise+99),ELECTRIC,.14,.744)

def middle(c,q):
    a,b,r,m=c.a,c.b,c.R,c.m
    c.frame([336,466,317,532,372,491,326,312,345,359,474,517,337][q])
    if q==0:
        c.contour((a,0),(m-107,-137),(m+107,-137),(b,0))
        c.rail(m-28,99,56,z=-137)
    elif q==1:
        z=math.floor((m-a-115)*.345)
        c.bank(a,m-115,0,z)
        c.bank(m+115,b,z,0)
        c.fall(m-115,m+115)
        c.box(m-139,-r,-545,m-115,r,z-10)
        c.box(m+115,-r,-545,m+139,r,z-10)
    elif q==2:
        c.slab(a,b)
        c.cap(a+20,a+109,24,-r,28)
        c.cap(m-57,m+57,30,-12,r)
        c.cap(b-185,b-15,143)
    elif q==3:
        c.bank(a,m-114,0,116)
        c.slab(m-114,m+148,223,z=-30)
        c.slab(m+148,b,116,z=-32)
    elif q==4:
        c.slab(a,m-197,z=-544);c.slab(m+197,b,z=-544)
        c.fall(m-197,m+197)
        for v in (-1,1):c.side(m,-128,v*(r-14),v,'Vent',99,99)
    elif q==5:
        c.slab(a,m-184,99,z=-37)
        c.slab(m-184,m+183,196,z=-38)
        c.slab(m+183,b,98,z=-33)
        c.cap(m-80,m+82,344)
    elif q==6:
        c.slab(a,a+229,-87,z=-520)
        c.slab(a+229,b-230,-197,z=-538)
        c.slab(b-230,b,-102,z=-521)
        c.box(a+229,-r,-197,m,-17,c.h)
        c.box(m+147,47,-197,b-231,r,c.h)
        c.s.sound(c.p(m,-16,-69),DUCT,.221,.74)
    elif q==7:
        c.contour((a,0),(m-150,-142),(m+150,-142),(b,0))
        c.cap(m-114,m+114,6,mat='Oat')
        c.lamp(m,0,6,.21,WHITE,True)
    elif q==8:
        c.slab(a,b)
        c.rail(a+67,88,53)
        c.rail(b-127,119,52)
    elif q==9:
        c.fall(a,b)
        k=c.flip
        y,Y=sorted((k*r,k*35))
        c.slab(a,b,68,y,Y,-525)
        c.trim(a,b,k*43,68)
        c.cap(m-39,m+39,299,y,Y)
        for x in (a+167,b-181):c.side(x,-76,-k*(r-14),-k,'Louvre',173,157)
    elif q==10:
        c.steps(a,m-143,-r,r,0,138,7)
        c.steps(m+143,b,-r,r,138,0,7)
        c.fall(m-143,m+143)
    elif q==11:
        c.slab(a,m-161,84,z=-23)
        c.slab(m-161,m+162,169,z=-23)
        c.slab(m+162,b,81,z=-23)
        c.cap(m-99,m+99,319)
        for v,V in ((-r,-109),(109,r)):c.cap(m-99,m+99,166,v,V)
    else:
        c.steps(a,m-91,-r,r,0,-121,7)
        c.fall(m-91,m+129)
        c.bank(m+129,b,-126,0)
        c.box(m+129,-r,-545,m+163,r,-127)

def short(c,q):
    a,b,r,m=c.a,c.b,c.R,c.m
    c.frame([361,300,342,334,326,468,359,312,354,330,314,333,321,450,315,447,352,386][q])
    if q in (0,1,4,6,7,16):c.slab(a,b)
    if q==0:
        c.rail(m-51,88,98)
        c.cap(m-36,m+42,307)
        for v,V in [(-r,-132),(132,r)]:c.cap(m-38,m+41,0,v,V)
    elif q==1:
        c.cap(a+56,b-61,146,mat='Linen')
        c.lamp(m,0,146,.13,WHITE,True)
    elif q==2:
        c.slab(a,b,77,z=-23)
        c.cap(m-113,m+114,227)
        for v,V in ((-r,-103),(103,r)):c.cap(m-113,m+114,76,v,V)
    elif q==3:
        c.slab(a,b,-133,z=-196)
        c.side(m,-45,r-13,1,'Louvre',165,71)
    elif q==4:
        c.rail(m-53,116,106)
    elif q==5:
        c.slab(a,m+38,144,z=-28)
        c.slab(m+38,b,62,z=-31)
        c.cap(m+38,b,62,47,r)
    elif q==6:
        c.rail(a+33,70,31)
        c.rail(b-62,76,29)
    elif q==7:
        c.cap(a+20,a+68,0,-r,19)
        c.rail(b-89,101,52,-33,r)
    elif q==8:
        c.contour((a,0),(m-97,62),(m+97,62),(b,0))
        c.cap(m-83,m+83,210)
    elif q==9:
        c.fall(a,b)
        c.slab(m-101,m+101,48,-104,104,-539)
    elif q==10:
        c.fall(a,m)
        c.slab(m,b,-105,z=-520)
    elif q==11:
        c.contour((a,0),(m-58,-66),(m+58,-66),(b,0))
        for i in range(5):
            p=m-180+72*i
            c.cap(p,p+72,107+abs(i-2)*19)
    elif q==12:
        c.fall(a,b)
        c.slab(a,b,0,-59,59,-538)
        for k in (-1,1):c.trim(a,b,k*55)
    elif q==13:
        c.slab(a,m+27,104,z=-28)
        c.slab(m+27,b,183,z=-28)
    elif q==14:
        c.slab(a,m-148,0,z=-544)
        c.slab(m+148,b,0,z=-544)
        c.fall(m-148,m+148)
    elif q==15:
        c.slab(a,b,161,z=-28)
        c.cap(m-52,m+52,391)
        c.lamp(m,0,391,.41)
    elif q==16:
        c.cap(a+23,m-65,136,-r,89)
        c.cap(m+53,b-19,149,-98,r)
    else:
        c.slab(a,b,121,z=-30)
        c.cap(m-62,m+62,271)
