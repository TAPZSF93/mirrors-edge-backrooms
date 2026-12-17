"""Host-game fixtures. Only asset names and transforms are stored in the level.
Door impacts use native interactable surfaces and an authored Matinee curve.
No player mods, hotkeys or external runtime are required in the game.
"""
from interior import *
from kismet import pointlight

MAINT='i_Maintenance.MaintenanceDoor_01.S_MaintenanceDoor_01'
FRAME='i_Maintenance.MaintenanceDoor_01.S_MaintenanceDoorFrame_01'
GFRAME='P_Generic.Doors.S_DoorFrameMaintenanceBarge_01'
GENERIC='P_Generic.Doors.S_DoorMaintenanceBarge_01'
RESIDENT='P_Generic.Doors.S_Door_ResidentialBarge_01'
HALL='P_Generic.Doors.S_DoorHallwayBarge_01'
EXIT='P_Maintenance.ExitSign_01.S_ExitSign_01'
POLE='P_Buildings.FlagPole_01.S_FlagPole_01'
PIPE='i_Maintenance.MaintenancePipeSmall.S_PipeSmall256_01'
PIPEJOIN='i_Maintenance.MaintenancePipeSmall.S_PipeSmallConnect_01'
TRANSIT='P_Subway.SignSubway_02.S_SignSubway_02'
POST='P_StreetSigns.SignDirectional_01.S_SignDirectional_01'
NOWHERE='P_StreetSigns.SignUnknown_01.S_SignUnknown_01'
BUS='P_StreetSigns.SignBus_03.S_SignBus_03'
KEEP='P_StreetSigns.SignKeepOut_01.S_SignKeepOut_01'
CHAIR='P_Office.ChairLobby_01.S_ChairLobby_01'
WALLCLOCK='P_Office.Clock_01.S_Clock_01'
HANDSET='P_Office.PhoneOffice_01.S_PhoneOffice_01'
LOCKERS='P_Office.Lockers_01.S_Lockers_01'
FILING='P_Office.OfficeCabinet_02.S_OfficeCabinet_02'
RING='A_SP03.Phone.Ring'
REDCAN='P_Maintenance.FireExtinguisher_01.S_FireExtinguisher_01'
def flagmesh(m):
    return m.boolean('bExludeHandMoves',True)+m.boolean('bExludeFootMoves',True)
def channels(m,dynamic=True):
    return m.st('LightingChannels','LightingChannelContainer',
        m.boolean('bInitialized',True)+m.boolean('Dynamic' if dynamic else 'Static',True)+m.none)
def upholstery(m,tint):
    """Override only CouchColor on the stock SP05 material. Its diffuse,
    normal, specular and physical material still come from the host game."""
    if not hasattr(m,'upholstery'):m.upholstery={}
    if tint not in m.upholstery:
        j=m.make('MaterialInstanceConstant','MI_VacancyCouch'+str(len(m.upholstery)),flags=0x70004)
        parent=m.asset('Material','P_SP05.SP05_Couch.M_Couch_01')
        hue=(m.ident('ParameterName','CouchColor')+
             m.st('ParameterValue','LinearColor',F(*tint,1.))+
             m.st('ExpressionGUID','Guid',bytes.fromhex('44438d7abc0e7543ab0446b65474512f'))+m.none)
        m.set(j,m.arr('VectorParameterValues',[hue])+m.obj('Parent',parent))
        m.adddep(j,parent)
        m.upholstery[tint]=j
    return m.upholstery[tint]

def office_finish(m,parent,guid,tint):
    # Preserve the original specular, detail map, and physical response.
    # Only the paint parameter changes on the two cobalt office pieces.
    if not hasattr(m,'office_finishes'):m.office_finishes={}
    key=(parent,tint)
    if key not in m.office_finishes:
        j=m.make('MaterialInstanceConstant','MI_OfficePaint'+str(len(m.office_finishes)),flags=0x70004)
        template=m.asset('Material',parent)
        paint=(m.ident('ParameterName','DiffuseColor')+
               m.st('ParameterValue','LinearColor',F(*tint,1.))+
               m.st('ExpressionGUID','Guid',bytes.fromhex(guid))+m.none)
        m.set(j,m.arr('VectorParameterValues',[paint])+m.obj('Parent',template))
        m.adddep(j,template)
        m.office_finishes[key]=j
    return m.office_finishes[key]

def fixture(m,mesh,pos,scale=(1,1,1),turn=0,solid=False,mode=0,roll=0,pitch=0,hidden=False,material=None):
    if isinstance(scale,(float,int)):scale=(scale,)*3
    if mode==1:return m.static(mesh,pos,scale,collision=solid,unlit=True,yaw=yaw(turn),roll=yaw(roll),pitch=yaw(pitch))
    if mode==2:return m.static(mesh,pos,scale,collision=solid,unlit=False,yaw=yaw(turn),tail=I(0),roll=yaw(roll),pitch=yaw(pitch))
    cp=m.boolean('bUsePrecomputedShadows',False)+m.boolean('CastShadow',False)+channels(m)
    flags=flagmesh(m)+(m.boolean('bHidden',True) if hidden else b'')
    mats=[]
    if isinstance(material,list):
        mats=[office_finish(m,*slot) if isinstance(slot,tuple) else m.asset('Material',slot) for slot in material]
    elif material:
        mats=[upholstery(m,material) if isinstance(material,tuple) else m.asset('MaterialInstanceConstant',material)]
    return m.static(mesh,pos,scale,mats=mats,collision=solid,unlit=False,yaw=yaw(turn),tail=I(0),cp=cp,ap=flags,roll=yaw(roll),pitch=yaw(pitch))
def linearpos(origin,turn,x=0,y=0,z=0):
    # A door is authored facing the local Y axis, i.e. in the XZ plane.
    a=math.radians(turn);dx,dy=math.cos(a),math.sin(a)
    return add(origin,(dx*x-dy*y,dy*x+dx*y,z))

def interactable(m,key,pos,turn,visible=True,hit=True,solid=True):
    j=m.actor('InterpActor')
    mesh=m.asset('StaticMesh',key)
    physical=m.asset('PhysicalMaterial','TDPhysicalMaterials.Metal.PropDoor.PM_Metal_PropDoor')
    env=m.component(j,'DynamicLightEnvironmentComponent','MyLightEnvironment',
         m.boolean('bCastShadows',False)+m.boolean('bEnabled',visible))
    p=m.obj('StaticMesh',mesh)+m.obj('LightEnvironment',env)+channels(m)+m.obj('PhysMaterialOverride',physical)
    p+=m.boolean('CastShadow',False)+m.boolean('bUsePrecomputedShadows',False)
    p+=m.boolean('CollideActors',hit or solid)+m.boolean('BlockActors',hit or solid)
    p+=m.boolean('BlockZeroExtent',hit)+m.boolean('BlockNonZeroExtent',solid)
    p+=m.boolean('BlockRigidBody',solid)+m.boolean('HiddenGame',not visible)
    c=m.component(j,'StaticMeshComponent','StaticMeshComponent0',p,I(0))
    for x in (mesh,physical,env):m.adddep(c,x)
    m.adddep(j,mesh)
    p=m.obj('StaticMeshComponent',c)+m.obj('LightEnvironment',env)+m.obj('ReplicatedMesh',mesh)+m.obj('CollisionComponent',c)
    p+=flagmesh(m)+m.boolean('bInteractable',hit)+m.boolean('bPawnCanBaseOn',False)
    p+=m.boolean('bStopOnEncroach',False)+m.boolean('bNoEncroachCheck',True)+m.boolean('bPathColliding',False)
    p+=m.boolean('bCollideActors',hit or solid)+m.boolean('bBlockActors',hit or solid)
    if not visible:p+=m.boolean('bHidden',True)
    m.complete(j,p,pos,yaw(turn))
    return j

def fall(g,who,sign):
    # Rotation about the lower edge, a hard first contact, short rebound and settle.
    m=g.m
    keys=[(0,0,0,0),(.043,10,4,13),(.103,23,8,36),(.184,36,15,61),
          (.264,47,20,79),(.333,56,20.3,90),(.375,60,29,89),
          (.451,65,20.1,90),(.497,68,22,89.75),(.56,69,20.1,90)]
    def curve(label,points):
        out=[]
        for (t,*_),val in zip(keys,points):
            k=m.flt('InVal',t)+m.point('OutVal',val)
            k+=m.point('ArriveTangent',(0,0,0))+m.point('LeaveTangent',(0,0,0))
            out.append(k+m.enum('InterpMode','CIM_Linear')+m.none)
        return m.st(label,'InterpCurveVector',m.arr('Points',out)+m.none)
    ctr=curve('PosTrack',[(0,sign*a,z) for t,a,z,deg in keys])
    ctr+=curve('EulerTrack',[(sign*deg,0,0) for t,a,z,deg in keys])
    lookup=[m.ident('GroupName','None')+m.flt('Time',t)+m.none for t,*_ in keys]
    ctr+=m.st('LookupTrack','InterpLookupTrack',m.arr('Points',lookup)+m.none)
    ctr+=m.enum('MoveFrame','IMF_RelativeToInitial')
    data=g.node('InterpData',m.flt('InterpLength',keys[-1][0]))
    group=m.make('InterpGroup',None,data)
    track=m.make('InterpTrackMove',None,group)
    m.set(track,ctr)
    m.set(group,m.refs('InterpTracks',[track])+m.ident('GroupName','Leaf'))
    m.adddep(group,track);m.adddep(data,group)
    # InterpData is a sequence variable, the track and group are nested objects.
    m.set(data,m.flt('InterpLength',keys[-1][0])+m.refs('InterpGroups',[group])+
        m.integer('ObjInstanceVersion',1)+m.obj('ParentSequence',g.seq))
    exp=m.asset('Class','Engine.InterpData','Core')
    var,refs=g.variables([('Leaf','None',[who])])
    link=m.obj('ExpectedType',exp)+m.refs('LinkedVariables',[data])+m.string('LinkDesc','Data')
    link+=m.ident('LinkVar','None')+m.ident('PropertyName','None')+m.boolean('bWriteable',False)
    link+=m.integer('MinVars',1)+m.integer('MaxVars',1)+m.none
    # Combine the data and actor links in the order expected by Matinee.
    variables=m.arr('VariableLinks',[link,var[28:]])
    out,deps=g.outputs([('Completed',[],0.),('Aborted',[],0.)])
    p=variables+out+m.flt('PlayRate',1.)
    return g.node('SeqAct_Interp',p,refs+[exp,data],tail=I(0))

def impact(g,actor,links):
    m=g.m
    types=[m.asset('Class','TdGame.'+k,'Core') for k in ('TdDmgType_Barge','TdDmgType_Melee')]
    out,d=g.outputs([('Out',links,0.)])
    p=m.obj('Originator',actor)+m.flt('DamageThreshold',1)+m.refs('DamageTypes',types)
    p+=m.integer('MaxTriggerCount',1)+m.boolean('bPlayerOnly',True)
    return g.node('SeqEvent_TakeDamage',p+out,[actor,*types,*d],v=3)

def door(g,origin,turn,key=MAINT,pair=True,fill=True):
    m=g.m
    def pt(x,y,z):return linearpos(origin,turn,x,y,z)
    generic=key!=MAINT
    z=-7.5
    fixture(m,GFRAME if generic else FRAME,pt(68,3 if generic else 8,z),turn=turn)
    # The working mesh has its pivot at the bottom hinge.
    pos=pt(67.32 if generic else 59,4 if generic else 2,z)
    visible=interactable(m,key,pos,turn,True,not pair,True)
    if fill:
        for sign in (-1,1):
            pointlight(m,pt(6,sign*162,212),(255,230,189),.29,364,movable_only=True)
    planes=[]
    if pair:
        for value in (1,-1):
            planes.append(interactable(m,key,linearpos(pos,turn,0,-value*2.25,0),turn,False,True,False))
    else:planes=[visible]
    deps=list(dict.fromkeys([visible]+planes))
    release=g.action('SeqAct_ChangeCollision',deps,m.enum('CollisionType','COLLIDE_NoCollision'),v=5)
    crack=g.play('A_Props_Interactive.Doors.Door_Barge',target=visible,vol=.68,pitch=.925)
    slam=g.play('A_Props_Interactive.Doors.Door_Collision',target=visible,vol=.61,pitch=.894)
    after=g.delay(.328,[slam])
    gates=[]
    for sign in (1,-1)[:len(planes)]:
        move=fall(g,visible,sign)
        out,d=g.outputs([('Out',[release,move,crack,after],0.)])
        gates.append(g.node('SeqAct_Gate',out,d))
    for i,who in enumerate(planes):
        links=([(gates[1-i],2)] if pair else [])+[gates[i]]
        impact(g,who,links)
    return visible,gates

def register(s,g):
    from machinery import install
    install(s,g)
    for args in s.fill:pointlight(g.m,*args,movable_only=True)
    s.seated=[];s.turned=[]
    for args in s.props:
        original=fixture(g.m,*args)
        if args[0]==CHAIR and len(args)==7:
            # Same footprint. Keep only one collision body in both states.
            name,p,k,turn,*_=args
            s.seated.append(original)
            s.turned.append(fixture(g.m,name,p,k,turn+180,False,hidden=True))
    for args in s.doors:door(g,*args)
