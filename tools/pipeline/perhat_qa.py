"""D9-GROK-003 metrics + contact sheets for one-mask-per-hat and the wrap rule (same QA method as qa_compare.py sec. 1)."""
import sys, json, os
sys.path.insert(0, '/workspace/d9/tools/pipeline')
from common import *
from scipy import ndimage as ndi
from PIL import ImageDraw
R = TB / 'renders/perhat'; jobs = json.load(open(TB / 'jobs/perhat.json'))
def load(p): return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
def hat_on(ch, h):
    n = {'gk_durag': 'man-headwear-durag', 'gk_headwrap': 'woman-headwear-headwrap'}.get(h, f'{ch}-headwear-{h}')
    return np.asarray(Image.open(SANDBOX / 'L' / f'{n}-m.png'))[..., 0] / 255 > 0.5
res = {'hats': {}, 'wrap': {}}
pairs = sorted({tuple(j['file'][:-4].split('__')[1:]) for j in jobs if j['file'].startswith('after__')})
for ch, h, hr in pairs:
    on = hat_on(ch, h); above = np.zeros_like(on)
    for x in np.where(on.any(0))[0]: above[:np.where(on[:, x])[0].max() - 2, x] = True
    above &= ~ndi.binary_dilation(on, iterations=1)
    B = load(R / f'hatonly__{ch}__{h}.png'); row = {}
    for tag in ('before', 'after'):
        A = load(R / f'{tag}__{ch}__{h}__{hr}.png'); d = np.abs(A - B).max(-1) > 0.12
        row[tag + '_above_px'] = int((d & above).sum()); row[tag + '_hair_visible_px'] = int(d.sum())
    (res['wrap'] if h in ('gk_durag', 'gk_headwrap') else res['hats'])[f'{ch}:{h}+{hr}'] = row
def summ(d, keys=None):
    v = [x for k, x in d.items() if keys is None or keys(k)]
    return {'pairs': len(v), 'before_above_px': sum(x['before_above_px'] for x in v), 'after_above_px': sum(x['after_above_px'] for x in v),
            'pairs_leaking_before(>40px)': sum(x['before_above_px'] > 40 for x in v), 'pairs_leaking_after(>40px)': sum(x['after_above_px'] > 40 for x in v),
            'before_hair_visible_px': sum(x['before_hair_visible_px'] for x in v), 'after_hair_visible_px': sum(x['after_hair_visible_px'] for x in v)}
APPROVED_MAN_HAIR = {'afro', 'loc_bun', 'long_locs', 'short_twists', 'high_top'}
res['summary'] = {
 'man_30_pairs_as_in_002 (6 approved hats x 5 approved hairs)': summ(res['hats'], lambda k: k.startswith('man:') and k.split('+')[1] in APPROVED_MAN_HAIR),
 'man_all (6 hats x 6 hairs incl. Track B twists)': summ(res['hats'], lambda k: k.startswith('man:')),
 'woman_reissue (5 hats x 6 hairs)': summ(res['hats'], lambda k: k.startswith('woman:')),
 'leaking_after': {k: v['after_above_px'] for k, v in res['hats'].items() if v['after_above_px'] > 40},
 'leaking_before': {k: v['before_above_px'] for k, v in res['hats'].items() if v['before_above_px'] > 40},
}
LONG = {'long_locs', 'gk_shoulder_twists', 'side_braid', 'gk_knotless_braids'}
w = {}
for k, v in res['wrap'].items():
    hr = k.split('+')[1]; w[k] = {'long': hr in LONG, 'before_visible_px': v['before_hair_visible_px'], 'after_visible_px': v['after_hair_visible_px'], 'after_above_px': v['after_above_px']}
res['wrap_summary'] = w
json.dump(res, open(TB / 'perhat/perhat_qa.json', 'w'), indent=1)
print(json.dumps(res['summary'], indent=1)); print(json.dumps(w, indent=0))
# contact sheets
S = 200; PAPER = (241, 235, 224)
def tile(p, crop=(96, 20, 416, 340)):
    im = Image.open(p).convert('RGBA').crop(crop).resize((S, S), Image.LANCZOS); bg = Image.new('RGBA', (S, S), PAPER + (255,)); bg.alpha_composite(im); return bg.convert('RGB')
def sheet(rows, cols, out, title):
    W = 170 + len(cols) * (S * 2 + 10); Hh = 40 + len(rows) * (S + 22)
    im = Image.new('RGB', (W, Hh), PAPER); d = ImageDraw.Draw(im); d.text((8, 8), title, fill=(20, 20, 20))
    for c, hr in enumerate(cols): d.text((170 + c * (S * 2 + 10), 26), hr + '  (before | after)', fill=(60, 60, 60))
    for r, (ch, h) in enumerate(rows):
        y = 40 + r * (S + 22); d.text((6, y + S // 2), f'{ch}\n{h}', fill=(20, 20, 20))
        for c, hr in enumerate(cols):
            x = 170 + c * (S * 2 + 10)
            for k, tag in enumerate(('before', 'after')):
                p = R / f'{tag}__{ch}__{h}__{hr}.png'
                if not p.exists(): continue
                im.paste(tile(p), (x + k * S, y))
                key = f'{ch}:{h}+{hr}'; e = res['hats'].get(key) or res['wrap'].get(key)
                d.text((x + k * S + 3, y + S + 3), f'{tag[0].upper()} {e[tag + "_above_px"]}px', fill=(150, 30, 30) if e[tag + '_above_px'] > 40 else (40, 100, 40))
    im.save(out); print(out, im.size)
C = TB / 'contact'
sheet([('man', h) for h in ['beanie', 'cap', 'fedora', 'bucket', 'beret', 'flatcap']],
      ['afro', 'loc_bun', 'long_locs', 'short_twists', 'high_top', 'gk_shoulder_twists'], C / 'engine_hats_perhat_before_after_man.png', 'D9-GROK-003  one mask per hat, man approved hats  (B = shared mask, A = own mask; px = hair above the brim, red > 40)')

sheet([('woman', h) for h in ['rw_beanie', 'rw_cap', 'rw_fedora', 'rw_bucket', 'rw_beret']], ['loc_updo', 'side_braid', 'side_part_bob', 'wash_and_go', 'gk_high_puff', 'gk_knotless_braids'],
      C / 'engine_hats_perhat_before_after_woman.png', 'D9-GROK-003  one mask per hat, woman reissue hats (CANDIDATE, batch 2)  (B = shared mask, A = own mask)')
sheet([('man', 'gk_durag')], ['long_locs', 'gk_shoulder_twists', 'afro', 'loc_bun', 'short_twists', 'high_top'], C / '_wrap_man.png', 'D9-GROK-003  durag / headwrap wrap rule  (B = hide all hair, A = long locs/braids/twists hang below, short hair hidden)')
sheet([('woman', 'gk_headwrap')], ['gk_knotless_braids', 'side_braid', 'loc_updo', 'side_part_bob', 'wash_and_go', 'gk_high_puff'], C / '_wrap_woman.png', '')
def vstack(fs, out):
    ims = [Image.open(f) for f in fs]; W = max(i.width for i in ims); H = sum(i.height for i in ims)
    o = Image.new('RGB', (W, H), PAPER); y = 0
    for i in ims: o.paste(i, (0, y)); y += i.height
    o.save(out); print(out, o.size)
vstack([C / 'engine_hats_perhat_before_after_man.png', C / 'engine_hats_perhat_before_after_woman.png'], C / 'engine_hats_perhat_before_after.png')
vstack([C / '_wrap_man.png', C / '_wrap_woman.png'], C / 'engine_wrap_rule_before_after.png')
for f in ('_wrap_man.png', '_wrap_woman.png'): os.remove(C / f)
