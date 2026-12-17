"""Offline print shop for Mirror's Edge: Backrooms. All finishes are synthesized here with periodic noise.
Run once when building the kit, not on the player's PC during play."""
from pathlib import Path
import os
from PIL import Image,ImageDraw,ImageFont
import numpy as np, math, io, zipfile
from palette import types

path=Path(__file__).resolve().parent
dest=path/'stock.zip'
out={}
def start(w,h=None):
    global W,H,X,Y
    W,H=w,h or w
    Y,X=np.indices((H,W),dtype='f')
    X=(X+.5)/W;Y=(Y+.5)/H
def fine():return rng.standard_normal((H,W),dtype='f')
def gau(r,radius):return np.exp(-np.square(r/radius))
def near(t):return abs((t+.5)%1-.5)
def n(a,b=None):
    b=b or a
    tex=rng.standard_normal((b,a),dtype='f')
    u=X*a;v=Y*b
    i=u.astype(int);j=v.astype(int)
    u-=i;v-=j
    u*=u*(3-2*u);v*=v*(3-2*v)
    return ((1-v)*((1-u)*tex[j,i]+u*tex[j,(i+1)%a])+v*((1-u)*tex[(j+1)%b,i]+u*tex[(j+1)%b,(i+1)%a]))
def color(rgb):
    return np.array(rgb,dtype='f')
def tone(l,a,b=None):
    return np.expand_dims(l,2)*color(a) if b is None else color(a)+(color(b)-color(a))*np.expand_dims(l,2)
def add(name,im):
    if not isinstance(im,Image.Image): im=Image.fromarray(np.clip(im+.5,0,255).astype('uint8'),'RGB')
    out[name]=im
def grad(x,xa,ya,xb,yb):return ya+np.clip((x-xa)/(xb-xa),0,1)*(yb-ya)
def strip(x,rows):return np.interp(x,[i[0] for i in rows],[i[1] for i in rows]).astype('f')
def finish(im):return Image.fromarray(np.clip(im+.5,0,255).astype('uint8'),'RGB')
def tx():
    # Four 54 cm rolls, 23 small courses of chain stitch per wall.
    global rng
    rng=np.random.default_rng(643)
    start(1024,1024)
    warp=n(35,18)*.005+n(11,8)*.016+fine()*.008
    u=X*16+warp
    v=Y*24+n(22,14)*.008+n(6,5)*.018
    r=near(u)*2
    z=v+.36*r
    emboss=near(z)
    motif=16*gau(emboss,.085)+9*gau(near(z-.135),.031)-6*gau(near(z+.094),.033)
    motif+=4.7*gau(near(z-.43),.12)+4*gau(near(u),.033)
    motif+=3.7*np.cos(u*math.tau)+2*np.cos((z+.4*r)*math.tau)
    # Slightly misaligned rolls, sun damage, fibrous horizontal ground, slubby vertical weft.
    fade=n(5,2)*4.5+n(16,5)*3+n(41,10)*1.1+n(120,95)*.9+fine()*3
    corr=1.7*n(420,18)+1.25*n(194,6)+1.2*n(12,468)+.8*fine()
    seam=X*4+.004*n(4,12)
    joints=17*gau(near(seam),.004)-10*gau(near(seam-.005),.005)+4*np.sin(np.floor(seam)*12)
    bloom=n(8,6)+n(24)*.33+n(128)*.19+n(82,11)*.28+fine()*.11
    damp=np.clip(.074*(bloom-1.0),0,.125)
    yellow=n(7,3)*2.45+1.18*n(125,31)
    shadow=fade+corr-joints+(motif-2.8)*(1+.13*n(12)-damp)
    for name,base,shade in [('Paper',(201,182,104),(72,73,61)),('Gold',(186,154,75),(90,80,35)),('Oat',(208,199,158),(77,70,62))]:
        add(name,color(base)+tone(shadow*.94,(1,.989,.9))-tone(damp,shade)+tone(yellow,(.32,.23,-1)))
    start(1024)
    # Carpet with irregular, overlapping tea-colored tidelines and combed fibers.
    big=n(5); rain=n(16); dust=n(143); grain=fine()
    clumps=big+.59*rain+.30*n(44)+.145*n(134)+.073*grain
    ring=gau(clumps-1.32,.117)+.38*gau(clumps-1.2,.045)
    patch=grad(clumps,.64,0,1.48,1)
    edge=n(16,6)*1.7+n(21,19)+n(88,66)
    strands=grain*.64+n(350,163)*.51+n(125,240)*.55
    colornoise=3.75*n(66,12)+1.3*n(237)+grain*3.3
    dirt=big*3.68+rain*1.94+n(63)*3.76+dust*5.23+edge*1.1
    comb=np.sin(math.tau*(X*249+n(64,16)*.025+Y*.5))*(2.4+1.94*grain)
    thread=(np.clip(strands,.75,3.5)-.75)*7+strands*14.1+comb
    for key,base,weight in [('Carpet',(143,119,78),1),('Damp',(119,102,65),1.57)]:
        cloud=dirt-((patch*20+ring*10)*weight)
        add(key,color(base)+tone(cloud+thread,(1,.95,.79))+tone(colornoise,(.3,.28,-.7))-tone(patch,(1,0,-6)))
    start(1024)
    # Light mineral fiber drop tiles with a dusty aluminum edge strip.
    sx=X*4;sy=Y*4
    seams=np.minimum(near(sx),near(sy))
    q=np.minimum(near(sx-.003),near(sy-.003))
    t=strip(seams,[(0,19),(.009,15),(.013,-13),(.016,-87),(.020,-59),(.026,-27),(.038,-7),(.06,0)])
    speck=np.clip(n(350,486)*.9+.5*fine()-1.27,0,1.35)
    pinholes=np.clip(n(222,369)+.23*fine()-1.22,0,1.5)
    rand=rng.normal(0,5.5,(4,4))[sy.astype(int),sx.astype(int)]
    tile=n(11)*1.75+n(28)*1.3+n(105)*1.8+fine()*4.5+rand+pinholes*(-45)+speck*(-88)
    stainX=X-.72;stainY=Y-.221
    leak=(stainX/.078)**2+(stainY/.113)**2+n(25)*.152+n(58)*.068+fine()*.021
    leak=(grad(leak,.79,1,1.13,0)+.8*gau(leak-1,.111)+.41*gau(leak-.86,.06))*9
    # Small surface smudges; stronger unique leaks are added as whole panels later.
    mains=np.where(seams<.014,0,tile-.78*leak)+t-4.2*gau(q,.004)
    add('Tile',color((209,204,182))+tone(mains,(1,1,.985))-tone(leak,(.02,.28,.74)))
    start(512)
    a=n(14)*2+n(43)*1.6+n(215)*2.5+fine()*2.9
    add('Linen',color((204,201,172))+tone(a+n(410,30)*2.85+n(23,420)*1.65,(1,1,1)))
    add('Cloud',color((167,163,145))+tone(a+n(7)*6+n(24)*3.4+fine()*3.3,(1,1,1)))
    qx=near(X*4);qy=near(Y*4)
    add('Siding',color((165,168,159))+tone(a-58*gau(np.minimum(qx,qy),.011)+11*gau(np.minimum(qx,qy)-.017,.008),(1,1,1)))
    r=np.sin(math.tau*(X*34+n(8,3)*.47+n(31,7)*.14+n(4,3)*2))
    grain=r*4+np.sign(r)*5+n(95,4)*7+n(148,9)*4+n(287,12)*7+a
    add('Oak',color((147,102,56))+tone(grain*.70,(1,.8,.49)))
    start(512,64)
    trim=strip(Y,[(0,-47),(.044,-17),(.088,42),(.125,13),(.164,-11),(.215,4),(.46,0),(.77,-6),(.817,0),(.84,7),(.881,-13),(.986,-55)])
    layer=trim+n(72,4)*2+fine()*2.9+n(23,4)*3+n(9,2)*3
    add('Skirt',color((123,98,59))+tone(layer,(1,.97,.82)))
    start(512)
    l=np.minimum(near(X*6),near(Y*6))
    r=rng.normal(.0,9.0,(6,6))[(Y*6).astype(int),(X*6).astype(int)]
    add('VCT',color((176,170,145))+tone(n(72,95)*6+fine()*6+r-gau(l,.014)*65+n(10)*5,(1,.95,.86)))
    start(128)
    for key,base in [('Bone',(195,184,149)),('Iron',(102,100,87)),('Oxblood',(190,44,19)),('Black',(33,29,23)),('Rubber',(63,55,42)),('Nickel',(163,165,151))]:
        add(key,color(base)+tone(n(7)*3+fine()*3.5+n(24)*1.4+n(17,114)*1.5,(1,1,1)))
    start(256,512)
    # 2x4 troffer. Dark center rib and prismatic cover. UV zero is at one end.
    edge=np.minimum(near(X),near(Y)*2)
    lip=strip(edge,[(0,81),(.009,58),(.015,185),(.024,166),(.037,139),(.045,72),(.05,15),(.059,80),(.07,132)])
    facet=(np.cos(X*32*math.tau)+np.sin(Y*64*math.tau))*3.5+fine()*1.6
    striping=np.sin((X-.112)*3*math.tau)*-13
    striping=8.5*np.cos((X-.5)*math.tau*3)
    rim=grad(edge,.058,0,.078,1)
    lamp=248+striping-55*gau(edge-.062,.028)+facet-18*gau(near(Y),.084)
    for name,shade,bias in [('Fluor',(1,.998,.90),0),('Fatigue',(.905,.91,.72),-24),('Emergency',(1,.313,.095),-22),('Dark',(.95,.933,.826),-173),('Panel',(.99,.974,.891),-92),('Neon',(.87,.968,1),0)]:
        c=tone(lip+facet*.35,(1,.95,.79))*(1-rim[...,None])+tone(lamp+bias,shade)*rim[...,None]
        add(name,c)
    start(256)
    z=np.minimum(near(X),near(Y))
    slat=strip((Y*24)%1,[(0,-76),(.31,-69),(.45,-13),(.53,44),(.72,31),(.82,5),(.89,-62)])
    bezel=strip(z,[(0,51),(.014,164),(.031,210),(.048,157),(.054,70),(.064,155)])
    add('Vent',tone(np.where(z<.056,bezel,121+slat)+fine()*3,(1,.97,.879)))
    slat=strip((z*25)%1,[(0,-78),(.3,-76),(.52,-13),(.59,74),(.8,56),(.89,-57)])
    add('Grate',tone(np.where(z<.056,bezel,np.where(z<.39,99+slat,57))+fine()*4,(1,.97,.879)))
    add('Louvre',tone(np.where(z<.033,bezel,120+np.cos(math.tau*Y*16)*46+np.sin(math.tau*Y*16)*9)+fine()*2.6,(1,.985,.932)))
    add('Mist',tone(246+np.cos(X*12*math.tau)*7+fine()*2.1,(.88,.967,1)))
    for key,base in [('Green',(91,230,120)),('Ember',(255,61,19)),('White',(255,253,207)),('Line',(253,184,93)),('RedDot',(223,33,12))]:
        add(key,Image.new('RGB',(8,8),base))

def press():
    global im,pen
    def paper(w,h,fill):
        global im,pen
        im=Image.new('RGB',(w,h),fill)
        pen=ImageDraw.Draw(im)
    def label(x,y,t,s=24,f='#423929',bold=True,font=None):
        font=ImageFont.truetype(str(Path(os.environ['WINDIR'])/'Fonts'/(font or ('arialbd.ttf' if bold else 'arial.ttf'))),s)
        pen.text((x,y),t,font=font,fill=f,anchor='mm')
    def screw(x,y,r=6):
        pen.ellipse((x-r,y-r,x+r,y+r),fill='#827b67',outline='#534831',width=1)
        pen.line((x-r*.63,y+r*.51,x+r*.6,y-r*.42),'#332812',width=2)
    def done(key,d=1,grain=2.5):
        a=np.array(im,dtype='f')
        img=finish(a+grain*rng.standard_normal((*a.shape[:2],1),dtype='f'))
        if d>1:img=img.resize((img.width//d,img.height//d),Image.Resampling.LANCZOS)
        add(key,img)
    for key in ('Outlet','Switch'):
        paper(256,384,'#7b725c')
        for i,c in enumerate(('#9e9071','#e1d5af','#cfc39c')):
            pen.rounded_rectangle((3*i+2,3*i+2,253-3*i,381-3*i),14,fill=c)
        if key=='Outlet':
            for y in (104,280):
                pen.rounded_rectangle((47,y-73,209,y+73),58,fill='#908365',outline='#554b3a',width=3)
                pen.rounded_rectangle((54,y-68,205,y+71),60,fill='#bcac86')
                for x,h in ((90,21),(166,17)):pen.rectangle((x-6,y-20-h,x+6,y-20+h),'#352816')
                pen.ellipse((115,y+15,141,y+41),fill='#302718')
                pen.rectangle((115,y+26,141,y+40),'#302718')
            screw(128,192,10)
        else:
            for y in (42,342):screw(128,y,10)
            pen.rectangle((95,115,161,269),fill='#413930')
            pen.rectangle((99,125,157,200),fill='#9e8c69')
            pen.polygon(((99,200),(157,200),(163,226),(93,226)),fill='#ece2bd')
            pen.rectangle((93,226,163,257),fill='#c5b68b')
        done(key,2,6)
    for key,hr in [('Clock',4),('Clock2',10)]:
        paper(512,512,'#242017')
        for r,c in [(254,'#514937'),(250,'#171811'),(232,'#706654'),(227,'#373024'),(219,'#cfc7ae'),(208,'#e9e3c8')]:
            pen.ellipse((256-r,256-r,256+r,256+r),fill=c)
        def pt(q,r):return (256+math.sin(math.tau*q/60)*r,256-math.cos(math.tau*q/60)*r)
        for i in range(60):
            pen.line((*pt(i,198),*pt(i,183 if i%5 else 173)),fill='#43392b',width=3 if i%5 else 7)
            if i%5==0:label(*pt(i,144),str(i//5 if i else 12),49)
        label(256,178,'ROWE',13)
        pen.line((*pt(hr*5+17/12,-16),*pt(hr*5+17/12,103)),fill='#221e17',width=16)
        pen.line((*pt(17,-25),*pt(17,157)),fill='#211f1b',width=11)
        pen.line((*pt(39,-45),*pt(39,174)),fill='#913014',width=4)
        pen.ellipse((243,243,269,269),fill='#a33a16')
        done(key,2,3.3)
    for key,word in [('Exit','EXIT'),('ExitRev','EXIT')]:
        paper(512,192,'#22271b')
        pen.rectangle((6,6,505,185),'#14684b')
        pen.rectangle((11,11,500,180),outline='#86c690',width=3)
        label(256,99,word,160,'#e5ffc7')
        if key=='ExitRev':im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        done(key,1,2)
    paper(192,64,'#281a15')
    pen.rectangle((2,2,189,61),outline='#746348',width=2)
    label(96,30,'00',50,'#ff7531',font='consolab.ttf')
    done('Dial')
    paper(384,128,'#3c2d20')
    pen.rectangle((4,4,379,123),outline='#bba477',width=3)
    label(192,66,'0 1 7',82,'#d1c699',font='bahnschrift.ttf')
    done('Unit')
    paper(256,512,'#918d7c')
    for y in range(512):
        q=round(158+25*math.sin(y/53)+rng.normal(0,4))
        pen.line((0,y,255,y),(q+5,q+4,q-8))
    for x in (24,232):
        for y in (24,488):screw(x,y,9)
    for y,s in [(175,-1),(337,1)]:
        for r,c in [(60,'#6c695c'),(55,'#232623'),(47,'#c2c1b2'),(42,'#686b63')]:pen.ellipse((128-r,y-r,128+r,y+r),fill=c)
        pen.polygon(((104,y-13*s),(152,y-13*s),(128,y+19*s)),fill='#24241e')
    done('LiftPanel',2)
    paper(384,512,'#cfc3a0')
    pen.rectangle((18,18,366,494),fill='#dfd5b7',outline='#9a8666',width=2)
    label(192,62,'INSPECTION',42)
    label(192,105,'ELECTRICAL  •  DIV. 2',17)
    pen.rectangle((44,140,340,177),fill='#434139')
    label(192,161,'DATE         ID           INITIALS',16,'#efecde')
    for y in range(177,451,33):pen.line((44,y,340,y),'#7e755e',2)
    for x in (44,140,225,340):pen.line((x,177,x,441),'#7e755e',2)
    for i in range(5):
        label(91,193+i*33,'04/'+str(17+i),16,'#555551',False)
        label(180,193+i*33,'017',16,'#555551',False)
        label(280,193+i*33,'S.K.',16,'#555551',False)
    done('Inspect',2)
    paper(512,384,'#453a29')
    pen.rectangle((5,5,506,378),outline='#a69164',width=3)
    label(256,57,'DIRECTORY',61,'#e4cf9c',font='bahnschrift.ttf')
    pen.line((41,101,471,101),'#bda570',3)
    for i,txt in enumerate(['RECEPTION       017','ACCOUNTS        017','RECORDS         017','FACILITIES      017','LIFTS           017']):
        label(256,142+i*47,txt,34,'#cfc09b',font='consola.ttf')
    done('Directory')
    paper(256,256,'#ad3421')
    pen.rounded_rectangle((4,4,251,251),12,outline='#591610',width=8)
    label(128,59,'FIRE',62,'#e9dabc')
    pen.rectangle((34,112,222,209),fill='#581710')
    pen.rectangle((40,119,216,183),fill='#ac331d')
    label(128,153,'PULL',27,'#ebd9a9')
    done('Alarm',2)
    paper(512,256,'#3a2c20')
    label(256,113,'00',204,'#e6d6a9',font='bahnschrift.ttf')
    label(256,226,'R E C O R D S',25,'#a39c81')
    done('Plate',2)
    paper(512,512,'#41413c')
    for r,c in [(245,'#bbbbad'),(234,'#242726'),(218,'#bdbeb0')]:
        pen.ellipse((256-r,256-r,256+r,256+r),fill=c)
    for i in range(24):
        phi=math.tau*i/24
        for j in (64,90,116,142):
            x,y=256+j*math.cos(phi),256+j*math.sin(phi)
            pen.ellipse((x-6,y-6,x+6,y+6),fill='#4b473a')
    done('Socket',4)
    for name,line in [('Entry','STAIR  0'),('Lift','LOBBY'),('End','G R O U N D')]:
        paper(512,156,'#2c251e')
        pen.rectangle((6,6,505,149),outline='#706c53',width=2)
        label(256,78,line,72,'#e8ddc3',font='bahnschrift.ttf')
        done(name,2)
    paper(256,256,'#3c3427')
    label(128,124,'0',198,'#fff3c5',font='bahnschrift.ttf')
    done('Number',2)
    paper(512,256,'#241e14')
    pen.rectangle((46,112,405,146),fill='#ffab42')
    pen.polygon(((350,42),(470,129),(350,216)),fill='#ffab42')
    done('Arrow',2)
def write():
    tx();press()
    from wallpaper import paint
    paint()
    assert set(out)==set(types)
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_STORED) as f:
        for k,im in out.items():
            assert k in types,k
            v=io.BytesIO();im.save(v,'PNG',compress_level=3)
            f.writestr(k+'.png',v.getvalue())
    print(len(out),'finishes;',round(dest.stat().st_size/1048576,2),'MiB')
if __name__=='__main__':
    import printshop
    printshop.write()
