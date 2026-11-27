import sys,glob,re; sys.path.insert(0,'/home/claude/tools')
from miniyaml import parse, load, resolve
RA='/mnt/user-data/uploads/CoqConquer/engine/mods/ra/'
SRC='/home/claude/coqsrc/'
rafiles=[RA+'rules/%s.yaml'%f for f in ['misc','ai','player','palettes','world','defaults','vehicles','husks','structures','infantry','civilian','decoration','aircraft','ships','fakes']]
our=sorted(glob.glob(SRC+'rules/*.yaml'))
d=load(rafiles+our)
w=load(sorted(glob.glob(RA+'weapons/*.yaml'))+sorted(glob.glob(SRC+'weapons/*.yaml')))
seq=load(sorted(glob.glob(RA+'sequences/*.yaml'))+sorted(glob.glob(SRC+'sequences/*.yaml')))
errs=0
ournames=[k for f in our for k,_,_ in parse(f) if not k.startswith('^') and k not in ('World','Player')]
for f in our:
    for k,v,ch in parse(f):
        for c in ch:
            if c[0].startswith('Inherits') and c[1] not in d: print('BAD INHERIT',k,c[1]); errs+=1
for n in ournames:
    if n.endswith(':'): continue
    try: r=resolve(d,n)
    except Exception as e: print('RESOLVE FAIL',n,e); errs+=1; continue
    img=r.get('RenderSprites',(None,{}))[1].get('Image', n)
    if img.lower() not in [s.lower() for s in seq]: print('NO SEQUENCE',n,img); errs+=1
    for t,(val,f) in r.items():
        if t.split('@')[0]=='Armament':
            wp=f.get('Weapon')
            if wp and wp not in w: print('NO WEAPON',n,wp); errs+=1
    if 'Buildable' in r and n in ournames:
        pr=r['Buildable'][1].get('Prerequisites','')
        if 'Queue' not in r['Buildable'][1]: print('NO QUEUE',n)
for k in w:
    if k.startswith(('DT_','RD_')) or k in('EggRain','Avalanche'):
        for c in w[k][2]:
            if c[0]=='Inherits' and c[1] not in w: print('BAD WEAPON INHERIT',k,c[1]); errs+=1
print('errors:',errs, 'actors:',len(ournames))
