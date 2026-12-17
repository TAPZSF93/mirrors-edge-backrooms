"""Optional routes between separate upper corridors. Distances are cm.
The two entries share the existing office grid. The turns, windows, stairs
and undercrossing beyond it are built in one local coordinate frame.
"""
from interior import *
from loft import L,step,around,dist
from collections import deque
from threshold import stool,prop,soft,CASTER,SOFA
import math,random

def approaches(w):
    # Grow outward from existing upper halls. The lower maze remains
    # intact, including any double-height moves protruding through its lid.
    z=w.z;l=z.loft
    hot=[b for b in w.s.solid if b[5]>w.upper-17 and b[2]<w.roof+16]
    skip=l.wells|l.open|{p for t in z.runs if not t.cut for p in t.rect.cells()}
    cells=set()
    for x in range(z.w):
        for y in range(-1,z.h+1):
            p=(x,y)
            if p in skip or p in l.deck:continue
            a,b=w.cell(p)
            if not any(i<a+195 and I>a-195 and j<b+195 and J>b-195 for i,j,_,I,J,_ in hot):
                cells.add(p)
    r=random.Random(z.seed*10399+762*w.idx)
    def walk(port,avoid):
        q=deque([(port, [port])]);seen={port}
        while q:
            p,path=q.popleft()
            for v in around(p):
                if v in seen or v in avoid:continue
                if v in l.deck:return path+[v]
                if v in cells:
                    seen.add(v);q.append((v,path+[v]))
        return []
    kind=(w.idx+random.Random(z.seed*1009).randrange(3))%3
    pairs=[]
    # Beyond the outer edge, stay within this wing's X span. Records
    # already has a service corridor on the north face.
    sides=[(1,z.h)]
    if w.idx!=1:sides.append((-1,-1))
    for sign,row in sides:
        paths={}
        for x in range(1,z.w-1):
            p=(x,row)
            if p in cells:
                path=walk(p,set())
                if path:paths[x]=path
        for a,pa in paths.items():
            for b,pb in paths.items():
                if not 3<=abs(a-b)<=8:continue
                if kind==0 and abs(a-b)<4:continue
                if kind==0 and not 0<=a-3*(1 if b>a else -1)<z.w:continue
                if set(pa)&set(pb):
                    pb=walk(pb[0],set(pa))
                    if not pb:continue
                cost=len(pa)+len(pb)+abs(abs(a-b)-5)*.55
                # Two different parts of the trail are better than a
                # detour out and back through the same junction.
                cost-=min(9,dist(pa[-1],pb[-1]))*.62
                cost-=sum(1.5 for p in (pa[-1],pb[-1]) if p in l.route)
                pairs.append((cost+r.random()*3,sign,pa,pb))
    if not pairs:
        # A tall office can leave only a single pass through the perimeter.
        # Fan back out on the inside of that pass. Never route both arms
        # back to the very same deck square, or through the opposite port.
        row=z.h+1
        cells.update((i,row) for i in range(z.w))
        for a in range(3,z.w-4):
            b=a+(4 if kind==0 else 3)
            pa=walk((a,row),{(b,row)})
            if not pa:continue
            pb=walk((b,row),set(pa))
            if not pb:
                for separation in (5,3,1):
                    avoid={p for p in l.deck if dist(p,pa[-1])<separation}
                    pb=walk((b,row),avoid|{pa[0]})
                    if pb:break
            if pb:
                shared=len(set(pa)&set(pb))
                cost=len(pa)+len(pb)+3*shared-.5*dist(pa[-1],pb[-1])
                pairs.append((cost,1,pa,pb))
    if not pairs:
        return set()
    _,d,p,q=min(pairs)
    l.deck.update(p+q)
    w.link=Link(w,p,q,d,kind,r)
    return {(a[0],step(a[0],(0,d))) for a in (p,q)}

class Link:
    def __init__(self,w,p,q,d,kind,r):
        self.w,self.s,self.kind,self.r=w,w.s,kind,r
        self.p,self.q=p,q
        self.x,y=w.cell(p[0]);self.y=y+d*210
        self.sy=d;self.sx=1 if q[0][0]>p[0][0] else -1
        self.D=L*abs(p[0][0]-q[0][0])
        self.Z=w.upper;self.H=w.roof-w.upper
        self.wall=w.wallmat;self.mat='Damp' if w.idx==1 else 'Carpet'
        self.trace=[]
        self.name=('Underpass','Last step','Pinch')[kind]
    def at(self,x,y,z=0):return (self.x+self.sx*x,self.y+self.sy*y,self.Z+z)
    def bb(self,x,y,z,X,Y,Z):
        a=self.at(x,y,z);b=self.at(X,Y,Z)
        return tuple(map(min,a,b))+tuple(map(max,a,b))
    def side(self,k):return k^int((self.sx if k<2 else self.sy)<0)
    def mark(self,name,x,y,z=0,side=S,tilt=0):
        self.s.mark(name,*self.at(x,y,z),(0,180,90,-90)[self.side(side)])
        self.s.tilt[name]=tilt
    def box(self,x,y,z,X,Y,Z,mat=None,solid=True):
        self.s.box(self.bb(x,y,z,X,Y,Z),mat or self.wall,solid=solid)
    def floor(self,x,y,X,Y,z=0):
        a,b,_,A,B,_=self.bb(x,y,0,X,Y,1)
        self.s.floor(a,b,A,B,self.Z+z,self.mat,17)
    def lid(self,x,y,X,Y,z):
        a,b,_,A,B,_=self.bb(x,y,0,X,Y,1)
        self.s.lid(a,b,A,B,self.Z+z)
    def partition(self,x,y,X,Y,h,z=0,mat=None):
        a,b,_,A,B,_=self.bb(x,y,0,X,Y,1)
        self.s.wall(a,b,A,B,self.Z+z,h-z,mat or self.wall)
    def light(self,x,y,h,power=.81,turn=False,tint=WARM):
        self.s.lamp(*self.at(x,y,h),turn,power,tint)
    def shelf(self,x,y,X,Y,h,bottom=0):
        self.box(x,y,bottom,X,Y,h,[self.wall]*4+[self.mat,'Tile'])
    def join(self,x,h):
        if h>self.H:self.box(x-210,0,self.H,x+210,16,h)
        elif h<self.H:self.box(x-210,0,h,x+210,16,self.H)
    def run(self):
        self.start=len(self.s.solid)
        (self.crossing,self.stair,self.throat)[self.kind]()
        self.stop=len(self.s.solid)
    def office(self,x,X,y,z):
        # Three narrow, unglazed internal windows. Clear height 74,
        # divided by metal mullions, smaller than a crouching runner.
        s=self.s;h=z+316;end=y+853;back=y+24
        self.floor(x,back,X,end,z)
        self.lid(x,back,X,end,h)
        self.partition(x-18,back,x,end,h,z)
        self.partition(X,back,X+18,end,h,z)
        self.partition(x,end,X,end+16,h,z)
        self.partition(x,y,X,back,z+119,z)
        self.box(x,y,z+193,X,back,h)
        self.box(x,y-4,z+116,X,back+3,z+121,'Oak')
        self.box(x,y-2,z+190,X,back+2,z+195,'Nickel')
        for i in range(4):
            u=x+(X-x)*i/3
            self.box(max(x,u-12),y,z+119,min(X,u+12),back,z+194,'Bone')
        cx=(x+X)/2
        self.s.door(*self.at(cx+151,end)[:2],self.side(N),self.Z+z,'Oak')
        self.s.clock(*self.at(cx-131,end,z+181),self.side(N),'Clock2',28)
        self.partition(x+112,y+495,x+186,end,h,z)
        for i in range(3):
            u=x+(X-x)*(i+.5)/3
            for j in range(2):
                self.light(u,y+235+406*j,h,.62 if (i,j)!=(2,0) else .09,True,WHITE)
        for i in range(5):
            u=cx+(i-2)*114
            v=y+375+(i%2)*112
            if self.kind==1:
                stool(s,*self.at(u,v,z),1.11,90*self.sy if i!=3 else -90*self.sy,solid=False)
            else:
                prop(s,CASTER,self.at(u,v,z),1.1,90*self.sy,False)
        if self.kind==2:
            prop(s,SOFA,self.at(X-172,y+646,z),.94,90*self.sy,False)
        soft(s,*self.at(cx,y+365,z+205),.61,575)
        s.sound(self.at(cx,y+231,z+166),CLOCK,.145,.814)
        self.window=(x,X,y,z)
        self.mark('Room'+str(10+self.kind),cx,y-149,z,S,-550)

    def crossing(self):
        # A continuous ribbon. Follow the clock under the gap, turn twice,
        # and emerge above that same clock. A miss puts you back on the ribbon.
        D=self.D;z=354;H=z+338;h=self.H
        g=self.r.choice([302,322,336])
        self.trace=[(0,0),(0,1890),(-1260,1890),(-1260,630),(D,630),(D,0)]
        self.gap=g
        self.floor(-210,0,210,1680)
        self.floor(-1470,1680,210,2100)
        for x in [-210,210]:
            a,b=sorted((x,x+(16 if x>0 else -16)))
            self.partition(a,0,b,420,h)
            self.partition(a,840,b,1680,h)
        self.lid(-210,0,210,420,h)
        self.lid(-210,840,210,1680,h)
        self.lid(-1470,1680,210,2100,H)
        self.partition(-1470,2100,210,2116,H)
        self.partition(210,1680,226,2100,H)
        self.partition(-1470,1664,-210,1680,H,h)
        self.partition(-1050,1664,-210,1680,h)
        self.box(-210,1664,h,210,1680,H)
        self.s.clock(*self.at(0,2100,179),self.side(N),'Clock2',32)
        self.light(0,204,h,.44)
        self.light(0,1240,h,.76)
        self.light(-350,1890,H,1.49,True)
        self.light(-1170,1890,H,1.39)
        self.s.light(*self.at(0,1823,279),.56,WARM,(24,25),566)
        # A pair of broad file dividers feed the climb onto the return.
        self.shelf(-879,1680,-819,2100,97)
        self.partition(-1486,420,-1470,2100,H)
        self.partition(-1050,840,-1034,1680,H)
        self.lid(-1470,840,-1050,1680,H)
        for j in range(3):
            self.shelf(-1470,1400-j*280,-1050,1680-j*280,(j+1)*118)
        self.light(-1260,1250,H,1.14)
        # At the overlap both sides are open below the bridge. The upper
        # sill and far wall run continuously along the approach and landing.
        self.lid(-1470,420,D+210,840,H)
        self.partition(-1470,404,-210,420,H)
        self.partition(210,404,D-210,420,H)
        self.box(D-210,404,max(h,355),D+210,420,H)
        self.partition(-1050,840,-210,856,H)
        self.partition(210,840,D+210,856,H)
        for y in (404,840):self.box(-210,y,h-8,210,y+16,H)
        for x,X in [(-g,-210),(210,g)]:
            self.floor(x,420,X,840)
        self.shelf(-1470,420,-g,840,z)
        self.shelf(g,420,D-542,840,z)
        # The narrow strip on one side can be balanced along. The other
        # leaves a clean 6–6.7 m wall run with a wide takeoff.
        self.shelf(-g,420,g,502,z,z-27)
        self.shelf(D-542,420,D-210,840,236)
        self.shelf(D-210,420,D+210,840,118)
        self.partition(D+210,0,D+226,840,H)
        self.partition(D-226,0,D-210,420,max(h,355))
        # The head of the return is one step down from the raised carpet.
        self.floor(D-210,0,D+210,420)
        self.lid(D-210,0,D+210,420,max(h,355))
        if h<355:self.box(D-210,0,h,D+210,16,355)
        for x in range(-1220,D+124,420):
            self.light(x,630,H,.77 if abs(x)>220 else 1.14,True)
        self.light(D,197,h,.62)
        self.s.sound(self.at(-44,636,278),DUCT2,.22,.845)
        self.mark('Beneath',0,-139,0,S,1664)
        self.mark('Span',-1260,666,z,E,-2450)
        self.mark('FallBack',0,660,z,S,-654)
        self.mark('Lifted',-1260,1880,0,N,1863)

    def stair(self):
        # The middle of the impossible flight gives access to the window
        # ledge, then two landings and the far corridor.
        D=self.D
        n=self.r.choice([28,30,32])
        h=16*n;Z=176;H=Z+316
        end=320+32*n
        width=self.r.choice([185,222,252])
        self.trace=[(0,0),(0,670),(519,959),(D,959),(D,0)]
        self.floor(-210,0,D+210,end)
        self.lid(-210,0,210,end,h)
        self.lid(210,0,D+210,end,H)
        self.partition(-226,0,-210,end,h)
        self.partition(D+210,0,D+226,end,H)
        self.partition(210,-16,D-210,0,H)
        self.join(0,h);self.join(D,H)
        if h!=H:self.box(209,0,min(h,H),219,end,max(h,H))
        self.partition(-210,end,210,end+24,max(h,H))
        self.partition(210,end,D+210,end+24,Z)
        self.office(210,D+210,end,Z)
        # Carpet on each tread and a slim oak nosing all the way to the tile.
        left=-113;right=left+width
        for j in range(n):
            a=320+j*32;z=(j+1)*16
            self.shelf(left,a,right,a+32,z)
            self.box(left,a,z-.4,right,a+4,z+.65,'Oak',False)
        self.box(-210,320,0,left, end,h)
        # The return side of the flight is visible from the far gallery.
        self.partition(210,0,246,451,H)
        self.shelf(right+205,607,D-566,end,Z)
        self.shelf(D-309,end-445,D+210,end,Z)
        self.shelf(D-132,end-765,D+210,end-445,91)
        self.partition(D-486,0,D-450,437,H)
        self.shelf(D-450,214,D+210,261,94)
        self.s.light(*self.at(0,354,308),.58,WARM,(24,32),560)
        self.light(0,200,h,1.2)
        self.light(0,655,h,.84)
        for x in range(421,D+124,420):
            self.light(x,273,H,.64,True)
            self.light(x,end-279,H,.91,True)
        self.s.sound(self.at(0,808,h-60),HUM,.18,.745)
        self.mark('Steps',0,-177,0,S,963)
        self.mark('Takeoff',0,642,176,E,-1022)
        self.mark('Side',D-237,end-346,Z,W,176)
        self.mark('Ledge',right+340,end-280,Z,E,-2065)

    def throat(self):
        D=self.D;h=self.H
        T=self.r.choice([1260,1470,1680])
        low=133;r=self.r.choice([78,83,88])
        a=T+208;b=a+420
        self.trace=[(0,0),(0,a+210),(D,a+210),(D,0)]
        self.floor(-210,0,210,a)
        # Inward-facing collision follows the actual planes. No invisible
        # steps along the taper, and a flat pad to stand on beyond it.
        def plane(mat,o,u,v):
            sx,sy=self.sx,self.sy
            def vec(t):return (sx*t[0],sy*t[1],t[2])
            if sx*sy<0:u,v=v,u
            self.s.quad(mat,self.at(*o),vec(u),vec(v),solid=True,step=12)
        for sign in (-1,1):
            x=210*sign;shift=(r-210)*sign
            u=(shift,T,0);v=(0,0,h)
            plane(self.wall,(x,0,0),*( (u,v) if sign<0 else (v,u) ))
            base=(shift*self.sx,T*self.sy,0);up=(0,0,12)
            self.s.quad('Skirt',self.at(x-sign,0,.1),*((base,up) if sign*self.sx*self.sy<0 else (up,base)))
        plane('Tile',(-210,0,h),(0,T,low-h),(420,0,0))
        for i in range(8):
            y=T*i/8;Y=y+T/8
            edge=210+(r-210)*i/8
            for left,right in [(-233,-edge),(edge,233)]:
                self.s.box(self.bb(left,y,0,right,Y,h),'Paper',(),False)
            self.s.box(self.bb(-210,y,h+(low-h)*i/8,210,Y,h+12),'Tile',(),False)
        for f in (.16,.48,.793):
            y=T*f;z=h+(low-h)*f-1.9
            o=self.at(29,y-56,z+(h-low)*56/T)
            u=(0,112*self.sy,112*(low-h)/T);v=(-58*self.sx,0,0)
            # A recessed strip follows the sloping ceiling, facing down.
            self.s.emit('Fluor',o,*( (v,u) if self.sx*self.sy>0 else (u,v) ))
            self.s.light(*self.at(0,y,z-11),.52 if f<.7 else .26,WARM,(22,38),669)
        self.lid(-r,T,r,a,low)
        for x,X in [(-210,-r),(r,210)]:self.partition(x,T,X,a,316)
        self.box(-r,a-17,low,r,a,316)
        self.partition(210,a-17,D-210,a,316)
        self.partition(-226,a,-210,b,316)
        self.partition(D+210,0,D+226,b,316)
        self.partition(D-226,0,D-210,a,316)
        self.lid(-210,a,D+210,b,316)
        self.join(D,316)
        self.office(-210,D+210,b,0)
        self.lid(D-210,0,D+210,a,316)
        self.floor(D-210,0,D+210,a)
        # The missing strip has a real lower landing and two climbable lips.
        m=D//2;g=self.r.choice([134,146,158])
        self.floor(-210,a,m-g,b)
        self.floor(m+g,a,D+210,b)
        self.floor(m-g,a,m+g,b,-148)
        self.box(m-g-15,a,-148,m-g,b,0)
        self.box(m+g,a,-148,m+g+15,b,0)
        self.box(m-g,a-14,-148,m+g,a,0)
        self.box(m-g,b,-148,m+g,b+14,0)
        self.shelf(D-210,a-636,D+210,a-588,99)
        self.box(D-210,413,139,D+210,587,316)
        for x in range(0,D+87,420):
            self.light(x,a+210,316,.64,True)
        for y in range(184,a,420):self.light(D,y,316,.69)
        self.s.sound(self.at(0,T-149,96),DUCT,.23,.856)
        self.mark('Narrow',0,-183,0,S,-573)
        self.mark('ExitPinch',0,a+222,0,N,-2512)
        self.mark('Missing',18,a+194,0,E,-1669)
        self.mark('Recover',m,a+213,-148,E,1243)

def sill(w):
    """A low return in a real ceiling opening, never above a wall run.
    Leave standing clearance below it. The opposite end remains a clear drop.
    """
    s=w.s;l=w.z.loft
    w.sill=None
    candidates=[]
    for i,(slot,(_,drop,bb)) in enumerate(zip(l.windows,w.views)):
        if l.rail and slot==l.rail[0]:continue
        if len(slot)<2:continue
        for cells in (slot,slot[::-1]):
            end=cells[-1];approach=cells[-2]
            if end==drop or end in w.z.inrun:continue
            d=(end[0]-approach[0],end[1]-approach[1])
            # Prefer a straight mantle onto the carpet beyond the opening.
            straight=step(end,d) in l.deck
            if not straight and not any(p in l.deck for p in around(end)):continue
            score=4*straight+2*(end in w.z.path)+len(slot)
            candidates.append((score,i,end,approach,d,bb))
    if not candidates:return
    _,i,p,approach,(dx,dy),(x,y,X,Y)=max(candidates)
    depth=212
    if dx>0:x=X-depth
    if dx<0:X=x+depth
    if dy>0:y=Y-depth
    if dy<0:Y=y+depth
    z=215
    s.box((x,y,z-14,X,Y,z),[w.wallmat]*4+['Carpet','Tile'])
    # Back the upper lip with a continuous vertical face to plant on.
    # The high wings also get a second, offset step on half the landing.
    def section(u,U,v,V):
        def pt(a,b):
            return (x+a if dx>0 else X-a if dx<0 else x+b,
                    y+a if dy>0 else Y-a if dy<0 else y+b)
        a,b=pt(u,v);c,d=pt(U,V)
        return min(a,c),min(b,d),max(a,c),max(b,d)
    a,b,A,B=section(depth-10,depth,0,358)
    s.box((a,b,z,A,B,w.upper-34),w.wallmat)
    if w.upper-z>156:
        a,b,A,B=section(18,depth-10,0,135)
        s.box((a,b,z,A,B,z+77),[w.wallmat]*4+['Carpet','Tile'])
    w.sill=(x,y,X,Y,z,i)
    angle=math.degrees(math.atan2(dy,dx))
    name='Mantle'+str(w.idx)
    s.mark(name,*w.cell(approach),0,angle)
    s.tilt[name]=2341
    s.mark(name+'Up',(x+X)/2,(y+Y)/2,z,angle)
    s.mark(name+'Down',*w.cell(p),w.upper,angle+180)
    s.tilt[name+'Down']=-4151
