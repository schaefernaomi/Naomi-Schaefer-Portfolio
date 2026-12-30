"""Cut Naomi's concept card (Illustrator + Photoshop files) into the layers the case study page stacks.

  python3 tools/make_case_card.py card.ai card.psd [folder for the die line and gold foil files] [number font.otf]

Needs: pymupdf, psd-tools, pillow, numpy. The source files stay OUT of this public repo.
Everything is exported on the same 2.75 x 3.75 in artboard (with bleed), so all layers line up.
The page prints the card the way the real one would be: foilboard, white ink on top (OPW), PMS colour, then the art.
The signature is only ever saved as part of the card picture (player-auto), never on its own.
"""
import io, os, re, sys
import numpy as np, pymupdf
from PIL import Image, ImageChops, ImageFilter
from psd_tools import PSDImage

AI, PSD = sys.argv[1:3]
KIT, FONT = (sys.argv[3:5] + [None, None])[:2]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'case-study')
W, H = 978, 1334
PT = 198 / W                                     # one pixel in points

# ---- Illustrator: the layers by name ----
doc = pymupdf.open(AI); page = doc[0]; PW, PH = page.rect.width, page.rect.height
names = {x: o['name'] for x, o in doc.get_ocgs().items()}
props = dict(re.findall(r'/(MC\d+) (\d+) 0 R', doc.xref_object(page.xref)))
if not props: props = dict(re.findall(r'/(MC\d+) (\d+) 0 R', doc.xref_get_key(page.xref, 'Resources/Properties')[1]))
text, code, st = page.read_contents().decode('latin1'), {}, []
for m in re.finditer(r'/OC */(MC\d+) BDC|\bEMC\b', text):
    if m[0] == 'EMC':
        n, s = st.pop(); code.setdefault(names[int(props[n])], []).append(text[s:m.start()])
    else: st.append((m[1], m.end()))
print('Illustrator layers:', list(code))

def draw(body, shift=(0, 0)):
    """Draw a piece of an Illustrator layer on the artboard, on transparent."""
    d = pymupdf.open(AI); p = d[0]; xs = p.get_contents()
    d.update_stream(xs[0], ('q 1 0 0 1 %f %f cm\n%s\nQ' % (shift[0], shift[1], body)).encode('latin1'))
    for x in xs[1:]: d.update_stream(x, b' ')
    big = p.get_pixmap(matrix=pymupdf.Matrix(2 * W / PW, 2 * H / PH), alpha=True)
    return Image.open(io.BytesIO(big.tobytes('png'))).convert('RGBA').resize((W, H), Image.LANCZOS)
def tidy(b):                                     # a layer's code starts and ends in the middle of a save / restore pair
    b = re.sub(r'^\s*(Q\s+)+', '', b); n = len(re.findall(r'(?m)^q\b', b)) - len(re.findall(r'(?m)^Q\b', b))
    return b + '\nQ' * n if n > 0 else 'q\n' * -n + b

# ---- Photoshop ----
psd = PSDImage.open(PSD); top = {l.name: l for l in psd}
grp = top['player image area']; inside = list(grp); photo, player = [l for l in inside if l.name.startswith('Golden')]
opw, sig = [next(l for l in inside if l.name == n) for n in ('Auto OPW', 'auto mockup')]
patch_ps = next(l for l in inside if l.name == 'Vector Smart Object'); rot = {l.name: l for l in top['rotation']}
def full_mask(l):
    m = Image.new('L', (W, H), l.mask.background_color); t = l.mask.topil()
    if t: m.paste(t, (l.mask.left, l.mask.top))
    return m
def canvas(l):
    im = Image.new('RGBA', (W, H)); im.paste(l.topil().convert('RGBA'), (l.left, l.top))
    if l.mask: im.putalpha(ImageChops.multiply(im.getchannel('A'), full_mask(l)))
    return im
arr = lambda im: np.asarray(im).astype(float) / 255
pic = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).round().astype('uint8'))
def save(im, name, **kw):
    f = os.path.join(OUT, name); im.save(f, 'WEBP', method=6, **kw); print(name, os.path.getsize(f) // 1024, 'KB')
def mask(a, name, small=False, **kw):
    im = Image.new('RGBA', (W, H)); im.putalpha(pic(a))
    save(im.resize((734, 1001), Image.LANCZOS) if small else im, name, **kw)
def edge(a):                                     # the outermost rows and columns are half empty in the files: repeat the ones inside
    a = a.copy(); a[:6] = a[6]; a[-6:] = a[-7]; a[:, :3] = a[:, 3:4]; a[:, -3:] = a[:, -4:-3]; return a

# white ink (OPW), her plan of 2026-12-30: solid under the dots and the player, 50% under the photo, none anywhere else.
# Everything left open is foilboard. Auto cards add her soft white area behind the signature.
inphoto = arr(full_mask(grp)); back, body = arr(full_mask(rot['OPW for foilboard'])), arr(full_mask(rot['OPW for player'])) * inphoto
dots = edge(arr(canvas(top['Vector Smart Object']).getchannel('A'))) * (1 - np.maximum(back, inphoto))
fade = canvas(opw); white = np.maximum(np.maximum(back * .5, body * (back > .5)), dots); white_auto = np.maximum(white, arr(fade.getchannel('A')) * inphoto)
for w, n in ((white, ''), (white_auto, '-auto')):
    mask(w, 'opw%s.webp' % n, quality=70, alpha_quality=90); mask(1 - w, 'board-mask%s.webp' % n, small=True, quality=60, alpha_quality=85)

# PMS plate, and the flat print of every version: her gray art times the PMS colour, plus the black and white photo. Same numbers as her own exports.
pms = edge(arr(full_mask(top['Grey PMS']))); mask(pms, 'pms.webp', quality=70, alpha_quality=90); mask(np.maximum(back, inphoto), 'middle.webp', quality=50, alpha_quality=80)
flat = arr(psd.topil().convert('RGB')).mean(2); art = edge(np.clip(flat / (1 - pms * (1 - 215 / 255)), 0, 1))
ph = arr(canvas(photo).convert('RGB')); ph = (ph.max(2) + ph.min(2)) / 2; k = photo.opacity / 255
gain = np.median(flat[250:500, 640:760] / np.maximum(ph[250:500, 640:760], .02)); print('photo: her file / mine %.2f' % gain)
ph = 1 - k + k * np.clip(ph * gain, 0, 1); zone = np.maximum(back, inphoto)[..., None]
for n in ('Base', 'Grey', 'Blue', 'Red', 'Gold', 'Black'):      # Base = CMYK only, no PMS
    l = top.get(n + ' PMS') if isinstance(top, dict) else None; c = np.array(l.color[:3]) if l else 1; o = l.opacity / 255 if l else 0
    ink = np.repeat(art[..., None], 3, 2) * (1 - pms[..., None] * o * (1 - c))
    save(pic(ink * (1 - zone) + ph[..., None] * zone), 'print-%s.webp' % n.lower(), quality=82)

# the player in colour, and the same with her white fade and mockup signature
pl = canvas(player); pl.putalpha(ImageChops.multiply(pl.getchannel('A'), full_mask(grp))); save(pl, 'player.webp', quality=86)
ink = Image.new('RGBA', (W, H), (16, 74, 180, 0)); ink.putalpha(canvas(sig).getchannel('A'))
auto = Image.alpha_composite(Image.alpha_composite(pl, fade), ink); auto.putalpha(ImageChops.multiply(auto.getchannel('A'), full_mask(grp)))
save(auto, 'player-auto.webp', quality=86)

# frame: black and white lines, name bar, rookie line and logo. The spot colour in the same layer is the deco foil.
deco = tidy(code['Deco foil'][0]); key = re.compile(r'(0 0 0 [01] k\nq 1 0 0 1 .*?\nQ)', re.S)
lines = '\n'.join(key.findall(deco)); foil = draw(key.sub('', deco))
rook = draw(tidy(code['Rookie callout'][0])); frame = draw(tidy(code['art'][1]))
for b in (lines, tidy(code['League or licensor logo'][0])): frame = Image.alpha_composite(frame, draw(b))
a = np.asarray(frame).copy(); d = a[..., :3].max(2) < 60; a[d, :3] = 0; save(Image.fromarray(a), 'frame.webp', lossless=True)
fa = arr(foil.getchannel('A')); logo = arr(draw(tidy(code['League or licensor logo'][0])).getchannel('A'))
mask(fa * (1 - logo), 'foil.webp', quality=70, alpha_quality=95)      # the frame's foil stops at the logo
team = np.zeros((H, W)); team[1056:1090, 300:690] = fa[1056:1090, 300:690] * .5   # TEAM NAME: silver foil on white, shaded so it can be read
mask(team, 'team.webp', quality=50, alpha_quality=90); save(rook, 'rookie.webp', lossless=True)
# numbering, from her '#ing' layer: vertical, light gray condensed bold with a soft shadow; only the 1-of-1 is gold, in its own italic.
# The file carries only the characters she typed (0 1 9 /), so 2 and 5 are drawn from FONT (Nimbus Sans Narrow Bold), fitted to her digits.
if FONT:
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    num = code['#ing'][0]; gray, one = re.findall(r'(?s)BT.*?ET', num); forms = re.findall(r'/Fm\d+ Do', num); shade = 'q 0 g /GS8 gs 0 TL %s Q' % forms[1]
    tf = TTFont(FONT); gs = tf.getGlyphSet(); X, Y = map(float, re.search(r'0 -7.2 11.7 0 ([\d.]+) ([\d.]+) Tm', gray).groups())
    def outline(ch):
        pen = DecomposingRecordingPen(gs); gs[tf.getBestCmap()[ord(ch)]].draw(pen); k = tf['head'].unitsPerEm; o = []
        for op, pts in pen.value: o.append(' '.join('%.4f %.4f' % (x / k * .48 / .456, y / k) for x, y in pts) + {'moveTo': ' m', 'lineTo': ' l', 'curveTo': ' c', 'closePath': 'h', 'endPath': 'h'}[op])
        return '\n'.join(o) + '\nf'
    def number(t):
        w, at = 0, []
        for ch in t: at.append(w); w += (.332 if ch == '/' else .48) + .335
        up = (w - .335 - 3.592) / 2; o = ['0 0 0 0.25 k']      # centred on the spot where her 01/99 sits
        for ch, a in zip(t, at):
            y = Y + (up - a) * 7.2
            o.append('BT /TT2 1 Tf 0 -7.2 11.7 0 %.4f %.4f Tm (%s)Tj ET' % (X, y, ch) if ch in '019/' else 'q 0 -7.2 11.7 0 %.4f %.4f cm\n%s Q' % (X, y, outline(ch)))
        return draw('\n'.join(o)).getchannel('A')
    for n, t in (('red', '01/20'), ('gold', '1/5'), ('black', None)):
        im = number(t) if t else draw(one).getchannel('A'); mask(arr(im), 'number-%s.webp' % n, quality=50, alpha_quality=95)
        sh = arr(ImageChops.offset(im, -1, 0).filter(ImageFilter.GaussianBlur(3.6))) * .75 if t else arr(draw(shade).getchannel('A'))
        sh = np.minimum(sh * (1.65 if t else 2.4), .88)      # stronger than in the file: the shiny board washes it out on screen
        mask(sh, 'number-%s-shadow.webp' % n, small=True, quality=50, alpha_quality=70)

# memorabilia window: her new shape, where it sits in the Photoshop file
patch = tidy(code['Patch'][0]); box = draw(patch).getchannel('A').point(lambda v: 255 * (v > 100)).getbbox()
t = Image.new('L', (W, H)); t.paste(patch_ps.topil().getchannel('A'), (patch_ps.left, patch_ps.top)); pbox = t.point(lambda v: 255 * (v > 100)).getbbox()
dx, dy = ((pbox[0] + pbox[2]) - (box[0] + box[2])) / 2 * PT, -((pbox[1] + pbox[3]) - (box[1] + box[3])) / 2 * PT
print('window: Illustrator', box, 'Photoshop', pbox, 'moved by %.2f, %.2f pt' % (dx, dy))
open_ = patch[:patch.index('W n')]; open_ = open_[open_.rindex('q\n') + 2:].strip()   # the opening = the fabric's own outline
ring = patch[patch.index('/CS0 cs'):]; ring = 'q\n' + re.sub(r'(\nQ)+\s*$', '', ring) + '\nQ' if ring.count('\nQ') > len(re.findall(r'(?m)^q\b', ring)) else ring
rim = draw(ring, (dx, dy)); fabric = draw(patch[:patch.index('/CS0 cs')].rsplit('q\n', 1)[0], (dx, dy))
mask(arr(rim.getchannel('A')), 'foil-window.webp', quality=70, alpha_quality=95); 
q = arr(rim); lum = q[..., :3].max(2); tone = np.where(q[..., 3] > .9, 1 - lum / np.percentile(lum[q[..., 3] > .9], 95), 0).clip(0, 1) * .8   # the darker line inside her foil ring
dark = Image.new('RGBA', (W, H)); dark.putalpha(pic(tone)); save(Image.alpha_composite(dark, fabric), 'window.webp', quality=84)

# die line for the window, the way she set up the last one: green on the opening, red 4.5 pt outside it for the insert
cut = draw('0 0 0 1 k\n' + open_ + '\nh f', (dx, dy)).getchannel('A').point(lambda v: 255 * (v > 127)).getbbox()
x0, x1, y0, y1 = cut[0] * PT, cut[2] * PT, PH - cut[3] * PT, PH - cut[1] * PT
line = '0.504 w\n0 1 1 0 K\n%.3f %.3f %.3f %.3f re S\n1 0 1 0 K\nq 1 0 0 1 %.4f %.4f cm\n%s\nh S Q' % (x0 - 4.5, y0 - 4.5, x1 - x0 + 9, y1 - y0 + 9, dx, dy, open_)
die = draw(line.replace('0.504 w', '1 w')); save(die, 'window-die.webp', lossless=True)
outer = tidy(code['die cut'][0]); print('card die line (goes into .trim and CUT on the page):', re.findall(r'(-?[\d.]+ -?[\d.]+) [ml]', outer))

if KIT:                                          # the same as vector files she can open in Illustrator
    os.makedirs(KIT, exist_ok=True)
    gold = tidy(code['Gold deco foil'][0]); print('gold layer colour:', re.findall(r'.*(?:scn|k)\n', gold)[:3])
    gc = '0.1 0.3 0.7 0 k'
    for f, c in (('Die cut mem - updated', line), ('Gold deco foil - updated', re.sub(r'/CS0 cs 1 +scn', gc, key.sub('', deco)) + '\nq 1 0 0 1 %.4f %.4f cm\n%s\nQ' % (dx, dy, re.sub(r'/CS\d cs [\d.]+ +scn', gc, ring)))):
        d = pymupdf.open(AI); p = d[0]; xs = p.get_contents(); d.update_stream(xs[0], c.encode('latin1'))
        for x in xs[1:]: d.update_stream(x, b' ')
        for k_ in ('PieceInfo', 'Thumb', 'LastModified', 'Resources/XObject', 'Resources/Properties', 'Resources/Shading') + (('Resources/Font',) if 'mem' in f else ()): d.xref_set_key(p.xref, k_, 'null')
        for k_ in ('OCProperties', 'Metadata', 'PieceInfo'): d.xref_set_key(d.pdf_catalog(), k_, 'null')
        d.save(os.path.join(KIT, f + '.pdf'), garbage=4, deflate=True); print(f, os.path.getsize(os.path.join(KIT, f + '.pdf')) // 1024, 'KB')
