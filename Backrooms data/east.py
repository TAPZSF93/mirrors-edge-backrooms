"""Second departures from each office. Both doors lead forward. The first
two pairs meet at different heights, the last pair has separate end triggers.
"""
from collections import deque
import random
from layout import L
from loft import around,dist,connect
from suite import Suite,WHITE,WARM,COLD,W,DUCT,DRONE,HUM
from threshold import signature
import hallways

# The near side of an inter-wing span. The last one has a wide car.
MOUTHS=((120,263),(117,231),(177,249))
INNER=(119,231)
TOP=(128,234)
def schedule(s):
    # A complete seed chooses a different subset, without replacement.
    # A rare mural, a five-storey court and the last exit are extra rooms.
    from downstairs import LOWER
    from upstairs import UPPER
    r=random.Random(0x4188d34d^signature(s.seed))
    s.suites=[];s.pairs=[];s.exits=[]
    count=r.choice(([1,2,2],[1,1,2],[2,2,2],[1,2,2])).copy()
    r.shuffle(count)
    n=sum(count)
    low=r.sample(list(LOWER),n);high=r.sample(list(UPPER),n)
    docks=r.sample(['landing','split','bridge'],2)
    if r.randrange(4)==0:docks[r.randrange(2)]='court'
    docks.append('end')
    s.holiday=r.randrange(4) if r.randrange(25)==0 else None
    for i,n in enumerate(count):
        pairs=[(low.pop(),high.pop(),r.choice((1920,2100,2280,2460))) for _ in range(n)]
        s.pairs.append((pairs,docks[i],r.randrange(1<<32)))
    s.east=[]
    from sideways import assign,reserve
    assign(s,r,LOWER,UPPER)
    if hasattr(s,'layouts'):reserve(s,s.layouts)

class Extension:
    def __init__(self,w):
        self.w=w
        self.pairs,self.kind,self.salt=w.s.pairs[w.idx]
        self.tropical=w.s.holiday==w.idx
        self.high_tropical=w.idx==2 and w.s.holiday==3
        self.throat=random.Random(self.salt).choice((124,203,306,415))
        self.end=w.X+self.throat+sum(k[2] for k in self.pairs)
        self.join={'landing':1680,'split':1890,'bridge':2040,'court':2800,'end':1920}[self.kind]
        if self.high_tropical:self.join+=1680
        self.out=self.end+self.join+1680*self.tropical
        self.rooms=[[],[]]
        self.loops=[None,None]
        self.dock=None
    def connect(self):
        """Select a reachable edge and extend the carpet, never covering a void,
        a high move downstairs, a ramp shaft or the line between the swing bars.
        """
        w=self.w;z=w.z;l=z.loft
        r=random.Random(self.salt+47)
        free=set(z.which)-l.open-l.wells
        for v in z.runs:
            if not hallways.shared(v):free.difference_update(v.rect.cells())
        free.add(l.top)
        # Measure new carpet needed from the closest existing upper junction.
        ends=sorted(free&l.deck)
        distance={p:0 for p in ends}
        q=deque(ends)
        while q:
            p=q.popleft()
            for b in around(p):
                if b in free and b not in distance:
                    distance[b]=distance[p]+1;q.append(b)
        goal=r.choice((2,2,3,4,5))
        def rank(p):
            dy=dist(p,z.finish)
            return distance[p]*.85+abs(dy-goal)*1.18+5*(dy<2)+3*(p in l.sprint)+r.random()*2.75
        self.port=min([p for p in sorted(distance) if p[0]==z.w-1],key=rank)
        trail=[self.port]
        while trail[-1] not in l.deck:
            choices=[b for b in around(trail[-1]) if distance.get(b)==distance[trail[-1]]-1]
            trail.append(r.choice(choices))
        l.deck.update(trail)
        self.trail=trail
        route=connect(l.deck,l.flight[-1],self.port,r)
        self.path=route
        assert route
        return (self.port,(z.w,self.port[1]))
    def approach(self,upper):
        w=self.w;s=w.s
        x=w.X
        if upper:
            y=w.cell(self.port)[1];z=w.upper
            f,h=TOP
            # Narrow a full grid opening to a familiar office doorway.
            for v,V in ((-210,-f),(f,210)):s.wall(x,y+v,x+28,y+V,z,w.roof-z,w.wallmat)
            s.beam(x,y-f,x+28,y+f,z+h,w.roof,w.wallmat)
            if w.idx==2:s.screen(x,y,z+265,W)
            else:s.plaque(x,y,z+263,W,52,20,'Lift' if w.idx else 'Unit','Iron',3,1,gain=1.4)
            for k in (-1,1):s.block(x,y+k*(f+4),z+117,W,8,234,5,'Bone')
            s.block(x,y,z+238,W,272,8,5,'Bone')
            s.light(x-72,y,z+266,.236,WHITE,(-14,28),417,1.)
            s.mark('AboveExit'+str(w.idx),x-302,y,z,0)
        else:
            y=w.b;z=0;f,h=MOUTHS[w.idx]
        X=x+self.throat
        s.floor(x,y-f,X,y+f,z,'Damp' if w.idx==1 else 'Carpet',depth=17)
        s.lid(x,y-f,X,y+f,z+h)
        for u in (y-f-18,y+f):s.wall(x+(28 if upper else 34),u,X,u+18,z,h,w.wallmat)
        if self.throat>190:s.lamp(x+self.throat*.52,y,z+h,True,.28,WARM,'Fatigue')
        return X,y,z
    def build(self):
        from downstairs import LOWER
        from upstairs import UPPER
        from departures import merge,last,waiting_line
        from holiday import resort
        w=self.w;s=w.s
        self.first=len(s.solid)
        y0=w.b;y1=w.cell(self.port)[1]
        sy=1 if y1>y0 else -1 if y1<y0 else (-1 if self.salt%2 else 1)
        for floor,choices in enumerate([LOWER,UPPER]):
            rng=random.Random(self.salt+197*floor)
            x,y,z=self.approach(floor)
            near=TOP if floor else MOUTHS[w.idx]
            for j,pair in enumerate(self.pairs):
                key=pair[floor]
                D=pair[2]
                name,width,height,wall,rug,form=choices[key]
                sign=rng.choice((-1,1))
                lastroom=j==len(self.pairs)-1
                far=(TOP if floor else MOUTHS[w.idx]) if lastroom else INNER
                # Spread the upstairs mouth away from the lower one even if
                # the only exit bay available was directly above the lower door.
                if lastroom:
                    Y=y0 if not floor else y0+sy*max(840,abs(y1-y0))
                else:
                    Y=y+rng.choice((-282,-186,0,216,318))
                    if floor and abs(y1-y0)<840:Y=y+sy*249
                yc=(y+Y)/2+rng.choice((-96,0,0,105))
                R=max(width+rng.choice((-45,0,69)),abs(y-yc)+near[0]+90,abs(Y-yc)+far[0]+90)
                H=height if floor else min(w.h,height)
                room=Suite(s,('Up' if floor else 'Down')+key,name,(x,yc,z),sign,D,R,H,wall or w.wallmat,
                           rug or ('Damp' if w.idx==1 else 'Carpet'),rng.randrange(1<<32))
                room.key=key
                room.face_start=len(s.faces)
                room.frame(sign*(y-yc),sign*(Y-yc),near,far,floor=form not in ('cut','hollow'),
                           lid=form!='vault',sidewalls=False)
                room.sound(263,R-94,H-48,rng.choice((DUCT,HUM,DRONE)),.16,rng.uniform(.77,1.03))
                choices.draw(key,room)
                room.face_stop=len(s.faces)
                room.done()
                self.rooms[floor].append(room)
                x+=D;y=Y;near=far
            assert x==self.end
        from lateral import join
        join(self)
        # This floor continues all the way to a second endpoint in Returns.
        if w.idx==2:
            if self.high_tropical:
                hotel=resort(s,x,y,z,sy,TOP,self.salt)
                self.rooms[1].append(hotel);x+=hotel.D
            self.upper_end=last(s,x,y,z,sy,self.salt,self.end+self.join-x)
            self.rooms[0].append(waiting_line(s,self.end,y0,w.h,sy,self.salt,self.join))
        else:
            self.dock=merge(s,x,y0,w.upper,sy,abs(y-y0),w.idx,self.kind,self.join,self.salt)
        if self.tropical:
            hotel=resort(s,self.end+self.join,y0,0,sy,MOUTHS[w.idx],self.salt)
            self.rooms[0].append(hotel)
        self.stop=len(s.solid)
        assert len(self.rooms[0])>=1 and len(self.rooms[1])>=1

def reserve(w):
    w.extension=Extension(w)
    w.s.east.append(w.extension)
    return w.extension.out,w.b

def construct(s):
    for e in s.east:e.build()
    for loop in s.detours:loop.build()
    s.exits.append(s.departure)
    assert len(s.exits)==2 and sum(v.name=='Low season' for v in s.suites)==int(s.holiday is not None)
