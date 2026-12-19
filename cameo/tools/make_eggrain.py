#!/usr/bin/env python3
"""Pixel-art FX for the "Pluie d'oeufs" superweapon (Coq et Conquer).
Outputs to /home/claude/art/new17/fx/ : dt_eggbomb, dt_eggsplat_big, dt_eggsplat_small, dt_eggrain_icon.
Sheets: one row, frames left-to-right, tEXt keys FrameSize ("w,h") + FrameAmount (like dt_wave.png)."""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw
from PIL.PngImagePlugin import PngInfo

OUT = '/home/claude/art/new17/fx'
os.makedirs(OUT, exist_ok=True)
OUTLINE = (112, 84, 52)

def save_sheet(frames, name):
    w, h = frames[0].size
    sheet = Image.new('RGBA', (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * w, 0))
    meta = PngInfo()
    meta.add_text('FrameSize', f'{w},{h}')
    meta.add_text('FrameAmount', str(len(frames)))
    sheet.save(os.path.join(OUT, name), pnginfo=meta)

# ---------------------------------------------------------------- egg
def egg_sprite(W, H, ew, eh, angle, cx, cy):
    """Egg, pointy end up, rotated by angle degrees; returns RGBA image."""
    a = math.radians(angle)
    arr = np.zeros((H, W, 4), np.uint8)
    inside = np.zeros((H, W), bool)
    nxm = np.zeros((H, W)); vm = np.zeros((H, W))
    for y in range(H):
        for x in range(W):
            dx, dy = x + .5 - cx, y + .5 - cy
            u = dx * math.cos(a) + dy * math.sin(a)
            v = -dx * math.sin(a) + dy * math.cos(a)
            un, vn = u / (ew / 2), v / (eh / 2)
            if abs(vn) >= 1: continue
            hw = math.sqrt(1 - vn * vn) * (1 + .2 * vn)
            if abs(un) <= hw:
                inside[y, x] = True; nxm[y, x] = un / max(hw, .05); vm[y, x] = vn
    for y in range(H):
        for x in range(W):
            if not inside[y, x]: continue
            edge = any(not (0 <= x+i < W and 0 <= y+j < H) or not inside[y+j, x+i]
                       for i, j in ((1,0),(-1,0),(0,1),(0,-1)))
            if edge: c = OUTLINE
            else:
                nx, v = nxm[y, x], vm[y, x]
                s = nx * .7 + v * .3
                if (nx + .45) ** 2 / .06 + (v + .25) ** 2 / .09 < 1: c = (255, 255, 252)
                elif s > .62: c = (196, 172, 126)
                elif s > .25: c = (230, 212, 172)
                else: c = (255, 247, 224)
            arr[y, x] = (*c, 255)
    return Image.fromarray(arr, 'RGBA')

def make_eggbomb():
    frames = []
    for ang in (-8, -3, 3, 8):
        im = egg_sprite(20, 28, 14, 20, ang, 10, 16)
        d = ImageDraw.Draw(im)
        for x, y0, y1, c in ((5, 1, 5, (205, 222, 248, 230)), (10, 0, 3, (235, 244, 255, 235)), (15, 2, 6, (205, 222, 248, 230))):
            d.line([(x, y0), (x, y1)], fill=c)
        d.point((5, 1), fill=(150, 180, 220, 200)); d.point((15, 2), fill=(150, 180, 220, 200))
        frames.append(im)
    save_sheet(frames, 'dt_eggbomb.png')

# ---------------------------------------------------------------- splats
C_W = dict(base=(252, 250, 238), shade=(224, 218, 196), hi=(255, 255, 255))
C_S = dict(base=(244, 230, 196), shade=(208, 186, 142), hi=(255, 248, 226))
C_Y = dict(base=(255, 172, 22), shade=(216, 116, 8), hi=(255, 216, 64), spec=(255, 246, 170), out=(150, 72, 8))

def render(W, S, Y, alpha=1.0):
    h, w = W.shape
    U = W | S | Y
    out = np.zeros((h, w, 4), np.uint8)
    def g(m, x, y): return 0 <= x < w and 0 <= y < h and m[y, x]
    for y in range(h):
        for x in range(w):
            if not U[y, x]: continue
            if Y[y, x]:
                if not all(g(Y, x+i, y+j) for i, j in ((1,0),(-1,0),(0,1),(0,-1))): c = C_Y['out']
                elif not g(Y, x-1, y-1) or (not g(Y, x-2, y-2) and not g(Y, x+2, y+2) is False and False): c = C_Y['hi']
                elif not g(Y, x+1, y+1) or not g(Y, x, y+2): c = C_Y['shade']
                elif not g(Y, x-2, y-2) or not g(Y, x-1, y-2): c = C_Y['hi']
                else: c = C_Y['base']
                # tiny specular
                if g(Y, x-2, y-2) and g(Y, x-3, y-3) is False and g(Y,x+1,y+1) and g(Y,x,y) and not g(Y,x-1,y-1) is False: pass
            else:
                M = S if S[y, x] else W
                P = C_S if S[y, x] else C_W
                if not all(g(U, x+i, y+j) for i, j in ((1,0),(-1,0),(0,1),(0,-1))): c = OUTLINE
                elif not g(M, x-1, y-1) and not S[y, x]: c = P['hi']
                elif not g(M, x+1, y+1) or not g(M, x, y+2): c = P['shade']
                else: c = P['base']
            out[y, x] = (*c, int(255 * alpha))
    # specular dot on each yolk blob: top-left-most interior pixel of big yolk regions
    return out

def ell(m, cx, cy, rx, ry):
    h, w = m.shape
    for y in range(h):
        for x in range(w):
            if rx > 0 and ry > 0 and ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1: m[y, x] = True

def poly(m, pts):
    im = Image.fromarray(m.astype(np.uint8) * 255)
    ImageDraw.Draw(im).polygon(pts, fill=255)
    m[:] = np.array(im) > 0

def blob(m, cx, cy, rx, ry, rnd, n=28, wob=.14):
    p = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(n):
        t = 6.2832 * i / n
        r = 1 + wob * math.sin(3 * t + p[0]) + wob * .6 * math.sin(5 * t + p[1]) + wob * .5 * math.sin(2 * t + p[2])
        pts.append((cx + rx * r * math.cos(t), cy + ry * r * math.sin(t)))
    poly(m, pts)

def column(m, x0, y0, x1, y1, wb, wt, tip):
    poly(m, [(x0 - wb, y0), (x0 + wb, y0), (x1 + wt, y1), (x1 - wt, y1)])
    ell(m, x1, y1, tip, tip)

def splat_frames(seed, W, H, n, a, b, cx, cy, R, hmax, k, drop):
    """a: end of burst phase, b: end of splash phase (frames), k: size scale, drop: droplet px radius"""
    rnd = random.Random(seed)
    ncol = 7
    cols = [(-.8 + 1.6 * i / (ncol - 1) + rnd.uniform(-.08, .08), rnd.uniform(.6, 1.0)) for i in range(ncol)]
    shards = [(rnd.uniform(0, 6.28), rnd.uniform(.8, 1.2), rnd.uniform(3, 5) * max(k, .5) * 1.2) for _ in range(7)]
    drops = [(rnd.uniform(-1.1, 1.1), rnd.uniform(.5, 1.0), rnd.uniform(.8, 1.0)) for _ in range(9)]
    pw = [(rnd.uniform(0, 6.28)) for _ in range(3)]
    frames = []
    for f in range(n):
        Wm = np.zeros((H, W), bool); Sm = Wm.copy(); Ym = Wm.copy()
        if f < a:
            u = (f + 1) / a
            Rp = R * (.2 + .25 * u); h = hmax * .45 * u; yr = R * (.0 if f == 0 else .1 + .05 * f)
            shr = R * (.35 + .8 * u) ; ph = 'burst'
        elif f < b:
            u = (f - a) / max(1, b - a - 1)
            Rp = R * (.55 + .45 * u)
            h = hmax * math.sin(math.pi * (.25 + .75 * u))
            yr = R * (.3 + .06 * u); shr = R * 1.25 + R * .3 * u; ph = 'splash'
        else:
            u = (f - b) / max(1, n - b - 1)
            Rp = R * (1.0 + .06 * u); h = hmax * .18 * (1 - u) if f == b else 0
            yr = R * (.34 - .05 * u); shr = 0; ph = 'settle'
        # puddle
        blob(Wm, cx, cy, Rp, Rp * .46, random.Random(seed + 1), wob=.12 if ph != 'settle' else .16)
        # columns
        if h > 1:
            for xs, hv in cols:
                bx = cx + xs * Rp * .65; by = cy + abs(xs) * 1.5 * k + 2 * k
                hh = h * hv * (1 - .35 * abs(xs))
                column(Wm, bx, by, bx + xs * hh * .55, by - hh, max(1.4, 4.2 * k), max(.8, 2.2 * k), max(1.5, 3.2 * k))
        # droplets in air (ballistic)
        if ph != 'settle' or f == b:
            tt = (f + .5) / b
            for i, (dxs, spd, up) in enumerate(drops):
                x = cx + dxs * R * (.4 + 1.0 * tt) * spd * 1.1
                y = cy - hmax * 1.25 * up * spd * (1.6 * tt - 1.7 * tt * tt) - 2 * k
                if tt > 0.05 and y < cy + 1:
                    r = drop
                    ell(Wm, x, y, r, r) if i % 3 else ell(Ym, x, y, r * .9, r * .9)
        # yolk
        if yr > 0:
            yx = cx + .06 * R; yy = cy - .02 * R
            dome = 0 if ph == 'settle' else (.55 if ph == 'splash' else .3)
            ell(Ym, yx, yy, yr, yr * .55)
            if dome:
                ell(Ym, yx - .02 * R, yy - yr * dome * .8, yr * .78, yr * .62)
            if ph == 'splash':
                for dxs, dys, rr in ((-1.3, .25, .22), (1.5, .1, .17), (.6, .85, .15), (-.7, -.9, .13)):
                    ell(Ym, yx + dxs * yr, yy + dys * yr * .55, max(1, rr * yr), max(1, rr * yr * .6))
        # shell shards (cream)
        if ph in ('burst', 'splash') and shr:
            for ang, sp, sz in shards:
                x = cx + math.cos(ang) * shr * sp; y = cy - 6 * k - abs(math.sin(ang)) * shr * sp * .9 + (4 * k if ph == 'splash' else 0) * (u if ph == 'splash' else 0)
                s = sz * (1 if ph == 'burst' else .85)
                poly(Sm, [(x - s, y + s * .5), (x + s * .1, y - s), (x + s, y + s * .7)])
        if f == 0:   # whole egg, cracking, resting on a tiny puddle
            Sm[:] = False; Ym[:] = False
            ell(Wm, cx, cy, R * .3, R * .14)
        alpha = 1.0 if f < b else max(0.0, (n - 1 - f) / max(1, n - 1 - b))
        arr = render(Wm, Sm, Ym, alpha)
        im = Image.fromarray(arr, 'RGBA')
        if f == 0:
            ew, eh = 22 * k, 30 * k
            egg = egg_sprite(W, H, ew, eh, 0, cx, cy - eh / 2 - 1)
            ea = np.array(egg)
            zz = [(0, -.55), (1, -.4), (-1, -.25), (1, -.1), (-1, .05), (1, .2), (0, .3)]
            for dx, dv in zz:
                x = int(cx + dx * max(1, 2 * k)); y = int(cy - eh / 2 - 1 + dv * eh / 2)
                if ea[y, x, 3]: ea[y, x] = (*OUTLINE, 255)
            for dx, dv in ((-1, .05), (1, .2)):
                x = int(cx + dx * max(1, 2 * k)) + dx; y = int(cy - eh / 2 - 1 + dv * eh / 2)
                if ea[y, x, 3]: ea[y, x] = (*C_Y['base'], 255)
            im.alpha_composite(Image.fromarray(ea, 'RGBA'))
        arr = np.array(im)
        frames.append(Image.fromarray(arr, 'RGBA'))
    return frames

def make_splats():
    big = splat_frames(7, 64, 48, 14, 3, 8, 32, 35, 26, 31, 1.0, 3.2)
    save_sheet(big, 'dt_eggsplat_big.png')
    small = splat_frames(11, 24, 18, 10, 2, 6, 12, 13, 10, 8, .38, 1.4)
    save_sheet(small, 'dt_eggsplat_small.png')

# ---------------------------------------------------------------- icon
def make_icon():
    rnd = random.Random(5)
    W, H = 64, 48
    img = Image.new('RGBA', (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        c = (int(34 + 40 * t), int(44 + 50 * t), int(72 + 52 * t))
        for x in range(W): px[x, y] = (*c, 255)
    d = ImageDraw.Draw(img)
    # ground
    d.rectangle([0, 41, 63, 47], fill=(70, 110, 52, 255)); d.line([(0, 41), (63, 41)], fill=(104, 148, 70, 255))
    for x in range(1, 63, 3): d.point((x, 43 + (x % 2)), fill=(54, 90, 42, 255))
    # storm cloud
    cl = np.zeros((20, 64), bool)
    for cx, cy, r in ((10, 8, 6), (20, 6, 8), (32, 5, 9), (44, 6, 8), (54, 8, 6), (32, 9, 11), (18, 10, 8), (46, 10, 8)):
        ell(cl, cx, cy, r, r * .8)
    for y in range(20):
        for x in range(64):
            if not cl[y, x]: continue
            edge = y == 0 or x in (0, 63) or not (cl[y-1, x] and cl[y+1, x] if y < 19 else False) or not (cl[y, x-1] and cl[y, x+1])
            lowest = y + 2 >= 20 or not cl[y + 2, x] if y + 2 < 20 else True
            if edge: c = (30, 34, 46)
            elif lowest or not cl[y + 1, x + 1 if x < 63 else x]: c = (84, 92, 110)
            elif y + 1 < 20 and not cl[y - 3 if y >= 3 else 0, x]: c = (176, 184, 198)
            else: c = (126, 134, 152)
            px[x, y] = (*c, 255)
    # falling eggs with streaks
    for ex, ey, ang in ((9, 20, -6), (22, 27, 5), (35, 18, -3), (47, 25, 7), (57, 31, -5)):
        for k_, ln in enumerate((7, 5)):
            sx = ex - 2 + 4 * k_
            for j in range(ln):
                a = 235 - 25 * j
                px[sx, ey - 6 - j] = (205, 222, 248, 255) if j < ln - 1 else (130, 150, 190, 255)
        e = egg_sprite(12, 14, 9, 12, ang, 6, 7)
        img.alpha_composite(e, (ex - 6, ey - 7))
    # splat on the ground
    sp = np.zeros((10, 40), bool); yk = sp.copy(); sw = sp.copy()
    blob(sw, 20, 6, 16, 3.6, rnd, wob=.12); ell(sw, 8, 6, 3, 1.5); ell(sw, 33, 5.5, 3, 1.4)
    ell(yk, 21, 5.4, 5, 2.6); ell(yk, 21, 4.4, 3.6, 2.4)
    ell(sw, 13, 1.5, 1.2, 1.2); ell(sw, 29, 1.3, 1.2, 1.2); ell(yk, 24, 0.8, 1.1, 1.1)
    arr = render(sw, np.zeros_like(sw), yk)
    img.alpha_composite(Image.fromarray(arr, 'RGBA'), (12, 38))
    # 1px dark frame like other icons
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 63, 47], outline=(20, 16, 12, 255))
    img.save(os.path.join(OUT, 'dt_eggrain_icon.png'))

# ---------------------------------------------------------------- preview
def preview():
    from PIL import ImageFont
    rows = [('dt_eggbomb', 4), ('dt_eggsplat_big', 14), ('dt_eggsplat_small', 10), ('dt_eggrain_icon', 1)]
    font = ImageFont.load_default()
    ims = []
    for n, _ in rows:
        im = Image.open(os.path.join(OUT, n + '.png')).convert('RGBA')
        fw, fh = map(int, im.info['FrameSize'].split(',')) if 'FrameSize' in im.info else im.size
        ims.append((n, im, fw, fh))
    S = 4
    maxw = max(im.width for _, im, _, _ in ims) * S + 20 + 6 * 14
    toth = sum(fh * S + 26 for *_, fh in ims) + 10
    pv = Image.new('RGBA', (maxw, toth), (96, 128, 72, 255))
    d = ImageDraw.Draw(pv); y = 6
    for n, im, fw, fh in ims:
        d.text((6, y), f'{n}  ({im.width // fw} x {fw}x{fh})', fill=(255, 255, 255, 255), font=font); y += 14
        for i in range(im.width // fw):
            fr = im.crop((i * fw, 0, (i + 1) * fw, fh)).resize((fw * S, fh * S), Image.NEAREST)
            pv.alpha_composite(fr, (6 + i * (fw * S + 4), y))
        y += fh * S + 12
    pv.convert('RGB').save('/tmp/eggrain_preview.png')

if __name__ == '__main__':
    make_eggbomb(); make_splats(); make_icon(); preview()
    print('done')
