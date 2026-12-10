"""D9-GROK-003 hat jobs: one-mask-per-hat and wrap-rule before/after, same candidate engine, same sandbox manifests.
before = supMask 'shared' (the approved shared mask for man hats / reissue shared mask for woman hats / suppress-all for durag+headwrap)
after  = each headwear's own mask (+ wrap rule)."""
import sys, json
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
J = TB / 'jobs'; J.mkdir(exist_ok=True)
MH = ['beanie', 'cap', 'fedora', 'bucket', 'beret', 'flatcap']
MR = ['afro', 'loc_bun', 'long_locs', 'short_twists', 'high_top', 'gk_shoulder_twists']
WH = ['rw_beanie', 'rw_cap', 'rw_fedora', 'rw_bucket', 'rw_beret']
WR = ['loc_updo', 'side_braid', 'side_part_bob', 'wash_and_go', 'gk_high_puff', 'gk_knotless_braids']
jobs = []
def add(ch, h, hairs):
    jobs.append({'file': f'hatonly__{ch}__{h}.png', 'state': {'ch': ch, 'tone': '3', 'sel': {'headwear': h}}})
    for hr in hairs:
        for tag in ('before', 'after'):
            st = {'ch': ch, 'tone': '3', 'sel': {'headwear': h, 'hair': hr}}
            if tag == 'before': st['supMask'] = 'shared'
            jobs.append({'file': f'{tag}__{ch}__{h}__{hr}.png', 'state': st})
for h in MH: add('man', h, MR)
for h in WH: add('woman', h, WR)
add('man', 'gk_durag', MR + ['fade_waves', 'cornrows', 'braid_back'])
add('woman', 'gk_headwrap', WR)
for ch, hs in (('man', MR + ['fade_waves', 'cornrows', 'braid_back']), ('woman', WR)):
    for hr in hs: jobs.append({'file': f'haironly__{ch}__{hr}.png', 'state': {'ch': ch, 'tone': '3', 'sel': {'hair': hr}}})
json.dump(jobs, open(J / 'perhat.json', 'w'))
print(len(jobs), 'jobs')
