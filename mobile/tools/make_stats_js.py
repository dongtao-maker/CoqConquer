#!/usr/bin/env python3
"""cameo_stats.json -> www/assets/stats.js (numbers in seconds and cells)."""
import json, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
TPS = 25
res = {}
for n, s in d.items():
    if not s: continue
    o = {'hp': s['hp'], 'cost': s['cost'], 'armor': s['armor'], 'sight': round(s['sight'], 2), 'power': s['power']}
    if s['speed']: o['speed'] = round(s['speed'] * TPS / 1024, 3)
    ticks = (s['buildDuration'] if s['buildDuration'] > 0 else s['cost']) * s['buildMod'] / 100
    o['time'] = round(max(1, ticks / TPS), 1)
    if s.get('cargo'): o['cargo'] = s['cargo']
    if s.get('trickle'): o['income'] = round(s['trickle'][0] * TPS / s['trickle'][1], 2)
    ws = []
    for w in s['weapons']:
        if w['dmg'] <= 0: continue
        t = w['targets']
        ws.append({'dmg': w['dmg'], 'rof': round(w['reload'] / TPS, 2), 'burst': w['burst'], 'range': round(w['range'], 2), 'minRange': round(w['minRange'], 2),
                   'spread': round(w['spread'], 2), 'vs': {k: w['vs'].get(k, 100) for k in ('None', 'Light', 'Heavy', 'Wood', 'Concrete')},
                   'aa': 'Air' in t, 'ground': 'Ground' in t, 'pspeed': round(w['speed'] * TPS, 1), 'name': w['name']})
    if ws: o['weapons'] = ws
    res[n] = o
open(out, 'w').write('// Generated from the Cameo rules of Coq et Conquer (tools: cameo_stats.py + make_stats_js.py)\nwindow.CAMEO=' + json.dumps(res, separators=(',', ':')) + ';\n')
print(len(res), 'actors')
