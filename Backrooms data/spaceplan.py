"""Wide stretches of ordinary office and open connections between floors.
The same wall graph owns both the tight passages and the uninterrupted runs.
"""
import random
from collections import deque
from layout import Gap,L,Rect,adj,between
from loft import DIR,around,step,dist,flood,connect
import hallways

# Session.Fresh compares the first wing of these six schedules before
# suggesting a seed. Every schedule visits all three degrees of openness.
AIR=((0,1,2),(1,2,0),(0,2,1),(2,0,1),(2,1,0),(1,0,2))

def interiors(rect):
    for i,j in rect.cells():
        if i>rect.x:yield ('x',i,j)
        if j>rect.y:yield ('y',i,j)

def reveal(z,protected,full):
    """Open a view or a through passage where the short walk misses the bays."""
    start=z.find(z.gaps)
    on=set(start)
    goal=(2,4,6)[z.air]
    hits=len(on.intersection(z.wide))
    if hits>=goal:return
    # Keep the original wall run on the direct line whenever it was there.
    lane=set(z.runs[z.corridor].rect.cells())
    preserve=lane<=on
    options=[]
    for p in sorted(z.wide):
        for q in around(p):
            if q not in z.which or q in protected or q in z.wide:continue
            e=between(p,q)
            if e in z.gaps:continue
            test=z.gaps.copy();test[e]=full
            path=z.find(test)
            if preserve and not lane.issubset(path):continue
            seen=sum(c in z.wide for c in path)
            if seen<=hits and q not in on:continue
            if seen<hits or len(path)<len(start)*.75:continue
            # A second adjacent opening lets a broad hall turn a corner.
            twin=None
            for d in (-1,1):
                off=(0,d) if p[0]!=q[0] else (d,0)
                a,b=step(p,off),step(q,off)
                if z.wide.get(a)!=z.wide[p] or b not in z.which or b in protected:continue
                wall=between(a,b);cross=between(b,q)
                if cross not in z.gaps or z.gaps[cross].width<L:continue
                if wall in z.gaps and not z.gaps[wall].passable:continue
                both=test.copy();both[wall]=full
                other=z.find(both)
                if len(other)<.75*len(start) or (preserve and not lane.issubset(other)):continue
                n=sum(c in z.wide for c in other)
                if n<seen:continue
                twin=wall;seen=n
                break
            score=3*min(goal,seen)+1.5*(twin is not None)+.33*(q in on)-.13*(len(start)-len(path))
            options.append((score,e,twin))
    if options:
        _,e,twin=max(options,key=lambda a:a[0])
        z.gaps[e]=full
        if twin:z.gaps[twin]=full

def lower(z):
    # Alternate which end is more open, even among seeds with the same
    # floor proportions. A wing can have both a long wide aisle and a
    # single pocket of space surrounded by tight, low suites.
    r=random.Random(68923*z.seed+61177*z.index+1313)
    from threshold import signature
    ranks=AIR[(signature(z.seed)>>16)%6]
    rank=z.air=ranks[z.index]
    budget=round((.17,.29,.41)[rank]*z.w*z.h*r.uniform(.92,1.08))
    z.wide={};z.fields=[];z.tone=[]
    l=z.loft
    forbidden={*z.inrun,*z.rooms[0].cells(),*l.flight,z.finish}
    # Keep the strongest narrow parkour portal. Windows are allowed over
    # open carpet, never over an incline or the middle of a wall run.
    shortcuts=[e for e in z.interior if e in z.gaps and z.gaps[e].kind in ('vault','duck')]
    if shortcuts:
        e=min(shortcuts,key=lambda e:sum(p not in forbidden for p in adj(e)))
        if all(p not in forbidden for p in adj(e)):forbidden.add(r.choice(adj(e)))
    candidates=[]
    dims=((2,9),(2,8),(2,7),(2,6),(2,5),(3,8),(3,7),(3,6),(3,5),(3,4),(4,6),(4,5),(4,4),(5,5),(3,3),(2,4),(2,3))
    for u,v in dims:
        for axis in range(1+(u!=v)):
            w,h=(u,v) if axis else (v,u)
            for i in range(z.w-w+1):
                for j in range(z.h-h+1):
                    q=Rect(i,j,w,h)
                    if not forbidden.isdisjoint(q.cells()):continue
                    cells=frozenset(q.cells())
                    # Prefer shape and scale to a high count of small pockets.
                    candidates.append((q,cells,axis,u,v,r.random()))
    ordinary=set(z.path)
    target=r.uniform(.2,.42) if r.randrange(2) else r.uniform(.58,.82)
    first_axis=r.randrange(2)
    kind=r.randrange(2)
    full=Gap(L,0,'open')
    while (len(z.wide)<budget or len(z.fields)<2) and candidates and len(z.fields)<7:
        walk=z.find(z.gaps);current=set(walk)
        near={p for c in current for p in around(c)}
        n=len(z.fields)
        long=(kind+n)%2
        if long:
            wish=r.choice(((2,6),(2,7),(2,8),(2,9),(3,7),(3,8)))
        else:
            wish=r.choice(((3,4),(3,5),(4,4),(4,5),(4,6),(5,5)))
        def score(candidate):
            q,cells,ax,u,v,noise=candidate
            hits=len(cells&current)
            pos=abs((q.x+q.w/2)/z.w-target)
            bonus=8 if ((v>=6 and v>=2*u) if long else (u>=3 and 4<=v<2*u)) else 0
            bonus-=abs(u-wish[0])*3.3+abs(v-wish[1])*1.85
            bonus+=int(ax==(n+first_axis)%2 and v>u)*1.3
            # Opening a room should reveal a run rather than erase its approach.
            return (min(q.size,23)*.18 + min(5,v-3)*.24 + min(3,u-1)
                    + min(hits,5)*1.19 + min(len(ordinary&cells),6)*.40
                    + min(3,len(near&cells))*.42 -pos*6 + noise*3.9 + bonus)
        q,cells,ax,u,v,_=max(candidates,key=score)
        z.fields.append(q)
        z.tone.append((ax,r.randrange(5),r.uniform(.72,.91),r.randrange(3)))
        for p in sorted(cells):z.wide[p]=n
        for e in interiors(q):z.gaps[e]=full
        # Often two spans run together. Keep some intervening pencil-thin
        # bottlenecks so a single door can still conceal a much larger space.
        boundary=[]
        for p in sorted(cells):
            for q2 in around(p):
                if q2 in cells or q2 in forbidden or q2 not in z.which:continue
                edge=between(p,q2)
                if edge not in z.gaps or not z.gaps[edge].passable:continue
                boundary.append(edge)
        r.shuffle(boundary)
        for edge in boundary[:1+rank]:
            if r.random() < (.43,.68,.87)[rank]:z.gaps[edge]=full
        target=1-target if rank!=2 or r.random()<.5 else r.random()
        candidates=[cand for cand in candidates if cand[1].isdisjoint(cells)]
    reveal(z,forbidden,full)
    z.borders={e for e in z.full if e not in z.gaps}
    z.passages=[(e,a,b) for e,a,b in zip(z.route,z.path,z.path[1:]) if z.gaps[e].width<L]
    assert z.fields and all(z.gaps[e].width==L for q in z.fields for e in interiors(q))

def feeds(strip,walk,deck,l):
    """Connect each far end of a swing to the upstairs maze without a U-turn."""
    free=walk-set(strip)
    trunk=deck-set(strip)
    goals=flood(trunk,l.top)|flood(trunk,l.flight[-1])
    used=set()
    for side in (strip[:2],strip[-2:][::-1]):
        # Walk out from the second and third cells back from each lip.
        # Stop on the existing loop so this never becomes a dead spur.
        todo=deque([side[0],side[1]])
        parent={c:None for c in side}
        while todo:
            p=todo.popleft()
            if p in goals:break
            for c in around(p):
                if c in free and c not in parent and c not in used:
                    parent[c]=p;todo.append(c)
        else:return None
        while p is not None:
            used.add(p);p=parent[p]
    return used

def upper(z,allow_rail=True,try_pair=False):
    """Make some of the carpet upstairs a continuation of a wide lower bay.
    A new bar is a shortcut between two real parts of the upper network.
    The open middle always has a usable lower floor, even on a missed catch.
    """
    r=random.Random(z.seed*81899+z.index*1169+771)
    l=z.loft
    l.rail=None;l.sprint=set();l.broad=set()
    free=set(z.which)-l.open-l.wells
    for v in z.runs:
        if not hallways.shared(v):free.difference_update(v.rect.cells())
    free.add(l.top)
    free=flood(free,l.top)
    assert l.deck<=free
    if allow_rail:
        ranks=[]
        clear=set(z.wide)-l.open-set(l.flight)-{l.top}
        # Prefer one continuous opening over a real hall for paired poles.
        # Each bank still needs three cells of runway and its own walk out.
        sizes=[(d,n) for d in ((1,0),(0,1)) for n in ((2,3) if try_pair else (2,))]
        for a in sorted(clear):
            for d,n in sizes:
                slot=tuple(step(a,d,j) for j in range(n))
                if any(p not in clear or z.wide[p]!=z.wide[a] or p in l.route for p in slot):continue
                strip=tuple(step(a,d,i) for i in range(-3,n+3))
                if not free.issuperset(strip):continue
                left=strip[:3];right=strip[-3:]
                if any(p in (l.top,l.flight[-1]) for p in strip):continue
                around_slots={v for p in slot for v in around(p)}
                if around_slots.intersection(l.open):continue
                rank=3*len(set(left+right)&l.deck)+3*len(set(slot)&set(z.path))
                rank+=4*(bool(set(left)&l.deck) and bool(set(right)&l.deck))
                rank+=2*len(around_slots&l.deck)+r.random()*4
                ranks.append((rank+100*(n==3),strip,d))
        for _,strip,d in sorted(ranks,reverse=True):
            slot=strip[3:-3]
            deck=l.deck-set(slot)
            if flood(deck,l.top)!=deck:continue
            walk=flood(free-set(slot),l.top)
            if not any(x==z.w-1 for x,y in walk):continue
            if not set(strip[:3]+strip[-3:])<=walk:continue
            tails=feeds(strip,walk,deck,l)
            if tails is None:continue
            # The short crossing supplements an existing, continuous walk.
            extras=set(tails)
            for side in (strip[:3],strip[-3:]):
                a,b=min(((p,q) for p in side for q in sorted(deck)),key=lambda pq:dist(*pq))
                extras.update(side);extras.update(connect(walk,a,b,r))
            if flood(deck|extras,l.top)!=deck|extras:continue
            l.rail=(slot,d);l.windows.append(slot)
            l.deck=deck|extras
            l.sprint=set(strip)-set(slot)
            l.broad.update(l.sprint)
            free=walk
            break
    # Grow a few unpartitioned upper stretches that follow a real path.
    # Retain narrow areas around those, especially on the more open floor below.
    target=(14,23,32)[z.air]
    choices=[]
    for w,h in ((2,5),(5,2),(3,4),(4,3),(3,3),(2,4),(4,2)):
        for x in range(z.w-w+1):
            for y in range(z.h-h+1):
                cells=set(Rect(x,y,w,h).cells())
                if not cells<=free:continue
                hits=len(cells&l.deck)
                if hits<3:continue
                score=hits+1.1*len(cells&set(l.route))+.95*len(cells&l.ring)+r.random()*5
                choices.append((score,cells))
    for _,cells in sorted(choices,key=lambda k:-k[0]):
        if len(l.broad-l.sprint)>=target:break
        if len(cells-l.broad)<6:continue
        l.deck.update(cells);l.broad.update(cells)
    assert flood(l.deck,l.top)==l.deck and l.deck.isdisjoint(l.open)
