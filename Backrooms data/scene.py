"""Mirror's Edge: Backrooms | surface construction, baked illumination and native actor export."""
import os, itertools, time, subprocess, zipfile, io, random
from dataclasses import dataclass
from collections import defaultdict
from surface import *
from kismet import Logic, fog
from palette import types

base=Path(__file__).resolve().parent
def yaw(a):return int(round(a*65536/360))%65536
def view(x,y,floor=0,degrees=0):
    return ((x,y,floor),yaw(degrees))
def pixels(raw):
    w,h=struct.unpack_from('<ii',raw)
    p=8
    while True:
        q=p+w*h*4
        assert q<=len(raw) and w>=1 and h>=1
        yield w,h,memoryview(raw)[p:q]
        if w==h==1:break
        p=q;w=max(1,w//2);h=max(1,h//2)
    assert len(raw)==q
def power(v):return 1<<max(0,int(math.ceil(v)-1)).bit_length()
@dataclass(slots=True)
class Face:
    mat:str
    o:tuple
    u:tuple
    v:tuple
    uv:tuple
    solid:bool
    group:str
    gain:float
    w:int=1
    h:int=1
    offset:int=0
    x:int=0
    y:int=0
    trim:tuple=None
    fragments:tuple=None
    off_only:bool=False
    def pack(self):
        return P('13f2i',*self.o,*self.u,*self.v,*types[self.mat][2],self.gain,self.w,self.h)
    def center(self):
        return add(self.o,mul(add(self.u,self.v),.5))
class Atlas:
    PAD=2
    def __init__(self,edge=2048):
        self.edge=edge
        self.rows=[]
        self.h=0;self.w=0
        self.data=[]
    def insert(self,f):
        w,h=f.w+2*self.PAD,f.h+2*self.PAD
        if max(w,h)>self.edge:raise ValueError('Oversize lightmap patch')
        for r in reversed(self.rows):
            if self.edge-r[0]>=w and r[2]>=h and r[2]<=h*1.8:break
        else:
            if self.h+h>self.edge:return False
            r=[0,self.h,h];self.rows.append(r)
            self.h+=h
        f.x=r[0]+self.PAD;f.y=r[1]+self.PAD
        r[0]+=w;self.w=max(self.w,r[0])
        self.data.append(f)
        return True
    def render(self,buf):
        W=power(self.w);H=power(self.h)
        dst=bytearray((24,32,36,255))*(H*W)
        p=self.PAD
        for a in self.data:
            x,y,w,h=a.x,a.y,a.w,a.h
            start=a.offset*4
            for row in range(h):
                ix=start+row*w*4
                strip=buf[ix:ix+w*4].tobytes()
                padded=strip[:4]*p+strip+strip[-4:]*p
                for j in range(-p if not row else 0,p+1 if row==h-1 else 1):
                    at=((y+row+j)*W+x-p)*4
                    dst[at:at+len(padded)]=padded
        return [(W,H,dst)]
    def uv(self,a):
        w=power(self.w);h=power(self.h)
        return a.x/w,a.y/h,(a.x+a.w)/w,(a.y+a.h)/h
def auto_uv(mat,o,u,v):
    w,h=types[mat][:2]
    if not w:return 0,0,1,1
    if abs(sum(a*b for a,b in zip(u,v)))>1e-5:
        # Map the angled strips right across a vertical wall using the
        # same world directions as sides(). Otherwise each strip starts
        # its own copy of the pattern and the plaster appears to shimmer.
        a,b,z=unit(cross(u,v))
        if abs(z)<1e-6 and min(abs(a),abs(b))<1e-6:
            x=((b*o[0]-a*o[1])/w)%1
            y=(-o[2]/h)%1
            return tuple(k for d in ((0,0,0),u,add(u,v),v)
                         for k in (x+(b*d[0]-a*d[1])/w,y-d[2]/h))
    def axisuv(d,scale):
        k=max(range(3),key=lambda i:abs(d[i]))
        t=o[k]/scale*(1 if d[k]>0 else -1)
        return t%1,t%1+math.hypot(*d)/scale
    x,X=axisuv(u,w);y,Y=axisuv(v,h)
    if mat=='Skirt':y,Y=0,1
    return x,y,X,Y

class Scene:
    def __init__(self,seed,step=13,quality=1):
        self.seed=seed; self.rng=random.Random(seed^0x61f3)
        self.boxes=[];self.faces=[];self.lights=[];self.decals=[];self.sounds=[]
        self.step=step;self.quality=quality
        self.group='';self.gain=1.
        self.circuits=defaultdict(lambda:[[],[]])
        self.spots={};self.binds={};self.speakers=defaultdict(list)
        self.player=view(0,0)
        self.density=.000058
        self.time=time.perf_counter()
        self.last=self.time
        self.built=[]
        self.solid=[]
        self.props=[];self.doors=[];self.pits=[];self.fill=[];self.tilt={}
        self.swings=[];self.crossings=[]
        self.lobby=0
    def report(self,*parts):
        now=time.perf_counter()
        print(f'[{now-self.time:5.1f}s]',*parts,flush=True)
        self.last=now
    def box(self,bb,mat='Paper',faces=(0,1,2,3,4,5),solid=True,cast=True,step=None,gain=1,uv=None):
        assert all(bb[i]<bb[i+3] for i in (0,1,2)),bb
        if solid:self.solid.append(bb)
        ids=[]
        for i,(o,u,v) in enumerate(sides(bb)):
            key=mat[i] if isinstance(mat,(tuple,list)) else mat
            if not key or i not in faces:
                ids.append(-1);continue
            ids.append(self.quad(key,o,u,v,uv,solid,step,gain))
        if cast:self.boxes.append((*bb,*ids))
    def quad(self,mat,o,u,v,uv=None,solid=False,step=None,gain=1):
        density=step or self.step
        if types[mat][3]=='emit':return self.emit(mat,o,u,v,uv)
        f=Face(mat,o,u,v,uv or auto_uv(mat,o,u,v),solid,self.group,self.gain*gain)
        f.w=max(1,math.ceil(math.hypot(*u)/density))
        f.h=max(1,math.ceil(math.hypot(*v)/density))
        n=len(self.faces);self.faces.append(f);return n
    def emit(self,mat,o,u,v,uv=None,kind=0):
        self.decals.append((self.group,kind,Face(mat,o,u,v,uv or (0,0,1,1),False,self.group,1)))
        return -1
    def light(self,x,y,z,power=.72,rgb=(1.,.957,.786),size=(30,60),reach=988,off=None):
        if off is None:off=0. if self.group else 1.
        self.lights.append((x,y,z,*mul(rgb,power),*size,reach,off))
    def sound(self,pos,cue,volume=.25,pitch=1.,group=None):
        self.sounds.append((pos,cue,volume,pitch,self.group if group is None else group))
    def mark(self,code,x,y,z=0,degrees=0,key=None):
        self.spots[code]=view(x,y,z,degrees)
        if key:self.binds[key]='ce '+code
    def write_light(self):
        total=0
        for f in self.faces:
            f.offset=total;total+=f.w*f.h
        req=[I(0x504d4c42,len(self.boxes),len(self.faces),len(self.lights),self.quality)]
        req.extend(P('6f6i',*a) for a in self.boxes)
        req.extend(P('10f',*l) for l in self.lights)
        req.extend(f.pack() for f in self.faces)
        self.report(len(self.faces),'surfaces,',len(self.boxes),'occluders,',len(self.lights),'sources,',total,'samples')
        raw=subprocess.run([str(base/'Bake.exe')],input=b''.join(req),stdout=subprocess.PIPE,check=True,creationflags=0x08000000,timeout=420)
        assert len(raw.stdout)==8*total,'No lightmap output'
        self.report('Light transport complete')
        v=memoryview(raw.stdout)
        return v[:4*total],v[4*total:]
    def material_keys(self,archive):
        keys={f.mat for f in self.faces}|{f.mat for _,_,f in self.decals}
        missing=keys.difference(archive.namelist())
        if missing:
            raise ValueError(f"Seed {self.seed:06d} needs missing textures in Finishes.dat: {', '.join(sorted(missing))}")
        return sorted(keys)
    def check_materials(self):
        with zipfile.ZipFile(base/'Finishes.dat') as archive:
            self.material_keys(archive)
    def finish(self,logic=None,debug=False,exposure=1.0):
        from coplanar import mask,lay,FULL
        mask(self)
        def reg(msh,light,circuit,kind):
            act=msh.write(m,light,exposure,visible=kind==0)
            if act and circuit:self.circuits[circuit][kind].append(act)
            return act
        m=self.m=MAP(self.seed)
        m.player(*self.player)
        m.sun=len(m.exports)+1
        m.sky((254,241,205),.325)
        if self.density:fog(m,(177,159,101),self.density,.122,160,7400)
        mats={}
        with zipfile.ZipFile(base/'Finishes.dat') as archive:
            for k in self.material_keys(archive):
                phys=types[k][3]
                tex=m.texture('T_'+k,list(pixels(archive.read(k))))
                mats[k]=m.mic('MI_'+k,tex) if phys=='emit' else diffuse(m,k,tex,phys)
        self.mats=mats
        self.report(len(mats),'materials')
        buf=self.write_light()
        groups=defaultdict(list)
        for f in self.faces:groups[bool(f.group)].append(f)
        maps=0;count=0
        for dynamic,groupFaces in groups.items():
            pages=[]
            for f in sorted(groupFaces,key=lambda f:(f.h,f.w),reverse=True):
                if not any(a.insert(f) for a in pages):
                    a=Atlas(2048 if not dynamic else 1024);pages.append(a);a.insert(f)
            for page in pages:
                for kind in range(1+int(dynamic)):
                    mip=page.render(buf[kind])
                    lm=lightmap(m,'Bounce'+str(maps),mip)
                    maps+=1;count+=len(mip[0][-1])
                    batches=defaultdict(list)
                    for f in page.data:
                        x,y,z=f.center()
                        k=(f.group,int(x//2500),int(y//2500),int(z//1200))
                        batches[k].append(f)
                    for (circuit,*_),lst in batches.items():
                        for i in range(0,len(lst),2700):
                            mesh=Mesh()
                            for f in lst[i:i+2700]:
                                if f.off_only and not kind:continue
                                lay(mesh,mats[f.mat],f,page.uv(f),f.solid and kind==0)
                            reg(mesh,lm,circuit,kind)
        emit=defaultdict(Mesh)
        for g,k,f in self.decals:
            x,y,z=f.center()
            mesh=emit[(g,k,int(x//2500),int(y//2500),int(z//1200))]
            lay(mesh,mats[f.mat],f,FULL,False)
        for (g,k,*_),mesh in emit.items():reg(mesh,None,g,k)
        self.report(maps,'lightmaps',round(count/1048576,2),'MiB')
        for pos,cue,volume,pitch,grp in self.sounds:
            self.speakers[grp].append(ambient(m,pos,cue,volume,pitch))
        g=self.g=Logic(m)
        if logic:logic(self,g)
        if debug:
            for name,(pos,look) in self.spots.items():
                g.console(name,[g.warp(add(pos,(0,0,96)),look,pitch=self.tilt.get(name,0))])
        g.end()
        data=m.finish()
        self.report(len(m.actors),'actors',len(m.exports),'exports',len(data),'bytes')
        return data
    def switch(self,group,active,sound=True):
        normal,dark=self.circuits[group]
        assert normal and dark,(group,normal,dark)
        actions=[self.g.toggle(normal,int(active),True),self.g.toggle(dark,int(not active),True)]
        if sound and self.speakers[group]:actions.append(self.g.toggle(self.speakers[group],int(not active)))
        return actions
    def probe(self,logic=None,exposure=1):
        import json
        dest=base/'probe'
        dest.mkdir(exist_ok=True)
        (dest/'BrLoft_p.me1').write_bytes(self.finish(logic,True,exposure))
        (dest/'testbinds.json').write_text(json.dumps(self.binds),encoding='ascii')
