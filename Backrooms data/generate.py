"""Build one native level or an optional floor plan. No game settings are read here."""
from pathlib import Path
import sys,hashlib,struct
from vacancy import geometry,actions,DEFAULT,REV
from guide import html

def build(seed,mode,target):
    if seed<0 or seed>999999:raise ValueError("Use a seed from 0 to 999999.")
    if mode not in ('plan','map','check'):raise ValueError("Unknown build mode")
    def tell(*args):
        if isinstance(args[0],str):print(args[0],flush=True)
        elif 'materials' in args:print('Preparing surfaces',flush=True)
        elif 'occluders,' in args:print('Baking the light and shadows',flush=True)
        elif 'lightmaps' in args:print('Assembling the level',flush=True)
    step,quality=(11,2) if seed==DEFAULT else (13,1)
    s=geometry(seed,step,quality,report=tell)
    assert len(s.changed)==int(s.change is not None) and len(s.stages)==2
    assert len(set(s.acts))==3 and len({w.z.profile for w in s.wings})==3
    assert sorted(c.kind for c in s.crossings)==['jump','split','swing','swing']
    inline=sum(bool(t.cut and t.cut.dip) for t in s.traversals)
    assert len(s.swings)==inline+sum(len(c.poles) for c in s.crossings)+sum(len(w.z.loft.poles(w)) for w in s.wings)
    if mode=='check':
        s.check_materials()
        return s
    if mode=='plan':
        page=html(s)
        with target.open('x',encoding='utf8',newline='\n') as f:f.write(page)
    else:
        data=s.finish(actions,False,1.)
        assert bool(s.circuits['partition'][0])==(s.change is not None)
        names={k[0] for k in s.m.exports}
        assert not names.intersection({'SeqEvent_Console','SeqAct_ConsoleCommand','TdBotPawn','TdBotFactory','SeqAct_ActorFactory'})
        assert {n for n in names if n.startswith('Td')}=={'TdCheckpoint','TdPlayerStart','TdSwingVolume'}
        assert sum(e[0]=='TdSwingVolume' for e in s.m.exports)==len(s.swings)>=2
        assert data[:4]==b'\xc1\x83\x2a\x9e' and len(data)>30_000_000
        with target.open('xb') as f:f.write(data)
        print('SHA256 '+hashlib.sha256(data).hexdigest(),flush=True)
    return s
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit("Expected mode, seed and output path.")
    build(int(sys.argv[2]),sys.argv[1],Path(sys.argv[3]))
