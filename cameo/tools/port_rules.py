#!/usr/bin/env python3
"""Port Coq & Conquer actor rules onto Cameo templates.

For each actor: keep our own block, replace the Red Alert parents by Cameo
templates, and copy the stats that used to come from the RA parent
(read from the utility's --resolved-rules dump).
"""
import os
import re
import sys
sys.path.insert(0, '/home/claude/tools')
from cameolint import parse, Node  # noqa: E402
from collections import OrderedDict  # noqa: E402

SRC = '/home/claude/coqconquer/mods/coqconquer/rules'
RES = '/home/claude/cameo-port/resolved'
OUT = '/home/claude/cameo-port/CoqConquer/yaml'
HP_SCALE = 4
NO_SPRITES = {'rd_whistle_camera'}
DROP_REMOVALS = {'GainsExperienceMultiplier', 'SpawnActorOnDeath', 'HarvesterHuskModifier', 'EjectOnDeath',
                 'WithMuzzleOverlay'}
MERGE_WITH_RA = {'NukePower', 'SpawnActorPower', 'GrantExternalConditionPower', 'ParatroopersPower',
                 'AirstrikePower', 'Armament', 'Turreted', 'Cargo', 'Aircraft', 'AttackFrontal', 'AttackTurreted',
                 'WithSpriteTurret', 'GrantConditionOnDeploy', 'Building', 'Exit', 'CashTrickler', 'Buildable',
                 'Valued', 'Health', 'Armor', 'Mobile', 'Selectable', 'Power', 'RevealsShroud'}
LEVEL_KEYS = {'Icon': 'Icons', 'Name': 'Names', 'Description': 'Descriptions', 'BeaconPoster': 'BeaconPosters',
              'MissileWeapon': 'MissileWeapons', 'Actor': 'Actors', 'Condition': 'Conditions',
              'Duration': 'Durations', 'Dimensions': 'Dimensions', 'Footprint': 'Footprints',
              'GenericName': 'GenericNames'}
AIRCRAFT = {'dt_kite', 'dt_chickcopter', 'rd_squadron', 'rd_flyingsquirrel'}
# Final Cameo balance (applied after scaling): actor -> {'Trait.Field': value}
BALANCE = {
    'dt_farmer': {'Valued.Cost': 500}, 'rd_sapper': {'Valued.Cost': 500},
    'dt_motherhen': {'Valued.Cost': 500}, 'rd_herbalist': {'Valued.Cost': 500},
    'dt_afld': {'Valued.Cost': 1500},
    'dt_chick': {'Valued.Cost': 100}, 'rd_scout': {'Valued.Cost': 150}, 'rd_acorn': {'Valued.Cost': 180},
    'rd_guard': {'Valued.Cost': 120},
    'rd_flyingsquirrel': {'Health.HP': 50000},
    'dt_dongtaorhlelas': {'Valued.Cost': 3000}, 'dt_schweppes': {'Valued.Cost': 2500},
    'rd_greatwhistler': {'Valued.Cost': 2500},
    'dt_eggcatapult': {'Valued.Cost': 1000}, 'rd_conecatapult': {'Valued.Cost': 1100},
}
EXTRA = {}


def add_extra(a, text):
    EXTRA[a] = EXTRA.get(a, '') + '\n' + text


for _a in ('dt_afld', 'dt_altar', 'rd_summit', 'rd_perch'):
    add_extra(_a, '\t-WithBuildingBib:')
for _a in ('dt_altar', 'rd_summit'):
    add_extra(_a, '\tNukePower:\n\t\tBeaconPoster: atomic')
add_extra('dt_afld', '\t--Production:\n\t--ProductionBar:')
for _a in ('dt_harv', 'rd_harv'):
    add_extra(_a, '\tStoresResources:\n\t\tCapacity: 20\n\t-WithFacingSpriteBody:')
add_extra('rd_whistle_camera', '\tRenderSpritesEditorOnly:\n\t\tImage: camera')
ENGINEER = '''\tGrantConditionOnPrerequisite@GLOBALREUSABLEENGINEER:
\t\tCondition: global-reusable-engineers
\t\tPrerequisites: global-reusable-engineers
\tCaptures:
\t\tRequiresCondition: !global-reusable-engineers
\t\tCaptureTypes: building, defense, tech
\t\tPlayerExperience: 500
\t\tConsumedByCapture: True
\tCaptures@REUSABLE:
\t\tRequiresCondition: global-reusable-engineers
\t\tCaptureTypes: building, defense, tech
\t\tPlayerExperience: 500
\t\tCaptureDelay: 375
\t\tConsumedByCapture: False
\t\tEnterCursor: ability
\t\tEnterBlockedCursor: move-blocked'''
for _a in ('dt_farmer', 'rd_sapper'):
    add_extra(_a, ENGINEER)
for _a in ('dt_proc', 'rd_proc'):
    add_extra(_a, '\tDockHost:\n\t\tDockAngle: 256\n\t\tDockOffset: 0, 1c0, 0\n\tFreeActor:\n\t\tSpawnOffset: 1,2\n\t\tFacing: 256')
for _a in ('dt_fact', 'rd_fact'):
    add_extra(_a, '\t--Valued:\n\t--Power:\n\t--Health:')   # keep Cameo's conyard values
WEAPON_MAP = {'M60mg': 'ra1_allies_alliedapc_gun'}

B = '^CoqBuilding'
# actor -> Cameo parents (our own ^DongTaoUnit etc. are kept automatically)
PARENTS = {
    'dt_fact': [B, '^Conyard'], 'rd_fact': [B, '^Conyard'],
    'dt_powr': [B, '^PowerPlant'], 'rd_powr': [B, '^PowerPlant'], 'dt_bigpowr': [B, '^PowerPlant'], 'rd_bigpowr': [B, '^PowerPlant'],
    'dt_goldmine': [B], 'dt_hatch': [B, '^StoresResources'],
    'dt_afld': [B, '^IsAircraftFactory'], 'rd_oak': [B, '^IsAircraftFactory'],
    'dt_proc': [B, '^Refinery'], 'rd_proc': [B, '^Refinery'],
    'dt_barr': [B, '^IsBarrack'], 'rd_barr': [B, '^IsBarrack'],
    'dt_weap': [B, '^IsWeaponFactory'], 'rd_weap': [B, '^IsWeaponFactory'],
    'dt_radar': [B, '^RadarBuilding'], 'rd_radar': [B, '^RadarBuilding'],
    'dt_temple': [B, '^IsTechnoBuilding'], 'rd_cave': [B, '^IsTechnoBuilding'],
    'dt_altar': [B, '^PrimarySuperweapon'], 'rd_summit': [B, '^PrimarySuperweapon'],
    'dt_wall': ['^CoqWall'], 'rd_palisade': ['^CoqWall'],
    'dt_nest': ['^CoqDefense', '^BasicDefenseTemplate', '^AutoTargetGround'],
    'dt_mortar': ['^CoqDefense', '^BasicDefenseTemplate', '^AutoTargetGround'],
    'rd_conelauncher': ['^CoqDefense', '^BasicDefenseTemplate', '^AutoTargetGround'],
    'rd_perch': ['^CoqDefense', '^BasicDefenseTemplate', '^AutoTargetGround'],
    'dt_firecracker': ['^CoqDefense', '^AntiAirDefenseTemplate', '^AutoTargetAir'],
    'rd_whistle_camera': ['CAMERA'],
    'dt_motherhen': ['^CoqInfantry'], 'rd_herbalist': ['^CoqInfantry'],
    'dt_farmer': ['^CoqInfantry', '^IsEngineer', '^EngineerDefaultWeapons'],
    'rd_sapper': ['^CoqInfantry', '^IsEngineer', '^EngineerDefaultWeapons'],
    'dt_mcv': ['^RAMCV'], 'rd_mcv': ['^RAMCV'],
    'dt_harv': ['^Tank', '^HarvesterTemplate', '^SelectableEconomicUnit', '^Harvester'],
    'rd_harv': ['^Tank', '^HarvesterTemplate', '^SelectableEconomicUnit', '^Harvester'],
    'dt_ricetruck': ['^CoqVehicle', '^CargoVehicle'], 'rd_ram': ['^CoqVehicle', '^CargoVehicle'],
    'dt_tractor': ['^CoqTank', '^AutoTargetGroundAssaultMove'], 'rd_stump': ['^CoqTank', '^AutoTargetGroundAssaultMove'],
    'dt_criminal': ['^CoqTank', '^AutoTargetGroundAssaultMove'], 'rd_woodtank': ['^CoqTank', '^AutoTargetGroundAssaultMove'],
    'dt_eggcatapult': ['^CoqTank', '^AutoTargetGroundAssaultMove'], 'rd_conecatapult': ['^CoqTank', '^AutoTargetGroundAssaultMove'],
    'dt_chickcannon': ['^CoqTank'],
    'rd_flyingsquirrel': ['^CoqHelicopter', '^AutoTargetGroundAssaultMove'],
    'rd_squadron': ['^CoqHelicopter', '^AutoTargetGroundAssaultMove'],
}
# our parents that are replaced
REPLACE = {'^Soldier': '^CoqInfantry', '^Vehicle': '^CoqVehicle', '^Helicopter': '^CoqHelicopter',
           '^Building': B, '^2x2Shape': None, '^3x2Shape': None, '^PrimaryBuilding': None,
           '^CargoPips': None}

IMPORT = re.compile(r'^(Valued|Health|Armor|Mobile|RevealsShroud(@.*)?|Selectable|Buildable|Building|Power|Exit@.*|'
                    r'HitShape(@.*)?|Armament(@.*)?|Turreted(@.*)?|AttackFrontal|AttackTurreted|'
                    r'AttackAircraft|AttackGarrisoned|WithSpriteTurret(@.*)?|WithMuzzleOverlay|Cargo|Aircraft|'
                    r'Harvester|StoresResources|DockHost|Refinery|FreeActor|WithResourceLevelOverlay|'
                    r'GrantConditionOnDeploy|Voiced|CashTrickler|NukePower|DetectCloaked(@.*)?|ChangesHealth(@.*)?|'
                    r'WithProductionDoorOverlay|WithIdleOverlay(@.*)?|RallyPoint|AmmoPool(@.*)?|'
                    r'Rearmable|WithAmmoPipsDecoration|WithCargoPipsDecoration|RevealOnFire|'
                    r'WithHarvesterSpriteBody|WithDockingAnimation|WithDeployAnimation|'
                    r'SpawnActorPower(@.*)?|GrantExternalConditionPower(@.*)?|AttackBomber|'
                    r'ParatroopersPower(@.*)?|AirstrikePower(@.*)?|SupportPowerChargeBar|ProvidesRadar|'
                    r'Cloak(@.*)?|WithMoveAnimation|Reservable|WithResupplyAnimation)$')
KEEP_SUB = {'Building': {'Footprint', 'Dimensions', 'LocalCenterOffset'},
            'Selectable': {'Bounds', 'DecorationBounds'},
            'Mobile': {'Speed', 'TurnSpeed', 'Locomotor'},
            'Health': {'HP'}, 'Armor': {'Type'}, 'Valued': {'Cost'}, 'Power': {'Amount'},
            'Aircraft': {'Speed', 'TurnSpeed', 'CruiseAltitude', 'AltitudeVelocity', 'CanHover', 'VTOL',
                         'TakeoffSounds', 'LandingSounds', 'IdleBehavior', 'PauseOnCondition', 'Repulsable',
                         'CanSlide', 'MaximumPitch'},
            'Buildable': {'Queue', 'BuildPaletteOrder', 'Prerequisites', 'Description', 'BuildLimit', 'BuildDuration'}}

# RA sub-keys we never copy (RA-only conditions, palettes, images)
DROP_SUB = {'RenderSprites': {'Palette', 'PlayerPalette', 'FactionImages'},
            'Buildable': {'IconPalette', 'BuildAtProductionType'}}

QUEUES = {'Building': 'Building, RABuilding', 'Defense': 'Defence, RADefence', 'Infantry': 'Infantry, RAInfantry',
          'Vehicle': 'Vehicle, RAVehicle', 'Aircraft': 'Aircraft, RAAircraft', 'Ship': 'Ship, RAShip'}

# RA traits that Cameo templates replace (or that do not exist the same way there)
SKIP_FROM_RA = {'Production', 'ProductionBar', 'ProductionQueue', 'PrimaryBuilding', 'WithBuildingBib',
                'Harvester', 'StoresResources', 'DockClientManager', 'Refinery', 'DockHost', 'FreeActor',
                'WithResourceLevelOverlay'}


def dump(node, depth=0):
    out = []
    for k, c in node.children.items():
        line = '\t' * depth + k + ':'
        if c.value != '':
            line += ' ' + c.value
        out.append(line)
        out += dump(c, depth + 1)
    return out


def load_blocks():
    blocks = {}
    comments = {}
    for f in sorted(os.listdir(SRC)):
        if not f.endswith('.yaml') or f in ('coqconquer-ai.yaml', 'coqconquer-disable-ra.yaml', 'dongtao-world.yaml'):
            continue
        root = parse(open(os.path.join(SRC, f), encoding='utf-8').read(), f)
        for k, c in root.children.items():
            blocks[k] = (f, c)
    return blocks


# Cameo's version of each Red Alert parent: (RA HP, RA cost) -> (Cameo HP, Cameo cost).
# Our actors keep the same ratios to their RA parent as in the standalone game.
CAMEO_SCALE = {
    'APC': ((35000, 850), (50000, 1680)), 'APWR': ((70000, 500), (250000, 1000)),
    'ARTY': ((10000, 850), (30000, 1240)), 'BARR': ((60000, 500), (200000, 1000)),
    'TENT': ((60000, 500), (200000, 1000)), 'DOME': ((100000, 1500), (250000, 2500)),
    'E6': ((2500, 400), (5000, 500)), 'GUN': ((40000, 800), (100000, 800)),
    'AGUN': ((40000, 800), (62500, 500)), 'HARV': ((60000, 1100), (210000, 1560)),
    'HBOX': ((40000, 750), (122500, 1300)), 'PBOX': ((40000, 600), (90000, 400)),
    'HELI': ((12000, 2000), (35000, 2000)), 'HIND': ((10000, 1500), (100000, 1800)),
    'HPAD': ((80000, 500), (300000, 1500)), 'JEEP': ((15000, 500), (40000, 510)),
    'MEDI': ((6000, 200), (10000, 500)), 'MSLO': ((100000, 2500), (1000000, 10000)),
    'POWR': ((40000, 300), (125000, 500)), 'PROC': ((90000, 1400), (300000, 3000)),
    'SILO': ((30000, 150), (50000, 150)), 'STEK': ((80000, 1500), (500000, 5000)),
    'ATEK': ((60000, 1500), (500000, 5000)), 'WEAP': ((150000, 2000), (400000, 2000)),
    '1TNK': ((23000, 700), (75000, 1040)), '2TNK': ((46000, 850), (127000, 1280)),
    '3TNK': ((60000, 1150), (172000, 1450)), '4TNK': ((90000, 2000), (375000, 2000)),
}


def scale_hp(node, ra_parent=None):
    h = node.children.get('Health')
    sc = CAMEO_SCALE.get(ra_parent)
    hp_factor = sc[1][0] / sc[0][0] if sc else HP_SCALE
    if h is not None and 'HP' in h.children:
        try:
            h.children['HP'].value = str(int(round(int(h.children['HP'].value) * hp_factor / 500.0)) * 500)
        except ValueError:
            pass
    v = node.children.get('Valued')
    if sc and v is not None and 'Cost' in v.children:
        try:
            v.children['Cost'].value = str(int(round(int(v.children['Cost'].value) * sc[1][1] / sc[0][1] / 10.0)) * 10)
        except ValueError:
            pass
    for k, c in node.children.items():
        if k.split('@')[0] == 'ChangesHealth' and 'Step' in c.children:
            try:
                c.children['Step'].value = str(int(c.children['Step'].value) * HP_SCALE)
            except ValueError:
                pass


def port_actor(name, block):
    out = Node(name, '')
    parents = []
    own_parents = []
    for k, c in block.children.items():
        if k == 'Inherits' or k.startswith('Inherits@'):
            own_parents.append((k, c.value))
    if name in PARENTS:
        parents = list(PARENTS[name])
    for k, v in own_parents:
        if v.startswith('^') and v not in REPLACE and v not in parents:
            parents.append(v)  # ours (^DongTaoUnit...) or Cameo-compatible ones (^AutoTarget...)
        elif v in REPLACE and REPLACE[v] and REPLACE[v] not in parents and name not in PARENTS:
            parents.insert(0, REPLACE[v])
    if not parents:
        raise SystemExit('no parents for ' + name)
    # veterancy (ranks) like the other Cameo units and defences
    if name not in ('dt_mcv', 'rd_mcv', 'dt_harv', 'rd_harv'):
        if any(p in parents for p in ('^CoqInfantry', '^CoqVehicle', '^CoqTank', '^CoqHelicopter', '^Tank')):
            parents.append('^GainsExperienceRA')
        elif '^CoqDefense' in parents:
            parents.append('^GainsExperienceRABuilding')
    for i, p in enumerate(parents):
        out.children['Inherits' if i == 0 else 'Inherits@%d' % i] = Node('Inherits', p)

    # stats from the old RA parent (only if our block does not define the trait)
    res_path = os.path.join(RES, name + '.yaml')
    ra_parent = any(not v.startswith('^') for _, v in own_parents)
    if os.path.exists(res_path) and (ra_parent or name.startswith(('dt_', 'rd_'))):
        res = parse(open(res_path, encoding='utf-8').read(), name)
        for k, c in res.children.items():
            if k.split('@')[0] in SKIP_FROM_RA:
                continue
            if k in block.children and k.split('@')[0] not in MERGE_WITH_RA:
                continue
            if not IMPORT.match(k):
                continue
            if not ra_parent and k not in ('Valued', 'Health', 'Armor', 'Mobile', 'RevealsShroud', 'Selectable',
                                            'WithInfantryBody', 'TakeCover'):
                continue
            n = c.copy()
            for sub in DROP_SUB.get(k, ()):
                n.children.pop(sub, None)
            keep = KEEP_SUB.get(k.split('@')[0])
            if keep is not None:
                for sub in list(n.children):
                    if sub not in keep:
                        del n.children[sub]
            if k == 'Mobile' and 'Locomotor' in n.children and n.children['Locomotor'].value not in (
                    'foot', 'wheeled', 'heavywheeled', 'lighttracked', 'tracked', 'heavytracked'):
                del n.children['Locomotor']
            out.children[k] = n
    # our own block on top
    removals = []
    for k, c in block.children.items():
        if k == 'Inherits' or k.startswith('Inherits@'):
            continue
        if k.startswith('-'):
            if k[1:] in out.children:
                del out.children[k[1:]]  # it came from the RA import: just drop it
            else:
                removals.append(k)
            continue
        if k in out.children:
            ex = out.children[k]
            if c.value != '':
                ex.value = c.value
            for sk, sc in c.children.items():
                ex.children[sk] = sc.copy()
        else:
            out.children[k] = c.copy()
    # queues
    b = out.children.get('Buildable')
    if b is not None and 'Queue' in b.children:
        qs = [q.strip() for q in b.children['Queue'].value.split(',')]
        b.children['Queue'].value = ', '.join(dict.fromkeys(
            x.strip() for q in qs for x in QUEUES.get(q, q).split(',')))
    if name in EXTRA:
        extra = parse(name + ':\n' + EXTRA[name].strip('\n') + '\n', 'extra').children[name]
        for k, c in extra.children.items():
            if k.startswith('--'):
                out.children.pop(k[2:], None)   # '--Trait': drop what we imported
            elif k in out.children and not k.startswith('-'):
                ex = out.children[k]
                if c.value != '':
                    ex.value = c.value
                for sk, sc in c.children.items():
                    ex.children[sk] = sc.copy()
            else:
                out.children[k] = c.copy()
    # Cameo's engine fork uses level-based support powers (values keyed by level 1, 2, ...)
    for k, c in out.children.items():
        if not k.split('@')[0].endswith('Power') or k.split('@')[0] in ('Power', '-Power'):
            continue
        new = OrderedDict()
        for sk, sc in c.children.items():
            target = LEVEL_KEYS.get(sk)
            if target is None or (sk == target and sc.children):
                new[sk] = sc
                continue
            n = Node(target, '')
            n.children['1'] = Node('1', sc.value)
            new[target] = n
        if 'Prerequisites' not in new:
            pr = Node('Prerequisites', '')
            pr.children['1'] = Node('1', '')
            new['Prerequisites'] = pr
        c.children = new
    for k, c in out.children.items():
        if k.split('@')[0] == 'Armament':
            for sk in ('Cursor', 'OutsideRangeCursor'):
                if sk in c.children and c.children[sk].value == 'heal':
                    del c.children[sk]   # Cameo has no 'heal' cursor; use the default
        if k.split('@')[0] == 'RevealsShroud' and name in AIRCRAFT:
            c.children['Type'] = Node('Type', 'GroundPosition')
    for k in removals:
        if k[1:].split('@')[0] not in DROP_REMOVALS:
            out.children[k] = Node(k, '')
    for k, c in out.children.items():
        if k.split('@')[0] == 'Armament' and 'Weapon' in c.children:
            w = c.children['Weapon']
            w.value = WEAPON_MAP.get(w.value, w.value)
    # palette for our RGBA sprites
    if name not in NO_SPRITES:
        rs = out.children.setdefault('RenderSprites', Node('RenderSprites', ''))
        rs.children['PlayerPalette'] = Node('PlayerPalette', 'player_rgba')
    rp = next((v for _, v in own_parents if not v.startswith('^')), None)
    scale_hp(out, rp)
    for tk, sub in BALANCE.get(name, {}).items():
        t, f = tk.split('.')
        out.children.setdefault(t, Node(t, '')).children[f] = Node(f, str(sub))
    return out


def main():
    blocks = load_blocks()
    files = {}
    for name, (f, block) in blocks.items():
        if name.startswith('^'):
            n = Node(name, '')
            for k, c in block.children.items():
                n.children[k] = c.copy()
            files.setdefault(f, []).append(n)
            continue
        files.setdefault(f, []).append(port_actor(name, block))
    for f, nodes in files.items():
        lines = ['# Coq et Conquer for Cameo - ported from the standalone game (%s)' % f, '']
        for n in nodes:
            lines.append(n.key + ':')
            lines += dump(n, 1)
            lines.append('')
        text = '\n'.join(lines)
        sounds = sorted(x[4:-4] for x in os.listdir('/home/claude/cameo-port/CoqConquer/files/sounds'))
        text = re.sub(r'\b(%s)\.wav\b' % '|'.join(map(re.escape, sounds)), lambda m: 'coq_%s.wav' % m.group(1), text)
        text = text.replace('Locomotor: giantfoot', 'Locomotor: heavywheeled')
        open(os.path.join(OUT, f), 'w', encoding='utf-8').write(text)
    print('ported', sum(len(v) for v in files.values()), 'actors into', len(files), 'files')


if __name__ == '__main__':
    main()
