import glob,sys
from miniyaml import load,resolve
RA='/mnt/user-data/uploads/CoqConquer/engine/mods/ra/rules/'
O='/mnt/user-data/outputs/cq/mods/coqconquer/rules/'
order=['defaults','player','world','ships','aircraft','infantry','vehicles','structures','misc','civilian','decoration','husks','palettes','fakes','ai']
files=[RA+f+'.yaml' for f in order]+sorted(glob.glob(O+'*.yaml'))
d=load(files)
for n in sorted(d):
    if not (n.startswith('dt_') or n.startswith('rd_')): continue
    r=resolve(d,n)
    arm=[k for k in r if k.startswith('Armament')]
    if 'Buildable' not in r and 'Mobile' not in r and 'Aircraft' not in r: continue
    at='AutoTarget' in r; rs=[k for k in r if k.startswith('RevealsShroud')]
    print(f"{n:24} arm={len(arm)} auto={at} reveal={[r[k][1].get('Range') for k in rs]} speed={r.get('Mobile',(0,{}))[1].get('Speed')} hp={r.get('Health',(0,{}))[1].get('HP')}")
