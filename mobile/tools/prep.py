#!/usr/bin/env python3
"""Copy the Coq et Conquer sprites/icons/sounds needed by the mobile game and write meta.json."""
import os, re, json, shutil
from PIL import Image
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../mods/coqconquer')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../www/assets')
UNITS = ['dt_chicken','dt_grenadier','dt_chick','dt_scooter','dt_tractor','dt_eggcatapult','dt_ricetruck','dt_harv',
         'dt_motherhen','dt_farmer','dt_dragonrooster','dt_dongtaorhlelas','dt_schweppes','dt_mcv','dt_firecrackerlauncher',
         'dt_kite','dt_criminal','dt_chickcopter','dt_chickcannon',
         'rd_guard','rd_acorn','rd_scout','rd_ram','rd_stump','rd_conecatapult','rd_woodtank','rd_harv',
         'rd_herbalist','rd_sapper','rd_driller','rd_greatwhistler','rd_mcv','rd_flyingsquirrel','rd_squadron']
BLDG = ['dt_fact','dt_powr','dt_proc','dt_barr','dt_weap','dt_nest','dt_radar','dt_wall','dt_firecracker','dt_mortar','dt_bigpowr',
        'dt_goldmine','dt_afld','dt_hatch','dt_temple','dt_altar',
        'rd_fact','rd_powr','rd_proc','rd_barr','rd_weap','rd_perch','rd_radar','rd_bigpowr','rd_oak','rd_cave','rd_summit',
        'rd_palisade','rd_conelauncher']
PROJ = ['dt_grenade','rd_hazelnut','dt_plucked','dt_dropping']
SOUNDS = '''dtsel1 dtsel2 dtsel3 dtack1 dtack2 dtack3 dtdie1 dtdie2 chksel1 chksel2 chkack1 chkdie1 dtvsel1 dtvsel2 dtvack1
mrsel1 mrsel2 mrsel3 mrack1 mrack2 mrdie1 sqsel1 sqsel2 sqack1 sqdie1 rdvsel1 rdvack1
tractgun scootmg eggthrow eggsplat peck kick sling acorns nutspit catapult bigcannon walnut coconut crackers alarm'''.split()

def seqs(path):
    out, cur, sub = {}, None, None
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip() or l.lstrip().startswith('#'): continue
        if not l[0].isspace(): cur = l.strip()[:-1]; out[cur] = {}; continue
        if l.startswith('\t\t'):
            k, _, v = l.strip().partition(':'); out[cur][sub][k] = v.strip()
        elif l.startswith('\t'):
            sub = l.strip().split(':')[0]; out[cur][sub] = {}
    return out
S = {}
for f in ('units','vehicles','buildings','heroes'):
    S.update(seqs(SRC + '/sequences/%s.yaml' % f))

for d in ('img','icon','snd'): os.makedirs(OUT + '/' + d, exist_ok=True)
meta = {}
for n in UNITS + BLDG + PROJ:
    sub = 'units' if os.path.exists(SRC + '/units/%s.png' % n) else 'buildings'
    p = SRC + '/%s/%s.png' % (sub, n)
    im = Image.open(p)
    fw, fh = map(int, im.info['FrameSize'].split(','))
    shutil.copy2(p, OUT + '/img/%s.png' % n)
    if os.path.exists(SRC + '/icons/%s.png' % n):
        shutil.copy2(SRC + '/icons/%s.png' % n, OUT + '/icon/%s.png' % n)
    m = {'fw': fw, 'fh': fh, 'cols': im.width // fw, 'seq': {}}
    for k, v in S.get(n, {}).items():
        if k in ('Defaults', 'icon') or 'Filename' in v and not v['Filename'].startswith('coqconquer|') and k != 'Defaults': continue
        try:
            ln = v.get('Length', '1'); ln = (fw and (im.width // fw) * (im.height // fh) - int(v.get('Start', 0))) if ln == '*' else int(ln)
            m['seq'][k] = [int(v.get('Start', 0)), ln, int(v.get('Facings', 1))]
        except ValueError:
            pass
    off = S.get(n, {}).get('Defaults', {}).get('Offset')
    m['off'] = [int(x) for x in off.split(',')] if off else [0, 0]
    meta[n] = m
for s in SOUNDS:
    shutil.copy2(SRC + '/audio/%s.wav' % s, OUT + '/snd/%s.wav' % s)
open(OUT + '/meta.js', 'w').write('window.META=' + json.dumps(meta) + ';')
print(len(meta), 'images,', len(SOUNDS), 'sounds')

