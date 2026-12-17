"""Small writer for the Windows Mirror's Edge 536/43 level format.
All objects are created afresh. External resources are by object path only.
"""
import hashlib,struct,uuid,collections
from pathlib import Path

def P(fmt,*vs): return struct.pack('<'+fmt,*vs)
def I(*x): return struct.pack('<%di'%len(x),*x)
def F(*x): return struct.pack('<%df'%len(x),*x)
def S(x):
    if not x:return I(0)
    b=x.encode('ascii')+b'\0'
    return I(len(b))+b
def A(xs):return I(len(xs),*xs)
def vec(v):return F(*v)

class MAP:
    def __init__(self, seed=0):
        self.seed=seed
        self.nms={};self.imp={};self.imports=[];self.exports=[];self.data=[];self.deps=[];self.cmps=[];self.patches=[]
        self.actors=[];self.sequences=[]
        self.none=self.name('None')
        self.world=self.make('World','TheWorld')
        self.lev=self.make('Level','PersistentLevel',self.world)
        self.nav=[]
        self.model=self.empty_model('Model',self.lev)
        self.info=self.actor('WorldInfo',None)
        self.builder=self.actor('Brush',None,flags=0x2340001)
        bm=self.empty_model('Brush',0)
        c=self.component(self.builder,'BrushComponent','BrushComponent0',self.obj('Brush',bm),I(0),flags=0x40001)
        self.complete(self.builder,self.obj('Brush',bm)+self.obj('BrushComponent',c)+self.obj('CollisionComponent',c))
    def uid(self,s):
        return hashlib.md5(('BZ.01.%s.%s'%(self.seed,s)).encode('ascii')).digest()
    def name(self,x,num=0):
        if isinstance(x,tuple):x,num=x
        return I(self.nms.setdefault(x,len(self.nms)),num)
    def link(self,pkg,cls,outer,n):
        key=(pkg,cls,outer,n)
        if key not in self.imp:
            self.imports.append(self.name(pkg)+self.name(cls)+I(outer)+self.name(n))
            self.imp[key]=-len(self.imports)
        return self.imp[key]
    def asset(self,cls,path,lib='Engine'):
        toks=path.split('.')
        o=0
        for tok in toks[:-1]:o=self.link('Core','Package',o,tok)
        return self.link(lib,cls,o,toks[-1])
    def make(self,cls,n,outer=0,archetype=0,flags=0x70001):
        pkg='TdGame' if cls.startswith('Td') else 'Engine'
        idx=self.asset('Class',pkg+'.'+cls,'Core')
        j=len(self.exports)+1
        if not n:n=(cls,j)
        self.exports.append((cls,pkg,idx,outer,self.name(n),archetype,flags))
        self.data.append(b'')
        self.deps.append({})
        self.cmps.append([])
        self.patches.append([])
        if archetype:self.adddep(j,archetype)
        return j
    def adddep(self,j,ref):
        while ref:
            self.deps[j-1][ref]=1
            if ref>0:break
            ref=struct.unpack_from('<i',self.imports[-ref-1],16)[0]
    def set(self,j,props=b'',extra=b'',prefix=None):
        if prefix is None:prefix=I(-1)
        self.data[j-1]=prefix+props+self.none+extra
    def tag(self,n,t,raw,sub=None,ix=0):
        return self.name(n)+self.name(t+'Property')+I(0 if t=='Bool' else len(raw),ix)+(self.name(sub) if sub else b'')+raw
    def obj(self,n,j):return self.tag(n,'Object',I(j))
    def boolean(self,n,v):return self.tag(n,'Bool',I(int(v)))
    def flt(self,n,x):return self.tag(n,'Float',F(x))
    def integer(self,n,x):return self.tag(n,'Int',I(x))
    def string(self,n,s):return self.tag(n,'Str',S(s))
    def ident(self,n,s):return self.tag(n,'Name',self.name(s))
    def enum(self,n,s):return self.tag(n,'Byte',self.name(s))
    def st(self,n,t,d,ix=0):return self.tag(n,'Struct',d,t,ix)
    def point(self,n,loc,ix=0):return self.st(n,'Vector',vec(loc),ix)
    def guid(self,n,key):return self.st(n,'Guid',self.uid(key))
    def arr(self,n,items):return self.tag(n,'Array',I(len(items))+b''.join(items))
    def refs(self,n,refs):return self.tag(n,'Array',A(refs))
    def empty_model(self,n,outer):
        j=self.make('Model',(n,1 if outer else 0),outer)
        p=self.make('Polys',None,0)
        self.set(p,extra=I(0,0,p));self.adddep(p,p)
        self.set(j,extra=I(0,0,0,0,0,0,0,12,0,12,0,64,0,j,0,24,0,4,0,p,4,0,4,0,1,0,4,0,16,0,0,36,0))
        self.adddep(j,j);self.adddep(j,p)
        return j
    def actor(self,cls,n=None,flags=0x2070001):
        j=self.make(cls,n,self.lev,flags=flags);self.actors.append(j);return j
    def complete(self,j,props=b'',loc=None,yaw=None,tag=None,extra=b'',pitch=0):
        cls,pkg,idx=self.exports[j-1][:3]
        props+=self.ident('Tag',tag or cls)
        if loc is not None:props+=self.point('Location',loc)
        if yaw is not None or pitch:props+=self.st('Rotation','Rotator',I(pitch,yaw or 0,0))
        self.set(j,props,extra,I(idx,idx,-1,-1,-1,0,-1,-1))
    def component(self,actor,cls,slot,props=b'',tail=b'',flags=0x70001,inherited=False,plain=False):
        ac,pkg,aid=self.exports[actor-1][:3]
        parent=self.asset(ac,pkg+'.Default__'+ac,pkg)
        arch=self.link('Engine',cls,parent,slot)
        j=self.make(cls,None,actor,arch,flags)
        if not plain:self.cmps[actor-1].append((self.name(slot),j-1))
        self.adddep(actor,j)
        self.set(j,props,tail,I(-1) if plain else I(aid if inherited else 0,-1))
        return j
    def player(self,loc=(0,0,0),yaw=0):
        st=self.actor('TdPlayerStart','Start')
        cp=self.actor('TdCheckpoint','Arrival')
        self.nav.extend([st,cp])
        for j in (st,cp):
            sp=j==st
            key='PlayerStartTextureResources' if sp else 'CheckpointTextureResources'
            res=self.component(j,'RequestedTextureResources',key+'Object',plain=True,tail=I(0))
            cyl=self.component(j,'CylinderComponent','CollisionCylinder',inherited=True)
            props=self.obj(key,res)+self.obj('CylinderComponent',cyl)+self.obj('CollisionComponent',cyl)
            if sp:
                sph=self.component(j,'DrawSphereComponent','SpawnRadiusSphere',inherited=True)
                props+=self.obj('SphereRenderComponent',sph)+self.obj('nextNavigationPoint',cp)+self.boolean('bPrimaryStart',True)
                self.adddep(j,cp)
            else:
                props+=self.boolean('DefaultCheckpoint',True)+self.string('CheckpointName','Arrival')
            for slot,k in [('Sprite','GoodSprite'),('Sprite2','BadSprite')]:
                cc=self.component(j,'SpriteComponent',slot,flags=0x40001,inherited=True)
                props+=self.obj(k,cc)
                if sp and slot=='Sprite':props+=self.obj('GenericSprite',cc)
            props+=self.guid('NavGuid','nav'+str(j))+self.integer('NetworkID',65537)
            self.complete(j,props,(loc[0],loc[1],loc[2]+(96 if sp else 52)),yaw,extra=I(-1)+self.none+I(0))
    def sky(self,color=(255,248,208),intensity=.4):
        j=self.actor('SkyLight')
        p=self.flt('Brightness',intensity)+self.st('LightColor','Color',bytes((*color[::-1],255)))
        p+=self.flt('LowerBrightness',intensity*.55)+self.st('LowerColor','Color',bytes((*color[::-1],255)))
        p+=self.guid('LightGuid','lamp'+str(j))+self.guid('LightmapGuid','lm'+str(j))
        c=self.component(j,'SkyLightComponent','SkyLightComponent0',p,I(0,0),inherited=True)
        self.complete(j,self.obj('LightComponent',c),(0,0,180))
    def static(self,mesh,loc,scale=(1,1,1),mats=(),collision=True,unlit=True,yaw=0,hidden=False,tail=None,cp=b'',ap=b'',pitch=0,roll=0):
        j=self.actor('StaticMeshActor')
        if type(mesh)==str:mesh=self.asset('StaticMesh',mesh)
        p=self.obj('StaticMesh',mesh)+cp
        if mats:p+=self.refs('Materials',mats)
        if unlit:p+=self.boolean('CastShadow',False)+self.boolean('bAcceptsLights',False)
        if hidden:p+=self.boolean('HiddenGame',True)
        if not collision:
            for k in ['CollideActors','BlockActors','BlockZeroExtent','BlockNonZeroExtent','BlockRigidBody']:p+=self.boolean(k,False)
        c=self.component(j,'StaticMeshComponent','StaticMeshComponent0',p,I(1,0,0,0) if tail==None else tail)
        self.adddep(c,mesh)
        for m in mats:self.adddep(c,m)
        p=self.obj('StaticMeshComponent',c)+self.obj('CollisionComponent',c)+ap
        if not collision:p+=self.boolean('bCollideActors',False)
        if scale!=(1,1,1):p+=self.point('DrawScale3D',scale)
        if roll:
            p+=self.st('Rotation','Rotator',I(pitch,yaw or 0,roll))
            self.complete(j,p,loc)
        else:self.complete(j,p,loc,yaw,pitch=pitch)
        return j
    def texture(self,n,mips,fmt='PF_A8R8G8B8',srgb=True,light=False,address='TA_Wrap',group=None):
        j=self.make('LightMapTexture2D' if light else 'Texture2D',n,flags=0x70004)
        x,y=mips[0][:2]
        props=self.integer('SizeX',x)+self.integer('SizeY',y)+self.enum('Format',fmt)+self.integer('MipTailBaseIdx',len(mips)-1)
        props+=self.boolean('SRGB',srgb)+self.boolean('NeverStream',True)
        if address!='TA_Wrap':props+=self.enum('AddressX',address)+self.enum('AddressY',address)
        if group:props+=self.enum('LODGroup',group)
        head=I(-1)+props+self.none
        data=bytearray(head)
        def bulk(b):
            data.extend(I(0,len(b),len(b),0))
            self.patches[j-1].append(len(data)-4)
            data.extend(b)
        bulk(b'');data.extend(I(len(mips)))
        for w,h,raw in mips:
            bulk(raw);data.extend(I(w,h))
        self.data[j-1]=data
        return j
    def mic(self,n,tex,param='Texture',parent='EngineMaterials.EmissiveTexturedMaterial',guid=bytes.fromhex('2f819d1bfcde4048bb0dfdaea717f761'),extra=b''):
        j=self.make('MaterialInstanceConstant',n,flags=0x70004)
        par=self.asset('Material',parent)
        item=self.ident('ParameterName',param)+self.obj('ParameterValue',tex)+self.st('ExpressionGUID','Guid',guid)+self.none
        self.set(j,self.arr('TextureParameterValues',[item])+self.obj('Parent',par)+extra)
        self.adddep(j,par);self.adddep(j,tex)
        return j
    def finish(self,settings=b''):
        pp=self.st('Curves','CurveInfo',b''.join(self.point('Ms',(1,1,1),i) for i in range(16))+self.none)+self.none
        self.complete(self.info,self.boolean('bPathsRebuilt',True)+self.st('DefaultPostProcessSettings','PostProcessSettings',pp)+settings)
        self.set(self.world,extra=I(self.lev)+ (I(0,0,0,0,0,0)+F(10000))*4+I(0,0))
        self.adddep(self.world,self.lev)
        level=I(self.lev)+A(self.actors)+S('unreal')+S('')+S('TdMainMenu')+I(0,0,7777,1)
        level+=I(self.model,0)+A(self.sequences)+I(0,1,0,0,0,0,0,34078735,34078735,0,self.nav[0],self.nav[-1],0,0,0)
        self.set(self.lev,extra=level)
        for i in [self.lev,*self.actors,self.model,*self.sequences]:self.adddep(self.lev,i)
        assert all(self.data)
        return self.serialize()
    def serialize(self):
        names=b''.join(S(n)+I(0,0x70010) for n in self.nms)
        imports=b''.join(self.imports)
        deps=b''.join(A(list(d)) for d in self.deps)
        ec=len(self.exports);nc=len(self.nms);ic=len(self.imports)
        no=109;io=no+len(names);eo=io+len(imports);dep=eo+72*ec+12*sum(map(len,self.cmps));start=dep+len(deps)
        h=P('IHHI',0x9e2a83c1,536,43,start)+S('None')+I(0x20001,nc,no,ec,eo,ic,io,dep)+self.uid('package')
        h+=I(1,ec,nc,ec,3716,0,0,0,struct.unpack('<i',self.uid('version')[:4])[0],0)
        assert len(h)==109
        records=bytearray();pos=start
        for e,comps,data,patches in zip(self.exports,self.cmps,self.data,self.patches):
            cls,pkg,idx,o,n,ar,flags=e
            records+=I(idx,0,o)+n+I(ar,0,flags,len(data),pos,len(comps))
            for name,i in comps:records+=name+I(i)
            records+=bytes(28)
            for off in patches:struct.pack_into('<i',data,off,pos+off+4)
            pos+=len(data)
        assert len(records)+eo==dep
        result=b''.join([h,names,imports,records,deps,*self.data])
        assert len(result)==pos
        return result
