"""Native fan assemblies. The stock blades turn on a looped movement track."""
from fixtures import I,yaw,channels,flagmesh,PIPE,PIPEJOIN
from threshold import prop,soft
BLADES='P_SP04.SP04_SubWayFan_01.S_SubWayFanBlades_01'
MOTOR='P_SP04.SP04_SubWayFan_01.S_SubWayFanMotor_01'
VENT='P_SP04.SP04_SubWayFan_01.S_SubWayFan_01'
WHIR='A_Prop_AC.A_Prop_FanLarge200_Indoor'
def unit(m,key,pos,scale,turn,roll):
    j=m.actor('InterpActor')
    mesh=m.asset('StaticMesh',key)
    env=m.component(j,'DynamicLightEnvironmentComponent','MyLightEnvironment',
            m.boolean('bCastShadows',False)+m.boolean('bEnabled',True))
    p=m.obj('StaticMesh',mesh)+m.obj('LightEnvironment',env)+channels(m)
    for attr in ('CastShadow','bUsePrecomputedShadows','CollideActors','BlockActors','BlockZeroExtent','BlockNonZeroExtent','BlockRigidBody'):
        p+=m.boolean(attr,False)
    c=m.component(j,'StaticMeshComponent','StaticMeshComponent0',p,I(0))
    m.adddep(c,mesh);m.adddep(c,env);m.adddep(j,mesh)
    p=m.obj('StaticMeshComponent',c)+m.obj('LightEnvironment',env)+m.obj('ReplicatedMesh',mesh)+m.obj('CollisionComponent',c)
    p+=flagmesh(m)+m.boolean('bNoEncroachCheck',True)+m.boolean('bCollideActors',False)
    p+=m.boolean('bInteractable',False)+m.boolean('bPawnCanBaseOn',False)+m.boolean('bBlockActors',False)
    p+=m.boolean('bStopOnEncroach',False)+m.boolean('bPathColliding',False)
    p+=m.point('DrawScale3D',(scale,)*3 if isinstance(scale,(float,int)) else scale)
    p+=m.st('Rotation','Rotator',I(0,yaw(turn),yaw(roll)))
    m.complete(j,p,pos)
    return j

def spin(g,actors,period):
    # Use local pitch for the subway impellers, yaw for rooftop models.
    # Actors with the same speed share a clock, never a world-space pivot.
    m=g.m
    data=g.node('InterpData')
    def curve(label,steps):
        parts=[]
        for j,xyz in enumerate(steps):
            k=m.flt('InVal',j*period/(len(steps)-1))+m.point('OutVal',xyz)
            k+=m.point('ArriveTangent',(0,0,0))+m.point('LeaveTangent',(0,0,0))
            parts.append(k+m.enum('InterpMode','CIM_Linear')+m.none)
        return m.st(label,'InterpCurveVector',m.arr('Points',parts)+m.none)
    groups=[];links=[]
    for i,(actor,axis) in enumerate(actors):
        name='Rotor'+str(i)
        group=m.make('InterpGroup',None,data);groups.append(group)
        track=m.make('InterpTrackMove',None,group)
        moves=[tuple((j*90 if k==axis else 0) for k in range(3)) for j in range(5)]
        p=curve('PosTrack',[(0,0,0)]*5)+curve('EulerTrack',moves)
        lookup=[m.ident('GroupName','None')+m.flt('Time',j*period/4)+m.none for j in range(5)]
        p+=m.st('LookupTrack','InterpLookupTrack',m.arr('Points',lookup)+m.none)
        m.set(track,p+m.enum('MoveFrame','IMF_RelativeToInitial'))
        m.set(group,m.refs('InterpTracks',[track])+m.ident('GroupName',name))
        m.adddep(group,track);m.adddep(data,group)
        links.append((name,'None',[actor]))
    m.set(data,m.flt('InterpLength',period)+m.refs('InterpGroups',groups)+
            m.integer('ObjInstanceVersion',1)+m.obj('ParentSequence',g.seq))
    exp=m.asset('Class','Engine.InterpData','Core')
    var,refs=g.variables(links)
    link=m.obj('ExpectedType',exp)+m.refs('LinkedVariables',[data])+m.string('LinkDesc','Data')
    link+=m.ident('LinkVar','None')+m.ident('PropertyName','None')+m.boolean('bWriteable',False)
    link+=m.integer('MinVars',1)+m.integer('MaxVars',1)+m.none
    variables=m.tag('VariableLinks','Array',I(1+len(links))+link+var[28:])
    out,_=g.outputs([('Completed',[],0.),('Aborted',[],0.)])
    p=variables+out+m.flt('PlayRate',1.)+m.boolean('bLooping',True)
    return g.node('SeqAct_Interp',p,refs+[exp,data],tail=I(0))

def install(s,g):
    banks={}
    for key,pt,scale,theta,roll,axis,period in getattr(s,'rotors',()):
        rotor=unit(g.m,key,pt,scale,theta,roll)
        banks.setdefault(period,[]).append((rotor,axis))
    if banks:
        (x,y,z),_=s.player
        g.touch((x,y,z+97),193,143,[spin(g,actors,period) for period,actors in banks.items()])

def rotor(s,x,y,z,size=1,turn=0,period=3.24,key=BLADES):
    if not hasattr(s,'rotors'):s.rotors=[]
    s.rotors.append((key,(x,y,z),size,turn,90 if key==BLADES else 0,1 if key==BLADES else 2,period))

def ceiling(s,x,y,top,drop,size=1,turn=0,period=3.24):
    # +90 degrees around X points the stock -Y pipe up. The pivot of
    # the subway blades is 18 cm above the centre of the moving hub.
    z=top-drop
    assert drop>=50 and size>0
    rotor(s,x,y,z,size,turn,period)
    prop(s,PIPE,(x,y,z-7*size),(.85*size,(drop+8*size)/256,.85*size),0,False,90)
    for h,k in ((top-3.5,1.8),(z-1,1.16)):
        prop(s,PIPEJOIN,(x,y,h),(k*size,1.4*size,k*size),0,False,90)
