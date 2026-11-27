#!/usr/bin/env python3
"""Check required (FieldLoader.Require) and unknown trait fields for our actors."""
import os, re, sys
sys.path.insert(0, '/home/claude/tools')
from cameolint import manifest_lists, load_merged, resolve_actor, SRC_DIRS

decl = re.compile(r'^(\t*)(?:public |internal |sealed |abstract |static |partial )*(?:class|record)\s+(\w+)(?:<[^>]*>)?\s*(?:\(.*?\))?\s*(?::\s*([^{\n]+))?')
field = re.compile(r'^\s*public\s+(?:readonly\s+)?(?:static\s+)?[\w<>\[\],.? ]+?\s+(\w+)\s*(?:=|;)')

def parse_classes():
    info = {}
    for d in SRC_DIRS:
        for root, _, files in os.walk(d):
            for f in files:
                if not f.endswith('.cs'):
                    continue
                lines = open(os.path.join(root, f), encoding='utf-8', errors='replace').read().split('\n')
                i = 0
                while i < len(lines):
                    m = decl.match(lines[i])
                    if m and (m.group(2).endswith('Info') or m.group(2).endswith('Warhead')):
                        ind, name, bases = m.group(1), m.group(2), (m.group(3) or '')
                        base = None
                        for b in bases.split(','):
                            b = b.strip().split('<')[0].split('.')[-1]
                            if b.endswith('Warhead') and not (b.startswith('I') and b[1].isupper()):
                                base = b; break
                            if b.endswith('Info') and not b.startswith('I'):
                                base = b; break
                            if b.endswith('Info') and b.startswith('I') and len(b) > 1 and b[1].islower():
                                base = b; break
                        req, fields = set(), set()
                        attrs = []
                        j = i + 1
                        while j < len(lines):
                            ln = lines[j]
                            if re.match(r'^' + ind + r'}', ln) and not ln.startswith(ind + '\t'):
                                break
                            if re.match(r'^' + ind + r'\t(?:public |sealed |abstract |static )*class ', ln):
                                pass
                            s = ln.strip()
                            if s.startswith('['):
                                attrs.append(s)
                            else:
                                fm = field.match(ln) if ln.startswith(ind + '\t') and not ln.startswith(ind + '\t\t') else None
                                if fm and '(' not in ln.split('=')[0]:
                                    n = fm.group(1)
                                    a = ' '.join(attrs)
                                    if 'FieldLoader.Ignore' not in a:
                                        fields.add(n)
                                        if 'FieldLoader.Require' in a:
                                            req.add(n)
                                if s:
                                    attrs = []
                            j += 1
                        info[name] = (base, req, fields)
                    i += 1
    return info

def chain(info, name):
    req, fields = set(), set()
    seen = set()
    while name and name in info and name not in seen:
        seen.add(name)
        b, r, f = info[name]
        req |= r; fields |= f
        name = b
    return req, fields

info = parse_classes()
lists = manifest_lists([])
rules, _ = load_merged(lists['Rules'])
cache, errs = {}, []
bad = 0
for a in rules.children:
    if not a.startswith(tuple(sys.argv[-1].split(','))) if sys.argv[-1].endswith('_') else not a.startswith(('dt_', 'rd_')):
        continue
    r = resolve_actor(a, rules, cache, errs)
    for k, c in r.children.items():
        t = k.split('@')[0]
        if t + 'Info' not in info:
            continue
        req, fields = chain(info, t + 'Info')
        have = set(c.children)
        miss = sorted(req - have)
        if miss:
            print('MISSING  %s %s: %s' % (a, k, ', '.join(miss))); bad += 1
        unk = sorted(x for x in have - fields if not x.startswith('-'))
        if unk and '--unknown' in sys.argv:
            print('UNKNOWN  %s %s: %s' % (a, k, ', '.join(unk)))
print(bad, 'actors/traits with missing required fields')

# weapons: projectile and warhead required fields
weapons, _ = load_merged(lists['Weapons'])
wcache = {}
wbad = 0
for w in weapons.children:
    if not w.upper().startswith(('DT_', 'RD_')):
        continue
    r = resolve_actor(w, weapons, wcache, errs)
    if r is None:
        continue
    for k, c in r.children.items():
        cls = None
        if k == 'Projectile' and c.value:
            cls = c.value + 'Info'
        elif k.startswith('Warhead') and c.value:
            cls = c.value + 'Warhead' if c.value + 'Warhead' in info else c.value + 'WarheadInfo'
        if not cls:
            continue
        req, fields = chain(info, cls)
        miss = sorted(req - set(c.children))
        if miss:
            print('MISSING  weapon %s %s(%s): %s' % (w, k, c.value, ', '.join(miss))); wbad += 1
print(wbad, 'weapon parts with missing required fields')
