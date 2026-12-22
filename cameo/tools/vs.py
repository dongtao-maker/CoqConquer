#!/usr/bin/env python3
"""Download a simulate-vs run and print wins per (our faction, Cameo faction) + per-unit value."""
import json, glob, subprocess, sys, os, collections
run, d = sys.argv[1], sys.argv[2]
os.makedirs(d, exist_ok=True)
jobs = json.loads(subprocess.run(['gh', 'api', '--paginate', f'repos/dongtao-maker/CoqConquer/actions/runs/{run}/jobs?per_page=100',
                                  '-q', '.jobs[]|select(.status=="completed")|[.id,.name]'], capture_output=True, text=True).stdout.replace(']\n[', '],[').join('[]') if False else '[]')
raw = subprocess.run(['gh', 'api', '--paginate', f'repos/dongtao-maker/CoqConquer/actions/runs/{run}/jobs?per_page=100',
                      '-q', '.jobs[]|select(.status=="completed")|.id'], capture_output=True, text=True).stdout.split()
for jid in raw:
    fn = f'{d}/job-{jid}.txt'
    if not os.path.exists(fn):
        log = subprocess.run(['gh', 'api', f'repos/dongtao-maker/CoqConquer/actions/jobs/{jid}/logs'], capture_output=True, text=True).stdout
        n = 0
        for line in log.splitlines():
            i = line.find('{"')
            if i < 0: continue
            try: r = json.loads(line[i:])
            except ValueError: continue
            if 'faction' in r and 'result' in r:
                n += 1
                json.dump(r, open(f'{d}/result-{jid}-{n}.json', 'w'))
        open(fn, 'w').write(str(n))
tab = collections.defaultdict(lambda: collections.Counter())
units = collections.defaultdict(lambda: collections.Counter())
exc = []
for f in glob.glob(f'{d}/**/result-*.json', recursive=True):
    r = json.load(open(f))
    tab[(r['faction'], r['enemy'])][r['result']] += 1
    if r.get('exception'): exc.append((r['faction'], r['enemy'], r['exception'][:200]))
    for rec in r.get('records', []):
        if rec.get('player', {}).get('faction') != r['faction']: continue
        for a in rec.get('arsenal', []):
            u = units[a['type']]
            u['built'] += a['created']; u['lost'] += a['lost_value']; u['killed'] += a['killed_value']
for fac in ('dongtao', 'rodents'):
    W = L = 0
    print(f'== {fac}')
    for (f, e), c in sorted(tab.items()):
        if f != fac: continue
        W += c['win']; L += c['loss'] + c['draw'] + c['unknown']
        print(f'  {e:16s} win {c["win"]} loss {c["loss"]} draw {c["draw"]} unk {c["unknown"]} skip {c["skipped"]}')
    print(f'  TOTAL {W}/{W+L} = {100*W/max(1,W+L):.0f}%')
if '-u' in sys.argv:
    for n, u in sorted(units.items(), key=lambda x: -x[1]['lost']):
        if u['built']: print(f'{n:24s} built {u["built"]:4d} lost$ {u["lost"]:7d} killed$ {u["killed"]:7d} ratio {u["killed"]/max(1,u["lost"]):.2f}')
for e in exc[:5]: print('EXC', e)
