"""Poulicoptère sheet: body (32 facings) + rider-dependent rotor overlays."""
import sys, math
sys.path.insert(0, '/home/claude/art')
from vehicles import *
from sprite3d import render, facing_vec, save_sheet
from PIL import Image

HS, HCY = 64, 40
old = Image.open('/home/claude/coqconquer/mods/coqconquer/units/dt_chickcopter.png')
body = [old.crop(((i % 16)*HS, (i//16)*HS, (i % 16)*HS + HS, (i//16)*HS + HS)) for i in range(32)]

def rotor(**kw):
    return render(chickcopter_rotor(**kw), facing_vec(0, 32), HS, cy=HCY)

N = 16                                   # one full turn: riders of different kinds loop seamlessly
frames = list(body)
seqs = "\tidle:\n\t\tFacings: 32\n"
for g in range(5):                       # flying: always 4 riders, g grenadiers then Dong Tao
    slots = ['g']*g + ['c']*(4 - g)
    start = len(frames)
    for t in range(N):
        frames.append(rotor(theta=t*2*math.pi/N, flap=math.sin(t*2*math.pi/4), slots=slots))
    seqs += f"\tfly-g{g}:\n\t\tStart: {start}\n\t\tLength: {N}\n\t\tTick: 40\n\t\tZOffset: 1\n"
for g in range(5):                       # parked: any number of riders (0..4)
    for c in range(5 - g):
        slots = ['g']*g + ['c']*c + [None]*(4 - g - c)
        start = len(frames)
        frames.append(rotor(theta=0.35, flap=0, hang=True, slots=slots))
        seqs += f"\tpark-g{g}-c{c}:\n\t\tStart: {start}\n\t\tZOffset: 1\n"
seqs += "\topen:\n\t\tStart: 0\n\t\tLength: 1\n\tunload:\n\t\tStart: 0\n"
save_sheet(frames, '/home/claude/art/units/dt_chickcopter.png', HS)
open('/home/claude/art/dt_chickcopter_seq.txt', 'w').write(seqs)
print(len(frames), 'frames')
# preview
pv = Image.new('RGBA', (HS*6, HS*2), (70, 100, 60, 255))
for k, (fi, ri) in enumerate(((0, 32), (4, 32 + 16*2 + 3), (8, 32 + 16*4 + 7), (12, 32 + 16*1 + 5))):
    f = frames[fi].copy(); f.alpha_composite(frames[ri]); pv.alpha_composite(f, (k*HS, 0))
for k, idx in enumerate((32 + 80 + 0, 32 + 80 + 4, 32 + 80 + 7, 32 + 80 + 12, 32 + 80 + 14)):
    f = frames[0].copy(); f.alpha_composite(frames[idx]); pv.alpha_composite(f, (k*HS, HS))
pv.resize((HS*12, HS*4), Image.NEAREST).save('/tmp/copter_prev.png')
