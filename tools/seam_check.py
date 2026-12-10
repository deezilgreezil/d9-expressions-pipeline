#!/usr/bin/env python3
"""Seam check: face parts are rectangular skin patches; measure the colour step across each patch's bbox edge
in live-engine renders at the lightest and darkest tones. Usage: seam_check.py jobs|score"""
import json, os, sys, numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(f'{ROOT}/qa/existing_audit.json'))
FACE = ('noses', 'lips', 'eyes', 'brows', 'expr_lips', 'expr_eyes', 'expr_brows', 'facial_hair')
D = {'woman': {'brows': 'pilot-brows', 'eyes': 'pilot-eyes', 'noses': 'pilot-nose', 'lips': 'pilot-lips', 'hair': 'wash_and_go'},
     'man': {'brows': 'pilot-brows', 'eyes': 'pilot-eyes', 'noses': 'pilot-nose', 'lips': 'pilot-lips', 'hair': 'taper'}}
targets = [(n, r['refs'][0]) for n, r in A['layers'].items() if r['refs'][0]['category'] in FACE]
if sys.argv[1] == 'jobs':
    jobs = []
    for n, ref in targets:
        ch, cat = ref['character'], ref['category']
        for t in (1, 6):
            sel = dict(D[ch]); sel['hair'] = None   # bald, so the hairline doesn't pollute the edge stats
            if cat.startswith('expr_'): sel[cat[5:]] = 'expr-' + ref['id']
            else: sel[cat] = ref['id']
            jobs.append({'file': f'{n}__t{t}.png', 'state': {'ch': ch, 'sel': sel, 'tone': t, 'hairColor': None, 'outfitColor': None, 'hand': None}})
    json.dump(jobs, open(f'{ROOT}/qa/jobs_seams.json', 'w')); print(len(jobs))
else:
    out = {}
    for n, ref in targets:
        bb = A['layers'][n]['checks'].get('bbox');
        if not bb: continue
        rec = {}
        for t in (1, 6):
            im = np.asarray(Image.open(f'{ROOT}/qa/renders/seams/{n}__t{t}.png').convert('RGBA')).astype(np.float32)
            L = im[..., :3] @ np.array([0.2126, 0.7152, 0.0722]); a = im[..., 3]
            x0, y0, x1, y1 = bb; steps = []; base = []
            def edge(get_in, get_out, get_b1, get_b2):
                i, o, b1, b2 = get_in(), get_out(), get_b1(), get_b2()
                ok = (i[1] > 250) & (o[1] > 250) & (b1[1] > 250) & (b2[1] > 250)
                if ok.sum() < 5: return
                steps.append(np.abs(i[0] - o[0])[ok].mean()); base.append(np.abs(b1[0] - b2[0])[ok].mean())
            ys = slice(y0 + 2, y1 - 2); xs = slice(x0 + 2, x1 - 2)
            if x0 >= 3: edge(lambda: (L[ys, x0], a[ys, x0]), lambda: (L[ys, x0 - 1], a[ys, x0 - 1]), lambda: (L[ys, x0 + 2], a[ys, x0 + 2]), lambda: (L[ys, x0 + 3], a[ys, x0 + 3]))
            if x1 <= 509: edge(lambda: (L[ys, x1 - 1], a[ys, x1 - 1]), lambda: (L[ys, x1], a[ys, x1]), lambda: (L[ys, x1 - 3], a[ys, x1 - 3]), lambda: (L[ys, x1 - 4], a[ys, x1 - 4]))
            if y0 >= 3: edge(lambda: (L[y0, xs], a[y0, xs]), lambda: (L[y0 - 1, xs], a[y0 - 1, xs]), lambda: (L[y0 + 2, xs], a[y0 + 2, xs]), lambda: (L[y0 + 3, xs], a[y0 + 3, xs]))
            if y1 <= 509: edge(lambda: (L[y1 - 1, xs], a[y1 - 1, xs]), lambda: (L[y1, xs], a[y1, xs]), lambda: (L[y1 - 3, xs], a[y1 - 3, xs]), lambda: (L[y1 - 4, xs], a[y1 - 4, xs]))
            if steps:
                rec[f't{t}'] = {'max_edge_step': round(float(max(steps)), 2), 'baseline': round(float(np.mean(base)), 2), 'ratio': round(float(max(steps) / max(np.mean(base), 0.3)), 2)}
        out[n] = rec
    json.dump(out, open(f'{ROOT}/qa/seam_check.json', 'w'), indent=1)
    rows = sorted(out.items(), key=lambda kv: -max(kv[1].get('t6', {}).get('max_edge_step', 0), kv[1].get("t1", {}).get("max_edge_step", 0)))
    for n, v in rows[:25]: print(n, v)
