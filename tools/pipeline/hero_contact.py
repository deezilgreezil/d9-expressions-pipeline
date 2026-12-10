"""D9-GROK-003 hero contact sheets."""
import sys, json
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
from PIL import ImageDraw, ImageFont
FNT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)   # Greek-capable label font
SPEC = json.load(open(ROOT / 'tools/pipeline/spec/phase1_heroes.json')); H = TB / 'heroes'; C = TB / 'contact'
PAPER = (241, 235, 224)
def checker(s, n=16):
    y, x = np.mgrid[0:s, 0:s]; c = ((x // n + y // n) % 2).astype(np.uint8); a = np.where(c[..., None], 228, 246).astype(np.uint8)
    return Image.fromarray(np.repeat(a, 3, -1), 'RGB').convert('RGBA')
def tile(p, S, check=True):
    im = Image.open(p).convert('RGBA').resize((S, S), Image.LANCZOS); bg = checker(S) if check else Image.new('RGBA', (S, S), PAPER + (255,)); bg.alpha_composite(im); return bg.convert('RGB')
def grid(rows, cols, cell, out, title, S=260):
    W = 190 + len(cols) * (S + 8); Ht = 46 + len(rows) * (S + 26)
    im = Image.new('RGB', (W, Ht), PAPER); d = ImageDraw.Draw(im); d.text((10, 10), title, fill=(20, 20, 20), font=FNT)
    for c, (lab, _) in enumerate(cols): d.text((190 + c * (S + 8), 30), lab, fill=(60, 60, 60), font=FNT)
    for r, (rlab, rk) in enumerate(rows):
        y = 46 + r * (S + 26); d.text((8, y + S // 2 - 10), rlab, fill=(20, 20, 20), font=FNT)
        for c, (_, ck) in enumerate(cols):
            p = cell(rk, ck)
            if p and p.exists(): im.paste(tile(p, S), (190 + c * (S + 8), y))
            else: d.text((200 + c * (S + 8), y + S // 2), 'n/a (no 1254\nwoman expression)', fill=(150, 60, 60), font=FNT)
    im.save(out); print(out, im.size)
heroes = [(f'{h["letters"]}  {h["name"]}\n{h["ch"]}, {h["hair"]}', h['org']) for h in SPEC['heroes']]
order = ['1', '2', '3', '0', '4', '5', '6']
grid(heroes, [(f'tone {t}' + (' (native)' if t == '0' else ''), t) for t in order], lambda o, t: H / o / 'base' / f't{t}' / f'{o}-base-t{t}-sticker-1024.png',
     C / 'heroes_phase1_base_7tones.png', 'D9-GROK-003  Phase 1 3D hero stickers (CANDIDATE)  base pose x 7 skin tones, 1024 die-cut stickers, Words = org letters (Classic / Tinos Bold)')
men = [r for r in heroes if r[1] in ('apa', 'kap', 'opp', 'ipt')]
poses = ['base', 'wink', 'blink', 'laugh', 'kiss']
cols = [(f'{p} t0', (p, '0')) for p in poses] + [(f'{p} t1', (p, '1')) for p in ('wink', 'laugh')] + [(f'{p} t6', (p, '6')) for p in ('wink', 'laugh')]
grid(men, cols, lambda o, pt: H / o / pt[0] / f't{pt[1]}' / f'{o}-{pt[0]}-t{pt[1]}-sticker-1024.png', C / 'heroes_phase1_poses_men.png',
     'D9-GROK-003  men heroes: expression poses from the APPROVED 1254 man expression parts (wave1 / kiss3 hand poses and sign are not built: see report)')
# showcase: plain, org background, letters
S = 300; W = 6 * (S + 10) + 20; im = Image.new('RGB', (W, 3 * (S + 30) + 50), PAPER); d = ImageDraw.Draw(im)
d.text((10, 10), 'D9-GROK-003  Phase 1 hero stickers (CANDIDATE): row 1 art only, row 2 with org letters, row 3 org-colour background', fill=(20, 20, 20), font=FNT)
for i, h in enumerate(SPEC['heroes']):
    o = h['org']; b = H / o / 'base' / 't0'
    for r, f in enumerate([f'{o}-base-t0-plain-sticker-1024.png', f'{o}-base-t0-sticker-1024.png', f'{o}-base-t0-orgbg-sticker-1024.png']):
        im.paste(tile(b / f, S), (10 + i * (S + 10), 40 + r * (S + 30)))
    d.text((10 + i * (S + 10), 40 + 3 * (S + 30) - 26), f'{h["letters"]}  {h["name"]}', fill=(30, 30, 30), font=FNT)
im.save(C / 'heroes_phase1_showcase.png'); print(C / 'heroes_phase1_showcase.png', im.size)
