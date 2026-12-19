"""Coq et Conquer: Mk II (improved) Dong Tao units. Sheets + icons, same layout as the base sheets.

  dt_grenadier2     Grenadier d'élite        steel helmet, golden egg bandolier, bigger
  dt_rocketrooster2 Coq-fusée d'élite        twin gold-banded bamboo tubes, helmet + goggles
  dt_scooter2       Scooter de course        racing fairing, red/gold stripes, twin guns, big exhaust
  dt_tractor2       Tracteur de guerre       riveted steel plates, spiked plough, bigger gun
  dt_chickcopter2   Poulicoptère de combat   armoured cockpit, rocket pods, steel + gold
  dt_eggcatapult2   Trébuchet à œufs         tall trebuchet, big counterweight, golden giant egg

Run from /home/claude/art:  python3 make_mk2_dt.py
Outputs: mk2/units/<id>.png, mk2/icons/<id>.png, /tmp/mk2_dt_preview.png
"""
import sys, math, os
sys.path.insert(0, '/home/claude/art')
from PIL import Image, ImageDraw
from sprite3d import render, facing_vec, save_sheet, compose, Sphere, Limb, Box, Poly, shade, team, INK
from units import C, build_sheet, chicken_parts, BLACKF, COMB, BEAK
from infantry_models import (kw_idle, GOLD, GOLDD, EGG, STEEL, STEELD, grenadier_model)
import vehicles as V
from vehicles import (wheels, flag, scale_parts, shift, WOOD, WOODL, TIRE, RED, FIRE, BLUE, dt_scooter,
                      dt_tractor_body, dt_tractor_turret, chickcopter_rotor)
from units import WOODD, STONE, RUST
import icons as IC

OUT = '/home/claude/art/mk2'
os.makedirs(f'{OUT}/units', exist_ok=True); os.makedirs(f'{OUT}/icons', exist_ok=True)
IC.OUT = f'{OUT}/icons'            # icons.C.save writes here (never into /home/claude/art/icons)

BASE = '/home/claude/cameo-port/CoqConquer/files'
ROOST = C(205, 120, 60); ROOSTW = C(150, 70, 30)
BAMBT = C(190, 168, 90); BAMBTD = C(150, 128, 60)
BRASS = C(245, 200, 60); BRASSD = C(190, 140, 25)
LEATHER = C(110, 70, 40); GLASS = C(150, 215, 240)
STEELM = C(128, 136, 148); STEELK = C(70, 76, 86); STEELL = C(185, 192, 202)
RIVET = C(205, 210, 218)

# ---------------------------------------------------------------- helpers
def head_pos(peck, look, prone):
    hip_up = 5.0*(1 - prone*0.8); bu = hip_up + 3.2
    return 4.6 + peck*1.8, look*1.8, bu + 6.2 - peck*4.5, bu

def steel_helmet(hf, hl, hu, spike=True):
    """Dome over the head (comb pokes out on top), dark rim and nose guard."""
    P = [Sphere((hf - 0.5, hl, hu + 1.2), 3.2, STEELM),
         Sphere((hf - 0.3, hl, hu + 0.2), 3.2, STEELK, hl=False)]
    P.append(Sphere((hf - 0.5, hl, hu + 1.5), 3.1, STEELM))
    P.append(Sphere((hf - 0.7, hl, hu + 3.1), 1.2, COMB))              # comb through the top
    return P

def eyes(hf, hl, hu, col=INK):
    return [Sphere((hf + 1.5, hl + 1.75*s, hu + 0.5), 0.6, col, outline=False, hl=False) for s in (1, -1)]

# ---------------------------------------------------------------- shared: re-coloured chicken body
SNOW = C(252, 250, 242); SNOWW = C(226, 222, 208); SNOWT = C(240, 234, 214)
NIGHT = C(40, 40, 52); NIGHTW = C(66, 64, 82); TAILR = C(232, 70, 30); TAILO = C(250, 140, 40)
BAMBG = C(104, 170, 70); BAMBGD = C(58, 112, 44); ROCKR = C(225, 40, 36)
SATCH = C(150, 100, 55); SATCHD = C(105, 66, 36)

def hen(s, legphase, prone, peck, look, body, wing, tail_cols, kick=0.0):
    """Same skeleton as units.chicken_parts but with its own tail / head colours (no scarf, no comb: added by caller)."""
    P = []
    hip_up = 5.0*(1 - prone*0.8)
    if prone < 0.5:
        for side, ph in ((1, 0.0), (-1, math.pi)):
            swing = math.sin(legphase + ph)*2.2
            lift = max(0, math.cos(legphase + ph))*1.2
            hip = (0, 2.0*side, hip_up); foot = (swing, 2.2*side, lift)
            P.append(Limb(hip, foot, 2.6*s, V_LEG)); P.append(Limb(foot, (foot[0]+1.8, foot[1], foot[2]), 0.9*s, V_LEGD))
    bu = hip_up + 3.2
    P += [Sphere((-1.2, 0, bu), 4.8*s, body), Sphere((1.2, 0, bu + 0.4), 4.3*s, body)]
    P += [Sphere((-0.6, 3.6, bu + 0.6), 2.7*s, wing), Sphere((-0.6, -3.6, bu + 0.6), 2.7*s, wing)]
    for k, (col, r) in enumerate(tail_cols):
        P.append(Sphere((-5.0 - k*1.2, 0, bu + 3.0 + k*2.0), r*s, col))
    hf = 4.6 + peck*1.8; hu = bu + 6.2 - peck*4.5; hl = look*1.8
    P.append(Sphere((hf, hl, hu), 2.9*s, body))
    P.append(Sphere((hf + 2.7, hl, hu - 0.3), 1.05*s, BEAK, hl=False))
    P.append(Sphere((hf + 1.6, hl, hu - 1.8), 0.9*s, COMB, hl=False))
    return P, (hf, hl, hu, bu)
from units import LEG as V_LEG, LEGD as V_LEGD

def dome(hf, hl, hu, col, dark, r=3.5, lift=1.3):
    """Big round helmet (covers the comb); returns parts."""
    return [Sphere((hf - 0.4, hl, hu + lift), r, dark), Sphere((hf - 0.4, hl, hu + lift + 0.3), r - 0.1, col),
            Sphere((hf - 0.3, hl, hu + lift - 1.4), r + 0.1, dark, hl=False)]       # rim

# ---------------------------------------------------------------- 1. grenadier d'élite
def grenadier2_model(legphase=0.0, attack=0.0, prone=0.0, idle=None):
    peck, look = kw_idle(idle)
    pk = peck - attack*0.3
    P, (hf, hl, hu, bu) = hen(1.0, legphase, prone, pk, look, SNOW, SNOWW,
                              [(SNOWT, 2.0), (SNOW, 1.4)])
    up = 1 - prone*0.8
    # bandolier of golden eggs across the chest
    cen = (0.6, 0.0, bu + 0.6); pts = []
    for k in range(7):
        t = k/6; phi = math.radians(72 - 144*t); th = math.radians(42 - 84*t)
        d = (math.cos(th)*math.cos(phi), math.cos(th)*math.sin(phi), math.sin(th))
        pts.append(tuple(cen[i] + 5.15*d[i] for i in range(3)))
    for a_, b_ in zip(pts, pts[1:]): P.append(Limb(a_, b_, 1.0, LEATHER))
    for k, p in enumerate(pts):
        P.append(Sphere(p, 1.45 if k % 2 else 1.2, GOLD))
    # satchel of eggs on the right hip (brown pouch, eggs poking out)
    P.append(Sphere((-1.0, -4.6, bu - 0.8), 2.5, SATCH)); P.append(Sphere((-1.0, -5.0, bu - 1.6), 2.0, SATCHD, hl=False))
    for dx in (-1.8, -0.2, 1.4): P.append(Sphere((dx, -4.7, bu + 1.7), 1.0, EGG))
    P.append(Limb((-1.0, -2.6, bu + 4.2), (-1.0, -4.4, bu + 0.8), 0.6, LEATHER))
    P += dome(hf, hl, hu, STEELM, STEELK, r=3.6, lift=1.2)
    P.append(Sphere((hf - 0.5, hl, hu + 4.6), 0.8, STEELL, hl=False))              # little knob
    P += eyes(hf, hl, hu)
    if attack: P.append(Sphere((5 + attack*4, 0, (12 + attack*3)*up), 1.7, GOLD))
    return scale_parts(P, 0.92)

# ---------------------------------------------------------------- 2. coq-fusée d'élite
def rocketrooster2_model(legphase=0.0, attack=0.0, prone=0.0, idle=None):
    peck, look = kw_idle(idle)
    pk = peck*0.5
    P, (hf, hl, hu, bu) = hen(1.0, legphase, prone, pk, look, NIGHT, NIGHTW,
                              [(TAILR, 2.9), (TAILO, 2.6), (TAILR, 2.2), (TAILO, 1.7)])
    up = 1 - prone*0.8
    # tail feathers fanning sideways too
    for sd in (1, -1):
        P.append(Sphere((-6.0, 1.9*sd, bu + 3.2), 1.8, TAILO)); P.append(Sphere((-7.4, 3.0*sd, bu + 4.4), 1.4, TAILR))
    # red scarf + trailing end
    SCARF = C(215, 30, 40)
    P.append(Sphere((3.0, 0, bu + 2.6), 2.9, SCARF))
    P.append(Limb((2.6, 2.4, bu + 2.8), (-3.6, 3.4, bu + 1.0), 1.2, SCARF))
    # launcher: backpack frame + two fat bamboo tubes rising over the shoulders, pointing forward past the head
    P.append(Box((-3.6, 0, bu + 1.8), (1.8, 4.2, 1.8), STEELK)); P.append(Box((-3.6, 0, bu + 3.8), (1.9, 3.0, 0.5), team()))
    for sd in (-1, 1):
        a_ = (-6.0, 4.3*sd, bu + 1.4); b_ = (9.0, 4.3*sd, bu + 4.6)
        P.append(Limb(a_, b_, 2.7, BAMBG))
        for t in (0.12, 0.45, 0.78):
            P.append(Sphere(tuple(a_[i] + (b_[i]-a_[i])*t for i in range(3)), 1.75, BAMBGD, hl=False))
        P.append(Sphere(tuple(a_[i] + (b_[i]-a_[i])*0.3 for i in range(3)), 1.9, BRASS, hl=False))
        tip = (b_[0] + 1.2, b_[1], b_[2] + 0.9)
        P.append(Sphere((b_[0] + 0.6, b_[1], b_[2] + 0.4), 2.2, STEELK, hl=False))              # muzzle ring
        P.append(Sphere((tip[0] + 1.2 + attack*3, tip[1], tip[2] + 0.9 + attack*1.6), 2.0, ROCKR))   # rocket nose
        P.append(Sphere((tip[0] + 2.4 + attack*3, tip[1], tip[2] + 1.7 + attack*1.6), 1.1, ROCKR, hl=False))
        if attack:
            P.append(Sphere((a_[0] - 1.6 - attack*2.5, a_[1], a_[2] - 0.5), 1.8 + attack, C(250, 215, 120), outline=False))
    # aviator cap + big goggles
    P += [Sphere((hf - 0.6, hl, hu + 1.0), 3.2, LEATHER), Sphere((hf - 0.7, hl, hu + 1.4), 3.0, C(140, 90, 50))]
    P.append(Limb((hf - 0.1, hl + 3.0, hu + 1.0), (hf - 0.1, hl - 3.0, hu + 1.0), 1.0, LEATHER))
    for sd in (1, -1):
        P.append(Sphere((hf + 1.5, hl + 1.7*sd, hu + 0.9), 1.4, BRASS, hl=False))
        P.append(Sphere((hf + 2.3, hl + 1.7*sd, hu + 0.95), 0.95, GLASS, outline=False, hl=False))
    return scale_parts(P, 0.9)

# ---------------------------------------------------------------- 3. scooter de course
def scooter2(**k):
    P = wheels([(6.4, 0), (-6.4, 0)], 2.7)
    P += [Box((0, 0, 3.8), (5.6, 1.5, 1.1), RED)]                                    # low chassis
    P += [Box((-1.5, 0, 5.5), (2.6, 1.7, 0.8), C(40, 40, 45))]                       # seat
    # fairing: nose cone + side cheeks, gold stripes
    P += [Box((3.6, 0, 5.0), (3.4, 2.0, 1.5), RED), Sphere((7.2, 0, 4.9), 2.0, RED)]
    P += [Box((3.6, 0, 6.55), (3.4, 0.38, 0.12), BRASS), Box((3.6, 2.04, 5.0), (3.3, 0.06, 0.35), BRASS),
          Box((3.6, -2.04, 5.0), (3.3, 0.06, 0.35), BRASS), Box((-1.0, 1.78, 3.9), (4.3, 0.06, 0.3), BRASS),
          Box((-1.0, -1.78, 3.9), (4.3, 0.06, 0.3), BRASS)]
    P += [Box((4.6, 0, 6.9), (1.0, 1.2, 0.3), GLASS)]                                # little screen
    P += [Limb((6.6, 0, 3), (6.9, 0, 8.4), 0.7, STEELK), Limb((6.9, -2.1, 8.4), (6.9, 2.1, 8.4), 0.7, STEELK)]
    P += [Box((5.0, 0, 6.6), (0.9, 1.0, 0.5), team())]                               # team plate
    # twin guns on the fairing
    for s in (1, -1):
        P.append(Limb((3.0, 2.0*s, 6.2), (10.6, 2.0*s, 6.4), 1.0, STEELM))
        P.append(Sphere((10.9, 2.0*s, 6.4), 0.9, STEELK, hl=False))
    # big exhaust pipe with a flame
    P += [Limb((-4.5, 1.5, 3.2), (-11.0, 2.0, 4.0), 1.7, STEELL), Sphere((-11.4, 2.0, 4.0), 1.5, STEELK, hl=False),
          Sphere((-13.0, 2.0, 4.0), 1.1, C(250, 150, 40), outline=False, hl=False)]
    P += [Limb((-4.5, -1.5, 3.2), (-9.0, -2.0, 3.8), 1.2, STEELL)]
    P += scale_parts(chicken_parts(), 0.52, 5.0)
    return P

# ---------------------------------------------------------------- 4. tracteur de guerre
RPLATE = STEELM
def tractor2_body(**k):
    P = [Sphere((-5, 5.8, 4.4), 4.6, TIRE, hl=False), Sphere((-5, -5.8, 4.4), 4.6, TIRE, hl=False)]
    P += wheels([(6, 4.8), (6, -4.8)], 2.6)
    P += [Box((1, 0, 5.2), (7.5, 3.4, 2.4), RED), Sphere((5, 0, 6.6), 3.2, RED),
          Sphere((-4.5, 0, 9.5), 3.6, C(185, 220, 240)), Sphere((-4.5, 0, 12.2), 2.6, RED)]
    for s in (1, -1):                                         # side armour plates + rivets
        P.append(Box((1.5, 3.85*s, 5.6), (6.4, 0.4, 2.3), RPLATE))
        P.append(Box((1.5, 4.3*s, 7.6), (6.4, 0.08, 0.25), STEELL))
        for f in (-4.2, -1.4, 1.4, 4.2, 6.6):
            for u in (4.0, 7.0):
                P.append(Sphere((f - 0.4 + 1.5, 4.35*s, u), 0.55, RIVET, hl=False))
        P.append(Box((1.5, 4.32*s, 5.6), (5.0, 0.06, 0.45), team()))
    P.append(Box((9.3, 0, 5.4), (0.55, 3.8, 2.5), RPLATE))   # front plate
    for l in (-3.0, -1.5, 0.0, 1.5, 3.0):
        for u in (4.2, 6.6): P.append(Sphere((9.95, l, u), 0.5, RIVET, hl=False))
    # spiked plough blade
    P.append(Box((11.2, 0, 3.0), (0.6, 4.6, 1.3), STEELK))
    P.append(Poly([(10.8, -4.6, 4.3), (10.8, 4.6, 4.3), (12.0, 4.6, 4.3), (12.0, -4.6, 4.3)], STEELM, True, 0, False))
    for l in (-4.0, -2.0, 0.0, 2.0, 4.0):
        P.append(Limb((11.6, l, 3.0), (14.6, l, 3.1), 1.15, STEELL))
        P.append(Sphere((14.9, l, 3.1), 0.55, STEELL, hl=False))
    P += [Limb((11.0, 4.2, 4.0), (9.4, 3.4, 4.6), 0.9, STEELD), Limb((11.0, -4.2, 4.0), (9.4, -3.4, 4.6), 0.9, STEELD)]
    return P

def tractor2_turret(**k):
    return [Box((2.6, 0, 9.0), (3.3, 3.0, 1.8), STEELK), Box((2.6, 0, 11.0), (2.4, 2.2, 0.35), STEELM),
            Limb((5, 0, 9.2), (13.2, 0, 9.2), 2.1, STEELM), Sphere((13.4, 0, 9.2), 1.6, STEELK, hl=False),
            Limb((5.5, 0, 9.2), (5.6, 0, 9.2), 3.0, STEELL, outline=False)]

# ---------------------------------------------------------------- 5. poulicoptère de combat
def chickcopter2_body(**k):
    P = []
    for l in (4.2, -4.2):                                                         # steel skids, gold tips
        P.append(Limb((-7, l, 0.6), (7, l, 0.6), 1.0, STEELK))
        P.append(Limb((6.5, l, 0.6), (8, l, 1.8), 1.0, BRASS))
        for f in (-4, 4): P.append(Limb((f, l, 0.6), (f, l*0.8, 3.2), 0.8, STEELK))
    P.append(Box((0, 0, 3.4), (6.5, 3.6, 0.5), STEELM))                           # floor
    for s in (1, -1):                                                             # armoured cockpit sides
        P.append(Box((0, 4.0*s, 5.4), (6.0, 0.4, 2.3), STEELM))
        P.append(Box((0, 4.35*s, 7.7), (6.0, 0.1, 0.25), BRASS))
        P.append(Box((0, 4.4*s, 5.4), (4.2, 0.06, 0.4), team()))
        for f in (-4.5, -1.5, 1.5, 4.5): P.append(Sphere((f, 4.45*s, 4.6), 0.45, RIVET, hl=False))
    P.append(Box((6.2, 0, 5.4), (0.5, 3.8, 2.3), STEELK))                         # front armour
    P.append(Box((6.75, 0, 6.2), (0.15, 2.6, 0.9), GLASS))                        # armoured screen slit
    P.append(Box((-6.2, 0, 5.4), (0.4, 3.8, 2.3), STEELK))                        # rear bulkhead
    P.append(Limb((-4.5, 0, 7.9), (4.5, 0, 7.9), 0.9, BRASS))                     # gold ridge bar
    P.append(Box((1, 0, 4.6), (2.2, 2.6, 0.8), team()))                           # team cushion
    P.append(Limb((0, 0, 7.4), (0, 0, 11.5), 1.3, STEELK))                        # rotor mast
    P.append(Sphere((0, 0, 8.2), 1.5, BRASS, hl=False))
    P.append(Limb((-4, 0, 5), (-15, 0, 6.5), 1.0, STEELM))                        # tail boom
    P.append(Sphere((-10, 0, 5.8), 1.0, BRASS, hl=False))
    for k2, a in enumerate((-0.5, 0, 0.5)):                                       # feather tail fan
        P.append(Poly([(-15, 0, 6.5), (-19.5, 2.6*math.sin(a) - 0.8, 6.5 + 3.5*math.cos(a)),
                       (-19.5, 2.6*math.sin(a) + 0.8, 6.5 + 3.5*math.cos(a))], RUST if k2 != 1 else BLACKF, True, 0, True))
    for s in (1, -1):                                                             # side rocket pods
        P.append(Limb((0, 4.2*s, 3.6), (0, 6.4*s, 4.6), 0.8, STEELK))
        P.append(Box((0.5, 6.9*s, 4.6), (3.6, 1.5, 1.3), STEELK))
        P.append(Box((0.5, 6.9*s, 6.05), (3.6, 1.3, 0.15), BRASS))
        for dl in (-0.6, 0.6):
            for du in (-0.5, 0.5):
                P.append(Sphere((4.1, 6.9*s + dl, 4.6 + du), 0.75, FIRE))
    P.append(Sphere((8.0, 0, 4.4), 1.6, BRASS))                                   # gold lantern nose
    return scale_parts(P, 1.25)

# ---------------------------------------------------------------- 6. trébuchet à œufs
def trebuchet2(**k):
    P = wheels([(-5.5, 5.4), (5.5, 5.4), (-5.5, -5.4), (5.5, -5.4)], 2.6)
    P += [Box((0, 0, 4.8), (8.2, 4.8, 1.3), WOOD)]
    # tall A-frame towers, pivot axle at the top
    pv = (1.0, 0.0, 16.0)
    for l in (4.2, -4.2):
        P.append(Limb((4.5, l, 5.4), (pv[0], l*0.55, pv[2]), 1.3, WOODD))
        P.append(Limb((-3.5, l, 5.4), (pv[0], l*0.55, pv[2]), 1.3, WOODD))
    P.append(Limb((pv[0], 2.4, pv[2]), (pv[0], -2.4, pv[2]), 1.0, STEELM))
    P.append(Limb((4.5, 4.2, 6.0), (-3.5, 4.2, 6.0), 0.9, WOOD)); P.append(Limb((4.5, -4.2, 6.0), (-3.5, -4.2, 6.0), 0.9, WOOD))
    # throwing arm: long end forward-up, short end behind with the counterweight
    ang = math.radians(38); d = (math.cos(ang), 0, math.sin(ang))
    Lp = tuple(pv[i] + 10.0*d[i] for i in range(3)); Sp = tuple(pv[i] - 4.4*d[i] for i in range(3))
    P.append(Limb(Sp, Lp, 1.6, WOODL))
    P.append(Sphere(pv, 1.4, STEELM, hl=False))
    # big counterweight: stone block in a steel-banded wooden box, hung from the short end
    cw = (Sp[0] - 0.4, 0, Sp[2] - 4.4)
    P.append(Limb((Sp[0], 1.6, Sp[2]), (cw[0], 2.4, cw[2] + 2.4), 0.5, STEELD)); P.append(Limb((Sp[0], -1.6, Sp[2]), (cw[0], -2.4, cw[2] + 2.4), 0.5, STEELD))
    P.append(Box(cw, (3.0, 2.8, 2.8), WOODD))
    P.append(Box(cw, (3.1, 2.9, 0.4), STEELM)); P.append(Box((cw[0], 0, cw[2] - 1.7), (3.1, 2.9, 0.35), STEELM))
    P.append(Box((cw[0], 0, cw[2] + 0.5), (2.4, 2.3, 1.7), STONE))
    # sling with a golden giant egg
    egg = (Lp[0] + 1.8, 0, Lp[2] - 0.2)
    P.append(Limb(Lp, (egg[0] - 0.5, 1.9, egg[2] - 1.0), 0.45, C(225, 205, 150), outline=False))
    P.append(Limb(Lp, (egg[0] - 0.5, -1.9, egg[2] - 1.0), 0.45, C(225, 205, 150), outline=False))
    P.append(Sphere((egg[0], 0, egg[2] - 0.6), 3.1, GOLD)); P.append(Sphere((egg[0], 0, egg[2] + 1.4), 2.5, GOLD))
    P.append(Sphere((egg[0] - 0.5, 0.4, egg[2] + 1.6), 0.7, C(255, 240, 170), outline=False, hl=False))
    P += flag(-7.0, 4.2, 6.0, 5)
    P += [Box((0, 4.9, 4.8), (6.0, 0.05, 0.5), team()), Box((0, -4.9, 4.8), (6.0, 0.05, 0.5), team())]
    return P

# ---------------------------------------------------------------- sheet builders
S, CY = 48, 31
def R(model, i, size=S, cy=CY, rx=12, **kw):
    return compose(render(model(**kw), facing_vec(i, 32), size, cy=cy), size, cy=cy, rx=rx)
def Rraw(model, i, size=S, cy=CY, **kw):
    return render(model(**kw), facing_vec(i, 32), size, cy=cy)

def save(frames, name, size, meta_from):
    path = f'{OUT}/units/{name}.png'
    save_sheet(frames, path, size)
    return path

def build_copter(path):
    HS, HCY = 64, 40
    body = [Rraw(chickcopter2_body, i, size=HS, cy=HCY) for i in range(32)]
    def rotor(**kw): return render(chickcopter_rotor(**kw), facing_vec(0, 32), HS, cy=HCY)
    old = (V.BAMB, V.BAMBD)
    V.BAMB, V.BAMBD = STEELM, BRASS                   # steel blades, gold hub (restored below)
    try:
        N = 16; frames = list(body)
        for g in range(5):
            slots = ['g']*g + ['c']*(4 - g)
            for t in range(N):
                frames.append(rotor(theta=t*2*math.pi/N, flap=math.sin(t*2*math.pi/4), slots=slots))
        for g in range(5):
            for c in range(5 - g):
                slots = ['g']*g + ['c']*c + [None]*(4 - g - c)
                frames.append(rotor(theta=0.35, flap=0, hang=True, slots=slots))
    finally:
        V.BAMB, V.BAMBD = old
    save_sheet(frames, path, HS)
    return frames

SPRITES = {}
def make_all():
    SPRITES['dt_grenadier2'] = build_sheet(grenadier2_model, f'{OUT}/units/dt_grenadier2.png', size=32,
                                           death_col=(230, 160, 100), rx=7)
    SPRITES['dt_rocketrooster2'] = build_sheet(rocketrooster2_model, f'{OUT}/units/dt_rocketrooster2.png', size=32,
                                               death_col=(220, 120, 90), rx=6)
    fr = [R(scooter2, i) for i in range(32)]
    save_sheet(fr, f'{OUT}/units/dt_scooter2.png', S); SPRITES['dt_scooter2'] = fr
    fr = [R(tractor2_body, i) for i in range(32)] + [Rraw(tractor2_turret, i) for i in range(32)]
    save_sheet(fr, f'{OUT}/units/dt_tractor2.png', S); SPRITES['dt_tractor2'] = fr
    SPRITES['dt_chickcopter2'] = build_copter(f'{OUT}/units/dt_chickcopter2.png')
    fr = [R(trebuchet2, i) for i in range(32)]
    save_sheet(fr, f'{OUT}/units/dt_eggcatapult2.png', S); SPRITES['dt_eggcatapult2'] = fr

# ---------------------------------------------------------------- icons
def draw_II(im):
    d = ImageDraw.Draw(im)
    for x in (5, 9):
        d.rectangle([x - 1, 4, x + 2, 12], fill=(30, 22, 18, 255))
        d.rectangle([x, 5, x + 1, 11], fill=(250, 205, 50, 255))
        d.point((x, 5), fill=(255, 240, 150, 255))
    return im

def make_icon(name, frame):
    c = IC.C(IC.bg_dt); im = c.im
    f = frame.crop(frame.getbbox())
    k = min(56*IC.S/f.width, 40*IC.S/f.height)
    f = f.resize((max(1, int(f.width*k)), max(1, int(f.height*k))), Image.NEAREST)
    im.alpha_composite(f, ((im.width - f.width)//2, im.height - f.height - 2*IC.S))
    c.save(name)                                       # -> mk2/icons/<name>.png (frame + 64x48)
    p = f'{OUT}/icons/{name}.png'
    draw_II(Image.open(p).convert('RGBA')).save(p)

def make_icons():
    make_icon('dt_grenadier2', render(grenadier2_model(), facing_vec(22, 32), 64, cy=46))
    make_icon('dt_rocketrooster2', render(rocketrooster2_model(), facing_vec(22, 32), 64, cy=46))
    make_icon('dt_scooter2', render(scooter2(), facing_vec(20, 32), 96, cy=62))
    b = render(tractor2_body(), facing_vec(20, 32), 96, cy=62); b.alpha_composite(render(tractor2_turret(), facing_vec(20, 32), 96, cy=62))
    make_icon('dt_tractor2', b)
    make_icon('dt_chickcopter2', render(chickcopter2_body(), facing_vec(20, 32), 128, cy=82))
    make_icon('dt_eggcatapult2', render(trebuchet2(), facing_vec(20, 32), 96, cy=62))

# ---------------------------------------------------------------- preview
def cells(img, size):
    cols = img.width//size
    return lambda i: img.crop(((i % cols)*size, (i//cols)*size, (i % cols)*size + size, (i//cols)*size + size))

def preview():
    rows = [('dt_grenadier', 'dt_grenadier2', 32, lambda c: [c(i) for i in (1, 3, 5, 7)]),
            ('dt_rocketrooster', 'dt_rocketrooster2', 32, lambda c: [c(i) for i in (1, 3, 5, 7)]),
            ('dt_scooter', 'dt_scooter2', 48, lambda c: [c(i) for i in (4, 12, 20, 28)]),
            ('dt_tractor', 'dt_tractor2', 48, lambda c: [comp(c(i), c(32 + i)) for i in (4, 12, 20, 28)]),
            ('dt_chickcopter', 'dt_chickcopter2', 64, lambda c: [comp(c(i), c(32 + 16*2 + (i//4)*2)) for i in (4, 12, 20, 28)]),
            ('dt_eggcatapult', 'dt_eggcatapult2', 48, lambda c: [c(i) for i in (4, 12, 20, 28)])]
    def comp(a, b):
        a = a.copy(); a.alpha_composite(b); return a
    K = 3; cell = 64*K; gap = 8
    H = cell*len(rows)
    pv = Image.new('RGBA', (cell*8 + 32 + 2*(64*K + 8) + 8, H), (96, 150, 70, 255))
    for r, (base, new, size, pick) in enumerate(rows):
        b = Image.open(f'{BASE}/sprites/{base}.png').convert('RGBA'); n = Image.open(f'{OUT}/units/{new}.png').convert('RGBA')
        assert b.size == n.size, (base, b.size, n.size)
        x = 0
        for img in (b, n):
            for f in pick(cells(img, size)):
                g = f.resize((size*K, size*K), Image.NEAREST)
                pv.alpha_composite(g, (x + (cell - g.width)//2, r*cell + cell - g.height - 4*K))
                x += cell
            x += 16
        for nm in (base, new):
            ic = Image.open(f'{BASE}/icons/{nm}.png' if nm == base else f'{OUT}/icons/{nm}.png').convert('RGBA')
            pv.alpha_composite(ic.resize((64*K, 48*K), Image.NEAREST), (x, r*cell + 8)); x += 64*K + 8
    pv.convert('RGB').save('/tmp/mk2_dt_preview.png')

if __name__ == '__main__':
    make_all(); make_icons(); preview()
    for n, fr in SPRITES.items():
        im = Image.open(f'{OUT}/units/{n}.png'); print(n, im.size, im.text)
