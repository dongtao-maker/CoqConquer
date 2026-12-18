"""Coq et Conquer 1.7 (Cameo): sprites, icons and sequences of the new units.

  dt_rocketrooster  Coq-fusée            AT infantry, bamboo firework tube on the shoulder
  dt_rocketcart     Pousse-pousse à fusées  tank destroyer: rickshaw with a firework rocket rack
  rd_beaver         Castor bûcheron       AT infantry, throws sharpened logs (also at aircraft)
  rd_nutflak        Lance-noisettes AA    anti-air cart, twin hazelnut guns on a turret
  rd_pinetower      Sapin vigie           anti-air defence: a fir with a crossbow nest on top
"""
import sys, math, os
sys.path.insert(0, '/home/claude/art')
from infantry_models import *
from vehicles import (WOOD, WOODL, TIRE, RED, FIRE, HAZEL, HAZELL, wood_wheel, wheels, flag, shift, scale_parts,
                      cylinder_up)
import vehicles as V
from units import build_sheet, seq_block, marmot_parts, chicken_parts, MARMD
from PIL import Image
import icons as IC
import buildings as B
from buildings import render_building, make_frames
from PIL.PngImagePlugin import PngInfo

OUT = '/home/claude/art/new17'
for d in ('units', 'buildings', 'icons'):
    os.makedirs(f'{OUT}/{d}', exist_ok=True)
SEQ = []
PREV = []

# ---------------------------------------------------------------- infantry
ROOST = C(205, 120, 60); ROOSTW = C(150, 70, 30); BAMB = C(190, 168, 90); BAMBD = C(150, 128, 60)

def rocketrooster_model(legphase=0.0, attack=0.0, prone=0.0, idle=None):
    peck, look = kw_idle(idle)
    P = chicken_parts(legphase=legphase, prone=prone, peck=peck*0.6, look=look, body=ROOST, wing=ROOSTW)
    up = 1 - prone*0.8
    # bamboo firework tube on the right shoulder, pointing forward
    a = (-4.0, -3.4, 11.0*up); b = (6.0, -3.4, 13.0*up)
    P.append(Limb(a, b, 2.0, BAMB))
    for t in (0.2, 0.55, 0.85):
        P.append(Sphere((a[0] + (b[0]-a[0])*t, -3.4, a[2] + (b[2]-a[2])*t), 1.25, BAMBD, hl=False))
    if attack:
        P.append(Sphere((b[0] + 2 + attack*4, -3.4, b[2] + 0.6), 1.3, FIRE))             # rocket leaving
        P.append(Sphere((a[0] - 1.5 - attack*2, -3.4, a[2] - 0.4), 1.6 + attack, C(240, 230, 200), outline=False))  # backblast
    else:
        P.append(Sphere((b[0] + 0.6, -3.4, b[2] + 0.1), 1.2, FIRE))                       # rocket tip
    return P

BEAV = C(110, 70, 40); BEAVL = C(170, 125, 80); BEAVT = C(60, 45, 35); LOG = C(196, 150, 92); LOGE = C(240, 214, 160)

def beaver_model(legphase=0.0, attack=0.0, prone=0.0, idle=None):
    peck, look = kw_idle(idle)
    P = marmot_parts(legphase=legphase, prone=prone + peck*0.25, look=look, fur=BEAV, belly=BEAVL)
    up = 1 - prone*0.55
    # flat paddle tail
    P += [Sphere((-6.2 - 1.6*k, 0, 1.2*up), 2.5, BEAVT) for k in range(3)]
    # big orange teeth
    P.append(Box((5.1, 0, 10.6*up), (0.4, 0.8, 0.9), C(245, 170, 60)))
    # sharpened log held across, over the head (thrown forward when attacking)
    t = attack
    f0 = 0.8 + 7*t; u0 = (19.0 + 2*math.sin(t*math.pi))*up
    P.append(Limb((f0, -5.2, u0), (f0, 4.6, u0), 2.3, LOG))
    P.append(Sphere((f0, -5.4, u0), 1.6, LOGE, hl=False))                                     # cut end
    P.append(Sphere((f0, 5.6, u0), 1.0, LOGE))                                                # pointed end
    if not t:
        for sd in (1, -1): P.append(Limb((1.8, 2.8*sd, 10.5*up), (0.9, 2.6*sd, 16.0*up), 1.3, MARMD))
    return P

for name, model, size, dc, rx in (('dt_rocketrooster', rocketrooster_model, 32, (220, 120, 90), 6),
                                  ('rd_beaver', beaver_model, 32, (150, 100, 60), 6)):
    fr = build_sheet(model, f'{OUT}/units/{name}.png', size=size, death_col=dc, rx=rx)
    SEQ.append(seq_block(name))
    PREV.append(('inf', name, fr[4]))

# ---------------------------------------------------------------- vehicles
S = 48; CY = 31
def R(model, i, size=S, cy=CY, rx=12, **kw):
    return V.compose(V.render(model(**kw), V.facing_vec(i, 32), size, cy=cy), size, cy=cy, rx=rx)
def Rraw(model, i, size=S, cy=CY, **kw):
    return V.render(model(**kw), V.facing_vec(i, 32), size, cy=cy)

def dt_rocketcart(**k):
    """Rickshaw with two big wheels, a chicken at the bars and a rack of firework rockets."""
    P = []
    for l in (5.6, -5.6): P += wood_wheel(-2.5, l, 4.2)
    P += [Box((-2, 0, 6.2), (5.5, 4.6, 1.0), RED), Box((-6.2, 0, 9.5), (1.0, 4.4, 3.4), RED)]   # seat + back
    for s in (1, -1): P.append(Limb((2.5, 3.6*s, 6.0), (10.5, 3.0*s, 4.6), 0.8, WOODD))           # pulling bars
    P += shift(scale_parts(chicken_parts(body=CREAM, wing=RUST), 0.42), df=9.0, du=0.0)          # chicken puller
    # rocket rack on the seat
    P.append(Box((-2.5, 0, 8.4), (3.6, 3.8, 0.8), WOODD))
    for l in (-2.6, -0.9, 0.9, 2.6):
        for u in (10.0, 12.2):
            P.append(Limb((-6, l, u), (3.5, l, u + 1.6), 1.0, FIRE))
            P.append(Sphere((3.9, l, u + 1.7), 0.7, GOLD, hl=False))
    P += [Box((-2, 4.65, 6.2), (4, 0.05, 0.6), team()), Box((-2, -4.65, 6.2), (4, 0.05, 0.6), team())]
    P += flag(-7.0, -4.0, 9.0, 5)
    return P

def rd_nutflak_body(phase=0.0, **k):
    P = []
    for f in (-5.0, 5.0):
        for l in (5.4, -5.4): P += wood_wheel(f, l, 3.2, rot=phase)
    P += [Box((0, 0, 5.0), (8.6, 4.8, 1.3), WOOD), Box((0, 5.0, 6.2), (8, 0.3, 0.9), WOODD), Box((0, -5.0, 6.2), (8, 0.3, 0.9), WOODD)]
    P += [Box((0, 5.15, 5.0), (6, 0.05, 0.7), team()), Box((0, -5.15, 5.0), (6, 0.05, 0.7), team())]
    P += [Limb((8.6, 0, 4.6), (12, 0, 3.6), 0.9, WOODD)]
    P += cylinder_up(0, 0, 6.0, 8.6, 3.0, WOODD, n=10, col2=WOOD)                                  # turret ring
    P += flag(-7.5, 4.2, 6.2, 5)
    return P

def rd_nutflak_turret(recoil=0.0, **k):
    P = [Box((0, 0, 10.0), (3.2, 3.2, 1.4), WOODL)]
    for s in (1, -1):
        a = (0.5 - recoil, 1.7*s, 11.0); b = (7.5 - recoil, 1.7*s, 18.0)
        P.append(Limb(a, b, 1.3, C(95, 80, 60)))
        P.append(Sphere(b, 1.1, C(60, 50, 40), hl=False))
    # hazelnut hopper + squirrel gunner
    P.append(Sphere((-2.4, 0, 13.0), 2.4, HAZEL)); P.append(Sphere((-2.4, 0, 15.0), 1.6, HAZELL))
    P += shift(scale_parts(squirrel_parts(), 0.35), df=-1.0, dl=-3.2, du=10.4)
    return P

keep = lambda name, frames, size=S: V.save_sheet(frames, f'{OUT}/units/{name}.png', size)
IDLE = "\tidle:\n\t\tFacings: 32\n"
MUZZLE_GUN = "\tmuzzle:\n\t\tFilename: gunfire2.shp\n\t\tLength: 5\n"
def vseq(name, body):
    SEQ.append(f"{name}:\n\tDefaults:\n\t\tFilename: coqconquer|units/{name}.png\n" + body +
               f"\ticon:\n\t\tFilename: coqconquer|icons/{name}.png\n")

fr = [R(dt_rocketcart, i) for i in range(32)]
keep('dt_rocketcart', fr); vseq('dt_rocketcart', IDLE + MUZZLE_GUN)
PREV.append(('veh', 'dt_rocketcart', fr[20]))

body = [R(rd_nutflak_body, i) for i in range(32)]
tur = [Rraw(rd_nutflak_turret, i) for i in range(32)]
keep('rd_nutflak', body + tur)
vseq('rd_nutflak', IDLE + "\tturret:\n\t\tStart: 32\n\t\tFacings: 32\n" + MUZZLE_GUN)
f = body[20].copy(); f.alpha_composite(tur[20]); PREV.append(('veh', 'rd_nutflak', f))

# ---------------------------------------------------------------- defence: Sapin vigie (AA)
FIR = C(40, 105, 55); FIRD = C(28, 78, 40); BARKC = C(120, 80, 45)
def pinetower_base():
    P = B.pad(12, 11, B.SOIL, seed=31)
    P.append(B.sph(0, 0, 3, 4.0, BARKC))
    for k, (z, r) in enumerate(((8, 9.5), (14, 8.0), (20, 6.4), (26, 4.8))):
        P += [B.Sphere(B.P_(r*0.55*math.cos(a), r*0.55*math.sin(a), z), r*0.62, FIR if (j + k) % 2 else FIRD)
              for j, a in enumerate([m*2*math.pi/6 for m in range(6)])]
    P.append(B.sph(0, 0, 30, 3.0, BARKC))                                                       # nest platform
    return P

def pinetower_turret(recoil=0.0):
    p = [Box((0, 0, 31.5), (3.6, 3.6, 0.9), WOODD)]
    # big crossbow pointing up at the sky
    p.append(Limb((-3 - recoil, 0, 32.5), (5 - recoil, 0, 37.5), 1.2, WOOD))
    p.append(Limb((2 - recoil, -4.2, 34.0), (2 - recoil, 4.2, 34.0), 1.0, WOODD))
    p.append(Sphere((5.5 - recoil, 0, 37.8), 0.9, C(230, 230, 220), hl=False))
    p += shift(scale_parts(squirrel_parts(), 0.33), df=-2.6, dl=2.2, du=31.2)
    return p

W = H = 24
E = 80
class MB:
    @staticmethod
    def turret_frame(fn, W, H, E, i, **kw):
        size = max(W, H + E) + 16
        cy = (size - (H + E))/2 + E + H/2
        im = V.render(fn(**kw), V.facing_vec(i, 32), size, cy=cy)
        x0 = (size - W)//2; y0 = int(round(cy - E - H/2))
        return im.crop((x0, y0, x0 + W, y0 + H + E))

    @staticmethod
    def measure_E(fn, W, H, Emax=80, extra=()):
        im = render_building(fn(), W, H, Emax)
        top = Emax + H
        for m in [im] + list(extra):
            bb = m.getbbox()
            if bb: top = min(top, bb[1])
        E = max(4, Emax - top + 2)
        return E + (E % 2)
t_probe = [MB.turret_frame(pinetower_turret, W, H, 80, i) for i in (0, 8, 16, 24)]
E = MB.measure_E(pinetower_base, W, H, Emax=100, extra=t_probe)
basef = render_building(pinetower_base(), W, H, E)
mk = make_frames(pinetower_base, W, H, E)
T = [MB.turret_frame(pinetower_turret, W, H, E, i) for i in range(32)]
Tr = [MB.turret_frame(pinetower_turret, W, H, E, i, recoil=1.2) for i in range(32)]
def dmg(im):
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = (int(r*0.72), int(g*0.68), int(b*0.66), a)
    return im
frames = [basef] + mk + T + Tr + [dmg(f) for f in T] + [dmg(f) for f in Tr]
sheet = Image.new('RGBA', (W*len(frames), H + E), (0, 0, 0, 0))
for i, fr_ in enumerate(frames): sheet.paste(fr_, (i*W, 0))
info = PngInfo(); info.add_text('FrameSize', f'{W},{H + E}'); info.add_text('FrameAmount', str(len(frames)))
sheet.save(f'{OUT}/buildings/rd_pinetower.png', pnginfo=info)
s0 = 1 + len(mk)
SEQ.append(f"rd_pinetower:\n\tDefaults:\n\t\tFilename: coqconquer|buildings/rd_pinetower.png\n\t\tOffset: 0,{-E//2}\n"
           f"\tidle:\n\tdead:\n\t\tStart: 0\n\t\tTick: 800\n\tmake:\n\t\tStart: 1\n\t\tLength: {len(mk)}\n"
           f"\tturret:\n\t\tStart: {s0}\n\t\tFacings: 32\n\trecoil:\n\t\tStart: {s0+32}\n\t\tFacings: 32\n"
           f"\tdamaged-turret:\n\t\tStart: {s0+64}\n\t\tFacings: 32\n\tdamaged-recoil:\n\t\tStart: {s0+96}\n\t\tFacings: 32\n"
           "\tmuzzle:\n\t\tFilename: gunfire2.shp\n\t\tLength: 5\n"
           "\tbib:\n\t\tFilename: mbAGUN.tem\n\t\tTilesetFilenames:\n\t\t\tSNOW: mbAGUN.sno\n\t\t\tDESERT: mbAGUN.des\n\t\tOffset: 0,0\n"
           "\ticon:\n\t\tFilename: coqconquer|icons/rd_pinetower.png\n\t\tOffset: 0,0\n")
f = basef.copy(); f.alpha_composite(T[20]); PREV.append(('bld', 'rd_pinetower', f))

# ---------------------------------------------------------------- icons (rendered from a big frame)
def big(model, size, cy, **kw):
    return V.render(model(**kw), V.facing_vec(20, 32), size, cy=cy)

# ---------------------------------------------------------------- plucked Dong Tao glider (thrown by the chicken cannon)
from units import COMB, BEAK, LEG, LEGD
SKIN = C(242, 186, 168); SKIND = C(214, 150, 136)
def dt_glidechicken_model(**k):
    P = []
    for s in (1, -1):
        P.append(Limb((-3.0, 1.8*s, 5.6), (-8.5, 2.2*s, 5.0), 2.0, LEG))       # big Dong Tao legs trailing behind
        P.append(Limb((-8.5, 2.2*s, 5.0), (-10.0, 2.4*s, 4.8), 0.9, LEGD))
        P.append(Box((-0.8, 7.4*s, 7.0), (3.6, 5.2, 0.55), SKIND))           # wings spread wide
        P.append(Box((-1.8, 11.6*s, 7.0), (2.4, 1.6, 0.45), SKIND))
    P += [Sphere((-1.2, 0, 6.2), 4.6, SKIN), Sphere((1.6, 0, 6.5), 4.0, SKIN)]
    P.append(Sphere((3.4, 0, 7.6), 2.3, team()))                              # team scarf
    P.append(Sphere((6.2, 0, 8.0), 2.6, SKIN))
    P.append(Sphere((6.0, 0, 10.4), 1.4, COMB))
    P.append(Sphere((8.8, 0, 7.8), 1.05, BEAK, hl=False))
    P.append(Sphere((7.6, 0, 6.4), 0.9, COMB, hl=False))
    return P

fr = [Rraw(dt_glidechicken_model, i, size=48, cy=28) for i in range(32)]
keep('dt_glidechicken', fr); vseq('dt_glidechicken', "\tidle:\n\t\tFacings: 32\n\t\tScale: 1.5\n")
PREV.append(('veh', 'dt_glidechicken', fr[20]))

def make_icon(name, frame, bg):
    c = IC.C(bg); im = c.im
    bb = frame.getbbox(); f = frame.crop(bb)
    k = min(56*IC.S/f.width, 42*IC.S/f.height)
    f = f.resize((max(1, int(f.width*k)), max(1, int(f.height*k))), Image.NEAREST)
    im.alpha_composite(f, ((im.width - f.width)//2, im.height - f.height - 2*IC.S))
    c.save(name)
    Image.open(f'{IC.OUT}/{name}.png').save(f'{OUT}/icons/{name}.png')

make_icon('dt_rocketrooster', V.render(rocketrooster_model(), V.facing_vec(22, 32), 64, cy=46), IC.bg_dt)
make_icon('rd_beaver', V.render(beaver_model(), V.facing_vec(26, 32), 64, cy=46), IC.bg_rd)
make_icon('dt_rocketcart', big(dt_rocketcart, 96, 62), IC.bg_dt)
nb = big(rd_nutflak_body, 96, 62); nb.alpha_composite(big(rd_nutflak_turret, 96, 62)); make_icon('rd_nutflak', nb, IC.bg_rd)
make_icon('rd_pinetower', f, IC.bg_rd)
make_icon('dt_glidechicken', V.render(dt_glidechicken_model(), V.facing_vec(20, 32), 96, cy=56), IC.bg_dt)

open(f'{OUT}/sequences.yaml', 'w').write('# Coq et Conquer 1.7: new units (Cameo)\n\n' + '\n'.join(SEQ))

# ---------------------------------------------------------------- preview
cell = 96
pv = Image.new('RGBA', (cell*len(PREV), cell), (110, 150, 80, 255))
for i, (_, n, fr_) in enumerate(PREV):
    g = fr_.resize((fr_.width*2, fr_.height*2), Image.NEAREST)
    if g.height > cell: g = g.resize((g.width*cell//g.height, cell), Image.NEAREST)
    pv.alpha_composite(g, (i*cell + (cell - g.width)//2, cell - g.height))
pv.resize((pv.width*2, pv.height*2), Image.NEAREST).save('/home/claude/art/apercu_new17.png')
ic = Image.new('RGBA', (64*5 + 40, 48), (34, 34, 38, 255))
for i, n in enumerate(('dt_rocketrooster', 'dt_rocketcart', 'rd_beaver', 'rd_nutflak', 'rd_pinetower')):
    ic.alpha_composite(Image.open(f'{OUT}/icons/{n}.png').convert('RGBA'), (i*72, 0))
ic.resize((ic.width*3, ic.height*3), Image.NEAREST).save('/home/claude/art/apercu_new17_icons.png')
print('new units baked:', [p[1] for p in PREV])
