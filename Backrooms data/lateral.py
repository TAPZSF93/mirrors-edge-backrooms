"""Find two clear approaches to a shared sloping corridor outside office suites.
Only join bays that can be approached from an existing doorway, at either
height. Every other wall is closed as in the original room.
"""
import random,math
from suite import S,N
from branches import annex,boundary,mouth,plain

def options(c,d,near):
    f=124 if c.z else 101
    m=c.y+d*c.R
    origin=c.at(0,c.entry if near else c.leave)[1]
    base=c.z
    lo=min(origin,m);hi=max(origin,m)
    boxes=c.s.solid[c.start:c.stop]
    objects=c.s.props[c.first:c.last]
    # Keep both the channel from the door and the actual opening free,
    # including the low partitions that one could otherwise vault over.
    features=[]
    for face in c.s.faces[c.face_start:c.face_stop]:
        x,y,z=face.o
        X,Y,Z=x+face.u[0]+face.v[0],y+face.u[1]+face.v[1],z+face.u[2]+face.v[2]
        if max(z,Z)<base+1 or min(z,Z)>base+259:continue
        if min(y,Y)-9<=m<=max(y,Y)+9:
            features.append((min(x,X),max(x,X)))
    def clear(x):
        if any(a<x+f+7 and A>x-f-7 for a,A in features):return False
        for a,b,h,A,B,H in boxes:
            if H<=base+1 or h>=base+204:continue
            if x-67<A and x+67>a and lo-49<B and hi+49>b:return False
        for key,(a,b,h),scale,*args in objects:
            width=(max(scale) if isinstance(scale,tuple) else scale)*157+72
            if h<base+252 and abs(a-x)<width and lo-width<b<hi+width:return False
        for a,A,b,B,h,H in c.slopes:
            if c.x+a-72<x<c.x+A+72:return False
        # The whole way from the existing doorway has continuous support.
        depth=abs(origin-m)
        for i in range(math.ceil(depth/29)+1):
            y=m-d*min(depth,i*29+8)
            for X in (x-55,x+55):
                if not any(a<=X<=A and b<=y<=B and abs(H-base)<1 for a,b,h,A,B,H in boxes):
                    return False
        return True
    for a in (215,265,323,391,474):
        x=c.x+(a if near else c.D-a)
        if clear(x):return (c,x,m,f)
    return None

def pick(e,r):
    rows=e.rooms
    # Prefer two distinct rooms on different floors. Single-pair bays
    # still have enough run for the rise along the whole side wall.
    candidates=[]
    for d in (-1,1):
        for j in (0,1):
            left=options(rows[j][0],d,True)
            right=options(rows[1-j][-1],d,False)
            if left and right:
                c,x,u,_=left;b,X,v,_=right
                h=abs(c.z-b.z)
                if X-x-225>2*h+27 and abs(u-v)<2080:
                    candidates.append((abs(u-v)+r.uniform(0,482),d,left,right))
    if not candidates:return None
    _,d,left,right=min(candidates,key=lambda a:a[0])
    return d,left,right

def join(e):
    w=e.w;s=w.s
    r=random.Random(e.salt^0xaa2f2)
    wanted=w.idx==0 or (not s.links14 and w.idx==1) or (len(e.pairs)>1 and r.random()<.49) or (not s.links14 and w.idx==2)
    chosen=pick(e,r) if wanted else None
    cuts={}
    if chosen:
        sign,A,B=chosen
        c,x,y,f=A;b,X,Y,F=B
        outer=(max if sign>0 else min)(y,Y)
        # The upper opening is round. Below it a shallow, rectangular
        # passage fits under the upper slab, even with displaced rooms.
        tag='Lateral'+str(w.idx)
        ends=[]
        for room,pos,edge,half in (A,B):
            style='circle' if room.z else 'low'
            jamb=annex(s,tag+room.tag,room.x,edge,sign,room.D,room.H,room.wallmat,r.randrange(1<<32))
            jamb.z=room.z
            opening=mouth(jamb,pos-room.x,style,f=half)
            boundary(jamb,24,[opening],cap=False)
            cuts[room]=sign
            ends.append((pos-c.x,half,room.z,opening[3],style))
        link=annex(s,tag,c.x,outer,sign,b.x+b.D-c.x,w.upper+341,
                   r.choice(('Paper','Oat','Linen')),r.randrange(1<<32))
        plain(link,24+sign*(y-outer),ends[0],ends[1],24+sign*(Y-outer),True)
        link.pair=(c,b)
        a,bx,z,Z,mid,t,T=link.bypass
        link.mark('Slope',bx,mid,Z,180,1541 if z>Z else -1701)
        s.links14.append(link)
    for rooms in e.rooms:
        for room in rooms:
            k=cuts.get(room)
            if k!=-room.k:room.wall(0,-room.R-24,room.D,-room.R,ends=[S])
            if k!=room.k:room.wall(0,room.R,room.D,room.R+24,ends=[N])
