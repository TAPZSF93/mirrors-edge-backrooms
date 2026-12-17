"""Projected subtraction for the small set of non-rectangular panels.
Work in the original panel's unit square to keep UVs and baked lighting
continuous. No cut is ever applied to the gameplay collision mesh.
"""
from collections import defaultdict
from math import floor
from surface import cross,unit,add,mul,sub
EPS=1.e-8
FACE=((0.,0.),(1.,0.),(1.,1.),(0.,1.))

def area(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def split(poly,a,b):
    # Interior of the cutter is to the left of each successive edge.
    keep=[];inside=[]
    p=poly[-1];d=area(a,b,p)
    for q in poly:
        e=area(a,b,q)
        if min(d,e)<-1.e-11 and max(d,e)>1.e-11:
            k=d/(d-e)
            r=(p[0]+k*(q[0]-p[0]),p[1]+k*(q[1]-p[1]))
            inside.append(r);keep.append(r)
        if e<=1.e-11:keep.append(q)
        if e>=-1.e-11:inside.append(q)
        p,d=q,e
    return inside,keep

def valid(poly):
    return len(poly)>=3 and any(abs(area(poly[0],poly[i],poly[i+1]))>1.e-10 for i in range(1,len(poly)-1))

def without(poly,mask):
    cur=poly;parts=[]
    for i,b in enumerate(mask):
        cur,remainder=split(cur,mask[i-1],b)
        if not valid(cur):return [poly]
        if valid(remainder):parts.append(remainder)
    return parts

def mapping(f,a,b):
    ux,uy=f.u[a],f.u[b];vx,vy=f.v[a],f.v[b]
    det=ux*vy-uy*vx
    def local(p):
        x,y=p[0]-f.o[a],p[1]-f.o[b]
        return ((x*vy-y*vx)/det,(y*ux-x*uy)/det)
    return local

def project(f,a,b,polygon):
    return tuple((f.o[a]+f.u[a]*x+f.v[a]*y,f.o[b]+f.u[b]*x+f.v[b]*y) for x,y in polygon)

def projected_mask(s,faces,axes,depth):
    oblique=[];wanted=set();bins=defaultdict(list)
    s.angled_cuts=0
    for i,f in enumerate(faces):
        if i in axes or f.trim==():continue
        n=tuple(round(v,7) for v in unit(cross(f.u,f.v)))
        k=max(range(3),key=lambda j:abs(n[j]))
        z=sum(x*y for x,y in zip(n,f.o))
        p=floor(z/depth)
        oblique.append((i,n,k,z,p))
        for group in (p-1,p,p+1):wanted.add((n,group))
    if not oblique:return
    # The upright panels have already been resolved by the rectangle pass.
    # Give them priority over the ends of fitted trim and skewed arch strips.
    for i,(f,a,b,rect) in axes.items():
        if f.trim==():continue
        k=3-a-b
        direction=1 if cross(f.u,f.v)[k]>0 else -1
        z=f.o[k]*direction
        n=tuple(direction*(j==k) for j in range(3));key=n,floor(z/depth)
        if key not in wanted:continue
        a,b=(k+1)%3,(k+2)%3
        for x,y,X,Y in f.trim or [(0.,0.,1.,1.)]:
            coords=project(f,a,b,((x,y),(X,y),(X,Y),(x,Y)))
            xs,ys=zip(*coords)
            bins[key].append((min(xs),min(ys),max(xs),max(ys),z,f.group,coords))
    for i,n,k,z,p in oblique:
        f=faces[i]
        a,b=(k+1)%3,(k+2)%3
        face=project(f,a,b,FACE)
        xs,ys=zip(*face)
        x,y,X,Y=min(xs),min(ys),max(xs),max(ys)
        pieces=[FACE]
        local=mapping(f,a,b)
        for bucket in (p-1,p,p+1):
            if not pieces:break
            for l,t,r,u,w,g,coords in bins.get((n,bucket),()):
                if l>=X-EPS or t>=Y-EPS or r<=x+EPS or u<=y+EPS or abs(w-z)>=depth:continue
                if g in ('partition','after') and g!=f.group:continue
                cutter=tuple(map(local,coords))
                if sum(area(cutter[0],cutter[j],cutter[j+1]) for j in range(1,len(cutter)-1))<0:cutter=cutter[::-1]
                pieces=[m for poly in pieces for m in without(poly,cutter)]
                if not pieces:break
        if pieces!=[FACE]:
            f.fragments=tuple((poly[0],poly[j],poly[j+1]) for poly in pieces for j in range(1,len(poly)-1)
                             if area(poly[0],poly[j],poly[j+1])>1.e-10)
            s.angled_cuts+=1
        for poly in pieces:
            projected=project(f,a,b,poly)
            bins[n,p].append((x,y,X,Y,z,f.group,projected))

def point(f,uv):
    return add(f.o,add(mul(f.u,uv[0]),mul(f.v,uv[1])))

def tex(coords,uv):
    u,v=uv
    if len(coords)==4:
        a,b,A,B=coords
        return a+(A-a)*u,b+(B-b)*v
    a,b,c,d,e,g,h,k=coords
    return (a+u*(c-a)+v*(h-a),b+u*(d-b)+v*(k-b))

def send(mesh,mat,f,lm,solid):
    if solid:mesh.hulls.append((mat,f.o,f.u,f.v))
    for tri in f.fragments:
        o,u,v=[point(f,p) for p in tri]
        texture=[tex(f.uv,p) for p in tri]
        light=[tex(lm,p) for p in tri]
        mesh.triangle(mat,o,sub(u,o),sub(v,o),texture,light)
