"""Contact sheets: one row per candidate (solo at 3 tones + 3 random composites), on the studio's paper colour."""
import sys, json, glob, os
from PIL import Image, ImageDraw
src, out, prefix = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ''
S = int(os.environ.get('TILE', 220))
files = sorted(glob.glob(os.path.join(src, prefix + '*.png')))
rows = {}
for f in files:
    k, v = os.path.basename(f)[:-4].split('__', 1); rows.setdefault(k, []).append((v, f))
cols = max(len(v) for v in rows.values())
sheet = Image.new('RGB', (180 + cols * S, len(rows) * (S + 4)), (241, 235, 224)); d = ImageDraw.Draw(sheet)
for r, (k, items) in enumerate(sorted(rows.items())):
    y = r * (S + 4); d.text((6, y + S // 2 - 12), k.replace('-', '\n', 1), fill=(30, 30, 30))
    for c, (v, f) in enumerate(sorted(items, key=lambda t: (not t[0].startswith('solo'), t[0]))):
        im = Image.open(f).convert('RGBA').resize((S, S), Image.LANCZOS); bg = Image.new('RGBA', (S, S), (241, 235, 224, 255)); bg.alpha_composite(im)
        sheet.paste(bg.convert('RGB'), (180 + c * S, y)); d.text((182 + c * S, y + 2), v, fill=(90, 90, 90))
sheet.save(out); print(out, sheet.size)
