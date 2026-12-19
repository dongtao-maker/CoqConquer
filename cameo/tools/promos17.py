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

# Promotions (points): three branches per faction like the other Cameo factions.
# (id, name, description, icon image, requires previous, effect: (unit filter, trait) or ('unlock', actor))
PROMOS = {
 'dt': [
  ('dt_promo_spurs', "Ergots affûtés", "L'infanterie Đông Tảo tire 15 % plus vite.", 'dt_chicken', None, (INF, RLD)),
  ('dt_promo_feathers', "Plumes de fer", "L'infanterie Đông Tảo subit 20 % de dégâts en moins.", 'dt_grenadier', 'dt_promo_spurs', (INF, DMG)),
  ('dt_promo_dragon', "Débloquer le Coq dragon", "Permet d'entraîner le Coq dragon.", 'dt_dragonrooster', 'dt_promo_feathers', ('unlock', 'dt_dragonrooster')),
  ('dt_promo_rhlelas', "Débloquer Đông Tảo Rhlelas", "Permet d'entraîner le héros Đông Tảo Rhlelas.", 'dt_dongtaorhlelas', 'dt_promo_dragon', ('unlock', 'dt_dongtaorhlelas')),
  ('dt_promo_bamboo', "Bambou renforcé", "Véhicules et aviation Đông Tảo : 20 % de dégâts en moins.", 'dt_tractor', None, (VEH, DMG)),
  ('dt_promo_rocketcart', "Débloquer le Pousse-pousse à fusées", "Permet de construire le Pousse-pousse à fusées.", 'dt_rocketcart', 'dt_promo_bamboo', ('unlock', 'dt_rocketcart')),
  ('dt_promo_criminal', "Débloquer le Criminal Dong Tao", "Permet de construire le Criminal Dong Tao.", 'dt_criminal', 'dt_promo_rocketcart', ('unlock', 'dt_criminal')),
  ('dt_promo_cannon', "Débloquer le Canon à poulets", "Permet de construire le héros Canon à poulets.", 'dt_chickcannon', 'dt_promo_criminal', ('unlock', 'dt_chickcannon')),
  ('dt_promo_grain', "Grain magique", "Toutes les unités Đông Tảo se soignent lentement hors combat.", 'dt_motherhen', None, (ALL, HEAL)),
  ('dt_promo_fireworks', "Feux d'artifice royaux", "Défenses et artillerie Đông Tảo : portée +20 %.", 'dt_firecracker', 'dt_promo_grain', (DEFART, RNG)),
  ('dt_promo_schweppes', "Débloquer Schweppes", "Permet d'entraîner le héros Schweppes.", 'dt_schweppes', 'dt_promo_fireworks', ('unlock', 'dt_schweppes')),
 ],
 'rd': [
  ('rd_promo_teeth', "Incisives aiguisées", "L'infanterie rongeur tire 15 % plus vite.", 'rd_guard', None, (INF, RLD)),
  ('rd_promo_fur', "Fourrure épaisse", "L'infanterie rongeur subit 20 % de dégâts en moins.", 'rd_acorn', 'rd_promo_teeth', (INF, DMG)),
  ('rd_promo_driller', "Débloquer le Foreur", "Permet d'entraîner le Foreur.", 'rd_driller', 'rd_promo_fur', ('unlock', 'rd_driller')),
  ('rd_promo_whistler', "Débloquer le Grand Siffleur", "Permet d'entraîner le héros Grand Siffleur.", 'rd_greatwhistler', 'rd_promo_driller', ('unlock', 'rd_greatwhistler')),
  ('rd_promo_oak', "Cœur de chêne", "Véhicules et aviation rongeurs : 20 % de dégâts en moins.", 'rd_stump', None, (VEH, DMG)),
  ('rd_promo_conecatapult', "Débloquer la Catapulte à pommes de pin", "Permet de construire la Catapulte à pommes de pin.", 'rd_conecatapult', 'rd_promo_oak', ('unlock', 'rd_conecatapult')),
  ('rd_promo_woodtank', "Débloquer le Char en bois", "Permet de construire le Char en bois.", 'rd_woodtank', 'rd_promo_conecatapult', ('unlock', 'rd_woodtank')),
  ('rd_promo_squadron', "Débloquer l'Escadrille", "Permet de construire l'Escadrille.", 'rd_squadron', 'rd_promo_woodtank', ('unlock', 'rd_squadron')),
  ('rd_promo_sap', "Sève guérisseuse", "Toutes les unités rongeurs se soignent lentement hors combat.", 'rd_herbalist', None, (ALL, HEAL)),
  ('rd_promo_burrows', "Terriers express", "Toutes les unités rongeurs vont 15 % plus vite.", 'rd_scout', 'rd_promo_sap', (ALL, SPD(115))),
  ('rd_promo_lookout', "Vigies des cimes", "Défenses et artillerie rongeurs : portée +20 %.", 'rd_pinetower', 'rd_promo_burrows', (DEFART, RNG)),
 ],
}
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
        a = eff[1]
        per_actor.setdefault(a, []).append(f'\tBuildable:\n\t\tPrerequisites: {prereq[a]}, {pid}\n')
        return
    pick, trait = eff
    for n, k in units.items():
        if n.startswith(fac + '_') and pick(n, k):
            per_actor.setdefault(n, []).append(
                f'\tGrantConditionOnPrerequisite@{pid}:\n\t\tCondition: {pid}\n\t\tPrerequisites: {pid}\n'
                + '\t' + trait.format(c=pid))

for fac, items in PROMOS.items():
    for pid, name, desc, icon, prev, eff in items:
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
for n in sorted(per_actor):
    out.append(f'{n}:\n' + ''.join(per_actor[n]) + '\n')

open(f'{OUT}/yaml/promos17-rules.yaml', 'w', encoding='utf-8').write(''.join(out))
c = open(f'{OUT}/content.yaml', encoding='utf-8').read()
if 'promos17-rules.yaml' not in c:
    c = c.replace('\tContentPacks|CoqConquer/yaml/stats17-rules.yaml\n',
                  '\tContentPacks|CoqConquer/yaml/stats17-rules.yaml\n\tContentPacks|CoqConquer/yaml/promos17-rules.yaml\n')
    open(f'{OUT}/content.yaml', 'w', encoding='utf-8').write(c)
print(f'promotions 1.8 written: {sum(map(len, PROMOS.values()))} promotions, {sum(map(len, UPGRADES.values()))} upgrades, {len(per_actor)} actors')
