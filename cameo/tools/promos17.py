"""Coq et Conquer 1.8 (Cameo): promotions bought with points (Cameo's "Promotions" tab).

Cameo gives the player experience for every enemy destroyed; every new level gives a point,
and points buy items in the Promotions queue (free, one at a time, BuildLimit 1).
Our two factions had nothing to buy there. This writes yaml/promos17-rules.yaml with five
promotions per faction and the conditions they switch on in our units.
"""
import re

OUT = '/home/claude/cameo-port/CoqConquer'
FILES = ['templates', 'dongtao-structures', 'dongtao-defenses', 'dongtao-infantry', 'dongtao-vehicles',
         'rodents-structures', 'rodents-units', 'extras', 'new17-rules']

inherits = {}
for f in FILES:
    cur = None
    for line in open(f'{OUT}/yaml/{f}.yaml', encoding='utf-8'):
        line = line.split('#')[0].rstrip()
        m = re.match(r'^([^\s].*?):\s*$', line)
        if m:
            cur = inherits.setdefault(m.group(1), [])
            continue
        m = re.match(r'^\tInherits(?:@\w+)?:\s*(.+)$', line)
        if m and cur is not None:
            cur.append(m.group(1).strip())


def kind(name, seen=()):
    for p in inherits.get(name, []):
        if p in ('^CoqInfantry',):
            return 'inf'
        if p in ('^CoqVehicle', '^CoqTank'):
            return 'veh'
        if p in ('^CoqHelicopter',):
            return 'air'
        if p in ('^CoqDefense',):
            return 'def'
        if p not in seen:
            k = kind(p, seen + (p,))
            if k:
                return k
    return None


units = {n: kind(n) for n in inherits if re.match(r'^(dt|rd)_', n)}
units = {n: k for n, k in units.items() if k and n != 'dt_glidechicken'}
ARTY = {'dt_eggcatapult', 'dt_mortar', 'rd_conecatapult', 'rd_conelauncher', 'dt_chickcannon'}

DMG = 'DamageMultiplier@{c}:\n\t\tRequiresCondition: {c}\n\t\tModifier: 80\n'
RLD = 'ReloadDelayMultiplier@{c}:\n\t\tRequiresCondition: {c}\n\t\tModifier: 85\n'
HEAL = 'ChangesHealth@{c}:\n\t\tRequiresCondition: {c}\n\t\tPercentageStep: 2\n\t\tDelay: 50\n\t\tStartIfBelow: 100\n\t\tDamageCooldown: 150\n'
RNG = 'RangeMultiplier@{c}:\n\t\tRequiresCondition: {c}\n\t\tModifier: 120\n'
SPD = lambda m: 'SpeedMultiplier@{c}:\n\t\tRequiresCondition: {c}\n\t\tModifier: %d\n' % m
VIS = 'RevealsShroudMultiplier@{c}:\n\t\tRequiresCondition: {c}\n\t\tModifier: 125\n'
INF = lambda n, k: k == 'inf'
VEH = lambda n, k: k in ('veh', 'air')
ALL = lambda n, k: k in ('inf', 'veh', 'air')
DEF = lambda n, k: k == 'def'
DEFART = lambda n, k: k == 'def' or n in ARTY
HARV = lambda n, k: n in ('dt_harv', 'rd_harv')

# Improved versions of our units ("Mk II"), unlocked with points like the other Cameo factions.
# (id, base, name, description, HP, cost)
VARIANTS = [
  ('dt_grenadier2', 'dt_grenadier', "Grenadier d'élite", "Grenadier aguerri : plus solide, lance ses œufs durs 25 % plus vite.", 25000, 260),
  ('dt_rocketrooster2', 'dt_rocketrooster', "Coq-fusée d'élite", "Coq-fusée aguerri : plus solide, tire ses fusées 25 % plus vite.", 30000, 560),
  ('dt_scooter2', 'dt_scooter', "Scooter de course", "Scooter renforcé : plus solide, mitrailleuse 25 % plus rapide.", 44000, 620),
  ('dt_tractor2', 'dt_tractor', "Tracteur de guerre", "Tracteur à plaques d'acier : plus solide, tire 25 % plus vite.", 170000, 1600),
  ('dt_chickcopter2', 'dt_chickcopter', "Poulicoptère de combat", "Poulicoptère renforcé : plus solide, largue 25 % plus vite.", 68000, 1000),
  ('dt_eggcatapult2', 'dt_eggcatapult', "Trébuchet à œufs", "Catapulte géante : plus solide, tire 25 % plus vite.", 55000, 1250),
  ('rd_guard2', 'rd_guard', "Garde d'élite", "Garde aguerri : plus solide, tire à la fronde 25 % plus vite.", 27000, 150),
  ('rd_beaver2', 'rd_beaver', "Castor charpentier", "Castor costaud : plus solide, lance ses bûches 25 % plus vite.", 32000, 560),
  ('rd_stump2', 'rd_stump', "Souche cuirassée", "Souche renforcée : plus solide, tire 25 % plus vite.", 135000, 1300),
  ('rd_woodtank2', 'rd_woodtank', "Char en chêne massif", "Char en bois renforcé : plus solide, tire 25 % plus vite.", 240000, 2200),
  ('rd_flyingsquirrel2', 'rd_flyingsquirrel', "Écureuil volant d'élite", "Écureuil volant aguerri : plus solide, tire 25 % plus vite.", 60000, 900),
  ('rd_nutflak2', 'rd_nutflak', "Lance-noisettes double", "Lance-noisettes à deux tourelles : plus solide, tire 25 % plus vite.", 60000, 750),
]

# Promotions (points): three branches per faction; each branch = an improvement, then two improved units.
PROMOS = {
 'dt': [
  ('dt_promo_spurs', "Ergots affûtés", "L'infanterie Đông Tảo tire 15 % plus vite.", 'dt_chicken', None, (INF, RLD)),
  ('dt_promo_grenadier2', "Grenadier d'élite", "Débloque le Grenadier d'élite.", 'dt_grenadier', 'dt_promo_spurs', ('unlock', 'dt_grenadier2')),
  ('dt_promo_rocketrooster2', "Coq-fusée d'élite", "Débloque le Coq-fusée d'élite.", 'dt_rocketrooster', 'dt_promo_grenadier2', ('unlock', 'dt_rocketrooster2')),
  ('dt_promo_bamboo', "Bambou renforcé", "Véhicules et aviation Đông Tảo : 20 % de dégâts en moins.", 'dt_ricetruck', None, (VEH, DMG)),
  ('dt_promo_scooter2', "Scooter de course", "Débloque le Scooter de course.", 'dt_scooter', 'dt_promo_bamboo', ('unlock', 'dt_scooter2')),
  ('dt_promo_tractor2', "Tracteur de guerre", "Débloque le Tracteur de guerre.", 'dt_tractor', 'dt_promo_scooter2', ('unlock', 'dt_tractor2')),
  ('dt_promo_grain', "Grain magique", "Toutes les unités Đông Tảo se soignent lentement hors combat.", 'dt_motherhen', None, (ALL, HEAL)),
  ('dt_promo_chickcopter2', "Poulicoptère de combat", "Débloque le Poulicoptère de combat.", 'dt_chickcopter', 'dt_promo_grain', ('unlock', 'dt_chickcopter2')),
  ('dt_promo_eggcatapult2', "Trébuchet à œufs", "Débloque le Trébuchet à œufs.", 'dt_eggcatapult', 'dt_promo_chickcopter2', ('unlock', 'dt_eggcatapult2')),
 ],
 'rd': [
  ('rd_promo_teeth', "Incisives aiguisées", "L'infanterie rongeur tire 15 % plus vite.", 'rd_acorn', None, (INF, RLD)),
  ('rd_promo_guard2', "Garde d'élite", "Débloque le Garde d'élite.", 'rd_guard', 'rd_promo_teeth', ('unlock', 'rd_guard2')),
  ('rd_promo_beaver2', "Castor charpentier", "Débloque le Castor charpentier.", 'rd_beaver', 'rd_promo_guard2', ('unlock', 'rd_beaver2')),
  ('rd_promo_oak', "Cœur de chêne", "Véhicules et aviation rongeurs : 20 % de dégâts en moins.", 'rd_ram', None, (VEH, DMG)),
  ('rd_promo_stump2', "Souche cuirassée", "Débloque la Souche cuirassée.", 'rd_stump', 'rd_promo_oak', ('unlock', 'rd_stump2')),
  ('rd_promo_woodtank2', "Char en chêne massif", "Débloque le Char en chêne massif.", 'rd_woodtank', 'rd_promo_stump2', ('unlock', 'rd_woodtank2')),
  ('rd_promo_sap', "Sève guérisseuse", "Toutes les unités rongeurs se soignent lentement hors combat.", 'rd_herbalist', None, (ALL, HEAL)),
  ('rd_promo_flyingsquirrel2', "Écureuil volant d'élite", "Débloque l'Écureuil volant d'élite.", 'rd_flyingsquirrel', 'rd_promo_sap', ('unlock', 'rd_flyingsquirrel2')),
  ('rd_promo_nutflak2', "Lance-noisettes double", "Débloque le Lance-noisettes double.", 'rd_nutflak', 'rd_promo_flyingsquirrel2', ('unlock', 'rd_nutflak2')),
 ],
}

# Build palette order: each tab sorted by role (fighters, anti-tank, anti-air, artillery, support, heroes)
# and, inside a role, by hit points; an improved unit comes right after its base unit.
ORDER = [
 # Dong Tao infantry
 'dt_chick', 'dt_grenadier', 'dt_grenadier2', 'dt_chicken', 'dt_dragonrooster', 'dt_rocketrooster', 'dt_rocketrooster2',
 'dt_farmer', 'dt_motherhen', 'dt_schweppes', 'dt_dongtaorhlelas',
 # Dong Tao vehicles
 'dt_scooter', 'dt_scooter2', 'dt_ricetruck', 'dt_tractor', 'dt_tractor2', 'dt_rocketcart', 'dt_criminal',
 'dt_firecrackerlauncher', 'dt_eggcatapult', 'dt_eggcatapult2', 'dt_harv', 'dt_mcv',
 # Dong Tao aircraft
 'dt_kite', 'dt_chickcopter', 'dt_chickcopter2', 'dt_chickcannon',
 # Dong Tao buildings (tech order) and defences (walls, then by hit points, superweapon last)
 'dt_powr', 'dt_barr', 'dt_proc', 'dt_goldmine', 'dt_weap', 'dt_radar', 'dt_bigpowr', 'dt_hatch', 'dt_afld', 'dt_temple',
 'dt_wall', 'dt_nest', 'dt_firecracker', 'dt_mortar', 'dt_altar',
 # Rodent infantry
 'rd_scout', 'rd_acorn', 'rd_guard', 'rd_guard2', 'rd_driller', 'rd_beaver', 'rd_beaver2', 'rd_sapper', 'rd_herbalist', 'rd_greatwhistler',
 # Rodent vehicles
 'rd_ram', 'rd_stump', 'rd_stump2', 'rd_woodtank', 'rd_woodtank2', 'rd_nutflak', 'rd_nutflak2', 'rd_conecatapult', 'rd_harv', 'rd_mcv',
 # Rodent aircraft
 'rd_flyingsquirrel', 'rd_flyingsquirrel2', 'rd_squadron',
 # Rodent buildings and defences
 'rd_powr', 'rd_barr', 'rd_proc', 'rd_weap', 'rd_radar', 'rd_bigpowr', 'rd_oak', 'rd_cave',
 'rd_palisade', 'rd_pinetower', 'rd_conelauncher', 'rd_perch', 'rd_summit',
]

# Upgrades (credits, researched at the radar), like the other factions' Upgrades tab.
UPGRADES = {
 'dt': [
  ('dt_upgrade_breeding', "Élevage intensif", "L'infanterie Đông Tảo coûte 15 % de moins.", 'dt_hatch', 5000, 'cost'),
  ('dt_upgrade_spyglass', "Longue-vue en bambou", "Toutes les unités Đông Tảo voient 25 % plus loin.", 'dt_kite', 5000, (ALL, VIS)),
  ('dt_upgrade_shells', "Coquilles blindées", "Défenses Đông Tảo : 20 % de dégâts en moins.", 'dt_nest', 7500, (DEF, DMG)),
  ('dt_upgrade_springs', "Bambou à ressort", "Véhicules Đông Tảo : 15 % plus rapides.", 'dt_scooter', 7500, (VEH, SPD(115))),
  ('dt_upgrade_harvest', "Moissonneuses turbo", "Récolteuses Đông Tảo : 25 % plus rapides.", 'dt_harv', 10000, (HARV, SPD(125))),
 ],
 'rd': [
  ('rd_upgrade_litters', "Portées nombreuses", "L'infanterie rongeur coûte 15 % de moins.", 'rd_barr', 5000, 'cost'),
  ('rd_upgrade_whiskers', "Moustaches sensibles", "Toutes les unités rongeurs voient 25 % plus loin.", 'rd_flyingsquirrel', 5000, (ALL, VIS)),
  ('rd_upgrade_bark', "Écorce épaisse", "Défenses rongeurs : 20 % de dégâts en moins.", 'rd_perch', 7500, (DEF, DMG)),
  ('rd_upgrade_paws', "Pattes agiles", "Infanterie rongeur : 15 % plus rapide.", 'rd_sapper', 7500, (INF, SPD(115))),
  ('rd_upgrade_stores', "Réserves d'hiver", "Récolteuses rongeurs : 25 % plus rapides.", 'rd_harv', 10000, (HARV, SPD(125))),
 ],
}
GATE = {'dt': '~structures.dongtao', 'rd': '~structures.rodents'}
RADAR = {'dt': '~dt_radar', 'rd': '~rd_radar'}

# current build prerequisites (to append an unlock to them)
prereq = {}
for f in FILES + ['balance17-rules']:
    cur = None; inb = False
    for line in open(f'{OUT}/yaml/{f}.yaml', encoding='utf-8'):
        m = re.match(r'^([^\s#].*?):\s*$', line)
        if m:
            cur = m.group(1); inb = False; continue
        if re.match(r'^\tBuildable:', line):
            inb = True; continue
        if re.match(r'^\t[^\t]', line):
            inb = False
        m = re.match(r'^\t\tPrerequisites:\s*(.*?)\s*$', line)
        if inb and m:
            prereq[cur] = m.group(1)

unlock_of = {}
out = ['# Coq et Conquer 1.8: promotions (points) and upgrades (credits) like the other Cameo factions\n',
       '# generated by promos17.py\n\n']
per_actor = {}
order = 10
def effect(pid, fac, eff):
    if eff == 'cost':
        for n, k in units.items():
            if n.startswith(fac + '_') and k == 'inf':
                per_actor.setdefault(n, []).append(
                    f'\tProductionCostMultiplier@{pid}:\n\t\tMultiplier: 85\n\t\tPrerequisites: {pid}\n')
        return
    if eff[0] == 'unlock':
        unlock_of[eff[1]] = pid
        base = next(v[1] for v in VARIANTS if v[0] == eff[1])
        # once improved, only the improved version can be built
        per_actor.setdefault(base, []).append(f'\tBuildable:\n\t\tPrerequisites: {prereq[base]}, ~!{pid}\n')
        return
    pick, trait = eff
    for n, k in units.items():
        if n.startswith(fac + '_') and pick(n, k):
            per_actor.setdefault(n, []).append(
                f'\tGrantConditionOnPrerequisite@{pid}:\n\t\tCondition: {pid}\n\t\tPrerequisites: {pid}\n'
                + '\t' + trait.format(c=pid))

for fac, items in PROMOS.items():
    for pid, name, desc, icon, prev, eff in items:
        if eff[0] == 'unlock':
            icon = eff[1]  # the promotion shows the improved unit's own picture
        req = f'{GATE[fac]}, !{pid}, ' + (f'{prev}, ' if prev else '') + 'rank1'
        out.append(f'{pid}:\n\tInherits: ^PromotionUpgradeTemplate\n\tTooltip:\n\t\tName: {name}\n'
                   f'\tBuildable:\n\t\tBuildPaletteOrder: {order}\n\t\tQueue: Promotions\n\t\tDescription: {desc}\n'
                   f'\t\tPrerequisites: {req}\n'
                   f'\tRenderSprites:\n\t\tImage: {icon}\n\tProvidesPrerequisite:\n\t\tPrerequisite: {pid}\n\n')
        order += 1
        effect(pid, fac, eff)
for fac, items in UPGRADES.items():
    for uid, name, desc, icon, cost, eff in items:
        out.append(f'{uid}:\n\tInherits: ^ResearchedUpgradeTemplate\n\tTooltip:\n\t\tName: {name}\n'
                   f'\tValued:\n\t\tCost: {cost}\n'
                   f'\tBuildable:\n\t\tBuildPaletteOrder: {order}\n\t\tQueue: Upgrades\n\t\tDescription: {desc}\n'
                   f'\t\tPrerequisites: {RADAR[fac]}, !{uid}\n'
                   f'\tRenderSprites:\n\t\tImage: {icon}\n\tProvidesPrerequisite:\n\t\tPrerequisite: {uid}\n\n')
        order += 1
        effect(uid, fac, eff)
# the improved units themselves
POS = {n: (i % 100 + 1) * 10 for i, n in enumerate(ORDER)}
for vid, base, name, desc, hp, cost in VARIANTS:
    out.append(f'{vid}:\n\tInherits: {base}\n\tTooltip:\n\t\tName: {name}\n'
               f'\tBuildable:\n\t\tDescription: {desc}\n\t\tPrerequisites: {prereq[base]}, ~{unlock_of[vid]}\n\t\tBuildPaletteOrder: {POS[vid]}\n'
               f'\tValued:\n\t\tCost: {cost}\n\tHealth:\n\t\tHP: {hp}\n'
               f'\tReloadDelayMultiplier@mk2:\n\t\tModifier: 80\n'
               f'\tRenderSprites:\n\t\tImage: {vid}\n'
               f'\tWithDecoration@mk2:\n\t\tImage: coq_mk2\n\t\tSequence: idle\n\t\tPosition: BottomRight\n'
               f'\t\tValidRelationships: Ally, Enemy, Neutral\n\n')
# palette order
VIDS = {v[0] for v in VARIANTS}
for n in ORDER:
    if n not in VIDS:
        per_actor.setdefault(n, []).append(f'\tBuildable:\n\t\tBuildPaletteOrder: {POS[n]}\n')
for n in sorted(per_actor):
    parts = per_actor[n]
    buildable = [p.split('\n', 1)[1] for p in parts if p.startswith('\tBuildable:\n')]
    rest = [p for p in parts if not p.startswith('\tBuildable:\n')]
    if buildable:
        rest.append('\tBuildable:\n' + ''.join(buildable))
    out.append(f'{n}:\n' + ''.join(rest) + '\n')

# sprites of the improved units: same drawings, 15 % bigger, with a gold "II" badge and their own icon
from PIL import Image, ImageDraw
seq = open(f'{OUT}/yaml/sequences.yaml', encoding='utf-8').read()
extra = []
for vid, base, *_ in VARIANTS:
    m = re.search(r'^%s:\n((?:\t.*\n|\n)*?)(?=^\S)' % re.escape(base), seq, re.M)
    import os, shutil
    art = f'/home/claude/art/mk2/units/{vid}.png'
    if os.path.exists(art):
        shutil.copy(art, f'{OUT}/files/sprites/{vid}.png')
        block = m.group(1).replace(f'coq_sprites|{base}.png', f'coq_sprites|{vid}.png')
    else:
        block = m.group(1).replace('Scale: 2\n', 'Scale: 2.3\n')
    block = block.replace(f'coq_icons|{base}.png', f'coq_icons|{vid}.png')
    extra.append(f'{vid}:\n' + block.rstrip('\n') + '\n\n')
    if os.path.exists(f'/home/claude/art/mk2/icons/{vid}.png'):
        shutil.copy(f'/home/claude/art/mk2/icons/{vid}.png', f'{OUT}/files/icons/{vid}.png')
        continue
    ic = Image.open(f'{OUT}/files/icons/{base}.png').convert('RGBA')
    d = ImageDraw.Draw(ic)
    w, h = ic.size
    d.rectangle([0, 0, w - 1, h - 1], outline=(232, 184, 40, 255), width=2)
    d.rectangle([w - 17, h - 12, w - 3, h - 3], fill=(40, 28, 8, 255), outline=(232, 184, 40, 255))
    for x in (w - 13, w - 8):
        d.line([x, h - 10, x, h - 5], fill=(255, 214, 64, 255), width=2)
    ic.save(f'{OUT}/files/icons/{vid}.png')
badge = Image.new('RGBA', (11, 8), (0, 0, 0, 0))
d = ImageDraw.Draw(badge)
d.rectangle([0, 0, 10, 7], fill=(40, 28, 8, 230), outline=(232, 184, 40, 255))
for x in (3, 7):
    d.line([x, 2, x, 5], fill=(255, 214, 64, 255), width=2)
badge.save(f'{OUT}/files/sprites/coq_mk2.png')
if '\ncoq_mk2:' not in seq:
    extra.append('coq_mk2:\n\tidle:\n\t\tFilename: coq_sprites|coq_mk2.png\n\t\tScale: 2\n\n')
seq = re.sub(r'\n# ---- 1.8 improved units ----\n.*', '', seq, flags=re.S)
open(f'{OUT}/yaml/sequences.yaml', 'w', encoding='utf-8').write(seq.rstrip('\n') + '\n\n# ---- 1.8 improved units ----\n' + ''.join(extra))

open(f'{OUT}/yaml/promos17-rules.yaml', 'w', encoding='utf-8').write(''.join(out))
c = open(f'{OUT}/content.yaml', encoding='utf-8').read()
if 'promos17-rules.yaml' not in c:
    c = c.replace('\tContentPacks|CoqConquer/yaml/stats17-rules.yaml\n',
                  '\tContentPacks|CoqConquer/yaml/stats17-rules.yaml\n\tContentPacks|CoqConquer/yaml/promos17-rules.yaml\n')
    open(f'{OUT}/content.yaml', 'w', encoding='utf-8').write(c)
print(f'improved units: {len(VARIANTS)}; promotions 1.8 written: {sum(map(len, PROMOS.values()))} promotions, {sum(map(len, UPGRADES.values()))} upgrades, {len(per_actor)} actors')
