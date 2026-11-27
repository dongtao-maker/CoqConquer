#!/usr/bin/env python3
"""Partial linter for a Cameo ContentPack (no engine needed).

Checks, for the actors/weapons defined in one pack:
- Inherits targets exist, trait names exist as C# classes
- weapons, projectiles, warheads exist
- images and the common sequence names exist, sprite files exist
- voice sets exist, our own sound files exist
"""
import os
import re
import sys
from collections import OrderedDict

CAMEO = '/home/claude/ext/Cameo-mod'
MOD = CAMEO + '/mods/cameo'
SRC_DIRS = ['/tmp/cameoeng', CAMEO]


class Node:
    __slots__ = ('key', 'value', 'children', 'src')

    def __init__(self, key, value, src=''):
        self.key = key
        self.value = value
        self.children = OrderedDict()
        self.src = src

    def copy(self):
        n = Node(self.key, self.value, self.src)
        for k, c in self.children.items():
            n.children[k] = c.copy()
        return n


def parse(text, src=''):
    root = Node('', '', src)
    stack = [(-1, root)]
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip('\r\n')
        # strip comments (MiniYaml: # starts a comment unless escaped)
        out = []
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == '\\' and i + 1 < len(line) and line[i + 1] == '#':
                out.append('#')
                i += 2
                continue
            if ch == '#':
                break
            out.append(ch)
            i += 1
        line = ''.join(out)
        if not line.strip():
            continue
        indent = 0
        for ch in line:
            if ch == '\t':
                indent += 1
            elif ch == ' ':
                indent += 0.25
            else:
                break
        indent = int(indent)
        body = line.strip()
        if ':' in body:
            k, v = body.split(':', 1)
            k, v = k.strip(), v.strip()
        else:
            k, v = body, ''
        while stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1]
        n = Node(k, v, '%s:%d' % (src, lineno))
        if k in parent.children:
            # duplicate key in the same file node: real engine error
            DUPES.append('%s: duplicate key %s' % (n.src, k))
        parent.children[k] = n
        stack.append((indent, n))
    return root


DUPES = []


def merge(into, other):
    """MiniYaml-like merge of other's children into 'into' (children dict)."""
    for k, c in other.children.items():
        if k.startswith('-'):
            name = k[1:]
            if name in into.children:
                del into.children[name]
            else:
                into.children[k] = c.copy()  # deferred removal (applied after inherits)
            continue
        if k in into.children:
            ex = into.children[k]
            if c.value != '' or not c.children:
                ex.value = c.value
            merge(ex, c)
        else:
            into.children[k] = c.copy()


def resolve_path(p):
    if '|' not in p:
        return None
    pkg, rel = p.split('|', 1)
    if pkg == 'cameo':
        return os.path.join(MOD, rel)
    if pkg == 'ContentPacks':
        return os.path.join(MOD, 'ContentPacks', rel)
    return None


def manifest_lists(extra_includes=()):
    man = parse(open(MOD + '/mod.yaml', encoding='utf-8', errors='replace').read(), 'mod.yaml')
    lists = {k: [] for k in ('Rules', 'Sequences', 'Weapons', 'Voices', 'Notifications')}
    includes = []
    text = open(MOD + '/mod.yaml', encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'^Include:\s*(\S+)', text, re.M):
        includes.append(m.group(1))
    includes += list(extra_includes)
    for k in lists:
        if k in man.children:
            lists[k] += list(man.children[k].children.keys())
    for inc in includes:
        path = os.path.join(MOD, inc) if not os.path.isabs(inc) else inc
        if not os.path.exists(path):
            print('MISSING include', inc)
            continue
        n = parse(open(path, encoding='utf-8', errors='replace').read(), inc)
        for k in lists:
            if k in n.children:
                lists[k] += list(n.children[k].children.keys())
    return lists


def load_merged(files, pack_root=None):
    top = Node('', '')
    origin = {}
    for f in files:
        path = resolve_path(f)
        if path is None:
            continue
        if pack_root and f.startswith('ContentPacks|CoqConquer/'):
            path = os.path.join(pack_root, f[len('ContentPacks|CoqConquer/'):])
        if not os.path.exists(path):
            print('MISSING file', f)
            continue
        n = parse(open(path, encoding='utf-8', errors='replace').read(), f)
        for k, c in n.children.items():
            origin.setdefault(k, f)
            if k in top.children:
                merge(top.children[k], c)
            else:
                top.children[k] = c.copy()
    return top, origin


def resolve_actor(name, top, cache, errors, chain=()):
    if name in cache:
        return cache[name]
    if name not in top.children:
        return None
    node = top.children[name]
    result = Node(name, '')
    for k, c in node.children.items():
        if k == 'Inherits' or k.startswith('Inherits@'):
            parent = c.value
            if parent in chain:
                errors.append('%s: inheritance loop via %s' % (name, parent))
                continue
            p = resolve_actor(parent, top, cache, errors, chain + (name,))
            if p is None:
                errors.append('%s: Inherits unknown %s' % (name, parent))
                continue
            merge(result, p)
    own = Node(name, '')
    for k, c in node.children.items():
        if k == 'Inherits' or k.startswith('Inherits@'):
            continue
        own.children[k] = c
    merge(result, own)
    # leftover removals
    for k in list(result.children):
        if k.startswith('-'):
            if not name.startswith('^'):
                errors.append('%s: removes %s which it does not have' % (name, k[1:]))
            del result.children[k]
    cache[name] = result
    return result


def class_names():
    names = set()
    rx = re.compile(r'\bclass\s+(\w+)')
    for d in SRC_DIRS:
        for root, _, files in os.walk(d):
            for f in files:
                if f.endswith('.cs'):
                    try:
                        for m in rx.finditer(open(os.path.join(root, f), encoding='utf-8', errors='replace').read()):
                            names.add(m.group(1))
                    except OSError:
                        pass
    return names


def main():
    pack = sys.argv[1]  # path to ContentPacks/CoqConquer
    prefix = sys.argv[2].split(',')  # actor name prefixes owned by the pack
    content = os.path.join(pack, 'content.yaml')
    # make the include path relative to MOD if the pack is inside it, else absolute
    lists = manifest_lists([content])
    for k in lists:
        lists[k] = [f for f in lists[k]]
    rules, rorigin = load_merged(lists['Rules'], pack)
    weapons, _ = load_merged(lists['Weapons'], pack)
    seqs, _ = load_merged(lists['Sequences'], pack)
    voices, _ = load_merged(lists['Voices'], pack)
    classes = class_names()
    errors = [d for d in DUPES if 'CoqConquer' in d]
    cache = {}

    def ours(n):
        return any(n.lower().startswith(p) for p in prefix)

    our_actors = [a for a in rules.children if ours(a.lstrip('^'))]
    weapon_refs = set()
    for a in our_actors:
        r = resolve_actor(a, rules, cache, errors)
        if r is None or a.startswith('^'):
            continue
        # traits
        for k, c in r.children.items():
            t = k.split('@')[0]
            if t + 'Info' not in classes:
                errors.append('%s: unknown trait %s' % (a, t))
            for wk, wc in c.children.items():
                if wk in ('Weapon', 'CasingWeapon', 'DemolishWeapon') and wc.value:
                    weapon_refs.add((a, wc.value))
        # image / sequences
        rs = r.children.get('RenderSprites')
        image = a.lower()
        if rs is not None and 'Image' in rs.children and rs.children['Image'].value:
            image = rs.children['Image'].value.lower()
        if rs is not None:
            if image not in seqs.children:
                errors.append('%s: image %s has no sequences' % (a, image))
            else:
                img = seqs.children[image]
                needed = set()
                for k, c in r.children.items():
                    t = k.split('@')[0]
                    if t in ('WithIdleOverlay', 'WithSpriteBody', 'WithFacingSpriteBody', 'WithMuzzleOverlay',
                             'WithProductionOverlay', 'WithDeathAnimation', 'WithMoveAnimation',
                             'WithSpriteTurret', 'WithAttackAnimation', 'WithProductionDoorOverlay',
                             'WithDeployAnimation', 'WithHarvestAnimation', 'WithDockingAnimation',
                             'WithBuildingPlacedAnimation', 'WithChargeSpriteBody', 'WithInfantryBody',
                             'WithHarvesterSpriteBody', 'WithGateSpriteBody', 'WithWallSpriteBody', 'WithBuildingBib'):
                        if c.children.get('RequiresCondition') and c.children['RequiresCondition'].value == 'false':
                            continue
                        ov = c.children['Image'].value.lower() if 'Image' in c.children and c.children['Image'].value else None
                        for sk, sc in c.children.items():
                            if (sk.endswith('Sequence') or sk == 'Sequences') and sc.value and not (t == 'WithDeathAnimation' and sk == 'DeathSequence'):
                                for s in sc.value.split(','):
                                    s = s.strip()
                                    if s:
                                        if ov:
                                            if ov not in seqs.children:
                                                errors.append('%s: overlay image %s missing' % (a, ov))
                                            elif s not in seq_names(seqs, ov):
                                                errors.append('%s: image %s lacks sequence "%s"' % (a, ov, s))
                                        else:
                                            needed.add((t, sk, s))
                        if ov:
                            continue
                        defaults = {'WithSpriteBody': ('Sequence', 'idle'), 'WithFacingSpriteBody': ('Sequence', 'idle'),
                                    'WithSpriteTurret': ('Sequence', 'turret'), 'WithMoveAnimation': ('MoveSequence', 'move'),
                                    'WithIdleOverlay': ('Sequence', 'idle-overlay'), 'WithInfantryBody': ('DefaultAttackSequence', None),
                                    'WithHarvesterSpriteBody': ('Sequence', 'idle'), 'WithBuildingBib': ('Sequence', 'bib')}
                        if t in defaults:
                            dk, dv = defaults[t]
                            if dv and dk not in c.children:
                                needed.add((t, dk, dv))
                        if t == 'WithInfantryBody':
                            for s in ('stand', 'run'):
                                needed.add((t, 'body', s))
                            for fk in ('IdleSequences', 'StandSequences', 'DefaultAttackSequence', 'MoveSequence'):
                                if fk in c.children:
                                    for s in c.children[fk].value.split(','):
                                        if s.strip():
                                            needed.add((t, fk, s.strip()))
                        if t == 'WithDeathAnimation':
                            pre = c.children['DeathSequence'].value if 'DeathSequence' in c.children else 'die'
                            needed.add((t, 'DeathSequence(prefix)', pre))
                            if 'CrushedSequence' in c.children and c.children['CrushedSequence'].value:
                                needed.add((t, 'CrushedSequence', c.children['CrushedSequence'].value))

                img_seqs = set(img.children.keys())
                # inherited sequence templates
                for k, c in list(img.children.items()):
                    if k == 'Inherits' or k.startswith('Inherits'):
                        if c.value in seqs.children:
                            img_seqs |= set(seqs.children[c.value].children.keys())
                for t, sk, s in sorted(needed):
                    if sk.endswith('(prefix)'):
                        if not any(x.startswith(s) for x in img_seqs):
                            errors.append('%s: image %s has no sequence starting with "%s"' % (a, image, s))
                        continue
                    if sk == 'StandSequences' and s != 'stand':
                        continue
                    if s not in img_seqs:
                        errors.append('%s: image %s lacks sequence "%s" (%s.%s)' % (a, image, s, t, sk))
        # voice
        v = r.children.get('Voiced')
        if v is not None and 'VoiceSet' in v.children:
            vs = v.children['VoiceSet'].value
            if vs not in voices.children:
                errors.append('%s: unknown VoiceSet %s' % (a, vs))
    # weapons
    wcache = {}
    for a, w in sorted(weapon_refs):
        if w not in weapons.children:
            errors.append('%s: unknown weapon %s' % (a, w))
    for w in weapons.children:
        if not ours(w) and not w.startswith('^' ) or w.startswith('^') and not ours(w[1:]):
            continue
        r = resolve_actor(w, weapons, wcache, errors)
        if r is None or w.startswith('^'):
            continue
        for k, c in r.children.items():
            if k == 'Projectile' and c.value and c.value + 'Info' not in classes:
                errors.append('weapon %s: unknown projectile %s' % (w, c.value))
            if k.startswith('Warhead') and c.value and c.value + 'WarheadInfo' not in classes and c.value + 'Warhead' not in classes:
                errors.append('weapon %s: unknown warhead %s' % (w, c.value))
            for kk in ('Image', 'TrailImage'):
                if k == 'Projectile' and kk in c.children and c.children[kk].value:
                    im = c.children[kk].value.lower()
                    if im not in seqs.children:
                        errors.append('weapon %s: projectile image %s missing' % (w, im))
            if k.startswith('Warhead') and c.value == 'CreateEffect':
                im = c.children['Image'].value.lower() if 'Image' in c.children else 'explosion'
                if im not in seqs.children:
                    errors.append('weapon %s: effect image %s missing' % (w, im))
                elif 'Explosions' in c.children:
                    have = set(seqs.children[im].children.keys())
                    for inh in [x for x in seqs.children[im].children if x.startswith('Inherits')]:
                        p = seqs.children[im].children[inh].value
                        if p in seqs.children:
                            have |= set(seqs.children[p].children.keys())
                    for e in c.children['Explosions'].value.split(','):
                        e = e.strip()
                        if e and e not in have:
                            errors.append('weapon %s: image %s lacks explosion %s' % (w, im, e))
    # sequence files
    for img, n in seqs.children.items():
        if not ours(img):
            continue
        for path in re.findall(r'Filename:\s*(\S+)', '\n'.join(dump(n))):
            if '|' in path:
                pkg, rel = path.split('|', 1)
                d = {'coq_sprites': 'files/sprites', 'coq_icons': 'files/icons'}.get(pkg)
                if d and not os.path.exists(os.path.join(pack, d, rel)):
                    errors.append('sequence %s: missing file %s' % (img, path))
    for e in errors:
        print('ERROR', e)
    print('%d actors checked, %d errors' % (len(our_actors), len(errors)))


def seq_names(seqs, im):
    n = seqs.children[im]
    have = set(n.children.keys())
    for k, c in n.children.items():
        if k.startswith('Inherits') and c.value in seqs.children:
            have |= seq_names(seqs, c.value)
    return have


def dump(n, depth=0):
    out = []
    for k, c in n.children.items():
        out.append('\t' * depth + k + ': ' + c.value)
        out += dump(c, depth + 1)
    return out


if __name__ == '__main__':
    main()
