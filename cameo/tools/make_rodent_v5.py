"""Bake the v5 rodent buildings into the game repo: PNG sheets, sequences, icons."""
import sys, math, re
sys.path.insert(0, '/home/claude/art')
from rodent_v5 import *
from PIL import Image
from PIL.PngImagePlugin import PngInfo
import icons as IC

REPO = '/home/claude/coqconquer/mods/coqconquer'
SEQ = REPO + '/sequences/buildings.yaml'


def measure_E(fn, W, H, Emax=120):
    im = render_building(fn(), W, H, Emax)
    bb = im.getbbox()
    top = bb[1] if bb else Emax
    E = max(4, Emax - top + 2)
    return E + (E % 2)


def bake(frames, W, H, E, name):
    sheet = Image.new('RGBA', (W*len(frames), H + E), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i*W, 0))
    info = PngInfo(); info.add_text('FrameSize', f'{W},{H + E}'); info.add_text('FrameAmount', str(len(frames)))
    sheet.save(f'{REPO}/buildings/{name}.png', pnginfo=info)


def make(fn, W, H, E, n=10):
    return [render_building(fn(), W, H, E, squash=max(0.08, (k+1)/n)) for k in range(n)]


def bib(n):
    return (f"\tbib:\n\t\tFilename: bib{n}.tem\n\t\tTilesetFilenames:\n\t\t\tSNOW: bib{n}.sno\n\t\t\tDESERT: bib{n}.des\n"
            "\t\tLength: *\n\t\tOffset: 0,0\n")


def make_icon(name, frame):
    c = IC.C(IC.bg_rd)
    im = c.im
    bb = frame.getbbox(); f = frame.crop(bb)
    k = min(56*IC.S/f.width, 42*IC.S/f.height)
    f = f.resize((max(1, int(f.width*k)), max(1, int(f.height*k))), Image.NEAREST)
    im.alpha_composite(f, ((im.width - f.width)//2, im.height - f.height - 2*IC.S))
    c.save(name)
    Image.open(f'{IC.OUT}/{name}.png').save(f'{REPO}/icons/{name}.png')


blocks = {}

# --- Grand Sapin (deployed rolling fir), 3x3
W, H = 72, 72; E = measure_E(rd_fact, W, H)
idle = render_building(rd_fact(), W, H, E); dmg = render_building(rd_fact(), W, H, E, damaged=True)
mk = make(rd_fact, W, H, E)
bake([idle, dmg] + mk, W, H, E, 'rd_fact')
blocks['rd_fact'] = (f"rd_fact:\n\tDefaults:\n\t\tFilename: coqconquer|buildings/rd_fact.png\n\t\tOffset: 0,{-E//2}\n"
                     "\tidle:\n\tdamaged-idle:\n\t\tStart: 1\n\tdead:\n\t\tStart: 1\n\t\tTick: 800\n"
                     f"\tmake:\n\t\tStart: 2\n\t\tLength: {len(mk)}\n\tbuild:\n\t\tStart: 0\n\tdamaged-build:\n\t\tStart: 1\n"
                     + bib(2) + "\ticon:\n\t\tFilename: coqconquer|icons/rd_mcv.png\n\t\tOffset: 0,0\n")
print('rd_fact', W, H, E)

# --- Grand Chene, 2x2 (helipad: active = a flying squirrel gliding off the deck)
W, H = 48, 48; E = measure_E(lambda: rd_oak(glide=(26, 34)), W, H)
idle = render_building(rd_oak(), W, H, E); dmg = render_building(rd_oak(), W, H, E, damaged=True)
mk = make(rd_oak, W, H, E)
glide = [(16 + k*2.2, 26 + k*1.4) for k in range(6)]
act = [render_building(rd_oak(active=k/6, glide=g), W, H, E) for k, g in enumerate(glide)]
actd = [render_building(rd_oak(active=k/6, glide=g), W, H, E, damaged=True) for k, g in enumerate(glide)]
frames = [idle, dmg] + mk + act + actd
bake(frames, W, H, E, 'rd_oak')
a0 = 2 + len(mk)
blocks['rd_oak'] = (f"rd_oak:\n\tDefaults:\n\t\tFilename: coqconquer|buildings/rd_oak.png\n\t\tOffset: 0,{-E//2}\n"
                    "\tidle:\n\tdamaged-idle:\n\t\tStart: 1\n\tdead:\n\t\tStart: 1\n\t\tTick: 800\n"
                    f"\tmake:\n\t\tStart: 2\n\t\tLength: {len(mk)}\n"
                    f"\tactive:\n\t\tStart: {a0}\n\t\tLength: 6\n\t\tTick: 100\n"
                    f"\tdamaged-active:\n\t\tStart: {a0 + 6}\n\t\tLength: 6\n\t\tTick: 100\n"
                    + bib(3) + "\ticon:\n\t\tFilename: coqconquer|icons/rd_oak.png\n\t\tOffset: 0,0\n")
make_icon('rd_oak', render_building(rd_oak(), W, H, E))
print('rd_oak', W, H, E)

# --- Grande roue a ecureuils, 3x2, spinning
W, H = 72, 48; E = measure_E(rd_bigpowr, W, H)
idle = [render_building(rd_bigpowr(rot=k*math.pi/32), W, H, E) for k in range(8)]
dmgs = [render_building(rd_bigpowr(rot=k*math.pi/32), W, H, E, damaged=True) for k in range(8)]
mk = make(rd_bigpowr, W, H, E)
bake(idle + dmgs + mk, W, H, E, 'rd_bigpowr')
blocks['rd_bigpowr'] = (f"rd_bigpowr:\n\tDefaults:\n\t\tFilename: coqconquer|buildings/rd_bigpowr.png\n\t\tOffset: 0,{-E//2}\n"
                        "\tidle:\n\t\tLength: 8\n\t\tTick: 90\n\tdamaged-idle:\n\t\tStart: 8\n\t\tLength: 8\n\t\tTick: 160\n"
                        f"\tdead:\n\t\tStart: 8\n\t\tTick: 800\n\tmake:\n\t\tStart: 16\n\t\tLength: {len(mk)}\n"
                        + bib(2) + "\ticon:\n\t\tFilename: coqconquer|icons/rd_bigpowr.png\n\t\tOffset: 0,0\n")
make_icon('rd_bigpowr', idle[0])
print('rd_bigpowr', W, H, E)

s = open(SEQ, encoding='utf-8').read()
for name, blk in blocks.items():
    m = re.search(r'^' + name + r':\n(?:\t.*\n)+', s, flags=re.M)
    if m:
        s = s[:m.start()] + blk + s[m.end():]
    else:
        i = s.index('rd_powr:\n'); j = s.find('\n\n', i) + 2
        s = s[:j] + blk + '\n' + s[j:]
open(SEQ, 'w', encoding='utf-8').write(s)

# preview
pv = Image.new('RGBA', (560, 260), (110, 150, 80, 255)); x = 8
for n in ('rd_fact', 'rd_oak', 'rd_bigpowr'):
    im = Image.open(f'{REPO}/buildings/{n}.png'); fw, fh = map(int, im.info['FrameSize'].split(','))
    f = im.crop((0, 0, fw, fh)).resize((fw*2, fh*2), Image.NEAREST); pv.alpha_composite(f, (x, 250 - fh*2)); x += fw*2 + 12
for i, n in enumerate(('rd_oak', 'rd_bigpowr')):
    pv.alpha_composite(Image.open(f'{REPO}/icons/{n}.png'), (420 + (i % 2)*68, 8))
pv.save('/home/claude/art/apercu_rongeurs_v5.png')
