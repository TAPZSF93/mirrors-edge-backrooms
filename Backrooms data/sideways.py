"""Two long side loops, one drawn from each room deck. They meet the
existing office grid twice, so a side door can be a way around a partition.
"""
import random
from layout import L
from loft import around,dist
from suite import Suite,N
import hallways
from east import INNER

F,H=INNER

def assign(s,r,lower,upper):
    # A room already drawn on the way out never appears in the side loops.
    s.detours=[]
    low,high=({p[i] for pairs,*_ in s.pairs for p in pairs} for i in (0,1))
    s.detour_keys=[r.choice([k for k in roster if k not in used]) for roster,used in ((lower,low),(upper,high))]
    s.detour_order=r.sample(range(3),3)
    s.detour_upper=r.choice([0,2])
    s.detour_salt=r.getrandbits(32)
    s.side_bays=None

def reserve(s,zs):
    if not hasattr(s,'detour_keys'):return
    # Keep the lower loop out from under the upper bypass that dips INTO
    # an office. Each of the other two bypasses stays above the lower lid.
    def safe(z):
        return (z.index+random.Random(z.seed*1009).randrange(3))%3!=2
    r=random.Random(s.detour_salt)
    for idx in s.detour_order:
        z=zs[idx]
        if not safe(z):continue
        row=z.h-1
        cells=[(i,row) for i in range(1,z.w-1) if (i,row) not in z.inrun and
               z.which.get((i,row),0) and (i,row) not in z.loft.clear]
        candidates=[(r.random()+.34*(dist(p,q)-6)-.4*(z.which[p]!=z.which[q]),
                     p,q) for p in cells for q in cells if q[0]-p[0] in (6,7)]
        if not candidates:continue
        _,p,q=min(candidates)
        # Pass only the edges to the perimeter wall pass, leaving the old
        # room graph, door choices and saved navigation path untouched.
        s.side_bays=(idx,p,q)
        return

def lower(w):
    v=getattr(w.s,'side_bays',None)
    w.side_edges=set()
    if v and v[0]==w.idx:
        _,a,b=v
        w.side_edges={('y',p[0],w.z.h) for p in (a,b)}
        w.dressed.update(w.side_edges)
        w.s.detours.append(Loop(w,0,a,b,1))

def upper(w):
    # Only Reception and Returns have clear space on both sides above the
    # ordinary office lid. The Records service room occupies that height.
    if w.idx!=w.s.detour_upper or not hasattr(w,'link'):return set()
    z=w.z;l=z.loft
    direction=-w.link.sy
    j=0 if direction<0 else z.h-1
    allowed=set(z.which)-l.wells-l.open
    for v in z.runs:
        if not hallways.shared(v):allowed.difference_update(v.rect.cells())
    # Find the nearest actual deck tile for each possible street opening.
    path={p:[p] for p in sorted(l.deck) if p in allowed}
    queue=list(path)
    for p in queue:
        for q in around(p):
            if q in allowed and q not in path:
                path[q]=[q]+path[p]
                queue.append(q)
    r=random.Random(w.s.detour_salt+92)
    def outside(p):return p[0],p[1]+direction
    available=[(i,j) for i in range(1,z.w-1)
               if (i,j) in path and outside((i,j)) not in l.deck|l.open]
    costs=[]
    for a in available:
        for b in available:
            if b[0]-a[0] not in (6,7):continue
            if any((x,j+direction) in l.deck|l.open for x in range(a[0],b[0]+1)):continue
            cost=len(path[a])+len(path[b])+2*len(set(path[a])&set(path[b]))
            cost-=min(8,dist(path[a][-1],path[b][-1]))*.73
            costs.append((cost+r.random()*2,a,b))
    if not costs:return set()
    _,a,b=min(costs)
    l.deck.update(path[a]+path[b])
    w.s.detours.append(Loop(w,1,a,b,direction))
    return {(p,outside(p)) for p in (a,b)}

class Loop:
    def __init__(self,w,floor,a,b,sign):
        self.w,self.floor,self.sy=w,floor,sign
        self.key=w.s.detour_keys[floor]
        self.ports=a,b
        self.A,self.B=w.cell(a)[0],w.cell(b)[0]
        self.base=w.Y if sign==1 else w.y
        self.points=[]
    def build(self):
        from upstairs import UPPER
        from downstairs import LOWER
        w=self.w;s=w.s;upper=self.floor;sy=self.sy
        book=UPPER if upper else LOWER
        name,R,H0,wall,rug,form=book[self.key]
        r=random.Random(s.detour_salt+31*upper)
        R+=r.choice((0,51,-37))
        h=H0 if upper else min(H0,w.h)
        z=w.upper if upper else 0
        a,b=self.A,self.B
        X=a+210
        D=b-a-420
        depth=R+r.choice((231,311,385))
        center=self.base+sy*depth
        self.points=[(a,self.base),(a,center),(b,center),(b,self.base)]
        self.first=len(s.solid)
        # Two elbow corridors let a second seeded room plug into the side
        # of a wing facing either north or south without rotating its props.
        for x,sign in ((a,1),(b,-1)):
            Y=self.base
            c=Suite(s,'Elbow','Turn',(x,Y,z),sy,210,210,H,w.wallmat,'Damp' if w.idx==1 else 'Carpet')
            cap=27 if upper else 34
            if upper:
                c.wall(-210,0,-F,cap,h=w.roof-z)
                c.wall(F,0,210,cap,h=w.roof-z)
            c.box(-F,0,H,F,cap,(w.roof-z if upper else w.h))
            c.slab(-F,0,F,depth+F)
            c.lid(-F,0,F,depth+F)
            A,B=sorted([sign*F,sign*210])
            c.slab(A,depth-F,B,depth+F)
            c.lid(A,depth-F,B,depth+F)
            start=-F-21 if sign>0 else F
            other=F if sign>0 else -F-21
            c.wall(start,cap,start+21,depth+F)
            c.wall(other,cap,other+21,depth-F)
            c.wall(A,depth-F-21,B,depth-F)
            c.wall(min(A,-F),depth+F,max(B,F),depth+F+21)
            c.lamp(0,depth,.54,turn=False)
            c.lamp(0,depth*.45,.43 if sign>0 else .23,turn=False)
            if sign==1:
                c.sign(0,depth+F,158,N,71,48,'Vent')
                c.mark('Out'+str(upper),0,depth-435,0,90)
        self.stop=len(s.solid)
        self.room=c=Suite(s,('Up' if upper else 'Down')+self.key,name,(X,center,z),r.choice((1,-1)),D,R,h,
                        wall or w.wallmat,rug or ('Damp' if w.idx==1 else 'Carpet'),r.getrandbits(32))
        c.key=self.key
        c.frame(0,0,INNER,INNER,floor=form!='cut')
        book.draw(self.key,c)
        c.done()
        w.extension.loops[upper]=self
