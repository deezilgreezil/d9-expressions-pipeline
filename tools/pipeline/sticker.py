"""D9-GROK-003 Phase 1 hero stickers: Words layer (org Greek letters), die-cut white outline, exports + automated QA.
Order per STICKER-PHASE1-MANIFEST sec. 3.5 / ENGINE-SPEC sec. 6: (tone already applied by the engine) -> Words layer -> silhouette
dilated ~18 px at 1600 (= 14 px at 1254), white -> character -> Words -> trim to silhouette bbox + 24 px@1600 (19 px) pad.
Exports: master at native 1254 (same registration as the template, transparent), 1024x1024 sticker, 512x512 preview."""
import sys, json, os
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
from scipy import ndimage as ndi
from PIL import ImageDraw, ImageFont
from fontTools.ttLib import TTFont
SPEC = json.load(open(ROOT / 'tools/pipeline/spec/phase1_heroes.json'))
R = TB / 'renders/heroes'; OUT = TB / 'heroes'; OUT.mkdir(exist_ok=True)
FONT = ROOT / SPEC['font']['classic']
CMAP = TTFont(str(FONT)).getBestCmap()
RO = round(18 * MASTER / 1600); PAD = round(24 * MASTER / 1600)
def disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r
def words_layer(text, ch, fill, outline):
    z = TEMPLATES[ch]['anchors']['words_zone']; x0, y0, x1, y1 = [v * MASTER for v in z]
    zw, zh = x1 - x0, y1 - y0
    size = int(zh * 0.95)
    while True:
        ft = ImageFont.truetype(str(FONT), size); sw = max(2, round(size * 0.07)); track = round(size * 0.08)
        ws = [ft.getbbox(c) for c in text]; tw = sum(b[2] - b[0] for b in ws) + track * (len(text) - 1) + 2 * sw
        th = max(b[3] for b in ws) - min(b[1] for b in ws) + 2 * sw
        if tw <= zw * 0.92 and th <= zh * 0.98: break
        size -= 2
    img = Image.new('RGBA', (MASTER, MASTER), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    top = min(b[1] for b in ws); x = x0 + (zw - tw) / 2 + sw; y = y0 + (zh - th) / 2 + sw - top
    sh = Image.new('RGBA', (MASTER, MASTER), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); off = max(2, round(size * 0.04))
    for c, b in zip(text, ws):
        ds.text((x - b[0], y + off), c, font=ft, fill=(0, 0, 0, 120), stroke_width=sw, stroke_fill=(0, 0, 0, 120))
        d.text((x - b[0], y), c, font=ft, fill=fill, stroke_width=sw, stroke_fill=outline)
        x += (b[2] - b[0]) + track
    sh = sh.filter(__import__('PIL.ImageFilter', fromlist=['GaussianBlur']).GaussianBlur(off))
    sh.alpha_composite(img)
    return sh, {'font': FONT.name, 'size_px': size, 'stroke_px': sw, 'zone_px': [round(x0), round(y0), round(x1), round(y1)]}
STRAY = [0]
def sticker(char_rgba, words, bg=None):
    """char_rgba, words: float RGBA arrays (straight). Returns the native 1254 sticker (float RGBA) and the trim box."""
    A = char_rgba[..., 3]
    sil = (A > 0.5) | (words[..., 3] > 0.5) if words is not None else A > 0.5
    sil = ndi.binary_fill_holes(sil)
    out_sil = ndi.binary_dilation(sil, structure=disk(RO))
    a_out = np.clip(ndi.gaussian_filter(out_sil.astype(np.float32), 0.8), 0, 1)
    char_rgba = char_rgba.copy(); stray = (char_rgba[..., 3] > 0) & ~out_sil; char_rgba[..., 3][stray] = 0   # transparent outside the outline
    STRAY[0] = int(stray.sum())
    canvas = np.zeros_like(char_rgba)
    def over(dst, src):
        sa = src[..., 3:4]; da = dst[..., 3:4]; oa = sa + da * (1 - sa)
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6); return np.concatenate([rgb, oa], -1)
    if bg is not None: canvas[..., :3] = hexrgb(bg); canvas[..., 3] = 1
    white = np.dstack([np.ones(A.shape + (3,), np.float32), a_out])
    canvas = over(canvas, white); canvas = over(canvas, char_rgba)
    if words is not None: canvas = over(canvas, words)
    ys, xs = np.where(out_sil); box = [max(0, xs.min() - PAD), max(0, ys.min() - PAD), min(MASTER, xs.max() + PAD + 1), min(MASTER, ys.max() + PAD + 1)]
    return canvas, box, out_sil
def fit(canvas, box, size):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; s = max(w, h)
    sq = np.zeros((s, s, 4), np.float32); ox, oy = (s - w) // 2, (s - h) // 2; sq[oy:oy + h, ox:ox + w] = canvas[y0:y1, x0:x1]
    pre = sq.copy(); pre[..., :3] *= pre[..., 3:4]
    im = Image.fromarray(np.uint8(np.rint(pre * 255)), 'RGBa').resize((size, size), Image.LANCZOS).convert('RGBA')
    return im
def to_img(a): return Image.fromarray(np.uint8(np.rint(np.clip(a, 0, 1) * 255)), 'RGBA')
def qa_one(char, canvas, out_sil, box, ims, tone, ch):
    q = {'issues': []}
    A = char[..., 3] > 0.5
    q['char_touches_canvas_edge'] = {k: bool(v) for k, v in (('top', A[0].any()), ('bottom', A[-1].any()), ('left', A[:, 0].any()), ('right', A[:, -1].any()))}
    q['outline_clipped_by_canvas'] = bool(out_sil[0].any() or out_sil[-1].any() or out_sil[:, 0].any() or out_sil[:, -1].any())
    if q['outline_clipped_by_canvas']: q['issues'].append('die-cut outline reaches the 1254 canvas edge')
    edt = ndi.distance_transform_edt(~(canvas[..., 3] > 0.5 ) | ~out_sil) if False else None
    dist = ndi.distance_transform_edt(~A)
    edge = out_sil & ~ndi.binary_erosion(out_sil)
    ring = dist[edge & ~(ndi.binary_fill_holes(A))]
    q['outline_width_px'] = {'target': RO, 'min': round(float(ring.min()), 2) if ring.size else None, 'median': round(float(np.median(ring)), 2) if ring.size else None}
    if ring.size and ring.min() < RO - 1.5: q['issues'].append(f'outline thinner than target ({ring.min():.1f} px)')
    holes = ndi.binary_fill_holes(A) & ~A; lab, n = ndi.label(holes); sizes = ndi.sum(holes, lab, range(1, n + 1)) if n else []
    q['interior_holes_filled_by_diecut'] = int(sum(1 for s in sizes if s > 30))
    # white halo: light, partly transparent pixels on the character edge (before the white outline is added)
    rim = (char[..., 3] > 0.05) & (char[..., 3] < 0.95); light = char[..., :3].min(-1) > 0.85
    q['white_halo_px'] = int((rim & light).sum())
    if q['white_halo_px'] > 400: q['issues'].append(f'white halo on {q["white_halo_px"]} edge px')
    # native-tone leftovers inside the head box (AAA tone check at the extreme tones)
    if tone in ('1', '6'):
        piv = hexrgb(TEMPLATES[ch]['pivot_skin']); x0, y0, x1, y1 = [int(v) for v in TEMPLATES[ch]['head_bbox']]
        c = char[y0:y1, x0:x1, :3]; a = char[y0:y1, x0:x1, 3] > 0.5; s = np.maximum(c.sum(-1, keepdims=True), 1e-3)
        near = (np.abs(c / s - piv / piv.sum()).max(-1) < 0.02) & (np.abs((c * [.2126, .7152, .0722]).sum(-1) - (piv * [.2126, .7152, .0722]).sum()) < 0.06) & a
        q['native_tone_leftover_px'] = int(near.sum())
        if near.sum() > 300: q['issues'].append(f'{int(near.sum())} px still near the native skin tone at tone {tone}')
    for k, im in ims.items():
        a = np.asarray(im)[..., 3]
        q[f'{k}_size'] = list(im.size); q[f'{k}_mode'] = im.mode
        q[f'{k}_border_opaque_px'] = int((a[0] > 0).sum() + (a[-1] > 0).sum() + (a[:, 0] > 0).sum() + (a[:, -1] > 0).sum()) if k != 'master' or True else 0
        q[f'{k}_transparent_corners'] = bool(a[0, 0] == 0 and a[0, -1] == 0 and a[-1, 0] == 0 and a[-1, -1] == 0)
        if k != 'master' and q[f'{k}_border_opaque_px'] > 0: q['issues'].append(f'{k}: opaque pixels on the border')
    exp = {'master': [MASTER, MASTER], 'sticker': [1024, 1024], 'preview': [512, 512]}
    for k, v in exp.items():
        if q.get(f'{k}_size') != v: q['issues'].append(f'{k} size {q.get(k + "_size")} != {v}')
    q['pass'] = not q['issues']
    return q
ONLY = set(sys.argv[1:])
prev = json.load(open(OUT / 'hero_qa.json')) if ONLY and (OUT / 'hero_qa.json').exists() else None
results = {'method': {'outline_px_1254': RO, 'pad_px_1254': PAD, 'font': FONT.name, 'collegiate_font': 'NOT AVAILABLE (gap); Classic = Tinos Bold used'}, 'letters': {}, 'stickers': {}}
for h in SPEC['heroes']:
    if ONLY and h['org'] not in ONLY:
        results['letters'][h['org']] = prev['letters'][h['org']]; results['stickers'].update({k: v for k, v in prev['stickers'].items() if k.startswith(h['org'] + '/')}); continue
    miss = [c for c in h['letters'] if ord(c) not in CMAP]
    results['letters'][h['org']] = {'letters': h['letters'], 'codepoints': [f'U+{ord(c):04X}' for c in h['letters']], 'glyphs_missing_in_font': miss}
    words, winfo = words_layer(h['letters'], h['ch'], h['letter_fill'], h['letter_outline'])
    W = np.asarray(words, np.float32) / 255
    for f in sorted(R.glob(f'hero__{h["org"]}__*.png')):
        _, org, pose, t = f.stem.split('__'); tone = t[1:]
        char = np.asarray(Image.open(f).convert('RGBA'), np.float32) / 255
        d = OUT / org / pose / t; d.mkdir(parents=True, exist_ok=True)
        canvas, box, out_sil = sticker(char, W); stray_n = STRAY[0]
        ims = {'master': to_img(canvas), 'sticker': fit(canvas, box, 1024), 'preview': fit(canvas, box, 512)}
        ims['master'].save(d / f'{org}-{pose}-{t}-master-1254.png', optimize=False, compress_level=9)
        ims['sticker'].save(d / f'{org}-{pose}-{t}-sticker-1024.png', compress_level=9)
        ims['preview'].save(d / f'{org}-{pose}-{t}-preview-512.png', compress_level=9)
        if pose == 'base' and tone == '0':
            c2, b2, _ = sticker(char, None); fit(c2, b2, 1024).save(d / f'{org}-{pose}-{t}-plain-sticker-1024.png', compress_level=9)
            c3, b3, _ = sticker(char, W, bg=h['primary']); fit(c3, b3, 1024).save(d / f'{org}-{pose}-{t}-orgbg-sticker-1024.png', compress_level=9)
        q = qa_one(char, canvas, out_sil, box, ims, tone, h['ch']); q['words'] = winfo; q['faint_px_dropped_outside_outline'] = stray_n
        results['stickers'][f'{org}/{pose}/{t}'] = q
    print(h['org'], 'done', flush=True)
json.dump(results, open(OUT / 'hero_qa.json', 'w'), indent=1)
v = results['stickers'].values()
print('stickers', len(results['stickers']), 'pass', sum(q['pass'] for q in v), 'letters', results['letters'])
print({k: q['issues'] for k, q in results['stickers'].items() if q['issues']})
