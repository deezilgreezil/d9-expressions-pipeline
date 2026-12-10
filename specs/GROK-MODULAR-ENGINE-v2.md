# D9 Expressions — Modular Engine v2 + Asset Make-List

Written Dec 6, 2026. Owner direction: **universal models, swappable parts
(hair, brows, lips, noses, etc.), live preview pulling from the assets,
modular and seamless.** Phase 1 stays sticker-only: no animation, no GIF.

This supersedes ENGINE-SPEC v1's whole-character-set model for the
customizable product. V1's approved whole sets become premade hero / cover
art. The sign hand layers, letter renderer, and die-cut export carry over.

---

## PART A — Why v1 can't do this, and the seamless trick

V1's pool unit is a baked character: face, hair, outfit in one image.
You cannot swap a nose on a baked image. The rejected `asset-library/`
attempt DID swap parts — and died on visible neck seams and skin mismatch.

V2 avoids both failures with one production rule:

> **Every part variant is generated as an EDIT of the universal model,
> with ONLY that one feature changed. The engine then extracts just the
> changed region by diffing the variant against the base, and composites
> that feathered region onto any model built on the same template.**

- Parts are never drawn standalone, never pasted at a neck/body join.
- All parts for a style × gender share ONE locked head template
  (same canvas, head size, head position, anchor grid), so a region
  extracted from the template model lands in the same place on every model.
- Skin tone and hair color are applied ONCE, globally, AFTER compositing,
  over the union skin/hair masks — so a nose from one variant and lips
  from another can never mismatch in tone. This is the seam-killer.

---

## PART B — Engine changes needed (engine.py / new modules)

### B1. Universal template + anchor grid (new, foundational)
One locked template per style × gender (3 styles × 2 genders = 6 templates):
1600×1600 canvas, identical head bbox, and a normalized anchor grid stored
in the manifest: `eye_line, brow_boxes[L/R], nose_box, mouth_box,
hairline, ears[L/R], jaw, neck_base, chest_letter_zone, words_zone`.
Intake validation rejects any asset whose head bbox deviates >8px from
the template at 1600² — mismatched framing is rejected, never rescaled in.

### B2. Manifest v2 (schema change)
Asset types change from `character_set / frame` to:
`model` (a universal base), `pose_frame`, `part_delta` (category, variant,
gender, style, region), `overlay` (glasses / jewelry / headwear),
`hand` (existing sign layers), plus per-asset `anchors`, `region_mask`,
`status`. Production still loads APPROVED only; a missing part disables
that option in the UI — never a silent substitution.

### B3. Part extractor (new module: `part_extract.py`)
For each part variant frame: diff vs its template base → changed-pixel
mask → dilate + Gaussian feather (≈6px at 1600²) → save region-only RGBA
+ mask as the pool asset. Manual cleanup pass on extraction edges at QA.
This is what Chat's generations feed; Chat never has to draw a part alone.

### B4. Modular compositor (new module: `part_compositor.py`)
Replaces v1's single-image z10 layer. New stack (bottom → top):
- z0 background fill (rendered)
- z5 hair-back region (hair behind shoulders, split from hair-front by body mask)
- z10 pose frame of the chosen model (head locked at template anchors;
  only arms/body differ between poses)
- z20 nose delta · z21 lips delta · z22 eyes delta · z23 brows delta ·
  z24 facial-hair delta (men)
- z30 hair-front region
- z31 glasses overlay · z32 jewelry overlay · z33 headwear overlay
  (headwear suppresses hair-front top where they overlap — conflict rule
  recorded per headwear asset)
- z35 sign hand layer (existing 9 approved, sleeve tinted)
- z40 chest letters (existing renderer + per-garment curve rules)
- z45 Words lettering layer (existing renderer + position offset)
- die-cut white outline computed LAST, on the finished composite

Region blending: feathered alpha + local luminance matching of the delta
to the destination skin (same modulation approach the letter renderer
already uses for fabric), so delta edges disappear.

### B5. Global adjustments AFTER compositing (changed order)
Skin tones 1–6 = one recolor pass over the union skin mask of the finished
composite. Hair colors (12) = one pass over the hair mask. Eye color and
lip color = small recolor passes over iris / lip masks. Because these run
once on the whole composite, parts always match each other.

### B6. Expressions as part bundles (replaces whole-frame moves)
An expression = a named bundle of region deltas (eyes + brows + lips):
smile (default), wink, blink, laugh, blowing kiss. Poses (base / wave /
kiss-body / sign) stay whole frames of the model with a NEUTRAL locked
face region — the chosen parts + expression composite identically onto
every pose, so stickers never change identity between poses.

### B7. Live preview service (new)
engine.py is a one-run CLI today. Live preview needs:
- A stateless `render(config) -> PNG` entry point. Config JSON:
  `{style, gender, model, pose, expression, parts:{hair, brows, eyes,
  nose, lips, facial_hair, glasses, jewelry, headwear}, skin_tone,
  hair_color, outfit_color, letters, words, background}`
- Part cache: extracted regions + masks preloaded / pre-keyed; preview
  renders at 512² (fast), export re-renders at master size + 1024² sticker.
- Same code path serves the web studio (server render or a JS/canvas port
  of the compositor — the layer math is identical either way).
- Randomizer = a config roll over the same axes; no separate code path.

### B8. QA / intake pipeline (new checks)
- Registration check (head bbox vs template, per B1)
- Diff-purity check: a part variant that changed pixels outside its
  category region is rejected (e.g. a "nose" edit that also moved the lips)
- Swap-matrix test: 20 random part combinations per style × gender
  rendered and visually checked for seams before the library opens
- Contact sheet per library: every variant on the same model, one sheet

### B9. What carries over unchanged from v1
Letter rendering (flat + curved, fabric luminance, keyline), sign hand
layers (9 approved), die-cut `make_sticker()`, background fills, pool
status gating, no-AI-at-runtime rule.

---

## PART C — Assets to make (Chat generates these)

**Generation rule for EVERY asset below:** start from the template model
image for that style × gender, edit ONLY the named feature/pose, change
nothing else — same face position, framing, lighting, outfit. An edit that
drifts anything else fails the diff-purity check and is rejected.
Letter-free and logo-free everywhere. Adults, late 20s.

### C1. Universal models — 6 identities × 3 styles = 18 models
Identities: 2 genders × 3 face shapes (oval / round / strong jaw for men;
oval / round / heart for women). Each model = the template head with a
neutral default face (default hair, brows, eyes, nose, lips — parts
replace these), plain black outfit (varsity for men, cardigan/blazer for
women), org color applied digitally later.
Per model, pose frames (neutral face, head locked):
- 3D + Illustrated: base, wave, kiss-body = 3 frames → 12 models × 3 = 36
- Emoji: face only, 1 frame → 6 models × 1 = 6
**Subtotal: 42 frames**

### C2. Part libraries — per style (×3 styles)
Variants are full-frame edits of ONE reference model per style × gender;
the extractor (B3) cuts the region, which then fits every model on that
template.

| Part | Variants | Applies to | Count (×3 styles) |
|---|---|---|---|
| Hair styles | 12 women + 12 men (the W/M hair list from the doubled spec) | per gender | 72 |
| Brows | 6 shapes | per gender | 36 |
| Eyes | 6 shapes (incl. lash variants for women) | per gender | 36 |
| Noses | 6 shapes | per gender | 36 |
| Lips | 6 women + 4 men | per gender | 30 |
| Facial hair | 5 (none, stubble, goatee, mustache, full beard) | men only | 15 |
| Expressions | 4 bundles (wink, blink, laugh, blowing kiss) | per gender | 24 |
| **Part subtotal** | | | **249** |

Emoji note: emoji uses the same libraries in emoji style — face-only
frames, no facial-hair/hair-back split; counts above already include the
emoji style as the third style.

### C3. Overlay libraries — per style (×3 styles)
Generated as full-frame edits too, then extracted as true transparent
overlays (they sit ON the face, no skin blending needed):
| Overlay | Variants | Count (×3 styles) |
|---|---|---|
| Glasses / sunglasses | 5 | 15 |
| Earrings | 5 | 15 |
| Necklaces | 5 (not for emoji) | 10 |
| Headwear | 6 (incl. AKA-style bow, caps, fedora, beanie, bucket) | 18 |
| **Overlay subtotal** | | **58** |

### C4. Already in pool — do NOT remake
- 9 sign hand layers (approved) — sign pose for every model
- Letter fonts/rendering, backgrounds, die-cut — engine-side, zero assets

### C5. Totals
| Block | Images |
|---|---|
| Universal models + poses | 42 |
| Part libraries | 249 |
| Overlays | 58 |
| **Total to generate** | **≈349** |

Every combination of those parts works on every model — that is the
multiplier: 6 identities × 12 hairs × 6 brows × 6 eyes × 6 noses ×
6/4 lips × tones × colors, from 349 gated images.

## PART D — Build order
1. Templates + 1 model per style × gender (6 models) — lock anchors.
2. Engine: manifest v2, extractor, compositor, global adjustments.
3. Proof: full part library for ONE style × gender (3D woman) + swap-matrix
   test. Owner approves seamlessness before mass generation.
4. Chat generates remaining libraries in the C-order above.
5. Live preview service + studio wiring last, on the proven compositor.
