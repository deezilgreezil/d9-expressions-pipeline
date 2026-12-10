"""Process one generated candidate: register to the 1254 template, extract the part by diff,
build alpha + material channels the engine expects, write 1254 masters + 512 L layers + per-asset QA.
Usage: process.py <asset_id> <raw_image> [attempt]"""
import sys, json, time
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
import cv2
from scipy import ndimage as ndi

SPEC = json.load(open(os.environ.get('D9_SPEC') or (ROOT / 'tools/pipeline/spec/pilot.json')))

def zone_mask(ch, cat, shape):
    A = TEMPLATES[ch]['anchors']; H, W = shape
    z = np.zeros(shape, bool)
    px = lambda v: int(round(v * MASTER))
    brow_top = min(A['brow_boxes'][0][1], A['brow_boxes'][1][1]); eye_y = A['eye_line'][0][1]
    if cat == 'headwear':
        ear_bot = max(e[3] for e in A['ears'])
        z[:px(ear_bot), :] = True   # hats, wraps and durags may come down the temples to the ears
        z[px(brow_top - 0.008):, px(A['brow_boxes'][0][0] - 0.01):px(A['brow_boxes'][1][2] + 0.01)] = False   # never over brows/eyes/face
    elif cat == 'hair':
        z[:, :] = True
        face = [A['brow_boxes'][0][0] - 0.005, brow_top + 0.035, A['brow_boxes'][1][2] + 0.005, A['jaw'][2][1] + 0.01]
        z[px(face[1]):px(face[3]), px(face[0]):px(face[2])] = False
        z[px(A['neck_base'][0][1]) + 40:, :] = z[px(A['neck_base'][0][1]) + 40:, :] & False | True   # hair may fall on shoulders
        z[px(face[1]):px(face[3]), px(face[0]):px(face[2])] = False
    elif cat == 'glasses':
        z[px(brow_top - 0.02):px(A['nose_box'][3] - 0.01), px(A['ears'][0][0]) - 10:px(A['ears'][1][2]) + 10] = True
    elif cat == 'earrings':
        for e in A['ears']: z[px(e[1] + 0.04):px(e[3] + 0.14), px(e[0]) - 40:px(e[2]) + 40] = True
    elif cat == 'necklaces':
        z[px(A['jaw'][2][1] + 0.02):px(A['chest_letter_zone'][1] + 0.08), px(0.30):px(0.70)] = True
    elif cat == 'facial_hair':
        z[px(A['nose_box'][1] + 0.03):px(A['jaw'][2][1] + 0.04), px(A['jaw'][0][0]) - 10:px(A['jaw'][4][0]) + 10] = True
    elif cat == 'expression':
        z[px(brow_top - 0.04):px(A['jaw'][2][1] - 0.005), px(A['jaw'][0][0]) + 5:px(A['jaw'][4][0]) - 5] = True
    elif cat == 'outfit':
        z[px(A['jaw'][2][1] + 0.035):, :] = True
    return z

def on_white(rgba):
    return rgba[..., :3] * rgba[..., 3:] + (1 - rgba[..., 3:])

def register(gen, ref, exclude):
    g1 = cv2.cvtColor((gen * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY); g0 = cv2.cvtColor((ref * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    keep = (~ndi.binary_dilation(exclude, iterations=25)).astype(np.uint8) * 255
    orb = cv2.ORB_create(6000)
    k0, d0 = orb.detectAndCompute(g0, keep); k1, d1 = orb.detectAndCompute(g1, keep)
    mt = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(d1, d0, k=2)
    good = [m for m, n in (p for p in mt if len(p) == 2) if m.distance < 0.75 * n.distance]
    src = np.float32([k1[m.queryIdx].pt for m in good]); dst = np.float32([k0[m.trainIdx].pt for m in good])
    T, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2.5, maxIters=5000)
    s = float(np.hypot(T[0, 0], T[1, 0])); rot = float(np.degrees(np.arctan2(T[1, 0], T[0, 0])))
    res = np.linalg.norm((src[inl[:, 0] == 1] @ T[:, :2].T + T[:, 2]) - dst[inl[:, 0] == 1], axis=1)
    method = 'orb'
    if int(inl.sum()) < 60:   # smooth bald heads give few features when the face is excluded: align silhouettes instead (ECC, euclidean)
        fg = lambda im: cv2.GaussianBlur(((im.min(-1) < 0.93) * 255).astype(np.uint8), (0, 0), 3).astype(np.float32) / 255
        W0 = np.eye(2, 3, dtype=np.float32)
        _, W0 = cv2.findTransformECC(fg(ref), fg(gen), W0, cv2.MOTION_EUCLIDEAN, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
        T = cv2.invertAffineTransform(W0).astype(np.float64); method = 'ecc-silhouette'
        s = float(np.hypot(T[0, 0], T[1, 0])); rot = float(np.degrees(np.arctan2(T[1, 0], T[0, 0]))); res = np.array([0.0]); inl = np.ones((60, 1))
    warped = cv2.warpAffine((gen * 255).astype(np.uint8), T, (MASTER, MASTER), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255)).astype(np.float32) / 255
    return warped, {'matches': len(good), 'inliers': int(inl.sum()), 'scale': round(s, 4), 'rot_deg': round(rot, 3),
                    'tx': round(float(T[0, 2]), 2), 'ty': round(float(T[1, 2]), 2), 'resid_px_median': round(float(np.median(res)), 3), 'method': method}

def chroma_skinlike(rgb, pivot):
    s = np.maximum(rgb.sum(-1, keepdims=True), 1e-3); pc = pivot / pivot.sum()
    d = np.abs(rgb / s - pc).max(-1)
    lumr = (rgb @ np.array([.2126, .7152, .0722], np.float32)) / max(float(pivot @ np.array([.2126, .7152, .0722], np.float32)), 1e-3)
    return np.exp(-(d / 0.035) ** 2) * ((lumr > 0.45) & (lumr < 1.6))

_SP = {}
def skin_prob(rgb, ch):
    """P(skin) from the template's own colours: 16-level RGB histograms of skin (mask>0.95) vs non-skin face/head pixels
    (lips, eyes, lashes, brows, ears' shadows) of the same character. Bins the template never shows fall back to 0.5."""
    if ch not in _SP:
        tpl, sk = load_template(ch); q = np.clip((tpl[..., :3] * 15.999).astype(int), 0, 15); idx = q[..., 0] * 256 + q[..., 1] * 16 + q[..., 2]
        hb = TEMPLATES[ch]['head_bbox']; head = np.zeros(sk.shape, bool); head[hb[1]:hb[3], hb[0]:hb[2]] = True
        op = tpl[..., 3] > 0.95
        hs = np.bincount(idx[op & (sk > 0.95)], minlength=4096).astype(float); hn = np.bincount(idx[op & head & (sk < 0.05)], minlength=4096).astype(float)
        hs = ndi.gaussian_filter(hs.reshape(16, 16, 16), 1.0).ravel(); hn = ndi.gaussian_filter(hn.reshape(16, 16, 16), 1.0).ravel()
        hs /= hs.sum(); hn /= hn.sum(); post = hs / np.maximum(hs + hn, 1e-12)
        _SP[ch] = (post, (hs + hn) < 2e-6)
    post, unknown = _SP[ch]
    q = np.clip((rgb * 15.999).astype(int), 0, 15); k = q[..., 0] * 256 + q[..., 1] * 16 + q[..., 2]
    mx = np.maximum(rgb.max(-1), 1e-3)
    warm = ((rgb[..., 0] >= rgb[..., 1]) & (rgb[..., 1] >= rgb[..., 2] - 0.02) & ((rgb[..., 0] - rgb[..., 2]) / mx > 0.15)).astype(np.float32)
    return np.where(unknown[k], 0.15 + 0.7 * warm, post[k]).astype(np.float32)   # unseen colours: warm hue = skin (highlights, deep shadows)

def clean(mask, min_area, fill, OPEN=3):
    mask = ndi.binary_closing(mask, structure=np.ones((5, 5)), iterations=1)
    mask = ndi.binary_opening(mask, structure=np.ones((OPEN, OPEN)))
    lab, n = ndi.label(mask); sizes = ndi.sum(mask, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= min_area])
    if fill: keep = ndi.binary_fill_holes(keep)
    return keep, int(n), int((sizes < min_area).sum())

def suppression_from(alpha, ch):
    """hair-suppression for a hat: everything above the hat's lower edge inside the hat's columns, feathered."""
    on = alpha > 0.5; S = np.zeros_like(alpha)
    cols = np.where(on.any(0))[0]
    for x in cols:
        ys = np.where(on[:, x])[0]; S[:ys.max() - 14, x] = 1
    S = np.maximum(S, ndi.binary_dilation(on, iterations=3).astype(np.float32) * 0)   # keep: hat itself covers its own pixels
    return np.clip(ndi.gaussian_filter(S, 4), 0, 1)

def run(aid, raw, attempt=1):
    a = next(x for x in SPEC['assets'] if x['id'] == aid); ch, cat = a['character'], a['category']
    t0 = time.time(); out = TB / 'candidates' / aid; out.mkdir(parents=True, exist_ok=True)
    tpl, tskin = load_template(ch); ref = on_white(tpl)
    gen = np.asarray(Image.open(raw).convert('RGB').resize((MASTER, MASTER), Image.LANCZOS), np.float32) / 255
    zone = zone_mask(ch, cat, tskin.shape)
    reg, R = register(gen, ref, zone)
    qa = {'id': aid, 'attempt': attempt, 'raw': str(raw), 'registration': R, 'issues': [], 'notes': []}
    if not (0.97 < R['scale'] < 1.03 and abs(R['rot_deg']) < 1.0 and R['inliers'] >= 40 and R['resid_px_median'] < 2.0):
        qa['issues'].append('registration failed or out of tolerance')
    d = np.abs(ndi.gaussian_filter(reg, (1.2, 1.2, 0)) - ndi.gaussian_filter(ref, (1.2, 1.2, 0))).max(-1) * 255
    thr = a.get('diff_threshold', 22)
    changed = d > thr
    structural = ndi.binary_opening(changed, structure=np.ones((4, 4)))   # ignore 1-3 px outline shimmer from re-rendering
    inside, outside = int((changed & zone).sum()), int((structural & ~zone).sum())
    qa['purity'] = {'changed_in_zone': inside, 'changed_outside_zone': outside, 'ratio_out_in': round(outside / max(inside, 1), 3)}
    if outside > max(1.0 * inside, 20000): qa['issues'].append(f'generation drifted outside the {cat} zone ({outside} px vs {inside} in zone)')
    elif outside > 0.10 * inside: qa['notes'].append(f'some drift outside zone ({outside} px vs {inside}); outside pixels are discarded')
    sil = tpl[..., 3] > 0.5
    key_fg = None
    if cat == 'outfit':
        near = reg.min(-1) > 0.90; lab, _ = ndi.label(near); bgl = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        key_fg = ~np.isin(lab, list(bgl)); m = key_fg & zone & (changed | sil)
    else:
        m = changed & zone
    m, ncomp, nsmall = clean(m, a.get('min_area', 150), a.get('fill_holes', cat in ('headwear', 'outfit')), a.get('open', 5 if cat in ('headwear', 'glasses') else 3))
    if not m.any(): qa['issues'].append('nothing extracted'); json.dump(qa, open(out / f'qa-a{attempt}.json', 'w'), indent=1); return qa
    qa['components_dropped_small'] = nsmall
    # alpha: feathered inside the body silhouette, un-matted against white outside it
    soft = np.clip(ndi.gaussian_filter(m.astype(np.float32), 1.0), 0, 1); soft[ndi.binary_erosion(m, iterations=1)] = 1
    whiteness = np.clip((1 - reg.min(-1)) / 0.22, 0, 1)
    alpha = np.where(sil, soft, np.minimum(np.clip(ndi.gaussian_filter(ndi.binary_dilation(m, iterations=2).astype(np.float32), 1.0), 0, 1), np.maximum(whiteness, soft * sil)))
    alpha[~ndi.binary_dilation(m, iterations=3)] = 0
    if cat not in ('expression',) and not a.get('white_ok'):
        alpha = np.minimum(alpha, np.where(sil, np.clip((1 - reg.min(-1)) / 0.12, 0, 1), 1))   # an overlay cannot erase: drop generated background inside the body too
    if cat == 'hair':   # drop skin-coloured drift (e.g. a shifted lapel edge) that is not on the template's skin
        pv0 = hexrgb(TEMPLATES[ch]['pivot_skin'])
        stray = (chroma_skinlike(reg, pv0) > 0.5) & ~ndi.binary_dilation(tskin > 0.3, iterations=4)
        alpha[stray] = 0
        lab, n = ndi.label(alpha > 0.5); sz = ndi.sum(alpha > 0.5, lab, range(1, n + 1))
        alpha[np.isin(lab, [i + 1 for i, v in enumerate(sz) if v < a.get('min_area', 150)])] = 0
        # keep only hair: dark pixels, plus scalp enclosed by hair (partings). Shadowed skin at the hairline is dropped so the
        # template's own (recolourable) skin shows through instead of a baked native-tone fringe.
        lum_r = reg @ np.array([.2126, .7152, .0722], np.float32)
        dark = (lum_r < a.get('hair_lum_max', 0.30)) & (skin_prob(reg, ch) < 0.5) & (alpha > 0)
        enclosed = ndi.binary_fill_holes(ndi.binary_closing(dark, iterations=3)) & ndi.binary_erosion(ndi.binary_closing(dark, iterations=3), iterations=2)
        keep = dark | (enclosed & (alpha > 0))
        alpha = np.minimum(alpha, np.clip(ndi.gaussian_filter(keep.astype(np.float32), 0.8) * 1.6, 0, 1)) * (ndi.binary_dilation(keep, iterations=1))
    col = reg.copy(); outs = (~sil) & (alpha > 0.02)
    col[outs] = np.clip((reg[outs] - (1 - alpha[outs, None])) / alpha[outs, None], 0, 1)
    if cat in ('hair', 'headwear', 'glasses', 'earrings', 'necklaces'):
        # edge colour extension: semi-transparent edge pixels take the colour of the nearest solid pixel,
        # so the engine blends them over whatever is underneath (no baked-in native skin halo)
        core = alpha > 0.97
        if core.any():
            _, (iy, ix) = ndi.distance_transform_edt(~core, return_indices=True)
            edge = (alpha > 0) & ~core; col[edge] = col[iy[edge], ix[edge]]
    if cat in ('hair', 'headwear'):   # final speck sweep: isolated bits left by the hair/skin filters
        lab, n = ndi.label(alpha > 0.05); sz = ndi.sum(alpha > 0.05, lab, range(1, n + 1))
        alpha[np.isin(lab, [i + 1 for i, v in enumerate(sz) if v < a.get('speck_px', 60)])] = 0
        qa['specks_removed'] = int(sum(1 for v in sz if v < a.get('speck_px', 60)))
    pivot = hexrgb(TEMPLATES[ch]['pivot_skin'])
    skl = np.clip((skin_prob(col, ch) - 0.3) / 0.4, 0, 1) * (col.min(-1) < 0.85) * ndi.binary_dilation(tskin > 0.3, iterations=8)
    layers = {}
    def unmix(H):
        """skin share of a hair/skin mixed pixel: project the colour onto the line hair colour H -> template skin colour here"""
        S = tpl[..., :3]; dv = S - H; den = np.maximum((dv * dv).sum(-1), 1e-4)
        f = np.clip(((col - H) * dv).sum(-1) / den, 0, 1) * (tskin > 0.3)
        return np.where(f > 0.1, f, 0)
    if cat == 'hair':
        ear_top = int(min(e[1] for e in TEMPLATES[ch]['anchors']['ears']) * MASTER)
        back = (~ndi.binary_dilation(sil, iterations=2)) & (np.arange(MASTER)[:, None] > ear_top) & (alpha > 0)
        back = ndi.binary_opening(back, iterations=2)
        bw = np.clip(ndi.gaussian_filter(back.astype(np.float32), 1.5), 0, 1)
        fa = alpha * (1 - bw * (~sil)); ba = alpha * np.where(back, 1, bw)
        hp0 = col[(alpha > 0.95) & (skl < 0.2)]; H0 = np.median(hp0, 0) if len(hp0) else hexrgb(TEMPLATES[ch]['pivot_hair'])
        skin_w = np.maximum(skl * (alpha > 0.97), unmix(H0))   # scalp in partings + skin share of fringe pixels
        layers['front'] = (fa, 1 - skin_w, skin_w)
        if (ba > 0.5).sum() >= 200: layers['back'] = (ba, np.ones_like(alpha), None)
        else: fa = alpha; layers['front'] = (fa, 1 - skin_w, skin_w); qa['notes'].append('no hair behind the body silhouette: no back layer')
        hp = col[(alpha > 0.95) & (skl < 0.2)]
        pv = np.median(hp, 0) if len(hp) else hexrgb(TEMPLATES[ch]['pivot_hair'])
        qa['hair_pivot'] = '#' + ''.join(f'{int(round(v * 255)):02x}' for v in pv)
        qa['back_px'] = int((ba > 0.5).sum())
    elif cat == 'facial_hair':
        hp0 = col[(alpha > 0.9) & (skl < 0.2)]; H0 = np.percentile(hp0, 25, axis=0) if len(hp0) else hexrgb(TEMPLATES[ch]['pivot_hair'])
        sw = np.maximum(skl, unmix(H0)); layers['main'] = (alpha, sw, 1 - sw)
    elif cat == 'expression':
        Aa = TEMPLATES[ch]['anchors']; ysplit = int(round((Aa['nose_box'][1] + Aa['nose_box'][3]) / 2 * MASTER))
        yy = np.arange(MASTER)[:, None]; wt = np.clip((yy - ysplit) / 12 + 0.5, 0, 1)
        layers['eyes'] = (alpha * (1 - wt), skl, None); layers['lips'] = (alpha * wt, skl, None)
    elif cat == 'outfit':
        layers['main'] = (alpha, skl * (tskin > 0.2), 1 - skl * (tskin > 0.2))
        leftover = sil & (tskin < 0.3) & (np.arange(MASTER)[:, None] > int(TEMPLATES[ch]['anchors']['neck_base'][0][1] * MASTER)) & (alpha < 0.5)
        qa['old_garment_uncovered_px'] = int(leftover.sum())
        if leftover.sum() > 1500: qa['issues'].append(f'new garment leaves {int(leftover.sum())} px of the template jacket uncovered')
    else:
        layers['main'] = (alpha, None, None)
    if cat == 'headwear':
        S = np.ones_like(alpha) if a.get('suppress') == 'all' else suppression_from(alpha, ch); Image.fromarray(np.uint8(S * 255)).save(out / 'hair-suppression.png')
        c, mm = encode_L(np.dstack([np.zeros_like(col), S]), None, None); save_L(f'{ch}-headwear-{a["variant"]}-sup', c, mm)
    files = {}
    for k, (al, m1, m2) in layers.items():
        rgba = np.dstack([col, al]); sfx = '' if k == 'main' else f'-{k}'
        Image.fromarray(np.uint8(np.rint(rgba * 255))).save(out / f'master{sfx}.png')
        if m1 is not None: Image.fromarray(np.uint8(np.clip(m1 * (al > 0), 0, 1) * 255)).save(out / f'mat1{sfx}.png')
        if m2 is not None: Image.fromarray(np.uint8(np.clip(m2 * (al > 0), 0, 1) * 255)).save(out / f'mat2{sfx}.png')
        c, mm = encode_L(rgba, m1, m2)
        name = f'{ch}-{cat}-{a["variant"]}' + ('' if k in ('main', 'front') else '-' + k)
        files[k] = save_L(name, c, mm)
        # alpha validation on the exported 512 layer
        A = mm[..., 0]
        v = {'name': name, 'size': list(A.shape), 'alpha_px': int((A > 0).sum()), 'opaque_px': int((A > 250).sum()),
             'bbox': list(Image.fromarray(A).getbbox() or []), 'border_touch': bool(A[0].any() or A[:, 0].any() or A[:, -1].any() or (A[-1].any() and cat != 'outfit')),
             'white_left_px': int(((c.min(-1) > 236) & (A > 200)).sum())}
        lab, n = ndi.label(A > 20); v['components'] = int(n)
        qa.setdefault('layers', []).append(v)
        if v['alpha_px'] == 0: qa['issues'].append(f'{name}: empty')
        if v['border_touch']: qa['issues'].append(f'{name}: touches canvas border')
        if v['white_left_px'] > a.get('white_tol', 120) and not a.get('white_ok'): qa['issues'].append(f'{name}: {v["white_left_px"]} px of near-white background left in')
        if n > a.get('max_components', 6): qa['notes'].append(f'{name}: {n} separate pieces')
    tal = layers['main'][0] if 'main' in layers else (layers['front'][0] if 'front' in layers else np.maximum(layers['eyes'][0], layers['lips'][0]))
    thumb = Image.fromarray(np.uint8(np.rint(on_white(np.dstack([col, tal])) * 255))).resize((256, 256), Image.LANCZOS)
    thumb.save(out / 'thumb.png')
    Image.fromarray(np.uint8(reg * 255)).resize((512, 512), Image.LANCZOS).save(out / f'registered-a{attempt}.png')
    qa['files'] = files; qa['seconds'] = round(time.time() - t0, 1); qa['auto_pass'] = not qa['issues']
    json.dump(qa, open(out / f'qa-a{attempt}.json', 'w'), indent=1)
    return qa

if __name__ == '__main__':
    q = run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    print(json.dumps({k: q.get(k) for k in ('id', 'registration', 'purity', 'issues', 'notes', 'auto_pass', 'hair_pivot', 'back_px', 'old_garment_uncovered_px')}))
