"""Plan a second walkable network over each wing. Coordinates are the same
420 cm cells as downstairs. Only floor and ceiling apertures join the layers.
"""
from layout import L, Gap, Rect, between, adj
from collections import deque
from dataclasses import dataclass
import random
import hallways

DIR=((1,0),(-1,0),(0,1),(0,-1))
def step(p,d,k=1):return p[0]+k*d[0],p[1]+k*d[1]
def around(p):return [step(p,d) for d in DIR]
def dist(a,b):return abs(a[0]-b[0])+abs(a[1]-b[1])
def hull(points):
    x,y=zip(*points)
    return Rect(min(x),min(y),max(x)-min(x)+1,max(y)-min(y)+1)
def span(w,points,margin=0):
    r=hull(points)
    return (w.x+r.x*L+margin,w.y+r.y*L+margin,w.x+(r.x+r.w)*L-margin,w.y+(r.y+r.h)*L-margin)

@dataclass
class Level:
    fork:object
    flight:tuple
    top:tuple
    windows:list
    deck:set
    route:list
    ring:set
    @property
    def open(self):return set().union(*self.windows)
    @property
    def wells(self):return set(self.flight[1:-1])
    @property
    def clear(self):return self.wells|self.open|{self.flight[0]}
    rail:object=None
    def opening(self,w,slot):
        x,y,X,Y=span(w,slot,31)
        if self.rail and slot==self.rail[0] and len(slot)==2:
            dx,dy=self.rail[1]
            return x+44*dx,y+44*dy,X-44*dx,Y-44*dy
        return x,y,X,Y
    def poles(self,w):
        if not self.rail:return ()
        slot,(dx,dy)=self.rail
        x,y,X,Y=self.opening(w,slot)
        # 11.98 m = 3.40 m to either lip and 5.18 m between grips.
        offsets=(-259,259) if len(slot)==3 else (0,)
        return tuple(((x+X)/2+k*dx,(y+Y)/2+k*dy) for k in offsets)
    def ceilings(self,w):return [span(w,self.wells)]+[self.opening(w,g) for g in self.windows]

def flood(space,start):
    found={start};q=deque([start])
    while q:
        for p in around(q.popleft()):
            if p in space and p not in found:
                found.add(p);q.append(p)
    return found

def connect(space,start,goal,rng,avoid=()):
    """Prefer a second leg that does not walk back over the first."""
    import heapq
    q=[(0,0,start)];seen={start:None};cost={start:0};tie=0
    while q:
        weight,_,p=heapq.heappop(q)
        if weight>cost[p]:continue
        if p==goal:
            out=[p]
            while seen[out[-1]] is not None:out.append(seen[out[-1]])
            return out[::-1]
        for v in around(p):
            if v not in space:continue
            c=weight+10+rng.randrange(6)+16*(v in avoid)
            if c>=cost.get(v,10**9):continue
            tie+=1;seen[v]=p;cost[v]=c
            heapq.heappush(q,(c,tie,v))
    return []

def rewire(z,flight):
    # Carve a rise from an existing junction into two ordinary cells.
    # Keep the original path, both ends of every lower move and the
    # alternate routes around the wall runs. Only add plain openings.
    toe,p,q,top=flight
    gaps=z.gaps.copy();blocked={p,q}
    if any(b in z.inrun and between(c,b) in gaps for c in blocked for b in around(c)):return
    for c in blocked:
        for b in around(c):gaps.pop(between(c,b),None)
    for a,b in ((toe,p),(p,q)):gaps[between(a,b)]=Gap(L,0,'open')
    parent={p:p for p in z.which}
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    def join(a,b):parent[root(a)]=root(b)
    for e in z.interior:
        if e in gaps and gaps[e].passable and e not in z.bypass:join(*adj(e))
    added=0
    for e in z.interior:
        a,b=adj(e)
        if a in blocked or b in blocked or root(a)==root(b):continue
        if a in z.inrun or b in z.inrun or not z.which[a] or not z.which[b]:continue
        if e in gaps:continue
        join(a,b);gaps[e]=Gap(242,0,'open');added+=1
    if len({root(c) for c in z.which})!=1:return
    if not any(g.kind in ('vault','duck') for g in gaps.values()):return
    return gaps,added

def stairs(z,top,space,rng):
    path=set(z.path)
    bad={*z.inrun,*z.rooms[0].cells(),z.finish,*((i,0) for i in z.bays)}
    clear=set(z.which)-bad-path
    options=[]
    for a in sorted(set(z.which)-bad):
        for d in DIR:
            f=tuple(step(a,d,i) for i in range(4))
            _,p,q,b=f
            if p not in clear or q not in clear or b not in space or b==top:continue
            changes=sum(between(c,v) in z.gaps for c in (p,q) for v in around(c) if v not in f[:3])
            near=min(dist(a,c) for c in z.path)
            score=(10 if not near else -near*2)+min(dist(b,top),13)*.69-changes*1.15+rng.random()*3
            if between(a,p) in z.gaps:score+=1.7
            if between(a,step(a,d,-1)) in z.gaps:score+=1.6
            if a in path:score+=min(4,z.path.index(a)/3)
            options.append((score,f))
    for score,f in sorted(options,reverse=True):
        result=rewire(z,f)
        if not result:continue
        walk=space-set(f[1:3])
        walk=flood(walk,top)
        if f[-1] not in walk or len(walk)<26:continue
        yield f,result[0],walk

def views(z,space,flight,top,gaps,rng):
    # One view follows a straight segment of an actual lower route.
    # Open only over flat carpet and never over a shaft or a jump.
    lane=z.runs[z.corridor]
    path=set(z.path)
    flat=set(z.which)-set(z.inrun)-set(z.rooms[0].cells())-set(flight)-{top,z.finish}
    for cell in lane.rect.cells():
        i=cell[lane.axis]-(lane.rect.x,lane.rect.y)[lane.axis]
        if lane.sign<0:i=lane.length-1-i
        if (i+1)*L<=lane.cut.begin or i*L>=lane.cut.end:flat.add(cell)
    flat.intersection_update(space)
    choices=[]
    for a in sorted(flat):
        for d in ((1,0),(0,1)):
            cells=[a]
            for n in range(1,4):
                if n>1:
                    b=step(a,d,n-1)
                    if b not in flat:break
                    e=between(cells[-1],b)
                    if e not in gaps or gaps[e].width!=L:break
                    cells.append(b)
                if n==1 and d==(0,1):continue
                sides={b for c in cells for b in around(c) if b in space and b not in cells}
                if len(sides)<2:continue
                score=3*n+4*sum(p in path for p in cells)+rng.random()*3
                if any(c in z.inrun for c in cells):score+=5
                if a in path:score+=2*(1-z.path.index(a)/len(path))
                choices.append((score,tuple(cells)))
    result=[]
    for score,slot in sorted(choices,reverse=True):
        if result and min(dist(p,q) for p in result[0] for q in slot)<5:continue
        new=space-set(slot)
        walk=flood(new,top)
        if flight[-1] not in walk or len(walk)<24:continue
        if not all(p in walk for p in new if any(dist(p,q)==1 for q in slot)):continue
        if result and not all(p in walk for p in space if any(dist(p,q)==1 for q in result[0])):continue
        if any(p not in space for p in slot):continue
        result.append(slot);space=walk
        if len(result)==2:break
    return result,space

def arrange(space,top,exit,windows,rng):
    # Wind between two voids and both ramp heads. Make a second path
    # around a void for a return trip with a different sightline.
    ring=set();stops=[]
    for slot in windows:
        rect=hull(slot)
        x,y,w,h=rect.x,rect.y,rect.w,rect.h
        rim={(i,j) for i in range(x-1,x+w+1) for j in range(y-1,y+h+1)} & space
        ring.update(rim)
        stops.append(min(sorted(rim),key=lambda c:dist(c,top)+rng.random()*2))
    if len(stops)==2 and dist(top,stops[1])+dist(exit,stops[0])<dist(top,stops[0])+dist(exit,stops[1]):stops.reverse()
    path=[top]
    for p in [*stops,exit]:path.extend(connect(space,path[-1],p,rng,set(path))[1:])
    deck=set(path)
    for p in sorted(ring-deck):
        if p in deck:continue
        goal=min(sorted(deck),key=lambda q:dist(p,q))
        deck.update(connect(space,p,goal,rng))
    # A long detour around offices makes the upper route a maze of its own.
    for _ in range(2):
        eligible=[p for p in sorted(space-deck) if 2<=min(dist(p,q) for q in deck)<=5]
        if not eligible:break
        bend=rng.choice(eligible)
        start=min(sorted(deck),key=lambda p:dist(p,bend))
        end=max(sorted(deck),key=lambda p:dist(p,start)-.72*dist(p,bend)+rng.random())
        arm=connect(space,start,bend,rng,deck)
        back=connect(space,bend,end,rng,set(arm)|deck)
        deck.update(arm+back)
        if len(deck)>=36:break
    return deck,path,ring

def plan(z):
    r=random.Random(z.seed*3131159+z.index*45839+132)
    choices=[v for v in z.runs if v.name in ('Saddle','Folded hall','Loading dock','Low bridge','Downstairs')]
    choices.sort(key=lambda v:(v.main,v.length,r.random()),reverse=True)
    for v in choices:
        free=set(z.which)
        for other in z.runs:
            if other is v or not hallways.shared(other):free.difference_update(other.rect.cells())
        cells=list(v.rect.cells())[::v.sign]
        for forward in (1,-1):
            top=cells[-1] if forward>0 else cells[0]
            for flight,gaps,walk in stairs(z,top,free|{top},r):
                windows,walk=views(z,walk,flight,top,gaps,r)
                if not windows:continue
                if not any(x==z.w-1 for x,y in walk):continue
                deck,path,ring=arrange(walk,top,flight[-1],windows,r)
                v.uphill=forward
                z.loft=Level(v,flight,top,windows,deck,path,ring)
                z.gaps=gaps
                z.borders={e for e in z.full if e not in z.gaps}
                z.passages=[(e,a,b) for e,a,b in zip(z.route,z.path,z.path[1:]) if gaps[e].width<L]
                return
    raise AssertionError((z.seed,z.index,'No upper connection'))

def returns(c,start,end):
    # Line the reveal up with the wall downstairs, including the outside
    # edges of the building. Otherwise a strip of carpet shows at eye level.
    w=c.w
    for side in (-1,1):
        x,y,_=c.p((start+end)/2,c.R*side,0)
        width=0 if x in (w.x,w.X) or y in (w.y,w.Y) else w.t
        v=side*(c.R-width)
        a,b=sorted((v,v+side*(width or 15)))
        c.box(start,a,w.h,end,b,w.roof)

def fork(c):
    """Keep the existing room's local move on one side of a partition.
    The other carpet climbs to the upper maze, above the far junction."""
    from interior import WARM, WHITE
    w,s,t=c.w,c.s,c.t
    h,Z,H=w.h,w.upper,w.roof
    c.a=a=L;c.b=b=c.D-L;c.h=H
    m,r,D=c.m,c.R,c.D
    up=t.uphill
    hide=13
    low,high=((-r,-hide),(hide,r))[::up]
    y,Y=low
    v,V=high
    def ceiling(x,X,z):s.lid(*[c.bb(x,-r,0,X,r,1)[i] for i in (0,1,3,4)],z)
    for x,X in ((0,a),(b,D)):
        c.slab(x,X,z=-554)
        ceiling(x,X,h)
        c.lamp((x+X)/2,0,h,.65)
    ceiling(a,b,H)
    for dy in (-r,r-13):
        c.box(a,dy,-554,b,dy+13,0)
    returns(c,a,b)
    c.box(a,-hide,-554,b,hide,H)
    # Close only the space under the ramp head, never the passage above.
    if up>0:
        c.box(a,-r,h,a+14,r,H)
        c.box(b-14,y,h,b,Y,H)
        s.box(c.bb(b,v,0,b+15,V,Z),c.material,faces=[c.face(180)])
        c.bank(a,b,0,Z,v,V)
    else:
        c.box(b-14,-r,h,b,r,H)
        c.box(a,y,h,a+14,Y,H)
        s.box(c.bb(a-15,v,0,a,V,Z),c.material,faces=[c.face(0)])
        c.bank(a,b,Z,0,v,V)
    if t.name=='Saddle':
        c.bank(a,m-107,0,-137,y,Y)
        c.slab(m-107,m+107,-137,y,Y)
        c.bank(m+107,b,-137,0,y,Y)
        c.rail(m-28,99,56,y,Y,-137)
    elif t.name=='Folded hall':
        rise=int((m-a-115)*.33)
        c.bank(a,m-115,0,rise,y,Y)
        c.bank(m+115,b,rise,0,y,Y)
        c.fall(m-115,m+115,y,Y)
        c.box(m-137,y,-543,m-115,Y,rise-10)
        c.box(m+115,y,-543,m+137,Y,rise-10)
    elif t.name=='Loading dock':
        c.bank(a,m-114,0,116,y,Y)
        c.slab(m-114,m+148,223,y,Y,-30)
        c.slab(m+148,b,116,y,Y,-32)
    elif t.name=='Low bridge':
        c.bank(a,m-144,0,-142,y,Y)
        c.slab(m-144,m+144,-142,y,Y)
        c.bank(m+144,b,-142,0,y,Y)
        c.cap(m-114,m+114,6,y,Y,'Oat')
        c.lamp(m,(y+Y)/2,6,.21,WHITE,True)
    else:
        assert t.name=='Downstairs'
        c.steps(a,m-91,y,Y,0,-121,7)
        c.fall(m-91,m+129,y,Y)
        c.bank(m+129,b,-126,0,y,Y)
        c.box(m+129,y,-545,m+163,Y,-127)
    for i in range(t.length-2):
        u=a+L*(i+.5)
        c.lamp(u,(v+V)*.5,H,1.11 if i!=1 else .73,WARM,True)
        if t.name!='Low bridge' or abs(u-m)>153:
            c.lamp(u,(y+Y)*.5,H,1.26,WHITE,True)
    s.light(*c.p(a+123,(y+Y)/2,h-34),.32,WARM,(-20,36),564)
    s.light(*c.p(b-123,(y+Y)/2,h-34),.31,WARM,(-20,36),564)
    s.mark(c.tag,*c.p(151,0,0),c.angle)
    s.mark(c.tag+'B',*c.p(c.D-155,0,0),c.angle+180)
    s.tilt[c.tag]=s.tilt[c.tag+'B']=-1194
    s.mark('Fork'+str(w.idx),*c.p(128 if up>0 else D-128,0,0),c.angle+180*(up<0))
    c.after=len(s.solid)

def incline(w):
    from interior import WARM,WHITE,HUM
    from terrain import Bay
    from relief import Run
    # The second flight is a broad office hall leading away from a
    # working intersection. No stairs or trigger volumes on either end.
    p,a,b,q=w.z.loft.flight
    axis=int(a[0]==b[0])
    sign=b[axis]-a[axis]
    c=Bay(w,Run('Upper hall',hull((a,b)),axis,sign,9,1,2,w.z.seed,True))
    s=w.s
    h,Z,H=w.h,w.upper,w.roof
    r,D=c.R,c.D
    c.h=H
    c.bank(0,D,0,Z)
    c.box(0,-r,h,14,r,H)
    returns(c,0,D)
    s.box(c.bb(D,-r,h,D+15,r,Z),c.material,faces=[c.face(180)])
    s.lid(*c.t.bounds(w),H)
    for i,u in enumerate((181,598)):
        c.lamp(u,0,H,1.3 if not i else .74,WARM if not i else WHITE,True)
    s.light(*c.p(96,0,h-49),.34,WARM,(-25,24),496)
    s.sound(c.p(D-78,0,Z+212),HUM,.245,.89)
    s.mark('Base'+str(w.idx),*c.p(-213,0,0),c.angle)
    s.tilt['Base'+str(w.idx)]=1673
    s.mark('Climb'+str(w.idx),*c.p(413,0,Z*413/D),c.angle)
    s.tilt['Climb'+str(w.idx)]=2201
    s.mark('Above'+str(w.idx),*c.p(D+211,0,Z),c.angle+180)
    s.tilt['Above'+str(w.idx)]=-4467
    w.full_ramp=c

def rectangles(cells):
    # Merge rows of identical length for uninterrupted carpet and lightmaps.
    todo=set(cells)
    while todo:
        x,y=min(todo,key=lambda p:(p[1],p[0]))
        X=x+1
        while (X,y) in todo:X+=1
        Y=y+1
        while all((i,Y) in todo for i in range(x,X)):Y+=1
        part=Rect(x,y,X-x,Y-y)
        todo.difference_update(part.cells())
        yield part

def overlook(w,slot,index):
    from interior import WARM,WHITE,CLOCK,DUCT2
    import math
    s=w.s;l=w.z.loft;Z=w.upper
    x,y,X,Y=span(w,slot)
    u,v,U,V=l.opening(w,slot)
    # The lower lid stops at the reveal. There is no backing plane. An
    # upper runner can drop to the same carpet traversed downstairs.
    for a,b,A,B,d in [(x,y,u,Y,0),(U,y,X,Y,1),(u,y,U,v,2),(u,V,U,Y,3)]:
        s.box((a,b,w.h,A,B,Z),[w.wallmat]*4+['Damp' if w.idx==1 else 'Carpet','Tile'],faces=[4,d])
    center=((x+X)/2,(y+Y)/2)
    if l.rail and slot==l.rail[0]:
        from swing import suspend
        dx,dy=l.rail[1]
        for pole in l.poles(w):suspend(s,(*pole,Z+238),344,w.roof,90*dy)
        reach=1724 if len(slot)==3 else 1470
        for sign in (-1,1):
            a,b=center
            tag='Fly'+str(w.idx)+('Back' if sign<0 else '')
            s.mark(tag,a-sign*dx*reach,b-sign*dy*reach,Z,90*dy+(180 if sign<0 else 0))
    for j,p in enumerate(slot):
        a,b=w.cell(p)
        # The lower stretch borrows light from the upper bank.
        s.light(a,b,w.h-29,.344 if j%2==0 else .178,WARM,(-45,32),622)
    s.sound((*center,w.h+78),DUCT2,.179,.801+.065*index)
    # A familiar clock is still visible one storey below. Use a real
    # uninterrupted wall. Never hang anything over the wall-run surface.
    found=False
    for p in slot:
        if p in w.z.inrun:continue
        for side,q in enumerate(around(p)):
            edge=between(p,q)
            if edge not in w.z.borders or edge in w.dressed:continue
            face=side^1
            a,b=w.edgeframe(edge,0,face)
            s.clock(a,b,176,face,'Clock2',26)
            s.sound((a,b,184),CLOCK,.14,.92)
            w.dressed.add(edge)
            found=True
            break
        if found:break
    # Choose a real standing viewpoint with the longest possible look
    # down the footprint of the opening, including the lower junction.
    views=[]
    for p in slot:
        for q in around(p):
            if q not in l.deck:continue
            facing=(p[0]-q[0],p[1]-q[1])
            angle=math.degrees(math.atan2(facing[1],facing[0]))
            a,b=w.cell(q)
            score=sum(step(p,facing,i) in slot for i in (1,2))
            score+=.25*(step(q,facing,-1) in l.deck)+.28*(len([n for n in around(q) if n in l.deck])>=2)
            views.append((score,a,b,facing,angle,p))
    _,a,b,d,angle,p=max(views)
    tag='Look'+str(w.idx)+str(index)
    s.mark(tag,a+126*d[0],b+126*d[1],Z,angle)
    s.tilt[tag]=-5630 if len(slot)>1 else -7800
    s.mark(tag+'Wide',a-53*d[0],b-53*d[1],Z,angle)
    s.tilt[tag+'Wide']=-3581
    s.mark(tag+'Low',*w.cell(p),0,angle)
    s.tilt[tag+'Low']=6120
    s.mark(tag+'Drop',*w.cell(p),Z,angle)
    w.views.append((tag,p,(u,v,U,V)))

def construct(w):
    from interior import HUM, DUCT, WARM, GREEN, WHITE, RIGHT, NORMAL, add, mul
    from layout import edgepoint
    s,z=w.s,w.z
    l=z.loft;Z,H=w.upper,w.roof
    rng=random.Random(z.seed*129703+w.idx*4498+47)
    mat=w.wallmat
    carpet='Damp' if w.idx==1 else 'Carpet'
    w.views=[]
    w.upper_start=len(s.solid)
    incline(w)
    import links
    portals=links.approaches(w)
    departures={w.extension.connect()} if hasattr(w,'extension') else set()
    if hasattr(w,'extension'):
        from sideways import upper
        departures.update(upper(w))
    shape=l.deck|l.open
    for rect in rectangles(l.deck):
        s.floor(*span(w,list(rect.cells())),Z,carpet,depth=17,step=15)
    for rect in rectangles(shape):
        s.lid(*span(w,list(rect.cells())),H,step=16)
    for i,slot in enumerate(l.windows):overlook(w,slot,i)
    t=l.fork
    fork_cells=list(t.rect.cells())[::t.sign*t.uphill]
    entrances={(l.top,fork_cells[-2]),(l.flight[-1],l.flight[-2])}|portals|departures
    # Use the same skirting and wallpaper as the offices below. Group
    # collinear walls, including long sides of a window gallery.
    borders={}
    for p in sorted(shape):
        for side,q in enumerate(around(p)):
            if q in shape or (p,q) in entrances:continue
            e=between(p,q)
            axis=int(e[0]=='y')
            borders.setdefault((side,e[1+axis]),[]).append(e[2-axis])
    from itertools import groupby
    for (side,line),spans in borders.items():
        for _,row in groupby(enumerate(sorted(spans)),lambda pair:pair[1]-pair[0]):
            points=[j for i,j in row]
            start,end=L*min(points),L*(max(points)+1)
            edge=L*line
            t0,t1=(edge-15,edge) if not side%2 else (edge,edge+15)
            a,b,A,B=(t0,start,t1,end) if side<2 else (start,t0,end,t1)
            s.wall(w.x+a,w.y+b,w.x+A,w.y+B,Z,H-Z,mat)
            # Some office doors have a handle, a number, and no room
            # behind them. The repeat is deliberately sparse.
            if rng.random()<.23:
                k=rng.choice(points)
                face=side^1
                x,y=(w.x+(t0 if face==1 else t1),w.y+(k+.5)*L) if side<2 else (w.x+(k+.5)*L,w.y+(t0 if face==3 else t1))
                pick=rng.randrange(8)
                if pick<3:s.door(x,y,face,Z,mat='Oak' if w.idx!=2 else 'Linen',number=True)
                elif pick==3:s.clock(x,y,Z+193,face,'Clock2',22)
                elif pick==4:s.plaque(x,y,Z+77,face,93,65,'Louvre','Nickel',2,.7)
                elif pick==5:s.plaque(x,y,Z+174,face,42,41,'Plate','Oak',2,.8)
                else:s.outlet(x,y,face,Z+31)
    # Leave the principal line at full height. A few returns through
    # adjoining offices have a low dropped ceiling or a narrow entrance.
    for p in sorted(l.deck):
        for d in (0,2):
            q=step(p,DIR[d])
            if q not in l.deck or p in (l.top,l.flight[-1]) or q in (l.top,l.flight[-1]):continue
            if p in l.broad or q in l.broad:continue
            if p in l.ring and q in l.ring:continue
            if rng.random()>.215:continue
            x,y=w.edge(between(p,q))
            def band(near,far):
                return (x-17,y+near,x+17,y+far) if d==0 else (x+near,y-17,x+far,y+17)
            if rng.random()<.63:
                # Keep at least 236 cm of clear width at the center.
                left,right=rng.choice([(121,121),(210,124),(135,210)])
                if left<210:s.wall(*band(-210,-left),Z,H-Z,mat)
                if right<210:s.wall(*band(right,210),Z,H-Z,mat)
                s.beam(*band(-left,right),Z+248,H,mat)
            else:s.beam(*band(-210,210),H-43,H,'Linen')
    # Where the walls open up, an occasional support continues the
    # lower column rhythm. The middle of every traversable cell stays free.
    for i,j in sorted(l.deck):
        if not l.broad.isdisjoint(((i,j),(i+1,j),(i,j+1),(i+1,j+1))):continue
        if {(i+1,j),(i,j+1),(i+1,j+1)}<=l.deck and rng.random()<.48:
            width=rng.choice((53,79,111))
            s.column(w.x+(i+1)*L,w.y+(j+1)*L,width,width,Z,H-Z,mat)
    for p in sorted(shape):
        x,y=w.cell(p)
        turn=(step(p,(1,0)) in shape and step(p,(-1,0)) in shape)
        watts=rng.uniform(.49,.83)
        if p in l.open:watts=1.13
        elif p not in (l.top,l.flight[-1]) and rng.random()<.13:watts=.079
        s.lamp(x,y,H,turn,watts,WARM if rng.random()<.84 else (WHITE if w.idx!=1 else GREEN),'Fatigue' if watts<.1 else 'Fluor')
        if rng.random()<.071:s.sound((x,y,H-51),HUM,.238,rng.uniform(.87,1.07))
    s.sound((*w.cell(l.top),H-73),DUCT,.187,.773)
    w.upper_stop=len(s.solid)
    if portals:w.link.run()
    links.sill(w)
