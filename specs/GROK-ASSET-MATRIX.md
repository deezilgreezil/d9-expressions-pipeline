# D9 Expressions — Layered Asset Library: Asset Matrix

Started Dec 5, 2026. The alternative to per-generation AI: the customer composes a
character from pre-made transparent layers. Zero generation cost per customer.
Locked options source of truth: `project/D9-Expressions-handoff/generator/lib/prompts.js`.
Locked style: stylized polished 3D animated-movie character render, sculpted smooth
forms, large expressive eyes, soft studio lighting — NOT photorealistic, NOT flat
illustration, NOT anime (MASTER-PROMPT-v2).

Standard frame: 1024×1024. Stack order (bottom → top):
outfit → base head → hair → facial hair → jewelry → headwear → eyewear →
move face overlays → arm/hand layers (wave, kiss, sign) → rendered letters on chest.

---

## 1. The full asset matrix (counts are SUMS of layers, not combinations)

| Layer | Locked options | Assets to generate | Tintable? | Multiplies? |
|---|---|---|---|---|
| Base head (face + neck, neutral smile) | person 2 × skin 6 | **12** | No — skin is baked | **YES: person × skin** |
| Outfit torso | 7 outfits | **7** renders (+7 trim masks, derived, not generated) | **Yes** — one neutral render per outfit; main color applied as full tint, trim via mask. All 16×16 color pairs free at runtime | No |
| Hair | 15 styles (bald = no layer) × 6 hair colors | **14** | **Yes** — one neutral render per style, tinted to all 6 hair colors | No |
| Facial hair (men) | 5 options (none = no layer) | **4** | **Yes** — tinted with hair color | No |
| Headwear | 6 options (none = no layer) | **5** | **Yes** — bow takes trim color, hats take main color | No (but see fit flag) |
| Eyewear | 5 options (none = no layer) | **4** | No — frame color is part of the option (gold/black/cat-eye/shades) | No |
| Jewelry | 5 options (none = no layer) | **4** | No — pearls/gold/diamonds carry their own color | No |
| Letters | 1–3 Greek capitals from 24 | **0 images** | Rendered text in trim color | No |
| Wave arm | 3 frames | **18** (+3 sleeve masks, derived) | Sleeve tinted via mask; hand is skin | **YES: 3 frames × 6 skins** |
| Kiss hand | 3 frames | **18** (+3 cuff masks, derived) | Cuff tinted via mask; hand is skin | **YES: 3 frames × 6 skins** |
| Sign arms | 9 signs | **54** | No | **YES: 9 signs × 6 skins — the biggest driver** |
| Move face overlays | wink 1, blink 1, laugh 2 (eyes + mouth), kiss face 1 | **5** | Feature-only line/shading art, no skin patch — skin-independent | No |

**Total generated images to finish the library: 145**
**Derived masks (painted/extracted, not generated): 13** (7 outfit trim, 3 wave sleeve, 3 kiss cuff)
**Total layer files: ≈158**

Combinations covered: 2 person × 6 skin × 15 hair × 6 hair color × 5 facial hair ×
7 outfit × 6 headwear × 5 eyewear × 5 jewelry × 256 color pairs × 14,424 letter
combinations (24¹ + 24² + 24³) × 10 sign states ≈ **2 × 10¹⁴** — effectively unlimited,
from 145 images. That is the whole point of the layered route.

### Where layers genuinely multiply (flagged)
- **Base heads: person × skin (12).** Face shape differs by gender; skin is in the face. No way around it.
- **Hands/arms: × skin (wave 18, kiss 18, signs 54 = 90 of the 145).** A hand in the wrong skin tone is instantly visible. Sleeves/cuffs do NOT multiply — they are neutral + mask-tinted to the outfit color.
- **Signs are the cost driver (54).** A validated skin-tint for hands (generate each sign once in a mid tone, tint to the 6 skins) would cut signs to 9 and the library total to **100**. Unvalidated — hand tinting can look ashy on deep tones; test before committing.
- **Headwear × hair fit (not a count multiplier, a QA risk):** a baseball cap over an afro or long locs will clip. Real builders either restrict those combos or accept the clip. Decide before launch.
- **Hair does NOT multiply by skin or gender:** the locked hair list is one shared list for both persons (prompts.js), and hair sits on top of the head with no skin in the layer.
- **Arms are counted once per skin, shared across genders.** prompts.js does not split hand shapes by gender. Optional refinement (feminine/masculine hands) would double the 90 arm assets — not counted, not recommended for v1.

### Gender parity (confirmed requirement)
- **Bases:** man and woman are separate base layers — 2 persons × 6 skins = 12, same locked style, same framing template for both.
- **Men:** facial hair 4 layers + none; hair list shared with women (all 15 styles selectable for both, per the locked options).
- **Women:** all jewelry/headwear options generated on the shared template; nothing in the matrix is men-only except facial hair, nothing is women-only at all.
- Test composites below cover both: 1 man (ΦΒΣ), 2 women (ΔΣΘ, ΑΚΑ).

### Letters — rendered text, confirmed approach
Letters are **never images**. They render at runtime as text in the trim color on the
outfit chest: bold serif collegiate style. Verified in this run with DejaVu Serif Bold
(full Greek glyph set: Φ Β Σ Δ Θ Α Κ all render). Production should license a true
collegiate/Greek fraternity font for the authentic look. An embroidery feel can be
faked with a dark offset shadow + slight stroke (done in the tests). Payoff: letters
are **always spelled right** — the #1 AI generation failure mode disappears.

### Colors — decision: tintable, not per-color
16 colors × 7 outfits as baked images would be 112 outfit assets alone. Instead:
outfits, hair, facial hair and headwear are generated ONCE in neutral tones and
tinted at runtime (two-zone tint on outfits via trim masks). Colors cost zero assets.

---

## 2. Audit — existing layered-builder vs this matrix

Folder: `project/D9-Expressions-handoff/layered-builder/` — 20 layer webps (1024×1024 RGBA)
+ 4 thumbnails (240×240) + `gifenc.js` + `index.html`.

| Asset | Verdict |
|---|---|
| body-jacket.webp, body-sweater.webp | **Not layers.** Full baked characters: one bald woman, one skin tone, AKA letters baked into the chest, pearl necklace baked in. Unusable as bodies in this matrix (letters/skin/jewelry can't change). Style reference only. |
| hair-locs / hair-natural / hair-bun.webp | **True layers** (transparent, face cutout, correct stack behavior) — but a pink/green AKA bow is baked into all three (headwear must be separate), only 3 of 15 styles, 1 hair color. |
| eyes-wink / eyes-blink.webp | Right concept (small face overlays), wrong execution: skin patch baked in, so they only match one skin tone. Matrix spec is feature-only overlays. |
| arm0–2 / jarm0–2.webp | **Not layers.** Full-character wave frames of the same baked AKA woman (sweater set + jacket set). |
| kiss0–2.webp | Full characters again. |
| kissfront0–2.webp | **True layers** (hand + lips front overlay) — reusable concept, one skin tone only. |
| thumb-*.webp | UI thumbnails for the 4 hair states. Fine for what they are. |
| gifenc.js + index.html | **The runtime pattern is proven**: canvas stack (hair → body/arm → eyes → hair re-clipped in front → kiss front + heart), name banner, PNG + GIF export. This is the compositing model the library plugs into. |

**Missing entirely from the old builder:** men (everything), 5 of 6 skin tones,
12 of 15 hair styles, all facial hair, 5 of 7 outfits, headwear as separate layers,
all eyewear, jewelry as separate layers, all 9 hand signs, laugh, the letters system,
and every tint/mask. Coverage of this matrix: roughly **8 of 145** assets, all locked
to a single AKA woman. Style note: the old art is in the right 3D cartoon family but
glossier/more doll-like than the approved ΔΣΘ/ΦΒΣ prototypes — do not mix the two
generations of art in one product.

---

## 3. Generated in this run (12 layers, Muse generation, $0, prototype only)

Method: generate a bald base head per gender → produce each added element as an
*edit of that same base* → extract the element as a layer by pixel-differencing
edit vs base (guarantees pixel-perfect alignment) → white-key bases/outfits with a
border flood-fill. Raw generations kept in `asset-library/layers-raw/`.

In `asset-library/layers/`:
- base-head-man-deep-brown.png, base-head-woman-medium-brown.png
- hair-short-fade-waves-black.png, hair-shoulder-curls-black.png, hair-long-locs-black.png
- facialhair-full-trimmed-beard-black.png
- headwear-bow-pink-green.png
- jewelry-gold-hoops.png, jewelry-pearls.png
- outfit-varsity-jacket-royalblue-white.png, outfit-blazer-crimson-cream.png, outfit-cardigan-pink-green.png

That is a working vertical slice: 2 of 12 bases, 3 of 14 hair, 1 of 4 facial hair,
1 of 5 headwear, 2 of 4 jewelry, 3 of 7 outfits, letters system live.
**Remaining to finish: 133 generations** (10 bases, 11 hair, 3 facial hair, 4 headwear,
4 eyewear, 2 jewelry, 4 outfits, 90 arm/hand assets, 5 move overlays).

---

## 4. Compositing proof — 3 test characters from layers only

In `asset-library/tests/` (1024×1024, composed in code, no AI generation in the composite):

1. **test1-pbs-man.png** — man, deep brown, fade with waves, trimmed beard, royal blue/white varsity, ΦΒΣ in white.
2. **test2-dst-woman.png** — woman, medium brown, shoulder curls, gold hoops, crimson/cream blazer, ΔΣΘ in cream (small lapel placement, like the approved prototype).
3. **test3-aka-woman.png** — woman, medium brown, long locs, pink/green bow, pearls, pink/green cardigan, ΑΚΑ in green.

**What works:** letters are exact, in order, in the right colors, every time — the
layered route's killer feature. Colors are exact (no AI color drift). Hair, beard,
bow, pearls and hoops all land aligned on the base (diff-extraction works). Style is
one consistent family across all three because every layer descends from the same bases.

**Where layering falls short vs AI generation (honest):**
- **Neck seam.** Head and outfit are separate generations; where they meet there is a visible straight seam and the outfit mannequin's pale neck/chest shows inside the collar, a lighter tone than the character's skin. AI generation blends this invisibly. Production fix: generate outfits on a torso template whose neck opening is painted in the 6 skin tones, or extend the base head layer down into a full neck+chest plate per skin (adds no assets — it's the same 12 bases, framed wider).
- **Lettering look.** Rendered letters read clean and correct but flat — printed, not embroidered. AI letters sit in the fabric with stitch shading (when it spells them right). A collegiate font + shadow gets ~80% of the look.
- **Diff-extraction ghosts.** Edits slightly redraw the face, so raw diffs carry faint face outlines; the layers here were cleaned with darkness/region filters. The beard came out lighter than "full trimmed" (reads as stubble + goatee) because only its darkest pixels survived cleaning. Production layers should be hand-cleaned or generated as isolated elements against a template head.
- **Small jewelry is fragile.** Gold hoops extracted as fragments — visible in the composite, but delicate. Tiny high-detail layers are the hardest to extract automatically.
- **Framing discipline is everything.** Every layer must be generated on the same template framing or nothing aligns. The old builder and the prototypes already proved customers can't tell a well-aligned composite from a generation at sticker size — but a sloppy one fails instantly.

---

## 5. Cost + verdict

**One-time cost to finish the library (133 remaining generations):**
- Via Muse (prototype path): **$0** marginal.
- Via the production API at the high rate implied by the $0.58/set estimate
  ($0.58 ÷ 11 ≈ $0.0527/image, output-only): 145 total images ≈ **$7.64 one-time**;
  with a 2–3× retry factor for rejects, budget **~$15–23 one-time**. Then $0 per customer, forever.

**Break-even vs AI generation:** one AI set = 11 generations. The whole library is
145 generations ≈ **13 AI sets**. At any quality tier the math is identical
(high $0.58/set, medium $0.15, low $0.06 — the library costs ~13 sets' worth of
images at that same tier). **After roughly 14 customers, layered is free and AI is
still charging per head.** At 1,000 customers: AI = $580 / $150 / $60 (high/med/low);
layered = ~$8–23 once. At 10,000: AI = $5,800 / $1,500 / $600; layered = still ~$8–23.

**Verdict: layered wins at Deezil's expected volume — with a hybrid caveat.**
For a D9 sticker/GIF product that lives or dies on volume, layered is the right
economics: near-zero marginal cost, instant delivery (no generation wait), letters
that can never be misspelled, and perfectly consistent characters. AI generation
still wins on seamless blending and embroidery realism, and it needs no 145-asset
upfront build. Recommended split: **layered for the live preview and the standard
product; keep AI generation as the premium tier / fallback** for anything the
library can't express. Before launch, spend the one real effort item: fix the neck
seam via wider base plates, and validate the hand skin-tint shortcut — if it holds,
the library drops to ~100 assets and the arm problem mostly disappears.
