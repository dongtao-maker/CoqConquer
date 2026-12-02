import sys, re; sys.path.insert(0,'/home/claude/tools')
from cameolint import *
L=manifest_lists([]); rules,_=load_merged(L['Rules']); weapons,_=load_merged(L['Weapons'])
rc,wc,e={},{},[]
def wdist(v):
    v=v.strip()
    if 'c' in v: a,b=v.split('c'); return (int(a or 0)*1024+int(b or 0))/1024
    try: return int(v)/1024
    except: return 0
def wstats(w):
    r=resolve_actor(w,weapons,wc,e)
    if r is None: return None
    g=lambda k,d: r.children[k].value if k in r.children and r.children[k].value else d
    reload=int(g('ReloadDelay','25')); burst=int(g('Burst','1')); rng=wdist(g('Range','0'))
    dmg=0; vs={}
    for k,c in r.children.items():
        if k.startswith('Warhead') and c.value in ('SpreadDamage','TargetDamage','HealthPercentageDamage') or (k.startswith('Warhead') and 'Damage' in c.children):
            if 'Damage' in c.children:
                try: dmg+=int(c.children['Damage'].value)
                except: pass
                if 'Versus' in c.children: vs={kk:int(vv.value) for kk,vv in c.children['Versus'].children.items() if vv.value.lstrip('-').isdigit()}
    return dict(dps=dmg*burst*25/max(reload,1), rng=rng, dmg=dmg, vs=vs)
def stats(a):
    r=resolve_actor(a,rules,rc,e)
    if r is None: return None
    g=lambda t,k: r.children[t].children[k].value if t in r.children and k in r.children[t].children else ''
    cost=int(g('Valued','Cost') or 0); hp=int(g('Health','HP') or 0); arm=g('Armor','Type'); spd=g('Mobile','Speed') or g('Aircraft','Speed')
    ws=[]
    for k,c in r.children.items():
        if k.split('@')[0]=='Armament' and 'Weapon' in c.children:
            s=wstats(c.children['Weapon'].value)
            if s: ws.append((c.children['Weapon'].value,s))
    best=max(ws,key=lambda x:x[1]['dps'],default=None)
    return dict(cost=cost,hp=hp,arm=arm,spd=spd,w=best)
for a in sys.argv[1:]:
    s=stats(a)
    if not s: print(a,'?'); continue
    w=s['w']
    wtxt='%s dps=%.0f rng=%.1f vsL=%s vsH=%s' % (w[0],w[1]['dps'],w[1]['rng'],w[1]['vs'].get('Light','-'),w[1]['vs'].get('Heavy','-')) if w else '-'
    print('%-26s cost=%5d hp=%7d %-9s spd=%-4s %s' % (a,s['cost'],s['hp'],s['arm'],s['spd'],wtxt))
