#!/usr/bin/env python3
"""Pull the real Cameo numbers of the Coq et Conquer actors (after inheritance) into a JSON file
used by the touch edition, so both versions play with the same rules."""
import sys, json, re
sys.path.insert(0, '/home/claude/tools')
from cameolint import manifest_lists, load_merged, resolve_actor
PACK = '/home/claude/cameo-port/CoqConquer'
L = manifest_lists([])
rules, _ = load_merged(L['Rules'], PACK)
weapons, _ = load_merged(L['Weapons'], PACK)
rc, wc, err = {}, {}, []

def wd(v):
    v = (v or '').strip()
    if not v: return 0
    if 'c' in v:
        a, b = v.split('c'); return (int(a or 0) * 1024 + int(b or 0)) / 1024
    try: return int(v) / 1024
    except ValueError: return 0
def ch(n, *path):
    for p in path:
        if n is None or p not in n.children: return None
        n = n.children[p]
    return n
def val(n, *path, d=''):
    x = ch(n, *path)
    return x.value if x is not None and x.value else d

def weapon(name):
    w = resolve_actor(name, weapons, wc, err)
    if w is None: return None
    out = {'reload': int(val(w, 'ReloadDelay', d='25')), 'burst': int(val(w, 'Burst', d='1')), 'range': wd(val(w, 'Range')),
           'minRange': wd(val(w, 'MinRange')), 'targets': val(w, 'ValidTargets', d='Ground, Water'), 'dmg': 0, 'vs': {}, 'spread': 0,
           'speed': wd(val(w, 'Projectile', 'Speed')), 'proj': (ch(w, 'Projectile').value if ch(w, 'Projectile') is not None else '')}
    for k, c in w.children.items():
        if k.startswith('Warhead') and 'Damage' in c.children:
            try: d = int(c.children['Damage'].value)
            except ValueError: continue
            if d > out['dmg']:
                out['dmg'] = d
                out['spread'] = wd(val(c, 'Spread'))
                vs = ch(c, 'Versus')
                out['vs'] = {kk: int(vv.value) for kk, vv in (vs.children.items() if vs is not None else []) if vv.value.lstrip('-').isdigit()}
    return out

def actor(name):
    r = resolve_actor(name, rules, rc, err)
    if r is None: return None
    o = {'hp': int(val(r, 'Health', 'HP', d='0') or 0), 'cost': int(val(r, 'Valued', 'Cost', d='0') or 0), 'armor': val(r, 'Armor', 'Type', d='None'),
         'speed': int(val(r, 'Aircraft', 'Speed', d='') or val(r, 'Mobile', 'Speed', d='0') or 0), 'sight': wd(val(r, 'RevealsShroud', 'Range')),
         'power': int(val(r, 'Power', 'Amount', d='0') or 0), 'buildDuration': int(val(r, 'Buildable', 'BuildDuration', d='-1') or -1),
         'buildMod': int(val(r, 'Buildable', 'BuildDurationModifier', d='60') or 60), 'weapons': [],
         'cargo': int(val(r, 'Cargo', 'MaxWeight', d='0') or 0)}
    for k, c in r.children.items():
        if k.split('@')[0] == 'CashTrickler': o['trickle'] = [int(val(c, 'Amount', d='0') or 0), int(val(c, 'Interval', d='50') or 50)]
    for k, c in r.children.items():
        if k.split('@')[0] == 'Armament' and 'Weapon' in c.children:
            w = weapon(c.children['Weapon'].value)
            if w: w['name'] = c.children['Weapon'].value; o['weapons'].append(w)
    return o

names = sys.argv[2:]
res = {n: actor(n) for n in names}
json.dump(res, open(sys.argv[1], 'w'), indent=1)
for n, s in res.items():
    if not s: print(n, 'MISSING'); continue
    w = s['weapons'][0] if s['weapons'] else None
    print('%-20s hp%7d %-8s $%5d spd%4d sight%4.1f pw%5d bd%5d/%d %s' % (n, s['hp'], s['armor'], s['cost'], s['speed'], s['sight'], s['power'], s['buildDuration'], s['buildMod'],
          ('%s r%d b%d rng%.1f dmg%d vs%s' % (w['name'], w['reload'], w['burst'], w['range'], w['dmg'], w['vs'])) if w else '-'))
