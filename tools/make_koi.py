"""Builds the two swimming koi (assets/koi-white.webp, assets/koi-black.webp) from Naomi's Procreate file.

    python3 tools/make_koi.py "Koi fish.procreate"        (needs numpy, pillow, lz4)

Her drawing is head-up on a 2000 x 3000 canvas, with lines / red / white on separate layers. This reads the layers,
turns the head to the right, converts the colours from Display P3 to sRGB, sorts everything into moving parts
(tail, side fins, small fin, body, back fin, whiskers), completes the body where the back fin hides it, and packs the
parts into one picture per fish. In the black fish the white layers are black. The part boxes printed at the end
are the ones in KOI_PARTS in index.html. Her source file stays out of this public repo.
"""
import sys, os, struct, zipfile, plistlib
import numpy as np, lz4.block
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, T = 2000, 3000, 256
SCALE = .35
INK = (13, 13, 15)          # what "white" becomes on the black fish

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
def layer(n, k, dark):
    a = L[n].copy(); al = a[..., 3].astype(float)
    if n in ('Top Flowy Fine Red Shading', 'Red Outline Overall'): al *= zone[k]
    if k in ('body', 'small'): al *= yy < 1240            # stray marks
    if k == 'tail': al *= xx < 1040                       # a stray speck further up
    if n == 'Top Flowy Fin White': al *= finOnly
    if n == 'Body': al *= ~(whU | whD)
    a[..., 3] = al.round()
    if dark and n in WHITE: a[..., :3] = INK
    return Image.fromarray(a)
def part(k, dark):
    im = Image.new('RGBA', (ww, hh))
    if k in ('whU', 'whD'):
        a = L['Body'].copy(); a[..., 3] = a[..., 3] * (whU if k == 'whU' else whD); return Image.fromarray(a)
    if k == 'body':
        f = np.zeros((hh, ww, 4), np.uint8); f[..., :3] = INK if dark else (255, 236, 237); f[..., 3] = under * 255; 
        im.alpha_composite(Image.fromarray(f))
    for n in reversed(order):
        if n in OWN[k] or n in ('Top Flowy Fine Red Shading', 'Red Outline Overall'): im.alpha_composite(layer(n, k, dark))
    return im
AT = (1024, 512); SPOT = {'body': (2, 2), 'back': (2, 176), 'tail': (2, 300), 'finL': (668, 2), 'finR': (668, 230), 'small': (432, 176), 'whU': (432, 256), 'whD': (482, 256)}   # where each part sits in the picture
place = {}; atlas = {}
for dark in (False, True):
    A = Image.new('RGBA', AT)
    for k in ['body', 'finL', 'back', 'tail', 'finR', 'small', 'whU', 'whD']:
        im = part(k, dark)
        if not dark:
            m = np.asarray(im)[..., 3] > 6; ys, xs = np.nonzero(m); place[k] = [xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7]
        b = place[k]; c = im.crop(b); pm = np.asarray(c).astype(float); pm[..., :3] *= pm[..., 3:] / 255.       # shrink in premultiplied colour: no dark or light fringe
        w, h = round(c.width * SCALE), round(c.height * SCALE)
        ch = np.dstack([np.asarray(Image.fromarray(pm[..., i].astype(np.float32), 'F').resize((w, h), Image.LANCZOS)) for i in range(4)]).clip(0, 255)
        al = ch[..., 3:]; ch[..., :3] = np.where(al > 0, np.minimum(255, ch[..., :3] * 255 / np.maximum(al, .5)), 0); c = Image.fromarray(ch.round().astype(np.uint8))
        x, y = SPOT[k]; assert x + w <= AT[0] and y + h <= AT[1], (k, w, h)
        A.paste(c, (x, y)); atlas[k] = [x, y, w, h]
    A.save(os.path.join(HERE, 'assets', 'koi-black.webp' if dark else 'koi-white.webp'), quality=86, alpha_quality=90, method=6)
print('KOI_PARTS = {' + ', '.join(f"{k}: [{', '.join(str(int(v)) for v in place[k] + atlas[k])}]" for k in place) + '}')
