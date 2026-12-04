# Measure what each of our actors really looks like on screen (Scale 2, 48 px cells) and
# derive Selectable Bounds / DecorationBounds (WDist: 1024 per 48 px) that hug the sprite.
import sys, re, os
sys.path.insert(0, '/home/claude/tools')
from miniyaml import parse
from PIL import Image
import numpy as np

PACK = '/home/claude/cameo-port/CoqConquer'
seqs = {k: (v, ch) for k, v, ch in parse(PACK + '/yaml/sequences.yaml')}


def kids(ch):
    return {k: (v, c) for k, v, c in ch}


def seq_info(image, name):
    if image not in seqs:
        return None
    top = kids(seqs[image][1])
    d = kids(top.get('Defaults', ('', []))[1])
    s = top.get(name)
    if s is None:
        return None
    s = kids(s[1])
    get = lambda k, dv=None: (s.get(k) or d.get(k) or (dv, None))[0]
    fn = get('Filename')
    if not fn or not fn.startswith('coq_sprites|'):
        return None
    start = int(get('Start', '0'))
    length = get('Length', '1')
    facings = abs(int(get('Facings', '1')))
    off = [float(x) for x in get('Offset', '0,0').split(',')][:2]
    scale = float(get('Scale', '1'))
    return fn.split('|')[1], start, length, facings, off, scale


def measure(image, seqnames):
    for sn in seqnames:
        si = seq_info(image, sn)
        if si:
            break
    else:
        return None
    fn, start, length, facings, off, scale = si
    im = Image.open(PACK + '/files/sprites/' + fn)
    fw, fh = map(int, im.info['FrameSize'].split(','))
    amount = int(im.info['FrameAmount'])
    if length == '*':
        length = amount - start
    n = int(length) * facings
    a = np.array(im.convert('RGBA'))[:, :, 3]
    cols = im.size[0] // fw
    x0 = y0 = 1e9
    x1 = y1 = -1e9
    for i in range(start, min(start + n, amount)):
        r, c = divmod(i, cols)
        fr = a[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw]
        yy, xx = np.nonzero(fr > 16)
        if len(xx) == 0:
            continue
        x0 = min(x0, xx.min()); x1 = max(x1, xx.max() + 1)
        y0 = min(y0, yy.min()); y1 = max(y1, yy.max() + 1)
    if x0 > x1:
        return None
    # pixels relative to the frame centre, plus the sequence offset, times the scale
    cx = ((x0 + x1) / 2 - fw / 2 + off[0]) * scale
    cy = ((y0 + y1) / 2 - fh / 2 + off[1]) * scale
    w = (x1 - x0) * scale
    h = (y1 - y0) * scale
    k = 1024 / 48
    return [int(round(w * k)), int(round(h * k)), int(round(cx * k)), int(round(cy * k))]


if __name__ == '__main__':
    from cameolint import manifest_lists, load_merged, resolve_actor
    rules, _ = load_merged(manifest_lists([])['Rules'])
    c = {}; e = []
    names = [k for k in rules.children if re.match(r'^(dt|rd)_', k)]
    out = {}
    for a in sorted(names):
        r = resolve_actor(a, rules, c, e)
        if 'Selectable' not in r.children:
            continue
        img = a
        rs = r.children.get('RenderSprites')
        if rs and 'Image' in rs.children:
            img = rs.children['Image'].value
        isinf = 'WithInfantryBody' in r.children
        isbld = 'Building' in r.children
        m = measure(img, ['stand', 'idle'] if isinf else ['idle', 'stand'])
        sel = r.children['Selectable']
        cur = sel.children['Bounds'].value if 'Bounds' in sel.children else '-'
        dec = sel.children['DecorationBounds'].value if 'DecorationBounds' in sel.children else '-'
        print('%-22s %-8s cur=%-22s dec=%-22s measured=%s' % (a, 'bld' if isbld else ('inf' if isinf else 'unit'), cur, dec, m))
        out[a] = (m, isbld, isinf)
    import json
    json.dump(out, open('/tmp/bounds.json', 'w'))
