"""Builds the swimming koi (assets/koi-white.webp, koi-black.webp and koi-ink.webp) from Naomi's Procreate file.

    python3 tools/make_koi.py "Koi fish.procreate"        (needs numpy, pillow, lz4)

Her drawing is head-up on a 2000 x 3000 canvas, with lines / red / white on separate layers. This reads the layers,
turns the head to the right, converts the colours from Display P3 to sRGB, sorts everything into moving parts
(tail, side fins, small fin, body, back fin, whiskers), completes the body where the back fin hides it, and packs the
parts into one picture per fish. The dark fish comes in two versions, so it reads on both backgrounds:
  black = for the light About section: black body, white spots, every line red
  ink   = for the black sections: white head, white-to-grey body, black patches, every line white
The part boxes printed at the end are the ones in KOI_PARTS in index.html. Her source file stays out of this public repo.
"""
import sys, os, struct, zipfile, plistlib
import numpy as np, lz4.block
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, T = 2000, 3000, 256
SCALE = .35
INK = (13, 13, 15)          # the black fish's body, and the ink fish's patches
RED = (226, 30, 34)         # the black fish's lines
LINE = (250, 248, 245)      # the ink fish's lines
SPOTS = (252, 247, 244)     # the black fish's spots

def unpack(b, n):           # Apple's lz4 framing
    out, i = b'', 0
    while b[i:i+4] != b'bv4$':
        if b[i:i+4] == b'bv41':
            u, c = struct.unpack('<II', b[i+4:i+12]); out += lz4.block.decompress(b[i+12:i+12+c], uncompressed_size=u, dict=out[-65536:]); i += 12 + c
        else:
            u, = struct.unpack('<I', b[i+4:i+8]); out += b[i+8:i+8+u]; i += 8 + u
    assert len(out) == n
    return out

def to_srgb(rgb):
    M = np.array([[1.2249401, -.2249404, 0], [-.0420569, 1.0420571, 0], [-.0196376, -.0786361, 1.0982735]])
    c = rgb / 255.; l = np.clip(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ M.T, 0, 1)
    return (np.where(l <= .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055) * 255).round()

def read(path):
    z = zipfile.ZipFile(path); p = plistlib.loads(z.read('Document.archive')); O = p['$objects']; root = O[p['$top']['root'].data]; out = {}
    for u in O[root['layers'].data]['NS.objects']:
        o = O[u.data]; uid = O[o['UUID'].data]; a = np.zeros((H, W, 4), np.uint8)
        if o['hidden']: continue
        for n in z.namelist():
            if n.startswith(uid + '/'):
                c, q = map(int, n.split('/')[1].split('.')[0].split('~')); w, h = min(T, W - c*T), min(T, H - q*T)
                a[q*T:q*T+h, c*T:c*T+w] = np.frombuffer(unpack(z.read(n), w*h*4), np.uint8).reshape(h, w, 4)
        f = a.astype(float); al = f[..., 3:4]; rgb = np.where(al > 0, np.minimum(255, f[..., :3] * 255 / np.maximum(al, 1)), 0)
        a = np.dstack([to_srgb(rgb), al]).astype(np.uint8)
        out[O[o['name'].data].strip()] = np.rot90(np.flipud(a), -1).copy()      # upright, then head to the right
    return out

L = read(sys.argv[1]); order = list(L); hh, ww = W, H
yy, xx = np.mgrid[0:hh, 0:ww]
def poly(pts):
    m = Image.new('L', (ww, hh), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(3))) / 255.
WHITE = {'Layer 24', 'White Left Fin', 'White Right Small Fin', 'Top Flowy Fin White', 'White Tail', 'White Body'}

# the body's own shape where the back fin covers it, and the line below which the back fin's white really is body
under = poly([(1000, 962), (1100, 955), (1300, 925), (1400, 878), (1510, 842), (1650, 835), (2000, 860), (2000, 940), (1500, 1000), (1000, 1030)])
finOnly = 1 - poly([(700, 985), (850, 975), (1000, 945), (1150, 938), (1300, 953), (1400, 940), (1470, 925), (2000, 921), (2000, 1100), (700, 1100)])

whU = (xx > 2495) & (yy < 842) & ~((xx < 2532) & (yy > 782)) & ~((xx < 2562) & (yy > 800))
whD = (xx > 2532) & (yy > 1030)
back = np.maximum(L['Top Flowy Fin White'][..., 3] / 255. * finOnly, L['Top Flowy Fine Red'][..., 3] / 255.) > .05
zone = {
    'finL': (yy < 748) & (xx > 1570) & (xx < 2062), 'finR': (yy > 1106) & (xx > 1610) & (xx < 2080), 'small': (yy > 1066) & (xx > 955) & (xx < 1600),
}
zone['tail'] = (xx < 940) & ~((xx > 770) & (yy < 955))
zone['back'] = back & (xx > 770) & (xx < 1970) & ~zone['tail'] & ~zone['finL']
zone['body'] = ~(zone['finL'] | zone['finR'] | zone['small'] | zone['tail'] | zone['back'])
OWN = {
    'tail': ['Tail Lines', 'Tail Red', 'White Tail'], 'finL': ['Left Fin Lines', 'Left Fine Red', 'White Left Fin'],
    'finR': ['Right Fin Lines', 'Right Fine Red', 'Layer 24'], 'small': ['Right Tiny Fin', 'Right Tiny Fin Red', 'White Right Small Fin'],
    'back': ['Top Flowy Fin Lines', 'Top Flowy Fine Red', 'Top Flowy Fin White'],
    'body': ['Body Spot Lines', 'Body', 'Body Red', 'Red Spots', 'Red Eyes', 'White Eyes', 'White Body'],
}
LINES = {'Body Spot Lines', 'Right Tiny Fin', 'Left Fin Lines', 'Right Fin Lines', 'Top Flowy Fin Lines', 'Tail Lines', 'Body'}
def blur(m, r): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) / 255.
# the one big patch that is painted into the 'Body Red' line layer: solid paint, not lines
patch = np.clip((blur(L['Body Red'][..., 3] > 170, 9) - .62) * 8, 0, 1); patch = blur(np.asarray(Image.fromarray((patch * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) / 255., 2) * (xx > 2150) * (xx < 2520)
# ink fish: white at the head, greyer towards the tail, a little brushy
fade = np.clip((2420 - xx) / 1100., 0, 1); fade = fade * fade * (3 - 2 * fade)
rough = np.asarray(Image.fromarray((np.random.default_rng(7).random((hh // 6 + 1, ww // 90 + 1)) * 255).astype(np.uint8)).resize((ww, hh), Image.BICUBIC)) / 255.
shade = 246 - fade * 118 + (rough - .5) * 34 * (.25 + fade)
def grey(v): return np.dstack([v * 1.0, v * .995, v * .985]).clip(0, 255)

# how far a point is along its fin: 0 where the fin leaves the body, 1 at the tip. The dark koi's fins melt away towards the tip
def soft(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
tip = {'finL': np.hypot(xx - 1960, yy - 752) / 640, 'finR': np.hypot(xx - 1985, yy - 1098) / 640, 'small': (1580 - xx) / 600., 'back': (1650 - xx) / 860., 'tail': np.hypot(xx - 940, yy - 1010) / 860}
def melt(k, n):
    if k == 'body': return soft((xx - 830) / 120.)       # no hard end under the tail
    if k not in tip: return 1
    line = n in LINES; f = 1 - (.72 if line else .97) * soft((tip[k] - (.35 if line else .12)) / (.65 if line else .8))
    return f * (soft((1040 - xx) / 90.) if k == 'tail' else 1)      # and the tail eases into the body
def layer(n, k, skin):
    a = L[n].copy().astype(float); al = a[..., 3]
    if n in ('Top Flowy Fine Red Shading', 'Red Outline Overall'): al = al * zone[k]
    if k in ('body', 'small'): al = al * (yy < 1240)       # stray marks
    if k == 'tail': al = al * (xx < 1040)                  # a stray speck further up
    if n == 'Top Flowy Fin White': al = al * finOnly
    if n == 'Body': al = al * ~(whU | whD)
    if skin == 'black':
        if n in WHITE: a[..., :3] = INK
        elif n in LINES: a[..., :3] = RED
        elif n == 'Red Spots': a[..., :3] = SPOTS          # white spots, with their red outlines
        elif n in ('Body Red', 'Red Outline Overall'): a[..., :3] = np.where(patch[..., None] > .5, np.array(SPOTS, float), a[..., :3]); al = np.maximum(al * (1 - patch) * (.75 if k == 'body' else .6), patch * 255 if k == 'body' else 0)
        elif n not in ('Red Eyes', 'White Eyes'): al = al * .6
    if skin == 'ink':
        if n in WHITE:
            if k == 'body': a[..., :3] = grey(shade)
            elif k == 'back': a[..., :3] = grey(shade * .8); al = al * .62
            else: a[..., :3] = grey(np.full((hh, ww), 118.)); al = al * .5     # dusky see-through fins, so the white lines stand out
        elif n == 'Red Spots': a[..., :3] = INK
        elif n in LINES: a[..., :3] = LINE if n != 'Body Spot Lines' else INK
        elif n in ('Body Red', 'Red Outline Overall') and k == 'body':
            a[..., :3] = np.where(patch[..., None] > .5, np.array(INK, float), np.array((70, 70, 72), float)); al = np.maximum(al * .5 * (1 - patch), patch * 255)
        elif n in ('Red Eyes', 'White Eyes'): a[..., :3] = INK
        else: a[..., :3] = LINE; al = al * .45
    if skin != 'white': al = al * melt(k, n)
    a[..., 3] = al
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8))
def part(k, skin):
    im = Image.new('RGBA', (ww, hh))
    if k in ('whU', 'whD'):
        a = L['Body'].copy(); a[..., 3] = a[..., 3] * (whU if k == 'whU' else whD)
        if skin != 'white': a[..., :3] = RED if skin == 'black' else LINE
        return Image.fromarray(a)
    if k == 'body':
        f = np.zeros((hh, ww, 4)); f[..., :3] = {'white': (255, 236, 237), 'black': INK}.get(skin, 0) if skin != 'ink' else grey(shade); f[..., 3] = under * 255
        im.alpha_composite(Image.fromarray(f.astype(np.uint8)))
    for n in reversed(order):
        if n in OWN[k] or n in ('Top Flowy Fine Red Shading', 'Red Outline Overall'): im.alpha_composite(layer(n, k, skin))
    return im
AT = (1024, 512); SPOT = {'body': (2, 2), 'back': (2, 176), 'tail': (2, 300), 'finL': (668, 2), 'finR': (668, 230), 'small': (432, 176), 'whU': (432, 256), 'whD': (482, 256)}   # where each part sits in the picture
place = {}; atlas = {}
for skin in ('white', 'black', 'ink'):
    A = Image.new('RGBA', AT)
    for k in ['body', 'finL', 'back', 'tail', 'finR', 'small', 'whU', 'whD']:
        im = part(k, skin)
        if skin == 'white':
            m = np.asarray(im)[..., 3] > 6; ys, xs = np.nonzero(m); place[k] = [xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7]
        b = place[k]; c = im.crop(b); pm = np.asarray(c).astype(float); pm[..., :3] *= pm[..., 3:] / 255.       # shrink in premultiplied colour: no dark or light fringe
        w, h = round(c.width * SCALE), round(c.height * SCALE)
        ch = np.dstack([np.asarray(Image.fromarray(pm[..., i].astype(np.float32), 'F').resize((w, h), Image.LANCZOS)) for i in range(4)]).clip(0, 255)
        al = ch[..., 3:]; ch[..., :3] = np.where(al > 0, np.minimum(255, ch[..., :3] * 255 / np.maximum(al, .5)), 0); c = Image.fromarray(ch.round().astype(np.uint8))
        x, y = SPOT[k]; assert x + w <= AT[0] and y + h <= AT[1], (k, w, h)
        A.paste(c, (x, y)); atlas[k] = [x, y, w, h]
    A.save(os.path.join(HERE, 'assets', 'koi-' + skin + '.webp'), quality=86, alpha_quality=90, method=6)
print('KOI_PARTS = {' + ', '.join(f"{k}: [{', '.join(str(int(v)) for v in place[k] + atlas[k])}]" for k in place) + '}')
