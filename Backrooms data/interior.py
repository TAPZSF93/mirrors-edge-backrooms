"""Construction kit. All dimensions are in centimetres. 60 cm lay-in ceiling grid."""
from scene import *
E,W,S,N,UP,DOWN=range(6)
NORMAL=[axis(d//2,-1 if d%2 else 1) for d in range(6)]
RIGHT=[(0,-1,0),(0,1,0),(1,0,0),(-1,0,0)]
HD=(E,W,S,N)
HUM='A_Prop_ElecHum.A_Prop_LightHum'
DRONE='A_Prop_ElecHum.A_Prop_ElecHum_Indoor'
ELECTRIC='A_Prop_ElecHum.A_Prop_ElecTransformer_Indoor'
PIPES='A_Prop_Pipes.A_Prop_WaterDrip'
DUCT='A_Prop_AirVent.A_Prop_AirVent_Low_Indoor'
DUCT2='A_Prop_AirVent.A_Prop_AirVentTonal_Indoor'
CREAK='A_Ambience_BehindWalls.BehindWalls.WallCreaks'
PIPE2='A_Prop_Pipes.A_Prop_DeepPipeConstruction'
FRIDGE='A_Prop_AC.A_Prop_ACFridgeLiteQuiet'
CLOCK='A_Prop_Clock.A_Prop_Clock'
RELAY_OFF='A_SP09.Elevator_Relay.Off'
RELAY_ON='A_SP09.Elevator_Relay.On'
LIFT_TONE='A_SP01B.Arriving_Elevators.Ding'
LIFT_SWITCH='A_Props_Interactive.Elevator.Elevator_Button'
WARM=(1.,.946,.744)
WHITE=(1.,.98,.891)
GREEN=(.836,1.,.745)
COLD=(.71,.881,1.)
PINK=(1,.43,.251)
RED=(1,.088,.017)

class Plan(Scene):
    def floor(self,x,y,X,Y,z=0,mat='Carpet',depth=26,step=None):
        self.box((x,y,z-depth,X,Y,z),mat,[UP],step=step)
    def lid(self,x,y,X,Y,z=300,mat='Tile',step=None):
        self.box((x,y,z,X,Y,z+16),mat,[DOWN],step=step,gain=1.09)
    def wall(self,x,y,X,Y,z=0,h=300,mat='Paper',skirt=True,ends=HD,foot='Skirt',p=12):
        bb=(x,y,z,X,Y,z+h)
        self.box(bb,mat,ends)
        if not skirt:return
        # Cove base, independent of the wall's pattern.
        b=(x-1.45,y-1.45,z+.05,X+1.45,Y+1.45,z+p)
        for i in ends:
            if i in HD:
                self.quad(foot,*sides(b)[i],step=24,gain=.91)
        if p>=4:
            for i,t in enumerate([(X,y-1.4,z+p,X+1.45,Y+1.4,z+p+1),
                    (x-1.45,y-1.4,z+p,x,Y+1.4,z+p+1),
                    (x,Y,z+p,X,Y+1.45,z+p+1),
                    (x,y-1.45,z+p,X,y,z+p+1)]):
                if i in ends:self.quad('Iron',*sides(t[:2]+(z+p-1,)+t[3:5]+(z+p,))[UP],step=45,gain=.34)
    def column(self,x,y,wx=76,wy=None,z=0,h=300,mat='Paper',**kwargs):
        r=wx*.5;q=(wy or wx)*.5
        self.wall(x-r,y-q,x+r,y+q,z,h,mat,**kwargs)
    def partition(self,x,y,X,Y,z=0,h=102,mat='Paper',cap='Bone',skirt=True):
        self.wall(x,y,X,Y,z,h-4,mat,skirt)
        self.box((x-1.9,y-1.9,z+h-4,X+1.9,Y+1.9,z+h),cap,[*HD,UP],step=13)
    def beam(self,x,y,X,Y,bottom,top=300,mat='Paper',solid=True):
        self.box((x,y,bottom,X,Y,top),mat,[*HD,DOWN],solid)
    def place(self,x,y,z,side,w,h,mat,off=.44,step=13,gain=1,uv=None):
        o=add(add((x,y,z+h*.5),mul(RIGHT[side],-w*.5)),mul(NORMAL[side],off))
        return self.quad(mat,o,mul(RIGHT[side],w),(0,0,-h),uv,step=step,gain=gain)
    def block(self,x,y,z,side,w,h,d,mat,off=0,solid=False,cast=False,step=20,gain=1,front=True):
        point=add((x,y,z),mul(NORMAL[side],off+d*.5))
        half=(d*.5,w*.5,h*.5) if side<2 else (w*.5,d*.5,h*.5)
        self.box((*sub(point,half),*add(point,half)),mat,[i for i in range(6) if i!=(side^1) and (front or i!=side)],solid,cast,step,gain)
    def plaque(self,x,y,z,side,w,h,mat,trim='Iron',d=1.8,r=1,gain=1):
        self.block(x,y,z,side,w+2*r,h+2*r,d,trim,gain=gain)
        self.place(x,y,z,side,w,h,mat,off=d+(.72 if w<25 else 1.58),step=9,gain=gain)
    def outlet(self,x,y,side,z=36):
        self.plaque(x,y,z,side,8.6,13.1,'Outlet','Bone',.85,.25)
    def vent(self,x,y,z=300,mat='Vent',size=59.2):
        self.quad(mat,(x-size*.5,y-size*.5,z-1.4),(0,size,0),(size,0,0),step=18,gain=1.32)
    def lamp(self,x,y,z=300,turn=False,watts=.74,tint=WARM,mat='Fluor',size=1.,reach=960,off=None):
        w,h=59.0*size,119.2*size
        if turn:w,h=h,w
        o=(x-w*.5,y-h*.5,z-1.61)
        u=(0,h,0);v=(w,0,0)
        if not turn:o=add(o,u);u,v=v,mul(u,-1)
        if self.group or watts<=0:
            self.quad('Dark',o,u,v,step=24,gain=1.73)
            self.faces[-1].off_only=bool(self.group and watts>0)
        if watts<=0:return
        self.emit(mat,add(o,(0,0,-.43)),u,v)
        self.light(x,y,z-10,watts,tint,(w*.48,h*.48),reach,off)
    def screen(self,x,y,z,side,level=0,font='Exit'):
        self.block(x,y,z,side,60,24,8,'Iron')
        self.place(x,y,z,side,56,21,font,off=10.8)
        v=add((x,y,z),mul(NORMAL[side],13))
        self.light(*v,.099,(.29,1,.54),(-4,4),286,1.)
    def door(self,x,y,side,z=0,mat='Oak',width=101,high=218,number=True,clock=False):
        def at(t,u):return (*add((x,y,z+u),mul(RIGHT[side],t)),side)
        for sign in (-1,1):
            self.block(*at(sign*(width/2+4.5),high*.5),7.3,high,8.32,'Bone')
            self.block(*at(sign*(width/2+.2),(high-7)*.5),1.55,high-7,6.3,'Black')
        self.block(*at(0,high-3.65),width+2,7.3,8.31,'Bone')
        self.block(*at(0,high-8.5),width+2,2.4,6.4,'Black')
        self.block(*at(0,1.8),width+2,3.6,6.4,'Black')
        self.place(*at(0,high*.5-3),width-1,high-12,mat,6.52,step=9,uv=(0,0,1,1))
        self.block(*at(width*.34,102),8,26,2.3,'Nickel',6.55)
        self.block(*at(width*.34,103),4.5,4.5,6,'Iron',8.79)
        self.block(*at(width*.34-6,103),16,2.8,3.5,'Nickel',14.5)
        self.block(*at(0,1),width+8,2,9,'Iron',4.8)
        if number:
            self.block(*at(0,162),28,9.5,1.74,'Iron',6.4,front=False)
            self.place(*at(0,162),28,9.5,'Unit',8.15)
        if clock:self.clock(*at(0,high+32))
    def clock(self,x,y,z,side,mode='Clock',r=21):
        self.place(x,y,z,side,r*2,r*2,mode,5.41,step=10)
        self.block(x,y,z,side,r*2,r*2,5.4,'Black',front=False)
    def alcove(self,x,y,side,z=0):
        self.plaque(x,y,z+161,side,68,51,'Directory','Nickel',3.1,2.7)
