"""Optional annexes, placed on unobstructed outer bays of the generated floor."""
from wings import *
def reserve(layouts,seed):
    r=random.Random(seed^730201)
    l0,l1,l2=layouts
    room=r.randint(3,l0.w-4)
    # Use formerly blank perimeter walls. Never consume a route or a shortcut.
    l0.bays=[room]
    l1.bays=[r.randint(2,4),l1.w-r.randint(2,4)]
    l2.bays=[]
    for layout in layouts:
        for i in layout.bays:
            edge=('y',i,0)
            assert edge in layout.borders
            layout.borders.remove(edge)
            layout.gaps[edge]=Gap(186,0,'annex')
def tube(s,a,b,r,mat='Iron',facets=8):
    d=unit(sub(b,a))
    up=(0,1,0) if abs(d[2])>.9 else (0,0,1)
    u=unit(cross(up,d));v=cross(d,u)
    def pt(k):
        angle=k*math.tau/facets
        return add(a,add(mul(u,r*math.cos(angle)),mul(v,r*math.sin(angle))))
    for i in range(facets):
        x=pt(i)
        s.quad(mat,x,sub(pt(i+1),x),sub(b,a),step=16)
def chair(s,x,y,z=0):
    # Red vinyl reception chair with a folded seat and dull chrome legs.
    def p(i,j,k):return (x+i,y+j,z+k)
    for u in (-1,1):
        for v in (-1,1):
            a=p(22*u,23*v,2);b=p(19.5*u,18*v,44)
            tube(s,a,b,1.32,'Nickel')
            s.box((*add(a,(-1.74,-1.74,-2)),*add(a,(1.74,1.74,1.74))),'Rubber',[*HD,UP],False,False,step=4)
        tube(s,p(19*u,-18,41),p(19*u,25,41),1.52,'Iron')
        tube(s,p(19*u,23,41),p(19*u,27,80),1.54,'Nickel')
        tube(s,p(18.5*u,24,49),p(19*u,23,36),1.52,'Iron')
    s.box((*p(-23,-21,41),*p(23,23,46)),'Oxblood',step=6)
    s.box((*p(-22.7,-20.7,45.95),*p(22.7,22.7,47.75)),'Oxblood',step=6)
    s.box((*p(-21.8,-19.9,47.7),*p(21.8,21.7,48.5)),'Oxblood',step=6)
    for j in (0,1):
        k=61+j*11
        s.box((*p(-23,22+j,k),*p(23,26+j,k+11.1)),'Oxblood',step=5)
    s.box((*p(-22.5,23,83),*p(22.5,27,84.8)),'Oxblood',step=5)
    for u in (-1,1):
        for h in (65,79):
            s.place(x+18.3*u,y+26.8,h,S,2.1,2.1,'Nickel',1.,step=2)

def waiting(s,w):
    """A single occupied-looking exception to the empty floor."""
    x=w.x+w.z.bays[0]*L+L//2;y=w.y
    H=288
    s.annex=(x,y)
    s.floor(x-600,y-2100,x+600,y)
    s.lid(x-600,y-2100,x+600,y,H)
    s.wall(x-635,y-2100,x-600,y-540,0,H,'Gold',ends=[E])
    s.wall(x+600,y-2100,x+635,y-540,0,H,'Gold',ends=[W])
    s.wall(x-600,y-2136,x+600,y-2100,0,H,'Gold',ends=[S])
    s.wall(x-600,y-540,x-109,y-34,0,H,'Gold',ends=[E,N])
    s.wall(x+109,y-540,x+600,y-34,0,H,'Gold',ends=[W,N])
    s.beam(x-109,y-540,x+109,y-34,222,H,'Paper')
    for d in (-1,1):
        s.place(x+d*101,y-34,111,N,16,222,'Gold',off=.06)
    s.wall(x-600,y-1140,x-75,y-1092,0,H,'Gold')
    s.column(x+371,y-840,128,127,h=H,mat='Gold')
    s.column(x+424,y-1854,93,156,h=H,mat='Gold')
    s.outlet(x-130,y-1092,S)
    s.outlet(x-600,y-1732,E)
    s.clock(x+27,y-2100,196,S,'Clock2',25)
    s.plaque(x-271,y-2100,88,S,69,66,'Vent','Iron',1.1,1)
    s.lamp(x-120,y-750,H,True,0)
    s.lamp(x+240,y-1470,H,True,.24,(1,.787,.35),'Fatigue')
    s.lamp(x+60,y-1770,H,True,.751,(1.,.872,.492),'Fluor')
    s.lamp(x-360,y-1710,H,True,0)
    s.vent(x-180,y-1350,H,'Vent')
    s.vent(x+360,y-1230,H,'Grate')
    s.vent(x+60,y-930,H,'Dark')
    s.light(x,y-282,213,.048,(1.,.573,.21),(-3,9),462)
    s.sound((x+27,y-2053,204),CLOCK,.365,.914)
    s.sound((x+137,y-1690,261),HUM,.355,.789)
    s.sound((x-403,y-1544,122),CREAK,.23,.825)
    chair(s,x+32,y-1619)
    s.mark('Vacant',x+40,y-835,0,-91,'Nine')
    s.mark('Inspection',x+351,y-1372,0,-148,'Zero')
    s.mark('WaitingRoom',x,y+171,0,-90,'Home')

def service(s,w):
    Lx,Rx=[w.x+i*L+L//2 for i in w.z.bays]
    x=Lx;X=Rx;y=w.y
    a=x-156;b=X+156;H=412
    s.substation=(x,X,y)
    s.group='mains'
    # The service run is physically continuous. It cuts between two distant parts of Records.
    s.floor(a,y-2020,b,y,0,'Cloud')
    s.lid(a,y-2020,b,y,H,'Siding')
    s.wall(a-38,y-2020,a,y-34,0,H,'Cloud',ends=[E],foot='Iron')
    s.wall(b,y-2020,b+38,y-34,0,H,'Cloud',ends=[W],foot='Iron')
    s.wall(a,y-2058,b,y-2020,0,H,'Siding',ends=[S],foot='Iron')
    s.wall(x+156,y-1120,X-156,y-34,0,H,'Cloud',ends=[E,W,N],foot='Iron')
    for xx in (x,X):
        s.wall(xx-156,y-72,xx-93,y-34,0,H,'Cloud',ends=[N,E],foot='Iron')
        s.wall(xx+93,y-72,xx+156,y-34,0,H,'Cloud',ends=[N,W],foot='Iron')
        s.beam(xx-156,y-73,xx+156,y-34,220,H,'Cloud')
        s.beam(xx-156,y-1120,xx+156,y-73,259,H,'Siding')
        for d in (-1,1):
            s.box((xx+d*111-3.6,y-1120,247,xx+d*111+3.6,y-73,255),'Iron',solid=False)
        for k in [330,810]:
            s.lamp(xx,y-k,259,False,.238,COLD,'Neon')
        s.sound((xx,y-714,225),DUCT2,.201,.873)
        s.vent(xx+60,y-597,259)
        s.plaque(xx-156,y-721,163,E,56,87,'Louvre','Nickel',4.7,2)
    n=(X-x)//L
    for j in range(n+1):
        cx=x+j*L
        if j not in (0,n):
            s.column(cx,y-1845,57,100,h=H,mat='Cloud',foot='Iron')
            s.beam(cx-27,y-2020,cx+27,y-1120,343,H,'Cloud')
            s.plaque(cx,y-1795,145,S,21,32,'Inspect','Iron',2,.2)
            if j%2:s.plaque(cx,y-1120,143,N,248,149,'Louvre','Nickel',5,4)
            else:
                s.block(cx,y-1120,158,N,147,192,14,'Iron')
                for n0 in (-1,1):
                    s.block(cx+n0*35,y-1120,158,N,66,181,4,'Nickel',14)
                    s.place(cx+n0*35,y-1120,218,N,58,38,'Louvre',19.8)
                    s.place(cx+n0*16,y-1120,131,N,7,18,'Black',19.8)
        if j<n:
            s.lamp(cx+210,y-1530,H,True,.62,COLD,'Neon',size=1.4)
        # An independent red standby rail stays active after the local breakers open.
        s.group=''
        s.block(cx,y-2020,237,S,159,23,5,'Iron')
        s.place(cx,y-2020,237,S,147,14,'Emergency',7)
        s.light(cx,y-1938,251,.922,(1,.028,.004),(-11,18),859)
        s.group='mains'
    for dz in [280,306]:
        for yy,mat in [(y-1771,'Oxblood'),(y-1280,'Nickel')]:
            tube(s,(a,yy,dz),(b,yy,dz),6.2,mat)
        for xx in range(x+210,X,L):
            s.box((xx-2,y-1782,dz-8.5,xx+2,y-1761,H),'Iron',solid=False,cast=False,step=38)
            s.box((xx-2,y-1291,dz-8.5,xx+2,y-1270,H),'Iron',solid=False,cast=False,step=38)
    s.sound((x+620,y-1250,150),ELECTRIC,.34,.76)
    s.sound((X-512,y-1250,150),ELECTRIC,.362,.813)
    s.sound(((x+X)/2,y-1768,244),PIPE2,.342,.693,'pipes')
    s.group=''
    s.mark('Breaker',x+36,y-1451,0,0,'Minus')
    s.mark('Utility',X-12,y-1511,0,179,'Equals')
