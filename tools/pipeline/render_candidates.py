"""Composite renders of every candidate through the real engine (headless Chrome) + Track A/B comparison jobs.
Usage: render_candidates.py -> writes trackb/jobs/*.json; then node tools/render_engine.js runs them."""
import sys, json, random
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
spec = json.load(open(ROOT / 'tools/pipeline/spec/pilot.json'))
W = json.load(open(SANDBOX / 'layers.json')); Mn = json.load(open(SANDBOX / 'layers-man.json'))
MS = {'woman': W, 'man': Mn}
TONES = {ch: [None] + list(MS[ch]['tones'].keys()) for ch in MS}
def ids(ch, cat, src=None): return [p['id'] for p in MS[ch]['parts'].get(cat, []) if (src is None or p.get('source') == src)]
jobs = []
only = sys.argv[1:] or [a['id'] for a in spec['assets']]
for a in spec['assets']:
    if a['id'] not in only: continue
    ch, cat, pid = a['character'], a['category'], 'gk_' + a['variant']
    first = {'eyes': 'expr-' + pid, 'lips': 'expr-' + pid} if cat == 'expression' else {cat: pid}
    for t in (None, TONES[ch][2], TONES[ch][-1]):
        jobs.append({'file': f'{a["id"]}__solo__t{t or 0}.png', 'state': {'ch': ch, 'tone': t, 'sel': dict(first)}})
    rnd = random.Random(a['id'])
    for k in range(3):
        sel = dict(first)
        for c2 in ('hair', 'brows', 'eyes', 'noses', 'lips', 'outfit', 'earrings', 'facial_hair'):
            if c2 == cat or c2 in sel or not ids(ch, c2): continue
            if c2 in ('earrings', 'facial_hair', 'outfit') and rnd.random() < .5: continue
            if cat == 'headwear' and c2 == 'hair': sel['hair'] = rnd.choice(ids(ch, 'hair', None)); continue
            sel[c2] = rnd.choice([i for i in ids(ch, c2) if not i.startswith('gk_') and not i.startswith('expr-')])
        st = {'ch': ch, 'tone': rnd.choice(TONES[ch][1:]), 'sel': sel}
        if 'hair' in sel and rnd.random() < .5: st['hairColor'] = rnd.choice(list(MS[ch]['hair_colors'].keys()))
        if 'outfit' in sel and rnd.random() < .6: st['outfitColor'] = rnd.choice(['#2f5d8a', '#8a2f3c', '#3f7a4a', '#c9a227'])
        jobs.append({'file': f'{a["id"]}__combo{k}.png', 'state': st})
(TB / 'jobs').mkdir(exist_ok=True)
json.dump(jobs, open(TB / 'jobs/candidates.json', 'w'), indent=0)
print(len(jobs), 'jobs')
