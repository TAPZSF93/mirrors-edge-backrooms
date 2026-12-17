"""Additional procedural print finishes. Offline only.
Each wall carries one repeat of a faded landscape made from the same
periodic noise as the rest of the office. No source photographs needed.
"""
import math,random
import numpy as np
from PIL import Image,ImageDraw
import printshop as p
from printshop import n,near,grad,gau,fine,finish,tone,color

def blend(a,b,s):
    return a+(b-a)*np.clip(s,0.,1.)[...,None]
def normal(x):return np.clip(x,0.,1.)
def landscape(width,height,ceiling=False):
    p.start(width,height)
    x,y=p.X,p.Y
    k=4 if ceiling else 12
    flow=(n(k,4)*.94+n(k*2,7)*.73+n(k*4,15)*.47+n(k*8,31)*.29+
          n(k*16,60)*.17+n(k*32,111)*.093+fine()*.031)
    # Soft little towers with grey bases in a blue sky.
    altitude=.133+.075*flow if ceiling else y
    sky=tone(normal(altitude*1.75),(43,113,202),(203,228,243))
    f=(.235 if ceiling else np.clip(y*3.24,0.,1.6))+.46*flow
    if not ceiling:f+=.32*np.sin(x*math.tau*2)
    body=.35*flow+.25*(.5-y) if not ceiling else .47*flow
    up=np.roll(flow,-16,0)
    cloud=tone(normal(.54+.68*body-.22*up+.16*flow),(142,166,184),(255,254,241))
    sky=blend(sky,cloud,grad(f,.78 if not ceiling else .56,0,1.03,1))
    sky+=tone((n(k*12,61)+fine())*1.41,(1,.91,1))
    if ceiling:return finish(sky)
    ridge=lambda a:np.tile(n(a,1)[0],(height,1))
    haze=n(17,6)
    rough=n(92,29)*.49+n(240,85)*.51+n(513,160)*.57+fine()*.52
    # Four lights and four ranges of terrain compress the depth into
    # a few metres of ink. Get the light from a slope with a long baseline.
    for i in range(4):
        wave=2*np.pi*(x+i*.18)
        bound=.455+i*.064-.074*np.cos(wave*2)-.043*np.sin(wave*3.0)
        bound+=.039*ridge(9)+.016*ridge(28)+.0063*ridge(96)+.003*ridge(302)+.0018*ridge(850)
        side=normal(.5+6*(np.roll(bound,-23,axis=1)-np.roll(bound,18,axis=1)))
        wind=n(48,7)*.12+.18*n(22,10)+.061*rough
        phase=normal(.155+side*.61+wind-.47*(y-bound))
        mountain=tone(phase,(13,47,46),(120,156,79))
        mountain=blend(mountain,color((140,180,194)),normal(.654-.191*i+.18*(y-bound)+haze*.019))
        sky=blend(sky,mountain,normal((y-bound)*612))
    # Foreshortened, broken reflected light on a shallow turquoise lagoon.
    edge=.665+.009*ridge(9)+.004*ridge(63)+.002*ridge(301)
    waves=n(22,130)+n(77,289)*.63+n(280,430)*.31
    caustic=normal((waves-.61)*.785)
    sun=n(11,51)*.06+.11*np.sin(x*math.tau-.3)
    water=tone(normal((y-edge)*2.82+sun),(0,107,148),(103,231,212))
    water+=tone(waves*7+8*rough+caustic*33,(.89,.96,1))
    water=blend(water,color((242,236,196)),normal((y-edge-.179)*5.89+sun-.16*rough))
    sky=blend(sky,water,normal((y-edge)*535))
    sky+=tone(63*gau(y-edge,.0024)*(1+.477*rough),(1,1,.92))
    rng=random.Random(370823)
    # Smooth facets of granite with variable slopes, foam and cast shadows.
    def rock(u,v,rx,ry,green=False):
        cx=u*width;cy=v*height
        a=max(0,int(cx-1.6*rx));b=min(width,int(cx+1.6*rx+1))
        j=max(0,int(cy-1.64*ry));k=min(height,int(cy+1.25*ry+1))
        if k<=j or b<=a:return
        selected=slice(j,k),slice(a,b)
        x0=(x[selected]*width-cx)/rx;y0=(y[selected]*height-cy)/ry
        grain=rough[selected]
        jag=haze[selected]+.32*flow[selected]
        shore=y0-.23+.094*grain
        base=np.maximum(0,1.02-np.abs(x0)**2.7-np.abs(y0)**2.35)
        heightmap=base**.62+.19*jag+.045*grain
        mask=normal((heightmap-.19)*17)*normal((.46-y0)*14)*normal(base*37)
        light=normal(.32-.24*x0-.31*y0+grain*.182+.175*(heightmap-np.roll(heightmap,4,axis=0)))
        col=tone(light,(28,39,32),(233,215,180))
        target=sky[selected]
        target[:]=blend(target,color((16,93,88)),np.exp(-x0*x0*1.85-(shore-.13)**2*3.2))
        target[:]=blend(target,color((248,253,224)),gau(shore-.24,.24)*normal(4*(1-x0*x0))*.94)
        if green:col=blend(col,tone(light,(17,38,14),(115,166,27)),normal((grain*.35+.14-y0)*2.5))
        target[:]=blend(target,col,mask)
    for x0,y0,span in [(.11,.775,.091),(.675,.723,.041),(.831,.819,.141),(.38,.885,.091),(.023,.889,.12),(.916,.967,.063)]:
        for i in range(45):
            u=rng.uniform(-1,1)
            px=x0+u*span;py=y0+i*.0019
            size=(1.23-.5*abs(u))*span*rng.uniform(.063,.478)*width
            rock(px,py,size,size*rng.uniform(.37,.89),i<21)
    return palms(finish(sky),rng)

def palms(im,rand):
    # Parametric curved trunk, a dozen springy fronds per crown, then leaf
    # blades branching off each side of each frond. Print at double density.
    W,H=im.size
    canvas=im.resize((W*2,H*2),Image.Resampling.BICUBIC)
    d=ImageDraw.Draw(canvas)
    def line(P,col,weight):
        d.line([(round(x*2),round(y*2)) for x,y in P],fill=col,width=max(1,round(2*weight)),joint='curve')
    R=rand.uniform
    def ink(col,l):
        return tuple(min(255,max(0,int(c*l))) for c in col)
    def palm(u,v,length,bend,lean,shade):
        start=u*W;floor=v*H
        x=start+bend;y=floor-length
        def stem(t):return (start+bend*t+lean*t*(1-t),floor-t*length)
        for i in range(57):
            t=i/57;x1,y1=stem(t);x2,y2=stem(t+.022)
            w=length*(.017-.009*t+.006*math.exp(-t*14))
            c=R(.78,1.33)*shade
            line([(x1,y1),(x2,y2)],ink((67,54,32),c),2*w)
            line([(x1-w*.53,y1),(x2-w*.53,y2)],ink((175,155,102),c),w*.62)
        for sign in (1,-1):
            for f in range(8):
                # Profile of the rib. Leaflets droop independently.
                width=sign*length*R(.245,.601)*(1-f*.078)*1.2
                drop=length*(.233-.059*f+R(-.116,.103))
                crest=length*R(.18,.59)
                def rib(t):return x+t*width,y+t*drop-crest*t*(1-t)
                green=(R(52,94),R(93,128),R(25,52))
                brightness=R(.46,1.21)*shade
                line([rib(i/19) for i in range(20)],ink((190,163,82),brightness),max(.76,length*.005))
                for i in range(39):
                    t=R(.061,1)
                    a,b=rib(t)
                    taper=math.sin(t*math.pi)**.62
                    reach=R(.065,.193)*length*taper
                    for turn in (-1,1):
                        x1=a+reach*sign*R(.18,.73)
                        y1=b+reach*(.67+turn*.53)
                        s=R(.5,1.48)*brightness
                        line([(a,b),((a+x1)/2+turn*reach*.086,(b+y1)*.5-reach*.07),(x1,y1)],ink(green,s),R(.003,.009)*length*taper)
        for i in range(8):
            a=x+R(-4,4);b=y+R(0,7)
            d.ellipse((2*a,2*b,2*a+length*.026,2*b+length*.039),ink((98,79,20),shade))

    for u,v,size in [(.09,.77,89),(.118,.76,126),(.133,.765,94),(.681,.714,63),(.833,.81,128),(.867,.84,102)]:
        for i in range(3):
            palm(u+R(-.015,.015),v,size*R(.5,1),R(-26,32),R(-36,46),R(.75,1.2))
    for args in [(.121,.792,214,73,-92,1.14),(.074,.803,277,51,-87,.77),
                (.795,.838,334,-62,75,1.15),(.847,.824,243,38,-120,.74),
                (.826,.77,181,-56,-32,1.21),(.869,.886,252,67,12,1.09),
                (.047,.864,199,82,-112,.83),(.884,.875,147,-34,37,.96)]:
        palm(*args)
    # Fine seam lines imitate misregistered, slightly sun-faded rolls.
    rgb=np.asarray(canvas.resize((W,H),Image.Resampling.LANCZOS),dtype='f')
    wear=n(137,13)*2.7+fine()*3.35+n(322,68)*1.5+fine()*.98
    wear-=14*gau(near(p.X*12),.006)
    rgb=.908*rgb+color((15,15,9))+tone(wear,(1,1,.94))
    # Make adjacent repeat edges continuous along each vertical corner.
    mid=(rgb[:,0]+rgb[:,-1])*.5
    for a in range(46):
        for j in (a,-1-a):
            f=(1-a/46)**2
            rgb[:,j]=(1-f)*rgb[:,j]+f*mid
    return finish(rgb)

def paint():
    p.rng=np.random.default_rng(22570151)
    add=p.add
    add('Island',landscape(2048,512))
    add('Canopy',landscape(512,512,True))
    p.start(512)
    x,y=p.X,p.Y
    d=n(6)*6.5+n(32)*4.1+n(224)*5.45+fine()*7
    grass=color((81,105,49))+tone(d,(.85,1,.71))
    add('Fern',grass)
    joint=(np.abs(x-.5)>.5*206/432)&(np.abs(y-.5)>.5*206/432)
    cross=color((184,182,174))+tone(d*.52,(1,1,1))
    foot=np.hypot(x-.5,y-.5)
    wood=color((167,135,97))+tone(3.6*n(90,6)+fine()*2.4-15*gau(near(x*9),.034),(1,.95,.79))
    add('Medallion',blend(np.where(joint[...,None],grass,cross),wood,normal((.481-foot)*600))-tone(48*gau(foot-.478,.0038),(1,.89,.76)))
    p.start(256,256)
    x,y=p.X,p.Y
    pleat=near(11*x+n(4,1)*.24+n(13,2)*.075)
    curtains=(n(15,2)*.06+fine()*.016+.092*np.sin(pleat*6.28)-.18*gau(pleat,.048)
        -.13*gau(near(x+.49),.029)-.28*gau(near(x),.083)-.21*gau(near(y),.14))
    stripe=normal(1-93*abs(y-.28))*normal(1-7*abs(x-.81))
    lamp=.18*gau(y-.22,.211)*gau(x-.35,.41)
    add('Blind',tone(curtains+.95,(61,84,81))+tone(11*(1-y),(1,.98,.92)))
    add('LitBlind',tone(curtains+lamp+.83,(226,183,124))+tone(stripe,(116,146,167)))
    add('CoolBlind',tone(curtains+lamp+.69,(117,171,203))+tone(stripe,(88,96,112)))

if __name__=='__main__':
    paint()
    for k,v in p.out.items():v.save(p.path/'thirteenth'/(k+'.png'))
