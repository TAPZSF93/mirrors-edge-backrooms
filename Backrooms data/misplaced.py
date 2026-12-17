"""Misfiled outdoor objects. No mesh data is stored in the mod.
Centres refer to the static mesh bounds, in centimetres before scaling.
"""
from math import sin,cos,radians
from threshold import prop,soft
FLAG='P_SP06.Flags.SP06_Flags_01'
WIRE='P_Generic.Fences.S_FenceGenericWire_01m'
POLE='P_Buildings.FlagPole_01.S_FlagPole_01'
AC='P_Ventilation.AcRooftop_05.S_AcRooftop_05'
AERIAL='P_Communication.Antenna_04.S_Antenna_04'
VENT='P_Ventilation.TurbineAirvent_01.S_TurbineAirvent_02'
BRACKET='P_Buildings.FlagMounted_01.S_FlagMounted_01'
CENTRE={FLAG:(50,-2.12,-200),WIRE:(-259,.57,160.51),POLE:(0,0,512),
        AC:(-41.72,-42.28,93.8),AERIAL:(49.64,18.72,131.79),
        VENT:(0,0,52.5),BRACKET:(0,-217.58,121.3)}

def stranded(c,key,x,y,z,k,turn,roll,pitch):
    # Rotate about the centre, including for models with one end at the
    # origin. The buried end is decor only, away from the running line.
    a,r,p=map(radians,(turn*c.k,roll*c.k,pitch))
    ca,sa,cr,sr,cp,sp=cos(a),sin(a),cos(r),sin(r),cos(p),sin(p)
    u,v,w=[n*k for n in CENTRE[key]]
    d=cp*u+sp*(sr*v-cr*w)
    t=cr*v+sr*w
    pt=c.at(x,y,z)
    origin=(pt[0]-ca*d+sa*t,pt[1]-sa*d-ca*t,pt[2]-sp*u-cp*(cr*w-sr*v))
    prop(c.s,key,origin,k,turn*c.k,False,roll*c.k,pitch)
    if not hasattr(c.s,'stranded'):c.s.stranded=[]
    c.s.stranded.append((c.tag,key,pt))
    return pt

def leak(c,x,side,kind):
    """Partial burial against a free, full-height outer wall in local space."""
    r=c.R
    if kind=='pennant':
        for j in (-1,1):
            stranded(c,FLAG,x+j*89,side*(r-27),157,.84,-side*(26+13*j),side*14,11*j)
    if kind=='mast':
        stranded(c,POLE,x,side*(r-62),111,.48,side*42,side*24,-51)
        stranded(c,POLE,x+73,side*(r-73),60,.47,side*28,side*21,-50)
    if kind=='wire':
        stranded(c,WIRE,x,side*(r-81),34,.88,-side*23,side*16,24)
    if kind=='compressor':
        stranded(c,AC,x,side*(r-12),115,.94,side*29,-side*22,34)
        stranded(c,VENT,x-152,side*(r-102),12,1.29,side*53,side*18,27)
    if kind=='receiver':
        stranded(c,AERIAL,x-71,side*(r-89),45,.86,side*44,side*23,-18)
        stranded(c,AERIAL,x+62,side*(r-42),105,.61,side*53,side*31,-41)
    if kind=='awning':
        stranded(c,BRACKET,x,side*(r-40),99,.83,side*63,side*25,-16)
    c.fill(x-88,side*(r-212),min(211,c.H-37),.55,516)
    c.mark('Leak',x-303,side*(r-302),turn=side*36,tilt=-1520)
KINDS=('pennant','mast','wire','compressor','receiver','awning')

def breach(s,name,k,point,angle,sign,wall):
    from suite import Suite
    # Limit each oddity to the already cleared bay. Wall-mounted pieces
    # are centred a few centimetres on this side of the wall, floor pieces
    # begin below the carpet. Keep the rest of the corridor usable.
    asset,scale,turn,roll,pitch={
        'pennant':(FLAG,.661,121,18,27),
        'mast':(POLE,.353,73,29,23),
        'wire':(WIRE,.49,78,13,23),
        'compressor':(AC,.92,21,26,36),
        'receiver':(AERIAL,.858,33,32,8),
        'awning':(BRACKET,.58,22,38,27)
    }[k]
    z=min(143,144-13*(k=='mast')) if wall else (12 if k!='mast' else -25)
    c=Suite(s,name,k,point(8 if wall else 96,z),1,0,0,0)
    stranded(c,asset,0,0,0,scale,angle+sign*turn,sign*roll,-pitch)
    if k=='compressor':c.sound(0,0,71,'A_Prop_AC.A_Prop_ACFridgeLiteQuiet',.169,.89)
    soft(s,*point(166,142),.45,486)
    s.mark(name,*point(303),angle+180)
    s.tilt[name]=-1248 if wall else -3982
