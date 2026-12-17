"""Paired office suites in the two continuous floor networks.
Coordinates are cm, +x follows a room, y can reflect independently of the maze.
"""
from interior import *
from threshold import soft,prop,stool,shadow,SOFA,CASTER,HANDSET,LOCKERS,FILING,TRANSIT,CHAIR,STOP
from annex import tube
from fixtures import linearpos

PAPER_STACK='P_Office.PaperStack_01.S_PaperStack_01'
CARTON='P_Maintenance.CardboardBox_01.S_CardboardBox_01a'
STACK='P_Maintenance.CardboardBoxes_03.S_CardboardBoxes_03'
BENCH='P_Subway.BenchSubway_01.S_BenchSubway_01'
BOOTH='P_Streets.PhoneBooth_01.S_PhoneBooth_01'
TV='P_Office.LargeScreenTV_01.S_LargeScreenTV_01'
MONITOR='P_Office.Monitor_01.S_Monitor_01'
DESK='P_Office.DeskOffice_01.S_DeskOffice_01'
RADIO='P_Office.Radio_01.S_Radio_01'
DESK_PAINT=['P_Office.DeskOffice_01.M_DeskOffice_01',
            ('P_Office.DeskOffice_01.M_DeskOffice_01','411260688d71b64b8d2784790bbb7092',(.192,.124,.06))]
LOCKER_PAINT=[('P_Office.Lockers_01.M_Lockers_01','d6c79eebdd8f6d46a16a3c9b032ce912',(.119,.192,.158))]
CABINET='P_Office.OfficeCabinet_01.S_OfficeCabinet_01'
# Mesh origin offsets in the installed PC packages. Positions passed to prop()
# refer to the middle of the footprint, including after a 180-degree turn.
OFFSETS={LOCKERS:(64,32),FILING:(64,32),BOOTH:(0,39),BENCH:(0,-4.55),
         MONITOR:(2.15,14.34),DESK:(.5,0),CARTON:(.38,0)}
MOON=(.66,.81,1.)
SICK=(.95,1.,.655)
HONEY=(1.,.739,.371)

class Catalog(dict):
    def __init__(self):
        super().__init__()
        self.builders={}
    def plan(self,key,name,width,height,wall=None,rug=None,form='flat'):
        def bind(f):
            assert key not in self
            self[key]=(name,width,height,wall,rug,form)
            self.builders[key]=f
            return f
        return bind
    def draw(self,key,room):
        self.builders[key](room)

class Suite:
    def __init__(self,s,tag,name,origin,flip,D,R,H,wall='Paper',rug='Carpet',seed=0):
        self.s,self.name,self.tag=s,name,tag
        self.x,self.y,self.z=origin
        self.D,self.R,self.H,self.k=D,R,H,flip
        self.mid=D*.5
        self.wallmat,self.rug=wall,rug
        self.r=random.Random(seed)
        self.start=len(s.solid)
        self.first=len(s.props)
        self.slopes=[]
        self.path=[]
        self.special=[]
        self.lit=0
        self.entry=self.leave=0
    def at(self,x,y,z=0):
        return self.x+x,self.y+self.k*y,self.z+z
    def bb(self,x,y,z,X,Y,Z):
        assert x<X and y<Y and z<Z,(self.name,x,y,z,X,Y,Z)
        if self.k<0:y,Y=Y,y
        return (*self.at(x,y,z),*self.at(X,Y,Z))
    def side(self,d):
        return d^int(d in (S,N) and self.k<0)
    def mark(self,suffix,x,y,z=0,turn=0,tilt=-390):
        key=self.tag+suffix
        self.s.mark(key,*self.at(x,y,z),turn*self.k)
        self.s.tilt[key]=tilt
    def slab(self,x,y,X,Y,z=0,mat=None,depth=17,step=15):
        a,b,c,A,B,C=self.bb(x,y,z-depth,X,Y,z)
        self.s.floor(a,b,A,B,C,mat or self.rug,depth,step)
    def lid(self,x,y,X,Y,z=None,mat='Tile',step=16):
        h=self.H if z is None else z
        a,b,c,A,B,C=self.bb(x,y,h,X,Y,h+16)
        self.s.lid(a,b,A,B,c,mat,step=step)
    def box(self,x,y,z,X,Y,Z,mat=None,solid=True,cast=True,step=14,faces=(0,1,2,3,4,5)):
        self.s.box(self.bb(x,y,z,X,Y,Z),mat or self.wallmat,[self.side(i) for i in faces],solid,cast,step)
    def wall(self,x,y,X,Y,z=0,h=None,mat=None,foot='Skirt',ends=HD):
        h=self.H if h is None else h
        a,b,c,A,B,C=self.bb(x,y,z,X,Y,h)
        self.s.wall(a,b,A,B,c,C-c,mat or self.wallmat,ends=[self.side(i) for i in ends],foot=foot)
    def counter(self,x,y,X,Y,h=98,z=0,mat=None,cap='Oak'):
        a,b,c,A,B,C=self.bb(x,y,z,X,Y,h)
        self.s.partition(a,b,A,B,c,C-c,mat or self.wallmat,cap)
    def island(self,x,y,X,Y,z,b=0,top=None,mat=None):
        self.box(x,y,b,X,Y,z,[mat or self.wallmat]*4+[top or self.rug,'Linen'])
    def slope(self,x,X,y,Y,z,Z,mat=None):
        assert x<X and y<Y and 0<abs(Z-z)/(X-x)<=.52
        o=self.at(x,y if self.k>0 else Y,z)
        u=(X-x,0,Z-z);v=(0,Y-y,0)
        self.s.quad(mat or self.rug,o,u,v,solid=True,step=11)
        self.slopes.append((x,X,y,Y,z,Z))
        n=math.ceil((X-x)/55)
        for i in range(n):
            a=x+(X-x)*i/n
            h=z+(Z-z)*(i+(Z<z))/n
            self.box(a,y,min(z,Z)-28,x+(X-x)*(i+1)/n,Y,h,'Carpet',False,True,faces=())
    def stair(self,x,X,y,Y,z,Z,count,mat=None):
        assert 0<abs(Z-z)/count<=18 and (X-x)/count>=27
        for j in range(count):
            a=x+(X-x)*j/count;b=x+(X-x)*(j+1)/count
            h=z+(Z-z)*(j+(Z>z))/count
            self.island(a,y,b,Y,h,min(z,Z)-17,mat)
            lip=a if Z>z else b-3.5
            self.box(lip,y,h-.7,lip+3.5,Y,h+.53,'Bone',False,False,step=23,faces=[UP])
    def panel(self,x,y,z,d,w,h,mat,off=1.,gain=1,uv=None):
        self.s.place(*self.at(x,y,z),self.side(d),w,h,mat,off,step=16,gain=gain,uv=uv)
    def sign(self,x,y,z,d,w,h,mat,trim='Iron',gain=1):
        self.s.plaque(*self.at(x,y,z),self.side(d),w,h,mat,trim,2.6,1.15,gain)
    def door(self,x,y,d,z=0,mat='Oak',w=101,h=218,number=True):
        self.s.door(*self.at(x,y)[:2],self.side(d),self.z+z,mat,w,h,number)
    def clock(self,x,y,z,d,r=22,kind='Clock2'):
        self.s.clock(*self.at(x,y,z),self.side(d),kind,r)
    def tube(self,a,b,r=2,mat='Iron',facets=7):
        tube(self.s,self.at(*a),self.at(*b),r,mat,facets)
    def light(self,x,y,z,p=.64,tint=WARM,radius=830,size=(-27,31)):
        self.s.light(*self.at(x,y,z),p,tint,size,radius)
    def lamp(self,x,y,p=.71,tint=WARM,turn=True,size=1,z=None,mat=None,reach=907):
        h=self.H if z is None else z
        self.s.lamp(*self.at(x,y,h),turn,p,tint,mat or ('Fatigue' if p<.34 else 'Fluor'),size,reach)
        self.lit+=int(p>0)
    def grid(self,n,m,p=.71,tint=WARM,turn=True,missing=(),z=None,ax=0,ay=0):
        for j in range(m):
            for i in range(n):
                x=ax+(self.D-2*ax)*(i+.5)/n;y=(self.R-ay)*((2*j+1)/m-1)
                self.lamp(x,y,p*self.r.uniform(.9,1.09) if (i,j) not in missing else 0,tint,turn,z=z)
    def sound(self,x,y,z,cue=HUM,volume=.21,pitch=.85):
        self.s.sound(self.at(x,y,z),cue,volume,pitch)
    def fill(self,x,y,z=194,p=.57,r=674,col=(255,239,202)):
        soft(self.s,*self.at(x,y,z),p,r,col)
    def prop(self,key,x,y,z=0,k=1,a=0,solid=True,roll=0,pitch=0,material=None):
        sx,sy=OFFSETS.get(key,(0,0))
        rot=a*self.k
        pt=linearpos(self.at(x,y,z),rot,sx*k,sy*k)
        prop(self.s,key,pt,k,rot,solid,roll*self.k,pitch,material)
    def seat(self,x,y,z=0,k=1,a=0,flip=False,solid=True):
        stool(self.s,*self.at(x,y,z),k,a*self.k,flip=flip,solid=solid)
        if not flip:shadow(self.s,*self.at(x,y,z+5),39*k,39*k,66*k)
    def portal(self,x,X,y,lo,hi,f,h,base=0,top=None,mat=None,trim=None):
        top=self.H if top is None else top
        assert lo<y-f and hi>y+f and h<top-base,(self.tag,lo,y,hi,f,top,base,h)
        self.wall(x,lo,X,y-f,base,top,mat)
        self.wall(x,y+f,X,hi,base,top,mat)
        self.box(x,y-f,base+h,X,y+f,top,mat,faces=[E,W,DOWN])
        if trim:
            for a in (y-f,y+f):
                self.box(x-2,a-3,base,X+2,a+3,base+h+6,trim,False,False)
            self.box(x-2,y-f+3,base+h,X+2,y+f-3,base+h+6,trim,False,False)
    def frame(self,entry,leave,near,far,floor=True,lid=True,sidewalls=True,mat='Tile'):
        d,r=self.D,self.R
        self.entry,self.leave=entry,leave
        if floor:self.slab(0,-r,d,r)
        if lid:self.lid(0,-r,d,r,mat=mat)
        if sidewalls:
            self.wall(0,-r-24,d,-r,ends=[S])
            self.wall(0,r,d,r+24,ends=[N])
        self.portal(0,30,entry,-r,r,*near)
        self.portal(d-30,d,leave,-r,r,*far)
        self.mark('',104,entry,turn=math.degrees(math.atan2(-entry,min(660,d*.43))))
        self.mark('Back',d-109,leave,turn=180+math.degrees(math.atan2(leave,min(660,d*.43))))
    def done(self):
        self.stop=len(self.s.solid)
        self.last=len(self.s.props)
        assert self.lit or self.special,self.name
        self.s.suites.append(self)
