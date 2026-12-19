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
_n17 = open('/home/claude/art/new17/sequences.yaml', encoding='utf-8').read()
_n17 = re.sub(r'coqconquer\|(units|buildings)/', 'coq_sprites|', _n17)
_n17 = re.sub(r'coqconquer\|icons/', 'coq_icons|', _n17)
seq.append('# ---- 1.7 new units ----\n' + _n17)
seq.append('''# ---- 1.7 extras ----
dt_barr_roof:
	Defaults:
		Filename: coq_sprites|dt_barr_roofrocket.png
		Offset: 0,-14
	roof-rocket1:
		Length: 1
		Tick: 100
	roof-rocket2:
		Start: 1
		Length: 1
		Tick: 100

coq_heromask:
	mask:
		Filename: skulliconoverlay.shp
		Offset: -5,-10
		Scale: 1.6

# 1.7.1: egg rain (superweapon) with its own eggs and splats instead of the atomic bomb
dt_eggbomb:
	Defaults:
		Filename: coq_sprites|dt_eggbomb.png
		Length: 4
		Tick: 80
		ZOffset: 1023
	up:
	down:
	idle:

dt_eggsplat:
	Defaults:
		ZOffset: 511
		Tick: 60
	big:
		Filename: coq_sprites|dt_eggsplat_big.png
		Length: 14
	small:
		Filename: coq_sprites|dt_eggsplat_small.png
		Length: 10

dt_eggrain_icon:
	icon:
		Filename: coq_icons|dt_eggrain_icon.png
''')
open(OUT + '/yaml/sequences.yaml', 'w', encoding='utf-8').write('\n'.join(seq))
for _d, _t in (('units', 'sprites'), ('buildings', 'sprites'), ('fx', 'sprites'), ('icons', 'icons')):
    for f in glob.glob('/home/claude/art/new17/%s/*.png' % _d):
        shutil.copy2(f, OUT + '/files/%s/' % _t)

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

# ---- Cameo death types go up to die8 (die7 = electricity, e.g. Tesla): an infantry image
# lacking one crashes the game for everyone in the match. Copy die1 into the missing ones. ----
lines = open(OUT + '/yaml/sequences.yaml', encoding='utf-8').read().split('\n')
out, i, added = [], 0, 0
while i < len(lines):
    l = lines[i]
    if l and not l[0].isspace() and l.rstrip().endswith(':'):
        j = i + 1
        while j < len(lines) and (not lines[j] or lines[j][0].isspace()):
            j += 1
        block = lines[i:j]
        names = {b.strip()[:-1].split(':')[0] for b in block if re.match(r'^\t[^\t#]', b)}
        names = {re.match(r'^\t([^:\t]+):', b).group(1) for b in block if re.match(r'^\t[^\t#][^:]*:', b)}
        # body of die1
        d1 = None
        for k, b in enumerate(block):
            if re.match(r'^\tdie1:', b):
                e = k + 1
                while e < len(block) and block[e].startswith('\t\t'):
                    e += 1
                d1 = block[k + 1:e]
        while block and block[-1] == '':
            block.pop()
        if d1 is not None:
            for n in ('die2', 'die3', 'die4', 'die5', 'die6', 'die7', 'die8'):
                if n not in names:
                    block += ['\t%s:' % n] + d1
                    added += 1
        out += block + ['']
        i = j
    else:
        out.append(l); i += 1
open(OUT + '/yaml/sequences.yaml', 'w', encoding='utf-8').write('\n'.join(out))
print('death sequences added:', added)

# ---- 1.5.1 balance pass: Cameo units have ~3x the HP of classic Red Alert, so several of our
# vehicles were made of paper. Bring them to Cameo level; rice truck becomes a heavy-tank APC. ----
def _blk(text, actor):
    m = re.search(r'^%s:\n(?:(?:\t.*|)\n)*?(?=^\S|\Z)' % re.escape(actor), text, flags=re.M)
    return m.group(0)

def set_key(text, actor, trait, key, value):
    b = _blk(text, actor)
    tm = re.search(r'^(\t%s:[^\n]*\n)((?:\t\t.*\n)*)' % re.escape(trait), b, flags=re.M)
    if not tm:
        raise SystemExit('balance: %s has no trait %s' % (actor, trait))
    body = tm.group(2)
    if re.search(r'^\t\t%s:' % re.escape(key), body, flags=re.M):
        nbody = re.sub(r'^(\t\t%s:).*$' % re.escape(key), lambda m: m.group(1) + ' ' + str(value), body, count=1, flags=re.M)
    else:
        nbody = body + '\t\t%s: %s\n' % (key, value)
    return text.replace(b, b.replace(tm.group(0), tm.group(1) + nbody, 1), 1)

def drop_trait(text, actor, trait):
    b = _blk(text, actor)
    nb = re.sub(r'^\t%s:[^\n]*\n(?:\t\t.*\n)*' % re.escape(trait), '', b, flags=re.M)
    return text.replace(b, nb, 1)

def drop_key(text, actor, trait, key):
    b = _blk(text, actor)
    tm = re.search(r'^(\t%s:[^\n]*\n)((?:\t\t.*\n)*)' % re.escape(trait), b, flags=re.M)
    nbody = re.sub(r'^\t\t%s:.*\n' % re.escape(key), '', tm.group(2), flags=re.M)
    return text.replace(b, b.replace(tm.group(0), tm.group(1) + nbody, 1), 1)

BAL = {
    'dongtao-vehicles.yaml': [
        # Camion rizière: transport armed and armoured like a heavy tank
        ('dt_ricetruck', 'Health', 'HP', 172000), ('dt_ricetruck', 'Valued', 'Cost', 1500),
        ('dt_ricetruck', 'Mobile', 'Speed', 80), ('dt_ricetruck', 'Mobile', 'TurnSpeed', 14),
        ('dt_ricetruck', 'Armament', 'Weapon', 'ra1_soviets_heavytank_105mm'),
        ('dt_ricetruck', 'AttackFrontal', 'FacingTolerance', 64),
        ('dt_tractor', 'Health', 'HP', 160000),
        ('dt_eggcatapult', 'Health', 'HP', 45000),
        ('dt_chickcannon', 'Health', 'HP', 90000), ('dt_chickcannon', 'Mobile', 'Speed', 56),
        ('dt_chickcannon', 'Mobile', 'PauseOnCondition', 'being-captured'),
    ],
    'rodents-units.yaml': [
        ('rd_ram', 'Health', 'HP', 100000), ('rd_stump', 'Health', 'HP', 110000),
        ('rd_conecatapult', 'Health', 'HP', 45000),
        ('rd_sapper', 'Health', 'HP', 10000), ('rd_herbalist', 'Health', 'HP', 15000),
    ],
    'dongtao-infantry.yaml': [
        ('dt_farmer', 'Health', 'HP', 10000), ('dt_motherhen', 'Health', 'HP', 15000),
    ],
}
for f, edits in BAL.items():
    p = OUT + '/yaml/' + f
    t = open(p, encoding='utf-8').read()
    for a, tr, k, v in edits:
        t = set_key(t, a, tr, k, v)
    if f == 'dongtao-vehicles.yaml':
        # Canon à poulets: no more deploy step; it fires as soon as it is given a target
        t = drop_trait(t, 'dt_chickcannon', 'GrantConditionOnDeploy')
        t = drop_trait(t, 'dt_chickcannon', 'WithDecoration@DEPLOYED')
        t = drop_key(t, 'dt_chickcannon', 'Armament', 'RequiresCondition')
    open(p, 'w', encoding='utf-8').write(t)

t = open(OUT + '/yaml/weapons.yaml', encoding='utf-8').read()
t = set_key(t, 'DT_TractorGun', 'Warhead@1Dam', 'Damage', 20000)
# chicken flight: 420 made a cross-map shot last ~50 s and the target was long gone
t = set_key(t, 'DT_PluckedChicken', 'Projectile', 'Speed', 700)  # 1.7: catapulted like a cannonball (the slow glide is the deploy launch); follows its target
t = set_key(t, 'DT_PluckedChicken', 'Projectile', 'LaunchAngle', 110)
# 1.7: egg catapult fires fast, flat shots (no lob); range 30 is set in rebalance17
t = set_key(t, 'DT_GiantEgg', 'Projectile', 'Speed', 620)
t = set_key(t, 'DT_GiantEgg', 'Projectile', 'LaunchAngle', 0)
t = set_key(t, 'DT_GiantEgg', 'Projectile', 'Inaccuracy', '1c0')
t = set_key(t, 'DT_PluckedChicken', 'Projectile', 'Inaccuracy', 256)
t = set_key(t, 'DT_PluckedChicken', 'Warhead@1Dam', 'Spread', 768)
open(OUT + '/yaml/weapons.yaml', 'w', encoding='utf-8').write(t)

t = open(OUT + '/translations/en.ftl', encoding='utf-8').read()
t = t.replace("""        Appuie sur « Déployer », puis vise : un poulet déplumé
        est propulsé""", """        Donne-lui une cible : un poulet déplumé
        est propulsé""")
t = re.sub(r'(actor-dt-ricetruck =\n    \.name = .*\n    \.description =\n)(?:        .*\n)+',
           r"\g<1>        Blindé lourd armé d'un canon de char,\n        transporte 5 fantassins.\n          Fort contre : véhicules, infanterie\n          Faible contre : aviation\n", t)
open(OUT + '/translations/en.ftl', 'w', encoding='utf-8').write(t)
print('balance 1.5.1 applied')

# ---- 1.7: new units (rules, weapons, texts) and the balance pass ----
shutil.copy2('/home/claude/cameo-port/extras/new17-rules.yaml', OUT + '/yaml/new17-rules.yaml')
shutil.copy2('/home/claude/cameo-port/extras/new17-weapons.yaml', OUT + '/yaml/new17-weapons.yaml')
with open(OUT + '/translations/en.ftl', 'a', encoding='utf-8') as f:
    f.write(open('/home/claude/cameo-port/extras/new17.ftl', encoding='utf-8').read())
c = open(OUT + '/content.yaml', encoding='utf-8').read()
if 'new17-rules.yaml' not in c:
    c = c.replace('\tContentPacks|CoqConquer/yaml/ai.yaml\n', '\tContentPacks|CoqConquer/yaml/new17-rules.yaml\n\tContentPacks|CoqConquer/yaml/ai.yaml\n')
    c = c.replace('\tContentPacks|CoqConquer/yaml/weapons.yaml\n', '\tContentPacks|CoqConquer/yaml/weapons.yaml\n\tContentPacks|CoqConquer/yaml/new17-weapons.yaml\n')
    open(OUT + '/content.yaml', 'w', encoding='utf-8').write(c)
_w = open(OUT + '/yaml/weapons.yaml', encoding='utf-8').read()
if '\t\tHoming: true' not in _w:
    _w = re.sub(r'(^DT_PluckedChicken:\n(?:\t.*\n)*?\t\tSpeed: 700\n)', r'\1\t\tHoming: true\n', _w, count=1, flags=re.M)
    open(OUT + '/yaml/weapons.yaml', 'w', encoding='utf-8').write(_w)
_s = open(OUT + '/yaml/sequences.yaml', encoding='utf-8').read()
_s = re.sub(r'(dt_plucked:\n\tidle:\n\t\tFilename: coq_sprites\|dt_plucked.png\n\t\tZOffset: 1023\n\t\tScale: )2', r'\g<1>3', _s)
open(OUT + '/yaml/sequences.yaml', 'w', encoding='utf-8').write(_s)
t = open(OUT + '/translations/en.ftl', encoding='utf-8').read()
t = re.sub(r'actor-dt-chickcannon =\n    \.name = Canon à poulets\n    \.description =\n(?:        .*\n)+', '''actor-dt-chickcannon =
    .name = Canon à poulets
    .description =
        Héros : un seul à la fois. Chariot lent avec un canon en bambou.
        Ctrl + clic : catapulte un poulet déplumé comme
        un boulet, n'importe où sur la carte.
        Déployer : le poulet monte lentement, puis tu
        cliques où il doit planer. Il frappe deux fois plus fort.
        Sans ordre à temps, il retombe dans le canon
        (le canon perd la moitié de ses points de vie).
          Fort contre : bâtiments, groupes d'unités
          Faible contre : tout ce qui l'attaque de près
''', t, count=1)
t = re.sub(r'actor-dt-firecracker =\n    \.name = Tour à pétards\n    \.description =\n(?:        .*\n)+', '''actor-dt-firecracker =
    .name = Tour à Đông Tảo
    .description =
        Un Đông Tảo aux commandes d'un lance-pétards.
        Tire au sol et en l'air jusqu'à 15 cases.
        Voit à 15 cases : ses alliés (l'artillerie)
        peuvent tirer sur tout ce qu'elle repère.
          Fort contre : aviation, infanterie
          Faible contre : véhicules lourds
''', t, count=1)
t = re.sub(r'(actor-dt-eggcatapult =\n    \.name = Catapulte à œufs\n    \.description =\n)(?:        .*\n)+', r'''\g<1>        Artillerie à très longue portée (30 cases), tir tendu et rapide.
        Il lui faut des yeux : une tour à Đông Tảo ou des éclaireurs.
          Fort contre : bâtiments, infanterie
          Faible contre : tout ce qui l'approche
''', t, count=1)
t = re.sub(r'(actor-dt-criminal =\n    \.name = Criminal Dong Tao\n    \.description =\n)(?:        .*\n)+', r'''\g<1>        Char lourd géant, comme le Mammouth soviétique.
        Double canon, roquettes et missiles antiaériens,
        il abat les avions et hélicoptères tout seul. Se répare tout seul.
          Fort contre : véhicules, infanterie, aviation
          Faible contre : rien de spécial, mais il est lent
''', t, count=1)
open(OUT + '/translations/en.ftl', 'w', encoding='utf-8').write(t)
import subprocess
subprocess.check_call(['python3', '/home/claude/tools/rebalance17.py'])
subprocess.check_call(['python3', '/home/claude/tools/stats17.py'])
subprocess.check_call(['python3', '/home/claude/tools/promos17.py'])
