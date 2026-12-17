"""Use the straight portions of an existing office route as approaches.
Distances are local to the runner. Only the missing floor is cut out.
"""
from dataclasses import dataclass
from layout import L, Rect, between
import random

TIPS={
    'Party wall':'Keep your speed beside the uninterrupted wallpaper. Wall-run over the lower office, then kick off toward the carpet.',
    'Short measure':'The break in the carpet is staggered. Jump on the side where the two edges are closest.',
    'Subsidence':'Jump across to the lower carpet. The far end rises back to the office floor.'
}
WALL={'Paper chase','Party wall','Missing gallery'}
JUMP={'Open seam','Long jump', 'Short measure','Subsidence'}
# Standard-height moves can sit directly under the existing office grid.
# Keep raised ceilings only for actions with a high climb or upward leap.
FLUSH={'Open seam','Long jump','Saddle','Underpass','Low tide','Drainage',
       'Low bridge','Downstairs','Hanging file','Hurdles','Stepped trench',
       'Ticket window','Lintel','Service hatch','Step well','Divider',
       'Knee wall','Turnstile','Overhang','Transfer','Plunge','Crawlspace',
       'Spine','Shutters','Shelf walk'}
def shared(v):
    return not v.uphill and (bool(v.cut) or v.name in FLUSH)

def lit(v):
    # Where a beam cuts the ceiling, the terrain pass places the same
    # fixtures but checks their footprint against the underside first.
    return not v.uphill and (bool(v.cut) or v.name in {'Open seam','Long jump','Low tide','Saddle',
           'Hurdles','Downstairs','Step well','Divider','Knee wall','Transfer','Plunge','Spine'})
@dataclass(frozen=True)
class Cut:
    near:int
    far:int
    end:int
    side:int
    dip:int=0
    sink:int=0
    @property
    def begin(self):return self.near-self.dip
    @property
    def grip(self):return self.far-(300 if self.sink==78 else 315)
    @property
    def pole_height(self):return 161 if self.sink==78 else 145
    def bounds(self,v,w):
        p,q=v.point(self.begin,-L//2),v.point(self.end,L//2)
        return (w.x+min(p[0],q[0]),w.y+min(p[1],q[1]),
                w.x+max(p[0],q[0]),w.y+max(p[1],q[1]))
    def closed(self,v,i):
        # No lateral door into mid-air or at a takeoff. A side opening
        # further back is still a working part of the neighboring room.
        if v.sign<0:i=v.length-1-i
        if i==0 or i==v.length-1:return False
        margin=238 if v.name in WALL else 75
        return i*L<self.end+margin and (i+1)*L>self.begin-margin

def alignments(z):
    """Find original straightaways, keeping the direction of the main walk."""
    forbidden={*z.rooms[0].cells(),z.finish,*((i,0) for i in z.bays)}
    out=[]
    for start,p in enumerate(z.path[:-1]):
        if p in forbidden:continue
        delta=tuple(b-a for a,b in zip(p,z.path[start+1]))
        axis=int(delta[0]==0)
        for j in range(start+1,min(start+9,len(z.path))):
            q=z.path[j]
            if q in forbidden or q[axis]!=p[axis]+delta[axis]*(j-start):break
            n=j-start+1
            if n<3:continue
            a,b=min(p[0],q[0]),min(p[1],q[1])
            rect=Rect(a,b,1 if axis else n,n if axis else 1)
            out.append((rect,axis,delta[axis],n,True))
    return out

def choices(z,options,wall):
    """If the walk zigzags, use a long connected branch instead."""
    limit=5 if wall else 4
    good=[p for p in options if p[3]>=limit]
    if good:return good
    if not wall and options:return options
    old=set(z.path)
    unavailable={*z.rooms[0].cells(),z.finish,*((i,0) for i in z.bays)}
    for axis in (0,1):
        width,height=(1,limit+1) if axis else (limit+1,1)
        for x in range(z.w-width+1):
            for y in range(z.h-height+1):
                rect=Rect(x,y,width,height)
                cells=list(rect.cells())
                if unavailable.intersection(cells) or old.intersection(cells[1:-1]):continue
                sign=-1 if cells[-1] in old else 1
                good.append((rect,axis,sign,len(cells),False))
    return good

def schedule(s,specs):
    # Preserve a seed's seven different moves per wing. When its pool has
    # no flat crossing, exchange just one small non-sloping obstacle.
    r=random.Random(735721+s.seed*931)
    options=[alignments(z) for z in s.layouts]
    longest=[max((a[3] for a in choiceset),default=0) for choiceset in options]
    natural=[i for i,sp in enumerate(specs) if WALL.intersection(sp) and longest[i]>=5]
    primary=r.choice(natural) if natural else max(range(3),key=lambda i:min(7,longest[i])+r.random())
    remaining=['Short measure','Subsidence']
    r.shuffle(remaining)
    for i,(z,spec) in enumerate(zip(s.layouts,specs)):
        wall=i==primary or len(natural)==2 and i in natural
        matches=[k for k,v in enumerate(spec) if v in (WALL if wall else JUMP)]
        if matches:
            k=r.choice(matches)
        else:
            k=r.choice([j for j in range(4,7) if spec[j] not in ('Overhang','Crawlspace')])
            spec[k]='Party wall' if wall else remaining.pop()
        z.corridor=k
        z.options=choices(z,options[i],wall)
        assert z.options,(s.seed,i,'no usable corridor')
        z.sunken=False
    # Use only a wall that existed in the original walk. A single office
    # wing may borrow a longer approach. Keep the other drops unaltered.
    from threshold import signature
    from crossings import SEQUENCES
    sig=signature(s.seed)
    have_wall='wall' in SEQUENCES[(sig>>12)%8]
    long=[z for z,sp in zip(s.layouts,specs) if sp[z.corridor] in WALL and
          any(n>=7 and main for rect,axis,sign,n,main in z.options)]
    if long and (sig>>20)%9>=(7 if have_wall else 2):
        long[(sig>>19)%len(long)].sunken=True

def pick(z,name,rng,attempt):
    # Existing full-width spans and walls beat remodelled office suites.
    # The lip is offset, with more runway in the normal direction of travel.
    wall=name in WALL
    def score(a):
        rect,axis,sign,n,main=a
        cells=list(rect.cells())
        straight=sum(z.gaps[between(p,q)].width==L for p,q in zip(cells,cells[1:]) if between(p,q) in z.gaps)
        backing=sum(between(c,(c[0]+axis*side,c[1]+(1-axis)*side)) not in z.gaps
                    for c in cells[1:-1] for side in (-1,1))
        return min(n,7)*1.24+.54*straight+.48*backing+min(attempt+2,10)*rng.random()
    rect,axis,sign,n,main=max(z.options,key=score)
    size=n*L
    if wall and main and n>=7 and z.sunken:
        # Sink the carpet BEFORE the lip. The landing is the actual floor of
        # the surrounding offices, with all its junctions still connected.
        sink=78 if n==7 or rng.randrange(2) else 90
        gap=864 if sink==78 else 953
        dip=967 if n==7 else 1100
        spare=size-461-dip-gap-610
        near=461+dip+round(spare*rng.uniform(.35,.67))
        return rect,axis,sign,n,main,Cut(near,near+gap,near+gap,rng.choice((-1,1)),dip,sink)
    jump=rng.choice((728,761,794,807)) if wall else {
        'Open seam':rng.choice((262,293,307)), 'Long jump':rng.choice((337,358,375)),
        'Short measure':381, 'Subsidence':301}[name]
    slope=307 if name=='Subsidence' and n>3 else (101 if name=='Subsidence' else 0)
    approach=651 if wall else (524 if n>3 else 429)
    landing=610 if wall else (462 if n>3 else 423)
    spare=size-jump-slope-approach-landing
    assert spare>=0
    near=approach+round(spare*rng.uniform(.45,.84))
    return rect,axis,sign,n,main,Cut(near,near+jump,near+jump+slope,rng.choice((-1,1)))

def break_floor(c):
    """The existing wing supplies both walls, all of the ceiling and lights,
    and the carpet up to each edge. Build only what shows through the cut."""
    from interior import WHITE, WARM, HUM, PIPES
    s,w,t=c.s,c.w,c.t
    cut=t.cut
    a,b,end=cut.near,cut.far,cut.end
    k=cut.side;mid=(a+b)/2
    sides=[]
    for side in (-1,1):
        x,y,_=c.p(mid,c.R*side,0)
        edge=x in (w.x,w.X) or y in (w.y,w.Y)
        sides.append(side*(c.R-(0 if edge else w.t)))
    lo,hi=sides
    c.m=mid
    c.flip=k
    # The floor one storey down has normal office finishes and a light
    # source of its own. No rim, rail, frame or in-world route marker.
    depth=-535
    c.fall(a,b,lo,hi,(min(cut.begin-122,max(156,a-1540)),0,0) if cut.dip else (max(156,a-1230),0,0))
    c.box(a,lo,depth-16,b,hi,depth,cap=c.mat)
    def under(x,y,X,Y,top,angle):
        # Only the face inside the opening is exposed. A horizontal cap
        # would overlap the carpet and show as a stripe at grazing angles.
        face=c.face(angle)
        s.box(c.bb(x,y,depth,X,Y,top),c.material,faces=[face])
        s.box(c.bb(x-.7,y-.7,depth,X+.7,Y+.7,depth+12),'Skirt',faces=[face],solid=False)
    if cut.dip:
        from swing import suspend
        low=cut.begin+cut.sink*4
        c.bank(cut.begin,low,0,-cut.sink,lo,hi)
        c.slab(low,a,-cut.sink,lo,hi,depth)
        suspend(s,c.p(cut.grip,(lo+hi)/2,cut.pole_height),hi-lo-8,w.h,90*t.axis)
        s.mark(c.tag+'Rail',*c.p(low+111,0,-cut.sink),c.angle)
    else:under(a-22,lo,a,hi,0,0)
    under(b,lo,b+22,hi,-42 if end>b else 0,180)
    for v,d in ((lo,-1),(hi,1)):
        under(cut.begin,min(v,v+12*d),end,max(v,v+12*d),0,-90*d)
    if end>b:
        c.bank(b,end,-42,0,lo,hi)
    if t.name=='Short measure':
        # The installed carpet ends on different tile seams at either side.
        c.slab(a,a+102,0,lo if k<0 else -8,hi if k>0 else 8,depth)
    # A closed office door has no landing. Sometimes the hall below has
    # the very same fitting as the hall overhead.
    farwall=hi if k<0 else lo
    opposite=c.face(90*k)
    if t.name in WALL:
        s.door(*c.p(mid,farwall,0)[:2],opposite,depth,mat='Oak',number=True)
        if cut.dip:
            s.plaque(*c.p(b,0,-143),c.face(180),93,32,'Louvre','Iron')
        elif t.name=='Missing gallery':
            for offset in (-247,0,247):
                s.clock(*c.p(mid+offset,farwall,114),opposite,'Clock2',22)
        elif t.name=='Paper chase':
            for offset in (-213,213):
                s.plaque(*c.p(mid+offset,farwall,-189),opposite,118,66,'Louvre','Iron',2,1)
        else:
            s.door(*c.p(mid,farwall,0)[:2],opposite,0,mat='Oak',number=True)
            s.outlet(*c.p(mid-169,farwall,0)[:2],opposite)
    else:
        s.plaque(*c.p(b,0,-180),c.face(180),97,49,'Louvre','Iron',2,1)
        s.outlet(*c.p(b,-98,0)[:2],c.face(180),depth+32)
    s.light(*c.p(mid,k*73,-279),c.r.uniform(.17,.34),c.r.choice((WHITE,WARM)),(-21,26),498)
    s.sound(c.p(mid,0,-301),c.r.choice((HUM,PIPES)),.123,.79)
    # Observations are only registered in development maps.
    s.mark(c.tag,*c.p(136,0,0),c.angle)
    s.tilt[c.tag]=-639
    s.mark(c.tag+'B',*c.p(c.D-117,0,0),c.angle+180)
    s.tilt[c.tag+'B']=-899
    s.mark(c.tag+'Edge',*c.p(a-241,0,0),c.angle)
    s.tilt[c.tag+'Edge']=-2213
    c.after=len(s.solid)
