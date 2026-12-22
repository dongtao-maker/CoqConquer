#!/usr/bin/env python3
"""Headless AI-vs-AI games for Coq et Conquer inside Cameo.

Usage: run_sims.py CAMEO_SRC OUT_DIR FACTION GAME_INDEX [BOT] [MAP]

One game: FACTION (dongtao/rodents) played by a Cameo bot against the same bot
playing a faction drawn at random from the Random Tournament Faction (RTF) list.
The map variant and referee seat come from Cameo's own match harness
(tools/ai/run_ai_match_batch.py); the winner is read from the replay trailer.
"""
import json, os, pathlib, random, re, shutil, struct, subprocess, sys, time, threading

src = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2]).resolve()
faction = sys.argv[3]
game = int(sys.argv[4])
bot = sys.argv[5] if len(sys.argv) > 5 else 'medium'
sys.path.insert(0, str(src / 'tools' / 'ai'))
import run_ai_match_batch as H  # noqa: E402

RTF = [f.strip() for f in re.search(r'RandomTournament:.*?RandomFactionMembers: ([^#\n]+)',
       (src / 'mods/cameo/ContentPacks/Core/yaml/faction.yaml').read_text(encoding='utf-8'), re.S).group(1).split(',') if f.strip()]
rng = random.Random(f'{faction}-{game}-{os.environ.get("SIM_SEED", "1")}')
usable = [f for f in RTF if (H.starting_unit_group(f, 'light') or H.starting_unit_group(f, 'none') or (None,))[0]]
enemy = rng.choice(usable)  # the harness cannot pre-place a faction with no light/none start group
if os.environ.get('SIM_ENEMY'):  # a chosen Cameo faction instead of a random one
    enemy = os.environ['SIM_ENEMY']
    if enemy not in usable:
        out.mkdir(parents=True, exist_ok=True)
        (out / f'result-{faction}-{game:02d}.json').write_text(json.dumps(
            {'faction': faction, 'game': game, 'enemy': enemy, 'result': 'skipped'}), encoding='utf-8')
        print('skipped: the harness cannot start', enemy); sys.exit(0)
ours_first = game % 2 == 0
a, b = (faction, enemy) if ours_first else (enemy, faction)
variant = f'sim_{faction}_{game:02d}'
matchup = {'side_a': {'faction': a, 'bot': bot}, 'side_b': {'faction': b, 'bot': bot}, 'variant': variant}

out.mkdir(parents=True, exist_ok=True)
support = out / f'support-{faction}-{game:02d}'
if support.exists():
    shutil.rmtree(support)
map_dir = support / H.USER_MAP_DIR / variant
map_dir.parent.mkdir(parents=True)
mapsrc = pathlib.Path(os.environ.get('SIM_MAP', str(H.DEFAULT_MAP)))
H.write_variant_from_oramap(mapsrc, map_dir, matchup, int(os.environ.get('SIM_TIME_LIMIT', '2')))
(support / 'Logs').mkdir()

engine = src / 'engine'
mod = 'cameo-dev' if (engine / 'mods/cameo-dev/mod.yaml').is_file() and os.environ.get('SIM_DEV', '1') == '1' else 'cameo'
args = ['dotnet', 'bin/OpenRA.dll', f'Game.Mod={mod}', 'Sound.Device=none', 'Engine.EngineDir=..',
        f'Engine.ModSearchPaths={src / "mods"},{engine / "mods"}', f'Engine.SupportDir={support}',
        f'Launch.Map={variant}', 'Launch.Benchmark=sim-', 'Graphics.VSync=False', 'Graphics.Mode=Windowed',
        'Graphics.WindowedSize=640,480', 'Game.Platform=Null']
print('game', game, ':', a, 'vs', b, flush=True)
t0 = time.time()
env = dict(os.environ, ALSOFT_DRIVERS='null')
p = subprocess.Popen(args, cwd=engine, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', env=env)
tail = []
def pump():
    for line in p.stdout:
        tail.append(line); del tail[:-200]
th = threading.Thread(target=pump, daemon=True); th.start()
limit = int(os.environ.get('SIM_WALL', '4800'))
while p.poll() is None and time.time() - t0 < limit:
    time.sleep(5)
if p.poll() is None:
    p.terminate(); time.sleep(10); p.kill()
th.join(5)
wall = round(time.time() - t0)

def replay_meta(path):
    data = path.read_bytes()
    n, end = struct.unpack('<ii', data[-8:])
    if end != -2:
        return None
    start = len(data) - n - 16
    s, v = struct.unpack('<ii', data[start:start + 8])
    body = data[start + 8:start + 8 + n]
    # BinaryWriter string: 7-bit encoded length then UTF-8
    i, ln, shift = 0, 0, 0
    while True:
        byte = body[i]; i += 1
        ln |= (byte & 0x7f) << shift; shift += 7
        if byte < 0x80: break
    return body[i:i + ln].decode('utf-8', 'replace')

res = {'mod': mod, 'faction': faction, 'game': game, 'enemy': enemy, 'ours_slot': 'Multi0' if ours_first else 'Multi1', 'bot': bot,
       'exit': p.returncode, 'wall_s': wall, 'result': 'unknown'}
reps = sorted(support.glob('Replays/**/*.orarep'))
ticks = H.tick_time_last_tick(support / 'Logs')
res['ticks'] = ticks
if reps:
    meta = replay_meta(reps[-1]) or ''
    res['meta'] = meta[-6000:]
    players = re.split(r'\n\tPlayer@', meta)
    for blk in players[1:]:
        fac = re.search(r'\n\t\tFactionId: (\S+)', blk)
        oc = re.search(r'\n\t\tOutcome: (\S+)', blk)
        if fac and oc and fac.group(1) == faction:
            res['result'] = {'Won': 'win', 'Lost': 'loss'}.get(oc.group(1), oc.group(1))
        if fac and oc and fac.group(1) == enemy and fac.group(1) != faction:
            res['enemy_outcome'] = oc.group(1)
    st = re.search(r'\n\tStartTimeUtc: (.+)', meta); en = re.search(r'\n\tEndTimeUtc: (.+)', meta)
    if st and en: res['span'] = [st.group(1), en.group(1)]
if res['result'] == 'loss' and res.get('enemy_outcome') == 'Lost':
    res['result'] = 'draw'
recs = []
for line in (support / 'Logs' / H.MATCH_LOG).read_text(errors='replace').splitlines() if (support / 'Logs' / H.MATCH_LOG).is_file() else []:
    try: recs.append(json.loads(line))
    except ValueError: pass
res['records'] = recs
for r in recs:
    pl = r.get('player', {})
    if pl.get('faction') == faction and res['result'] == 'unknown' and pl.get('outcome') in ('won', 'lost'):
        res['result'] = 'win' if pl['outcome'] == 'won' else 'loss'
        if pl['outcome'] == 'lost' and all(o.get('outcome') == 'lost' for o in r.get('opponents', [])):
            res['result'] = 'draw'
exc = sorted((support / 'Logs').glob('exception-*.log'))
if exc:
    res['exception'] = exc[0].read_text(errors='replace')[:4000]
res['tail'] = ''.join(tail[-40:])
(out / f'result-{faction}-{game:02d}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
if res.get('exception') or p.returncode not in (0, None):
    print('=== EXCEPTION ===\n' + res.get('exception', '(no exception log)')[:3500], flush=True)
    print('=== TAIL ===\n' + res['tail'][-2500:], flush=True)
print(json.dumps({k: v for k, v in res.items() if k not in ('meta', 'tail', 'exception')}), flush=True)
