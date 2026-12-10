"""D9-GROK-003 hero render jobs (1254, sandbox candidate engine via tools/hero_harness.html)."""
import sys, json
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
S = json.load(open(ROOT / 'tools/pipeline/spec/phase1_heroes.json'))
jobs = []
ALL = ['0', '1', '2', '3', '4', '5', '6']
for h in S['heroes']:
    for pose, ex in S['poses'][h['ch']].items():
        sel = {'outfit': h['outfit'], 'hair': h['hair']}
        if ex: sel.update({'eyes': 'expr-' + ex, 'lips': 'expr-' + ex, 'brows': 'expr-' + ex})
        for t in (ALL if pose == 'base' else ['0', '1', '6']):
            jobs.append({'file': f'hero__{h["org"]}__{pose}__t{t}.png', 'state': {'ch': h['ch'], 'tone': None if t == '0' else t, 'sel': sel}})
json.dump(jobs, open(TB / 'jobs/heroes.json', 'w'))
print(len(jobs), 'jobs')
