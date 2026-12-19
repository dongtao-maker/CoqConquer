"""Coq et Conquer: Mk II ("improved") rodent units. New sprite sheets + icons.

  rd_guard2          Garde d'élite             acorn-cap helmet, leather armour, bigger sling
  rd_beaver2         Castor charpentier        hard hat, tool belt, bigger sharpened log on the shoulder
  rd_stump2          Souche cuirassée          iron bands + rivets, bigger barrel
  rd_woodtank2       Char en chêne massif      dark oak, iron plates, twin barrels
  rd_flyingsquirrel2 Écureuil volant d'élite   goggles, scarf, small armour, extra acorn launchers
  rd_nutflak2        Lance-noisettes double    two turrets / four barrels, reinforced cart

Each sheet has exactly the dimensions / grid / frame order / metadata of the base unit's shipped sheet.
Run:  cd /home/claude/art && python3 make_mk2_rd.py
Outputs: /home/claude/art/mk2/units/<id>.png, /home/claude/art/mk2/icons/<id>.png
(Model libraries are imported; the make_*.py scripts are NOT, their code is copied/adapted below.)
"""
import sys, math, os, random
sys.path.insert(0, '/home/claude/art')
from infantry_models import *          # C, Sphere, Limb, Box, team, marmot_parts, ... (units + sprite3d)
from units import build_sheet, marmot_parts, MARMD, WOODD, STONE, compose, render, facing_vec
from vehicles import (WOOD, WOODL, TIRE, HAZEL, HAZELL, MEMB, wood_wheel, flag, shift, scale_parts,
                      cylinder_up, STUMPT, STEEL, STEELD, GOLD)
import vehicles as V
import icons as IC
from sprite3d import save_sheet
from PIL import Image, ImageDraw
from PIL.PngImagePlugin import PngInfo

OUT = '/home/claude/art/mk2'
BASE_SPR = '/home/claude/cameo-port/CoqConquer/files/sprites'
BASE_ICO = '/home/claude/cameo-port/CoqConquer/files/icons'
for d in ('units', 'icons'):
    os.makedirs(f'{OUT}/{d}', exist_ok=True)

# ------------------------------------------------------------------ palette
LEATH = C(96, 62, 36); LEATHD = C(62, 40, 24); LEATHL = C(150, 100, 58)
CAPC = C(196, 140, 72); CAPD = C(120, 76, 38)
IRON = C(88, 90, 102); IRONL = C(126, 130, 142); IRONH = C(150, 154, 164)
HARD = C(236, 192, 48); HARDD = C(196, 154, 30)
LOG = C(196, 150, 92); LOGE = C(240, 214, 160); LOGD = C(140, 100, 58)
BEAV = C(110, 70, 40); BEAVL = C(170, 125, 80); BEAVT = C(60, 45, 35)
OAK = C(118, 78, 44); OAKL = C(146, 100, 58); OAKD = C(82, 54, 31)
GLASS = C(150, 210, 235)


def ring(f, l, u, r, col, w=1.2, n=16, rot=0.0):
    """Horizontal ring of limbs around a vertical axis at (f, l)."""
    out = []
    for k in range(n):
        a0 = rot + k*2*math.pi/n; a1 = rot + (k+1)*2*math.pi/n
        out.append(Limb((f + r*math.cos(a0), l + r*math.sin(a0), u), (f + r*math.cos(a1), l + r*math.sin(a1), u), w, col))
    return out


def rivets(f, l, u, r, n, col=IRONH, rr=0.55, rot=0.0):
    return [Sphere((f + r*math.cos(rot + k*2*math.pi/n), l + r*math.sin(rot + k*2*math.pi/n), u), rr, col, hl=False)
            for k in range(n)]


# ================================================================== 1. Garde d'élite
def guard2_model(legphase=0.0, attack=0.0, prone=0.0, idle=None):
    look = 0; prone2 = prone
    if idle:
        if idle[0] == 'a': prone2 = 0.25*idle[1]
        else: look = idle[1]
    throw = attack

    def hat(up):
        lk = look*1.5
        P = [Sphere((1.2, lk, 14.9*up), 3.9, CAPC)]                                   # acorn cap
        P += ring(1.2, lk, 13.6*up, 3.7, CAPD, 1.3, 12)                               # rim
        for k in range(9):                                                            # cap scales
            a = k*2*math.pi/9
            P.append(Sphere((1.2 + 3.1*math.cos(a), lk + 3.1*math.sin(a), 15.6*up), 0.85, CAPD, hl=False))
        for k in range(5):
            a = k*2*math.pi/5 + 0.3
            P.append(Sphere((1.2 + 1.7*math.cos(a), lk + 1.7*math.sin(a), 18.0*up), 0.8, CAPD, hl=False))
        P.append(Limb((1.2, lk, 18.2*up), (1.2, lk, 19.9*up), 1.0, CAPD))             # stem
        # leather armour: breastplate, belt, pauldrons
        P.append(Sphere((2.3, 0, 6.2*up), 3.9, LEATH))
        for yy in (-1.7, 1.7): P.append(Limb((4.6, yy, 4.2*up), (4.6, yy, 8.4*up), 0.5, LEATHD, outline=False))   # stitching
        P += ring(-0.4, 0, 3.4*up, 5.3, LEATHD, 1.5, 14)
        P.append(Sphere((5.1, 0, 3.4*up), 1.0, GOLD, hl=False))                         # buckle
        for s in (1, -1):
            P.append(Sphere((0.9, 4.5*s, 9.5*up), 2.1, LEATH))
            P.append(Sphere((1.5, 4.9*s, 10.4*up), 0.6, IRONH, hl=False))              # rivet
        # sling (big): hangs from the hand, swings when throwing
        if throw:
            b = (2.0 - 2.5*math.cos(throw*math.pi), 3.6, (9.0 + 5*math.sin(throw*math.pi))*up)
            p2 = (b[0] + 1.2 + throw*2.6, b[1] + 0.8, b[2] + 1.6)
            P.append(Limb(b, p2, 0.8, LEATHD))
            P.append(Sphere(p2, 1.8, LEATHL)); P.append(Sphere((p2[0] + 0.5, p2[1], p2[2] + 0.5), 1.3, STONE))
        else:
            P.append(Limb((3.0, 3.6, 7.8*up), (3.8, 5.6, 3.6*up), 0.8, LEATHD))
            P.append(Sphere((3.9, 5.8, 2.7*up), 1.8, LEATHL)); P.append(Sphere((4.3, 6.0, 3.6*up), 1.3, STONE))
        return P
    return marmot_parts(legphase=legphase, throw=throw, prone=prone2, look=look, hat=hat)


# ================================================================== 2. Castor charpentier
def beaver2_model(legphase=0.0, attack=0.0, prone=0.0, idle=None):
    peck, look = (0, 0)
    if idle: peck, look = (idle[1], 0) if idle[0] == 'a' else (0, idle[1])

    def hat(up):
        lk = look*1.5
        P = [Sphere((1.3, lk, 15.0*up), 3.9, HARD)]                                    # hard hat dome
        P += ring(1.3, lk, 13.7*up, 3.9, HARDD, 1.3, 12)                               # brim
        P.append(Box((4.6, lk, 13.7*up), (1.6, 2.8, 0.3), HARDD))                      # front visor
        P.append(Limb((-1.2, lk, 18.4*up), (3.4, lk, 18.0*up), 1.2, HARDD))            # ridge
        P.append(Sphere((4.5, lk, 15.9*up), 0.9, C(255, 250, 200), hl=False))          # small lamp
        # tool belt
        P += ring(-0.4, 0, 3.7*up, 5.3, LEATHD, 1.5, 14)
        P.append(Sphere((5.1, 0, 3.7*up), 1.0, GOLD, hl=False))
        for s in (1, -1):
            P.append(Sphere((2.4, 5.0*s, 3.9*up), 1.6, LEATH))                         # pouches
            P.append(Sphere((2.4, 5.4*s, 4.6*up), 0.7, LEATHL, hl=False))
        P.append(Limb((-1.6, -5.4, 5.0*up), (-1.6, -5.9, 0.8*up), 0.8, WOODD))         # hammer
        P.append(Box((-1.6, -5.9, 5.6*up), (0.9, 1.5, 0.8), STEEL))
        P.append(Limb((-3.5, 5.4, 4.4*up), (-3.5, 6.0, 0.6*up), 0.7, LEATHD))          # saw / chisel
        P.append(Box((-3.5, 6.0, 1.6*up), (0.3, 0.9, 1.2), STEEL))
        return P

    P = marmot_parts(legphase=legphase, prone=prone + peck*0.25, look=look, fur=BEAV, belly=BEAVL, hat=hat)
    up = 1 - (prone + peck*0.25)*0.55
    P += [Sphere((-6.2 - 1.6*k, 0, 1.2*up), 2.5, BEAVT) for k in range(3)]             # paddle tail
    P.append(Box((5.1, 0, 10.6*up), (0.4, 0.8, 0.9), C(245, 170, 60)))                 # teeth
    # big sharpened log on the shoulder (thrown forward when attacking)
    t = attack
    d = (9.0, 0.0, 3.6); L = math.sqrt(d[0]**2 + d[2]**2); ux, uz = d[0]/L, d[2]/L
    a = (-4.0 + 2.5*t, -4.7, (9.6 + 1.5*math.sin(t*math.pi))*up)
    b = (a[0] + d[0], a[1], a[2] + d[2]*up)
    tip1 = (b[0] + ux*2.2, b[1], b[2] + uz*2.2*up); tip2 = (b[0] + ux*4.2, b[1], b[2] + uz*4.2*up)
    P.append(Limb(a, b, 3.6, LOG))
    P.append(Limb(b, tip1, 2.5, LOG))
    P.append(Limb(tip1, tip2, 1.2, LOGE))                                              # sharpened point
    P.append(Sphere(a, 1.9, LOGE, hl=False))                                           # cut end
    for tt in (0.25, 0.5, 0.75):                                                       # bark rings
        P.append(Sphere((a[0] + (b[0]-a[0])*tt, a[1], a[2] + (b[2]-a[2])*tt), 1.9, LOGD, hl=False))
    if not t:
        for sd in (1, -1): P.append(Limb((1.8, 2.8*sd, 10.5*up), (1.0 if sd == -1 else 0.9, -4.4 if sd == -1 else 2.6, 12.5*up), 1.3, MARMD))
    return P


# ================================================================== 3. Souche cuirassée
def rd_stump2_body(**k):
    P = []
    for l in (4.6, -4.6):
        P.append(Box((0, l, 2.2), (7.5, 1.4, 2.0), C(60, 60, 64)))
        for f in (-6, -3, 0, 3, 6): P.append(Sphere((f, l*1.04, 2.0), 1.3, TIRE, hl=False))
    P += cylinder_up(0, 0, 4.2, 9.0, 4.6, C(122, 84, 46), 12, C(100, 68, 36))
    P += [Sphere((0, 0, 7), 4.4, C(122, 84, 46)), Sphere((0, 0, 9.4), 3.8, STUMPT, hl=False)]
    for u, r, rr in ((5.0, 6.6, 0.5), (8.2, 6.0, 0.5)):                                # iron bands + rivets
        P += ring(0, 0, u, r, IRONL, 1.1, 18)
        P += rivets(0, 0, u + 0.3, r + 0.2, 7, IRONH, rr)
    P += [Box((0, 4.35, 6.2), (4.2, 0.05, 0.7), team()), Box((0, -4.35, 6.2), (4.2, 0.05, 0.7), team())]
    return P


def rd_stump2_turret(**k):
    return [Box((1, 0, 10.6), (3.0, 2.8, 1.4), IRON), Sphere((-0.6, 0, 11.4), 2.0, IRONL),
            Limb((2.5, 0, 11.0), (12.0, 0, 11.0), 2.2, STEEL),                          # big barrel
            Limb((11.2, 0, 11.0), (12.6, 0, 11.0), 3.0, STEELD),                        # muzzle brake
            Sphere((12.6, 0, 11.0), 1.3, C(30, 28, 30), hl=False)]


# ================================================================== 4. Char en chêne massif
def rd_woodtank2_body(phase=0.0, **k):
    P = []
    for f in (-6.5, 6.5):
        for l in (6.2, -6.2): P += wood_wheel(f, l, 3.8, rot=phase, col=IRON)           # iron-shod wheels
    P += [Box((0, 0, 5.0), (10.5, 5.6, 1.4), OAK), Box((0, 5.8, 6.4), (10, 0.3, 1.0), OAKD), Box((0, -5.8, 6.4), (10, 0.3, 1.0), OAKD)]
    P += [Limb((10, 0, 4.6), (14, 0, 3.4), 1.0, OAKD)]
    P += [Box((0, 5.95, 5.0), (7, 0.05, 0.8), team()), Box((0, -5.95, 5.0), (7, 0.05, 0.8), team())]
    for s in (1, -1):                                                                  # iron side plates + rivets
        P.append(Box((0, 6.15*s, 7.5), (9.2, 0.15, 1.0), IRON))
        for f in (-8, -4, 0, 4, 8): P.append(Sphere((f, 6.4*s, 7.5), 0.5, IRONH, hl=False))
    P.append(Box((10.6, 0, 6.2), (0.4, 4.6, 1.6), IRON))                                # front glacis plate
    for (u, r, c) in ((8.5, 5.0, OAKD), (12.0, 4.7, OAK), (15.5, 4.4, OAKL), (19.0, 4.2, OAK), (22.5, 3.9, OAKL)):
        P.append(Sphere((0.5, 0, u), r, c))
    for u, r in ((10.3, 5.3), (17.3, 4.8)):                                            # iron bands on the bust
        P += ring(0.5, 0, u, r, IRON, 1.4, 16)
        P += rivets(0.5, 0, u + 0.3, r + 0.2, 8, IRONH, 0.5)
    P.append(Box((4.6, 0, 13.6), (0.5, 3.0, 2.2), IRON))                                # chest plate
    for yy in (-2.0, 2.0):
        for uu in (12.4, 14.8): P.append(Sphere((5.2, yy, uu), 0.5, IRONH, hl=False))
    for s in (1, -1): P.append(Limb((1.2, 3.9*s, 19.5), (4.6, 2.2*s, 15.5), 1.5, OAKD))
    P.append(Sphere((4.8, 0, 15.5), 1.9, HAZELL))
    for kk, (f, u, r) in enumerate(((-6.0, 7.5, 3.4), (-8.6, 11.5, 3.9), (-9.8, 16.0, 4.2), (-9.4, 20.5, 4.1),
                                    (-7.6, 24.6, 3.8), (-5.0, 27.4, 3.2), (-2.6, 27.0, 2.6))):
        P.append(Sphere((f, 0, u), r, OAKL if kk % 2 else OAK))
    P += flag(-9.5, 5.2, 6.5, 6)
    return P


def rd_woodtank2_turret(**k):
    u = 28.0
    P = [Sphere((0.8, 0, u), 5.4, OAK), Sphere((3.8, 0, u - 1.2), 3.2, OAKL)]
    for s in (1, -1):
        P.append(Sphere((-0.4, 3.4*s, u + 4.6), 1.6, OAKD))
        P.append(Sphere((-0.6, 3.6*s, u + 6.0), 0.8, OAKD, hl=False))
        P.append(Sphere((3.6, 2.6*s, u + 1.4), 1.0, INK, outline=False, hl=False))
        P.append(Sphere((2.6, 3.4*s, u - 1.4), 1.8, OAKL))
    P += ring(0.8, 0, u + 2.2, 5.0, IRON, 1.3, 14)                                      # iron brow band around the head
    P.append(Box((0.2, 0, u + 5.2), (3.2, 2.6, 0.45), IRON))                            # iron cap plate
    P += rivets(0.8, 0, u + 2.6, 5.3, 8, IRONH, 0.45)
    P.append(Sphere((6.6, 0, u - 0.6), 0.9, INK, outline=False, hl=False))
    for s in (1, -1):                                                                   # twin barrels
        P.append(Limb((2.0, 2.4*s, u - 2.9), (11.5, 2.4*s, u - 2.9), 2.0, IRONL))
        P.append(Limb((10.6, 2.4*s, u - 2.9), (12.2, 2.4*s, u - 2.9), 2.8, IRON))
        P.append(Sphere((12.3, 2.4*s, u - 2.9), 1.1, C(30, 28, 30), outline=False, hl=False))
    return P


# ================================================================== 5. Écureuil volant d'élite
def flying_squirrel2(spread=1.0, u=3):
    P = [Poly([(5, 0, u), (2, 7*spread, u), (-6, 6*spread, u), (-6, -6*spread, u), (2, -7*spread, u)], MEMB)]
    P += [Sphere((-0.5, 0, u + 0.6), 2.8, SQ), Sphere((3.6, 0, u + 1.0), 2.2, SQ), Sphere((-6.5, 0, u + 0.3), 1.8, SQ),
          Sphere((-9, 0, u + 0.2), 1.6, C(220, 115, 50)), Sphere((0.5, 0, u + 1.6), 1.4, team())]
    for s in (1, -1):
        P += [Sphere((4.8, 1.0*s, u + 1.8), 0.45, INK, outline=False, hl=False), Sphere((3.2, 1.6*s, u + 2.6), 0.7, SQD)]
    # aviator goggles (lenses on the eyes, strap round the head)
    for s in (1, -1):
        P.append(Sphere((4.3, 1.45*s, u + 2.3), 1.15, GLASS))
        P.append(Sphere((4.6, 1.5*s, u + 2.5), 0.4, C(255, 255, 255), hl=False, outline=False))
    P.append(Limb((3.8, 1.6, u + 2.3), (3.8, -1.6, u + 2.3), 0.7, LEATHD))
    P.append(Limb((3.3, 2.3, u + 2.5), (1.9, 2.1, u + 2.3), 0.5, LEATHD, outline=False))
    P.append(Limb((3.3, -2.3, u + 2.5), (1.9, -2.1, u + 2.3), 0.5, LEATHD, outline=False))
    # long team-coloured scarf streaming behind
    P.append(Limb((0.5, 0, u + 1.8), (-4.0, 0.9, u + 2.4), 1.5, team(0.95)))
    P.append(Limb((-4.0, 0.9, u + 2.4), (-8.4, -0.4, u + 3.0), 1.2, team(0.8)))
    P.append(Limb((-8.4, -0.4, u + 3.0), (-11.0, 0.6, u + 3.2), 0.9, team(0.95)))
    # small armour: back plate + shoulder guards
    P.append(Box((-0.4, 0, u + 3.0), (1.9, 1.7, 0.45), IRONL))
    for s in (1, -1): P.append(Sphere((1.3, 2.4*s, u + 1.5), 1.0, IRONL))
    P += rivets(-0.4, 0, u + 3.5, 1.3, 4, IRONH, 0.35)
    # extra acorn launchers on the wing tips
    for s in (1, -1):
        P.append(Limb((1.2, 6.4*s, u + 0.2), (1.2, 8.3*s, u + 0.2), 0.6, IRON))          # mounting strut
        P.append(Limb((-2.4, 8.5*s, u + 0.5), (5.8, 8.5*s, u + 0.5), 1.7, IRON))         # launcher tube
        P.append(Sphere((6.2, 8.5*s, u + 0.5), 1.15, HAZELL))                            # acorn in the muzzle
        P.append(Sphere((6.8, 8.5*s, u + 0.9), 0.5, HAZEL, hl=False))
        P.append(Sphere((-2.6, 8.5*s, u + 0.5), 1.1, IRONL))
    return P


def rd_flyingsquirrel2(**k): return flying_squirrel2()


# ================================================================== 6. Lance-noisettes double
def rd_nutflak2_body(phase=0.0, **k):
    P = []
    for f in (-5.0, 5.0):
        for l in (5.4, -5.4): P += wood_wheel(f, l, 3.2, rot=phase, col=IRON)
    P += [Box((0, 0, 5.0), (8.6, 4.8, 1.3), OAK), Box((0, 5.0, 6.2), (8, 0.3, 0.9), OAKD), Box((0, -5.0, 6.2), (8, 0.3, 0.9), OAKD)]
    P += [Box((0, 5.15, 5.0), (6, 0.05, 0.7), team()), Box((0, -5.15, 5.0), (6, 0.05, 0.7), team())]
    P += [Limb((8.6, 0, 4.6), (12, 0, 3.6), 0.9, OAKD)]
    for s in (1, -1):                                                                   # reinforced sides
        P.append(Box((0, 5.35*s, 7.4), (7.8, 0.15, 0.9), IRON))
        for f in (-6.5, -3.2, 0, 3.2, 6.5): P.append(Sphere((f, 5.6*s, 7.4), 0.5, IRONH, hl=False))
        for f in (-8.4, 8.4): P.append(Box((f, 4.8*s, 6.4), (0.3, 0.3, 1.8), IRON))      # corner posts
    P.append(Box((8.9, 0, 6.6), (0.3, 4.2, 1.5), IRON))                                  # front shield
    P.append(Box((-8.9, 0, 6.6), (0.3, 4.2, 1.5), IRON))
    for f in (-4.5, 4.5):                                                                # two turret rings
        P += cylinder_up(f, 0, 6.0, 8.2, 2.2, OAKD, n=10, col2=OAK)
        P += ring(f, 0, 8.4, 3.3, IRON, 1.1, 10)
    P += flag(-7.8, 4.2, 6.2, 5)
    return P


def rd_nutflak2_turret(recoil=0.0, **k):
    P = []
    for f0 in (4.5, -4.5):
        P.append(Box((f0, 0, 10.0), (2.6, 3.0, 1.3), OAKL))
        P += rivets(f0, 0, 11.4, 2.4, 4, IRONH, 0.4, rot=0.7)
        for s in (1, -1):
            a = (f0 - 0.3 - recoil, 1.5*s, 11.0); b = (f0 + 6.0 - recoil, 1.5*s, 17.0)
            P.append(Limb(a, b, 1.3, C(95, 80, 60)))
            P.append(Limb((a[0] + (b[0]-a[0])*0.8, a[1], a[2] + (b[2]-a[2])*0.8), b, 1.9, IRON))
            P.append(Sphere(b, 1.0, C(60, 50, 40), hl=False))
        P.append(Sphere((f0 - 2.4, 0, 12.4), 1.9, HAZEL)); P.append(Sphere((f0 - 2.4, 0, 14.0), 1.3, HAZELL))
    P += shift(scale_parts(squirrel_parts(), 0.33), df=-4.6, dl=-3.4, du=10.3)
    return P


# ================================================================== sheet builders
S = 48; CY = 31
def R(model, i, size=S, cy=CY, rx=12, **kw):
    return V.compose(V.render(model(**kw), V.facing_vec(i, 32), size, cy=cy), size, cy=cy, rx=rx)
def Rraw(model, i, size=S, cy=CY, **kw):
    return V.render(model(**kw), V.facing_vec(i, 32), size, cy=cy)

def blank(n, size=S): return [Image.new('RGBA', (size, size), (0, 0, 0, 0)) for _ in range(n)]
def sheet(name, frames, size): return save_sheet(frames, f'{OUT}/units/{name}.png', size)

SHEETS = {}      # name -> list of frames for preview

build_sheet(guard2_model, f'{OUT}/units/rd_guard2.png', size=32, death_col=(190, 150, 100), rx=6)
build_sheet(beaver2_model, f'{OUT}/units/rd_beaver2.png', size=32, death_col=(150, 100, 60), rx=6)

body = [R(rd_stump2_body, i) for i in range(32)]; tur = [Rraw(rd_stump2_turret, i) for i in range(32)]
sheet('rd_stump2', body + tur, S)

WS, WCY = 72, 50
body = [R(rd_woodtank2_body, i, size=WS, cy=WCY, rx=15) for i in range(32)]
tur = [Rraw(rd_woodtank2_turret, i, size=WS, cy=WCY) for i in range(32)]
move = [R(rd_woodtank2_body, i, size=WS, cy=WCY, rx=15, phase=kk*math.pi/8) for i in range(32) for kk in range(4)]
sheet('rd_woodtank2', body + tur + move, WS)

sheet('rd_flyingsquirrel2', [Rraw(rd_flyingsquirrel2, i) for i in range(32)] + blank(8), S)

body = [R(rd_nutflak2_body, i) for i in range(32)]; tur = [Rraw(rd_nutflak2_turret, i) for i in range(32)]
sheet('rd_nutflak2', body + tur, S)


# ================================================================== icons
def big(model, size, cy, i=20, **kw):
    return V.render(model(**kw), V.facing_vec(i, 32), size, cy=cy)

def draw_II(im):
    """Small gold 'II' with dark outline, top-right corner."""
    d = ImageDraw.Draw(im)
    for x in (52, 57):
        d.rectangle([x - 1, 3, x + 2, 12], fill=(24, 18, 12, 255))
        d.rectangle([x, 4, x + 1, 11], fill=(250, 205, 50, 255))
        d.point((x, 4), fill=(255, 240, 150, 255))

def make_icon(name, frame):
    c = IC.C(IC.bg_rd); im = c.im
    bb = frame.getbbox(); f = frame.crop(bb)
    k = min(56*IC.S/f.width, 42*IC.S/f.height)
    f = f.resize((max(1, int(f.width*k)), max(1, int(f.height*k))), Image.NEAREST)
    im.alpha_composite(f, ((im.width - f.width)//2, im.height - f.height - 2*IC.S))
    out = im.resize((IC.W, IC.H), Image.LANCZOS)
    d = ImageDraw.Draw(out)                                                             # same frame as IC.C.save
    d.rectangle([0, 0, IC.W-1, IC.H-1], outline=(20, 16, 12, 255))
    d.line([(1, 1), (IC.W-2, 1)], fill=(255, 255, 255, 70)); d.line([(1, 1), (1, IC.H-2)], fill=(255, 255, 255, 70))
    draw_II(out)
    out.save(f'{OUT}/icons/{name}.png')

make_icon('rd_guard2', V.render(guard2_model(), V.facing_vec(26, 32), 64, cy=46))
make_icon('rd_beaver2', V.render(beaver2_model(), V.facing_vec(26, 32), 64, cy=46))
sb = big(rd_stump2_body, 96, 62); sb.alpha_composite(big(rd_stump2_turret, 96, 62)); make_icon('rd_stump2', sb)
wb = big(rd_woodtank2_body, 96, 66); wb.alpha_composite(big(rd_woodtank2_turret, 96, 66)); make_icon('rd_woodtank2', wb)
make_icon('rd_flyingsquirrel2', V.render(rd_flyingsquirrel2(), V.facing_vec(20, 32), 96, cy=56))
nb = big(rd_nutflak2_body, 96, 62); nb.alpha_composite(big(rd_nutflak2_turret, 96, 62)); make_icon('rd_nutflak2', nb)


# ================================================================== verification vs base + preview
PAIRS = [('rd_guard', 'rd_guard2'), ('rd_beaver', 'rd_beaver2'), ('rd_stump', 'rd_stump2'),
         ('rd_woodtank', 'rd_woodtank2'), ('rd_flyingsquirrel', 'rd_flyingsquirrel2'), ('rd_nutflak', 'rd_nutflak2')]

def cell(im, i, sz):
    c = im.width//sz; return im.crop(((i % c)*sz, (i//c)*sz, (i % c)*sz + sz, (i//c)*sz + sz))

def comp(im, name, i, sz, turret_at=None):
    f = cell(im, i, sz).copy()
    if turret_at is not None: f.alpha_composite(cell(im, turret_at + i, sz))
    return f

def verify():
    for b, n in PAIRS:
        a = Image.open(f'{BASE_SPR}/{b}.png'); m = Image.open(f'{OUT}/units/{n}.png')
        ok = a.size == m.size and a.text == m.text
        ai = Image.open(f'{BASE_ICO}/{b}.png'); mi = Image.open(f'{OUT}/icons/{n}.png')
        print(f'{n:20s} sheet {m.size} {dict(m.text)} == base: {ok} | icon {mi.size} == base icon: {mi.size == ai.size}')
        assert ok and mi.size == ai.size
        # clipping check: opaque pixels on a frame border
        sz = int(m.text['FrameSize'].split(',')[0]); nfr = int(m.text['FrameAmount'])
        bad = 0
        for i in range(nfr):
            fr = cell(m.convert('RGBA'), i, sz); bb = fr.getbbox()
            if bb and (bb[0] == 0 or bb[1] == 0 or bb[2] == sz or bb[3] == sz):
                fb = cell(a.convert('RGBA'), i, sz).getbbox()
                if not (fb and (fb[0] == 0 or fb[1] == 0 or fb[2] == sz or fb[3] == sz)): bad += 1
        print('    frames touching the frame edge where the base does not:', bad)

def preview():
    FR = [(0, 'g'), (8, 'g'), (16, 'g'), (24, 'g')]          # 4 facings out of 32
    rows = []
    for b, n in PAIRS:
        for tag, path in ((b, BASE_SPR), (n, f'{OUT}/units')):
            pass
        cells = []
        for tag, path, icp in ((b, BASE_SPR, BASE_ICO), (n, f'{OUT}/units', f'{OUT}/icons')):
            im = Image.open(f'{path}/{tag}.png').convert('RGBA'); sz = int(im.text['FrameSize'].split(',')[0]) if hasattr(im, 'text') else 32
            sz = int(Image.open(f'{path}/{tag}.png').text['FrameSize'].split(',')[0])
            if sz == 32:    # infantry: 8 facings, stand frames 0..7 ; pick 4 facings + a shoot frame
                idx = [(0, 0), (2, 0), (4, 0), (6, 0)]
                fr = [cell(im, i, sz) for i, _ in idx]
                fr.append(cell(im, 56 + 4*4 + 1, sz))            # shoot frame (facing 4, 2nd of 4)
            else:
                t = 32 if sz == 48 or sz == 72 else 0
                fr = [comp(im, tag, i, sz, t) for i in (0, 8, 16, 24)]
                if sz == 72: fr.append(cell(im, 64 + 20*4 + 1, sz).copy())
            cells.append((fr, Image.open(f'{icp}/{tag}.png').convert('RGBA')))
        rows.append(cells)
    CW = 72; pad = 6
    nc = 5
    W = (CW*nc + 64 + pad*3)*2 + 20
    H = (max(CW, 48) + pad)*len(rows)
    pv = Image.new('RGBA', (W, H), (96, 140, 66, 255))
    for r, cells in enumerate(rows):
        for half, (fr, ic) in enumerate(cells):
            x0 = half*(CW*nc + 64 + pad*3 + 20)
            for c, f in enumerate(fr):
                pv.alpha_composite(f, (x0 + c*CW + (CW - f.width)//2, r*(CW + pad) + (CW - f.height)))
            pv.alpha_composite(ic, (x0 + CW*nc + pad, r*(CW + pad) + 10))
    pv = pv.crop((0, 0, W, (CW + pad)*len(rows)))
    pv.resize((pv.width*3, pv.height*3), Image.NEAREST).save('/tmp/mk2_rd_preview.png')

verify()
preview()
print('done')
