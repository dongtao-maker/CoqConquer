import sys,glob; sys.path.insert(0,'/home/claude/tools')
from miniyaml import *
ra=sorted(glob.glob('/mnt/user-data/uploads/CoqConquer/engine/mods/ra/rules/*.yaml'))
ra=[f for f in ra if 'campaign' not in f and 'coop' not in f and 'disable' not in f]
ours=sorted(glob.glob(sys.argv[1]+'/rules/*.yaml'))
d=load(ra+ours)
ournames=[k for f in ours for k,_,_ in parse(f) if not k.startswith('^') and k not in('World',)]
for fac in ['dongtao','rodents']:
    prov=set(['~techlevel.infonly','~techlevel.low','~techlevel.medium','~techlevel.high','~techlevel.unrestricted'])
    mine=[n for n in ournames if n.startswith('dt_' if fac=='dongtao' else 'rd_')]
    for n in mine:
        r=resolve(d,n)
        for t,(v,f) in r.items():
            if t.split('@')[0]=='ProvidesPrerequisite':
                if 'Factions' in f and fac not in f['Factions']: continue
                if 'RequiresPrerequisites' in f: continue
                p=f.get('Prerequisite',n); prov.add(p); prov.add('~'+p)
        if 'Buildable' in r: pass
    print(fac,'provides',sorted(x for x in prov if not x.startswith('~')))
    for n in d:
        if n.startswith('^') or n in mine: continue
        r=resolve(d,n)
        if 'Buildable' not in r: continue
        pr=[p.strip() for p in r['Buildable'][1].get('Prerequisites','').split(',') if p.strip()]
        if not pr: continue
        ok=all((p.lstrip('!') not in prov) if p.startswith('!') else (p in prov or p.lstrip('~') in prov) for p in pr)
        if ok: print('  LEAK',fac,n,pr)
