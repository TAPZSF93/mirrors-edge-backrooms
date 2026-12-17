"""Native level geometry, surface lighting and environmental actors."""
import math, struct
from me1 import *

def bounds(points):
    cols=tuple(zip(*points))
    return tuple(map(min,cols))+tuple(map(max,cols))

def kdop(pts,tris):
    nodes=[];leaves=[]
    def branch(index,items):
        bb=bounds(pts[k] for t in items for k in t[:3])
        if len(items)<=5:
            nodes[index]=P('6fiHH',*bb,1,len(items),len(leaves));leaves.extend(items)
        else:
            a=max(range(3),key=lambda k:bb[k+3]-bb[k])
            items.sort(key=lambda t:pts[t[0]][a]+pts[t[1]][a]+pts[t[2]][a])
            h=len(items)//2
            j=len(nodes);nodes.extend([None,None])
            nodes[index]=P('6fiHH',*bb,0,j,j+1)
            branch(j,items[:h]);branch(j+1,items[h:])
    if tris:
        nodes.append(None)
        branch(0,tris)
    assert len(nodes)<65536 and len(leaves)<65536
    return I(32,len(nodes))+b''.join(nodes)+I(8,len(leaves))+b''.join(P('4H',*t) for t in leaves)

def diffuse(m,name,tx,phys=None):
    opt=b''
    if phys:
        pm=m.asset('PhysicalMaterial','TDPhysicalMaterials.'+phys)
        opt=m.obj('PhysMaterial',pm)
    j=m.mic('MI_'+name,tx,'DiffuseTexture','P_SP04.Janitor.M_JanitorPapers_01',bytes.fromhex('9033e0a61ba32e4187f1a8c867b550e4'),opt)
    if phys:m.adddep(j,pm)
    return j

def lightmap(m,name,mips):
    return m.texture('LM_'+name,mips,light=True,group='TEXTUREGROUP_LightAndShadowMap',address='TA_Clamp')
def ambient(m,pos,cue,volume=1.0,pitch=1.0):
    a=m.actor('AmbientSound')
    q=m.asset('SoundCue',cue)
    p=m.obj('SoundCue',q)+m.flt('VolumeMultiplier',volume)+m.flt('PitchMultiplier',pitch)+m.boolean('bAutoPlay',True)
    c=m.component(a,'AudioComponent','AudioComponent0',p,inherited=True)
    m.adddep(c,q)
    m.complete(a,m.obj('AudioComponent',c)+m.boolean('bAutoPlay',True),pos)
    return a
def teleporter(m,pos,destination,tag,radius=96,height=135,yaw=0,change=False):
    j=m.actor('Teleporter')
    c=m.component(j,'CylinderComponent','CollisionCylinder',m.flt('CollisionRadius',radius)+m.flt('CollisionHeight',height)+m.boolean('CollideActors',True),inherited=True)
    p=m.obj('CollisionComponent',c)+m.obj('CylinderComponent',c)+m.boolean('bChangesYaw',change)+m.boolean('bEnabled',bool(destination))
    if destination:p+=m.string('URL',destination)
    m.complete(j,p,pos,yaw,tag,extra=I(-1)+m.none+I(0))
    return j

def axis(k,v=1):
    return tuple(v if i==k else 0 for i in range(3))
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,x):return (a[0]*x,a[1]*x,a[2]*x)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):return mul(a,1/math.hypot(*a))
def norm(a,w):return bytes([min(255,max(0,round(127.5+v*127.5))) for v in a]+[w])
def rect(a,b,c,d):return ((a,b),(c,b),(c,d),(a,d))
def sides(bb):
    x,y,z,X,Y,Z=bb
    return (((X,Y,Z),(0,y-Y,0),(0,0,z-Z)),((x,y,Z),(0,Y-y,0),(0,0,z-Z)),((x,Y,Z),(X-x,0,0),(0,0,z-Z)),((X,y,Z),(x-X,0,0),(0,0,z-Z)),((X,y,Z),(0,Y-y,0),(x-X,0,0)),((x,y,z),(0,Y-y,0),(X-x,0,0)))
class Mesh:
    def __init__(self):
        self.groups={}
        self.hulls=[]
    def quad(self,mat,o,u,v,uv=(0,0,1,1),lm=(0,0,1,1),solid=True):
        self.groups.setdefault(mat,[]).append((o,u,v,uv,lm,solid))
    def triangle(self,mat,o,u,v,uv,lm):
        self.groups.setdefault(mat,[]).append((o,u,v,uv,lm,None))
    def box(self,mat,bb,solid=True):
        for o,u,v in sides(bb):self.quad(mat,o,u,v,solid=solid)
    def write(self,m,light=None,gain=1.0,center=None,force=None,visible=True):
        if self.hulls and not self.groups:
            # Exceptionally, an entire batch sits behind another one.
            # Its original collision still belongs to that level.
            for key,o,u,v in self.hulls:self.quad(key,o,u,v)
            self.hulls=[]
            visible=False
        if not self.groups:return
        pts=[];verts=[];sec=[];coll=[];indices=[]
        for k,(mat,items) in enumerate(self.groups.items()):
            start=len(pts);ii=len(indices)
            for o,u,v,uv,lm,solid in items:
                nor=unit(cross(u,v))
                base=norm(unit(u),128)+norm(nor,255)+b'\xff'*4
                if solid is None:
                    i=len(pts)
                    pts.extend((o,add(o,u),add(o,v)))
                    for t0,t1 in zip(uv,lm):verts.append(base+P('4e',*t0,*t1))
                    indices.extend((i,i+2,i+1))
                    continue
                i=len(pts);pts.extend((o,add(o,u),add(add(o,u),v),add(o,v)))
                texture=rect(*uv) if len(uv)==4 else zip(uv[::2],uv[1::2])
                for t0,t1 in zip(texture,rect(*lm)):
                    verts.append(base+P('4e',*t0,*t1))
                tc=(i,i+2,i+1,i,i+3,i+2)
                indices.extend(tc)
                if solid:coll.extend((tc[:3]+(k,),tc[3:]+(k,)))
            sec.append(I(mat,1,1,0,ii,(len(indices)-ii)//3,start,len(pts)-1,k,0))
        # These vertices are referenced only by the native collision tree.
        # They never enter a render section's triangle list.
        sections={mat:k for k,mat in enumerate(self.groups)}
        for mat,o,u,v in self.hulls:
            k=sections.get(mat,0);i=len(pts)
            pts.extend((o,add(o,u),add(add(o,u),v),add(o,v)))
            vertex=norm(unit(u),128)+norm(unit(cross(u,v)),255)+b'\xff'*4+bytes(8)
            verts.extend([vertex]*4)
            coll.extend(((i,i+2,i+1,k),(i,i+3,i+2,k)))
        n=len(pts)
        assert n and n<32767
        j=m.make('StaticMesh',None,flags=0x70004)
        for mat in self.groups:m.adddep(j,mat)
        props=m.boolean('UseSimpleBoxCollision',False)+m.boolean('UseSimpleLineCollision',False)+m.integer('LightMapCoordinateIndex',1)+m.integer('LightMapResolution',256)
        buf=bytearray(I(-1)+props+m.none)
        bb=bounds(pts)
        if center is None:center=tuple(round((lo+hi)/2) for lo,hi in zip(bb,bb[3:]))
        pts=[sub(p,center) for p in pts]
        h=tuple((hi-lo)*.5+.1 for lo,hi in zip(bb,bb[3:]))
        off=tuple((lo+hi)*.5-c for lo,hi,c in zip(bb,bb[3:],center))
        buf+=F(*off,*h,math.hypot(*h))+I(0)
        buf+=kdop(pts,coll)
        buf+=I(16,1,0,0,0,0)
        m.patches[j-1].append(len(buf)-4)
        buf+=I(len(sec))+b''.join(sec)
        buf+=I(12,n*2,12,n*2)+b''.join(F(*p) for p in pts)*2
        buf+=I(2,20,n*2,0,20,n*2)+b''.join(verts)*2
        buf+=I(4,n*2,4,n*2)+bytes(n*4)+F(1.0)*n
        buf+=I(n,2,len(indices))+P(str(len(indices))+'H',*indices)
        buf+=I(2,0,16,0,len(indices)//3)+bytes(len(indices)//3)
        buf+=I(1,0,0,0,0)
        m.data[j-1]=buf
        tail=None;cp=b''
        if light:
            cp=m.st('LightingChannels','LightingChannelContainer',m.boolean('bInitialized',True)+m.boolean('Static',True)+m.none)
            cp+=m.boolean('bForceDirectLightMap',True)
            tail=I(1,0,0,2,1)+m.uid('lm'+str(m.sun if hasattr(m,'sun') else 21))
            for _ in range(4):tail+=I(light)+F(gain,gain,gain)
            tail+=F(1,1,0,0)
        act=m.static(j,center,collision=bool(coll),unlit=not light,tail=tail,cp=cp,ap=m.boolean("bHidden",True) if not visible else b"")
        if light:m.adddep(act+1,light)
        return act
