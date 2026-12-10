#!/usr/bin/env python3
"""Contact sheets from engine renders (qa/renders) and raw layers (live-mirror/L)."""
import json, os, glob, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = f'{ROOT}/qa/renders'; OUT = f'{ROOT}/qa/contact_sheets'; os.makedirs(OUT, exist_ok=True)
MIR = f'{ROOT}/live-mirror'
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13); FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
except Exception: F = FB = ImageFont.load_default()
def checker(sz, c1=(236, 232, 224), c2=(214, 208, 198), s=12):
    a = (np.indices((sz[1], sz[0])) // s).sum(0) % 2
    arr = np.where(a[..., None] == 0, c1, c2).astype(np.uint8); return Image.fromarray(arr, 'RGB')
def sheet(items, title, path, cell=200, cols=6, bg='checker'):
    rows = (len(items) + cols - 1) // cols; W = cols * (cell + 10) + 10; H = 40 + rows * (cell + 30) + 10
    S = Image.new('RGB', (W, H), (250, 248, 243)); d = ImageDraw.Draw(S); d.text((10, 10), title, font=FB, fill=(20, 17, 15))
    for i, (img, lab) in enumerate(items):
        x = 10 + (i % cols) * (cell + 10); y = 40 + (i // cols) * (cell + 30)
        t = img.convert('RGBA').resize((cell, cell), Image.LANCZOS)
        base = checker((cell, cell)) if bg == 'checker' else Image.new('RGB', (cell, cell), bg)
        base.paste(t, (0, 0), t); S.paste(base, (x, y)); d.text((x, y + cell + 4), lab[:30], font=F, fill=(40, 34, 30))
    S.save(path, optimize=True); return path
made = []
# engine-rendered part sheets
parts = sorted(glob.glob(f'{R}/parts/*.png'))
groups = {}
for p in parts:
    ch, cat, pid = os.path.basename(p)[:-4].split('__'); groups.setdefault((ch, cat), []).append((Image.open(p), pid))
for (ch, cat), items in sorted(groups.items()):
    made.append(sheet(items, f'{ch} / {cat}: {len(items)} options, live engine render (tone 0, default look)', f'{OUT}/engine_{ch}_{cat}.png', 200, 6))
# random composites
for ch in ('woman', 'man'):
    items = [(Image.open(p), os.path.basename(p)[:-4].split('__')[1]) for p in sorted(glob.glob(f'{R}/random/{ch}__random_*.png'))]
    made.append(sheet(items, f'{ch}: 12 randomized looks (studio.js shuffle rules, seeded), live engine', f'{OUT}/random_{ch}.png', 300, 4, (241, 235, 224)))
    made.append(sheet([(Image.open(f'{R}/sweeps/{ch}__tone_{t}.png'), f'tone {t}') for t in range(7)], f'{ch}: skin tones 0-6 (0 = native pivot)', f'{OUT}/tones_{ch}.png', 200, 7))
    hc = sorted(glob.glob(f'{R}/sweeps/{ch}__haircolor_*.png'))
    made.append(sheet([(Image.open(p), os.path.basename(p)[:-4].split('haircolor_')[1]) for p in hc], f'{ch}: hair colours (tone 3)', f'{OUT}/haircolor_{ch}.png', 180, 7))
    oc = sorted(glob.glob(f'{R}/sweeps/{ch}__outfit_*.png'))
    made.append(sheet([(Image.open(p), os.path.basename(p)[:-4].split('outfit_')[1]) for p in oc], f'{ch}: outfits x colours (tone 4)', f'{OUT}/outfits_{ch}.png', 180, 8))
hats = sorted(glob.glob(f'{R}/hats/*.png'))
made.append(sheet([(Image.open(p), os.path.basename(p)[:-4].replace('man__hat_', '').replace('__hair_', '+')) for p in hats], 'man: every hat x every hairstyle (headwear masking / hair suppression check)', f'{OUT}/hats_x_hair_man.png', 150, 13, (241, 235, 224)))
hands = sorted(glob.glob(f'{R}/hands/*.png'))
made.append(sheet([(Image.open(p), os.path.basename(p)[:-4].replace('hand__', '')) for p in hands], 'hand signs x tones t0-t6 (shared by both characters)', f'{OUT}/hands.png', 150, 7))
# raw layer sheets (technical: straight colour from c/m, alpha from m.R, on checker)
audit = json.load(open(f'{ROOT}/qa/existing_audit.json'))
raw = {}
for n, r in audit['layers'].items():
    ref = r['refs'][0]
    if ref['category'] == 'hand': continue
    raw.setdefault((ref['character'], ref['category']), []).append(n)
for (ch, cat), names in sorted(raw.items()):
    items = []
    for n in sorted(names):
        c = np.asarray(Image.open(f'{MIR}/L/{n}-c.png')).astype(np.float32); mm = np.asarray(Image.open(f'{MIR}/L/{n}-m.png')).astype(np.float32)
        a = mm[..., 0:1]; rgb = np.clip(c / np.maximum(a, 1) * 255, 0, 255)
        img = Image.fromarray(np.concatenate([rgb, a], -1).astype(np.uint8), 'RGBA')
        bb = audit['layers'][n]['checks'].get('bbox')
        if bb and cat not in ('model',):
            pad = 16; cx0, cy0, cx1, cy1 = max(0, bb[0] - pad), max(0, bb[1] - pad), min(512, bb[2] + pad), min(512, bb[3] + pad)
            s = max(cx1 - cx0, cy1 - cy0); cx = (cx0 + cx1) // 2; cy = (cy0 + cy1) // 2
            box = [max(0, cx - s // 2), max(0, cy - s // 2)]; box += [min(512, box[0] + s), min(512, box[1] + s)]
            img = img.crop(box)
        items.append((img, n.replace('man-', '').split('-', 1)[-1]))
    made.append(sheet(items, f'RAW layers {ch}/{cat} (straight colour, alpha=m.R, cropped to content)', f'{OUT}/raw_{ch}_{cat}.png', 160, 8))
print(len(made)); print('\n'.join(os.path.relpath(p, ROOT) for p in made))
