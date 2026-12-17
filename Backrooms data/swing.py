"""Native transverse swing rails. All collision here is a volume, never a blocking pole."""
from interior import *
from fixtures import fixture
from kismet import pointlight

POLEROOT='P_RunnerObjects.SwingPole_01.'
BAR=POLEROOT+'S_SwingPole_01c'
RING=POLEROOT+'S_SwingPole_01d'

def grip_brush(m,actor,half):
    """Convex axis-aligned grip region in the rail's frame. X is travel, Y is span."""
    # Binary corner indices. Every quad winds toward the exterior.
    pts=[tuple(d if k&(1<<a) else -d for a,d in enumerate(half)) for k in range(8)]
    faces=((1,3,7,5),(0,4,6,2),(2,6,7,3),(0,1,5,4),(4,5,7,6),(0,2,3,1))
    planes=[(*normal,half[i//2]) for i,normal in enumerate(NORMAL)]
    ends=F(*pts[0],*pts[7])
    model=m.make('Model',None,actor)
    p=m.make('Polys',None,model)
    m.adddep(p,p);m.adddep(model,p);m.adddep(model,model)
    m.adddep(actor,model)
    # Six splitting planes, with their back children forming a single closed leaf.
    nodes=[];surfs=[];polys=[];corners=[];packed=[];edges={}
    for i,idx in enumerate(faces):
        u=(2,4,4,0,0,2)[i]
        v=(4,2,0,4,2,0)[i]
        normal=NORMAL[i]
        nodes.append(F(*planes[i])+I(4*i,i,0,0,0,i+1 if i<5 else -1,-1,-1,0 if i==5 else -1,4<<16,-1,-1))
        surfs.append(I(0,3584,idx[0],i,u,v,-1,0)+F(*planes[i],32.)+I(3))
        polys.append(F(*pts[idx[0]],*normal,*NORMAL[u],*NORMAL[v])+I(4)+b''.join(vec(pts[k]) for k in idx)
                     +I(3584,0)+m.none+I(0,i,-1)+F(32)+I(3))
        for a,b in zip(idx,idx[1:]+idx[:1]):
            uv=(pts[a][u//2],pts[a][v//2])
            corners.append(I(a,-1)+F(*uv,*uv))
            tangents=bytes(int(128+127*k) for k in (*NORMAL[u],0,*normal,1))
            packed.append(F(*pts[a])+tangents+F(uv[0]/128,uv[1]/128,0,0))
            edges.setdefault(tuple(sorted((a,b))),[]).append(i)
    m.set(p,extra=I(6,6,p)+b''.join(polys))
    data=F(0,0,0,*half,math.hypot(*half))+I(12,6)+b''.join(map(vec,NORMAL))
    data+=I(12,8)+b''.join(map(vec,pts))+I(64,6)+b''.join(nodes)+I(model,6)+b''.join(surfs)
    data+=I(24,24)+b''.join(corners)+I(4,0,p,4,13,*range(6),-1)+ends
    data+=I(4,0,1,0,4,0,16,12)+b''.join(I(*pair,*ids) for pair,ids in edges.items())
    m.set(model,extra=data+I(24,36,24)+b''.join(packed))
    # UE3's four-lane support vertices use a cyclic ordering per SIMD block.
    packedpts=[F(*(pts[j+k][a] for k in (3,0,1,2))) for j in (0,4) for a in range(3)]
    hull=m.arr('VertexData',list(map(vec,pts)))+m.arr('PermutedVertexData',packedpts)
    hull+=m.arr('FaceTriData',[I(q) for a,b,c,d in faces for q in (a,b,c,a,c,d)])
    for key in ('EdgeDirections','FaceNormalDirections'):
        hull+=m.arr(key,list(map(vec,NORMAL[::2])))
    hull+=m.arr('FacePlaneData',[F(w,x,y,z) for x,y,z,w in planes])
    hull+=m.st('ElemBox','Box',ends+b'\1')+m.none
    body=m.obj('Brush',model)+m.st('BrushAggGeom','KAggregateGeom',m.arr('ConvexElems',[hull])+m.none)
    c=m.component(actor,'BrushComponent','BrushComponent0',body+m.boolean('BlockRigidBody',False),I(0))
    m.adddep(c,model)
    return m.obj('Brush',model)+m.obj('BrushComponent',c)+m.obj('CollisionComponent',c)

def volume(m,pos,halfwidth,turn=0):
    x,y,z=pos;h=129.
    a=math.radians(turn)
    j=m.actor('TdSwingVolume')
    b=m.boolean('bThickGrip',False)
    b+=m.point('FloorNormal',(0,0,1))+m.point('WallNormal',(math.cos(a),math.sin(a),0))
    b+=m.point('MoveDirection',(0,0,1))
    b+=m.point('Start',(x,y,z-h))+m.point('End',(x,y,z+h))
    b+=m.point('Middle',pos)+m.point('Center',pos)
    b+=m.point('OldScale',(1,1,1))+m.point('OldLocation',pos)
    b+=m.st('OldRotation','Rotator',I(0,yaw(turn),0))
    b+=m.flt('SplineLength',1.8*h)+m.arr('SplineLocations',[F(x,y,z+(i-5)*h/5) for i in range(11)])
    b+=grip_brush(m,j,(128,halfwidth,128))
    m.complete(j,b,pos,yaw(turn))
    return j

def suspend(s,pos,width,ceiling,turn=0):
    """Narrow galvanized hangers end outboard of the usable grip."""
    from annex import tube
    x,y,z=pos
    assert turn in (0,90) and ceiling-z>=78 and width>=300
    s.swings.append((pos,width,turn))
    for side in (-1,1):
        p=side*(width*.5-3)
        a,b=(x-p,y) if turn else (x,y+p)
        tube(s,(a,b,z-1),(a,b,ceiling-3),3.2,'Iron',10)
        for bottom,top,r,mat in ((ceiling-13,ceiling-3,5.2,'Nickel'),(z,z+10,4.6,'Iron')):
            tube(s,(a,b,bottom),(a,b,top),r,mat,10)
        s.box((a-10,b-10,ceiling-4,a+10,b+10,ceiling), 'Iron',solid=False,step=6)
        s.box((a-4,b-4,z-4,a+4,b+4,z+4),'Nickel',solid=False,step=4)

def install(m,pos,width,turn=0):
    x,y,z=pos
    def at(d):return (x-d,y,z) if turn else (x,y+d,z)
    fixture(m,BAR,at(width/2),(width/128,1.14,1.14),90+turn)
    for sign in (-1,1):
        fixture(m,RING,at(sign*(width/2-13)),(1.2,1.27,1.27),sign*90+turn)
    light=(x,y-94,z+72) if turn else (x-94,y,z+72)
    pointlight(m,light,(250,239,207),.41,width+125,movable_only=True)
    return volume(m,pos,width*.5-20,turn)
