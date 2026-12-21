"""Build graded-slab images for new cards, using existing slabs as templates.

For each template (landscape / portrait, front / back, flat / 3d) we know the card that sits in it, so we can learn
how the slab treats a card: a per-channel tone shift (slab = a*card + b) plus a soft glare layer. A new card is then
placed in the same window with the same tone and glare. Front labels get the set name (left) and card number (right)
redrawn on a blank label taken from the matching back slab, keeping the "ns." logo.
"""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'  # the repo folder
TEMPLATES = {
    'landscape': dict(base='assets/collectibles/ud-mvp/', slug='macklin-celebrini-the-slot-gold'),
    'portrait': dict(base='assets/collectibles/pwhl/', slug='jesse-compher-dazzlers-pink'),
}
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def rgba(p): return np.asarray(Image.open(ROOT + p).convert('RGBA')).astype(np.float32)
def rgb(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)


def find_window(S, C):
    """Locate where card image C sits inside slab S (x, y, w, h)."""
    S3 = S[..., :3]
    def search(widths):
        best = None
        for w in widths:
            h = round(C.shape[0] * w / C.shape[1])
            if h >= S.shape[0] - 20 or w >= S.shape[1] - 20: continue
            t = cv2.resize(C, (w, h), interpolation=cv2.INTER_AREA)
            r = cv2.matchTemplate(S3, t, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
            if best is None or mv > best[0]: best = (mv, ml[0], ml[1], w, h)
        return best
    coarse = search(range(560, 1300, 16))                       # rough size first,
    return search(range(coarse[3] - 16, coarse[3] + 17))         # then to the pixel


class Template:
    def __init__(self, orient, side, three_d):
        t = TEMPLATES[orient]; b, s = t['base'], t['slug']
        suf = '-3d' if three_d else ''
        self.S = rgba(f"{b}slabs/{s}-{side}{suf}.webp")
        card = rgb(ROOT + f"{b}{s}-{side}.jpg")
        score, x, y, w, h = find_window(self.S, card)
        self.win = (x, y, w, h); self.score = score
        W = self.S[y:y + h, x:x + w]
        C = cv2.resize(card, (w, h), interpolation=cv2.INTER_AREA)
        inner = (slice(24, h - 24), slice(24, w - 24))
        self.ab = [np.polyfit(C[inner][..., c].ravel(), W[inner][..., c].ravel(), 1) for c in range(3)]
        fit = np.stack([np.polyval(self.ab[c], C[..., c]) for c in range(3)], -1)
        self.glare = cv2.GaussianBlur(W[..., :3] - fit, (0, 0), 40)
        self.side, self.orient, self.three_d = side, orient, three_d
        if side == 'front':
            back = rgba(f"{b}slabs/{s}-back{suf}.webp")
            d = (np.abs(self.S[..., :3] - back[..., :3]).sum(2) > 60); d[y - 10:] = 0
            lab, _ = ndimage.label(ndimage.binary_dilation(d, iterations=6))
            boxes = [(sl[1].start, sl[0].start, sl[1].stop, sl[0].stop) for sl in ndimage.find_objects(lab)]
            boxes = sorted([q for q in boxes if q[3] - q[1] >= 25 and q[2] - q[0] >= 25 and q[1] < y - 60], key=lambda q: q[0])  # ignore specks
            self.left = boxes[0] if len(boxes) == 3 else (boxes[0][0], boxes[0][1], boxes[1][2], max(boxes[0][3], boxes[1][3]))  # "UD MVP" can be two blobs
            self.logo, self.right = boxes[-2], boxes[-1]
            self.blank = back

    def render(self, card_path, set_label='', number=''):
        x, y, w, h = self.win
        C = rgb(card_path)
        # fill the window: scale to cover, trim the overflow evenly (keeps the card's proportions)
        ch, cw = C.shape[:2]; sc = max(w / cw, h / ch)
        nw, nh = max(w, round(cw * sc)), max(h, round(ch * sc))
        C = cv2.resize(C, (nw, nh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
        ox, oy = (nw - w) // 2, (nh - h) // 2; C = C[oy:oy + h, ox:ox + w]
        out = self.S.copy()
        new = np.stack([np.polyval(self.ab[c], C[..., c]) for c in range(3)], -1) + self.glare
        out[y:y + h, x:x + w, :3] = np.clip(new, 0, 255)
        if self.side == 'front':
            for (x0, y0, x1, y1) in (self.left, self.right):  # wipe old text with the blank label from the back slab
                out[y0 - 4:y1 + 4, x0 - 6:x1 + 6] = self.blank[y0 - 4:y1 + 4, x0 - 6:x1 + 6]
        img = Image.fromarray(out.astype(np.uint8), 'RGBA')
        if self.side == 'front':
            d = ImageDraw.Draw(img)
            L, R = self.left, self.right
            cap = (L[3] - L[1]) - 12                       # cap height of the old text (boxes were dilated by 6)
            f1 = ImageFont.truetype(MONO, round(cap / 0.73))
            f2 = ImageFont.truetype(BOLD, round(cap / 0.73))
            base = L[3] - 6                                 # baseline of the old text
            G = self.logo
            room_l = (G[0] + 6) - (L[0] + 6) - 26          # space between the label's left edge and the logo
            room_r = (R[2] - 6) - (G[2] - 6) - 26
            def fit(text, path, room):
                size = round(cap / 0.73)
                f = ImageFont.truetype(path, size)
                while size > 12 and d.textlength(text, font=f) > room:
                    size -= 1; f = ImageFont.truetype(path, size)
                return f
            if set_label:
                f1 = fit(set_label, MONO, room_l)
                d.text((L[0] + 6, base), set_label, font=f1, fill=(112, 112, 114, 255), anchor='ls')
            if number:
                f2 = fit(number, BOLD, room_r)
                tw = d.textlength(number, font=f2)
                d.text((R[2] - 6 - tw, base), number, font=f2, fill=(38, 38, 40, 255), anchor='ls')
        return img


def build(cards, outdir, set_label):
    os.makedirs(ROOT + outdir, exist_ok=True)
    cache = {}
    def T(o, s, td):
        k = (o, s, td)
        if k not in cache: cache[k] = Template(o, s, td); print('template', k, 'match', round(cache[k].score, 3), cache[k].win)
        return cache[k]
    for c in cards:
        o = c['orient']
        for side in ('front', 'back'):
            src = c.get(side)
            if not src: continue
            for td in (False, True):
                if td and not c.get('back'): continue   # front-only cards don't turn
                img = T(o, side, td).render(src, set_label, c.get('number', ''))
                p = f"{outdir}{c['slug']}-{side}{'-3d' if td else ''}.webp"
                img.save(ROOT + p, 'WEBP', quality=88, method=6)
        print('built', c['slug'])


if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1]))
    build(cfg['cards'], cfg['outdir'], cfg['label'])
