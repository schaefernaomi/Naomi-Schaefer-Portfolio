"""Case study: nine dark overlays that light up one production layer on the finished Gold card.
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
    1: C.multiply(C.multiply(both(mask('middle'), mask('frame')), C.invert(mask('foil'))), inner),
    2: C.multiply(mask('board-mask-auto'), under),
    3: C.multiply(mask('opw-auto'), under),
    4: C.multiply(mask('pms').point(lambda v: min(255, int(v * 1.5))), under),
    5: both(mask('foil'), mask('foil-window')).filter(ImageFilter.MaxFilter(3)),
    6: Image.new('L', SIZE, 70),
    7: both(mask('window'), mask('foil-window')),
    8: box(21, 69.6, 79, 81.5),
    9: box(73.5, 24.5, 82.5, 34),
}
for n, m in lit.items():
    o = Image.new('RGBA', SIZE, (8, 8, 10, 0)); o.putalpha(m.point(lambda v: int((255 - v) * DIM)))
    o.save(A + 'lit-%d.webp' % n, quality=70, alpha_quality=80, method=6)
