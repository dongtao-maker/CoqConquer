# Teach the Cameo bots to play Dong Tao and the Rodents.
# 1) central lists (mods/cameo/ai/*.yaml): wherever a Red Alert actor of a given role is listed,
#    append our actors of the same role (ConstructionYardTypes, McvTypes, PowerTypes, ...).
# 2) pack dictionary rows (BuildingFractions, UnitsToBuild, ...): copied from the RA packs with our names.
import re, sys, os

MAP = {
    'ra1_soviets_constructionyard': ['dt_fact', 'rd_fact'],
    'ra1_soviets_mobileconstructionvehicle': ['dt_mcv', 'rd_mcv'],
    'ra1_soviets_orerefinery': ['dt_proc', 'rd_proc'],
    'ra1_soviets_oretruck': ['dt_harv', 'rd_harv'],
    'ra1_soviets_barracks': ['dt_barr', 'rd_barr'],
    'ra1_soviets_warfactory': ['dt_weap', 'rd_weap'],
    'ra1_soviets_airfield': ['dt_afld', 'rd_oak'],
    'ra1_soviets_radardome': ['dt_radar', 'rd_radar'],
    'ra1_soviets_techcenter': ['dt_temple', 'rd_cave'],
    'ra1_soviets_missilesilo': ['dt_altar', 'rd_summit'],
    'ra1_powerplant': ['dt_powr', 'dt_bigpowr', 'rd_powr', 'rd_bigpowr'],
    'japan_waveforcereactor': ['dt_powr', 'dt_bigpowr', 'rd_powr', 'rd_bigpowr'],
    'ra1_soviets_flametower': ['dt_nest', 'rd_perch'],
    'ra1_soviets_teslacoil': ['dt_mortar', 'rd_conelauncher'],
    'ra1_soviets_samsite': ['dt_firecracker', 'rd_pinetower'],
    'ra1_engineer': ['dt_farmer', 'rd_sapper'],
    'ra1_allies_medic': ['dt_motherhen', 'rd_herbalist'],
    'ra1_soviets_rifleinfantry': ['dt_chicken', 'rd_guard'],
    'ra1_soviets_rocketsoldier': ['dt_grenadier', 'rd_acorn', 'dt_rocketrooster', 'rd_beaver'],
    'ra1_soviets_grenadier': ['dt_grenadier', 'rd_acorn'],
    'ra1_allies_tankdestroyer': ['dt_rocketcart'],
    'ra1_soviets_dog': ['dt_chick', 'rd_scout'],
    'ra1_soviets_shocktrooper': ['dt_dragonrooster', 'rd_driller'],
    'ra1_soviets_volkov': ['dt_dongtaorhlelas', 'dt_schweppes', 'rd_greatwhistler'],
    'ra1_allies_lighttank': ['dt_scooter'],
    'ra1_allies_apc': ['dt_ricetruck', 'rd_ram'],
    'ra1_soviets_heavytank': ['dt_tractor', 'rd_stump'],
    'ra1_soviets_mammothtank': ['dt_criminal', 'rd_woodtank'],
    'ra1_soviets_v2rocketlauncher': ['dt_eggcatapult', 'rd_conecatapult'],
    'ra1_allies_artillery': ['dt_chickcannon'],
    'ra1_soviets_flaktruck': ['dt_firecrackerlauncher', 'rd_nutflak'],
    'ra1_soviets_hindattackhelicopter': ['dt_chickcopter', 'rd_flyingsquirrel', 'rd_squadron'],
}

LIST_RE = re.compile(r'^(\t+)([A-Za-z0-9_@.-]+): (.+)$')


def patch_lists(text):
    out = []
    n = 0
    for line in text.split('\n'):
        m = LIST_RE.match(line)
        if m and not line.lstrip().startswith('#'):
            items = [x.strip() for x in m.group(3).split(',')]
            add = []
            for it in items:
                for o in MAP.get(it, []):
                    if o not in items and o not in add:
                        add.append(o)
            if add and len(items) > 1 or (add and m.group(2).endswith('Types')):
                line = line.rstrip() + ', ' + ', '.join(add)
                n += 1
        out.append(line)
    return '\n'.join(out), n


def patch_rows(text):
    """Dictionary rows keyed by a mapped actor: add the same row for our actors (if missing)."""
    lines = text.split('\n')
    ind = [len(l) - len(l.lstrip('\t')) if l.strip() else None for l in lines]
    inserts = []
    for i, l in enumerate(lines):
        s = l.strip()
        if not s or s.startswith('#'):
            continue
        key, sep, val = s.partition(':')
        if not sep or key not in MAP:
            continue
        d = ind[i]
        # the row and its children
        j = i + 1
        while j < len(lines) and (ind[j] is None or ind[j] > d):
            j += 1
        body = lines[i + 1:j]
        # sibling keys in the parent block
        a = i
        while a > 0 and (ind[a - 1] is None or ind[a - 1] >= d):
            a -= 1
        b = j
        while b < len(lines) and (ind[b] is None or ind[b] >= d):
            b += 1
        sib = {lines[k].strip().split(':')[0] for k in range(a, b) if ind[k] == d}
        new = []
        for o in MAP[key]:
            if o in sib:
                continue
            new.append('\t' * d + o + ':' + val)
            new.extend(body)
            sib.add(o)
        if new:
            inserts.append((j, new))
    for j, new in sorted(inserts, reverse=True):
        lines[j:j] = new
    return '\n'.join(lines), len(inserts)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'central':
        for f in sys.argv[2:]:
            t = open(f, encoding='utf-8').read()
            t, n1 = patch_lists(t)
            t, n2 = patch_rows(t)
            open(f, 'w', encoding='utf-8', newline='').write(t)
            print(f, 'lists:', n1, 'rows:', n2)
    elif mode == 'pack':
        out = sys.argv[2]
        res = ['# AI rows for Coq et Conquer (Dong Tao + Rodents), derived from the Red Alert packs.', '', 'Player:']
        from collections import OrderedDict
        mods = OrderedDict()
        for f in sys.argv[3:]:
            lines = open(f, encoding='utf-8').read().split('\n')
            # keep only rows whose key is mapped, with their module / sub-key path
            path = []
            i = 0
            while i < len(lines):
                l = lines[i]
                s = l.strip()
                if not s or s.startswith('#'):
                    i += 1
                    continue
                d = len(l) - len(l.lstrip('\t'))
                key, _, val = s.partition(':')
                path = path[:d]
                while len(path) < d:
                    path.append('?')
                if d >= 3 and key in MAP:
                    j = i + 1
                    while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip('\t')) > d):
                        j += 1
                    body = [x for x in lines[i + 1:j] if x.strip()]
                    sect = mods.setdefault(tuple(path[1:d]), OrderedDict())
                    for o in MAP[key]:
                        if o not in sect:
                            sect[o] = (val, body)
                    i = j
                    continue
                path.append(key)
                i += 1
        last = ()
        for p, rows in mods.items():
            for k, part in enumerate(p):
                if last[:k + 1] != p[:k + 1]:
                    res.append('\t' * (k + 1) + part + ':')
            last = p
            for o, (val, body) in rows.items():
                res.append('\t' * (len(p) + 1) + o + ':' + val)
                res.extend(body)
        open(out, 'w', encoding='utf-8').write('\n'.join(res) + '\n')
        print('pack rows:', sum(len(r) for r in mods.values()))
