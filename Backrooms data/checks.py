"""Clearance checks for every generated wing.
A second pass measures the actual solids and tests floor-level connectivity.
Neither vaults nor slides count as a valid walking solution.
"""
from collections import deque
import math
from layout import L,between

def blocked(bb,radius=43):
    x,y,z,X,Y,Z=bb
    return z<192 and Z>5
def reach(wing,path=True,radius=43,step=15):
    z=wing.z
    H=z.h*L//step+1
    W=z.w*L//step+1
    wall=bytearray(W*H)
    wall[:W]=wall[-W:]=b'\1'*W
    wall[::W]=wall[W-1::W]=b'\1'*H
    def idx(c):return c[1]*W+c[0]
    def cell(x,y):
        return round((x-wing.x)/step),round((y-wing.y)/step)
    for bb in (*wing.solids,*wing.closed,*wing.voids,*wing.keepout):
        x,y,b,X,Y,T=bb
        if not blocked(bb):continue
        l,t=cell(x-radius,y-radius);r,d=cell(X+radius,Y+radius)
        lo=max(0,l);hi=min(W,r+1)
        if hi<=lo:continue
        part=b'\1'*(hi-lo)
        for row in range(max(0,t),min(H,d+1)):
            wall[row*W+lo:row*W+hi]=part
    end=cell(wing.X-60,wing.b)
    start=cell(wing.x+60,wing.a)
    a=idx(start);b=idx(end)
    assert not wall[a] and not wall[b],(z.name,start,end)
    q=deque([b]);wall[b]=2
    prev=[0]*len(wall)
    offsets=(-1,1,W,-W)
    while q:
        j=q.popleft()
        for offset in offsets:
            n=j+offset
            if not wall[n]:
                prev[n]=j
                wall[n]=2;q.append(n)
    def check(x,y):
        p,q=cell(x,y)
        return wall[q*W+p]==2
    points=[wing.cell(c) for c,room in z.which.items() if room]
    missed=[(x,y) for x,y in points if not check(x,y)]
    # The bespoke lobbies contain posts and a counter on some grid centers.
    # Each bay must have reachable standing space clear of those solids.
    for c in z.rooms[0].cells():
        x,y=wing.cell(c)
        if not any(check(x+i,y+j) for i in (0,-90,90,-135,135) for j in (0,-90,90,-135,135)):
            missed.append((x,y))
    assert wall[a]==2,('Exit sealed',z.name,z.seed)
    assert not missed,('Unreachable cell centers',z.name,z.seed,missed[:5])
    for edge in wing.barges:
        x,y=wing.edge(edge)
        for distance in [-100,100]:
            assert check(x+distance*(edge[0]=='x'),y+distance*(edge[0]=='y')),('Door obstructed',z.name,z.seed,edge)
    if not path:return
    # Build an optional paper plan using a route computed from the physical floor,
    # inset from the walls. Padded axes ensure even sharp turns leave room.
    trace=[];i=a;last=-1
    while i!=b:
        hop=prev[i]-i
        assert hop
        if hop!=last:trace.append((i%W*step,i//W*step))
        last=hop;i=prev[i]
    trace.append((end[0]*step,end[1]*step))
    wing.guide=trace
    wing.length=sum((abs(x-X)+abs(y-Y)) for (x,y),(X,Y) in zip(trace,trace[1:]))/100
    return trace

if __name__=='__main__':
    from wings import Plan,Wing,plan
    import time,sys
    now=time.perf_counter()
    for seed in range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2])):
        s=Plan(seed)
        for z in plan(seed):
            w=Wing(z,s,9000*z.index,0).draw()
            reach(w,False)
        if seed%50==0:print(seed,round(time.perf_counter()-now,2),'s',flush=True)
    print('PASS',sys.argv[2],'seeds',int(sys.argv[2])*3,'wings',round(time.perf_counter()-now,3),'s')
