"""Dance frames (dandinement) built from each unit's stand facings, plus the musical quake wave effect."""
import math
from PIL import Image
from PIL.PngImagePlugin import PngInfo
SRC = '/home/claude/coqconquer/mods/coqconquer/units/'
OUT = '/home/claude/art/dance/'

def frame(sheet, i):
    fw, fh = map(int, sheet.info['FrameSize'].split(','))
    cols = sheet.size[0] // fw
    return sheet.crop(((i % cols)*fw, (i//cols)*fh, (i % cols)*fw + fw, (i//cols)*fh + fh))

def save(frames, path):
    fw, fh = frames[0].size
    cols = min(len(frames), 16); rows = (len(frames) + cols - 1)//cols
    sh = Image.new('RGBA', (cols*fw, rows*fh), (0, 0, 0, 0))
    for i, f in enumerate(frames): sh.paste(f, ((i % cols)*fw, (i//cols)*fh))
    info = PngInfo(); info.add_text('FrameSize', f'{fw},{fh}'); info.add_text('FrameAmount', str(len(frames)))
    sh.save(path, pnginfo=info)

# (facing frame, lift px, sway shear, squash)
STEPS = [(4, 0, 0.0, 0.90), (3, 1, -0.10, 1.0), (3, 2, -0.16, 1.04), (4, 1, 0.0, 1.0),
         (4, 0, 0.0, 0.90), (5, 1, 0.10, 1.0), (5, 2, 0.16, 1.04), (4, 1, 0.0, 1.0)]

def dance(name):
    sheet = Image.open(SRC + name + '.png')
    out = []
    for fi, lift, sh, sq in STEPS:
        f = frame(sheet, fi)
        w, h = f.size
        bb = f.getbbox() or (0, 0, w, h)
        feet = bb[3]
        # squash/stretch around the feet, then shear (sway) around the feet, then lift (hop)
        g = f.resize((w, max(1, int(round(h*sq)))), Image.NEAREST)
        canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        canvas.paste(g, (0, int(round(feet - feet*sq))))
        canvas = canvas.transform((w, h), Image.AFFINE, (1, sh, -sh*feet, 0, 1, 0), Image.NEAREST)
        moved = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        moved.paste(canvas, (0, -lift))
        out.append(moved)
    save(out, OUT + name + '_dance.png')
    return out

prev = []
for n in ('dt_dongtaorhlelas', 'dt_chicken', 'dt_grenadier', 'dt_chick', 'dt_motherhen', 'dt_dragonrooster'):
    prev.append(dance(n))

# musical shock wave: an expanding ground ring with little music notes (frames for CreateEffect)
S = 96; N = 12
waves = []
for k in range(N):
    t = (k + 1)/N
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    px = im.load()
    rx = 6 + t*40; ry = rx*0.55; thick = 2.6 + 2*(1 - t)
    a0 = int(230*(1 - t)**0.8)
    for y in range(S):
        for x in range(S):
            dx = (x - S/2)/rx; dy = (y - S/2)/ry
            d = abs(math.hypot(dx, dy) - 1)*rx
            if d < thick:
                f = 1 - d/thick
                hue = (k/N + math.atan2(dy, dx)/(2*math.pi)) % 1
                r = int(255); g = int(150 + 90*math.sin(hue*6.28)); b = int(60 + 120*f)
                px[x, y] = (r, max(0, min(255, g)), max(0, min(255, b)), int(a0*f))
    # music notes riding the ring
    for j in range(4):
        ang = j*math.pi/2 + t*1.4
        nx = int(S/2 + rx*math.cos(ang)); ny = int(S/2 + ry*math.sin(ang) - 6*t)
        col = (255, 235, 120, a0)
        for yy in range(-2, 2):
            for xx in range(-2, 2):
                if xx*xx + yy*yy <= 4 and 0 <= nx + xx < S and 0 <= ny + yy < S: px[nx + xx, ny + yy] = col
        for yy in range(-8, 0):
            if 0 <= nx + 2 < S and 0 <= ny + yy < S: px[nx + 2, ny + yy] = col
        for xx in range(2, 6):
            if 0 <= nx + xx < S and 0 <= ny - 8 < S: px[nx + xx, ny - 8] = col
    waves.append(im)
save(waves, OUT + 'dt_wave.png')

# preview
pv = Image.new('RGBA', (8*48, 6*48 + 96), (80, 110, 60, 255))
for r, fr in enumerate(prev):
    for c, f in enumerate(fr):
        g = f.copy(); g.thumbnail((48, 48)); pv.alpha_composite(g, (c*48, r*48))
for c in range(0, 12, 3):
    pv.alpha_composite(waves[c], (c//3*96, 6*48))
pv.resize((pv.size[0]*2, pv.size[1]*2), Image.NEAREST).save('/tmp/dance_prev.png')
print('ok')
