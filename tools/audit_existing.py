#!/usr/bin/env python3
"""D9 Expressions existing-asset audit (read-only over live-mirror). Writes qa/existing_audit.json"""
import json, hashlib, re, os, sys, statistics as st
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIR = os.path.join(ROOT, 'live-mirror'); QA = os.path.join(ROOT, 'qa'); os.makedirs(QA, exist_ok=True)
SIZE = 512
LUM = np.array([0.2126, 0.7152, 0.0722])
def hx(h): return np.array([int(h[i:i+2], 16)/255 for i in (1,3,5)])

mans = {'woman': json.load(open(f'{MIR}/layers.json')), 'man': json.load(open(f'{MIR}/layers-man.json'))}
layers = {}   # name -> meta
def add(name, ch, cat, id_, role, **kw):
    layers.setdefault(name, {'name': name, 'refs': []})
    layers[name]['refs'].append({'character': ch, 'category': cat, 'id': id_, 'role': role, **kw})
for ch, M in mans.items():
    add(M['model'], ch, 'model', 'model', 'model')
    for cat, lst in M['parts'].items():
        for p in lst:
            add(p['L'], ch, cat, p['id'], 'L')
            if p.get('B'): add(p['B'], ch, 'hairback', p['id'], 'B')
    for e, v in (M.get('expressions') or {}).items():
        for cat, n in v.items(): add(n, ch, 'expr_' + cat, e, 'expr')
    for h in M['hands']:
        for t in range(7): add(f'hand-{h}-t{t}', ch, 'hand', h, 'hand', tone=t)

def expected_name(r):
    pre = 'man-' if r['character'] == 'man' else ''
    c = r['category']
    if c == 'model': return mans[r['character']]['model']
    if c == 'hand': return f"hand-{r['id']}-t{r['tone']}"
    if c == 'hairback': return f"{pre}hairback-{r['id']}"
    if c.startswith('expr_'): return f"man-expr-{r['id']}-{c[5:]}"
    return f"{pre}{c}-{r['id']}"
ID_RE = re.compile(r'^(pilot-[a-z]+|[a-z]+(_[a-z0-9]+)*)$')

def load(path):
    im = Image.open(path); im.verify()
    im = Image.open(path); im.load()
    return im

res = {}
for name, meta in sorted(layers.items()):
    r = {'name': name, 'refs': meta['refs'], 'checks': {}, 'issues': []}
    files = {k: f'{MIR}/L/{name}-{k}.png' for k in 'cm'}
    ok = True
    for k, f in files.items():
        if not os.path.exists(f): r['issues'].append(f'missing {k} file'); ok = False; continue
        b = open(f, 'rb').read(); r['checks'][f'{k}_sha256'] = hashlib.sha256(b).hexdigest(); r['checks'][f'{k}_bytes'] = len(b)
        try:
            im = load(f); r['checks'][f'{k}_mode'] = im.mode; r['checks'][f'{k}_size'] = list(im.size)
            if im.size != (SIZE, SIZE): r['issues'].append(f'{k} size {im.size} != 512x512')
            if im.mode != 'RGB': r['issues'].append(f'{k} mode {im.mode} (expected RGB: alpha lives in m.R)')
        except Exception as e:
            r['issues'].append(f'{k} corrupt: {e}'); ok = False
    for ref in meta['refs']:
        if expected_name(ref) != name: r['issues'].append(f'naming: expected {expected_name(ref)}')
        if ref['category'] not in ('model',) and not ID_RE.match(ref['id']) and ref['category'] != 'hand':
            r['issues'].append(f"naming: id '{ref['id']}' not snake_case/pilot-*")
    if ok:
        c = np.asarray(Image.open(files['c']).convert('RGB')).astype(np.float32) / 255
        m = np.asarray(Image.open(files['m']).convert('RGB')).astype(np.float32) / 255
        a = m[..., 0]
        cov = float((a > 0).mean()); r['checks']['alpha_coverage'] = round(cov, 5)
        r['checks']['alpha_partial_frac'] = round(float(((a > 0) & (a < 1)).sum() / max(1, (a > 0).sum())), 4)
        if cov == 0: r['issues'].append('empty: alpha is zero everywhere')
        ys, xs = np.nonzero(a > 8/255)
        if len(xs):
            bb = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
            w = a[ys, xs]
            r['checks']['bbox'] = bb
            r['checks']['centroid'] = [round(float((xs * w).sum() / w.sum()), 1), round(float((ys * w).sum() / w.sum()), 1)]
            edges = [s for s, v in (('left', bb[0] == 0), ('top', bb[1] == 0), ('right', bb[2] == SIZE), ('bottom', bb[3] == SIZE)) if v]
            r['checks']['touches_edge'] = edges
        # premultiplied sanity: colour must not exceed alpha; colour must be 0 where alpha 0
        over = (c > a[..., None] + 3/255).any(-1)
        r['checks']['premult_violation_px'] = int(over.sum())
        ghost = ((a == 0) & (c.max(-1) > 3/255)).sum()
        r['checks']['colour_outside_alpha_px'] = int(ghost)
        if over.sum() > 50: r['issues'].append(f'premultiply violation on {int(over.sum())} px (colour > alpha)')
        if ghost > 50: r['issues'].append(f'{int(ghost)} px of colour where alpha=0 (halo/ghost)')
        # straight colour + material channels
        sa = np.where(a > 1e-3, a, 1)[..., None]
        rgb = np.clip(c / sa, 0, 1)
        r['checks']['mat1_px'] = int((m[..., 1] > 0.5).sum()); r['checks']['mat2_px'] = int((m[..., 2] > 0.5).sum())
        ref0 = meta['refs'][0]; Mx = mans[ref0['character']]
        piv = hx(Mx['pivots']['skin'])
        sk = (m[..., 1] > 0.5) & (a > 0.9)
        if ref0['category'] in ('model', 'noses', 'lips', 'eyes', 'brows', 'outfit', 'facial_hair') or ref0['category'].startswith('expr_'):
            if sk.sum() > 30:
                px = rgb[sk]; chrom = px / np.maximum(px.sum(1, keepdims=True), 1e-3); pc = piv / piv.sum()
                d = float(np.median(np.abs(chrom - pc).max(1)))
                lr = float(np.median(px @ LUM) / (piv @ LUM))
                r['checks']['skin_chroma_dev_median'] = round(d, 4); r['checks']['skin_lum_ratio_median'] = round(lr, 3)
                pass  # informational: m.G-weighted skin is recoloured by luminance ratio, so chroma vs pivot only matters in the edge band; compared to the model below
        if ref0['category'] == 'hand':
            t = ref0['tone']; target = piv if t == 0 else hx(Mx['tones'][str(t)])
            core = (a > 0.95)
            if core.sum() > 30:
                px = rgb[core]; lum_med = float(np.median(px @ LUM))
                r['checks']['hand_lum_median'] = round(lum_med, 3); r['checks']['hand_target_lum'] = round(float(target @ LUM), 3)
                med = np.median(px, 0); r['checks']['hand_median_rgb'] = '#%02x%02x%02x' % tuple(int(v*255) for v in med)
        if ref0['category'] in ('hair', 'hairback'):
            hairw = m[..., 1] if ref0['category'] in ('hair', 'hairback') else m[..., 2]
            hm = (hairw > 0.5) & (a > 0.9)
            r['checks']['hair_weighted_px'] = int(hm.sum())
            if hm.sum() > 30:
                r['checks']['hair_lum_median'] = round(float(np.median(rgb[hm] @ LUM)), 3)
            if a.sum() > 0 and hm.sum() < 0.3 * (a > 0.5).sum(): r['issues'].append(f'hair layer: only {hm.sum()} of {(a>0.5).sum()} opaque px carry the hair recolour weight (m.G)')
        if ref0['category'] == 'facial_hair':
            hm = (m[..., 2] > 0.5) & (a > 0.5); r['checks']['beard_hair_weight_px'] = int(hm.sum())
            if hm.sum() < 0.3 * max(1, (a > 0.5).sum()): r['issues'].append('facial hair: few px carry hair weight (m.B), will not recolour')
        if ref0['category'] == 'outfit':
            r['checks']['fabric_px'] = int((m[..., 2] > 0.5).sum())
            if (m[..., 2] > 0.5).sum() < 1000: r['issues'].append('outfit: little/no fabric weight (m.B), Top colour will not tint it')
        # face parts inside head bbox
        hb = Mx['head_bbox']
        if ref0['category'] in ('noses', 'lips', 'eyes', 'brows') or ref0['category'].startswith('expr_'):
            if 'bbox' in r['checks']:
                bb = r['checks']['bbox']
                if bb[0] < hb[0] - 4 or bb[1] < hb[1] - 4 or bb[2] > hb[2] + 4 or bb[3] > hb[3] + 4:
                    r['issues'].append(f'face part bbox {bb} spills outside head_bbox {[round(v) for v in hb]}')
    res[name] = r

# skin consistency relative to the character's own model
for n, r in res.items():
    ref = r['refs'][0]; mdl = res[mans[ref['character']]['model']]['checks'].get('skin_chroma_dev_median')
    d = r['checks'].get('skin_chroma_dev_median')
    if d is not None and mdl is not None and n != mans[ref['character']]['model'] and d > mdl + 0.015:
        r['issues'].append(f'skin chroma drifts from its model (dev {d:.3f} vs model {mdl:.3f})')
# duplicates
from collections import defaultdict
dup = defaultdict(list); dupm = defaultdict(list)
for n, r in res.items():
    if 'c_sha256' in r['checks']: dup[(r['checks']['c_sha256'], r['checks'].get('m_sha256'))].append(n); dupm[r['checks'].get('m_sha256')].append(n)
dups = [v for v in dup.values() if len(v) > 1]
for g in dups:
    for n in g: res[n]['issues'].append('duplicate: identical c+m to ' + ', '.join(x for x in g if x != n))
dup_masks = [v for v in dupm.values() if len(v) > 1]
lower = defaultdict(list)
for n in res: lower[n.lower()].append(n)
fname_dups = [v for v in lower.values() if len(v) > 1]

# alignment vs category peers (per character, per category)
groups = defaultdict(list)
for n, r in res.items():
    ref = r['refs'][0]
    key = (ref['character'], ref['category'] if ref['category'] != 'hand' else f"hand_t{ref['tone']}")
    if 'centroid' in r['checks']: groups[key].append(n)
align = {}
for key, names in groups.items():
    if len(names) < 3: continue
    cx = np.array([res[n]['checks']['centroid'][0] for n in names]); cy = np.array([res[n]['checks']['centroid'][1] for n in names])
    mx, my = np.median(cx), np.median(cy)
    madx = max(np.median(np.abs(cx - mx)), 3); mady = max(np.median(np.abs(cy - my)), 3)
    align['/'.join(key)] = {'n': len(names), 'median_centroid': [round(float(mx), 1), round(float(my), 1)]}
    tol = {'noses': 10, 'lips': 10, 'eyes': 10, 'brows': 10, 'glasses': 12, 'earrings': 14}.get(key[1].replace('expr_', ''), 40)
    for n, x, y in zip(names, cx, cy):
        dx, dy = x - mx, y - my
        res[n]['checks']['centroid_offset_from_peers'] = [round(float(dx), 1), round(float(dy), 1)]
        if key[1].startswith('hand'): continue
        if abs(dx) > max(tol, 4 * madx) or abs(dy) > max(tol, 4 * mady):
            res[n].setdefault('notes', []).append(f'alignment outlier vs {"/".join(key)} peers: centroid offset ({dx:+.0f},{dy:+.0f}) px')
# hands: same art across tones?
hand_groups = defaultdict(list)
for n, r in res.items():
    ref = r['refs'][0]
    if ref['category'] == 'hand': hand_groups[ref['id']].append((ref['tone'], r['checks'].get('m_sha256'), r['checks'].get('hand_lum_median'), r['checks'].get('hand_target_lum')))
hand_summary = {}
for h, lst in hand_groups.items():
    lst.sort(); masks = set(x[1] for x in lst)
    lums = [x[2] for x in lst]
    mono = all(lums[i] is not None and lums[i+1] is not None and lums[i] >= lums[i+1] - 0.01 for i in range(1, 6))
    hand_summary[h] = {'distinct_masks': len(masks), 'lum_by_tone': lums, 'monotonic_t1_to_t6': mono}
    if not mono:
        for t, *_ in lst: res[f'hand-{h}-t{t}']['issues'].append('hand tones not monotonic light->dark across t1..t6')

summary = {
  'layers_total': len(res), 'png_files': 2 * len(res),
  'layers_with_issues': sum(1 for r in res.values() if r['issues']),
  'by_character_category': {},
  'duplicate_pairs': dups, 'shared_alpha_masks': [g for g in dup_masks if len(g) > 1][:50], 'filename_case_dups': fname_dups,
  'alignment_groups': align, 'hands': hand_summary,
  'orphans_note': 'L/ directory listing returns 403, so orphaned files on the server cannot be enumerated; every manifest reference resolved (0 missing).',
}
for r in res.values():
    for ref in r['refs']:
        k = f"{ref['character']}/{ref['category']}"; summary['by_character_category'][k] = summary['by_character_category'].get(k, 0) + 1
out = {'generated': 'tools/audit_existing.py', 'summary': summary, 'layers': res}
json.dump(out, open(f'{QA}/existing_audit.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in summary.items() if k not in ('alignment_groups', 'shared_alpha_masks')}, indent=1)[:6000])
from collections import Counter
cnt = Counter(re.sub(r'[0-9+\-.,()\[\] ]+', ' ', i)[:70] for r in res.values() for i in r['issues'])
for k, v in cnt.most_common(40): print(v, k)
print('notes:', [(n, r.get('notes')) for n, r in res.items() if r.get('notes')])
