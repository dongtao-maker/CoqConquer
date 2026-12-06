#!/usr/bin/env python3
"""Build the Cameo ContentPack 'CoqConquer' from the standalone Coq & Conquer mod."""
import os, re, shutil, glob
SRC = '/home/claude/coqconquer/mods/coqconquer'
OUT = '/home/claude/cameo-port/CoqConquer'
for d in ('files/sprites', 'files/icons', 'files/sounds', 'yaml', 'translations'):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

for f in glob.glob(SRC + '/units/*.png') + glob.glob(SRC + '/buildings/*.png'):
    shutil.copy2(f, OUT + '/files/sprites/')
for f in glob.glob(SRC + '/icons/*.png'):
    shutil.copy2(f, OUT + '/files/icons/')
sounds = sorted(os.path.basename(f)[:-4] for f in glob.glob(SRC + '/audio/*.wav'))
for s in sounds:
    shutil.copy2(SRC + '/audio/%s.wav' % s, OUT + '/files/sounds/coq_%s.wav' % s)

snd_rx = re.compile(r'\b(%s)\.wav\b' % '|'.join(map(re.escape, sounds)))

def fix_sounds(text):
    return snd_rx.sub(lambda m: 'coq_%s.wav' % m.group(1), text)

# sequences
seq = []
for f in ('units', 'vehicles', 'buildings'):
    t = open(SRC + '/sequences/%s.yaml' % f, encoding='utf-8').read()
    t = re.sub(r'coqconquer\|(units|buildings)/', 'coq_sprites|', t)
    t = re.sub(r'coqconquer\|icons/', 'coq_icons|', t)
    seq.append('# ---- from %s.yaml ----\n' % f + t)
open(OUT + '/yaml/sequences.yaml', 'w', encoding='utf-8').write('\n'.join(seq))

# voices: entries are bare names with DefaultVariant .wav
t = open(SRC + '/audio/voices.yaml', encoding='utf-8').read()
def vline(m):
    names = [n.strip() for n in m.group(2).split(',')]
    return m.group(1) + ','.join(('coq_' + n) if n in sounds else n for n in names)
t = re.sub(r'^(\t\t\w+: )(.+)$', vline, t, flags=re.M)
# Cameo crashes when a unit asks for a voice its set lacks (e.g. "Poisoned" when gassed):
# give every set every voice Cameo may ask for, falling back to a sound the set already has.
ACT = ['Attack', 'Move', 'AttackMove', 'Capture', 'Repair', 'Demolish', 'Build', 'Harvest', 'Kill', 'Feedback', 'PsyCrush']
DIE = ['Death', 'Burned', 'Zapped', 'Poisoned', 'Virus']
out = []
for blk in re.split(r'\n(?=\S)', t):
    keys = dict(re.findall(r'^\t\t(\w+): (.+)$', blk, flags=re.M))
    if not keys:
        out.append(blk); continue
    first = next(iter(keys.values()))
    add = {}
    sel = keys.get('Select', first); act = keys.get('Action', sel); die = keys.get('Die', act)
    for k, v in [('Select', sel), ('Action', act), ('Die', die)] + [(k, act) for k in ACT] + [(k, die) for k in DIE]:
        if k not in keys and k not in add:
            add[k] = v
    blk = blk.rstrip('\n') + ''.join('\n\t\t%s: %s' % kv for kv in add.items()) + '\n'
    out.append(blk)
t = '\n'.join(out)
open(OUT + '/yaml/voices.yaml', 'w', encoding='utf-8').write(t)

# weapons
w = []
for f in ('dongtao', 'rodents'):
    w.append(fix_sounds(open(SRC + '/weapons/%s.yaml' % f, encoding='utf-8').read()))
open(OUT + '/yaml/weapons.yaml', 'w', encoding='utf-8').write('\n'.join(w))
print(len(sounds), 'sounds')

# ---- post-process sequences for Cameo: bibs via Cameo templates, 'dead' for buildings ----
BIBS = {'bib2': '^WithBuildingBib2', 'bib3': '^WithBuildingBib3', 'mbGUN': '^WithBuildingBibGun',
        'mbAGUN': '^WithBuildingBibGun', 'mbSILO': '^WithBuildingBibSilo', 'mbPBOX': '^WithBuildingBibPbox'}
NEED_DEAD = {'dt_hatch': 'damaged-idle', 'dt_firecracker': None, 'dt_mortar': None, 'rd_conelauncher': None}
lines = open(OUT + '/yaml/sequences.yaml', encoding='utf-8').read().split('\n')
out = []
i = 0
cur = None
while i < len(lines):
    ln = lines[i]
    if ln and not ln.startswith('\t') and not ln.startswith('#') and ln.endswith(':'):
        cur = ln[:-1]
        out.append(ln)
        head = len(out)
        i += 1
        # read whole image block
        block = []
        while i < len(lines) and (lines[i].startswith('\t') or lines[i] == ''):
            block.append(lines[i]); i += 1
        new = []
        j = 0
        inherit = None
        while j < len(block):
            b = block[j]
            if b == '\tbib:':
                sub = []
                j += 1
                while j < len(block) and block[j].startswith('\t\t'):
                    sub.append(block[j]); j += 1
                txt = '\n'.join(sub)
                m = re.search(r'(\w+)\.(?:tem|sno|des|int|win)', txt)
                inherit = BIBS.get(m.group(1)) if m else None
                off = re.search(r'^\t\tOffset: (.+)$', txt, re.M)
                if inherit and off and off.group(1).replace(' ', '') not in ('0,0',):
                    new.append('\tbib:'); new.append('\t\tOffset: ' + off.group(1))
                elif not inherit:
                    new.append('\tbib:'); new += sub
                continue
            new.append(b); j += 1
        if inherit:
            out.append('\tInherits: ' + inherit)
        if cur in NEED_DEAD:
            src = NEED_DEAD[cur]
            start = '0'
            if src:
                m = re.search(r'^\t%s:\n\t\tStart: (\d+)' % re.escape(src), '\n'.join(new), re.M)
                start = m.group(1) if m else '0'
            # insert before trailing blank lines
            k = len(new)
            while k > 0 and new[k - 1] == '':
                k -= 1
            new[k:k] = ['\tdead:', '\t\tStart: ' + start, '\t\tTick: 800']
        out += new
        continue
    out.append(ln)
    i += 1
open(OUT + '/yaml/sequences.yaml', 'w', encoding='utf-8').write('\n'.join(out))
print('sequences post-processed')

# ---- weapons: Cameo uses ~4x bigger HP and damage values; add Cameo's extra armour types ----
w = open(OUT + '/yaml/weapons.yaml', encoding='utf-8').read().split('\n')
res = []
i = 0
while i < len(w):
    ln = w[i]
    m = re.match(r'^(\t+)Damage: (-?\d+)\s*$', ln)
    if m:
        ln = '%sDamage: %d' % (m.group(1), int(m.group(2)) * 4)
    res.append(ln)
    m = re.match(r'^(\t+)Versus:\s*$', ln)
    if m:
        ind = m.group(1) + '\t'
        vals = {}
        j = i + 1
        while j < len(w) and w[j].startswith(ind):
            k, v = w[j].strip().split(':')
            vals[k.strip()] = int(v)
            res.append(w[j]); j += 1
        if 'Light' in vals and 'Heavy' in vals and 'Medium' not in vals:
            res.append('%sMedium: %d' % (ind, (vals['Light'] + vals['Heavy']) // 2))
        if 'Heavy' in vals and 'Superheavy' not in vals:
            res.append('%sSuperheavy: %d' % (ind, vals['Heavy'] * 4 // 5))
        if 'Concrete' in vals and 'Brick' not in vals:
            res.append('%sBrick: %d' % (ind, vals['Concrete']))
        i = j
        continue
    i += 1
open(OUT + '/yaml/weapons.yaml', 'w', encoding='utf-8').write('\n'.join(res))
print('weapons scaled')

# ---- extra fluent texts needed by Red Alert based support powers ----
_ftl = open(SRC + '/fluent/rules.ftl', encoding='utf-8').read()
_ftl = _ftl.replace('''        écrase l'infanterie. Poulets proches : +15 % de dégâts.''', '''        écrase l'infanterie. Poulets proches : +15 % de dégâts.
        Déploiement (avec au moins 2 Dong Tao autour de lui) :
        il danse sur « Arhlélas » avec tous les poulets proches,
        et la musique fait trembler le sol chez l'ennemi.''')
open(OUT + '/translations/en.ftl', 'w', encoding='utf-8').write(_ftl)
with open(OUT + '/translations/en.ftl', 'a', encoding='utf-8') as f:
    f.write('''
## Coq et Conquer: support power notifications (not present in Cameo)
notification-abomb-prepping = Super-arme en préparation.
notification-abomb-ready = Super-arme prête.
notification-abomb-launch-detected = Lancement de super-arme détecté !
notification-select-target = Choisissez une cible.
notification-insufficient-power = Électricité insuffisante.
''')

# ---- Cameo-only: dance animations, musical wave effect, music ----
for f in glob.glob('/home/claude/art/dance/*.png'):
    shutil.copy2(f, OUT + '/files/sprites/')
shutil.copy2('/home/claude/cameo-port/extras/coq_arhlelas_loud.wav', OUT + '/files/sounds/coq_arhlelas.wav')  # +7 dB louder
seqtxt = open(OUT + '/yaml/sequences.yaml', encoding='utf-8').read()
for n in ('dt_dongtaorhlelas', 'dt_chicken', 'dt_grenadier', 'dt_chick', 'dt_motherhen', 'dt_dragonrooster'):
    m = re.search(r'^%s:\n' % n, seqtxt, re.M)
    assert m, n
    seqtxt = seqtxt[:m.end()] + '\tdance:\n\t\tFilename: coq_sprites|%s_dance.png\n\t\tLength: 8\n\t\tTick: 136\n' % n + seqtxt[m.end():]
seqtxt += '\ndt_wave:\n\tidle:\n\t\tFilename: coq_sprites|dt_wave.png\n\t\tLength: 12\n\t\tTick: 60\n\t\tZOffset: 1023\n'
open(OUT + '/yaml/sequences.yaml', 'w', encoding='utf-8').write(seqtxt)

# ---- Cameo draws the world at twice Red Alert's resolution (48 px cells): scale our sprites x2 ----
lines = open(OUT + '/yaml/sequences.yaml', encoding='utf-8').read().split('\n')
out = []
i = 0
while i < len(lines):
    ln = lines[i]
    if ln and not ln.startswith(('\t', '#')) and ln.endswith(':'):
        out.append(ln); i += 1
        block = []
        while i < len(lines) and (lines[i].startswith('\t') or lines[i] == ''):
            block.append(lines[i]); i += 1
        # Defaults filename
        dfile = None
        for j, b in enumerate(block):
            if b == '\tDefaults:':
                k = j + 1
                while k < len(block) and block[k].startswith('\t\t'):
                    m = re.match(r'^\t\tFilename: (.+)$', block[k])
                    if m: dfile = m.group(1)
                    k += 1
        j = 0
        while j < len(block):
            b = block[j]
            m = re.match(r'^\t([^\t:][^:]*):\s*$', b)
            if m and m.group(1) not in ('Defaults',) and not b.startswith('\tInherits'):
                name = m.group(1)
                sub = []
                j += 1
                while j < len(block) and block[j].startswith('\t\t'):
                    sub.append(block[j]); j += 1
                fn = dfile
                for s in sub:
                    mm = re.match(r'^\t\tFilename: (.+)$', s)
                    if mm: fn = mm.group(1)
                has_scale = any(s.startswith('\t\tScale:') for s in sub)
                if name == 'bib':
                    sub = [re.sub(r'^\t\tOffset: (-?\d+),\s*(-?\d+)$', lambda q: '\t\tOffset: %d,%d' % (int(q.group(1)) * 2, int(q.group(2)) * 2), s) for s in sub]
                elif fn and fn.startswith('coq_sprites|') and not has_scale:
                    sub.append('\t\tScale: 2')
                out.append(b); out += sub
                continue
            out.append(b); j += 1
        continue
    out.append(ln); i += 1
open(OUT + '/yaml/sequences.yaml', 'w', encoding='utf-8').write('\n'.join(out))
print('sprites scaled x2 for Cameo')


# ---- Cameo balance on weapons: the acorn volley was too strong for its cheap carriers ----
t = open(OUT + '/yaml/weapons.yaml', encoding='utf-8').read()
def _nerf(m):
    return m.group(1) + str(int(int(m.group(2)) * 3 // 4))
blk = re.search(r'^RD_AcornVolley:\n(?:\t.*\n|\n)*', t, re.M)
if blk:
    nb = re.sub(r'(\t+Damage: )(\d+)', _nerf, blk.group(0))
    t = t.replace(blk.group(0), nb)
open(OUT + '/yaml/weapons.yaml', 'w', encoding='utf-8').write(t)
print('acorn volley balanced')


# ---- Cameo names its target types Ground / Water / Air (Red Alert: GroundActor / WaterActor / AirborneActor) ----
t = open(OUT + '/yaml/weapons.yaml', encoding='utf-8').read()
def _fix_targets(m):
    items = [x.strip() for x in m.group(2).split(',')]
    items = [{'GroundActor': 'Ground', 'WaterActor': 'Water', 'AirborneActor': 'Air'}.get(x, x) for x in items]
    return m.group(1) + ', '.join(dict.fromkeys(items))
t = re.sub(r'^(\t+(?:Valid|Invalid)Targets: )(.+)$', _fix_targets, t, flags=re.M)
t += '\n' + open('/home/claude/cameo-port/extras/weapons-extras.yaml', encoding='utf-8').read()
open(OUT + '/yaml/weapons.yaml', 'w', encoding='utf-8').write(t)
shutil.copy2('/home/claude/cameo-port/extras/extras.yaml', OUT + '/yaml/extras.yaml')
shutil.copy2('/home/claude/cameo-port/extras/ai.yaml', OUT + '/yaml/ai.yaml')
shutil.copy2('/home/claude/cameo-port/extras/bounds.yaml', OUT + '/yaml/bounds.yaml')

# ---- chicken cannon: unlimited range (covers any map), faster chicken so long shots stay fun ----
t = open(OUT + '/yaml/weapons.yaml', encoding='utf-8').read()
blk = re.search(r'^DT_PluckedChicken:\n(?:\t.*\n)+', t, flags=re.M).group(0)
nb = re.sub(r'^\tRange: .*$', '\tRange: 512c0', blk, flags=re.M)
nb = re.sub(r'^(\t\tSpeed: ).*$', r'\g<1>420', nb, flags=re.M)
t = t.replace(blk, nb)
open(OUT + '/yaml/weapons.yaml', 'w', encoding='utf-8').write(t)
print('chicken cannon: range 512c0')
print('target types fixed, extras added')
