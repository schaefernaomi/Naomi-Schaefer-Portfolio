"""Case study: an empty slab (her 'ns.' label, no card in it) for the cards at the top of the page.
The cards and the label text are placed by the page. Made from a slab already on the site. Run: python3 tools/make_case_slab.py"""
from PIL import Image
import numpy as np, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', '')
P = R + 'collectibles/pwhl/slabs/jesse-compher-dazzlers-pink-%s-3d.webp'
f, b = (np.asarray(Image.open(P % s).convert('RGBA')).astype(float) for s in ('front', 'back'))
box = Image.fromarray(f.astype('uint8')).getchannel('A').getbbox()
def calm(a):   # take the two hard vertical light streaks out of the plastic; the page adds a soft glow instead
    for l, r in ((255, 368), (536, 596)):
        k = np.linspace(0, 1, r - l)[None, :, None]; a[:, l:r] = a[:, l - 6:l].mean(1)[:, None] * (1 - k) + a[:, r:r + 6].mean(1)[:, None] * k
logo = (f - b)[100:320, 380:690].copy()
calm(f); calm(b)
f[100:320, 380:690] = b[100:320, 380:690] + logo
f[100:320, 150:380] = b[100:320, 150:380]; f[100:320, 690:940] = b[100:320, 690:940]   # clear the old label text, keep the logo
y0, y1, x0, x1 = 383, 1500, 172, 968                                                    # the card and its shadow
top, bot = f[y0 - 6:y0].mean(0), f[y1:y1 + 6].mean(0)
soft = lambda e: np.stack([np.convolve(np.pad(e[:, c], 60, 'edge'), np.ones(121) / 121, 'valid') for c in range(4)], 1)
top[x0:x1], bot[x0:x1] = soft(top[x0:x1]), soft(bot[x0:x1])
t = np.linspace(0, 1, y1 - y0)[:, None, None]
f[y0:y1, x0:x1] = (top * (1 - t) + bot * t)[:, x0:x1]                                    # clear plastic in its place
im = Image.fromarray(f.clip(0, 255).astype('uint8'), 'RGBA').crop(box)
im = im.resize((760, round(760 * im.height / im.width)), 3); print(im.size)
im.save(R + 'case-study/slab.webp', quality=86, alpha_quality=90, method=6)
