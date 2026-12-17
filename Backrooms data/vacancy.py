"""Mirror's Edge: Backrooms — Floor 0. Standalone seeded map generator for the 2008 Steam release."""
from landmarks import *
from annex import reserve,waiting,service
from checks import reach
import hashlib
import ascent
import relief
import swing
import crossings
import east
import branches

DEFAULT=417017
REV=14
def actions(s,g):
    for args in s.swings:swing.install(g.m,*args)
    crossings.events(s,g)
    ascent.events(s,g)
    branches.events(s,g)
    from variations import interactions
    interactions(s,g)
    from threshold import change
    change(s,g)
    # A circuit fails as the player enters a particular opening in Records.
    w=s.wings[1]
    x,y=w.tripx,w.tripy
    g.touch((x,y,146),196,253,[g.delay(.52,s.switch('ballast',False)+[
        g.play(RELAY_OFF,vol=.182,pitch=.72),
        g.delay(4.15,s.switch('ballast',True)+[g.play(RELAY_ON,vol=.165,pitch=.812)])])])
    left,right,wall=s.substation
    for X in (left,right):
        g.touch((X,wall-1320,150),167,241,[g.delay(.81,s.switch('mains',False)+[
            g.play(RELAY_OFF,vol=.214,pitch=.795)])])
    x,y=s.concourse
    # The light banks shut down in sequence over the run, then resume.
    drops=[]
    # Once the player has left Records the seats face the wall on a return visit.
    if s.seated:
        drops.extend([g.toggle(s.seated,0,True),g.toggle(s.turned,1,True)])
    for i in range(5):
        bank='row'+str(i)
        drops.append(g.delay(.56+i*.56,s.switch(bank,False)+[g.delay(6.4-i*.39,s.switch(bank,True))]))
    g.touch((x+145,y,118),171,219,drops+[g.delay(.5,[g.play(RELAY_OFF,vol=.17,pitch=.651)])])
    w=s.wings[2]
    g.touch((s.lift_start+230,w.b,128),156,154,[g.play(LIFT_SWITCH,vol=.21,pitch=.854),
       g.delay(.74,[g.play(LIFT_TONE,vol=.255,pitch=.762)])])
    # Finish in the same place but a different state. The course stays playable.
    switch=g.toggle(s.circuits['after'][1],1,True)
    at_start=g.warp((258,s.wings[0].a,96),32768)
    for x,y,h in s.exits:
        g.touch((x-48,y,h+139),120,126,[switch,at_start],once=False,cooldown=2.8)

def geometry(seed=DEFAULT,step=13,quality=1,report=None):
    s=Plan(seed,step,quality)
    from threshold import choose,passage,court
    choose(s)
    ascent.configure(s)
    branches.configure(s)
    if report:s.report=report
    layouts=plan(seed)
    reserve(layouts,seed)
    s.layouts=layouts
    relief.reserve_runs(s)
    east.schedule(s)
    spans,first,second=crossings.plan(s)
    s.report('Framing the reception wing')
    s.wings=[Wing(layouts[0],s,0,0).draw()]
    w=s.wings[0]
    start=w.x-spans[0].span
    ascent.start(s,start,w.a)
    spans[0].build(s,start,w.a,117,231)
    waiting(s,w)
    x,y=east.reserve(w)
    if not first:x,y=spans[1].build(s,x,y,120,263)
    x,y=passage(s,x,y,0)
    if first:x,y=spans[1].build(s,x,y,120,263)
    s.report('Wiring the records wing')
    w=Wing(layouts[1],s,x,int(y-(layouts[1].start[1]+.5)*L)).draw()
    s.wings.append(w)
    service(s,w)
    x,y=east.reserve(w)
    if second==0:x,y=spans[2].build(s,x,y,117,231)
    x,y=passage(s,x,y,1)
    if second==1:x,y=spans[2].build(s,x,y,117,231)
    if s.section:
        from section import gallery
        x,y=gallery(s,x,y)
    else:x,y=hovel(s,x,y) if s.hall==0 else court(s,x,y)
    if second==2:x,y=spans[2].build(s,x,y,117,231)
    s.report('Placing the return corridors')
    w=Wing(layouts[2],s,x,int(y-(layouts[2].start[1]+.5)*L)).draw()
    s.wings.append(w)
    s.lift_start,y=spans[3].build(s,*east.reserve(w),177,249)
    departure(s,s.lift_start,y)
    # Brass number plate replaced by an impossible exit sign after one circuit.
    s.emit('ExitRev',(2,s.wings[0].a+29,266),(0,-58,0),(0,0,-21),kind=1)
    s.decals[-1]=('after',*s.decals[-1][1:])
    from variations import populate
    populate(s)
    for j in range(2):
        s.binds[('H','J')[j]]='ce Room'+str(j)
        s.binds[('K','L')[j]]='ce Big'+str(j)
    if s.change is not None:
        for key,code in zip('One Two Three Four Five Six Seven Eight Nine Zero'.split(),
                            'Before Beyond Found Face Recall PastJoin SecondLook InsideJoin Turn Entry'.split()):
            s.binds[key]='ce '+code
    s.report('Connecting the upper corridors')
    relief.construct(s)
    s.report('Opening both ways out')
    east.construct(s)
    s.report('Checked the office routes, running jumps and swing bars')
    return s
def compile_map(seed=DEFAULT,step=13,quality=1,report=None,debug=False):
    s=geometry(seed,step,quality,report)
    data=s.finish(actions,debug,1.)
    return s,data
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="Build a Mirror's Edge: Backrooms map without starting the game.")
    p.add_argument('seed',type=int,nargs='?',default=DEFAULT)
    p.add_argument('--step',type=int,default=13)
    p.add_argument('--quality',type=int,default=1)
    p.add_argument('--probe',action='store_true')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    assert a.step in range(8,25) and a.quality in range(3)
    if a.probe:
        s=geometry(a.seed,a.step,a.quality)
        s.probe(actions)
    else:
        s,data=compile_map(a.seed,a.step,a.quality)
        target=a.out or Path('BR_Vacancy_p.me1')
        if target.exists():raise FileExistsError(target)
        target.write_bytes(data)
        print(hashlib.sha256(data).hexdigest())
    for w in s.wings:print(w.z.name,len(w.z.rooms),'areas,',w.length,'m level path,',len(w.hums),'fluorescents')
