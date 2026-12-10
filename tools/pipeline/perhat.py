"""One mask per hat (owner call, Dec 10 2026). Builds a hair-suppression mask from EACH headwear's own shape:
hair is hidden above the hat's own lower contour inside its columns, and above the hat's edge height beside it.
Inputs are read-only (04 Approved Pool man hats, 00 Specs reissue woman hats batch 2, Track B durag/headwrap masters).
Outputs: 1254 masks in trackb/perhat/, 512 S layers in sandbox/studio/L (<name>-suphat), trackb/perhat/perhat.json."""
import sys, json, shutil
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
from scipy import ndimage as ndi
OUT = TB / 'perhat'; OUT.mkdir(exist_ok=True)
REISSUE = ROOT / 'supplied/extracted/reissue-woman-headwear-b2'   # unzip copy (git-ignored) of the 00 Specs reissue batch 2 (read-only source zip)
SRCZIP = ROOT / 'supplied/drive/modular-generator/00 Specs and Briefs/D9-REISSUE-3d-woman-headwear-batch2-hats-only-2026-12-09.zip'

def perhat_suppression(alpha, inset=12, edge_w=24, feather=3.0, min_area=400, slope=0.45):
    on = alpha > 0.5
    lab, n = ndi.label(on)
    if n > 1:
        sizes = ndi.sum(on, lab, range(1, n + 1)); on = np.isin(lab, 1 + np.where(sizes >= min_area)[0])
    H, W = on.shape; cols = np.where(on.any(0))[0]; x0, x1 = int(cols.min()), int(cols.max())
    prof = np.full(W, -1.0)
    for x in cols: prof[x] = np.where(on[:, x])[0].max()
    inside = np.arange(W); good = prof >= 0
    prof[x0:x1 + 1] = np.interp(inside[x0:x1 + 1], inside[good], prof[good])     # columns with gaps inside the hat
    left = float(np.median(prof[x0:x0 + edge_w])); right = float(np.median(prof[x1 - edge_w + 1:x1 + 1]))
    lim = prof.copy(); xs = np.arange(W)
    # beside the hat the limit slopes down outward (hair bulges out under the brim and rounds off), instead of a flat cut
    lim[:x0] = left + slope * (x0 - xs[:x0]); lim[x1 + 1:] = right + slope * (xs[x1 + 1:] - x1)
    yy = np.arange(H)[:, None]
    S = (yy < (lim - inset)[None, :]).astype(np.float32)
    S = np.clip(ndi.gaussian_filter(S, feather), 0, 1)
    return S, {'x0': x0, 'x1': x1, 'lower_edge_left': left, 'lower_edge_right': right, 'lower_edge_min': float(prof[x0:x1 + 1].min()), 'lower_edge_max': float(prof[x0:x1 + 1].max())}

def L_overlay(rgba):
    return encode_L(rgba)

def L_S(S):
    return encode_L(np.dstack([np.zeros(S.shape + (3,), np.float32), S]))

log = {'method': 'perhat_suppression(inset=12, edge_w=24, feather=3, slope=0.45 beside the hat) at 1254', 'man': {}, 'woman_reissue': {}, 'wrap': {}}
# 1. man approved hats
wp = MANPOOL / '3d-man-headwear-job3-batch1-2026-12-06/parts'
for d in sorted(wp.iterdir()):
    dl = d / 'headwear/delta.png'
    a = np.asarray(Image.open(dl).convert('RGBA'), np.float32)[..., 3] / 255
    S, info = perhat_suppression(a)
    Image.fromarray(np.uint8(S * 255)).save(OUT / f'man-{d.name}-suphat.png')
    shared = np.asarray(Image.open(d / 'headwear/hair-suppression.png').convert('L'), np.float32) / 255
    c, m = L_S(S); save_L(f'man-headwear-{d.name}-suphat', c, m)
    log['man'][d.name] = {**info, 'src': str(dl), 'src_sha256': sha(dl), 'weight_px_1254': int((S > 0.5).sum()), 'shared_weight_px_1254': int((shared > 0.5).sum())}
# 2. woman reissue hats (CANDIDATE, batch 2) - same shared-mask issue (all 5 masks byte-identical)
if not REISSUE.exists():
    import zipfile; zipfile.ZipFile(SRCZIP).extractall(REISSUE)
names = {'headwear': 'beanie', 'headwear_beret': 'beret', 'headwear_bucket': 'bucket', 'headwear_cap': 'cap', 'headwear_fedora': 'fedora', 'shawl_bow': 'shawl_bow'}
for src, nm in names.items():
    d = REISSUE / 'parts' / src; dl = d / 'delta.png'
    rgba = np.asarray(Image.open(dl).convert('RGBA'), np.float32) / 255
    c, m = L_overlay(rgba); save_L(f'woman-headwear-rw_{nm}', c, m)
    ent = {'src': SRCZIP.name + '::parts/' + src + '/delta.png', 'src_sha256': sha(dl)}
    if (d / 'hair-suppression.png').exists():
        shared = np.asarray(Image.open(d / 'hair-suppression.png').convert('L'), np.float32) / 255
        c, m = L_S(shared); save_L(f'woman-headwear-rw_{nm}-sup', c, m)
        S, info = perhat_suppression(rgba[..., 3])
        Image.fromarray(np.uint8(S * 255)).save(OUT / f'woman-rw_{nm}-suphat.png')
        c, m = L_S(S); save_L(f'woman-headwear-rw_{nm}-suphat', c, m)
        ent.update(info); ent['weight_px_1254'] = int((S > 0.5).sum()); ent['shared_weight_px_1254'] = int((shared > 0.5).sum())
    else: ent['note'] = 'no suppression supplied (bow sits on top of the hair); none added'
    log['woman_reissue'][nm] = ent
# 3. wrap rule: durag (man) and headwrap (woman) get a contour mask; the engine hides all hair unless the hair is tagged long
for ch, v in (('man', 'durag'), ('woman', 'headwrap')):
    mp = TB / 'candidates' / f'{ch}-headwear-{v}' / 'master.png'
    a = np.asarray(Image.open(mp).convert('RGBA'), np.float32)[..., 3] / 255
    S, info = perhat_suppression(a, inset=6)
    Image.fromarray(np.uint8(S * 255)).save(OUT / f'{ch}-{v}-suphat.png')
    c, m = L_S(S); save_L(f'{ch}-headwear-{v}-suphat', c, m)
    log['wrap'][v] = {**info, 'weight_px_1254': int((S > 0.5).sum()), 'rule': 'wrap: contour mask when hair.length == long, else hide all hair'}
json.dump(log, open(OUT / 'perhat.json', 'w'), indent=1)
for k in ('man', 'woman_reissue', 'wrap'):
    print(k, {n: (e.get('lower_edge_min'), e.get('lower_edge_left'), e.get('lower_edge_right'), e.get('weight_px_1254'), e.get('shared_weight_px_1254')) for n, e in log[k].items()})
