"""Small grid pictures for the "View all cards" grid.
Run after adding cards to data/portfolio.json:  python3 tools/make_card_thumbs.py
Makes assets/collectibles/thumbs/<card id>.jpg from each card's front and writes a "thumb"
block (src, width, height) on the card, which also tells the grid if it is vertical or horizontal.
Needs: pip install pillow
"""
import json, os, re
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
F = 'data/portfolio.json'
raw = open(F, encoding='utf-8').read()
data = json.loads(raw)
for p in data['projects']:
    if p.get('category') != 'card':
        continue
    front = next((i for i in p['images'] if i.get('role') == 'front'), p['images'][0])['src']
    im = Image.open(front).convert('RGB')
    w, h = im.size
    k = min(1, 560 / max(w, h))
    im = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
    out = 'assets/collectibles/thumbs/%s.jpg' % p['id']
    im.save(out, quality=80, optimize=True, progressive=True)
    p['thumb'] = {'src': out, 'width': im.size[0], 'height': im.size[1]}
new = json.dumps(data, ensure_ascii=False, indent=2)
open(F, 'w', encoding='utf-8').write(new + ('\n' if raw.endswith('\n') else ''))
