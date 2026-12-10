#!/usr/bin/env python3
"""Builds render jobs for tools/render_engine.js (the real engine in headless Chrome)."""
import json, random, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MIR = f'{ROOT}/live-mirror'
w = json.load(open(f'{MIR}/layers.json')); m = json.load(open(f'{MIR}/layers-man.json'))
MS = {'woman': w, 'man': m}
CROPS = {'hair': [66, 0, 380, 380], 'brows': [196, 132, 120, 120], 'eyes': [196, 146, 120, 120], 'noses': [206, 186, 100, 100],
  'lips': [206, 216, 100, 100], 'glasses': [166, 100, 180, 180], 'earrings': [136, 120, 240, 240], 'necklaces': [136, 240, 240, 240],
  'outfit': [76, 172, 340, 340], 'hand': [0, 0, 512, 512], 'headwear': [96, 0, 320, 320], 'expr': [166, 96, 180, 180], 'ch': [96, 30, 320, 320], 'facial_hair': [166, 160, 180, 180]}
OUTFIT_COLORS = ['#f4a6c6', '#2e8b3d', '#9e1b32', '#f3e6c4', '#1f45a8', '#5b2a86', '#c9a227', '#f7f7f7', '#4a3a30']
def defaults(ch):
    M = MS[ch]
    def first(cat, pref):
        l = [p['id'] for p in M['parts'].get(cat, [])]
        return pref if pref in l else (l[0] if l else None)
    return {'brows': first('brows', 'pilot-brows'), 'noses': first('noses', 'pilot-nose'), 'lips': first('lips', 'pilot-lips'),
            'eyes': first('eyes', 'pilot-eyes'), 'hair': first('hair', 'taper' if ch == 'man' else 'wash_and_go')}
def st(ch, sel, tone=0, hairColor=None, outfitColor=None, hand=None, expr=None):
    sel = {k: v for k, v in sel.items() if v}
    if expr:
        for cat in m['expressions'][expr]: sel[cat] = 'expr-' + expr
    return {'ch': ch, 'sel': sel, 'tone': tone, 'hairColor': hairColor, 'outfitColor': outfitColor if sel.get('outfit') else None, 'hand': hand}
jobs = {'parts': [], 'random': [], 'sweeps': [], 'hats': [], 'hands': []}
for ch, M in MS.items():
    for cat, lst in M['parts'].items():
        for p in lst:
            sel = defaults(ch); sel[cat] = p['id']
            jobs['parts'].append({'file': f'{ch}__{cat}__{p["id"]}.png', 'state': st(ch, sel), 'crop': CROPS.get(cat), 'size': 256})
    if M.get('expressions'):
        for e in M['expressions']:
            jobs['parts'].append({'file': f'{ch}__expr__{e}.png', 'state': st(ch, defaults(ch), expr=e), 'crop': CROPS['expr'], 'size': 256})
    jobs['parts'].append({'file': f'{ch}__model__bald.png', 'state': st(ch, {**defaults(ch), 'hair': None}), 'crop': CROPS['ch'], 'size': 256})
    # randomized: same rules as studio.js randomLook(), seeded
    rng = random.Random(2026 + (ch == 'man'))
    for i in range(12):
        sel = {}; expr = None
        if M.get('expressions') and rng.random() < 0.5: expr = rng.choice(list(M['expressions']))
        for cat, lst in M['parts'].items():
            ids = [p['id'] for p in lst]
            opt = cat in ('hair', 'facial_hair', 'outfit', 'glasses', 'earrings', 'necklaces', 'headwear')
            if opt and rng.random() < {'hair': 0.1, 'headwear': 0.6, 'facial_hair': 0.5}.get(cat, 0.4): continue
            sel[cat] = rng.choice(ids)
        tone = rng.choice([0, 1, 2, 3, 4, 5, 6]); hc = rng.choice([None] + list(M['hair_colors'])); oc = rng.choice([None, None] + OUTFIT_COLORS)
        s = st(ch, sel, tone, hc, oc, expr=expr)
        jobs['random'].append({'file': f'{ch}__random_{i:02d}.png', 'state': s, 'desc': {'sel': sel, 'expr': expr, 'tone': tone, 'hairColor': hc, 'outfitColor': oc}})
    base = defaults(ch); base['outfit'] = 'crewneck'
    for t in range(7): jobs['sweeps'].append({'file': f'{ch}__tone_{t}.png', 'state': st(ch, base, t), 'crop': CROPS['ch'], 'size': 256})
    for hc in [None] + list(M['hair_colors']):
        jobs['sweeps'].append({'file': f'{ch}__haircolor_{(hc or "natural").replace(" ", "_")}.png', 'state': st(ch, {**base, 'facial_hair': 'full_beard' if ch == 'man' else None}, 3, hc), 'crop': CROPS['ch'], 'size': 256})
    for o in [p['id'] for p in M['parts']['outfit']]:
        for oc in [None, '#9e1b32', '#1f45a8', '#f7f7f7']:
            jobs['sweeps'].append({'file': f'{ch}__outfit_{o}_{(oc or "orig").strip("#")}.png', 'state': st(ch, {**defaults(ch), 'outfit': o}, 4, None, oc), 'crop': CROPS['outfit'], 'size': 256})
for hat in [p['id'] for p in m['parts']['headwear']]:
    for hair in [None] + [p['id'] for p in m['parts']['hair']]:
        jobs['hats'].append({'file': f'man__hat_{hat}__hair_{hair or "none"}.png', 'state': st('man', {**defaults('man'), 'hair': hair, 'headwear': hat}, 4), 'crop': CROPS['ch'], 'size': 192})
for h in w['hands']:
    for t in range(7): jobs['hands'].append({'file': f'hand__{h}__t{t}.png', 'state': st('woman', defaults('woman'), t, hand=h), 'size': 512})
for k, v in jobs.items(): json.dump(v, open(f'{ROOT}/qa/jobs_{k}.json', 'w'), indent=1)
print({k: len(v) for k, v in jobs.items()})
