"""Same QA for Track A (live/approved layers) and Track B (Grok candidates) + engine before/after metrics."""
import json, sys, glob, os
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
from scipy import ndimage as ndi
R = TB / 'renders'; out = {}
def load(p): return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
# 1. hat poke-through: hair visible above the hat's lower edge (inside hat columns), vs the hat-only render
def hat_alpha(h):
    p = SANDBOX / 'L' / f'man-headwear-{h}-m.png'
    if not p.exists(): p = SANDBOX / 'L' / f'man-headwear-{h[3:]}-m.png' if h.startswith('gk_') else p
    return np.asarray(Image.open(p))[..., 0] / 255
poke = {}
for f in sorted(glob.glob(str(R / 'hats_after/hat__*.png'))):
    _, h, hr = os.path.basename(f)[:-4].split('__')
    ha = hat_alpha(h); on = ha > 0.5; above = np.zeros_like(on)
    for x in np.where(on.any(0))[0]: above[:np.where(on[:, x])[0].max() - 2, x] = True
    above &= ~ndi.binary_dilation(on, iterations=1)
    row = {}
    for tag in ('before', 'after'):
        a = R / f'hats_{tag}' / f'hat__{h}__{hr}.png'; b = R / f'hats_{tag}' / f'hatonly__{h}.png'
        if h.startswith('gk_') and tag == 'before' or hr.startswith('gk_') and tag == 'before': row[tag] = None; continue
        A, B = load(a), load(b); d = np.abs(A - B).max(-1) > 0.12
        row[tag] = int((d & above).sum())
    poke[f'{h}+{hr}'] = row
out['hat_poke_px'] = poke
# 2. tone rim at t6: bright warm pixels left in the native tone around hair/beard edges (head bbox, mouth/eyes excluded)
tones = json.load(open(LIVE / 'layers.json'))['tones']; LUMv = np.array([.2126, .7152, .0722], np.float32)
def rim(img, ch):
    hb = [int(v * 512 / 1254) for v in TEMPLATES[ch]['head_bbox']]; A_ = TEMPLATES[ch]['anchors']
    rgb, al = img[..., :3], img[..., 3]; lum = rgb @ LUMv; mx = np.maximum(rgb.max(-1), 1e-3)
    warm = (rgb[..., 0] > rgb[..., 1]) & (rgb[..., 1] > rgb[..., 2]) & ((rgb[..., 0] - rgb[..., 2]) / mx > 0.25)
    t6 = float(hexrgb(tones['6']) @ LUMv)
    m = warm & (al > 0.9) & (lum > 1.5 * t6)
    keep = np.zeros_like(m); keep[hb[1] - 30:hb[3], hb[0] - 30:hb[2] + 30] = True
    for bx in [A_['mouth_box']] + [[x - .045, y - .03, x + .045, y + .03] for x, y in A_['eye_line']]:
        b = [int(v * 512) for v in bx]; keep[b[1] - 4:b[3] + 4, b[0] - 4:b[2] + 4] = False
    return int((m & keep).sum())
rims = {}
for f in sorted(glob.glob(str(R / 'tone_after/tone__*__t6.png'))):
    _, ch, pid, _t = os.path.basename(f)[:-4].split('__')
    rims[f'{ch}:{pid}'] = {'before': rim(load(R / 'tone_before' / os.path.basename(f)), ch), 'after': rim(load(f), ch), 'track': 'B' if 'gk_' in pid else 'A'}
out['tone_rim_t6_px'] = rims
# 3. uniform layer QA over every L layer of both tracks
M = {'woman': json.load(open(SANDBOX / 'layers.json')), 'man': json.load(open(SANDBOX / 'layers-man.json'))}
rows = []
for ch, mm in M.items():
    names = []
    for cat, ps in mm['parts'].items():
        for p in ps:
            for k in ('L', 'B'):
                if p.get(k): names.append((cat + ('-back' if k == 'B' else ''), p[k], 'B' if p.get('source') == 'grok-trackb' else ('A+' if p.get('trackA') and k == 'B' else 'A')))
    for e, ex in mm.get('candidate_expressions', {}).items():
        for cat, L in ex.items(): names.append(('expression-' + cat, L, 'B'))
    for e, ex in (mm.get('expressions') or {}).items():
        for cat, L in ex.items(): names.append(('expression-' + cat, L, 'A'))
    for cat, L, tr in names:
        mpath = SANDBOX / 'L' / f'{L}-m.png'; cpath = SANDBOX / 'L' / f'{L}-c.png'
        if not mpath.exists(): rows.append({'ch': ch, 'cat': cat, 'L': L, 'track': tr, 'missing': True}); continue
        m_ = np.asarray(Image.open(mpath)); c_ = np.asarray(Image.open(cpath)).astype(float); a = m_[..., 0]
        st = np.where(a[..., None] > 0, c_ / np.maximum(a[..., None], 1) * 255, 0)
        lab, n = ndi.label(a > 20); sz = ndi.sum(a > 20, lab, range(1, n + 1)) if n else []
        rows.append({'ch': ch, 'cat': cat, 'L': L, 'track': tr, 'alpha_px': int((a > 0).sum()), 'empty': bool((a > 0).sum() == 0),
                     'border': bool(a[0].any() or a[:, 0].any() or a[:, -1].any()), 'white_px': int(((st.min(-1) > 236) & (a > 200)).sum()),
                     'stray_lt8px': int(sum(1 for v in sz if v < 8)), 'size_ok': a.shape == (512, 512)})
out['layer_qa'] = rows
def agg(tr):
    rs = [r for r in rows if r['track'].startswith(tr) and not r.get('missing')]
    return {'layers': len(rs), 'empty': sum(r['empty'] for r in rs), 'size_ok': sum(r['size_ok'] for r in rs), 'touch_border': sum(r['border'] for r in rs),
            'with_white_px>50': sum(r['white_px'] > 50 for r in rs), 'with_stray_specks': sum(r['stray_lt8px'] > 0 for r in rs),
            'missing_files': sum(1 for r in rows if r['track'].startswith(tr) and r.get('missing'))}
out['summary'] = {'A': agg('A'), 'B': agg('B')}
ra = [v for v in rims.values() if v['track'] == 'A']; rb = [v for v in rims.values() if v['track'] == 'B']
out['summary']['rim_t6'] = {'A_before_total': sum(v['before'] for v in ra), 'A_after_total': sum(v['after'] for v in ra), 'B_before_total': sum(v['before'] for v in rb), 'B_after_total': sum(v['after'] for v in rb), 'n_A': len(ra), 'n_B': len(rb)}
pk = [v for v in poke.values() if v['before'] is not None]
out['summary']['hat_poke'] = {'pairs_compared': len(pk), 'before_total_px': sum(v['before'] for v in pk), 'after_total_px': sum(v['after'] for v in pk),
                              'pairs_with_poke_before(>40px)': sum(v['before'] > 40 for v in pk), 'pairs_with_poke_after(>40px)': sum(v['after'] > 40 for v in pk)}
json.dump(out, open(TB / 'qa_compare.json', 'w'), indent=1)
print(json.dumps(out['summary'], indent=1))
print({k: v for k, v in poke.items() if (v['before'] or 0) > 40 or v['after'] > 40})
print({k: v for k, v in rims.items() if v['before'] > 15 or v['after'] > 15})
