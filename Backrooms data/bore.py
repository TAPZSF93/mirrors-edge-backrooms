"""Through-holes in a wall. The reveal is real collidable architecture.
Axes 0 and 1 cut east/west and north/south. The height is relative to floor.
"""
from interior import math,add,sub,cross,mul
def ring(s,axis,p,q,z,thick,H,r,mat='Paper',lining='Linen',sill=0,cap=None):
    assert axis in (0,1) and r>=112 and H>=2*r+sill+8 and thick>0
    def at(d,u,v):
        return (p+d,q+u,z+v) if axis==0 else (q+u,p+d,z+v)
    centre=r+sill
    def panel(material,origin,a,b,inward,cast=True):
        if sum(k*h for k,h in zip(cross(a,b),inward))<0:a,b=b,a
        s.quad(material,origin,a,b,solid=cast,step=9)
    run=sub(at(thick,0,0),at(0,0,0))
    # Every facing strip shares both edges of its curved reveal. The
    # far ends of the strips are buried in the room's slab and ceiling.
    for j in range(48):
        a=math.pi*j/24;b=math.pi*(j+1)/24
        y,h=r*math.cos(a),centre+r*math.sin(a)
        Y,k=r*math.cos(b),centre+r*math.sin(b)
        f=at(0,y,h);u=sub(at(0,Y,k),f)
        towards=sub(at(0,0,centre),f)
        if cap: # A slightly recessed, lit throat.
            for d,depth,finish in ((0,6,cap),(6,thick-12,lining),(thick-6,6,cap)):
                panel(finish,at(d,y,h),mul(run,depth/thick),u,towards)
        else:panel(lining,f,run,u,towards)
        v=(0,0,H-min(h,k)+.1 if j<24 else -max(h,k)-.1)
        panel(mat,f,u,v,mul(run,-1))
        panel(mat,add(f,run),u,v,run)
        lower,upper=(max(h,k),H) if j<24 else (0,min(h,k))
        if upper-lower>.2:
            s.box((*at(0,min(y,Y),lower),*at(thick,max(y,Y),upper)),mat,(),solid=False)
    # Nearly flat bottom chord so a standing capsule can run through the
    # opening. The threshold doubles as the landing for a high aperture.
    half=math.sqrt(2*r*10.5-10.5**2)
    s.box((*at(0,-half,-2),*at(thick,half,sill+10.5)),lining,faces=[axis*2,axis*2+1,4])
def through(c,x,t,offset,r,lip=0,lining='Linen',mat=None):
    finish=mat or c.wallmat
    c.wall(x,-c.R,x+t,offset-r,mat=finish,ends=[0,1])
    c.wall(x,offset+r,x+t,c.R,mat=finish,ends=[0,1])
    ring(c.s,0,*c.at(x,offset),t,c.H,r,finish,lining,lip,'Bone')
