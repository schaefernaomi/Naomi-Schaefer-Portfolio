"""Case study: dark overlays that light up one production layer on the finished Gold card (lit-1 to 9)
or one part of the layout on the Red card (lit-a to g).
Made only from the layers already in assets/case-study. Run: python3 tools/make_card_highlights.py"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops as C
import os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'case-study', '')
SIZE, DIM = (489, 667), .8
def mask(n): return Image.open(A + n + '.webp').convert('RGBA').getchannel('A').resize(SIZE, 3)
def box(x0, y0, x1, y1):  # percent of the 180 x 252 pt card
    X = lambda x: (x / 100 * 180 + 9) / 198 * SIZE[0]; Y = lambda y: (y / 100 * 252 + 9.036) / 270.072 * SIZE[1]
    m = Image.new('L', SIZE, 0); ImageDraw.Draw(m).rounded_rectangle([X(x0), Y(y0), X(x1), Y(y1)], 8, fill=255); return m
def both(*m):
    r = m[0]
    for x in m[1:]: r = C.lighter(r, x)
    return r
window = C.invert(mask('window'))
inner = C.multiply(window, C.invert(mask('foil-window')))
under = C.multiply(inner, C.invert(both(mask('frame'), mask('foil'))))
lit = {
    1: C.multiply(mask('board-mask-auto'), under),
    2: C.multiply(mask('opw-auto'), under),
    3: C.multiply(C.multiply(both(mask('middle'), mask('frame')), C.invert(mask('foil'))), inner),
    4: C.multiply(mask('pms').point(lambda v: min(255, int(v * 1.5))), under),
    5: both(mask('foil'), mask('foil-window')).filter(ImageFilter.MaxFilter(3)),
    6: Image.new('L', SIZE, 70),
    7: both(mask('window'), mask('foil-window')),
    8: box(21, 69.6, 79, 81.5),
    9: box(73.5, 24.5, 82.5, 34),
}
logo = Image.new('L', SIZE, 0); X, Y = (80.2 / 100 * 180 + 9) / 198 * SIZE[0], (14.3 / 100 * 252 + 9.036) / 270.072 * SIZE[1]
ImageDraw.Draw(logo).ellipse([X - 37, Y - 37, X + 37, Y + 37], fill=255)
names, off = box(17.5, 80.6, 82.5, 88.2), lambda *m: C.invert(both(*m))
fade = Image.new('L', (1, SIZE[1])); fade.putdata([max(0, min(255, int((.70 - y / SIZE[1]) / .08 * 255))) for y in range(SIZE[1])]); fade = fade.resize(SIZE)
lines = both(mask('frame'), mask('foil'))
lit.update({
    'a': C.multiply(C.multiply(mask('player'), fade), off(lines, logo)), 'b': logo, 'c': names, 'd': box(21, 69.6, 79, 81.5),
    'e': C.multiply(lines, off(names, logo)), 'f': off(mask('middle'), lines, logo),
    'g': both(names, box(73, 23, 82.5, 36.5)),
})
for n, m in lit.items():
    o = Image.new('RGBA', SIZE, (8, 8, 10, 0)); o.putalpha(m.point(lambda v: int((255 - v) * DIM)))
    o.save(A + 'lit-%s.webp' % n, quality=70, alpha_quality=80, method=6)
