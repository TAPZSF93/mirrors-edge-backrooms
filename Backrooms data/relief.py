"""Lay out height changes in the existing office graph before building walls.
A run can point in either direction on either axis. Its two end bays are
ordinary junctions. Only its inner bays must remain clear of side doors.
"""
from layout import L,adj,between,Gap,Rect
import math,random
from dataclasses import dataclass
import hallways

# Each entry has its own floor/obstacle profile. Rotation, proportions and
# reflected plans are variations of one entry, never counted as new routes.
POOLS=(
    ('Scissor stairs','Up and back','Missing gallery','Clerestory','Wrong floor','Balconies','Light wells','Blind landing'),
    ('The spillway','Paper chase','Underpass','Ridge line','Low tide','Stepped trench','Skyline','False horizon'),
    ('Saddle','Folded hall','Hanging file','Loading dock','Long jump','Half storey','Drainage','Low bridge','Hurdles','Shelf walk','Broken treads','Roof hatch','Downstairs'),
    ('Ticket window','Lintel','Service hatch','Step well','Divider','Sideboard','Knee wall','Turnstile','Overhang','Transfer','Plunge','Crawlspace','Spine','Counterweight','Open seam','Skylight','Shutters','Letterbox')
)
TIPS=(
    ('Switch to the other flight at the high landing.','Run up the blank wall. Quick turn and jump back onto the upper shelf. Take the side passage.',
     'Run along the unbroken side wall and kick off towards the far carpet.','Climb the terraced offices through the high window.',
     'Take the rising side of the partition. Leap to the other floor before the ceiling closes in.',
     'Leap diagonally from balcony to balcony across the lower offices.','Pick a route over the narrow edges of the square shafts.',
     'Follow the steps around the wall, then go over the sill.'),
    ('Jump from the rising lip to the opposite slope.','Take a shallow angle into the long wall and jump off towards the far bank.',
     'Follow the carpet below the beams. Slide beneath the lowest one.','Land on the narrow ridge. Follow the carpet down the other side.',
     'Descend the slope and clear the two low dividers.','Jump down to the two sunken landings and pull up at the far end.',
     'Climb the three staggered tops and drop down the other side.','Duck at the top of the first rise. The second slope is steeper.'),
    ('Drop into the hollow, then vault the sill.','Run up and over the folded floor. Jump the split at the crest.',
     'Thread the hanging panels, sliding below the last one.','Run up the bank, climb the high step and drop to the next landing.',
     'Take a running jump across the missing section.','Climb two ledges and slide under the beam above them.',
     'Drop beneath the office floor and climb the offset steps.','Slide into the dip under the bridge and run up the other side.',
     'Vault the first divider, then the higher one.','Follow the narrow shelf along the side wall.',
     'Use the broken stair flights to jump the missing treads.','Climb the sill into the small opening and crouch through.',
     'Go down the steps and leap onto the rising carpet.'),
    ('Vault through the open window.','Slide beneath the deep lintel.','Climb onto the low shelf and crouch through.',
     'Drop into the well and climb out.','Vault over the full-height counter.','Mantle the offset ledge and step down.',
     'Vault both low rails.','Cut across the offset partitions.','Crouch on the very short rise.',
     'Jump onto the narrow center island.','Jump to the lower landing and climb out.',
     'Follow the low, sloping ceiling.','Balance along the carpeted strip.','Climb the two unequal blocks.',
     'Jump the narrow break in the carpet.','Use the high opening above the step.','Slip beneath the offset shutters.',
     'Climb onto the sill and slide through the slot.')
)
NAMES=sum(POOLS,())
HELP=dict(zip(NAMES,sum(TIPS,())))
assert len(HELP)==sum(map(len,POOLS))
HELP.update(hallways.TIPS)

@dataclass
class Run:
    name:str
    rect:Rect
    axis:int
    sign:int
    track:int
    width:int
    length:int
    salt:int
    main:bool
    cut:hallways.Cut|None=None
    uphill:int=0
    def point(self,u,v=0):
        a=self.rect
        f=u if self.sign==1 else self.length*L-u
        l=self.width*L*.5+v*self.sign*(1 if not self.axis else -1)
        return (a.x*L+(l if self.axis else f),a.y*L+(f if self.axis else l))
    def bounds(self,w):
        r=self.rect
        return (w.x+r.x*L,w.y+r.y*L,w.x+(r.x+r.w)*L,w.y+(r.y+r.h)*L)

def reserve_runs(s):
    rng=random.Random(177107*s.seed+2753)
    groups=[rng.sample(pool,k) for pool,k in zip(POOLS,(3,3,6,9))]
    # Each seed includes actual slopes in each wing, in addition to the
    # large bays. Re-draw the medium pool if one wing has none.
    sloping={'Saddle','Folded hall','Loading dock','Low bridge','Downstairs'}
    for _ in range(128):
        if all(sloping.intersection(groups[2][i:i+2]) for i in (0,2,4)):break
        groups[2]=rng.sample(POOLS[2],6)
    else:
        # Keep the guarantee even for a long sequence of unlucky draws.
        groups[2]=['Downstairs','Long jump','Low bridge','Half storey','Folded hall','Broken treads']
    # Require at least eight inclined surfaces. Preserve the wall run
    # when a different flat section could take a sloping route instead.
    def slopes(name):
        if name in ('Wrong floor','Blind landing','The spillway','Underpass','Ridge line',
                    'Low tide','Saddle','Folded hall','Low bridge','Overhang','Crawlspace'):return 2
        if name=='False horizon':return 3
        return int(name in ('Loading dock','Downstairs'))
    count=sum(slopes(t) for group in groups for t in group)
    for i in sorted(range(3),key=lambda k:groups[1][k]=='Paper chase'):
        if count>=8:break
        if slopes(groups[1][i]):continue
        groups[1][i]=rng.choice([name for name in POOLS[1] if name not in groups[1] and slopes(name)])
        count+=slopes(groups[1][i])
    s.traversals=[];s.embedded=[];s.slopes=[];s.resets=[]
    specs=[[groups[0][i],groups[1][i],*groups[2][2*i:2*i+2],*groups[3][3*i:3*i+3]] for i in range(3)]
    hallways.schedule(s,specs)
    for z,spec in zip(s.layouts,specs):
        lay(z,spec)
        import loft
        loft.plan(z)
        import spaceplan
        spaceplan.lower(z)
        s.traversals.extend(z.runs)
    # Try the remaining wing as well if either preferred span is blocked.
    left=2
    # Keep one familiar short traverse. On other floors the same daylight
    # opening can continue for another bay, with a transfer in mid-air.
    from threshold import signature
    sig=signature(s.seed)
    pair=(sig>>22)&1
    if (sig>>12)%8 in (0,1,2,3,6) and (sig>>20)%3==0:pair=-1
    for z in sorted(s.layouts,key=lambda z:z.index==s.seed*77%3):
        spaceplan.upper(z,allow_rail=left>0,try_pair=left==2-pair)
        left-=int(z.loft.rail is not None)
    assert len({r.name for r in s.traversals})==21

def lay(z,spec):
    r=random.Random(81971*z.seed+239*z.index+83735)
    protect={*z.rooms[0].cells(),z.finish,*((i,0) for i in z.bays)}
    old={p:i for i,p in enumerate(z.path)}
    def try_plan(attempt):
        taken=set(protect);zones={};blocked=set();runs=[None]*len(spec)
        k=z.corridor
        rect,ax,sign,n,main,cut=hallways.pick(z,spec[k],r,attempt)
        lane=Run(spec[k],rect,ax,sign,k,1,n,r.randrange(1<<32),main,cut)
        runs[k]=lane
        for cell in rect.cells():
            taken.add(cell);zones[cell]=k
            if cut.closed(lane,cell[ax]-(rect.x,rect.y)[ax]):blocked.add(cell)
        def dim(q):
            # Vary the footprint, retaining room for a full running start.
            if q==0:return (6,2)
            if q==1:return (r.choice([5,6,6]) if attempt<2 else 5,1)
            if q in (2,3):return (4 if attempt or r.random()<.67 else 5,1)
            return (3,1)
        for q,name in enumerate(spec):
            if q==k:continue
            length,width=dim(q)
            best=-10000;choice=None
            for ax in (0,1):
                a,b=(width,length) if ax else (length,width)
                for i in range(z.w-a+1):
                    for j in range(z.h-b+1):
                        rect=Rect(i,j,a,b)
                        cells=tuple(rect.cells())
                        if not taken.isdisjoint(cells):continue
                        def lane(c):return c[ax]-(i,j)[ax]
                        # A run never swallows a turn leading to a side door.
                        # Retain the course of the original walk through the wing.
                        hits=sorted((old[c],lane(c)) for c in cells if c in old)
                        if hits and (hits[0][1] not in (0,length-1) or hits[-1][1] not in (0,length-1)
                                    or hits[-1][0]-hits[0][0]!=len(hits)-1):continue
                        through=bool(hits and hits[0][1]!=hits[-1][1])
                        near=sum((x+dx,y+dy) in old for x,y in cells for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
                        score=r.random()*4+(16 if through else 1.6 if hits else 0)+min(2,near*.57)
                        sep=min(math.hypot(i+a*.5-v.rect.x-v.rect.w*.5,j+b*.5-v.rect.y-v.rect.h*.5) for v in runs if v)
                        score+=min(5.5,sep)*.67
                        # Avoid opening straight from a paced corridor onto
                        # the next obstacle when ordinary offices are available.
                        if any(between(c,p) in z.gaps for c in cells
                               for p in ((c[0]+1,c[1]),(c[0]-1,c[1]),(c[0],c[1]+1),(c[0],c[1]-1))
                               if p in zones):
                            score-=3.8
                        # Prefer runs beside existing walls and avoid wrapping
                        # the entire perimeter in obstacles.
                        if i==0 or j==0 or i+a==z.w or j+b==z.h:score-=1.1
                        if score>best:
                            best=score;choice=(rect,ax,hits,through,cells)
            if not choice:return None
            rect,ax,hits,through,cells=choice
            sign=(1 if hits[0][1]==0 else -1) if through else r.choice((-1,1))
            run=Run(name,rect,ax,sign,q,width,length,r.randrange(1<<32),through)
            runs[q]=run;taken.update(cells)
            for c in cells:
                zones[c]=q
                if 0<c[ax]-(rect.x,rect.y)[ax]<length-1:blocked.add(c)
        # Reconnect orphaned areas with as few new openings as possible.
        # Require a detour through other offices around the hardest moves.
        # Remove a cross-section from the graph for this connectivity pass
        # only. The real crossing still exists as a shortcut in either direction.
        advanced={'Up and back',*hallways.WALL}
        bypass=set()
        for run in runs:
            if run.name not in advanced:continue
            q=run.rect
            for j in range(run.width):
                mid=run.length//2
                if run.cut:
                    mid=round((run.cut.near+run.cut.far)/(2*L))
                    if run.sign<0:mid=run.length-mid
                bypass.add(('y',q.x+j,q.y+mid) if run.axis else ('x',q.x+mid,q.y+j))
        gaps=z.gaps.copy();free=[];ends=[[[],[]] for _ in runs]
        parent={c:c for c in z.which}
        def root(c):
            while c!=parent[c]:
                parent[c]=parent[parent[c]];c=parent[c]
            return c
        def join(a,b):
            a=root(a);b=root(b);parent[a]=b
        for e in z.interior:
            a,b=adj(e)
            if a not in zones and b not in zones:
                free.append(e);continue
            if zones.get(a)==zones.get(b):
                gaps[e]=Gap(L,0,'open');continue
            if a in blocked or b in blocked:
                gaps.pop(e,None);continue
            for c in (a,b):
                if c in zones:
                    v=runs[zones[c]]
                    position=c[v.axis]-(v.rect.x,v.rect.y)[v.axis]
                    if position not in (0,v.length-1):continue
                    end=int(position!=0)
                    ends[v.track][end].append(e)
            if e in gaps:
                if gaps[e].passable:
                    # Carry the full span through the junction. Keep narrow
                    # side doorways away from the center of a running line.
                    straight=any(c in zones and runs[zones[c]].axis==int(e[0]=='y') for c in (a,b))
                    if straight or gaps[e].width==L:
                        gaps[e]=Gap(L,0,'open')
                    else:
                        gaps[e]=Gap(max(210,gaps[e].width),0,'open')
                else:gaps.pop(e)
            free.append(e)
        for pair in ends:
            for options in pair:
                if not options:return None
                if not any(e in gaps for e in options):
                    # Avoid opening arbitrary new holes through the bespoke lobby.
                    ok=[e for e in options if all(z.which[c] for c in adj(e))]
                    if not ok:return None
                    def along(e):
                        return any(c in zones and runs[zones[c]].axis==int(e[0]=='y') for c in adj(e))
                    e=r.choice([e for e in ok if along(e)] or ok)
                    gaps[e]=Gap(L if along(e) else 244,0,'open')
        for e in z.interior:
            if e in gaps and gaps[e].passable and e not in bypass:join(*adj(e))
        r.shuffle(free)
        for e in free:
            a,b=adj(e)
            if root(a)==root(b) or not z.which[a] or not z.which[b]:continue
            gaps[e]=Gap(226,0,'open')
            join(a,b)
        if len({root(k) for k in z.which})>1:return None
        if any(e not in gaps or not gaps[e].passable for e in z.route):return None
        if not any(g.kind in ('vault','duck') for g in gaps.values()):
            for e in free:
                if e not in gaps and all(z.which[c] and c not in zones for c in adj(e)):
                    gaps[e]=Gap(208,0,'vault');break
        return gaps,zones,runs,bypass
    ok=None
    for attempt in range(80):
        if attempt==40:
            # A straightaway beside the entrance may be the only exit
            # from that corner. A wall run there has no room for a detour.
            # Move the same obstacle onto a long side branch instead.
            other=hallways.choices(z,[],spec[z.corridor] in hallways.WALL)
            if not other:break
            z.options=other
        candidate=try_plan(attempt)
        if not candidate:continue
        if not ok:ok=candidate
        # Favour existing routes where the crossing remains in the direct
        # line after new office connections (including a detour) are made.
        gaps,_,runs,_=candidate
        lane=runs[z.corridor]
        crossing=list(lane.rect.cells())
        if set(crossing).issubset(z.find(gaps)):
            ok=candidate
            break
        if attempt>=4:break
    assert ok,(z.seed,z.index,'no continuous route')
    z.gaps,z.inrun,z.runs,z.bypass=ok
    z.borders={e for e in z.full if e not in z.gaps}
    z.passages=[(e,a,b) for e,a,b in zip(z.route,z.path,z.path[1:]) if z.gaps[e].width<L]

def panels(w,extra=(),floor=False):
    # Exact subtraction from ceiling/floor without adding a collision seam
    # underneath the slope. Join neighboring strips of identical width.
    x,y,X,Y=w.x,w.y,w.X,w.Y
    cuts=[v.bounds(w) for v in w.z.runs if not v.cut and (floor or not hallways.shared(v))]+list(extra)
    if floor:cuts.extend(v.cut.bounds(v,w) for v in w.z.runs if v.cut)
    ys=sorted({y,Y,*[v for b in cuts for v in (b[1],b[3])]})
    active={}
    for b,B in zip(ys,ys[1:]):
        a=x;spans=[]
        for l,_,r,_ in sorted(k for k in cuts if k[1]<=b and k[3]>=B):
            assert a<=l
            if l>a:spans.append((a,l))
            a=r
        if X>a:spans.append((a,X))
        for key in list(active):
            if key not in spans:yield key[0],active.pop(key),key[1],b
        for key in spans:active.setdefault(key,b)
    for (a,A),b in active.items():yield a,b,A,Y

def embed(w,wall,r,outdoor=None):
    from threshold import prop,soft,shadow,CHAIR,WALLCLOCK,STOP,KEEP,STOOL,NORMAL,add,mul
    from variations import overlaps,centered
    z=w.z;s=w.s
    choices=[]
    for e in sorted(z.borders-w.dressed):
        for c in adj(e):
            if c not in z.which or c in z.inrun or c in w.clear or not z.which[c] or c==z.finish:continue
            if any(other in z.inrun for other in adj(e)):continue
            side=w.wallside(e,c);n=NORMAL[side]
            x,y=w.edgeframe(e,0,side)
            p,q,_=add((x,y,0),mul(n,175))
            if any(overlaps(centered(p,q,167,127,side<2),bb) for bb in (*w.solids,*w.closed,*w.voids,*w.keepout)):continue
            if any(math.dist((x,y),w.edge(a))<563 for a in w.barges):continue
            if any(math.dist((x,y),pt)<812 for _,_,pt in w.scenes):continue
            if any(math.dist((x,y),v[2][:2])<1318 for v in s.embedded):continue
            if outdoor and any(math.dist((x,y),a[2][:2])<1230 for a in s.stranded):continue
            exterior=sum(neighbor in z.which for neighbor in adj(e))==1
            choices.append((r.random()+.87*(c in z.path)+.76*(wall and exterior),e,x,y,side))
    if not choices:return
    _,e,x,y,side=max(choices)
    angle=(0,180,90,-90)[side]
    def at(d,h=0):return add((x,y,h),mul(NORMAL[side],d))
    sig=r.choice((-1,1))
    if outdoor:
        from misplaced import breach
        breach(s,'Intruder'+str(w.idx),outdoor,at,angle,sig,wall)
        w.dressed.add(e)
        return
    if wall:
        k=r.randrange(3)
        if k==0:
            asset=CHAIR;pos=at(-7,119)
            prop(s,asset,pos,.94,angle+sig*56,False,sig*62,-31)
        elif k==1:
            asset=WALLCLOCK;pos=at(2,135)
            prop(s,asset,pos,2.14,angle+180+sig*40,False,-37*sig,38)
            s.sound(at(14,147),'A_Prop_Clock.A_Prop_Clock',.145,.819)
        else:
            asset=KEEP;pos=at(1.5,139)
            prop(s,asset,pos,1.57,angle+180+sig*36,False,31*sig,-19)
        shadow(s,x,y,112,32,35,53)
    else:
        if r.randrange(2):
            asset=CHAIR;pos=at(104,-36)
            prop(s,asset,pos,1.19,angle+73,False,-28*sig,21)
        else:
            asset=STOP;pos=at(109,-126)
            prop(s,asset,pos,1.08,angle+176,False,sig*34,17)
        shadow(s,*at(105)[:2],-4,48,51,15)
    soft(s,*at(151,158),.47,434)
    tag='Buried'+str(len(s.embedded))
    s.mark(tag,*at(285),angle+180)
    s.tilt[tag]=-1093 if wall else -5366
    s.embedded.append((w.idx,wall,pos,asset,tag))
    w.dressed.add(e)

def construct(s):
    import terrain,loft
    s.bays=[]
    for w in s.wings:
        w.upper=w.h+34
        w.roof=w.upper+random.Random(7319*s.seed+983*w.idx).choice((301,323,347,363))
        if w.z.loft.rail:w.roof=max(w.roof,w.upper+346)
        for v in w.z.runs:
            c=terrain.Bay(w,v)
            if v.uphill:
                loft.fork(c)
                s.bays.append(c)
                continue
            if v.cut:
                hallways.break_floor(c)
                s.bays.append(c)
                continue
            i=(0,1,2,2,3,3,3)[v.track]
            (terrain.large,terrain.long,terrain.middle,terrain.short)[i](c,POOLS[i].index(v.name))
            c.ceiling()
            s.bays.append(c)
        loft.construct(w)
    assert len(s.slopes)>=8
    r=random.Random(s.seed*628817+88)
    wings=list(s.wings);r.shuffle(wings)
    # About two anomalies in more than a hundred ordinary rooms.
    embed(wings[0],True,r)
    embed(wings[1],False,r)
    if r.random()<.23:embed(wings[2],bool(r.randrange(2)),r)
    if hasattr(s,'spill'):
        for i,w in enumerate(wings):
            embed(w,(i+s.seed)%2==0,r,s.spill[3+i])
    # Probe names and keys are development-only, stripped in Scene.finish.
    names=[c.tag for c in s.bays]+[b[4] for b in s.embedded]
    keys='One Two Three Four Five Six Seven Eight Nine Zero H J K L B C G V X Z U I O P'.split()
    for key,name in zip(keys,names):s.binds[key]='ce '+name
