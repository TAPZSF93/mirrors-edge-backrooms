"""A few alternate paths, sparse out-of-place furnishings and real floor cuts.

These use private random streams so upgrading a seed preserves the maze, its
old open paths and hidden rooms, ceiling panels and furnishings.
"""
from layout import L, Gap, adj
from fixtures import *
from dataclasses import dataclass
from itertools import product

def overlaps(rect,bb,margin=0):
    x,y,X,Y=rect
    return bb[2]<193 and bb[5]>3 and x<bb[3]+margin and y<bb[4]+margin and X>bb[0]-margin and Y>bb[1]-margin

def centered(x,y,a,b,along_x):
    if not along_x:a,b=b,a
    return x-a,y-b,x+a,y+b

def shortcuts(w,survey):
    z=w.z
    r=random.Random(z.seed*47387+w.idx*341+432)
    # The 310 cm falling door, plus 25 cm, must clear BOTH approaches.
    candidates=[];short=[]
    for e in z.interior:
        if e not in z.borders or e in survey.dressed:continue
        a,b=adj(e)
        if a in z.inrun or b in z.inrun or a in w.clear or b in w.clear:continue
        lobby=not z.which[a] or not z.which[b]
        if lobby and w.idx:continue
        x,y=w.edge(e)
        rect=centered(x,y,335,105,e[0]=='x')
        def inway(bb):
            if not overlaps(rect,bb):return False
            return not (bb[0]<=x<=bb[3] and bb[1]<=y<=bb[4])
        if any(inway(bb) for bb in survey.s.solid):continue
        dist=len(z.find(z.gaps,a,b))
        if not lobby and dist<7:
            # A broad suite can join most rooms in six steps or fewer.
            # Keep the best shorter way through a solid wall in reserve.
            short.append((dist+.25*int(a in z.path or b in z.path),e,False))
            continue
        # Give Reception one obvious demonstration. Distant doors connect
        # rooms that are neighbors on paper but a long walk apart.
        score=r.random()+min(dist,25)*.063
        if lobby:
            score+=8 if e[0]=='x' else 5
            if e==('x',5,z.start[1]+1):score+=4
        if a in z.path or b in z.path:score+=.42
        candidates.append((score,e,lobby))
    if not candidates and short:candidates=[max(short)]
    seen=set()
    total=3 if w.idx==0 or r.random()<.53 else 2
    for _,e,lobby in sorted(candidates,reverse=True):
        u,v=(z.which[c] for c in adj(e))
        if u in seen or v in seen:continue
        if any(math.dist(w.edge(e),w.edge(q))<1190 for q in w.barges):continue
        z.gaps[e]=Gap(136,0,'barge')
        z.borders.remove(e);w.barges.append(e);seen.update([u,v])
        if len(w.barges)==total:break
    assert len(w.barges)>=1,(z.seed,w.idx,'no door location')

def doorway(w,e):
    s=w.s
    x,y=w.edge(e)
    a,b,A,B=w.gapbox(e)
    turn=-90 if e[0]=='x' else 0
    s.beam(a,b,A,B,247,w.h,w.wallmat)
    s.doors.append(((x,y,0),turn))
    w.closed.append((a,b,0,A,B,247))
    s.box((a,b,1,A,B,247),'Iron',(),solid=False)
    for side in ((E,W) if turn else (S,N)):
        X,Y=w.edgeframe(e,0,side)
        # Metal studs, cold rolled steel lintel and a recessed reveal.
        for v in (-1,1):
            p=add((X,Y,0),mul(RIGHT[side],v*70))
            s.block(*p[:2],123.5,side,5,247,2.2,'Iron',gain=.72)
        s.block(X,Y,249.7,side,145,5.4,2.2,'Iron',gain=.79)
        s.block(X,Y,252.9,side,145,1,2.3,'Nickel')
    # Dim emergency light over the jamb, just enough to mark it when unlit.
    s.light(x,y,228,.119,WHITE,(-12,11),246,off=.53)
    # A trace-only actor on each face selects the direction of the fall.
    # Both the frame and the detached leaf are nonblocking after the hit.

@dataclass(frozen=True)
class Shaft:
    wing:int
    room:int
    rect:tuple
    return_to:tuple
    angle:int
    @property
    def center(self):
        x,y,X,Y=self.rect
        return (x+X)/2,(y+Y)/2

def pit_count(seed):
    # Around one hazardous room per 140 offices. Some entire maps have none.
    a=random.Random(718199*seed+7134).random()
    return 0 if a<.18 else (1 if a<.89 else 2)

def sites(w,r):
    z=w.z
    choices=[]
    # Keep the shaft well away from all portals and stunt landings.
    safety=[(w.edge(e),506 if g.kind=='barge' else 465 if g.kind in ('vault','duck') else 321)
            for e,g in z.gaps.items() if g.kind!='open' or g.width<L]
    safety.extend((w.edge(e),377) for e in getattr(w,'side_edges',()))
    for no,room in enumerate(z.rooms[1:],1):
        if not w.clear.isdisjoint(room.cells()):continue
        if room.w<2 or room.h<2 or z.which[z.finish]==no:continue
        left,top=w.x+room.x*L,w.y+room.y*L
        right,bottom=left+room.w*L,top+room.h*L
        # An empty junction can hold a square hole. Two adjoining junctions
        # make a longer trench. All grid centers stay clear of the short axis.
        for i,j in product(range(1,room.w),range(1,room.h)):
            ox,oy=left+i*L,top+j*L
            forms=[(ox,oy,0)]
            if i+1<room.w:forms.append((ox+L//2,oy,1))
            if j+1<room.h:forms.append((ox,oy+L//2,2))
            for x,y,kind in forms:
                a,b=r.choice([122,134,142,150]),r.choice([125,135,143,148])
                if kind==1:a=r.choice([261,314,346])
                if kind==2:b=r.choice([257,307,347])
                rect=x-a,y-b,x+a,y+b
                if any(overlaps(rect,(*v.bounds(w)[:2],0,*v.bounds(w)[2:],193),125) for v in z.runs):continue
                if min(x-a-left,y-b-top,right-x-a,bottom-y-b)<235:continue
                if any(overlaps(rect,bb,185) for bb in (*w.solids,*w.closed)):continue
                def proximity(p):return math.hypot(max(abs(p[0]-x)-a,0),max(abs(p[1]-y)-b,0))
                if any(proximity(p)<safe for p,safe in safety):continue
                # Recover on the unbroken carpet of the same room. Only use a
                # grid center comfortably away from both the edge and a post.
                margins=[]
                for c in room.cells():
                    if c in z.inrun:continue
                    p,q=w.cell(c)
                    if proximity((p,q))<232:continue
                    if any(overlaps((p-110,q-110,p+110,q+110),bb) for bb in w.solids):continue
                    margins.append((math.dist((p,q),(x,y)),p,q))
                if not margins and z.inrun:continue
                if not margins:
                    for ox2,oy2 in product((left+129,right-129),(top+129,bottom-129)):
                        if proximity((ox2,oy2))<190:continue
                        if any(overlaps((ox2-88,oy2-88,ox2+88,oy2+88),bb) for bb in w.solids):continue
                        margins.append((math.dist((ox2,oy2),(x,y)),ox2,oy2))
                if not margins:continue
                _,p,q=min(margins)
                look=math.degrees(math.atan2(y-q,x-p))
                # Favor big rooms, and occasionally a visible detour.
                onroute=any(z.which[c]==no for c in z.path)
                score=r.random()+.076*min(9,room.size)+.31*bool(kind)+.17*onroute
                choices.append((score,Shaft(w.idx,no,rect,(p,q,97),yaw(look))))
    return sorted(choices,key=lambda item:item[0],reverse=True)

def cut_floor(w):
    """Exact rectangular subdivision. No collision or surface spans the well."""
    s=w.s;z=w.z
    s.group=w.zone
    mat=('Carpet','Damp','Carpet')[w.idx]
    w.floorpieces=[]
    def piece(a,b,A,B):
        if A<=a or B<=b:return
        w.floorpieces.append((a,b,A,B))
        s.floor(a,b,A,B,mat=mat)
    # Pits are distributed across different wings.
    assert len(w.voids)<2
    from relief import panels
    for rect in panels(w,[(x,y,X,Y) for x,y,_,X,Y,_ in w.voids],floor=True):piece(*rect)
    s.group=''

def dress_shaft(w,pit,idx):
    s=w.s;r=random.Random(s.seed*1601+w.idx*683+517)
    x,y,X,Y=pit.rect
    cx,cy=pit.center;ww,dd=X-x,Y-y
    w.voids.append((x,y,0,X,Y,215))
    s.group=''
    # Cut carpet, gypsum board and a shadow seam at the start of the shaft.
    # The vertical walls have no ledges to catch a falling player.
    def ring(lo,hi,mat,k=1.,step=23):
        for bb,d in [((x-9,y,lo,x,Y,hi),E),((X,y,lo,X+9,Y,hi),W),
                     ((x,y-9,lo,X,y,hi),S),((x,Y,lo,X,Y+9,hi),N)]:
            s.box(bb,mat,faces=[d],solid=True,cast=hi>=-36,step=step,gain=k)
    ring(-2.7,0,'Damp',.94,10)
    ring(-9,-2.7,'Oak',.92,14)
    ring(-15,-9,'Black',.6)
    ring(-32,-15,'Iron',1.)
    # An endless stack of the very same offices, getting dimmer with depth.
    # One broken utility light and repeating ventilation slots interrupt it.
    walls=[(x,cy,E,dd),(X,cy,W,dd),(cx,y,S,ww),(cx,Y,N,ww)]
    first=r.randrange(4)
    s.group='well'+str(idx)
    for i in range(12):
        top=-32-322*i
        gain=(.57,.33,.21,.126,.074,.044,.026,.014,.009,.004,.003,.002)[i]
        ring(top-257,top,w.wallmat,gain,17 if i<3 else 67)
        ring(top-269,top-257,'Skirt',gain)
        ring(top-296,top-269,'Iron',gain)
        ring(top-322,top-296,'Black',gain)
        for k,(a,b,d,span) in enumerate(walls):
            for sign in (-1,1):
                p=add((a,b,top-139),mul(RIGHT[d],sign*(span/2-12)))
                s.block(*p,d,7,278,1.7,'Iron',gain=gain)
            if (k-first)%4 in [1,2] and i<6:
                s.place(a,b,top-148,d,min(span*.52,109),51,'Louvre',.85,gain=gain*.89)
            if (k-first)%4==0 and i<6:
                s.block(a,b,top-60,d,80,11,2.5,'Black',gain=gain)
                s.place(a,b,top-60,d,72,5,'Bone',3.4,gain=gain*4.3)
                p=add((a,b,top-56),mul(NORMAL[d],54))
                s.light(*p,(.19,.146,.117,.088,.058,.041)[i],WHITE,(-11,11),331)
    ring(-7200,-3896,'Black',.0001,140)
    # No collision below. The unlit backdrop at the far clip distance is
    # purely visual, so the underside of the world never shows through.
    s.quad('Black',(x,y,-7199),(ww,0,0),(0,dd,0),gain=.0001,step=140)
    s.sound((cx,cy,-22),DUCT2,.317,.641)
    s.sound((cx,cy,-485),PIPE2,.31,.689)
    s.group=''
    s.light(cx,cy,211,.111,WHITE,(29,29),512,off=.53)
    # Internal QA overlooks are omitted from published maps by Scene.finish.
    if ww>dd:p=(cx,y-152);aim=90
    else:p=(x-152,cy);aim=0
    tag='Well'+str(idx)
    s.mark(tag,*p,0,aim,'F8' if idx==0 else 'F10')
    s.tilt[tag]=-5825
    s.mark(tag+'Edge',p[0]+(130 if not aim else 0),p[1]+(130 if aim else 0),0,aim,'Z' if idx==0 else 'X')
    s.tilt[tag+'Edge']=-12105
    s.mark(tag+'Fall',cx,cy,0,aim,'F11' if idx==0 else 'F12')
    s.tilt[tag+'Fall']=-10805
    s.mark(tag+'Return',*pit.return_to[:2],0,pit.angle*360/65536,'U' if idx==0 else 'I')

def populate(s):
    r=random.Random(s.seed*39979+137)
    order=list(s.wings);r.shuffle(order)
    for w in order:
        if len(s.pits)>=pit_count(s.seed):break
        available=sites(w,r)
        if available:
            pit=available[0][1]
            dress_shaft(w,pit,len(s.pits))
            s.pits.append(pit)
    for w in s.wings:
        cut_floor(w)
        fit(w)
    extensions(s)
    label_doors(s)
    s.mark('Crossing',s.concourse[0]+145,s.concourse[1],0,0,'O')

def extensions(s):
    """A row of internal phones, tucked out of view behind the waiting-room partition."""
    X,Y=s.annex
    x=X-332;y=Y-1140
    s.group=''
    s.block(x,y,89,N,317,6,76,'Oak',solid=True,cast=True,step=7)
    s.block(x,y,88,N,318,1.7,1,'Nickel',off=76,step=7)
    for u in (-131,0,131):
        s.block(x+u,y,61,N,5,50,3,'Iron',cast=True)
        s.block(x+u,y,83,N,5,6,63,'Iron',cast=True)
    # A warm task light with an aged diffuser inside a long aluminium hood.
    s.block(x,y,209,N,202,9,21,'Iron',cast=True)
    s.block(x,y,203,N,198,3.5,17,'Bone',off=1.7,gain=2.3)
    s.light(x,y-41,192,.51,(1.,.853,.572),(82,9),354)
    s.fill.append(((x,y-130,206),(255,236,207),1.06,346))
    for j,(u,k) in enumerate([(-108,1.87),(-13,1.34),(62,.89),(115,.54)]):
        px=x+u
        # All four sets are wired into the same wall, even the one facing away.
        s.props.append((HANDSET,(px,y-40,92.05),k,180 if j==3 else 0,False,0,0))
        s.box((px-11*k,y-40-12*k,92.1,px+11*k,y-40+12*k,92+12*k),'Black',(),False,True)
        s.outlet(px,y,N,111)
        s.block(px,y,101,N,1.15,18,1.6,'Black',off=1.9,step=4)
        s.block(px,y,92.6,N,1.15,1.2,39,'Black',off=2,step=5)
    s.receiver=(x-13,y-40,113)
    s.mark('Extension',x+18,y-371,0,93,'P')
    s.tilt['Extension']=-1560
    s.mark('ExtensionDetail',x+111,y-214,0,119,'V')
    s.tilt['ExtensionDetail']=-3000

def label_doors(s):
    for i,w in enumerate(s.wings):
        for n,e in enumerate(w.barges):
            x,y=w.edge(e)
            u,v=(1,0) if e[0]=='x' else (0,1)
            a=0 if u else 90
            code='Burst'+str(i)+str(n)
            when=n==0
            s.mark(code,x-298*u,y-298*v,0,a,['One','Two','Three'][i] if when else None)
            s.mark(code+'Front',x-80*u,y-80*v,0,a,['Four','Five','Six'][i] if when else None)
            s.mark(code+'Back',x+80*u,y+80*v,0,a+180,['Seven','Eight','Nine'][i] if when else None)
            s.mark(code+'Rear',x+313*u,y+313*v,0,a+180)
            s.mark(code+'Pass',x+158*u,y+158*v,0,a-10)
    s.binds['Zero']='ce Burst00Rear'
    s.binds['Minus']='ce Burst00Pass'

def interactions(s,g):
    register(s,g)
    # In-world, one call per visit to the map. Either approaching the shelf
    # or a timeout stops even the longest sample in the game's phone cue.
    x,y=s.annex
    phone=g.play(RING,g.point(s.receiver),.33,.936)
    g.touch((x,y-283,133),152,185,[phone,g.delay(13.6,[(phone,1)])])
    g.touch((x-329,y-1225,116),213,176,[(phone,1)],once=False,cooldown=.6)
    for i,pit in enumerate(s.pits):
        cx,cy=pit.center
        rad=math.dist((cx,cy),pit.rect[:2])+65
        # Run through the same 322 cm of shaft with uninterrupted falling
        # physics. The upper sensor starts a timer when we clear the lip.
        # Its cooldown is longer than the loop so it cannot retrigger itself.
        line='well'+str(i)
        out,deps=g.outputs([('Out',[g.warp((cx,cy,-115),None)],0.)])
        loop=g.node('SeqAct_Gate',g.m.boolean('bOpen',False)+out,deps)
        dark=s.switch(line,False)+[g.play(RELAY_OFF,vol=.165,pitch=.645)]
        on=s.switch(line,True)+[g.play(RELAY_ON,vol=.142,pitch=.705)]
        g.touch((cx,cy,-217),rad,48,[(loop,1),g.delay(1.78,[(loop,2)]),
            g.delay(.64,dark),g.delay(3.44,on)],once=False,cooldown=3.65)
        g.touch((cx,cy,-553),rad,56,[loop],once=False,cooldown=.021)
        # The landing is a warp to the same room before uncontrolled fall
        # can activate. No global movement change or damage immunity.
        def recover():return g.warp(pit.return_to,pit.angle)
        g.touch((cx,cy,-888),rad,197,[recover()],once=False,cooldown=.24)
        g.touch((cx,cy,-1340),rad,291,[recover()],once=False,cooldown=.24)

def fit(w):
    """Try another wall if a footprint or landing would pinch the path."""
    from checks import reach
    s=w.s
    buffers=[s.props,s.fill,s.faces,s.decals,s.boxes,s.sounds,s.lights,w.scenes,w.keepout]
    lengths=[len(v) for v in buffers]
    keep,gaze,keys,pitches=w.dressed.copy(),s.spots.copy(),s.binds.copy(),s.tilt.copy()
    for trial in range(8):
        dress(w,trial)
        try:
            reach(w)
        except AssertionError:
            if trial==7:
                for a,n in zip(buffers,lengths):del a[n:]
                w.dressed=keep.copy();s.spots=gaze.copy()
                s.binds=keys.copy();s.tilt=pitches.copy()
                reach(w)
                return
        else:
            if len(w.scenes)==2 or trial==7:return
        for a,n in zip(buffers,lengths):del a[n:]
        w.dressed=keep.copy();s.spots=gaze.copy()
        s.binds=keys.copy();s.tilt=pitches.copy()

def dress(w,trial=0):
    """Leave most rooms empty. Each anomaly is a single repeated object."""
    s=w.s;z=w.z
    r=random.Random(s.seed*40111+w.idx*811+3288+trial*1234787)
    groups=[('poles',r.choice(['exit','exit','keep'])),
            ('chairs',r.choice(['keep','keep','pipes'])),
            ('transit',r.choice(['bus','pipes','poles']))][w.idx]
    # Keep the original wall draws independent of extra prop choices. An
    # object repeats within one room only, never as two identical tableaus.
    used={piece for prev in s.wings[:w.idx] for piece,_,_ in prev.scenes}
    alt=random.Random(s.seed*121777+w.idx*31+trial)
    if w.idx==1 and groups[1]=='keep' and ('keep' in used or alt.random()<.68):
        groups=('chairs',alt.choice(['files','lockers']))
    if w.idx==2 and groups[1] in used:
        groups=('transit','clocks')
    behind={z.which[c] for e in w.barges for c in adj(e)}
    rooms={0,z.which[z.finish],*(p.room for p in s.pits if p.wing==w.idx)}
    candidates=[]
    for e in sorted(z.borders.difference(w.dressed)):
        if any(z.which.get(c)==0 for c in adj(e)):continue
        for c in adj(e):
            no=z.which.get(c)
            if no is None or no in rooms or c in z.inrun or c in w.clear:continue
            side=w.wallside(e,c)
            x,y=w.edgeframe(e,0,side)
            n=NORMAL[side]
            p,q=add((x,y,0),mul(n,86))[:2]
            # Reserve only a shallow strip along an otherwise bare wall.
            # The center lane and all openings remain unobstructed.
            area=centered(p,q,80,162,side<2)
            if any(overlaps(area,bb) for bb in w.solids):continue
            if any(math.dist((p,q),w.edge(a))<490 for a in w.barges):continue
            a,b=add((x,y,0),mul(n,329))[:2]
            if any(overlaps((a-48,b-48,a+48,b+48),bb) for bb in w.solids):continue
            score=r.random()+.057*min(z.rooms[no].size,7)
            if no in behind:score+=.27
            if no in (z.which[p] for p in z.path):score+=.23
            candidates.append((score,no,e,c,side,x,y))
    for _,no,e,c,side,x,y in sorted(candidates,reverse=True):
        if no in rooms or any(math.dist((x,y),sc[-1])<1390 for sc in w.scenes):continue
        kind=groups[len(w.scenes)]
        n=NORMAL[side];rt=RIGHT[side]
        angle=(0,180,90,-90)[side]
        def at(u,d,z):return add(add((x,y,z),mul(n,d)),mul(rt,u))
        # Offset apertures in perpendicular walls can meet a chair at the
        # corner of a bay. Keep a full swept approach to every such opening.
        if kind in ('chairs','poles','pipes','bus','lockers','files'):
            extent={'chairs':138,'poles':137,'pipes':109,'bus':110,'lockers':80,'files':80}[kind]
            a,b,_=at(0,extent*.5,0)
            rect=centered(a,b,extent*.5,159,side<2)
            def clear(edge,gap):
                if edge[0]==e[0] or c not in adj(edge):return True
                u,v=w.edge(edge)
                if edge[0]=='x':v+=gap.offset
                else:u+=gap.offset
                return not overlaps(rect,(u-65,v-65,0,u+65,v+65,193))
            if any(not clear(edge,gap) for edge,gap in z.gaps.items() if gap.width<L):continue
        def shade(u,dist,width,depth,h,lo=0,block=True):
            px,py,_=at(u,dist,lo)
            a,b,A,B=centered(px,py,depth/2,width/2,side<2)
            bb=(a,b,lo,A,B,h)
            s.box(bb,'Iron',faces=(),solid=False,cast=True)
            if block:w.keepout.append(bb)
        def addprop(asset,p,k,turn=0,solid=False,roll=0):
            s.props.append((asset,p,k,angle+turn,solid,0,roll))
        s.group=w.zone
        s.fill.append((at(-24,172,222),(255,236,198),.36 if kind!='transit' else .14,388))
        if kind in ('poles','pipes'):
            s.fill.append((at(189,161,143),(229,233,248),.57,380))
        m=r.choice([-1,1])
        if kind=='poles':
            for i,k in enumerate([.43,.58,.81,1.27,1.98]):
                u=(i-2)*65*m
                off=83+i*6
                addprop(POLE,at(u,off,-.4),(k,k,(w.h+3)/1024),0,True)
                shade(u,off,13*k,13*k,w.h,block=False)
                w.keepout.append((*sub(at(u,off,0),(13*k,13*k,0)),*add(at(u,off,w.h),(13*k,13*k,0))))
                # Slim collars bury the top in the ceiling at every scale.
                addprop(PIPEJOIN,at(u,off,w.h-3),(.84*k,.75,.84*k),roll=90)
        elif kind=='pipes':
            for i,k in enumerate([.54,.89,1.21,1.74]):
                u=(i-1.5)*80*m
                d=46+i*14
                addprop(PIPE,at(u,d,-1),(k,(w.h+3)/256,k),solid=True,roll=90)
                for z0 in (5,w.h-5):addprop(PIPEJOIN,at(u,d,z0),(k,1,k),roll=90)
                shade(u,d,15*k,15*k,w.h)
            s.sound(at(0,48,133),PIPES,.243,.704,'riser')
        elif kind=='chairs':
            for u,k in [(-103,1.12 if not trial else 1.0),(6,.91),(86,.59),(139,.38)]:
                u*=m
                addprop(CHAIR,at(u,7+58*k,0),k,90,True)
                shade(u,7+58*k,91*k,110*k,53*k,5*k,False)
                p,q,_=at(u,7+58*k,0)
                a,b,A,B=centered(p,q,57.7*k,47*k,side<2)
                w.keepout.append((a,b,0,A,B,100*k))
                shade(u,7+58*k,87*k,16*k,91*k,47*k,False)
        elif kind=='clocks':
            # Synchronized dials with a single audible ticking movement.
            # One face is inverted. A few floors have a descending baseline.
            slope=alt.choice([0,0,-9,8])
            odd=alt.choice([1,3,4])
            for j,(u,k) in enumerate([(-109,1.70),(-23,1.24),(43,.91),(94,.64),(132,.415)]):
                h=186+slope*(j-2)
                addprop(WALLCLOCK,at(m*u,9*k+.26,h),k,180,roll=180 if j==odd else 0)
                shade(m*u,8*k,39*k,16*k,h+20*k,h-20*k,False)
            s.sound(at(-23*m,20,186),CLOCK,.26,.773,'time')
        elif kind in ('lockers','files'):
            # The mesh origins are at a bottom corner, not at the centre.
            mesh,turn,height=(LOCKERS,-90,256) if kind=='lockers' else (FILING,90,140)
            sizes=(1.025,.685,.402,.219) if kind=='lockers' else (1.09,.663,.381,.207)
            edge=-(sum(sizes)*128+15)/2
            s.fill.append((at(84,184,119),(240,244,255),.46,323))
            for k in sizes:
                u=(edge+64*k)*m;d=6+32*k
                pos=linearpos(at(u,d,0),angle+turn,64*k,32*k)
                addprop(mesh,pos,k,turn,True)
                shade(u,d,128*k,64*k,height*k)
                edge+=128*k+5
        elif kind=='keep':
            for i,(u,k) in enumerate([(-105,1.46),(-10,.91),(58,.64),(105,.38),(136,.20)]):
                addprop(KEEP,at(u*m,.85,151),k,180)
                s.block(*at(u*m,0,151),side,64*k+1,88*k+1,.54,'Iron')
        elif kind=='exit':
            for i,(u,k) in enumerate([(-111,2.62),(-21,1.83),(42,1.19),(85,.78),(121,.52)]):
                # The sign pivot is on the top left mounting screw.
                h=204+k*6.25
                addprop(EXIT,at(u*m-16*k,.3,h),k,90)
                s.block(*at(u*m,0,h+1),side,32*k,2,7.5*k,'Iron',gain=.63)
                s.light(*at(u*m,28,195),.042*k,(.68,1.,.46),(-9,10),154)
        elif kind=='transit':
            # A line for a station that cannot possibly be here. All arrows
            # point directly into blank wallpaper, even the smallest placard.
            for i,k in enumerate([1.04,.74,.48]):
                d=86-i*29
                top=w.h-2-(i*57)
                addprop(TRANSIT,at(0,d,top),k,90)
                for u in (-137*k,137*k):
                    a,b,_=at(u,d,top)
                    s.box((a-.82,b-.82,top-1,a+.82,b+.82,w.h),'Iron',HD,False,False,25)
        elif kind=='bus':
            for u,k in [(-103,.92),(0,.632),(87,.394),(145,.207)]:
                addprop(BUS,at(u*m,86,0),k,90,True)
                shade(u*m,86,44*k,43*k,295*k)
        # Probe views use a longer lens distance when the room is deep enough.
        dist=329
        for trial in (389,445,512,570,648):
            p,q,_=at(0,trial,60)
            if any(overlaps((p-60,q-60,p+60,q+60),bb) for bb in (*w.solids,*w.closed,*w.voids)):break
            dist=trial
        key=('H','J','K','L','B','C')[2*w.idx+len(w.scenes)]
        tag='Group'+str(w.idx)+str(len(w.scenes))
        s.mark(tag,*at(0,dist,0),angle+180,key)
        s.tilt[tag]={'chairs':-3250 if dist<426 else -1880,'transit':2000,'poles':-1030,'files':-1540,'lockers':-880,'clocks':560}.get(kind,0)
        s.group=''
        w.scenes.append((kind,no,(x,y)))
        rooms.add(no);w.dressed.add(e)
        if len(w.scenes)>=len(groups):break
