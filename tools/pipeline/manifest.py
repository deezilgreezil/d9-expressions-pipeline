"""Build the SANDBOX manifests. Approved live manifests are read, never edited.
sandbox/studio/layers.json + layers-man.json = live entries + Track A (B/S props on existing man parts) + accepted Track B candidates (status CANDIDATE).
Also writes trackb/candidate-manifest.json (v2-style, 1254 masters) for the candidates alone."""
import sys, json, copy
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
spec = json.load(open(ROOT / 'tools/pipeline/spec/pilot.json'))
review = json.load(open(TB / 'review.json')) if (TB / 'review.json').exists() else {}
tA = json.load(open(ROOT / 'sandbox/trackA_layers.json'))
out = {}
for ch, fn in (('woman', 'layers.json'), ('man', 'layers-man.json')):
    M = json.load(open(LIVE / fn)); M = copy.deepcopy(M); M['sandbox'] = 'Grok sandbox manifest 2026-12-10: live v2.2.0 + Track A + Track B CANDIDATES. Not for production.'
    if ch == 'man':
        for p in M['parts'].get('hair', []):
            if p['id'] in tA['hair_back'] and tA['hair_back'][p['id']]['alpha_px_512'] > 0: p['B'] = f'man-hair-{p["id"]}-back'; p['trackA'] = 'approved back layer wired'
        for p in M['parts'].get('headwear', []):
            if p['id'] in tA['hat_suppression']: p['S'] = f'man-headwear-{p["id"]}-sup'; p['trackA'] = 'approved hair-suppression wired'
    out[ch] = M
cands = []
for a in spec['assets']:
    r = review.get(a['id'])
    if not r or r.get('verdict') != 'accept': continue
    q = json.load(open(TB / 'candidates' / a['id'] / f'qa-a{r["attempt"]}.json'))
    M = out[a['character']]; cat = a['category']; ent = {'id': 'gk_' + a['variant'], 'L': f'{a["character"]}-{cat}-{a["variant"]}', 'status': 'CANDIDATE', 'source': 'grok-trackb'}
    if cat == 'hair':
        ent['pivot'] = q.get('hair_pivot')
        if q.get('back_px', 0) > 50: ent['B'] = ent['L'] + '-back'
    if cat == 'headwear': ent['S'] = f'{a["character"]}-headwear-{a["variant"]}-sup'
    if cat == 'expression':
        ent = {'eyes': ent['L'] + '-eyes', 'lips': ent['L'] + '-lips'}
        M.setdefault('candidate_expressions', {})['gk_' + a['variant']] = ent; cands.append({'id': 'gk_' + a['variant'], 'layers': ent, 'status': 'CANDIDATE', 'category': cat, 'character': a['character']}); continue
    M['parts'].setdefault(cat, []).append(ent); cands.append({**ent, 'category': cat, 'character': a['character']})
# --- Dec 10 owner calls (D9-GROK-003): one mask per hat, wrap rule, long-hair tags ---------------------------------
ph = json.load(open(TB / 'perhat/perhat.json')) if (TB / 'perhat/perhat.json').exists() else None
LONG = {'man': {'long_locs', 'gk_shoulder_twists'}, 'woman': {'side_braid', 'gk_knotless_braids'}}   # hangs below the shoulders (has a back layer)
if ph:
    for p in out['man']['parts'].get('headwear', []):
        if p['id'] in ph['man']: p['S_shared'] = p.get('S'); p['S'] = f'man-headwear-{p["id"]}-suphat'; p['mask'] = 'per-hat (own lower contour)'
    for ch, v in (('man', 'durag'), ('woman', 'headwrap')):
        for p in out[ch]['parts'].get('headwear', []):
            if p['id'] == 'gk_' + v: p['S_shared'] = p.get('S'); p['S'] = f'{ch}-headwear-{v}-suphat'; p['hair_rule'] = 'wrap'
    for nm, e in ph['woman_reissue'].items():
        ent = {'id': 'rw_' + nm, 'L': f'woman-headwear-rw_{nm}', 'status': 'CANDIDATE', 'source': 'D9-REISSUE-3d-woman-headwear-batch2 (00 Specs, read-only; Track A wiring)'}
        if 'weight_px_1254' in e: ent['S'] = f'woman-headwear-rw_{nm}-suphat'; ent['S_shared'] = f'woman-headwear-rw_{nm}-sup'; ent['mask'] = 'per-hat (own lower contour)'
        out['woman']['parts'].setdefault('headwear', []).append(ent)
    for ch in out:
        for p in out[ch]['parts'].get('hair', []):
            if p['id'] in LONG[ch]: p['length'] = 'long'
for hid, r in review.items():   # sign hands are shared by both characters
    if hid.startswith('hand-') and r.get('verdict') == 'accept':
        for ch in out: out[ch].setdefault('hands', []).append('gk_' + hid[5:])
        cands.append({'id': 'gk_' + hid[5:], 'category': 'hand', 'status': 'CANDIDATE', 'layers': [f'hand-gk_{hid[5:]}-t{t}' for t in range(7)]})
for ch, fn in (('woman', 'layers.json'), ('man', 'layers-man.json')):
    json.dump(out[ch], open(SANDBOX / fn, 'w'), indent=1)
json.dump({'version': 2, 'canvas': MASTER, 'status': 'CANDIDATE', 'source': 'Grok Track B pilot 2026-12-10', 'assets': cands}, open(TB / 'candidate-manifest.json', 'w'), indent=1)
print(len(cands), 'candidates in sandbox manifests')
