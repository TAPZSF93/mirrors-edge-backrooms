"""Mandatory crossings where the office plan opens into the space between wings.
All measurements are in centimetres. No custom movement or use bindings.
"""
from dataclasses import dataclass
from interior import *
from threshold import signature,stool,soft
from swing import suspend

NAMES=('The long aisle','Carbon copy','Island of light','False front',
       'Half the ceiling','East extension','After hours','Under the carpet')
# The launcher compares these positions without generating a whole map.
BARS=((0,3),(1,3),(1,2),(0,1),(0,2),(2,3))
@dataclass
class Crossing:
    name:str
    style:int
    kind:str
    before:float
    after:float
    width:int
    height:int
    hand:int
    span:int
    salt:int
    combo:str=''
    rise:int=0
    poles:tuple=()
    def build(self,s,x,y,f,h):
        if self.combo=='wall':
            from relay import build
            return build(self,s,x,y,f,h)
        r=random.Random(self.salt)
        sign=r.choice((-1,1))
        H=self.height
        X=x+self.span
        a=x+self.before
        b=X-self.after
        t=self.style
        # Through the middle of the maze the next corridor can come off
        # a different part of the far wall. Leave an unbroken landing
        # directly opposite the takeoff for running and reverse travel.
        R=self.width/2
        offset=sign*min(R-402,r.choice((0,60,120)) if R<720 else r.choice((0,120,180,240)))
        lo=y+offset-R; hi=y+offset+R
        self.x,self.y,self.X=x,y,X
        self.lo,self.hi=lo,hi
        self.first=len(s.solid)
        self.mark='Line'+str(len(s.crossings))
        drift=(0,326,820,321,492,0,-541,-262)[t] if self.mark in ('Line1','Line2') else 0
        Y=self.out_y=y+sign*drift
        assert lo+f+56<Y<hi-f-56
        ma=('Paper','Gold','Paper','Oat','Gold','Paper','Paper','Oat')[t]
        rug='Damp' if t in (1,7) else 'Carpet'
        lower=-816
        # The same low return as the door at either end of the interrupted walk.
        # Keep pre-existing partitions and side offices out of its envelope.
        lead,tail=(r.choice([57,115,179,271]),r.choice([49,108,171]))
        if self.mark=='Line0':lead=47
        left=x+lead;right=X-tail
        for u,v,o in ((x,left,y),(right,X,Y)):
            s.floor(u,o-f,v,o+f,mat=rug)
            s.lid(u,o-f,v,o+f,h)
            for q,d in ((o-f-18,S),(o+f,N)):s.wall(u,q,v,q+18,h=h,mat=ma,ends=[d])
            if v-u>146:s.lamp((u+v)/2,o,h,True,.26,WARM,'Fatigue')
        for j,d,o in ((left,E,y),(right-33,W,Y)):
            s.wall(j,lo,j+33,o-f,h=H,mat=ma,ends=[d,S])
            s.wall(j,o+f,j+33,hi,h=H,mat=ma,ends=[d,N])
            s.beam(j,o-f,j+33,o+f,h,H,ma)
        if Y!=y:
            s.light(right-96,Y,h-24,.345,WARM,(22,61),460)
        # Long uninterrupted sides keep a wall run available out by the edge.
        for q,d in ((lo-24,S),(hi,N)):
            s.wall(left,q,right,q+24,h=H,mat=ma,ends=[d])
        s.lid(left,lo,right,hi,H,step=17)
        end=b
        self.strips=[]
        if self.kind=='split':
            # One side gives a running landing. The longer sightline may
            # end in a ledge catch. Both faces are solid, grabbable carpet.
            split=y+sign*r.choice((101,145,194))
            end=b+r.choice((60,68,77))
            self.strips=[(lo,split,b if sign>0 else end),(split,hi,end if sign>0 else b)]
        else:self.strips=[(lo,hi,b)]
        self.a,self.b=a,b
        s.floor(left,lo,a,hi,mat=rug)
        s.wall(a-26,lo,a,hi,lower,-lower,ma,skirt=False,ends=[E])
        for v,V,u in self.strips:
            s.floor(u,v,right,V,mat=rug)
            s.wall(u,v,u+25,V,lower,-lower,ma,skirt=False,ends=[W])
        if end>b:
            v=self.strips[0][1]
            j=v-22 if sign>0 else v
            s.wall(b,j,end+18,j+22,lower,-lower,ma,False,[S if sign>0 else N])
        # The trench continues under the carpet. Light leaks from a row
        # of office doors far below the traversable floor.
        s.floor(a,lo,end,hi,lower,'Damp',step=24)
        for q,d in ((lo-24,S),(hi,N)):
            s.wall(a,q,end,q+24,lower,-lower,ma,False,[d])
        c=(a+b)/2
        self.below(s,r,ma,c,lo,hi,a,b,lower,sign)
        self.sides(s,r,ma,left,right,a,b,y,H,sign)
        self.ceiling(s,r,left,right,a,b,y,H,sign)
        if self.kind=='swing':
            self.grip=r.choice((432,462,504,546))
            if self.combo=='pair':
                self.poles=((a+self.lead,y,self.hand),(b-self.tail,y,self.hand+self.delta))
            else:self.poles=((c,y,self.hand),)
            for p in self.poles:suspend(s,p,self.grip,H)
            self.bar=self.poles[0]
        # Author QA sightlines as normal camera positions. Scene.finish
        # discards these and every key binding for a shipping build.
        s.mark(self.mark,a-1190,y,0,0)
        s.mark(self.mark+'Close',a-398,y,0,0)
        s.mark(self.mark+'Back',b+1186,y,0,180)
        s.mark(self.mark+'Down',a-79,y,0,0)
        s.tilt[self.mark+'Down']=-4610
        s.mark(self.mark+'Fall',a+143,y,-188,0)
        s.mark(self.mark+'Return',x+93,y,0,0)
        s.mark(self.mark+'Other',X-83,Y,0,180)
        s.walks.append((self.mark+' approach',[(x-48,y),(a-76,y)]))
        s.walks.append((self.mark+' exit',[(b+159,y),(right-123,y),(right-123,Y),(X+48,Y)]))
        s.sound((a-810,y-147,H-18),HUM,.243,.87+.13*r.random())
        s.sound((b+479,y+164,H-22),DRONE,.216,.818+.22*r.random())
        s.sound((c,y,-362),DUCT2,.179,.723+r.random()*.12)
        self.last=len(s.solid)
        s.crossings.append(self)
        return X,Y

    def below(self,s,r,ma,c,lo,hi,a,b,z,sign):
        if self.style in (0,4,5):
            # The light is on, two floors below.
            s.light(c,self.y,z+120,.274,GREEN,(89,121),704)
            return
        if self.style in (1,6):
            # A narrower echo of the ceiling grid recedes down both walls.
            for h in (-348,-737):
                for v,d in ((a,E),(b,W)):
                    for j in (-1,0,1):
                        q=self.y+315*j
                        s.place(v,q,h+58,d,59,119,'Fatigue',1.8)
                        s.light(v+(55 if v==a else -55),q,h+58,.195,WARM,(20,32),407)
        else:
            for i in (-1,1):
                u=lo if i<0 else hi
                side=S if i<0 else N
                s.door(c,u,side,z,'Oak')
                s.light(c,u-i*121,z+228,.31,WHITE,(30,65),568)
                s.lamp(c,u-i*86,z+271,True,.39,WARM,'Fatigue')
                s.beam(a,u-172 if i>0 else u,b,u if i>0 else u+172,z+273,z+308,ma)
            s.light(c,self.y,z+92,.19,GREEN,(101,91),580)

    def sides(self,s,r,mat,L,R,a,b,y,H,sgn):
        """Local differences are architectural. The middle remains a runway."""
        lo,hi=self.lo,self.hi
        t=self.style
        def edge(d):return lo if d<0 else hi
        def side(d):return S if d<0 else N
        def span(d,depth):
            v=edge(d)
            return sorted((v,v-d*depth))
        def pier(k,d,depth,w=75):
            if min(depth,abs(edge(d)-y)-341)<16:return
            v,V=span(d,min(depth,abs(edge(d)-y)-341))
            s.wall(k-w/2,v,k+w/2,V,h=H,mat=mat)
        def rail(k,K,d,depth,h=98):
            v,V=span(d,min(depth,abs(edge(d)-y)-313))
            s.partition(k,v,K,V,h=h,mat=mat,cap='Oak')
        if t==0:
            for k,d in ((L+355,sgn),(R-355,-sgn),(R-759,-sgn)):
                pier(k,d,144)
            s.door(a-491,edge(sgn),side(sgn),mat='Oak')
            s.vent(b+325,y+180,H,'Grate')
        elif t==1:
            for d in (-1,1):
                for k in (L+385,L+755,R-755,R-385):
                    s.door(k,edge(d),side(d),mat='Linen',number=True)
                pier(L+570,d,102,48);pier(R-572,d,102,48)
            v=y-min(401,abs(edge(-sgn)-y)-86)*sgn
            s.clock(R-33,v,202,W,'Clock2',31)
            s.sound((R-64,v,199),CLOCK,.199,.85)
        elif t==2:
            # A large, empty carpet. A single normal-size seat is left in
            # the light, just outside the direct route.
            u=b+667;v=y+sgn*582
            stool(s,u,v,0,1.,181)
            soft(s,u-117,v+44,178,.25,359)
            s.door(L+33,y-627*sgn,E,mat='Oak')
            s.outlet(R-33,y+(-579 if self.out_y!=y else 837)*sgn,W)
        elif t==3:
            # Two broad openings in partial walls appear to be aligned
            # when first seen through the narrow entry.
            for k,d in ((L+391,sgn),(R-406,-sgn)):
                x1,x2=k-31,k+31
                for j in (-1,1):pier(k,j,abs(edge(j)-y)-(348 if d==j else 524),62)
                s.beam(x1,y-(348 if d<0 else 524),x2,y+(348 if d>0 else 524),291,H,mat)
            rail(L+602,L+907,-sgn,322)
        elif t==4:
            for d,k,K in ((sgn,L+34,a-298),(-sgn,b+298,R-34)):
                v,V=span(d,abs(edge(d)-y)-307)
                s.beam(k,v,K,V,239,H,mat)
                for u in (k+132,K-152):
                    x=edge(d)-d*218
                    s.column(u,x,72,88,h=239,mat='Oat')
                    s.lamp(u+75,x-d*132,239,False,.31,WARM,'Fatigue')
        elif t==5:
            for d in (sgn,-sgn):
                for i,k in enumerate((L+271,L+627,L+983,R-633,R-281)):
                    pier(k,d,119+i*37,75 if d>0 else 179)
            rail(R-1096,R-855,-sgn,323,112)
        elif t==6:
            # Empty return aisle behind columns down only one side.
            for k in (L+363,L+839,R-1431,R-907,R-383):
                s.column(k,y+sgn*487,86,146,h=H,mat=mat)
            rail(L+286,L+583,-sgn,348,102)
            s.alcove(R-33,y+310*sgn,W)
            s.door(R-33,y+638*sgn,W,mat='Oak')
        else:
            rail(L+224,L+593,sgn,479)
            pier(L+662,sgn,453,124)
            rail(R-560,R-311,-sgn,266,114)
            s.wall(R-676,y+sgn*464-37,R-162,y+sgn*464+37,h=H,mat=mat)
            s.clock(R-33,y-481*sgn,192,W,'Clock2',24)
            s.plaque(L+33,y+388*sgn,89,E,98,61,'Louvre')

    def ceiling(self,s,r,L,R,a,b,y,H,d):
        # Repeat the office lighting over the void. Vary by circuit, so
        # an empty aisle can recede into a pool of grey without hiding a lip.
        t=self.style
        stride=(420,420,420,360,420,360,480,420)[t]
        period=(360,420,420,450,420,420,445,410)[t]
        center=(a+b)*.5
        cols=range(-6,7)
        rows=range(-5,6)
        for j in cols:
            u=center+j*stride
            if not L+139<u<R-139:continue
            for i in rows:
                v=y+(i+(.5 if t in (0,2,5) else 0))*period
                if not self.lo+87<v<self.hi-87:continue
                if j==0 and self.kind=='swing' and abs(abs(v-y)-245)<103:continue
                if t==4 and abs(v-y)>232 and ((u<a and d*(v-y)>0) or (u>b and d*(v-y)<0)):continue
                if t==6 and i*d==1:v+=d*203
                if t in (0,3,5,7) and abs(v-y)>296 and abs(u-center)>719:continue
                if t==1 and min(abs(u-L-570),abs(u-R+572))<88 and abs(v-y)>492:continue
                warm=WHITE if t in (1,6) else WARM
                power=(.78,.72,.96,.83,1.08,.76,.99,.82)[t]
                mat='Fluor'
                if t==2 and i*d<0 and abs(j)>1:power=.27
                elif t==1 and j==1:power=.19;mat='Fatigue';warm=GREEN
                elif t==6 and i*d>=1:power=0 if j%3 else .32
                elif (t in (0,3,7) and j==-2) or (t==5 and j in (1,2)):power=.151;mat='Fatigue'
                elif t==4 and j in (-1,1):power=1.36
                if abs(v-y)<325 and abs(j)==1:power=max(.57,power)
                s.lamp(u,v,H,t in (0,3,4,7),power,warm,mat,reach=H*2.91)
        for edge,direction in ((a,-1),(b,1)):
            s.light(edge+direction*74,y,H-62,.23,WARM,(38,148),H*1.7)
        # A normal wall base just below the cut makes the far edge legible.
        for v,V,end in self.strips:
            s.block(end,(v+V)/2,-8,W,V-v,14,1.5,'Iron',gain=.64)
        s.block(a,(self.lo+self.hi)/2,-8,E,self.hi-self.lo,14,1.5,'Iron',gain=.64)

    @property
    def reach(self):
        return self.b-self.a,max(t[2] for t in self.strips)-self.a

    def retry(self,g):
        # Remember the last bank reached. A retreat should never turn into
        # a forced forward crossing. Gates use only the game's Kismet nodes.
        m=g.m
        def gate(x,angle,active,z=0):
            target=g.warp((x,self.y,z+97),yaw(angle))
            out,deps=g.outputs([('Out',[target],0.)])
            return g.node('SeqAct_Gate',m.boolean('bOpen',active)+out,deps)
        left=gate(self.a-1210,0,True)
        right=gate(self.b+1210,180,False,self.rise)
        for dir,edge,here,other,door in [(-1,self.a,left,right,self.x+66),(1,self.b,right,left,self.X-66)]:
            select=[(here,1),(other,2)]
            g.touch((door,self.y if dir<0 else self.out_y,113),135,135,select,False,cooldown=.14)
            # Keep the sampler entirely on carpet, including at a stepped lip.
            count=math.ceil(self.width/379)
            for j in range(count):
                v=self.lo+(j+.5)*self.width/count
                g.touch((edge+dir*365,v,109+(self.rise if dir>0 else 0)),224,180,select,False,cooldown=.17)
        # Touch cylinders cover every point in the hole, including corners.
        # Their tops are well below a fully extended ledge hang.
        for p,q in self.catch_points():
            g.touch((p,q,-559),504,137,[left,right],False,cooldown=.23)

    def catch_points(self):
        n=math.ceil(self.width/605)
        span=self.reach[1]
        rows=math.ceil(span/736)
        for i in range(rows):
            for j in range(n):
                yield self.a+(i+.5)*span/rows,self.lo+(j+.5)*self.width/n

# In the order in which the two suspended crossings occur, not fixed locations.
# Session.Fresh compares the same choice before suggesting a new floor.
SEQUENCES=(('', 'pair'),('wall','pair'),('pair','wall'),('pair',''),
           ('','wall'),('wall',''),('wall','pair'),('',''))

def plan(s):
    sig=signature(s.seed)
    r=random.Random(sig^314159)
    bars=BARS[(sig>>8)%6]
    # Retain the tested jump order and room dimensions when redistributing
    # the bars. Only the two unassisted jumps keep their relative order.
    draw=r.sample(('swing','jump','swing','split'),4)
    jumps=iter(t for t in draw if t!='swing')
    order=['swing' if i in bars else next(jumps) for i in range(4)]
    styles=r.sample(range(len(NAMES)),4)
    out=[]
    for kind,t in zip(order,styles):
        width=r.choice(((840,960,1080),(1260,1440,1680),(2460,2700,3060),
                        (1620,1740,1920),(2040,2280,2460),(1200,1380,1500),
                        (2100,2400,2640),(1680,1860,1980))[t])
        height=r.choice(((344,362),(357,376),(378,423),(355,389),
                         (446,471),(348,374),(400,439),(361,396))[t])
        before=r.randrange(1650,2180,60)
        after=r.randrange(1740,2310,60)
        if kind=='swing':
            gap=r.choice((674,684,690,700,710))
            hand=r.choice((234,236,238,242))
        else:
            gap=r.choice((455,470,475,480)) if kind=='split' else r.choice((444,458,470,480,490))
            hand=0
        out.append(Crossing(NAMES[t],t,kind,before,after,width,height,hand,
                            before+gap+after,r.randrange(1<<32)))
    from relay import shape
    for i,combo in zip(bars,SEQUENCES[(sig>>12)%len(SEQUENCES)]):
        if combo:shape(out[i],combo)
    return out,r.choice((0,1)),r.choice((0,1,2))

def events(s,g):
    for cross in s.crossings:cross.retry(g)
