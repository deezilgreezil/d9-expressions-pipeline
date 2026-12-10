"""D9 Track B pipeline: shared paths, templates and the 1254 -> 512 engine-layer (L) encoder."""
import json, os, hashlib
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/workspace/d9')
TB = ROOT / 'trackb'
SANDBOX = ROOT / 'sandbox' / 'studio'
LIVE = ROOT / 'live-mirror'
DUET = ROOT / 'supplied/extracted/mg/00 Specs and Briefs/DUET-STARTER-PACK-2026-12-06/DUET-STARTER-PACK'
MANPOOL = ROOT / 'supplied/extracted/pool/man/raw'
MASTER = 1254
PREVIEW = 512

def _tpl():
    w = json.load(open(DUET / 'approved-assets/glasses/manifest.json'))['templates']['3d:woman']
    m = json.load(open(MANPOOL / '3d-man-hair-job3-batch1-2026-12-06/manifest.json'))['templates']['3d:man']
    lw = json.load(open(LIVE / 'layers.json')); lm = json.load(open(LIVE / 'layers-man.json'))
    return {
        'woman': {'anchors': w['anchors'], 'head_bbox': w['head_bbox'], 'model': DUET / 'template/model.png',
                  'skin': DUET / 'template/skin.png', 'pivot_skin': lw['pivots']['skin'], 'pivot_hair': lw['pivots'].get('hair', '#2d2927')},
        'man': {'anchors': m['anchors'], 'head_bbox': m['head_bbox'], 'model': MANPOOL / '3d-man-pilot-job3-batch1-2026-12-06/sources/model.png',
                'skin': MANPOOL / '3d-man-pilot-job3-batch1-2026-12-06/sources/model-skin.png', 'pivot_skin': lm['pivots']['skin'], 'pivot_hair': lm['pivots'].get('hair', '#4e4948')},
    }
TEMPLATES = _tpl()

def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255

def load_template(ch):
    t = TEMPLATES[ch]
    rgba = np.asarray(Image.open(t['model']).convert('RGBA'), np.float32) / 255
    skin = np.asarray(Image.open(t['skin']).convert('L'), np.float32) / 255
    return rgba, skin

def box(ch, rel):
    """relative [x0,y0,x1,y1] -> master px"""
    return [int(round(v * MASTER)) for v in rel]

def encode_L(rgba, mat1=None, mat2=None):
    """master straight RGBA float (H,W,4) + straight material weights -> 512 c (premultiplied RGB) and m (alpha, mat1, mat2) uint8.
    Resampling happens in premultiplied space; materials are resampled straight (matches the live L export, verified on man-hair-afro)."""
    a = rgba[..., 3]
    pre = rgba[..., :3] * a[..., None]
    rs = lambda c: np.asarray(Image.fromarray(np.ascontiguousarray(c, np.float32), 'F').resize((PREVIEW, PREVIEW), Image.BOX))
    A = np.clip(rs(a), 0, 1)
    c = np.minimum(np.clip(np.stack([rs(pre[..., k]) for k in range(3)], -1), 0, 1), A[..., None])
    z = np.zeros_like(a)
    m1 = np.clip(rs(mat1 if mat1 is not None else z), 0, 1); m2 = np.clip(rs(mat2 if mat2 is not None else z), 0, 1)
    cu = np.rint(c * 255).astype(np.uint8); mu = np.rint(np.stack([A, m1, m2], -1) * 255).astype(np.uint8)
    mu[mu[..., 0] == 0] = 0; cu[mu[..., 0] == 0] = 0
    return cu, mu

def save_L(name, c, m, outdir=None):
    d = Path(outdir or (SANDBOX / 'L')); d.mkdir(parents=True, exist_ok=True)
    Image.fromarray(c, 'RGB').save(d / f'{name}-c.png', optimize=True)
    Image.fromarray(m, 'RGB').save(d / f'{name}-m.png', optimize=True)
    return [str(d / f'{name}-c.png'), str(d / f'{name}-m.png')]

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()
