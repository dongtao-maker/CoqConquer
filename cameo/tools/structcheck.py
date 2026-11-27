#!/usr/bin/env python3
"""Structural checks: one sprite body per name, Requires<> and NotBefore<> style dependencies."""
import os, re, sys
sys.path.insert(0, '/home/claude/tools')
from cameolint import manifest_lists, load_merged, resolve_actor, SRC_DIRS

decl = re.compile(r'class\s+(\w+Info)\b[^{]*?:\s*([^{]+)', re.S)
bases, requires = {}, {}
for d in SRC_DIRS:
    for root, _, files in os.walk(d):
        for f in files:
            if f.endswith('.cs'):
                t = open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
                for m in re.finditer(r'class\s+(\w+Info)\b\s*(?:<[^>]*>)?\s*:\s*([^{]+)\{', t):
                    name, bl = m.group(1), m.group(2)
                    parts = [p.strip() for p in re.split(r',(?![^<]*>)', bl)]
                    b = [p.split('<')[0] for p in parts if not p.startswith('Requires') and p.split('<')[0].endswith('Info') and not re.match(r'I[A-Z]', p)]
                    bases[name] = b[0] if b else None
                    req = []
                    for p in parts:
                        rm = re.match(r'Requires<(.+)>$', p)
                        if rm:
                            req += [x.strip() for x in rm.group(1).split(',')]
                    requires[name] = req

def chain(n):
    out = []
    while n and n not in out:
        out.append(n); n = bases.get(n)
    return out

lists = manifest_lists([])
rules, _ = load_merged(lists['Rules'])
cache, errs = {}, []
prefix = tuple(sys.argv[1].split(',')) if len(sys.argv) > 1 else ('dt_', 'rd_')
bad = 0
for a in rules.children:
    if not a.startswith(prefix):
        continue
    r = resolve_actor(a, rules, cache, errs)
    types = {}
    bodies = {}
    for k, c in r.children.items():
        t = k.split('@')[0] + 'Info'
        types.setdefault(t, []).append(k)
        cl = chain(t)
        if any(x in ('WithSpriteBodyInfo',) for x in cl) or t.endswith('BodyInfo') and t.startswith('With'):
            nm = c.children['Name'].value if 'Name' in c.children else 'body'
            bodies.setdefault(nm, []).append(k)
    for nm, ks in bodies.items():
        if len(ks) > 1:
            print('BODY  %s: several sprite bodies named %s: %s' % (a, nm, ', '.join(ks))); bad += 1
    have = set()
    for t in types:
        have |= set(chain(t))
    for t in types:
        for req in requires.get(t, []):
            if req.startswith('I') and req[1].isupper():
                continue
            if req not in have:
                print('REQ   %s: %s requires %s' % (a, types[t][0], req)); bad += 1
print(bad, 'structural problems')
