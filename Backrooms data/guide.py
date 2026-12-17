"""Build a self-contained, optional paper map for one seed. No network or JS."""
from pathlib import Path
from checks import blocked
from layout import L
from html import escape
from relief import HELP
def num(v):return ('%.2f'%v).rstrip('0').rstrip('.')
def plate(w):
    # +X ahead at the entrance, +Y is to the right when facing that way.
    z=w.z;wide=z.w*L;high=z.h*L
    t=[]
    def box(x,y,X,Y,style):
        t.append(f'<rect class="{style}" x="{num(x)}" y="{num(y)}" width="{num(X-x)}" height="{num(Y-y)}"/>')
    def point(x,y,r,style):
        t.append(f'<circle class="{style}" cx="{num(x)}" cy="{num(y)}" r="{num(r)}"/>')
    def line(x,y,value,style='tag',anchor='middle'):
        t.append(f'<text class="{style}" x="{num(x)}" y="{num(y)}" text-anchor="{anchor}">{value}</text>')
    link=getattr(w,'link',None)
    branch=[]
    if link:
        branch=[w.cell(p) for p in reversed(link.p)]
        branch.extend(link.at(a,b)[:2] for a,b in link.trace)
        branch.extend(w.cell(p) for p in link.q)
    e=w.extension
    bends=[v for loop in e.loops if loop for v in loop.points]
    start=min([-370]+[b-w.y-320 for a,b in branch+bends])
    stop=max([high+215]+[b-w.y+320 for a,b in branch+bends])
    def side_route(k):
        loop=e.loops[k]
        if loop:
            p,q=loop.ports
            tail=[w.cell(p),*loop.points,w.cell(q)]
            points=' '.join(f'{num(a-w.x)},{num(b-w.y)}' for a,b in tail)
            t.append(f'<polyline class="loopline" points="{points}"><title>Side route between two office doors</title></polyline>')
            for x,y in [tail[1],tail[-2]]:point(x-w.x,y-w.y,64,'ring')
    t.append(f'<svg xmlns="http://www.w3.org/2000/svg" aria-label="{z.name} floor plan, entrance on the left" role="img" viewBox="-370 {start} {wide+740} {stop-start}">')
    t.append(f'<defs><pattern id="s{w.idx}" width="420" height="420" patternUnits="userSpaceOnUse"><path class="grid" d="M 0 420 L 0 0 420 0" fill="none"/></pattern></defs>')
    box(0,0,wide,high,'floor')
    t.append(f'<rect fill="url(#s{w.idx})" x="0" y="0" width="{wide}" height="{high}"/>')
    loft=z.loft
    def levels():
        # Use exactly the same coordinates on both sheets.
        for _,_,(x,y,X,Y) in w.views:
            box(x-w.x,y-w.y,X-w.x,Y-w.y,'aperture')
        if w.sill:
            x,y,X,Y,_,_=w.sill
            box(x-w.x,y-w.y,X-w.x,Y-w.y,'sill')
        fork=loft.fork
        fork_cells=list(fork.rect.cells())[::fork.sign*fork.uphill]
        for letter,cells in [('A',loft.flight),('B',fork_cells)]:
            (a,b),(i,j)=cells[:2]
            u,v=i-a,j-b
            x,y=(a+.5)*L,(b+.5)*L
            # The narrow ascent occupies the right half of the split.
            if letter=='B':x-=v*102;y+=u*102
            d=(len(cells)-1.26)*L
            turn={(1,0):0,(0,1):90,(-1,0):180,(0,-1):270}[u,v]
            t.append(f'<g class="ascent" transform="translate({x} {y}) rotate({turn})">')
            t.append(f'<path class="climb" d="M210 0 H{d} m-114 -83 l114 83 -114 83"/>')
            t.append('</g>')
            point(x+u*242,y+v*242,103,'letter')
            line(x+u*242,y+v*242+52,letter,'index')
    t.append('<g class="below">')
    for v in z.runs:
        if v.cut:
            a,b,A,B=v.cut.bounds(v,w)
            box(a-w.x+12,b-w.y+12,A-w.x-12,B-w.y-12,'rise')
            continue
        r=v.rect
        box(r.x*L+28,r.y*L+28,(r.x+r.w)*L-28,(r.y+r.h)*L-28,'rise')
    for a,b,c,A,B,C in w.solids:
        if not blocked((a,b,c,A,B,C)):continue
        if c>36:continue
        x,y,X,Y=a-w.x,b-w.y,A-w.x,B-w.y
        box(x,y,X,Y,'wall' if C>192 else 'ledge')
    for edge,g in z.gaps.items():
        if g.passable or g.kind=='annex':continue
        x,y,X,Y=w.gapbox(edge,t=28)
        style={'duck':'duck','barge':'barge','vault':'ledge'}[g.kind]
        box(x-w.x,y-w.y,X-w.x,Y-w.y,style)
    for a,b,c,A,B,C in w.keepout:
        box(a-w.x,b-w.y,A-w.x,B-w.y,'fixture')
    for a,b,c,A,B,C in w.voids:
        x,y,X,Y=a-w.x,b-w.y,A-w.x,B-w.y
        box(x,y,X,Y,'shaft')
        for d in (26,56):
            box(x+d,y+d,X-d,Y-d,'layer')
    for i in z.bays:
        x=(i+.5)*L
        t.append(f'<path d="M{x-64} -78 l64 -86 64 86" class="spur"/>')
        line(x,-239,'WAITING' if not w.idx else 'SERVICE','sub')
    side_route(0)
    t.append('<polyline class="route" points="'+' '.join(f'{num(x)},{num(y)}' for x,y in w.guide)+'"/>')
    levels()
    for j,v in enumerate(z.runs,1):
        x,y=v.point((v.cut.near+v.cut.far)*.5 if v.cut else L*v.length*.5)
        title,hint=instruction(v)
        if v.cut and v.cut.dip:
            a,b=v.point(v.cut.grip)
            t.append(f'<g class="insetbar" transform="translate({a} {b}) rotate({90*v.axis})"><path class="grip" d="M0 -152V152 M-28 -140H28 M-28 140H28"/></g>')
        t.append(f'<a href="#tip{w.idx}-{j}"><title>{escape(title)} · {escape(hint)}</title>')
        point(x,y,112,'num')
        line(x,y+53,str(j),'index')
        t.append('</a>')
    x,y=w.guide[0]
    point(x,y,78,'in')
    t.append(f'<path d="M{x-21} {y-42}l71 42 -71 42z" class="arrow"/>')
    line(-111,y+35,'IN','in-text','end')
    x,y=w.guide[-1]
    point(x,y,68,'out')
    line(wide+66,y+35,'OUT','out-text','start')
    t.append('</g><g class="above">')
    for i,j in sorted(loft.deck):
        box(i*L,j*L,(i+1)*L,(j+1)*L,'landing')
    side_route(1)
    if branch:
        points=' '.join(f'{num(a-w.x)},{num(b-w.y)}' for a,b in branch)
        t.append(f'<polyline class="shortcut" points="{points}"><title>{link.name}</title></polyline>')
        for a,b in [branch[0],branch[-1]]:point(a-w.x,b-w.y,71,'endcap')
    levels()
    y=(e.port[1]+.5)*L
    def track(points):return ' '.join(f'{(i+.5)*L},{(j+.5)*L}' for i,j in points)
    t.append(f'<polyline class="joining" points="{track(loft.route)}"><title>Between A and B</title></polyline>')
    t.append(f'<polyline class="loftpath" points="{track(e.path)} {wide},{y}"><title>From ramp A to the upper way out</title></polyline>')
    point(wide-27,y,83,'out highout')
    t.append(f'<path d="M{wide-51} {y-41}l66 41 -66 41z" class="arrow"/>')
    line(wide+84,y+35,'OUT','out-text','start')
    if loft.rail:
        slot,(_,dy)=loft.rail
        x,y,X,Y=loft.opening(w,slot)
        distance=num(max(X-x,Y-y)/100)
        poles=loft.poles(w)
        t.append(f'<g class="swingbar"><title>{len(poles)} swing {"bars" if len(poles)>1 else "bar"} · {distance} m</title>')
        for a,b in poles:
            t.append(f'<g transform="translate({a-w.x} {b-w.y}) rotate({90*dy})"><path d="M0 -155V155 M-36 -134H36 M-36 134H36" class="grip"/><path class="arc" d="M-242 0H-80 M80 0H242"/></g>')
        t.append('</g>')
    t.append('</g></svg>')
    return ''.join(t)

def instruction(v):
    if v.cut and v.cut.dip:
        return 'Downhill swing',('Keep your speed down the incline. Angle into a side wall and jump just before the edge. '
             'Let the wallrun carry you into the bar, then jump on the forward swing to the higher carpet.')
    return v.name,HELP[v.name]

def crossing(c,index):
    """Orient each cut in the carpet like the floor plan. The opening and
    the left/right steps in the far bank come from the playable geometry."""
    stage=('Before Reception','Between Reception and Records','Between Records and Returns','Lower route only · before the lift')[index]
    near,far=c.reach
    d=num(near/100)+' m'
    if c.combo=='wall':
        move='Wallrun into a swing'
        side,other=('right','left') if c.side>0 else ('left','right')
        help=(f'Approach the {side} wall at a shallow angle. Jump onto it near the lip and keep running into the bar. '
              f'Jump on the forward swing to land {num(c.rise/100)} m higher. To go back, take the stairs on the {other} before the slope.')
    elif c.combo=='pair':
        move='Double swing'
        help=(f'Run straight at the first bar and jump at the lip. The second grip is {num(c.pitch/100)} m ahead. '
              'Keep facing forward and tap jump once on each forward swing.')
    elif c.kind=='swing':
        move='Swing'
        help='Aim at the middle of the bar. Jump just before the edge and jump again as you swing forward.'
    elif c.kind=='split':
        move='Stepped jump'
        d+=' / '+num(far/100)+' m'
        side='left' if c.strips[0][2]==c.b else 'right'
        help=f'The {side} side is closer. On the longer side you may catch the edge. Jump again to pull up.'
    else:
        move='Running jump'
        help='Give yourself a full run-up. Keep moving forward and jump just before the carpet ends.'
    if c.out_y!=c.y:
        exit='left' if c.out_y<c.y else 'right'
        help+=f' The way out is on the {exit}.'
    r=c.width
    x=c.x;X=c.X
    diagram=[f'<svg class="cut" role="img" aria-label="{move} from left to right" viewBox="{x-220} {c.lo-113} {c.span+440} {r+226}">',
        f'<rect class="cutout" x="{x}" y="{c.lo}" width="{c.span}" height="{r}"/>',
        f'<rect class="bank" x="{x}" y="{c.lo}" width="{c.before}" height="{r}"/>']
    for v,V,u in c.strips:
        diagram.append(f'<rect class="bank" x="{u}" y="{v}" width="{X-u}" height="{V-v}"/>')
    diagram.append(f'<path class="way" d="M{x-130} {c.y}h974 m-190 -120 l190 120 -190 120 M{X-719} {c.out_y}h860 m-190 -120 l190 120 -190 120"/>')
    if c.combo=='wall':
        lip,foot,top,mid,p,end=c.gallery
        offset=min(c.lo,mid)
        diagram[0]=f'<svg class="cut" role="img" aria-label="{move} from left to right, stairs return above the gap" viewBox="{x-220} {offset-260} {c.span+440} {r+802}">'
        edge=c.y+c.side*(c.near-58)
        diagram.append(f'<path class="approach" d="M{x+909} {c.y} L{c.a} {edge} H{c.bar[0]} L{c.b+620} {edge}"/>')
        diagram.append(f'<path class="arc" d="M{foot+238} {c.y} V{mid} H{lip-148} V{c.y}"/>')
        for i in range(4):
            diagram.append(f'<path class="step" d="M{top+i*(foot-top)/4} {mid-103}v206"/>')
    for a,b,_ in c.poles:
        diagram.append(f'<path class="grip" d="M{a} {b-c.grip/2}v{c.grip} M{a-65} {b-c.grip/2}h130 M{a-65} {b+c.grip/2}h130"/>')
    diagram.append('</svg>')
    return f'<section class="crossing"><div>{"".join(diagram)}</div><div><p class="micro">{stage.upper()}</p><h3>{move} <span>· {d}</span></h3><p>{help}</p></div></section>'

def offshoots(w,level):
    """Optional spoilers only. Read the route tags and actual floor pair
    from the finished map so an unavailable route is never advertised."""
    s=w.s
    out=[]
    def note(heading,description):
        out.append(f'<p class="detour"><b>{escape(heading)}</b> &nbsp; {escape(description)}</p>')
    for link in s.links14:
        a,b=link.pair
        if b in w.extension.rooms[level]:a,b=b,a
        if a in w.extension.rooms[level]:
            way='the round opening' if level else 'the low opening in the side wall'
            to='down' if level else 'up'
            note('Between floors',f'In {a.name}, take {way}. The sloping passage leads {to} to {b.name}.')
    if w.idx<2:
        n=str(w.idx)
        routes={c.tag:c for c in s.routes}
        q=routes.get('Pass'+n) or routes.get('Spur'+n)
        if q:
            opening={'circle':'a round opening','high':'a raised opening you can climb into','low':'a corner passage'}[q.ports[0][-1]]
            end='It rejoins the next corridor.' if q.form=='shortcut' else 'You’ll have to turn around at the end.'
            note('After the merge',f'Look for {opening}. {end}')
        if 'Breach'+n in routes:
            note('Broken corridor','A second opening leads over gaps to a sheer drop. The hallway on the far side is out of reach.')
        if s.fan_floor==w.idx:
            note('Still air','Under the turning fans, a high opening and a round one lead to opposite ends of a single passage.')
        if w.idx==1:
            wall='right' if routes['Rift'].k>0 else 'left'
            note('Concourse',f'As you enter, the {wall} wall has a passage leading to a series of jumps and a chasm. The other side connects two corners of the hall.')
    return ''.join(out)

def landmarks(w):
    """Read the actual order of the built rooms, including the room after
    a merge and the route with no lift. The names stay folded on first load."""
    e=w.extension
    result=[]
    for level,style in enumerate(('below','above')):
        line=[c.name for c in e.rooms[level] if c.name!='Low season']
        if e.high_tropical and level:line.append('Low season')
        if e.dock:
            line.append(e.dock.name)
            if e.tropical:line.append('Low season')
        elif level:
            line.extend((e.upper_end.name,'White doorway'))
        else:
            if e.tropical:line.append('Low season')
            line.extend(('Last crossing','Lift','Freestanding stair','White doorway'))
        loop=e.loops[level]
        hint=f'<p class="detour"><b>Side loop</b> &nbsp; {escape(loop.room.name)}</p>' if loop else ''
        names=''.join('<li>'+escape(name)+'</li>' for name in line)
        result.append(f'<div class="{style}"><ol class="rooms">{names}</ol>{hint}{offshoots(w,level)}</div>')
    return '<details class="landmarks"><summary>Reveal rooms beyond OUT</summary>'+''.join(result)+'</details>'

def html(s):
    seed='%06d'%s.seed
    panels=[]
    from arrivals import EXTRA
    from ascent import FRONTS
    entry=(
        'The narrow strips between the twenty holes hold your weight. Follow the middle strip to the low opening.',
        'Vault the counter under the open arch in the middle. Look one window to the side for the next open arch.',
        'Slide under the hanging walls and vault the counter between them.',
        'Try alternating vaults and slides down the center, or weave around the columns.',
        'Run up the sloping carpet, crouch through the slot and drop past the chair.',
        'Cross the empty hall. Keep the chair beside you and head toward the single opening in the far wall.')[s.front] if s.front<6 else EXTRA[s.front-6][1]
    goals=(
        ('Look for an open frame marked 017.',f'<strong>{escape(FRONTS[s.front])}</strong> · {escape(entry)}'),
        ('Find the opening marked LOBBY.', 'After Records, follow the edge of the concourse to the opening marked 00.'),
        ('Find the green EXIT.', 'Follow the lower halls past the night desk. Cross the last gap, pass through the lift and climb the freestanding stairs to the white doorway.'))
    for i,w in enumerate(s.wings):
        z=w.z;goal,detail=goals[i]
        uppergoal=('Take the 017 doorway upstairs.','Take the LOBBY doorway upstairs.','Take the green EXIT upstairs.')[i]
        onward=('The two paths meet again before the next wing.' if i<2 else
                'Follow the bright hallway around the corner to the other white doorway. This route skips the lift and returns to the same place.')
        loopnote=''.join(f'<p class="caption {style}"><b class="metal">Gold loop</b> · Two side doors lead into the same room from different ends.</p>'
                         for loop,style in zip(w.extension.loops,('below','above')) if loop)
        shortcut=''
        if hasattr(w,'link'):
            hint=('Turn twice at the clock. Climb the ledges and wallrun over the hall you came through, or balance on the narrow strip.',
                  'Leave the stairs halfway up. Jump sideways onto the carpet beside the windows, then across to the last landing.',
                  'Crouch before the ceiling reaches you. Stand up at the windows, jump the break in the carpet and vault the counter.')[w.link.kind]
            shortcut=f'<p class="caption above"><b style="color:#ddbdfc">{w.link.name} · violet path</b><br>{hint}</p>'
        if w.sill:shortcut+='<p class="caption">The striped end of an opening has a ledge for climbing between floors.</p>'
        if z.loft.rail:
            if len(z.loft.poles(w))==2:
                title='Double swing · 11.98 m'
                hint='Aim straight along the opening. Jump off the first bar into the second, then jump forward again.'
            else:
                title='Swing · 6.9 m'
                hint='Jump to catch the bar, then jump on the forward swing.'
            shortcut+=f'<p class="caption above"><b class="metal">{title}</b><br>{hint} A miss drops you back into the hall below.</p>'
        connections=(crossing(s.crossings[0],0) if not i else '')+crossing(s.crossings[i+1],i+1)
        key=''.join(f'<div id="tip{i}-{j}" class="tip"><b>{j}</b><div><strong>{escape(name)}</strong><p>{escape(hint)}</p></div></div>' for j,(name,hint) in enumerate(map(instruction,z.runs),1))
        panels.append(f'''<article id="p{i}">
        <div class="rail"><div><p class="micro">WING 0{i+1} &nbsp; / &nbsp; {len(z.fields)} OPEN AREAS</p><h2>{z.name}</h2>
        <div class="below"><p class="goal">{goal}</p><p>{detail}</p></div>
        <div class="above"><p class="goal">Upper floor &nbsp; +{num(w.upper/100)} m</p>
        <p>{uppergoal} {onward}</p></div></div>
        <div><ul class="below"><li><i class="dot first"></i>Arrival</li><li><i class="dot last"></i>Way out</li>
        <li><i class="gold"></i>Vault</li><li><i class="blue"></i>Duck or slide</li>
        <li><i class="door"></i>Barge door</li><li><i class="well"></i>Open shaft</li></ul>
        <label class="switch" for="route"><i></i><span class="below">Show route through offices</span><span class="above">Show upper way out</span></label>
        <p class="caption">Arrows point uphill. A spans the hallway. B climbs beside challenge {z.runs.index(z.loft.fork)+1} on the right as you face uphill.</p>
        <p class="caption below">Dashed outlines show openings overhead. The route can cross gaps. Select a number for a movement tip.</p>
        <p class="caption below">To barge, use Attack when you reach a red door with a silver kick plate.</p>
        <p class="caption above">The solid route connects ramp A to OUT. The dotted branch connects B. Dashed rectangles open onto the halls below.</p>
        {loopnote}{shortcut}</div>
        </div><div class="diagram"><div class="drawing">{plate(w)}</div>{landmarks(w)}</div>
        <div class="tips below">{connections}</div>
        <section class="tips below"><p class="micro">PARKOUR &nbsp; / &nbsp; {z.name.upper()}</p><div class="list">{key}</div></section></article>''')
    return DOC.replace('@SEED@',seed).replace('@PANELS@',''.join(panels))
DOC="""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mirror's Edge: Backrooms · Floor plan @SEED@</title>
<style>
:root{color-scheme:dark;--bg:#161712;--paper:#efe9d2;--warm:#f7d673;--muted:#c2beaf;--rule:#474839;--teal:#a2e4da;--blue:#83bcda}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--paper);font:16px/1.46 "Segoe UI",Arial,sans-serif}
main{max-width:1180px;padding:36px 5% 40px;margin:auto}header{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;border-bottom:1px solid var(--rule);padding-bottom:20px}
h1,h2,p{margin:0}h1,h2{font-family:Bahnschrift,"Segoe UI",sans-serif;letter-spacing:-.025em;line-height:1.1}h1{font-size:clamp(28px,5vw,63px);font-weight:650}h2{font-size:36px;margin:8px 0 20px}
p{color:var(--muted)}.micro,.seed,nav,.caption{font:13px/1.4 Consolas,monospace;letter-spacing:.085em}.micro{color:var(--warm);margin-bottom:8px}.seed{font-size:clamp(18px,3vw,32px);color:var(--warm);white-space:nowrap;line-height:1.1}#id{text-align:right}
input{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}nav{display:flex;gap:12px;flex-wrap:wrap;font-size:15px;letter-spacing:0;margin:18px 0 20px}
nav label,.switch{border:1px solid var(--rule);padding:10px 16px;cursor:pointer;user-select:none}
nav label:hover,.switch:hover{border-color:var(--warm);color:var(--warm)}
#a:checked~nav [for=a],#b:checked~nav [for=b],#c:checked~nav [for=c]{background:var(--warm);color:var(--bg)}
#a:focus-visible~nav [for=a],#b:focus-visible~nav [for=b],#c:focus-visible~nav [for=c],#route:focus-visible~article .switch{outline:3px solid var(--teal);outline-offset:3px}
article{display:none;gap:clamp(16px,3.2vw,46px);grid-template-columns:minmax(210px,25%) auto;align-items:start}
#a:checked~#p0,#b:checked~#p1,#c:checked~#p2{display:grid}.rail{display:flex;flex-direction:column;gap:26px;padding:16px 0}
.goal{color:var(--paper);margin-bottom:10px;font-size:18px;font-weight:600}
ul{margin:0 0 20px;padding:0;list-style:none;display:flex;flex-flow:row wrap;gap:7px 18px}
li{display:flex;align-items:center;gap:10px;color:var(--muted);font-size:14px;min-width:42%}
i{display:inline-block;width:15px;height:6px;background:var(--warm)}.dot{border-radius:50%;width:11px;height:11px;margin:0 2px}.last{background:var(--teal)}.blue{background:var(--blue)}
.switch{display:flex;gap:9px;align-items:center;font-weight:600;font-size:14px;line-height:1.15;letter-spacing:0}.switch i{width:16px;height:16px;background:transparent;border:1px solid var(--muted);flex:none}
#route:checked~article .switch i{background:var(--teal);box-shadow:inset 0 0 0 3px var(--bg)}
.caption{font-size:12px;letter-spacing:0;margin-top:10px;color:#aaa994}
.door{height:7px;background:#ff5848;border:1px solid #ffa89a}.well{height:14px;background:#050604;border:2px solid #c5a6fa;box-shadow:inset 0 0 0 2px #131020,inset 0 0 0 3px #725695}
.barge{fill:#ff5848;stroke:#ffae9e;stroke-width:10}.fixture{fill:#918f80;stroke:#c2bdac;stroke-width:4}.shaft{fill:#070608;stroke:#c5a6fa;stroke-width:15}.layer{stroke:#8067a5;stroke-width:8;fill:none}
.drawing{border:1px solid var(--rule);padding:6px 0 10px;background:#20221c}
svg{width:100%;display:block}.floor{fill:#20221c}.grid{stroke:#3f4238;stroke-width:5}.wall{stroke:#d8d4bf;stroke-width:6;fill:#d8d4bf}.ledge{fill:#f5c45f}.duck{fill:var(--blue)}.in{fill:var(--warm)}.out{fill:var(--teal)}.arrow{fill:#312801}
svg text{font:bold 99px Consolas,monospace;letter-spacing:0;fill:var(--paper)}.sub{font-size:79px;letter-spacing:4px;fill:#bbbca7}.in-text{fill:var(--warm)}.out-text{fill:var(--teal)}
.route{display:none;stroke-width:26;fill:none;stroke-linecap:round;stroke-linejoin:round;stroke:var(--teal)}#route:checked~article .route{display:block}
.spur{fill:none;stroke:var(--muted);stroke-width:20}
.above,.loftpath,.joining,#upper:checked~article .below{display:none}
#upper:checked~article .above,#route:checked~article .loftpath,#route:checked~article .joining{display:block}
.loopline,.joining{stroke:var(--warm);fill:none;stroke-linecap:round;stroke-linejoin:round;stroke-width:51}
.ring{fill:#332d1d;stroke:var(--warm);stroke-width:23}.highout{stroke:#15332e;stroke-width:18}
.joining{stroke:#235b58;stroke-width:31;stroke-dasharray:26 57}
.diagram{min-width:0}.landmarks{border:1px solid var(--rule);margin-top:10px;padding:0 17px}
.landmarks summary{cursor:pointer;color:var(--teal);font-size:14px;padding:13px 0;font-weight:600}
.landmarks summary:focus-visible{outline:2px solid var(--teal)}.landmarks summary:hover{color:var(--warm)}
.rooms{padding:0;margin:0 0 12px;display:flex;flex-wrap:wrap;gap:6px 12px}
.rooms li{min-width:0;color:var(--paper)}.rooms li+li::before{content:"→";color:var(--teal)}
.detour{font-size:14px;margin:6px 0 14px}.detour b{color:var(--warm)}
@media(max-width:850px){.diagram{grid-row:1}}
nav [for=upper]{margin-left:auto;color:var(--teal);border-color:#619a90}
nav [for=upper]::before{content:"↑  "}#upper:checked~nav [for=upper]::before{content:"✓  "}
#upper:checked~nav [for=upper]{background:var(--teal);color:var(--bg)}
#upper:focus-visible~nav [for=upper]{outline:3px solid var(--teal);outline-offset:3px}
.landing{fill:#b9b8a0;stroke:#cdcbb5;stroke-width:6}
.sill{fill:#af91cf;stroke:#3d2e50;stroke-width:42;stroke-dasharray:32 32}
.shortcut{fill:none;stroke:#b694da;stroke-width:81;stroke-linejoin:round;stroke-linecap:round}.endcap{fill:#dec2fa;stroke:#442956;stroke-width:17}
.aperture{stroke:var(--teal);stroke-width:19;stroke-dasharray:50 33;fill:#79d4c91c}
.crossing{display:grid;grid-template-columns:clamp(150px,25%,220px) 1fr;align-items:center;gap:10px 32px;border-top:1px solid var(--rule);padding:16px 0}
.crossing h3{margin:0 0 5px;font-size:19px;line-height:1.3}.crossing h3 span{font-weight:400;color:var(--muted)}
.crossing p:not(.micro){font-size:15px;max-width:66ch}.crossing .micro{margin-bottom:4px}
.cut{width:100%;height:auto;display:block;max-height:120px}.cutout{fill:#090a08;stroke:#635f4d;stroke-width:37}.bank{fill:#847f61}
.way,.grip,.arc{fill:none;stroke:var(--warm);stroke-linecap:round;stroke-width:52}.way{stroke:#fcf6df;stroke-width:58;stroke-linejoin:round}
.arc{stroke-width:21;stroke-dasharray:22 46}.metal{color:var(--warm)}
.approach,.step{fill:none;stroke:#f8f2d8;stroke-width:42;stroke-linecap:round}.step{stroke:#dfb9fa;stroke-width:47}
.cut .arc{stroke:#dfb9fa;stroke-width:37;stroke-dasharray:76 86}.insetbar .grip{stroke-width:46}
@media(max-width:550px){.crossing{grid-template-columns:1fr}.cut{max-width:210px}}
.above .aperture{fill:#111612}.loftpath,.climb{stroke:#235b58;stroke-width:37;stroke-linecap:round;stroke-linejoin:round;fill:none}
.climb{stroke:var(--teal);stroke-width:30}.letter{fill:var(--teal);stroke:#20332c;stroke-width:12}
.rise{fill:#343040;stroke:#8d77aa;stroke-width:10}.num{fill:#d1b1fb;stroke:#30253b;stroke-width:16}.index{font-size:152px;fill:#231830}
svg a:hover .num,svg a:focus .num{fill:#fff}
.tips{grid-column:1/-1}.list{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,238px),1fr));gap:12px 22px}
.tip{display:flex;gap:10px;border-top:1px solid var(--rule);font-size:15px;padding:15px 4px;scroll-margin:16px}.tip b{color:#d1b1fb;font-family:Consolas,monospace}.tip p{font-size:14px;margin-top:4px}.tip:target{outline:1px solid #d1b1fb;background:#332942}
footer{margin-top:24px;border-top:1px solid var(--rule);padding:17px 0;color:var(--muted);font-size:14px}
@media(max-width:850px){main{padding:22px 4%}article{grid-template-columns:100%}.rail{display:grid;grid-template-columns:1fr 1fr;gap:23px;padding:0}.drawing{grid-row:1}h2{font-size:29px;margin-bottom:10px}nav label{padding:9px 13px}nav{gap:6px}li{min-width:auto}}
@media(max-width:550px){.rail{grid-template-columns:1fr}.micro{font-size:11px}.seed{font-size:16px}nav{font-size:13px}nav label{padding:8px 10px}header{gap:4px}}
</style></head>
<body><main><header><div><p class="micro">MIRROR'S EDGE: BACKROOMS &nbsp; / &nbsp; LEVEL 0</p><h1>Floor plan</h1></div><div id="id"><p class="micro">LAYOUT SEED</p><div class="seed">@SEED@</div></div></header>
<input type="radio" name="wing" id="a" aria-label="Reception" checked><input type="radio" name="wing" id="b" aria-label="Records"><input type="radio" name="wing" id="c" aria-label="Returns"><input type="checkbox" id="route" aria-label="Show route through offices">
<input type="checkbox" id="upper" aria-label="Show upper floor">
<nav aria-label="Select wing and floor"><label for="a">01 &nbsp; Reception</label><label for="b">02 &nbsp; Records</label><label for="c">03 &nbsp; Returns</label><label for="upper">Upper floor</label></nav>
@PANELS@
<footer>Mirror’s Edge &nbsp;·&nbsp; Single player &nbsp;·&nbsp; Each wing has a way forward on both floors. Use the room list to see what follows the edge of the map. Either white doorway brings you back to the start.</footer>
</main></body></html>"""
