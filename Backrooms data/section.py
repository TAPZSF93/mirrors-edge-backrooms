"""A cut through several floors of the same office. The unguarded edge
is continuous around the top, and each lower tier has its own way back."""
from interior import *
from threshold import stool,prop,soft
from annex import tube

def gallery(s,x,y):
    r=random.Random(s.seed*29909+793)
    floors=r.choice((4,5,6))
    zmin=-320*floors
    s.concourse=x,y
    s.storeys=floors+1
    X=x+3360;R=1260;H=r.choice((363,392,431))
    low=zmin-636
    s.lid(x,y-R,X,y+R,H)
    s.floor(x,y-R,X,y+R,low,'Black',step=34)
    from branches import concourse
    concourse(s,x,y,H,'Oat',42,low,'section')
    for a,d in ((x,E),(X-39,W)):
        s.wall(a,y-R,a+39,y-117,low,H-low,'Paper',False,[S,d])
        s.wall(a,y+117,a+39,y+R,low,H-low,'Paper',False,[N,d])
        s.wall(a,y-117,a+39,y+117,low,-low,'Paper',False,[d])
        s.floor(a,y-117,a+39,y+117)
        s.beam(a,y-117,a+39,y+117,231,H,'Paper')
    # A cut edge shows a carpet skin, exposed gap and soffit. Close the
    # backs of the cavities. None of the visible duct elements block play.
    def plate(a,b,A,B,z,face):
        m=['Iron']*4+['Carpet','Linen']
        box=(x+a,y+b,z-49,x+A,y+B,z)
        s.box(box,m,[UP,DOWN]+[d for d in HD if d!=face],step=16)
        if face is None:return
        if face<2:
            length=B-b;cx=x+(a if face==W else A);cy=y+(b+B)*.5
        else:
            length=A-a;cx=x+(a+A)*.5;cy=y+(b if face==N else B)
        def pt(k,h,off=0):
            return add((cx,cy,z+h),add(mul(RIGHT[face],k),mul(NORMAL[face],off)))
        s.place(cx,cy,z-24,face,length,46,'Black',off=-1.3,step=18,gain=.65)
        s.block(cx,cy,z-5,face,length,10,7,'Bone')
        s.block(cx,cy,z-47,face,length,5,7,'Iron')
        for k in range(73,round(length),187):
            p,q,_=pt(k-length/2,-22)
            s.block(p,q,z-27,face,5,35,6,'Nickel',off=1.1)
        start=-length/2+38;end=length/2-138
        tube(s,pt(start,-23,5),pt(end,-23,5),6.7,'Nickel',6)
        # A loop of cable or exposed hose appears just under a few bays.
        if r.randrange(3)!=0:
            h=r.choice((46,76,132))
            mid=r.choice((.24,.36,.62))*length-length/2
            mat=r.choice(('Black','Nickel','Iron'))
            thick=1.4 if mat=='Black' else 6.3
            curve=[pt(mid+81*math.cos(i*math.pi/8),-26-h*math.sin(i*math.pi/8),
                      13+24*math.sin(i*math.pi/8)) for i in range(9)]
            for m,n in zip(curve,curve[1:]):tube(s,m,n,thick,mat,6)
    def stairs(z,k):
        # Stair and its landing alternate across the void each storey.
        b=598 if k%2 else -830
        plate(682,b,1320,b+232,z,None)
        plate(2040,b,2678,b+232,z+320,None)
        for i in range(20):
            a=x+1320+i*36;h=z+16*(i+1)
            s.box((a,y+b,h-35,a+36,y+b+232,h),['Bone']*4+['Carpet','Linen'],step=14)
        s.structures.append((x+1320,y+b+116,z))
        s.light(x+1554,y+b+116,z+274,.39,WARM,(47,52),658)
    paper='P_Office.PaperStack_01.S_PaperStack_01'
    def cut_office(k,z):
        # Stagger torn-open office walls on the two wide end landings.
        # Even at a bare stud there is a clear 2.2 m strip at the edge.
        far=(k%3!=0)
        end=x+3321 if far else x+39
        sign=-1 if far else 1
        def part(left,right,offset,bottom,top,thick,mat):
            a,A=sorted((end+sign*left,end+sign*right))
            s.box((a,y+offset-thick,z+bottom,A,y+offset+thick,z+top),mat,step=15)
        side=-1 if (k+s.seed)%2 else 1
        center=side*(260 if k%2 else 368)
        part(0,144,center,0,271,10,'Paper')
        part(144,414,center,0,5,6,'Iron')
        part(144,414,center,263,271,6,'Iron')
        for a in (147,211,275,339,403):
            part(a,a+6,center,5,263,5,'Nickel')
        part(275,403,center,137,143,4,'Bone')
        if k in (1,4):
            # A reading lamp still plugged in where the desk has gone.
            a=end+sign*372
            b=y+center-side*82
            prop(s,'P_Office.OfficeAccessories_01.S_DesktopCrap_Lamp',(a,b,z),.99,side*38,False)
            prop(s,paper,(a+sign*61,b-side*7,z+.2),.77,61,False)
            s.light(a,b,z+69,.51,(1.,.534,.229),(14,13),289)
            soft(s,a+sign*7,b,z+78,.29,185,(255,176,91))
            s.outlet(end,b,E if not far else W,z+31)
        if k in (1,3,4):
            # One run of exposed pipe turns down and vanishes behind
            # the cut instead of duplicating an identical dangling cable.
            edge=x+(2678 if far else 682)
            pts=[(edge+sign*i,y+j,z+u) for i,j,u in
                 ((3,528,-26),(27,502,-26),(29,247,-26),(29,212,-58),
                  (29,152,-93),(29,-42,-93),(29,-88,-54),(18,-126,-24),(3,-182,-24))]
            for a,b in zip(pts,pts[1:]):
                tube(s,a,b,10,'Nickel',8)
            for j in (347,449):
                tube(s,(edge+sign*29,y+j,z-26),(edge+sign*29,y+j+6,z-26),11.6,'Iron',8)
    for k in range(floors+1):
        z=-k*320
        # Exact same slab edges as the plain well. Leave enough of each
        # ring uninterrupted to run around it in either direction.
        plate(39,-R,682,R,z,E)
        plate(2678,-R,3321,R,z,W)
        plate(682,-R,2678,-830,z,S)
        plate(682,830,2678,R,z,N)
        if k==0:continue
        stairs(z,k)
        cut_office(k,z)
        for side in (-1,1):
            q=y+R*side;d=N if side>0 else S
            for j in range(5):
                a=x+345+j*661
                # A few strips have been opened back to the studs. Gaps
                # between them and the cut edge are real walkable paths.
                if j%2!=(k+side)%2:
                    s.door(a,q,d,z,'Oak' if (j+k)%3 else 'Linen',number=False)
                elif (k+j)%3==0:s.plaque(a,q,z+148,d,119,59,'Louvre')
                else:s.outlet(a,q,d,z+41)
                if j<4 and (j+k+side)%3:
                    v,V=sorted((q,q-side*r.choice((127,187,226))))
                    s.wall(a+228,v,a+272,V,z,271,'Paper')
                watts=r.choice((.19,.32,.39,.462))
                s.lamp(a,q-side*214,z+271,False,watts,WARM if k%2 else WHITE,
                       'Fatigue' if watts<.24 else 'Fluor')
        for j in (0,1):
            xx=x+(39 if not j else 3321);d=E if not j else W
            v=y+r.choice((-548,0,548))
            if k==2 and j==0 and v==y-548:v=y
            s.door(xx,v,d,z,mat='Oak',number=False)
            if k==2 and j==0:
                s.door(xx,y-815,d,z,mat='Linen',width=71,high=163)
            for b in (-724,-11,683):
                s.lamp(xx+(241 if not j else -247),y+b,z+271,True,r.uniform(.28,.57),WARM)
            s.plaque(xx,y+(516 if v<=y else -681),z+154,d,51,23,'Unit')
        if k%2 and k!=3:
            stool(s,x+2757,y-427,z,.96,47)
            soft(s,x+2806,y-539,z+188,.357,381)
        elif k%2==0:
            prop(s,paper,(x+570,y+247,z+.1),.8,43,False)
            soft(s,x+433,y+235,z+176,.392,411)
        if k==2 or k==floors:
            # A lone round wall lamp at the far end, interrupting the grid.
            prop(s,'P_Lights.LightWallMounted_01.S_LightWallMounted_01',(X-39,y+362,z+169),1.6,180,False)
            s.light(X-87,y+362,z+169,.452,(1.,.632,.302),(-16,14),511)
        if k==floors:s.sound((x+1461,y+966,z+101),PIPES,.181,.776)
    for a in (580,2780):
        for b in (-915,915):
            s.column(x+a,y+b,57,51,zmin,H-zmin,'Oat')
    for sign in (-1,1):
        s.door(x+533,y+R*sign,N if sign>0 else S,0,'Oak',number=False)
        s.door(x+2174,y+R*sign,N if sign>0 else S,0,'Oak',number=False)
        s.outlet(x+1810,y+R*sign,N if sign>0 else S)
    # Top stair vanishes into intact tile. The opposite edge carries one
    # wooden chair, with nothing facing it on the other side.
    for i in range(math.ceil(H/15)):
        q=x+782+39*i
        h=(i+1)*15
        s.box((q,y-1026,h-34,q+39,y-850,h),['Bone']*4+['Carpet','Linen'])
    stool(s,x+2343,y+929,0,1.,-17)
    soft(s,x+2186,y+919,182,.246,382)
    for i in range(5):
        s.group='row'+str(i)
        u=x+341+668*i
        for j in range(-2,3):
            if j==-2 and i==2:continue
            s.lamp(u,y+488*j,H,True,.893,WARM if j!=-1 else WHITE,reach=1304)
        s.sound((u,y-227,H-37),HUM,.217,.812+.04*i)
    s.group=''
    s.sound((x+1632,y,-602),DUCT2,.217,.713)
    # A missed jump all the way down the centre returns to the near lip.
    s.resets.append(([((x+1680,y,zmin-375),1377)],(x+297,y,97),0))
    for name,a,b,z,angle,pitch in (
        ('Gallery',153,42,0,-3,-2773),('GalleryEnd',3097,-336,0,156,-2834),
        ('Overlook',605,-198,0,4,-5240),('Storeys',2745,516,0,204,-5529),
        ('Under',2842,-377,zmin,173,3995),('ReturnStair',1139,708,-320,1,1622),
        ('Below',597,-187,-640,18,-1764)):
        s.mark(name,x+a,y+b,z,angle)
        s.tilt[name]=pitch
    return X,y
