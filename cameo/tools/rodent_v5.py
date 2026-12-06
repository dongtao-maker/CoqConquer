"""v5 rodent buildings: Grand Sapin (deployed MCV), better Grand Chene, Grande roue a ecureuils."""
import sys, math, random
sys.path.insert(0, '/home/claude/art')
from buildings import *
from vehicles import cone, FIR, FIRL, FIRD, flying_squirrel
from sprite3d import shade

LEAFD = C(70, 112, 42); LEAFX = C(150, 185, 85); TRUNK = C(112, 76, 44); TRUNKD = C(84, 56, 32)


def cone_xy(x, y, z0, h, r, col, n=14, rot=0.0):
    f, l, u = P_(x, y, z0)
    return cone(f, l, u, h, r, col, n=n, rot=rot)


def roots(x, y, z, n, length, w, col, seed=0):
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        a = k*2*math.pi/n + rnd.uniform(-0.3, 0.3)
        L = length*rnd.uniform(0.75, 1.15)
        mid = (x + math.cos(a)*L*0.5, y + math.sin(a)*L*0.5*0.8, z*0.45)
        end = (x + math.cos(a)*L, y + math.sin(a)*L*0.8, 0.5)
        out += [limb((x, y, z), mid, w, col), limb(mid, end, w*0.6, shade(col, 0.9))]
    return out


def squirrel_at(x, y, z, s=0.45, legphase=0.0):
    return shift(scale_parts(squirrel_parts(legphase=legphase), s), *P_(x, y, z))


# ------------------------------------------------------------------ Grand Sapin (3x3)
def rd_fact():
    """The rolling fir, rooted for good: an immense fir tree on a mossy root mound."""
    p = pad(34, 32, SOIL, seed=301)
    p += mound(0, 2, 22, 18, 7, C(110, 84, 52), seed=302, tufts=True)
    p += roots(0, 2, 9, 7, 24, 3.2, TRUNK, seed=303)
    p += [limb((0, 2, 4), (0, 2, 26), 7.0, TRUNK), limb((0, 2, 20), (0, 2, 40), 5.0, TRUNKD)]
    p += [disc(0, -5, 3.6, 4.6, DARK, layer=2, z=9, seed=304), box(0, -5.6, 3.6, 4.4, 0.3, 1.6, WOODL)]                       # door in the trunk
    p += [box(0, -5.8, 16.5, 3.4, 0.3, 1.4, team())]                                  # team banner over it
    tiers = ((21, 11, 30, FIRD), (29, 11, 25.5, FIR), (37, 10.5, 21, FIRL), (45, 10, 17, FIR),
             (52.5, 9.5, 13, FIRL), (59.5, 9, 9.5, FIR), (66, 8.5, 6, FIRL), (71.5, 7, 3.2, FIR))
    for i, (z, h, r, col) in enumerate(tiers):
        p += cone_xy(0, 2, z, h, r, col, n=16, rot=i*0.21)
        nb = max(8, int(r*1.1))
        for k in range(nb):                                   # drooping bough tips: a scalloped edge per tier
            a = k*2*math.pi/nb + i*0.3
            if math.sin(a) > 0.35: continue                   # back side is hidden anyway
            p.append(sph(r*0.93*math.cos(a), 2 + r*0.93*math.sin(a)*0.8, z + 0.8, min(3.2, 1.2 + r*0.08), shade(FIRD, 0.85 + 0.1*(k % 2))))
    p += [sph(0, 2, 79, 2.2, GOLD)]                                                   # star on top
    rnd = random.Random(305)
    for z, r in ((22, 27), (30, 23), (38, 19), (46, 15), (54, 11)):                    # pine cones
        for k in range(3):
            a = rnd.uniform(-2.6, -0.5)
            p.append(sph(r*math.cos(a), 2 + r*math.sin(a)*0.8, z, 1.5, C(140, 90, 45)))
    p += squirrel_at(-12, -16, 1, 0.55) + squirrel_at(9, -14, 1, 0.5, 1.2) + squirrel_at(-20, -14, 23, 0.45, 2.1)
    for k in range(6): p.append(sph(-30 + k*4.5, -25 + (k % 2)*2, 1.4, 1.9, ROCK))
    p += bflag(27, -20, 2, 24)
    return p


# ------------------------------------------------------------------ Grand Chene (2x2)
def rd_oak(active=0.0, glide=None):
    """Great oak: gnarled trunk, wide crown, a landing deck for flying squirrels."""
    p = pad(24, 23, SOIL, seed=311)
    p += roots(-2, 4, 8, 6, 16, 2.6, TRUNK, seed=312)
    p += [limb((-2, 4, 2), (-1, 5, 18), 6.0, TRUNK)]
    p += [limb((-1, 5, 16), (-12, 2, 27), 3.4, TRUNK), limb((-1, 5, 16), (10, 3, 26), 3.4, TRUNK),
          limb((-1, 5, 17), (1, 12, 30), 3.0, TRUNKD), limb((-1, 5, 17), (-3, 0, 31), 2.6, TRUNKD)]
    p += [disc(-2, -1.6, 2.6, 3.4, DARK, layer=2, z=7, seed=313)]                       # hollow / door
    rnd = random.Random(314)
    blobs = [(-12, 3, 30, 9), (10, 3, 29, 9), (0, 10, 34, 10), (-2, 0, 36, 9), (-8, 10, 38, 8),
             (8, 10, 37, 8), (0, 4, 42, 8), (-16, 8, 26, 6), (16, 8, 26, 6), (-6, -2, 30, 7), (6, -2, 31, 7)]
    sway = 0.6*math.sin(active*2*math.pi)
    blobs = [(x*1.2, y*1.1, z + 2, r*1.15) for (x, y, z, r) in blobs]
    for k, (x, y, z, r) in enumerate(blobs):
        col = (LEAFD, LEAF, LEAFL)[k % 3]
        p.append(sph(x + sway*(z - 26)/16, y, z, r, col))
        for j in range(2):
            a = rnd.uniform(0, 2*math.pi)
            p.append(sph(x + math.cos(a)*r*0.6 + sway, y + math.sin(a)*r*0.4, z + r*0.55, r*0.42, LEAFX, hl=False))
    for k in range(7):                                                                  # acorns in the crown
        a = rnd.uniform(-2.8, -0.3)
        p.append(sph(12*math.cos(a), 4 + 8*math.sin(a), 27 + rnd.uniform(0, 10), 1.1, C(170, 120, 55)))
    # landing deck on the right branch
    p += [box(13, 0, 22.5, 6.5, 4.5, 0.7, WOODL), limb((10, 3, 21), (13, 1, 22), 1.4, TRUNKD)]
    p += [limb((19, -4, 22.5), (19, -4, 26), 0.7, WOODD), limb((7, -4, 22.5), (7, -4, 26), 0.7, WOODD),
          limb((7, -4, 26), (19, -4, 26), 0.6, WOODD)]
    p += [box(13, -4.5, 24.2, 2.4, 0.2, 1.0, team())]
    p += squirrel_at(15, 1, 23.2, 0.42)
    if glide is not None:                                                               # a flying squirrel taking off
        gx, gz = glide
        p += shift(scale_parts(flying_squirrel(u=0), 0.55), *P_(gx, -10, gz))
    p += [sph(-16, -16, 1.2, 1.8, ROCK), sph(-12, -18, 1.0, 1.4, ROCK)]
    p += bflag(17, -17, 0, 14)
    return p


# ------------------------------------------------------------------ Grande roue a ecureuils (3x2)
def rd_bigpowr(rot=0.0):
    """Giant squirrel wheel in a timber frame, belted to a dynamo shed, acorn store beside it."""
    p = pad(36, 23, SOIL, seed=321)
    pass
    wx, wy, wz, R = -8, -8, 23, 19
    for y in (-6, 6):                                                                   # A-frames on both sides
        p += [limb((wx - 13, wy + y, 0), (wx, wy + y, wz), 2.4, BARK), limb((wx + 13, wy + y, 0), (wx, wy + y, wz), 2.4, BARK)]
    p += [limb((wx, -7, wz), (wx, 7, wz), 1.6, WOODD)]                                  # axle
    p += [poly([(wx + R*math.cos(k*math.pi/16), wy + 5.6, wz + R*math.sin(k*math.pi/16)) for k in range(32)],
               C(78, 56, 34), ol=True, shade_n=False)]                                   # dark inside of the drum
    p += wheel_xz(wx, wy + 5, wz, R, WOODD, n=34, rad=1.3, rot=rot, spokes=3)          # back rim
    for k in range(18):                                                                 # treads between the rims
        a = rot + k*2*math.pi/18
        cx, cz = wx + R*math.cos(a), wz + R*math.sin(a)
        p.append(limb((cx, wy - 5, cz), (cx, wy + 5, cz), 1.0, WOODL))
    phase = rot*6
    for k, dx in enumerate((-5, 4)):                                                    # squirrels running inside
        p += squirrel_at(wx + dx, wy, wz - R + 2.0, 0.8, legphase=phase + k*1.7)
    rim = wheel_xz(wx, wy - 5, wz, R, WOOD, n=34, rad=1.5, rot=rot, spokes=0)          # front rim (open: we see inside)
    p += rim[:-1]
    # dynamo shed with a belt from the axle
    p += [box(22, 6, 7, 9, 8, 7, WOOD)] + gable(22, 6, 14, 9, 8, 9, BARK, ridge='x')
    p += [limb((wx, -7.5, wz), (17, -3.5, 10), 0.8, DARK), limb((wx, -7.5, wz - 1.6), (17, -3.5, 8.4), 0.8, DARK)]
    p += wheel_xz(17, -3.5, 9, 3.2, STEEL, n=10, rad=0.9, rot=rot*5, spokes=2)
    p += [box(22, -2.2, 4.5, 3.0, 0.3, 4.0, C(110, 70, 40)), box(27, -2.3, 10, 2.2, 0.2, 1.0, team())]
    p += [sph(27.5, -2.5, 15, 1.1, C(255, 230, 90), hl=False)]                          # little lamp: it makes power!
    for k in range(10):                                                                 # acorn store
        p.append(sph(28 + (k % 4)*2.6 - 3, -16 + (k // 4)*2.4, 1.5 + (k // 4)*1.6, 1.9, C(175, 115, 50)))
    p += bflag(-30, -16, 0, 22)
    return p
