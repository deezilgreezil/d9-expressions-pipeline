"""D9-GROK-003 hero layers: encode 1254 (master-size) engine layers for the Phase 1 hero stickers, so the real engine
(sandbox d9core.candidate.js, which is size-generic: S = M.size) renders heroes at native 1254 (MODULAR-ENGINE-v2 B7: export
re-renders at master size). Sources are read-only: approved 1254 templates, approved man hair + man expressions, approved woman hair,
and the Track B hero garments. Output: sandbox/studio/L1254/*.png (git-ignored, rebuildable) + sandbox/studio/hero-<ch>-1254.json."""
import sys, json, glob
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
OUT = SANDBOX / 'L1254'; OUT.mkdir(parents=True, exist_ok=True)
EXPR = glob.glob(str(ROOT / 'supplied/extracted/pool/man/expr/*/parts'))[0]
WHAIR = glob.glob(str(ROOT / 'supplied/extracted/pool/woman/hair/*/parts'))[0]
MHAIR = MANPOOL / '3d-man-hair-job3-batch1-2026-12-06/parts'
def rd(p, mode='L'): return np.asarray(Image.open(p).convert(mode), np.float32) / 255
def enc(rgba, m1=None, m2=None):
    a = rgba[..., 3]; z = np.zeros_like(a)
    c = np.clip(rgba[..., :3] * a[..., None], 0, 1)
    m = np.stack([a, m1 if m1 is not None else z, m2 if m2 is not None else z], -1)
    cu = np.rint(c * 255).astype(np.uint8); mu = np.rint(np.clip(m, 0, 1) * 255).astype(np.uint8); mu[mu[..., 0] == 0] = 0; cu[mu[..., 0] == 0] = 0
    return cu, mu
def save(name, rgba, m1=None, m2=None):
    c, m = enc(rgba, m1, m2)
    Image.fromarray(c, 'RGB').save(OUT / f'{name}-c.png', compress_level=1); Image.fromarray(m, 'RGB').save(OUT / f'{name}-m.png', compress_level=1)
    return name

def clean_hair_front(delta, tpl, ch, hairw):
    """Track A fix (sandbox derivative; the approved file is untouched): drop template-garment residue (jacket edge lines and
    speckle) from an approved hair FRONT delta. Residue = pixels in the garment region (template non-skin below the chin) whose
    hair material weight is < 0.5, plus leftover pieces there under 400 px that are not connected to the hair above the chin."""
    from scipy import ndimage as ndi
    a = delta[..., 3]; ny = int((TEMPLATES[ch]['anchors']['mouth_box'][3] + 0.05) * MASTER)
    _, tskin = load_template(ch)
    gar = (tskin < 0.2) & (np.arange(MASTER)[:, None] > ny) & (tpl[..., 3] > 0.5)
    drop = gar & (a > 0) & (hairw < 0.5)
    keep = (a > 0.05) & ~drop
    lab, n = ndi.label(keep); top = set(np.unique(lab[:ny][keep[:ny]]).tolist()) - {0}
    sizes = ndi.sum(keep, lab, range(1, n + 1)) if n else []
    ok = np.isin(lab, list(top) + [i + 1 for i, s in enumerate(sizes) if s >= 400])
    drop2 = gar & (a > 0) & ~ok & ~drop
    kept = (a > 0.05) & ~(drop | drop2)
    inside = ndi.binary_fill_holes(ndi.binary_closing(kept, iterations=3)) & (drop | drop2)   # low-weight shading inside a braid is hair, not residue
    drop, drop2 = drop & ~inside, drop2 & ~inside
    out = delta.copy(); out[..., 3] = np.where(drop | drop2, 0, a)
    return out, {'restored_inside_hair': int(inside.sum()), 'residue_px_dropped': int((drop | drop2).sum()), 'low_hair_material': int(drop.sum()), 'small_disconnected': int(drop2.sum()), 'garment_region_hair_px_kept': int((gar & (out[..., 3] > 0)).sum())}

log = {}
live = {'woman': json.load(open(SANDBOX / 'layers.json')), 'man': json.load(open(SANDBOX / 'layers-man.json'))}
M = {}
for ch in ('woman', 'man'):
    tpl, skin = load_template(ch)
    a = tpl[..., 3]; ny = int(TEMPLATES[ch]['anchors']['neck_base'][0][1] * MASTER)
    fab = a * (1 - skin) * (np.arange(MASTER)[:, None] > ny - 10)
    L = live[ch]
    M[ch] = {'size': MASTER, 'character': ch, 'model': save(f'{ch}-model-1254', tpl, skin, fab), 'parts': {k: [] for k in L['parts']},
             'head_bbox': list(TEMPLATES[ch]['head_bbox']), 'pivots': L['pivots'], 'tones': L['tones'], 'hair_colors': L['hair_colors'],
             'engine': L.get('engine'), 'sandbox': 'Grok sandbox 1254 hero manifest (D9-GROK-003). Not for production.'}
    # validation vs the live 512 model layer
    lm = np.asarray(Image.open(SANDBOX / 'L' / f'{L["model"]}-m.png'), np.float32) / 255
    c5, m5 = encode_L(tpl, skin, fab)
    log[f'{ch}_model_vs_live512'] = {k: round(float(np.abs(m5[..., i] / 255 - lm[..., i]).mean() * 255), 3) for i, k in enumerate(('alpha', 'skin', 'fabric'))}
# man hair (approved) and woman hair (approved, recoloured pack)
for ch, root in (('man', MHAIR), ('woman', Path(WHAIR))):
    piv = {p['id']: p.get('pivot') for p in live[ch]['parts']['hair']}
    for d in sorted(Path(root).iterdir()):
        f = d / 'front'
        if not (f / 'delta.png').exists(): continue
        dl = rd(f / 'delta.png', 'RGBA')
        if ch == 'woman':
            dl, info = clean_hair_front(dl, load_template(ch)[0], ch, rd(f / 'hair.png')); log[f'woman_hair_clean_{d.name}'] = info
        ent = {'id': d.name, 'L': save(f'{ch}-hair-{d.name}-1254', dl, rd(f / 'hair.png'), rd(f / 'skin.png') if (f / 'skin.png').exists() else None),
               'pivot': piv.get(d.name) or live[ch]['pivots'].get('hair'), 'status': 'APPROVED (pool part, re-encoded at 1254 in the sandbox)'}
        b = d / 'back'
        if (b / 'delta.png').exists():
            br = rd(b / 'delta.png', 'RGBA')
            if br[..., 3].max() > 0: ent['B'] = save(f'{ch}-hair-{d.name}-back-1254', br, rd(b / 'hair.png'))
        M[ch]['parts']['hair'].append(ent)
# man expressions (approved): eyes / lips / brows region deltas, G = skin
for e in sorted(Path(EXPR).iterdir()):
    for part, cat in (('eyes', 'eyes'), ('lips', 'lips'), ('brows', 'brows')):
        p = e / part
        if (p / 'delta.png').exists():
            M['man']['parts'][cat].append({'id': 'expr-' + e.name, 'L': save(f'man-expr-{e.name}-{part}-1254', rd(p / 'delta.png', 'RGBA'), rd(p / 'skin.png')), 'status': 'APPROVED (pool part)'})
# Track B: hero garments + accepted pilot parts that have 1254 masters
for d in sorted((TB / 'candidates').iterdir()):
    if not (d / 'master.png').exists(): continue
    ch, cat, var = d.name.split('-', 2)
    if cat not in ('outfit', 'hair', 'facial_hair', 'necklaces', 'earrings', 'glasses'): continue
    m1 = rd(d / 'mat1.png') if (d / 'mat1.png').exists() else None; m2 = rd(d / 'mat2.png') if (d / 'mat2.png').exists() else None
    ent = {'id': 'gk_' + var, 'L': save(f'{ch}-{cat}-{var}-1254', rd(d / 'master.png', 'RGBA'), m1, m2), 'status': 'CANDIDATE', 'source': 'grok-trackb'}
    if cat == 'hair':
        q = json.load(open(sorted(d.glob('qa-a*.json'))[-1])); ent['pivot'] = q.get('hair_pivot')
        if (d / 'master-back.png').exists(): ent['B'] = save(f'{ch}-hair-{var}-back-1254', rd(d / 'master-back.png', 'RGBA'), rd(d / 'mat1-back.png') if (d / 'mat1-back.png').exists() else None)
    M[ch]['parts'].setdefault(cat, []).append(ent)
for ch in M:
    json.dump(M[ch], open(SANDBOX / f'hero-{ch}-1254.json', 'w'), indent=1)
    print(ch, {k: [p['id'] for p in v] for k, v in M[ch]['parts'].items() if v})
print(log)
json.dump(log, open(TB / 'heroes_layers_log.json', 'w'), indent=1)
