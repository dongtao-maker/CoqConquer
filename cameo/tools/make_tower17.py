"""Tour a Dong Tao (dt_firecracker) with a chicken gunner + roof rocket riders for dt_barr. Writes only into new17/."""
import sys, os, math
sys.path.insert(0, '/home/claude/art')
from infantry_models import *
from vehicles import scale_parts, shift
import vehicles as V
from units import chicken_parts
import buildings as B
from buildings import (render_building, make_frames, tower_base, ROOF_SPOTS, roof_rider, dt_barr_all_riders,
                       coop_roof_z, turn180, P_, WOOD, WOODD)
import icons as IC
from PIL import Image
from PIL.PngImagePlugin import PngInfo

OUT = '/home/claude/art/new17'
os.makedirs(f'{OUT}/buildings', exist_ok=True); os.makedirs(f'{OUT}/icons', exist_ok=True)
DTB, DTW = C(205, 120, 60), C(150, 70, 30)
BAMB = C(190, 168, 90); BAMBD = C(150, 128, 60)
RED = C(220, 45, 40)

def turret_frame(fn, W, H, E, i, **kw):
    size = max(W, H + E) + 16
    cy = (size - (H + E))/2 + E + H/2
    im = V.render(fn(**kw), V.facing_vec(i, 32), size, cy=cy)
    x0 = (size - W)//2; y0 = int(round(cy - E - H/2))
    return im.crop((x0, y0, x0 + W, y0 + H + E))

def measure_E(fn, W, H, Emax=80, extra=()):
    im = render_building(fn(), W, H, Emax)
    top = Emax + H
    for m in [im] + list(extra):
        bb = m.getbbox()
        if bb: top = min(top, bb[1])
    E = max(4, Emax - top + 2)
    return E + (E % 2)

SEAT_Z = 17.0
def tower_turret(recoil=0.0):
    p = []
    # chicken gunner seated behind the launcher (faces +x, same as the tubes)
    ch = scale_parts(chicken_parts(body=DTB, wing=DTW, prone=0.3), 0.55)
    p += shift(ch, df=-3.6, dl=0, du=SEAT_Z - 0.3)
    # swivel seat plate
    p.append(Box((0, 0, SEAT_Z - 0.5), (4.5, 4.5, 0.8), WOOD))
    # launcher: 3 red bamboo tubes with gold tips, pulled back on recoil, in front of the chicken
    for dy in (-2.6, 0, 2.6):
        p.append(Limb((0.5 - recoil, dy, SEAT_Z + 1.5), (7.5 - recoil, dy, SEAT_Z + 5.5), 1.9, RED))
        p.append(Sphere((7.9 - recoil, dy, SEAT_Z + 5.7), 0.95, GOLD))
    p.append(Box((1.5 - recoil*0.3, 0, SEAT_Z + 0.4), (3.2, 4.2, 1.0), WOODD))
    return p

def base_fn(): return tower_base(C(200, 45, 40), C(80, 110, 85))

def dmg(im):
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = (int(r*0.72), int(g*0.68), int(b*0.66), a)
    return im

W = H = 24
t_probe = [turret_frame(tower_turret, W, H, 80, i) for i in (0, 8, 16, 24)]
E = measure_E(base_fn, W, H, extra=t_probe); E_meas = E; E = max(E, 18)
basef = render_building(base_fn(), W, H, E)
mk = make_frames(base_fn, W, H, E)
T = [turret_frame(tower_turret, W, H, E, i) for i in range(32)]
Tr = [turret_frame(tower_turret, W, H, E, i, recoil=1.5) for i in range(32)]
frames = [basef] + mk + T + Tr + [dmg(f) for f in T] + [dmg(f) for f in Tr]
assert len(frames) == 139
sheet = Image.new('RGBA', (W*len(frames), H + E), (0, 0, 0, 0))
for i, f in enumerate(frames): sheet.paste(f, (i*W, 0))
info = PngInfo(); info.add_text('FrameSize', f'{W},{H + E}'); info.add_text('FrameAmount', str(len(frames)))
sheet.save(f'{OUT}/buildings/dt_firecracker.png', pnginfo=info)
print("tower E =", E, "(measured", E_meas, ")", 'sheet', sheet.size)

pv_t = basef.copy(); pv_t.alpha_composite(T[20])
def make_icon(name, frame, bg):
    c = IC.C(bg); im = c.im
    bb = frame.getbbox(); f = frame.crop(bb)
    k = min(56*IC.S/f.width, 42*IC.S/f.height)
    f = f.resize((max(1, int(f.width*k)), max(1, int(f.height*k))), Image.NEAREST)
    im.alpha_composite(f, ((im.width - f.width)//2, im.height - f.height - 2*IC.S))
    c.save(name)
    Image.open(f'{IC.OUT}/{name}.png').save(f'{OUT}/icons/{name}.png')
make_icon('dt_firecracker', pv_t, IC.bg_dt)

# ---------------- roof rocket riders on dt_barr
def rider_rocket(spot):
    x, y = ROOF_SPOTS[spot]
    z = coop_roof_z(x) - 0.5
    parts = chicken_parts(body=DTB, wing=DTW)
    a = (-4.0, -3.4, 11.0); b = (6.0, -3.4, 13.0)
    parts.append(Limb(a, b, 2.0, BAMB))
    for t in (0.2, 0.55, 0.85):
        parts.append(Sphere((a[0] + (b[0]-a[0])*t, -3.4, a[2] + (b[2]-a[2])*t), 1.25, BAMBD, hl=False))
    parts.append(Sphere((b[0] + 0.6, -3.4, b[2] + 0.1), 1.2, FIRE))
    return shift(scale_parts(turn180(parts), 0.5), *P_(x, y, z))
from vehicles import FIRE
BW, BH = 48, 48
BE = measure_E(dt_barr_all_riders, BW, BH)
print('dt_barr E =', BE)
rf = [render_building(rider_rocket(k), BW, BH, BE) for k in ('grenadier1', 'grenadier2')]
rs = Image.new('RGBA', (BW*2, BH + BE), (0, 0, 0, 0))
for i, f in enumerate(rf): rs.paste(f, (i*BW, 0))
info = PngInfo(); info.add_text('FrameSize', f'{BW},{BH + BE}'); info.add_text('FrameAmount', '2')
rs.save(f'{OUT}/buildings/dt_barr_roofrocket.png', pnginfo=info)
print('roofrocket', rs.size)

# ---------------- preview
barr = Image.open('/home/claude/art/buildings/dt_barr.png').convert('RGBA').crop((0, 0, 48, 76))
roof = [barr.copy() for _ in range(2)]
for r, f in zip(roof, rf): r.alpha_composite(f)
def cells(path, n=8, w=32, h=32):
    im = Image.open(path).convert('RGBA'); cols = im.width // w
    return [im.crop(((k % cols)*w, (k//cols)*h, (k % cols)*w + w, (k//cols)*h + h)) for k in range(n)]
rr = cells(f'{OUT}/units/dt_rocketrooster.png'); gr = cells('/home/claude/cameo-port/CoqConquer/files/sprites/dt_grenadier.png')
S = 3
canvas = Image.new('RGBA', (860, 560), (110, 150, 80, 255))
x = 5
for i in (0, 8, 16, 24):
    f = basef.copy(); f.alpha_composite(T[i]); canvas.alpha_composite(f.resize((f.width*S, f.height*S), Image.NEAREST), (x, 5)); x += f.width*S + 5
x += 10
for r in roof:
    canvas.alpha_composite(r.resize((r.width*S, r.height*S), Image.NEAREST), (x, 5)); x += r.width*S + 5
for row, lst in enumerate((rr, gr)):
    for i, f in enumerate(lst):
        canvas.alpha_composite(f.resize((f.width*S, f.height*S), Image.NEAREST), (5 + i*104, 250 + row*100))
canvas.save('/tmp/tower17_preview.png')
big = Image.new('RGBA', (24*8*4 + 10, 42*8), (110, 150, 80, 255))
for j, i in enumerate((0, 8, 16, 24)):
    f = basef.copy(); f.alpha_composite(T[i]); big.alpha_composite(f.resize((f.width*8, f.height*8), Image.NEAREST), (j*24*8 + 5, 0))
big.save('/tmp/tower17_big.png')
