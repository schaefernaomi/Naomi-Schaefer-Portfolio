"""Cut Naomi's concept card (Illustrator + Photoshop files) into the layers the case study page stacks.

  python3 tools/make_case_card.py card.ai card.psd

Needs: pymupdf, psd-tools, pillow, numpy, scipy. The source files stay OUT of this public repo.
Everything is exported on the same 2.75 x 3.75 in artboard (with bleed), so all layers line up.
The black card adds the white fade and the mockup signature from the Photoshop file;
the signature is only ever saved as part of that card, never as a separate picture.
"""
import io, os, re, sys
import numpy as np, pymupdf
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps
from psd_tools import PSDImage
from scipy import ndimage

AI, PSD = sys.argv[1:3]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'case-study')
W, H = 978, 1334
# layer order inside every Illustrator artboard
ART, PATCH, FOIL, DIE, LOGO = 0, 3, 4, 6, 7
# artboards: 0 black (die-cut, window, signature), 1 blue with memorabilia window, 2 gold, 3 red, 4 numbered

def layer(board, k, sub=None):
    """One Illustrator layer of one artboard, on transparent."""
    d = pymupdf.open(AI); p = d[board]; c = p.read_contents().decode('latin1')
    st, body = [], None
    for m in re.finditer(r'/OC */MC(\d) BDC|\bEMC\b', c):
        if m[0] == 'EMC':
            n, s = st.pop()
            if n == k: body = c[s:m.start()]
        else: st.append((int(m[1]), m.end()))
    xs = p.get_contents(); d.update_stream(xs[0], body.encode('latin1'))
    for x in xs[1:]: d.update_stream(x, b' ')
    big = p.get_pixmap(matrix=pymupdf.Matrix(2 * W / p.rect.width, 2 * H / p.rect.height), alpha=True)
    return Image.open(io.BytesIO(big.tobytes('png'))).convert('RGBA').resize((W, H), Image.LANCZOS)

def canvas(l, mask=None):
    im = Image.new('RGBA', (W, H)); im.paste(l.topil().convert('RGBA'), (l.left, l.top))
    m = mask or (full_mask(l) if l.mask else None)
    if m: im.putalpha(ImageChops.multiply(im.getchannel('A'), m))
    return im

def full_mask(l):
    m = Image.new('L', (W, H), l.mask.background_color); m.paste(l.mask.topil(), (l.mask.left, l.mask.top)); return m

def as_mask(alpha):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.putalpha(alpha); return im

def save(im, name, **kw):
    f = os.path.join(OUT, name); im.save(f, 'WEBP', method=6, **kw); print(name, os.path.getsize(f) // 1024, 'KB')

os.makedirs(OUT, exist_ok=True)
psd = PSDImage.open(PSD); top = {l.name: l for l in psd}
grp = top['player image area']; photo, player, opw, sig = list(grp)

# card art, with the colours matched to Photoshop's own rendering of the same layer
art = layer(1, ART); a = np.asarray(art.convert('RGB')).astype(float)
ref = np.asarray(canvas(top['Base (f)']).convert('RGB')).astype(float)
box = np.zeros((H, W), bool); box[:, :70] = box[:, -70:] = box[:150] = box[-150:] = True
X = np.c_[a[box], np.ones(box.sum())]; M = np.linalg.lstsq(X, ref[box], rcond=None)[0]
fit = np.c_[a.reshape(-1, 3), np.ones(W * H)] @ M
dark = (a.max(2) < 140).reshape(-1, 1)
art = Image.fromarray(np.where(dark, fit, a.reshape(-1, 3)).clip(0, 255).astype('uint8').reshape(H, W, 3)).convert('RGBA')

# back texture in light gray (her request 2026-12-29, so the foilboard shows): same shapes, only outside the frame and tabs
g = np.asarray(art.convert('L')).astype(float)
out = Image.fromarray(np.where(g > 150, 255, 0).astype('uint8')).copy(); ImageDraw.floodfill(out, (2, 2), 128)
print('back texture covers %d%% of the card' % (100 * (np.asarray(out) == 128).mean()))
out = np.asarray(Image.fromarray(((np.asarray(out) == 128) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5))) > 0
# her white base has straight corners, the foil frame has round ones: trim the white to the frame and carry the back texture in
ring = Image.fromarray(np.where(np.asarray(layer(1, FOIL).getchannel('A')) > 90, 255, 0).astype('uint8')).copy(); box_ = (150, 155, 830, 1185)
ImageDraw.floodfill(ring, (2, 2), 128); beyond = np.asarray(ring) == 128
zone = np.zeros((H, W), bool); zone[box_[1]:box_[3], box_[0]:box_[2]] = True
extra = Image.fromarray(((beyond & zone & (g > 90)) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7)); extra = (np.asarray(extra) > 0) & np.asarray(Image.fromarray((beyond * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5))).astype(bool)
extra[400:875] = False                                                    # the side tabs start here: leave them alone
near_ = ndimage.distance_transform_edt(extra | ~out | (g > 90), return_distances=False, return_indices=True)
g = np.where(extra, g[near_[0], near_[1]], g); out = out | extra
under = ~np.asarray(Image.fromarray((beyond * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))).astype(bool)   # everything inside the foil frame's outer edge
fill = under & out; out = out & ~under; art_ = np.asarray(art).copy(); art_[fill] = 255; art = Image.fromarray(art_)   # white right up to the frame, no gray over the foil
tone = np.interp(g, [18, 30, 46, 72, 255], [118, 138, 172, 218, 255])[..., None] * [.992, 1., 1.012]
near = Image.fromarray(((np.asarray(out) == 0) * 255).astype('uint8'))   # soft shadow round the frame and tabs, so they stand off the foil
near = np.maximum(np.asarray(near.filter(ImageFilter.GaussianBlur(5))), np.asarray(near.filter(ImageFilter.GaussianBlur(12)))) / 255.
tone = tone * np.where(g > 150, 1, 1 - .62 * near)[..., None]
light = np.asarray(art).copy(); light[..., :3] = np.where(out[..., None], tone.clip(0, 255), light[..., :3]); art = Image.fromarray(light)

# photo window: the mask carries a stray hairline (an old window outline); everything inside the corners is solid
gm = np.asarray(full_mask(grp)).copy(); gm[260:1070, 200:778] = 255
# and the photo stops at the thin inner foil line, so no slivers show past its corners
line = Image.fromarray(np.where(np.asarray(layer(1, FOIL).getchannel('A')) > 60, 255, 0).astype('uint8')).copy(); ImageDraw.floodfill(line, (489, 600), 128)
inner = np.asarray(Image.fromarray(((np.asarray(line) == 128) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.7))) / 255.
inner[1088:] = np.maximum(inner[1088:], np.asarray(gm)[1088:] / 255. * (np.arange(W) > 262) * (np.arange(W) < 718)); gm = Image.fromarray((gm * inner).astype('uint8'))
pic = Image.new('RGBA', (W, H))
bg = canvas(photo); a_ = bg.getchannel('A'); bg = ImageOps.autocontrast(bg.convert('L'), cutoff=(1, 0)).convert('RGBA'); bg.putalpha(a_)   # black and white behind the player (her request)
bg.putalpha(bg.getchannel('A').point(lambda v: v * photo.opacity // 255))
pic = Image.alpha_composite(pic, bg); pic = Image.alpha_composite(pic, canvas(player))
pic.putalpha(ImageChops.multiply(pic.getchannel('A'), gm))
save(Image.alpha_composite(art, pic).convert('RGB'), 'art.webp', quality=84)

save(as_mask(full_mask(top['OPW for PMS'])), 'dots.webp', lossless=True)
# white ink (OPW) plan from her 'rotation' group: 100% behind player and pattern, 50% behind the photo background
rot = {l.name: l for l in top['rotation']}
def solid(l):  # the same stray hairline sits in these masks: close it, keep the outline
    return np.asarray(full_mask(l).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))).astype(float) / 255
back, body, pat = solid(rot['OPW for foilboard']), solid(rot['OPW for player']), np.asarray(full_mask(rot['OPW for PMS copy'])) / 255.
plan = np.maximum(np.maximum(back * .5, body * back), pat)
save(as_mask(Image.fromarray((plan * 255).round().astype('uint8'))), 'opw.webp', lossless=True)
fade = np.asarray(canvas(opw).getchannel('A')) / 255. * back   # the black card's white fade is white ink too
plan_black = np.maximum(plan, fade)
deco = layer(1, FOIL).getchannel('A'); save(as_mask(deco), 'foil.webp', quality=80, alpha_quality=90)
# where the foilboard shows (made by make_foilboards.js): light ink lets it through, black hides it, white ink holds it back
lum = np.asarray(Image.alpha_composite(art, pic).convert('L')) / 255.
x = np.clip((lum - .12) / .43, 0, 1); through = .92 * x * x * (3 - 2 * x)
through = np.where(out, .94, through)                                    # back texture: full foil, shaded below
through = np.where(back > .5, .84 * np.minimum(1, lum * 1.05 + .12), through)  # photo background: the plan's 50%, multiplied by the photo; .84 so it reads as half next to the shaded back
through = through * (1 - np.asarray(deco) / 255.)
soft = lambda m, r: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))) / 255.
wide = np.asarray(Image.fromarray((pat * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))) / 255.   # the dots, knocked out a hair wider
small = lambda m, name: save(as_mask(Image.fromarray((np.clip(m, 0, 1) * 255).round().astype('uint8'))).resize((734, 1001), Image.LANCZOS), name, quality=60, alpha_quality=80)
through = np.where((back > .5) & (np.asarray(gm) < 40), .92, through); hold = np.where((back > .5) & (np.asarray(gm) < 40), 0, 1)
small(through * (1 - np.maximum(plan * hold, wide)), 'board-mask.webp'); small(through * (1 - np.maximum(plan_black * hold, wide)), 'board-mask-black.webp')
# multiply: a black layer of (1 - texture) over the foil is the same as multiplying the foil by her back texture, and works in every browser
tex = np.asarray(art.convert('L')) / 218.
shade = np.where(out, 1 - np.minimum(1, tex) ** 1.15, 0)
shade = np.where(out, np.maximum(shade, 1 - (1 - shade) * (1 - .55 * soft(pat, 3.2))), 0)   # and a thin dark edge round the PMS dots
small(shade, 'board-shade.webp')
# black card: the same photo with her white fade and the signature (blue colour overlay) on top
ink = Image.new('RGBA', (W, H), (16, 74, 180, 0)); ink.putalpha(canvas(sig).getchannel('A'))
top_ = Image.alpha_composite(canvas(opw), ink); top_.putalpha(ImageChops.multiply(top_.getchannel('A'), gm))
save(Image.alpha_composite(Image.alpha_composite(art, pic), top_).convert('RGB'), 'art-black.webp', quality=84)
save(layer(0, PATCH), 'window-black.webp', quality=84)
logo = np.asarray(layer(1, LOGO)).copy(); logo[..., :3] = (logo[..., :3].astype(float) - 36).clip(0) * 255 / 219  # true black, like her export
save(Image.fromarray(logo), 'logo.webp', quality=88)
save(layer(1, PATCH), 'window.webp', quality=84)
save(layer(0, DIE), 'window-die.webp', lossless=True)
num = layer(4, PATCH); print('number box', num.getchannel('A').point(lambda v: 255 * (v > 30)).getbbox())
save(as_mask(num.getchannel('A')), 'number.webp', quality=80)
