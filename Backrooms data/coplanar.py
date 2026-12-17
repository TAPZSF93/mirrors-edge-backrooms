"""Trim competing wall, floor and trim faces before native mesh export.

Lighting is sampled against the intact scene. New edges interpolate the
original texture and lightmap UVs. Keep the old walkable triangles intact
so a cut in skirting or a thin sign cannot become a ledge.
"""
from collections import defaultdict
from surface import add,mul,cross
EPS=1e-5
DEPTH=.25  # cm, including sub-millimetre offsets rounded away by UE3
FULL=(0.,0.,1.,1.)

def strip(rects,p,q,a,b):
    parts=[]
    for x,y,X,Y in rects:
        l=max(x,p);r=min(X,a);t=max(y,q);u=min(Y,b)
        if l>=r-EPS or t>=u-EPS:
            parts.append((x,y,X,Y))
            continue
        if x+EPS<l:parts.append((x,y,l,Y))
        if r+EPS<X:parts.append((r,y,X,Y))
        if y+EPS<t:parts.append((l,y,r,t))
        if u+EPS<Y:parts.append((l,u,r,Y))
    return parts

def plane(f):
    i=next((k for k in range(3) if abs(f.u[k])>EPS),-1)
    j=next((k for k in range(3) if abs(f.v[k])>EPS),-1)
    if i<0 or j<0 or i==j:return
    n=3-i-j
    if abs(f.u[j])+abs(f.u[n])+abs(f.v[i])+abs(f.v[n])>EPS:return
    sign=1 if cross(f.u,f.v)[n]>0 else -1
    a,b=(i,j) if i<j else (j,i)
    x=f.o[a];X=x+f.u[a]+f.v[a]
    y=f.o[b];Y=y+f.u[b]+f.v[b]
    return n*2+(sign<0),sign*f.o[n],i,j,(min(x,X),min(y,Y),max(x,X),max(y,Y))

def mask(s):
    if hasattr(s,'trim_count'):return
    lookup=defaultdict(list);seen={};s.trim_count=0;s.fitted=0
    planes={}
    decals={id(f) for _,_,f in s.decals}
    allfaces=s.faces+[f for _,_,f in s.decals]
    for k,f in enumerate(allfaces):
        info=plane(f)
        if not info:
            # Remove any identical, same-facing duplicate, even on a slope.
            pts=(f.o,add(f.o,f.u),add(add(f.o,f.u),f.v),add(f.o,f.v))
            pts=tuple(tuple(round(v,4) for v in pt) for pt in pts)
            t=pts.index(min(pts));key=f.group,pts[t:]+pts[:t]
            if key in seen:
                f.trim=()
                s.trim_count+=1
            seen[key]=k
            continue
        normal,z,i,j,rect=info
        x,y,X,Y=rect
        planes[k]=(f,i,j,rect)
        # At equal depth give details precedence and keep broad continuous
        # runs of the same finish together. Group switches retain both states.
        lookup[normal].append((-round(z,5),f.group in ('partition','after'),id(f) not in decals,f.solid,-(X-x)*(Y-y),k))
    for normal,rows in lookup.items():
        # Spatial bins avoid comparing each piece of cove base with the whole
        # building. Only faces in front of the current one may mask it.
        bins=defaultdict(list)
        for z,_,_,_,_,k in sorted(rows):
            f,i,j,bb=planes[k];x,y,X,Y=bb
            cells=[(a,b) for a in range(int(x//450),int(X//450)+1)
                         for b in range(int(y//450),int(Y//450)+1)]
            cuts=set();parts=None
            for cell in cells:
                here=bins[cell]
                if here and z-here[0][0]>=DEPTH:
                    here=bins[cell]=[e for e in here if z-e[0]<DEPTH]
                for w,p,q,P,Q,index in here:
                    if x>=P-EPS or y>=Q-EPS or p>=X-EPS or q>=Y-EPS or (index,p,q,P,Q) in cuts:continue
                    # A disappearing partition and the post-exit sign are
                    # optional overlays, never punch holes behind either.
                    g=allfaces[index]
                    if g.group in ('partition','after') and g.group!=f.group:continue
                    cuts.add((index,p,q,P,Q))
                    parts=strip([bb] if parts is None else parts,p,q,P,Q)
                    s.trim_count+=1
                    if not parts:break
                if parts==[]:break
            if parts is None:parts=[bb]
            else:
                def normalized(a,b,A,B):
                    if i>j:a,b,A,B=b,a,B,A
                    u=(a-f.o[i])/f.u[i];U=(A-f.o[i])/f.u[i]
                    v=(b-f.o[j])/f.v[j];V=(B-f.o[j])/f.v[j]
                    return min(u,U),min(v,V),max(u,U),max(v,V)
                f.trim=tuple(normalized(*p) for p in parts)
                s.fitted+=1
            for p,q,P,Q in parts:
                for cell in cells:bins[cell].append((z,p,q,P,Q,k))
    from polytrim import projected_mask
    projected_mask(s,allfaces,planes,DEPTH)

def slice_uv(t,r):
    a,b,A,B=t;x,y,X,Y=r
    return a+(A-a)*x,b+(B-b)*y,a+(A-a)*X,b+(B-b)*Y

def slice_face(f,r):
    a,b,A,B=r
    return add(f.o,add(mul(f.u,a),mul(f.v,b))),mul(f.u,A-a),mul(f.v,B-b)

def lay(mesh,mat,f,lm,solid):
    if f.fragments is not None:
        from polytrim import send
        return send(mesh,mat,f,lm,solid)
    if f.trim is None:
        mesh.quad(mat,f.o,f.u,f.v,f.uv,lm,solid)
    else:
        if solid:mesh.hulls.append((mat,f.o,f.u,f.v))
        for r in f.trim:
            o,u,v=slice_face(f,r)
            mesh.quad(mat,o,u,v,slice_uv(f.uv,r),slice_uv(lm,r),False)
