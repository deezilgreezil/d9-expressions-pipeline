"""Track A sandbox integration: encode the APPROVED man hair-back layers and hat hair-suppression masks
(1254 masters from 04 Approved Pool, read-only) into 512 L layers for the sandbox studio. Approved files are never modified."""
import sys, json
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
log = {'hair_back': {}, 'hat_suppression': {}}
hp = MANPOOL / '3d-man-hair-job3-batch1-2026-12-06/parts'
for d in sorted(hp.iterdir()):
    b = d / 'back'
    if not (b / 'delta.png').exists(): continue
    rgba = np.asarray(Image.open(b / 'delta.png').convert('RGBA'), np.float32) / 255
    hair = np.asarray(Image.open(b / 'hair.png').convert('L'), np.float32) / 255
    c, m = encode_L(rgba, hair, None); f = save_L(f'man-hair-{d.name}-back', c, m)
    log['hair_back'][d.name] = {'src': str(b / 'delta.png'), 'src_sha256': sha(b / 'delta.png'), 'alpha_px_512': int((m[..., 0] > 0).sum()), 'files': f}
wp = MANPOOL / '3d-man-headwear-job3-batch1-2026-12-06/parts'
for d in sorted(wp.iterdir()):
    s = d / 'headwear/hair-suppression.png'
    if not s.exists(): continue
    S = np.asarray(Image.open(s).convert('L'), np.float32) / 255
    c, m = encode_L(np.dstack([np.zeros(S.shape + (3,), np.float32), S]))
    f = save_L(f'man-headwear-{d.name}-sup', c, m)
    log['hat_suppression'][d.name] = {'src': str(s), 'src_sha256': sha(s), 'weight_px_512': int((m[..., 0] > 0).sum()), 'files': f}
json.dump(log, open(ROOT / 'sandbox/trackA_layers.json', 'w'), indent=1)
print({k: {n: v.get('alpha_px_512', v.get('weight_px_512')) for n, v in d.items()} for k, d in log.items()})
