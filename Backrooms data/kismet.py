"""Tiny UE3 Kismet graph builder. No external runtime."""
from me1 import *
from surface import *
class Logic:
    def __init__(self,m):
        self.m=m; self.seq=m.make("Sequence","Main_Sequence",m.lev);m.sequences.append(self.seq)
        self.nodes=[];self.cache={}
    def node(self,c,p=b'',deps=(),v=1,tail=b''):
        m=self.m
        j=m.make(c,None,self.seq)
        self.nodes.append(j)
        m.adddep(self.seq,j);m.adddep(j,self.seq)
        for d in deps:m.adddep(j,d)
        p+=m.integer('ObjInstanceVersion',v)+m.obj('ParentSequence',self.seq)
        p+=m.integer('ObjPosX',(len(self.nodes)%16)*300)+m.integer('ObjPosY',(len(self.nodes)//16)*200)
        m.set(j,p,tail)
        return j
    def end(self):
        self.m.set(self.seq,self.m.refs('SequenceObjects',self.nodes))
    def var(self,actor):
        if actor not in self.cache:
            self.cache[actor]=self.node('SeqVar_Object',self.m.obj('ObjValue',actor),[actor]) if actor else self.node('SeqVar_Player')
        return self.cache[actor]
    def variables(self,items):
        m=self.m;chunks=[];refs=[]
        for name,prop,actors in items:
            v=[self.var(a) for a in actors]
            c=m.asset("Class","Engine.SeqVar_Object",'Core')
            refs+=v+[c]
            p=m.obj('ExpectedType',c)+m.refs('LinkedVariables',v)+m.string('LinkDesc',name)+m.ident('LinkVar','None')+m.ident('PropertyName',prop)
            p+=m.boolean('bWriteable',False)+m.integer('MinVars',1)+m.integer('MaxVars',255)+m.none
            chunks.append(p)
        return m.arr('VariableLinks',chunks),refs
    def outputs(self,items):
        m=self.m;chunks=[];deps=[]
        for name,links,dt in items:
            sub=[]
            for target in links:
                j,ix=target if isinstance(target,tuple) else (target,0)
                sub.append(m.obj('LinkedOp',j)+m.integer('InputLinkIdx',ix)+m.none)
                deps.append(j)
            p=m.arr('Links',sub)+m.string('LinkDesc',name)+m.flt('ActivateDelay',dt)+m.none
            chunks.append(p)
        return m.arr('OutputLinks',chunks),deps
    def touch(self,pos,r,h,links,once=True,exits=(),wait=0.,cooldown=.15):
        m=self.m
        j=m.actor('Trigger')
        c=m.component(j,'CylinderComponent','CollisionCylinder',m.flt('CollisionRadius',r)+m.flt('CollisionHeight',h)+m.boolean('CollideActors',True)+m.boolean('BlockZeroExtent',False))
        m.complete(j,m.obj('CylinderComponent',c)+m.obj('CollisionComponent',c),pos)
        out,dep=self.outputs([('Touched',links,wait),('UnTouched',exits,0.)])
        e=m.obj('Originator',j)+m.integer('MaxTriggerCount',1 if once else 0)+m.flt('ReTriggerDelay',cooldown)+m.boolean('bForceOverlapping',False)
        return self.node('SeqEvent_Touch',e+out,[j]+dep)
    def console(self,name,links):
        m=self.m
        out,dep=self.outputs([('Out',links,0.)])
        return self.node('SeqEvent_Console',m.ident('ConsoleEventName',name)+m.integer('MaxTriggerCount',0)+m.boolean('bPlayerOnly',False)+out,dep)
    def loaded(self,links,delay=0.):
        out,dep=self.outputs([('Out',links,delay)])
        return self.node('SeqEvent_LevelLoaded',out,dep)
    def delay(self,secs,links):
        m=self.m
        out,dep=self.outputs([('Out',links,0.)])
        return self.node('SeqAct_Delay',m.flt('Duration',secs)+m.flt('DefaultDuration',secs)+out,dep)
    def action(self,kind,targets,props=b'',deps=(),outs=(),extra=(),v=1,wait=0.):
        m=self.m
        var,dp=self.variables([('Target','Targets',targets),*extra])
        p=props+var
        if outs:
            out,d=self.outputs([('Out',outs,wait)])
            p+=out;dp+=d
        return self.node(kind,p,list(deps)+dp,v=v)
    def point(self,pos,yaw=0,pitch=0):
        m=self.m;j=m.actor('TargetPoint')
        m.complete(j,loc=pos,yaw=yaw,pitch=pitch)
        return j
    def warp(self,pos,yaw=None,outs=(),pitch=0):
        d=self.point(pos,yaw or 0,pitch)
        return self.action('SeqAct_Teleport',[0],self.m.boolean('bUpdateRotation',yaw is not None),outs=outs,extra=[('Destination','None',[d])])
    def toggle(self,actors,on=2,hidden=False):
        return self.action('SeqAct_ToggleHidden' if hidden else 'SeqAct_Toggle',actors),on
    def swap(self,actors,mat,idx=0):
        return self.action('SeqAct_SetMaterial',actors,self.m.integer('MaterialIndex',idx)+self.m.obj('NewMaterial',mat),[mat])
    def play(self,cue,target=0,vol=1.,pitch=1.,fade=0.):
        m=self.m
        snd=m.asset('SoundCue',cue)
        return self.action('SeqAct_PlaySound',[target],m.obj('PlaySound',snd)+m.flt('VolumeMultiplier',vol)+m.flt('PitchMultiplier',pitch)+m.flt('FadeInTime',fade),[snd],v=2)
def color(m,key,clr):return m.st(key,'Color',bytes((*clr[::-1],255)))
def pointlight(m,pos,clr=(255,222,150),gain=1.4,radius=540,on=True,movable_only=False):
    j=m.actor('PointLightToggleable')
    p=m.flt('Brightness',gain)+color(m,'LightColor',clr)+m.flt('Radius',radius)+m.flt('FalloffExponent',2.25)+m.boolean('bEnabled',on)+m.boolean('CastShadows',False)
    p+=m.st('LightingChannels','LightingChannelContainer',m.boolean('bInitialized',True)+m.boolean('Static',not movable_only)+m.boolean('BSP',not movable_only)+m.boolean('Dynamic',True)+m.none)
    p+=m.guid('LightGuid','lamp'+str(j))+m.guid('LightmapGuid','lm'+str(j))
    c=m.component(j,'PointLightComponent','PointLightComponent0',p,I(0,0),inherited=True)
    m.complete(j,m.obj('LightComponent',c),pos)
    return j
def fog(m,clr,density=.0001,brightness=.1,start=50,top=2500):
    j=m.actor('HeightFog')
    p=m.flt('Density',density)+m.flt('Height',top)+m.flt('LightBrightness',brightness)+color(m,'LightColor',clr)+m.flt('StartDistance',start)
    c=m.component(j,'HeightFogComponent','HeightFogComponent0',p)
    m.complete(j,m.obj('Component',c),(0,0,top))
    return j
