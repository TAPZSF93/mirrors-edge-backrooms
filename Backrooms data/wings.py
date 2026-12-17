"""Construct the three wings from a generated office plan."""
from layout import *
from interior import *
import json

class Wing:
    def __init__(self,z,s,x,y):
        self.z=z; self.s=s;self.x=x;self.y=y
        self.X=x+z.w*L;self.Y=y+z.h*L
        self.a=y+L*z.start[1]+L//2;self.b=y+L*z.finish[1]+L//2
        self.idx=z.index
        self.R=random.Random(z.seed*8273+z.index*5483+857)
        self.t=(21,23,19)[self.idx]
        ambient=random.Random(z.seed*101+z.index*823+609)
        self.h=ambient.choice([(278,287,297),(334,359,391),(282,308,317),(301,331,365)][z.profile])
        # There is no height change at a crossing. Keep headroom along the
        # whole route, including the straight approach on either side.
        if z.runs:
            from hallways import WALL
            self.h=max(self.h,336 if z.runs[z.corridor].name in WALL else 311)
        self.wallmat=ambient.choice([('Gold','Paper'),('Paper','Oat'),('Paper','Gold','Gold'),('Oat','Paper')][z.profile])
        self.solids=[];self.pillars=[]
        self.closed=[];self.voids=[];self.scenes=[];self.barges=[];self.keepout=[]
        self.dressed=set();self.visits=[]
        self.zone=('','ballast','')[self.idx]
        self.clear=z.loft.clear if hasattr(z,'loft') else set()
    def cell(self,p):
        return self.x+(p[0]+.5)*L,self.y+(p[1]+.5)*L
    def edge(self,e):
        a,b=edgepoint(e)
        return self.x+a,self.y+b
    def ground(self,p,q=0):return (*self.cell(p),q)
    def gapbox(self,e,t=None):
        z=self.z;T=self.t if t is None else t
        a,i,j=e
        x,y=self.edge(e)
        if e not in z.gaps:return None
        g=z.gaps[e];p=g.offset;w=g.width//2
        if a=='x':
            return (x-T,y+p-w,x+T,y+p+w)
        return (x+p-w,y-T,x+p+w,y+T)
    def gate(self,e):
        return self.edge(e)[1]
    def wallside(self,e,p):
        # outward normal into cell p
        v,i,j=e
        return (E if p[0]>=i else W) if v=='x' else (S if p[1]>=j else N)
    def edgeframe(self,e,at=0,side=None):
        q,i,j=e
        s=self.s
        t=self.t if q=='x' and i not in (0,self.z.w) or q=='y' and j not in (0,self.z.h) else 0
        x,y=self.edge(e)
        n=NORMAL[side];r=RIGHT[side]
        return x+n[0]*t+r[0]*at,y+n[1]*t+r[1]*at
    def segments(self):
        z=self.z;r=self.R
        # Merge every collinear run before adding trim, so uneven gaps feel built-in.
        for a,total,runs in [('x',z.w,z.h),('y',z.h,z.w)]:
            for i in range(total+1):
                segs=[]
                outer=i in (0,total)
                for k in range(runs):
                    e=(a,i,k) if a=='x' else (a,k,i)
                    parts=[(0,L)]
                    if e in z.gaps:
                        g=z.gaps[e]
                        parts=[(0,g.left),(g.right,L)]
                    elif e in getattr(self,'side_edges',()):
                        from sideways import F
                        parts=[(0,L//2-F),(L//2+F,L)]
                    for p,q in parts:
                        if q<=p:continue
                        b=k*L+p;c=k*L+q
                        if segs and b==segs[-1][1]:segs[-1][1]=c
                        else:segs.append([b,c])
                for u,v in segs:
                    t=self.t
                    if outer:
                        lo,hi=(-34,0) if i==0 else (0,34)
                    else:
                        lo,hi=-t,t
                        # Uprights finish at horizontal rails at T junctions.
                        if a=='x':
                            def cap(yy):
                                if yy<=0 or yy>=runs*L or yy%L:return 0
                                j=yy//L
                                def end(xx):
                                    e=z.gaps.get(('y',xx,j))
                                    return not e or e.width<L
                                return t if end(i-1) or end(i) else 0
                            u+=cap(u);v-=cap(v)
                        else:
                            if u%L==0 and u>0:u-=t
                            if v%L==0 and v<runs*L:v+=t
                    if v<=u:continue
                    ends=HD
                    if a=='x':
                        A=self.x+i*L;bb=A+lo,self.y+u,A+hi,self.y+v
                        if outer:ends=(E,S,N) if i==0 else (W,N,S)
                    else:
                        A=self.y+i*L;bb=self.x+u,A+lo,self.x+v,A+hi
                        # The annex doorways expose the ends of the perimeter wall.
                        if outer:
                            ends=(S,E,W) if i==0 and getattr(z,'bays',()) else ((S,) if i==0 else (N,))
                            if i==z.h and getattr(self,'side_edges',()):ends=(N,E,W)
                    mat=self.wallmat
                    if not outer and self.idx and r.random()<.33:mat='Paper'
                    self.s.wall(*bb,h=self.h,mat=mat,ends=ends)
    def doors(self):
        s=self.s;z=self.z;r=self.R
        for e,g in z.gaps.items():
            if g.kind=='open':continue
            t=self.t
            if g.kind=='annex':
                x,y=self.edge(e)
                s.beam(x-93,y-34,x+93,y,220,self.h,self.wallmat)
                for k in (-1,1):
                    s.block(x+97*k,y,112,S,9,224,4.8,'Iron' if self.idx else 'Bone')
                s.block(x,y,222,S,204,8,4.8,'Iron' if self.idx else 'Bone')
                s.plaque(x-132,y,154,S,18,24,'Inspect','Iron',1.85,.9)
                continue
            if g.kind=='portal':
                x,y=self.edge(e)
                ext=e==z.exit
                q=x if ext else x-34
                s.beam(q,y-111,q+34,y+111,231,self.h,self.wallmat)
                side=W if ext else E
                # Close the little return between each opening and the wider
                # space beyond it. Only the exposed strip needs a rear face.
                reach,high=(((120,263),(117,231),(177,249))[self.idx] if ext
                            else ((120,263) if self.idx==1 else (117,231)))
                for k in (-1,1):
                    s.place(q+34 if ext else q,y+k*(111+reach)/2,high/2,side^1,
                            reach-111,high,self.wallmat,off=.06)
                for k in (-1,1):
                    s.block(x,y+115*k,117,side,10,234,4,'Oak' if self.idx<2 else 'Nickel')
                s.block(x,y,234,side,240,10,4.2,'Oak' if self.idx<2 else 'Nickel')
                if ext:
                    if self.idx==0:
                        s.plaque(x,y,258,W,50,17,'Unit','Iron',3.4,1.0,gain=1.28)
                        s.light(x-55,y,271,.263,WHITE,(-14,14),301,1.)
                    elif self.idx==1:
                        s.plaque(x,y,253,W,44,22,'Lift','Nickel',2.5,1.45,gain=1.27)
                        s.light(x-24,y,266,.154,COLD,(-7,28),243,1.)
                    else:s.screen(x,y,262,W)
                    s.plaque(x,y-150,126,W,15,17,'Alarm','Oxblood',6,1)
                    s.block(x,y-150,148,W,7,4,2.8,'Iron')
                    s.place(x,y-150,148,W,4.5,2.4,'Ember',3.3)
                continue
            x,y,X,Y=self.gapbox(e)
            if g.kind=='barge':
                from variations import doorway
                doorway(self,e)
                continue
            if g.kind in ('frame','arch'):
                low=r.choice([222,229,237,244,256,265])
                s.beam(x,y,X,Y,low,self.h,self.wallmat)
                if g.kind=='frame':
                    for side in ((E,W) if e[0]=='x' else (S,N)):
                        cx,cy=(x+X)*.5,(y+Y)*.5
                        center=add((cx,cy,0),mul(NORMAL[side],t))
                        for v in (-1,1):
                            p=add(center,mul(RIGHT[side],v*(g.width*.5+3)))
                            s.block(*p[:2],low*.5,side,7,low,2.5,'Bone')
                        s.block(*center[:2],low+3,side,g.width+13,6,2.5,'Bone')
            elif g.kind=='vault':
                h=r.choice([87,96,101])
                s.partition(x,y,X,Y,h=h,mat=self.wallmat,cap='Oak' if self.idx!=2 else 'Nickel')
                self.visits.append((e,g.kind,h))
            else:
                # Secondary short passages are wide and low enough for sliding.
                low=r.choice([133,137,142])
                s.beam(x,y,X,Y,low,self.h,'Linen' if self.idx==2 else self.wallmat)
                for side in ((E,W) if e[0]=='x' else (S,N)):
                    cx,cy=(x+X)*.5,(y+Y)*.5
                    center=add((cx,cy,0),mul(NORMAL[side],t))
                    s.block(*center[:2],low+6,side,g.width,9,1.8,'Iron')
                    s.place(*center[:2],low+44,side,g.width*.76,44,'Louvre',off=1.13)
                self.visits.append((e,g.kind,low))
        # Keep the old narrow passages clear so seeds retain their prop layout.
        self.dressed.update(e for e,_,_ in z.passages if z.gaps[e].width<=314)
    def reception(self):
        z=self.z;s=self.s;ix=self.idx
        A=self.a;X=self.x
        if self.z.index==0 and s.lobby:
            from threshold import lobby
            lobby(self)
        elif not ix:
            # Reception sits beyond the new entrance.
            s.player=view(X+318,A,0,3)
            s.wall(X+784,A-767,X+865,A-149,h=self.h)
            s.column(X+865,A+275,103,156,h=self.h)
            s.outlet(X+813.5,A+236,W)
            s.column(X+882,A+801,94,151,h=self.h)
            s.column(X+1550,A+63,125,139,h=self.h)
            s.outlet(X+1487.5,A+28,W)
            s.wall(X+1480,A-455,X+1880,A-382,h=self.h)
            s.wall(X+1470,A+495,X+1524,A+816,h=self.h)
            s.wall(X+64,A-561,X+491,A-506,h=self.h)
            s.partition(X+85,A+617,X+604,A+675,h=94)
            s.sound((X+19,A,244),CLOCK,.256,.973,'timing')
            s.alcove(X,A-164,E)
            s.plaque(X,A+146,114,E,8.5,13,'Switch',d=.82,r=.2)
            s.outlet(X,A+326,E)
            s.plaque(X+865,A-378,215,E,54,54,'Vent','Iron',d=1.45,r=.6)
            s.vent(X+330,A-900,self.h)
            s.vent(X+1710,A+480,self.h,mat='Grate')
            s.vent(X+2010,A-540,self.h)
            # These panels are just off the central axis to put the far edge in silhouette.
            for j,(x,y) in enumerate([(240,-240),(240,840),(600,240),(540,-780),
                    (1020,-300),(1020,780),(1440,240),(1860,-120),(1860,840),
                    (1920,-780),(1080,-780),(1800,300),(1260,120)]):
                power=.733
                mat='Fluor';tint=WARM
                if j in (9,11):power=.247;mat='Fatigue';tint=GREEN
                if j in (10,12):power=0
                s.lamp(X+x,A+y,self.h,True,power,tint,mat)
            s.sound((X+592,A+245,274),HUM,.31,.944)
            s.sound((X+1581,A+751,266),HUM,.317,1.021)
            s.sound((X+198,A-788,259),DUCT,.196,.807)
            s.sound((X+1520,A-767,272),DRONE,.215,.9)
            s.mark('Start',*s.player[0],3,key='F1')
            s.mark('Intake',X+542,A+8,0,179,'H')
            s.mark('Office',X+1348,A-128,0,197,'J')
        if ix==1:
            # Familiar measurements, different room. A door has moved onto the side wall.
            s.column(X+865,A+275,103,156,h=self.h)
            s.outlet(X+813.5,A+236,W)
            s.column(X+822,A-264,81,222,h=self.h)
            s.column(X+1240,A+68,107,115,h=self.h)
            s.clock(X,A-278,211,E,mode='Clock2',r=25)
            s.door(X,A+356,E,mat='Oak')
            s.alcove(X,A+485,E)
            s.vent(X+1110,A-480,self.h,'Grate')
            for j,(x,y) in enumerate([(240,180),(240,-300),(600,240),(1080,-300),(1440,300),(1440,-300)]):
                s.lamp(X+x,A+y,self.h,True,0 if j in [1,4] else (.25 if j==2 else .62),GREEN if j==2 else WARM,'Fatigue' if j==2 else 'Fluor')
            s.sound((X+640,A+221,273),HUM,.35,.883)
            s.sound((X+1417,A-384,254),PIPES,.36,.841,'water')
            s.mark('Familiar',X+122,A+16,0,4,'F8')
        if ix==2:
            for i,j in product((1,2),(-1,1)):
                s.column(X+L*i,A+j*210,108,104,h=self.h,mat='Oat',foot='Iron')
            for i,j in product((0,1,2),(-1,0,1)):
                s.lamp(X+i*L+210,A+j*L+30,self.h,False,.78 if j!=1 else .46,WHITE if i else COLD,'Fluor' if i else 'Neon')
            s.sound((X+670,A,313),HUM,.291,1.058)
            s.mark('White',X+108,A,0,0,'F11')
    def piers(self):
        z=self.z;s=self.s;r=self.R;ix=self.idx
        # Populate the corners outside all reserved circulation lanes.
        for i in range(1,z.w):
            for j in range(1,z.h):
                cells=[(i-1,j-1),(i-1,j),(i,j),(i,j-1)]
                rooms={z.which[c] for c in cells}
                if 0 in rooms or any(c in z.inrun or c in self.clear or c in z.wide for c in cells):continue
                arms=(('x',i,j-1),('x',i,j),('y',i-1,j),('y',i,j))
                have=tuple(1 if e not in z.gaps or z.gaps[e].width<L else 0 for e in arms)
                n=sum(have)
                xx,yy=self.x+i*L,self.y+j*L
                if not n:
                    chance=(.24,.38,.59,.83)[z.profile]
                    if r.random()>chance:continue
                    mat=r.choice((self.wallmat,self.wallmat,'Paper'))
                    w,d=r.choice([(56,56),(80,80),(97,78),(112,112),(148,70),(65,181),(166,168),(93,124)])
                    a,b=r.choice([-26,0,0,0,26]),r.choice([-26,0,0,0,26])
                    xx+=a;yy+=b
                    if r.random()<.18:
                        if r.random()<.5:w,d=222,66
                        else:w,d=60,235
                        s.partition(xx-w*.5,yy-d*.5,xx+w*.5,yy+d*.5,h=r.choice([82,90,110]),mat=mat,cap='Oak')
                    else:
                        s.column(xx,yy,w,d,h=self.h,mat=mat)
                        if r.random()<.24:s.outlet(xx-w*.5,yy,W)
                    self.pillars.append((xx,yy,w,d))
                elif n>0:
                    if any(e in z.gaps and z.gaps[e].kind!='barge' and z.gaps[e].width<L for e in arms):continue
                    if r.random()>.19:continue
                    w,d=r.choice([(72,72),(88,88),(115,78),(74,144)])
                    s.column(xx,yy,w,d,h=self.h,mat=self.wallmat)
                    self.pillars.append((xx,yy,w,d))
        # Ceiling ribs break the grid without sealing off the room.
        for room in z.rooms[1:]:
            if room.size<4 or r.random()>.37 or not z.inrun.keys().isdisjoint(room.cells()):continue
            if not self.clear.isdisjoint(room.cells()):continue
            x,y=room.x*L+self.x,room.y*L+self.y
            w,h=room.w*L,room.h*L
            if w>=h:
                xx=x+L*(room.w//2)
                s.beam(xx-36,y+24,xx+36,y+h-24,self.h-r.randint(24,50),self.h,'Linen')
            else:
                yy=y+L*(room.h//2)
                s.beam(x+24,yy-36,x+w-24,yy+36,self.h-r.randint(21,46),self.h,'Linen')
    def fittings(self):
        s=self.s;z=self.z;r=self.R;ix=self.idx
        candidates=[]
        for e in sorted(z.borders.union(self.barges)):
            if any(z.which.get(c)==0 for c in adj(e)):continue
            for c in adj(e):
                if c not in z.which or c in z.inrun or c in self.clear or c in (z.start,z.finish):continue
                candidates.append((e,c))
        r.shuffle(candidates)
        used=set()
        def nextplace():
            while candidates:
                e,c=candidates.pop()
                if e not in self.dressed and c not in used:
                    used.add(c);self.dressed.add(e)
                    side=self.wallside(e,c)
                    return (*self.edgeframe(e,0,side),side,c)
            return None
        keys=['door','directory','clock','vent','small','alarm','switch','plate','vent','door','board','duct','vent','door','clock','vent','door','directory','alarm']
        if ix==1:keys+=['duct','duct','board','small','vent','vent','meter','meter','door','door']
        r.shuffle(keys)
        for item in keys:
            info=nextplace()
            if info is None:break
            x,y,d,c=info
            def point(q):return add((x,y,0),mul(RIGHT[d],q))[:2]
            if item=='door':
                s.door(x,y,d,mat='Oak' if ix!=2 else 'Linen')
                if r.random()<.56:s.plaque(*point(-85),113,d,8.6,13.2,'Switch','Bone',1,.22)
                if r.random()<.19:s.plaque(*point(117),156,d,68,51,'Directory','Nickel',2,2)
            elif item=='vent':s.plaque(x,y,self.h-64,d,56,52,'Vent','Iron',1.6,.8)
            elif item=='duct':
                s.plaque(x,y,78,d,141,76,'Louvre','Nickel',3,2)
                s.sound((*point(0),78),DUCT,.211,.756+r.random()*.24,'utility')
            elif item=='small':
                s.plaque(x,y,184,d,22,30,'Inspect','Oak',1.8,1.8)
            elif item=='directory':s.alcove(x,y,d)
            elif item=='alarm':s.plaque(x,y,135,d,14,17,'Alarm','Oxblood',6.75,.52)
            elif item=='clock':s.clock(x,y,222,d,'Clock2' if ix==1 else 'Clock')
            elif item=='plate':s.plaque(x,y,176,d,48,48,'Plate','Oak',2,1)
            elif item=='switch':s.plaque(x,y,114,d,8.6,13.1,'Switch','Bone',1,.31)
            elif item in ('board','meter'):
                s.block(x,y,155,d,64,92,7,'Iron')
                s.block(x,y,155,d,60,88,1.5,'Nickel',7.1)
                s.place(x,y,185,d,41,14,'Louvre',9)
                s.place(*point(-20),142,d,3.6,11,'Black',9)
                s.place(*point(4),151,d,18,23,'Inspect',9)
                s.sound((x,y,136),ELECTRIC,.22,.78,'utility')
        for i in range(18):
            info=nextplace()
            if info is None:break
            x,y,d,c=info
            s.outlet(x,y,d)
    def lighting(self):
        s=self.s;z=self.z;r=self.R;ix=self.idx
        warmth=(GREEN,WHITE,WARM,WARM)[z.profile]
        self.dead=[];self.hums=[]
        # A failed ballast affects neighboring panels, not a uniform coin toss at every bulb.
        from hallways import lit
        exposed=self.clear-{z.loft.flight[0]} if self.clear else set()
        coord=[p for p in z.which if z.which[p]!=0 and p!=z.finish and p not in exposed and
               (p not in z.inrun or lit(z.runs[z.inrun[p]]))]
        cools=r.sample(sorted(coord),3)
        shadows=r.sample(sorted(coord),(6,2,4,3)[z.profile])
        def distance(locs,c):
            return min(math.hypot(a-c[0],b-c[1]) for a,b in locs)
        sounds=defaultdict(list)
        turnByRoom=[(r.random()<.59) for room in z.rooms]
        for c in sorted(coord+[z.finish]):
            i,j=c
            x,y=self.cell(c)
            close=distance(shadows,c);cold=distance(cools,c)
            rot=turnByRoom[z.which[c]]
            a=x+(r.choice([-30,30]) if rot else 0)
            b=y+(r.choice([-30,30]) if not rot else 0)
            if r.random()<.42:
                a+=r.choice([-60,60]);b+=r.choice([-60,0,60])
            mat='Fluor';rgb=warmth
            power=(.478,.895,.623,.711)[z.profile]*r.uniform(.77,1.17)
            if cold<1.48:
                rgb=(GREEN,COLD,COLD)[ix]
                mat='Fatigue' if ix==0 else 'Neon'
            if ix==1 and cold>1.45:rgb=WARM
            if ix==2 and cold>1.45 and close>1:rgb=r.choice([WARM,WHITE,WHITE])
            if close<.4 or r.random()<(.119,.065,.143,.087)[z.profile]:
                power=0;self.dead.append(c)
            elif close<=1.47 or r.random()<.075:
                power*=.255 if close<1.5 else .49
                mat='Fatigue'
            if c==z.finish:
                power=.56;mat='Fluor';rgb=WHITE
            if c in z.inrun and z.runs[z.inrun[c]].cut:
                # The same fluorescent grid continues across the missing
                # floor. Keep a little light at both edges in a dead cluster.
                v=z.runs[z.inrun[c]]
                offset=c[v.axis]-(v.rect.x,v.rect.y)[v.axis]
                center=((offset if v.sign>0 else v.length-1-offset)+.5)*L
                if min(abs(center-lip) for lip in (v.cut.near,v.cut.end))<285:
                    power=max(.39,power)
                    if c in self.dead:self.dead.remove(c)
            if c in z.wide:
                # A common row of fixtures crosses the old partition lines.
                # The occasional dark band belongs to the whole row.
                n=z.wide[c]
                direction,series,base,shade=z.tone[n]
                rot=not direction
                a=x+30*direction;b=y+30*(1-direction)
                q=z.fields[n];offset=(j-q.y if direction else i-q.x)
                dead=(offset+series)%8==6
                if c in self.dead:self.dead.remove(c)
                if dead:self.dead.append(c)
                power=0 if dead else base*(.38 if (offset+series)%8==5 else 1)
                mat='Fatigue' if power<.41 else 'Fluor'
                rgb=(WARM,WHITE,(1.,.949,.794))[shade]
            if power>0 or c in z.wide or r.random()<.56:
                s.lamp(a,b,self.h,rot,power,rgb,mat,off=1.0 if ix==1 and (c==z.finish or (i+3*j)%17==2) else None)
            if power>.25:sounds[(i//3,j//3)].append((a,b))
            if r.random()<.134 and power>0:
                av=a+(90 if rot else 120)*(-1 if a>x else 1)
                bv=b+(120 if rot else 90)*(-1 if b>y else 1)
                s.vent(av,bv,self.h,r.choice(['Vent','Vent','Grate']))
        for k,positions in sounds.items():
            if not positions or (len(positions)<3 and r.random()<.52):continue
            a,b=r.choice(positions)
            if any(math.hypot(a-p,b-q)<780 for p,q in self.hums):continue
            self.hums.append((a,b))
            cue=HUM if r.random()<.78 else DRONE
            s.sound((a,b,self.h-23),cue,r.uniform(.229,.358),r.uniform(.86,1.039))
        for j,c in enumerate(shadows[:3]):
            x,y=self.cell(c)
            cue=[CREAK,PIPES,DUCT2][j]
            s.sound((x-139,y-75,self.h-81),cue,(.23,.345,.174)[j],r.uniform(.739,.974),'distant')
    def marks(self):
        z=self.z;s=self.s;ix=self.idx
        for action,suffix,key in [('vault','Jump',['P','M','Comma'][ix]),('duck','Slide',['L','N','Period'][ix])]:
            for e,t,h in self.visits:
                if t!=action:continue
                a,b=adj(e)
                pos=self.cell(a);aim=0 if e[0]=='x' else 90
                s.mark(z.name+suffix,*pos,0,aim,key)
                break
        s.mark(z.name+'End',self.X-307,self.b,0,0,['F2','F10','V'][ix])
        if self.dead:
            c=self.dead[len(self.dead)//2]
            s.mark(z.name+'Dark',*self.cell(c),0,45,['B','C','X'][ix])
        if z.route:
            # A room boundary can span a whole bay. Keep the light event
            # playable even if a generated route contains only wide openings.
            k=len(z.route)//2
            self.trip=z.passages[len(z.passages)//2] if z.passages else (z.route[k],z.path[k],z.path[k+1])
            edge,a,b=self.trip
            p=self.cell(a);t=self.edge(edge)
            self.tripx,self.tripy=t
            aim=math.degrees(math.atan2(t[1]-p[1],t[0]-p[0]))
            s.mark(z.name+'Waypoint',*p,0,aim,['Q','R','T'][ix])
            if ix==1:s.mark('Fuse',*t,0,aim,'G')
    def draw(self):
        z=self.z;s=self.s
        # Rehearse the wall pass to keep pre-existing seeded furniture and
        # ceiling lights in their original positions, even after wall cuts.
        from variations import shortcuts
        from sideways import lower
        lower(self)
        survey=Wing(z,Plan(z.seed),self.x,self.y)
        survey.side_edges=self.side_edges
        survey.dressed.update(self.side_edges)
        survey.s.lobby=s.lobby
        survey.segments()
        saved=survey.R.getstate()
        survey.doors();survey.reception();survey.piers();survey.fittings()
        shortcuts(self,survey)
        del survey
        s.group=self.zone
        start=len(s.solid)
        from relief import panels
        for area in panels(self,z.loft.ceilings(self) if self.clear else ()):s.lid(*area,self.h)
        self.segments()
        self.R.setstate(saved)
        self.doors()
        self.reception()
        self.piers()
        self.fittings()
        assert not self.dressed.intersection(self.barges)
        self.lighting()
        self.marks()
        self.solids=s.solid[start:]
        s.group=''
        return self
