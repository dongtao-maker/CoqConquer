#!/usr/bin/env python3
"""1.7 balance pass for Coq et Conquer inside Cameo.

Headless AI games (Cameo bot "medium", RTF opponents) showed both factions losing every
game with a kill/loss ratio of 0.1 to 0.3. Three causes:
  * our warheads used Red Alert style Versus tables (max ~100 %) while Cameo weapons use
    damage profiles going up to 200 %, and our tables lacked Cameo's armour types;
  * our infantry wore armour "None", which takes double damage from small arms in Cameo
    (Cameo rifle infantry wears Flak, tough infantry Plate, heroes Heroic);
  * harvesters unloaded 4x slower than Cameo ones.
This pass writes two override files (rules + weapons) merged after the generated ones.
Each weapon gets one of Cameo's own damage profiles (copied from a reference weapon) and a
damage/reload tuned so that DPS per credit matches the comparable Cameo unit.
"""
import json, os, re

OUT = '/home/claude/cameo-port/CoqConquer'
PROFILES = json.load(open('/home/claude/cameo-port/extras/versus_profiles.json'))

# weapon: (profile, {key: value})   keys: Damage, ReloadDelay, Burst, BurstDelays, Range, Spread, MinRange
WEAPONS = {
    # ---- Dong Tao infantry
    'DT_ChickPeck':      ('SMALL',   dict(Damage=2400, ReloadDelay=20, Range='2c0')),
    'DT_LegKick':        ('SMALL',   dict(Damage=5400, ReloadDelay=22, Range='4c512')),
    'DT_Droppings':      ('SMALL',   dict(Damage=5600, ReloadDelay=20)),
    'DT_BoiledEgg':      ('GRENADE', dict(Damage=16500, ReloadDelay=48)),
    'DT_DragonStomp':    ('AT',      dict(Damage=28000, ReloadDelay=45, Range='4c0')),
    'DT_TaoStomp':       ('GRENADE', dict(Damage=80000, ReloadDelay=60)),
    'DT_TaoPeck':        ('FLAK',    dict(Damage=50000, ReloadDelay=40)),
    'DT_Gobble':         ('SMALL',   dict(Damage=46000, ReloadDelay=40)),
    'DT_TurkeyPeck':     ('AT',      dict(Damage=16000, ReloadDelay=20)),
    # ---- Dong Tao vehicles / aircraft / defences
    'DT_ScooterMG':      ('MG',      dict(Damage=4500, ReloadDelay=14, Burst=3, BurstDelays=3)),
    'DT_NestMG':         ('MG',      dict(Damage=4000, ReloadDelay=15, Burst=2, BurstDelays=3, Range='6c0')),
    'DT_FirecrackerAA':  ('FLAK',    dict(Damage=11000)),
    'DT_FirecrackerGround': ('GRENADE', dict(Damage=8000)),
    'DT_TractorGun':     ('CANNON',  dict(Damage=36000, ReloadDelay=55)),
    'DT_GiantEgg':       ('ARTY',    dict(Damage=40000, ReloadDelay=150, Range='30c0')),
    'DT_Coconut':        ('CANNON',  dict(Damage=28000, ReloadDelay=50, Range='5c512')),
    'DT_CopterDroppings': ('MG',     dict(Damage=5800, ReloadDelay=10)),
    'DT_EggBomb':        ('GRENADE', dict(Damage=16000)),
    'DT_PluckedChicken': ('ARTY',    dict(Damage=70000, ReloadDelay=300, Range='512c0', MinRange='3c0')),  # 1.7: short minimum range so it never shells itself; the cannon never chases (ChickenGlideLauncher.BlockChaseMoves), so no path-search crash
    'DT_GlideChicken':   ('ARTY',    dict(Damage=140000)),  # glide launch (deploy): twice the catapult (hero, 1.7)
    'DT_CriminalFlak':   ('FLAK',    dict(Damage=26000, ReloadDelay=45, Burst=4, BurstDelays=5, Range='9c0', WH='MissileAP_Heavy')),  # 1.7.1: anti-air missiles
    'DT_CriminalCannon': (None,      dict(Damage=24000, ReloadDelay=95, Burst=2, BurstDelays=8, WH='CannonHE_Medium')),
    # ---- Rodents
    'RD_Sling':          ('SMALL',   dict(Damage=4300, ReloadDelay=20, Range='5c0')),
    'RD_AcornVolley':    ('SMALL',   dict(Damage=2200, ReloadDelay=15)),
    'RD_DrillBite':      ('AT',      dict(Damage=24000, ReloadDelay=40, Range='3c0')),
    'RD_Whistle':        ('GRENADE', dict(Damage=60000, ReloadDelay=60, Spread='1c0')),
    'RD_StumpGun':       ('CANNON',  dict(Damage=22000, ReloadDelay=42, Range='5c512')),
    'RD_GiantPineCone':  ('ARTY',    dict(Damage=66000, ReloadDelay=100, Range='11c0')),
    'RD_AirAcorns':      ('MG',      dict(Damage=7500, ReloadDelay=10)),
    'RD_WalnutBomb':     ('ARTY',    dict(Damage=54000, ReloadDelay=70)),
    'RD_HazelnutSpit':   ('CANNON',  dict(Damage=24000, ReloadDelay=50)),
    # ---- 1.7 new units (their full weapons are in new17-weapons.yaml)
    'DT_FireworkRocket': ('AT',      dict(Damage=22000)),
    'DT_RocketPod':      ('MISSILE', dict(Damage=15000)),
    'RD_LogThrow':       ('AT',      dict(Damage=26000)),
    'RD_NutFlak':        ('FLAK',    dict(Damage=14000)),
    'RD_PineBolt':       ('FLAK',    dict(Damage=12000)),
    'RD_PineConeAT':     ('AT',      dict(Damage=34000, ReloadDelay=45, Range='7c0')),
}
# new weapons that only inherit (own damage for a defence that used to share an infantry weapon)
NEW_WEAPONS = {
    'RD_PerchVolley': ('RD_AcornVolley', 'MG', dict(Damage=4000, ReloadDelay=15, Burst=2, BurstDelays=3, Range='6c0')),
}

# actor: {Trait.Key: value}
ACTORS = {
    # Dong Tao infantry
    'dt_chick':          {'Health.HP': 12000, 'Armor.Type': 'Flak'},
    'dt_chicken':        {'Health.HP': 22000, 'Armor.Type': 'Flak'},
    'dt_grenadier':      {'Health.HP': 18000, 'Armor.Type': 'Flak'},
    'dt_dragonrooster':  {'Health.HP': 45000, 'Armor.Type': 'Plate'},
    'dt_motherhen':      {'Armor.Type': 'Flak'},
    'dt_farmer':         {'Armor.Type': 'Flak'},
    'dt_dongtaorhlelas': {'Health.HP': 220000, 'Armor.Type': 'Heroic'},
    'dt_schweppes':      {'Health.HP': 200000, 'Armor.Type': 'Heroic'},
    # Dong Tao vehicles / aircraft
    'dt_scooter':        {'Health.HP': 32000, 'Armor.Type': 'Scout'},
    'dt_firecrackerlauncher': {'Health.HP': 40000, 'Armor.Type': 'Light'},
    'dt_tractor':        {'Health.HP': 125000, 'Armor.Type': 'Heavy'},
    'dt_eggcatapult':    {'Health.HP': 40000, 'Armor.Type': 'Medium'},
    'dt_criminal':       {'Health.HP': 500000, 'Armor.Type': 'Superheavy'},
    'dt_chickcopter':    {'Health.HP': 50000, 'Armor.Type': 'Helicopter'},
    'dt_chickcannon':    {'Health.HP': 70000, 'Armor.Type': 'Heroic'},
    'dt_kite':           {'Health.HP': 22000, 'Armor.Type': 'Helicopter'},
    # Rodent infantry
    'rd_scout':          {'Health.HP': 10000, 'Armor.Type': 'Flak'},
    'rd_guard':          {'Health.HP': 20000, 'Armor.Type': 'Flak'},
    'rd_acorn':          {'Health.HP': 18000, 'Armor.Type': 'Flak'},
    'rd_driller':        {'Health.HP': 42000, 'Armor.Type': 'Plate'},
    'rd_herbalist':      {'Armor.Type': 'Flak'},
    'rd_sapper':         {'Armor.Type': 'Flak'},
    'rd_greatwhistler':  {'Health.HP': 170000, 'Armor.Type': 'Heroic'},
    # Rodent vehicles / aircraft
    'rd_stump':          {'Health.HP': 100000, 'Armor.Type': 'Heavy'},
    'rd_conecatapult':   {'Health.HP': 40000, 'Armor.Type': 'Medium'},
    'rd_woodtank':       {'Health.HP': 180000, 'Armor.Type': 'Heavy', 'Mobile.Speed': 75},
    'rd_flyingsquirrel': {'Health.HP': 45000, 'Armor.Type': 'Helicopter'},
    'rd_squadron':       {'Health.HP': 50000, 'Armor.Type': 'Helicopter'},
    # defences
    'rd_perch':          {'Armament.Weapon': 'RD_PerchVolley'},
    'rd_beaver':         {'Health.HP': 24000},
    'rd_nutflak':        {'Health.HP': 45000, 'Valued.Cost': 600},
    'dt_rocketrooster':  {'Health.HP': 22000},
    'dt_ricetruck': {'Health.HP': 120000},
    'dt_rocketcart': {'Health.HP': 172000, 'Armor.Type': 'Heavy', 'Valued.Cost': 1450, 'Mobile.Speed': 66, 'Mobile.TurnSpeed': 14, 'Mobile.Locomotor': 'tracked', 'RevealsShroud.Range': '6c0', 'Buildable.BuildDurationModifier': 50, 'Armament.Weapon': 'ra1_soviets_heavytank_105mm', 'Armament.LocalOffset': '300,85,500, 300,-85,500', 'Armament.Recoil': 64, 'Armament.RecoilRecovery': 38},  # 1.8: exactly the Soviet heavy tank (stats and 105 mm cannon)
    'dt_nest': {'Health.HP': 60000},
    'rd_pinetower': {'Health.HP': 60000, 'Armor.Type': 'Concrete'},
    'dt_mortar': {'Health.HP': 85000},
    'rd_ram': {'Valued.Cost': 900},
    'rd_conelauncher': {'Health.HP': 85000},
}
# harvesters: unload as fast as Cameo's ore trucks
for h in ('dt_harv', 'rd_harv'):
    ACTORS[h] = {'Health.HP': 160000, 'Harvester.BaleLoadDelay': 3, 'Harvester.BaleUnloadDelay': 1, 'Mobile.Speed': 85, 'StoresResources.Capacity': 30}


def versus_block(profile, ind):
    vs = PROFILES[profile]
    return ''.join('%s%s: %d\n' % (ind, k, v) for k, v in sorted(vs.items()))


def weapon_block(name, profile, keys, inherits=None):
    s = '%s:\n' % name
    if inherits:
        s += '\tInherits: %s\n' % inherits
    for k in ('ReloadDelay', 'Burst', 'BurstDelays', 'Range', 'MinRange'):
        if k in keys:
            s += '\t%s: %s\n' % (k, keys[k])
    wh = ''
    if 'Damage' in keys:
        wh += '\t\tDamage: %d\n' % keys['Damage']
    if 'Spread' in keys:
        wh += '\t\tSpread: %s\n' % keys['Spread']
    if profile:
        wh += '\t\tVersus:\n' + versus_block(profile, '\t\t\t')
    if wh:
        s += '\tWarhead@%s:\n' % keys.get('WH', '1Dam') + wh
    return s + '\n'


def build():
    w = ['# Coq et Conquer 1.7: Cameo damage profiles and DPS per credit (generated by rebalance17.py)\n\n']
    for n, (p, k) in WEAPONS.items():
        w.append(weapon_block(n, p, k))
    for n, (parent, p, k) in NEW_WEAPONS.items():
        w.append(weapon_block(n, p, k, inherits=parent))
    open(OUT + '/yaml/balance17-weapons.yaml', 'w', encoding='utf-8').write(''.join(w))

    r = ['# Coq et Conquer 1.7: Cameo armour classes, hit points, harvester speed (generated by rebalance17.py)\n\n']
    for a, kv in ACTORS.items():
        traits = {}
        for tk, v in kv.items():
            t, k = tk.split('.')
            traits.setdefault(t, []).append((k, v))
        r.append('%s:\n' % a + ''.join('\t%s:\n' % t + ''.join('\t\t%s: %s\n' % (k, v) for k, v in kv2)
                                     for t, kv2 in traits.items()) + '\n')
    open(OUT + '/yaml/balance17-rules.yaml', 'w', encoding='utf-8').write(''.join(r))

    c = open(OUT + '/content.yaml', encoding='utf-8').read()
    if 'balance17-rules.yaml' not in c:
        c = c.replace('\tContentPacks|CoqConquer/yaml/ai.yaml\n',
                      '\tContentPacks|CoqConquer/yaml/ai.yaml\n\tContentPacks|CoqConquer/yaml/balance17-rules.yaml\n')
        c = c.replace('\tContentPacks|CoqConquer/yaml/weapons.yaml\n',
                      '\tContentPacks|CoqConquer/yaml/weapons.yaml\n\tContentPacks|CoqConquer/yaml/balance17-weapons.yaml\n')
        open(OUT + '/content.yaml', 'w', encoding='utf-8').write(c)
    print('balance 1.7 written: %d weapons, %d actors' % (len(WEAPONS) + len(NEW_WEAPONS), len(ACTORS)))


if __name__ == '__main__':
    build()
