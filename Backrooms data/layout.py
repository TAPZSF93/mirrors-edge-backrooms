"""The floor planner. No engine or asset dependencies.
Each rectangular office region owns a subset of the grid. Walls are decided
at region boundaries. The open-door graph is connected before low or high
shortcuts or any dressing are introduced.
"""
import random,math
from dataclasses import dataclass
from collections import defaultdict,deque
from itertools import product
L=420
@dataclass(frozen=True,slots=True)
class Rect:
    x:int
    y:int
    w:int
    h:int
    def cells(self):return product(range(self.x,self.x+self.w),range(self.y,self.y+self.h))
    @property
    def size(self):return self.w*self.h

def between(cell,other):
    i,j=cell;x,y=other
    return ('x',max(i,x),j) if i!=x else ('y',i,max(j,y))
def uturns(path):
    return sum(1 for a,c in zip(path,path[2:]) if a[0]!=c[0] and a[1]!=c[1])
def adj(edge):
    axis,i,j=edge
    return ((i-1,j),(i,j)) if axis=='x' else ((i,j-1),(i,j))
def edgepoint(e):
    a,i,j=e
    if a=='x':return (i*L,(j+.5)*L)
    return ((i+.5)*L,j*L)

@dataclass(slots=True)
class Gap:
    width:int
    offset:int
    kind:str
    @property
    def passable(self):return self.kind in ('open','portal','arch','frame')
    @property
    def left(self):return L//2+self.offset-self.width//2
    @property
    def right(self):return self.left+self.width

class Floor:
    def __init__(self,seed,index,w,h,entry,exit,profile):
        self.seed=seed
        self.profile=profile
        # Narrow runs, open plans and staggered suites have different floor
        # proportions, partition rules, sightlines and redundancy of routes.
        style,bias,loops,aperture,target,weights=[
            (((1,7),(1,6),(2,5)),.90,.103,.25,43,[3,6,8,7,6,2,2,1]),
            (((4,4),(5,3),(3,3)),.48,.318,.71,24,[2,2,2,2,1,5,7,8]),
            (((2,5),(3,4),(1,7)),.75,.197,.39,34,[5,7,3,1,2,7,5,2]),
            (((6,2),(2,6),(3,3)),.65,.245,.56,31,[2,4,6,4,3,3,6,3])
        ][profile]
        self.index=index;self.name=('Reception','Records','Returns')[index]
        self.inrun={};self.runs=[]
        self.wide={};self.fields=[];self.air=1
        self.w=w;self.h=h
        self.start=(0,entry);self.finish=(w-1,exit)
        self.r=random.Random(seed*104729+index*1723+151)
        cells=list(product(range(w),range(h)))
        edges=[(k,i,j) for i,j in cells for k in ('x','y') if (i if k=='x' else j)]
        self.interior=edges
        self.rooms=[];self.which={}
        def add(rect):
            for c in rect.cells():
                assert c in cellset and c not in self.which
                self.which[c]=len(self.rooms)
            self.rooms.append(rect)
        cellset=set(cells)
        if index==0:add(Rect(0,entry-2,5,5))
        if index==1:add(Rect(0,entry-1,4,3))
        if index==2:add(Rect(0,entry-1,3,3))
        r=self.r
        # Voids between office clusters are reserved before filling the smaller rooms.
        for shape in style:
            a,b=shape
            if r.random()<.5:a,b=b,a
            for t in range(60):
                rect=Rect(r.randint(2,w-a),r.randint(0,h-b),a,b)
                if all(p not in self.which for p in rect.cells()):
                    add(rect);break
        sizes=[shape for shape,count in zip([(1,1),(2,1),(3,1),(4,1),(5,1),(2,2),(3,2),(3,3)],weights) for _ in range(count)]
        for y in range(h):
            for x in range(w):
                if (x,y) in self.which:continue
                cand=[]
                for b,a in sizes:
                    for left,down in [(a,b),(b,a)]:
                        if x+left>w or y+down>h:continue
                        rect=Rect(x,y,left,down)
                        if all(p not in self.which for p in rect.cells()):cand.append(rect)
                add(r.choice(cand))
        self.border=defaultdict(list);openarea={}
        for edge in edges:
            a,b=(self.which[p] for p in adj(edge))
            if a==b:
                openarea[edge]=Gap(L,0,'open');continue
            self.border[tuple(sorted([a,b]))].append(edge)
        graph=defaultdict(list)
        for a,b in self.border:graph[a].append(b);graph[b].append(a)
        best=None
        for attempt in range(9):
            # A loopy spanning tree with bursts of depth-first growth.
            live=[0];visited={0};order=[]
            while live:
                j=-1 if r.random()<bias else r.randrange(len(live))
                parent=live[j]
                cand=[i for i in graph[parent] if i not in visited]
                if not cand:live.pop(j);continue
                q=r.choice(cand)
                order.append(tuple(sorted([parent,q])))
                visited.add(q);live.append(q)
            assert len(visited)==len(self.rooms)
            used=set(order)
            extra=[key for key in self.border if key not in used]
            r.shuffle(extra)
            order+=extra[:max(3,int(loops*len(extra)))]
            gaps=dict(openarea)
            for pair in order:
                edge=r.choice(self.border[pair])
                wide=r.random() < aperture
                kind=r.choices(['arch','open','frame'],[.39,.49,.12])[0]
                if wide:
                    width=r.choice([280,308,346,420])
                    if width==L:kind='open'
                else:width=r.choice([156,174,192,214,246])
                free=min(40,max(0,(L-width)//2-46))
                delta=r.choice([-free,0,0,0,free])
                gaps[edge]=Gap(width,delta,kind)
                if width==L and len(self.border[pair])>=2 and r.random()<.28:
                    for e in self.border[pair]:
                        if abs(e[1]-edge[1])+abs(e[2]-edge[2])==1:
                            gaps[e]=Gap(L,0,'open');break
            path=self.find(gaps)
            assert path
            score=-abs(len(path)-target)+(.05 if profile==0 else .16)*uturns(path)
            if not any(gaps[between(p,q)].width<315 for p,q in zip(path,path[1:])):score-=80
            if best is None or score>best[0]:best=score,gaps,path
        self.score,self.gaps,self.path=best
        # Parkour portals shorten some loops, but the plain walking path never needs one.
        nvault=0;nduck=0;choices=[]
        for edge in edges:
            if edge in self.gaps:continue
            a,b=adj(edge)
            if self.which[a]==0 or self.which[b]==0:continue
            dist=len(self.find(self.gaps,a,b))
            if dist<7:continue
            choices.append((r.random()+min(32,dist)/42,edge))
        for _,edge in sorted(choices,reverse=True):
            if nvault+nduck>=round(len(self.rooms)*.171):break
            if any(abs(edge[1]-e[1])+abs(edge[2]-e[2])<3 for e,a in self.gaps.items() if not a.passable):continue
            kind='duck' if nvault%2 and 2*nduck<nvault else 'vault'
            nvault+=kind=='vault';nduck+=kind=='duck'
            self.gaps[edge]=Gap(r.choice([204,232,268]),0,kind)
        self.vaults=nvault;self.slides=nduck
        self.route=[between(a,b) for a,b in zip(self.path,self.path[1:])]
        self.passages=[(e,a,b) for e,a,b in zip(self.route,self.path,self.path[1:]) if self.gaps[e].width<L]
        self.entrance=('x',0,entry);self.exit=('x',w,exit)
        self.gaps[self.entrance]=Gap(222,0,'portal')
        self.gaps[self.exit]=Gap(222,0,'portal')
        self.full=[*edges,*[('x',i,j) for i in (0,w) for j in range(h)],*[('y',i,j) for j in (0,h) for i in range(w)]]
        self.borders={e for e in self.full if e not in self.gaps}
    def find(self,gaps,start=None,goal=None):
        origin=start or self.start;dest=goal or self.finish
        seen={origin:None};q=deque([origin])
        while q:
            p=q.popleft()
            if p==dest:break
            x,y=p
            for c in [(x+1,y),(x,y-1),(x,y+1),(x-1,y)]:
                if c in seen or c not in self.which:continue
                a=gaps.get(between(p,c))
                if a and a.passable:seen[c]=p;q.append(c)
        if dest not in seen:return []
        path=[dest]
        while seen[path[-1]] is not None:path.append(seen[path[-1]])
        return list(reversed(path))
def plan(seed):
    r=random.Random(seed*3413+9)
    def side(num,near):return r.choice([1,2]) if near else r.choice([num-2,num-3])
    east=r.randrange(2)
    floors=[]
    for i,profile in enumerate(r.sample(range(4),3)):
        width,height=r.choice([[(18,8),(16,9),(17,9),(19,8)],
                              [(13,12),(14,12),(15,11),(12,13)],
                              [(12,12),(11,14),(13,11),(14,10)],
                              [(16,10),(13,12),(15,10),(12,13)]][profile])
        # Extra bays keep the new elevation changes separated by ordinary offices.
        width+=4;height+=2
        top=east if i!=1 else 1-east
        entry=side(height,1-top) if i else r.randint(2,height-3)
        floors.append(Floor(seed,i,width,height,entry,side(height,top),profile))
    return floors
if __name__=='__main__':
    import sys
    for z in plan(int(sys.argv[1]) if len(sys.argv)>1 else 417017):
        print(z.name,len(z.rooms),'rooms,',len(z.path),'steps,',len(z.passages),'gaps,',z.vaults,z.slides,'shortcuts')
        for y in range(z.h):
            print(''.join('+'+('---' if ('y',x,y) not in z.gaps else '   ') for x in range(z.w))+'+')
            line=''
            for x in range(z.w):
                e=z.gaps.get(('x',x,y))
                line+=(' ' if e and e.passable else ':' if e else '|')+(' * ' if (x,y) in z.path else '   ')
            print(line+(' ' if y==z.finish[1] else '|'))
