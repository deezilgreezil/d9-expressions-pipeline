"""D9-GROK-003 Track A1 extras: corrected layer counts (with counting method), woman sunglasses sheet (live engine),
image-generation log (all calls so far + cost), and the delivery copy of the audit with neutral class names (nothing APPROVED)."""
import json, os, glob, sys
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
from PIL import ImageDraw
QA = ROOT / 'qa'
w = json.load(open(LIVE / 'layers.json')); m = json.load(open(LIVE / 'layers-man.json'))
def names(M):
    s = {M['model']}
    for cat, l in M['parts'].items():
        for p in l:
            for k in ('L', 'B'):
                if p.get(k): s.add(p[k])
    for e in (M.get('expressions') or {}).values():
        for v in (e.values() if isinstance(e, dict) else []):
            if isinstance(v, str): s.add(v)
    return s
W, Mn = names(w), names(m)
hands = set()
for M in (w, m):
    for hnd in M.get('hands', []): hands |= {f'hand-{hnd}-t{t}' for t in range(7)}
files = set(os.path.basename(f)[:-6] for f in glob.glob(str(LIVE / 'L/*-c.png')))
counts = {'method': 'A layer = one engine image pair (<name>-c.png colour + <name>-m.png mask), counted once by name. Each name is assigned to the character whose live manifest references it (layers.json = woman, layers-man.json = man): the model, every part L, every hair-back B and every expression part. The 9 sign hands x 7 tones are shared by both characters and counted once as "shared". PNG files = 2 x layers.',
          'woman': len(W), 'man': len(Mn), 'shared_hands': len(hands), 'total_layers': len(W | Mn | hands), 'png_files': 2 * len(W | Mn | hands),
          'files_on_mirror': len(files), 'referenced_but_missing': sorted((W | Mn | hands) - files), 'on_mirror_not_referenced': sorted(files - (W | Mn | hands)),
          'woman_breakdown': {'part_layers': len(W) - 1 - sum(1 for p in w['parts'].get('hair', []) if p.get('B')), 'model': 1, 'hair_backs': sum(1 for p in w['parts'].get('hair', []) if p.get('B'))},
          'man_breakdown': {'model': 1, 'hair_backs': sum(1 for p in m['parts'].get('hair', []) if p.get('B')),
                            'expression_parts': sum(len(e) for e in (m.get('expressions') or {}).values() if isinstance(e, dict))},
          'correction': 'D9-GROK-001 reported woman 52 / man 74; that split was wrong. Correct: woman 46 / man 80 (totals 189 layers / 378 PNGs unchanged).'}
counts['man_breakdown']['part_layers'] = len(Mn) - 1 - counts['man_breakdown']['hair_backs'] - counts['man_breakdown']['expression_parts']
json.dump(counts, open(QA / 'D9-GROK-003-layer-counts.json', 'w'), indent=1)
print({k: v for k, v in counts.items() if k not in ('method',)})
# woman sunglasses sheet from the live-engine renders (parts job set)
R = QA / 'renders'
cand = sorted(glob.glob(str(R / '*/*sunglasses*.png')))
print('sunglasses renders found', len(cand), [os.path.relpath(c, R) for c in cand][:12])
# generation log
gl = json.load(open(TB / 'generation_log.json'))
log = {'policy': 'Built-in image generation only (included in the Grok Bot subscription). No paid image API. Cost $0.',
       'calls': [{'when': '2026-12-10 ~14:20 CST', 'task': 'D9-GROK-001 feasibility test', 'count': 1}] +
                [{'when': g.get('mtime_local'), 'task': 'D9-GROK-002 Track B pilot', 'id': g['id'], 'attempt': g['attempt']} for g in gl]}
hero = json.load(open(ROOT / 'tools/pipeline/spec/phase1_heroes.json'))
log['calls'] += [{'when': '2026-12-10 15:35 CST', 'task': 'D9-GROK-003 Phase 1 hero garments', 'id': a['id'], 'attempt': 1, 'raw': f'trackb/raw/{a["id"]}-a1.jpg', 'prompt': hero['prompt_prefix'] + a['change'] + hero['prompt_suffix']} for a in hero['assets']]
log['totals'] = {'calls': 1 + len(gl) + len(hero['assets']), 'D9-GROK-001': 1, 'D9-GROK-002': len(gl), 'D9-GROK-003': len(hero['assets']), 'cost_usd': 0}
json.dump(log, open(QA / 'D9-GROK-003-generation-log.json', 'w'), indent=1)
print(log['totals'])
# delivery copy of the classification with neutral class names
c = json.load(open(QA / 'classification.json'))
ren = {'likely-approved': 'matches-approved-pack (byte-identical; not an approval)', 'likely-approved (provenance to re-verify)': 'matches-approved-pack-content (re-encoded; provenance to re-verify; not an approval)'}
for r in c['classes']: r['class'] = ren.get(r['class'], r['class'])
c['status'] = 'CANDIDATE audit. Nothing here is marked APPROVED; approval is Muse QA + Deezil only.'
json.dump(c, open(QA / 'D9-GROK-003-asset-audit.json', 'w'), indent=1)
from collections import Counter
print(Counter(r['class'] for r in c['classes']))

# woman sunglasses: live engine, every tone, full head + eye crop (jobs + sheet)
jobs = []
for t in ['1', '2', '3', '0', '4', '5', '6']:
    st = {'ch': 'woman', 'tone': None if t == '0' else t, 'sel': {'glasses': 'glasses_sunglasses', 'hair': 'side_part_bob'}}
    jobs.append({'file': f'sun__t{t}.png', 'state': st})
    jobs.append({'file': f'suneyes__t{t}.png', 'state': st, 'crop': [186, 97, 140, 140], 'size': 480})
json.dump(jobs, open(QA / 'jobs_sunglasses.json', 'w'))
if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
    S = 240; im = Image.new('RGB', (7 * (S + 8) + 10, 40 + S + 10 + S // 2 + 40), (241, 235, 224)); d = ImageDraw.Draw(im)
    d.text((8, 8), 'D9-GROK-003 Track A1: woman glasses_sunglasses (live layer, unchanged live engine) at tones 1,2,3,native,4,5,6. Eyes and lashes show through the lenses (iris ghosting).', fill=(20, 20, 20))
    for i, t in enumerate(['1', '2', '3', '0', '4', '5', '6']):
        a = Image.open(QA / 'renders/sunglasses' / f'sun__t{t}.png').convert('RGBA').crop((96, 40, 416, 360)).resize((S, S), Image.LANCZOS)
        bg = Image.new('RGBA', (S, S), (241, 235, 224, 255)); bg.alpha_composite(a); im.paste(bg.convert('RGB'), (8 + i * (S + 8), 36))
        e = Image.open(QA / 'renders/sunglasses' / f'suneyes__t{t}.png').convert('RGBA').crop((0, 295, 480, 455)).resize((S, 80), Image.LANCZOS)
        bg = Image.new('RGBA', e.size, (241, 235, 224, 255)); bg.alpha_composite(e); im.paste(bg.convert('RGB'), (8 + i * (S + 8), 46 + S))
        d.text((8 + i * (S + 8), 52 + S + S // 2), 'tone ' + ('native' if t == '0' else t), fill=(60, 60, 60))
    im.save(QA / 'contact_sheets/woman_sunglasses_tones.png'); print('sheet', im.size)
