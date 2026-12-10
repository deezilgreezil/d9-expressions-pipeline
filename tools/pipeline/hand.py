"""Sign-hand sticker: key the white background (flood fill from the border, so enclosed gaps between fingers that are
NOT connected to the border stay opaque only if they are not near-white), fit to the approved hand framing
(bottom-anchored, same height as hand-zpb), split skin vs sleeve, and bake the 7 tone stickers with the engine's own
luminance-ratio recolour (as the approved hands are baked). Usage: hand.py <id> <raw> [attempt]"""
import sys, json
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
from scipy import ndimage as ndi
from process import skin_prob
hid, raw = sys.argv[1], sys.argv[2]; att = int(sys.argv[3]) if len(sys.argv) > 3 else 1
out = TB / 'candidates' / f'hand-{hid}'; out.mkdir(parents=True, exist_ok=True)
g = np.asarray(Image.open(raw).convert('RGB'), np.float32) / 255
near = g.min(-1) > 0.90
lab, _ = ndi.label(near); border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
# enclosed near-white pockets (between fingers) are background too when they are large and pure white
pockets = near & ~bg; pl, pn = ndi.label(pockets)
for i in range(1, pn + 1):
    reg = pl == i
    if reg.sum() > 400 and g[reg].min() > 0.93: bg |= reg
fg = ~bg
fg = ndi.binary_opening(fg, iterations=1); l2, n2 = ndi.label(fg); sz = ndi.sum(fg, l2, range(1, n2 + 1)); fg = l2 == (np.argmax(sz) + 1)
alpha = np.clip(ndi.gaussian_filter(fg.astype(np.float32), 0.8), 0, 1); alpha[ndi.binary_erosion(fg)] = 1
wh = np.clip((1 - g.min(-1)) / 0.15, 0, 1); edge = alpha < 1; alpha[edge] = np.minimum(alpha[edge], np.maximum(wh[edge], 0))
col = g.copy(); e = alpha > 0.02; col[e] = np.clip((g[e] - (1 - alpha[e, None])) / alpha[e, None], 0, 1)
# fit to the approved framing
ref = np.asarray(Image.open(LIVE / 'L/hand-zpb-t0-m.png'))[..., 0]
rb = Image.fromarray(ref).getbbox(); refh = rb[3] - rb[1]
ys, xs = np.where(alpha > 0.5); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
rgba = Image.fromarray(np.uint8(np.dstack([col, alpha]) * 255)).crop(bb)
sc = refh / (bb[3] - bb[1]); nw, nh = max(1, round(rgba.width * sc)), refh
rgba = rgba.resize((nw, nh), Image.LANCZOS)
can = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); can.paste(rgba, (256 - nw // 2, 512 - nh), rgba)
A = np.asarray(can, np.float32) / 255; rgb, al = A[..., :3], A[..., 3]
sat = (rgb.max(-1) - rgb.min(-1)) / np.maximum(rgb.max(-1), 1e-3); lumh = rgb @ np.array([.2126, .7152, .0722], np.float32)
sleeve = (sat < 0.18) & (lumh < 0.40)   # the charcoal knit cuff; everything else on the hand is skin (nails included, as in the approved hands)
sleeve = ndi.binary_closing(ndi.binary_opening(sleeve, iterations=1), iterations=2)
sp = np.clip(ndi.gaussian_filter((~sleeve).astype(np.float32), 0.7), 0, 1) * (al > 0)
M = json.load(open(LIVE / 'layers.json')); pivot = hexrgb(M['pivots']['skin']); LUMv = np.array([.2126, .7152, .0722], np.float32)
pl_ = max(float(pivot @ LUMv), 1e-3)
qa = {'id': f'hand-{hid}', 'attempt': att, 'raw': raw, 'fit_scale': round(sc, 3), 'bbox_512': list(can.getbbox()), 'ref_bbox_512': list(rb),
      'skin_px': int((sp > 0.5).sum()), 'alpha_px': int((al > 0).sum()), 'issues': [], 'notes': []}
if Image.fromarray(np.uint8(al * 255)).getbbox()[3] != 512: qa['issues'].append('hand does not reach the bottom edge (sleeve must enter from the bottom)')
files = []
for t in [None] + list(M['tones'].keys()):
    o = rgb.copy()
    if t:
        tg = hexrgb(M['tones'][t]); ratio = (rgb @ LUMv) / pl_
        o = rgb * (1 - sp[..., None]) + np.clip(tg[None, None] * ratio[..., None], 0, 1) * sp[..., None]
    c, m = encode_L(np.dstack([o, al]) if False else np.dstack([o, al]), sp, sp)
    # stickers are drawn at 512 directly: encode without resampling
    c = np.uint8(np.rint(np.clip(o * al[..., None], 0, 1) * 255)); m = np.uint8(np.rint(np.dstack([al, sp, sp]) * 255)); m[m[..., 0] == 0] = 0
    files += save_L(f'hand-gk_{hid}-t{t or 0}', c, m)
qa['files'] = files; qa['auto_pass'] = not qa['issues']
Image.fromarray(np.uint8(np.dstack([rgb, al]) * 255)).save(out / 'master-512.png')
json.dump(qa, open(out / f'qa-a{att}.json', 'w'), indent=1); print(json.dumps({k: qa[k] for k in ('id', 'fit_scale', 'bbox_512', 'ref_bbox_512', 'skin_px', 'issues')}))
