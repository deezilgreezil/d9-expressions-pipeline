"""Before/after + showcase jobs. BEFORE = live d9core.js; AFTER = sandbox d9core.candidate.js (same sandbox manifests unless noted)."""
import json, sys
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
J = TB / 'jobs'; J.mkdir(exist_ok=True)
hats = ['beanie', 'cap', 'fedora', 'bucket', 'beret', 'flatcap', 'gk_durag']
hairs = ['afro', 'loc_bun', 'long_locs', 'short_twists', 'high_top', 'gk_shoulder_twists']
hj = []
for h in hats:
    for hr in hairs:
        hj.append({'file': f'hat__{h}__{hr}.png', 'state': {'ch': 'man', 'tone': '3', 'sel': {'headwear': h, 'hair': hr}}})
    hj.append({'file': f'hatonly__{h}.png', 'state': {'ch': 'man', 'tone': '3', 'sel': {'headwear': h}}})
for hr in hairs: hj.append({'file': f'haironly__{hr}.png', 'state': {'ch': 'man', 'tone': '3', 'sel': {'hair': hr}}})
for h in ('gk_headwrap',):
    for hr in ('loc_updo', 'wash_and_go', 'side_braid', 'gk_knotless_braids', 'gk_high_puff'):
        hj.append({'file': f'what__{h}__{hr}.png', 'state': {'ch': 'woman', 'tone': '3', 'sel': {'headwear': h, 'hair': hr}}})
json.dump(hj, open(J / 'hats.json', 'w'))
tj = []
W = json.load(open(SANDBOX / 'layers.json')); Mn = json.load(open(SANDBOX / 'layers-man.json'))
for ch, M in (('woman', W), ('man', Mn)):
    for p in M['parts']['hair']:
        for t in ('1', '6'):
            sel = {'hair': p['id']}
            if ch == 'man' and p['id'] in ('fade_waves', 'taper'): sel['facial_hair'] = 'full_beard'
            tj.append({'file': f'tone__{ch}__{p["id"]}__t{t}.png', 'state': {'ch': ch, 'tone': t, 'sel': sel}})
    for p in M['parts'].get('facial_hair', []):
        for t in ('1', '6'): tj.append({'file': f'tone__{ch}__beard-{p["id"]}__t{t}.png', 'state': {'ch': ch, 'tone': t, 'sel': {'facial_hair': p['id']}}})
json.dump(tj, open(J / 'tone.json', 'w'))
show = [
 ('w1', {'ch': 'woman', 'tone': '5', 'sel': {'hair': 'gk_knotless_braids', 'glasses': 'gk_shades_cateye', 'earrings': 'gk_gold_hoops', 'outfit': 'gk_turtleneck'}, 'outfitColor': '#8a2f3c'}),
 ('w2', {'ch': 'woman', 'tone': '2', 'sel': {'headwear': 'gk_headwrap', 'eyes': 'expr-gk_big_smile', 'lips': 'expr-gk_big_smile', 'earrings': 'gk_gold_hoops'}}),
 ('w3', {'ch': 'woman', 'tone': '6', 'sel': {'hair': 'gk_high_puff', 'eyes': 'expr-gk_big_smile', 'lips': 'expr-gk_big_smile', 'outfit': 'gk_turtleneck'}, 'outfitColor': '#2f5d8a'}),
 ('w4', {'ch': 'woman', 'tone': '4', 'sel': {'hair': 'gk_high_puff', 'glasses': 'gk_shades_cateye', 'necklaces': 'necklace_pearl', 'outfit': 'varsity'}, 'hairColor': 'auburn'}),
 ('m1', {'ch': 'man', 'tone': '4', 'sel': {'hair': 'gk_shoulder_twists', 'facial_hair': 'gk_chin_strap', 'necklaces': 'gk_gold_rope', 'glasses': 'gk_shades'}}),
 ('m2', {'ch': 'man', 'tone': '6', 'sel': {'headwear': 'gk_durag', 'hair': 'long_locs', 'facial_hair': 'gk_chin_strap', 'necklaces': 'gk_gold_rope', 'outfit': 'hoodie'}, 'outfitColor': '#3f7a4a'}),
 ('m3', {'ch': 'man', 'tone': '2', 'sel': {'hair': 'gk_shoulder_twists', 'facial_hair': 'gk_chin_strap', 'outfit': 'blazer'}, 'hairColor': 'auburn', 'outfitColor': '#2f5d8a'}),
 ('m4', {'ch': 'man', 'tone': '1', 'sel': {'glasses': 'gk_shades', 'hair': 'fade_waves', 'necklaces': 'gk_gold_rope', 'facial_hair': 'goatee'}}),
]
sj = [{'file': f'show__{k}.png', 'state': s} for k, s in show]
for t in (0, 3, 6): sj.append({'file': f'show__hand_t{t}.png', 'state': {'ch': 'woman', 'hand': 'gk_thumbs_up', 'tone': str(t) if t else None}})
json.dump(sj, open(J / 'showcase.json', 'w'))
print(len(hj), len(tj), len(sj))
