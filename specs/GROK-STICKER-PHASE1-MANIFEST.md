# D9 Expressions — Phase 1 STICKER-ONLY Asset Manifest

Written Dec 5, 2026. Scope locked by Deezil: **Phase 1 is a sticker
generator ONLY. No animation, no GIF.** Every sticker is a static PNG built
from **premade, quality-gated pool assets** — the engine never generates at
runtime (ENGINE-SPEC §8). The Claude artifact's animation options are
**ignored entirely** for Phase 1.

Sources reconciled in this manifest:
- Claude artifact spec ("D9 Expressions | Collection & Studio", verified
  via live browser by the parent agent) — 9 org studios × 3 styles,
  controls, lettering system, backgrounds, prototype pricing.
- `engine/pool-manifest.json` — 75 entries: **53 APPROVED, 22
  APPROVED-CANDIDATE** (verified by direct read for this manifest).
- `engine/ASSET-POOL.md` (Phases 1–3 + Customization Tranche 1 audits),
  `engine/ENGINE-SPEC.md`, `MASTER-PROMPT-v2.md` (locked style + prompts),
  `project/D9-Expressions-handoff/generator/lib/prompts.js` (locked option
  lists — the older per-character generator; where it conflicts with the
  artifact's org-studio model, the artifact wins for Phase 1 product
  shape and prompts.js wins for option vocabularies).

**How statuses read here:** APPROVED = owner-approved, production-usable.
APPROVED-CANDIDATE = meets the quality mark on audit, still needs Deezil's
final call before it can be a Phase 1 hero. Anything else is a gap.

---

## 1. Phase 1 product shape (from the artifact spec)

### 1.1 The 9 org studios

| # | Studio | Founded | Letters | Character | 3D hero in pool today? |
|---|---|---|---|---|---|
| 1 | Alpha Phi Alpha | 1906 | ΑΦΑ | man | No dedicated hero (see §4 — neutral stand-in only) |
| 2 | Alpha Kappa Alpha | 1908 | ΑΚΑ | woman | **Yes — candidate** (buttoned set) + APPROVED alternate (open cardigan) |
| 3 | Kappa Alpha Psi | 1911 | ΚΑΨ | man | **Missing** |
| 4 | Omega Psi Phi | 1911 | ΩΨΦ | man | **Missing** |
| 5 | Delta Sigma Theta | 1913 | ΔΣΘ | woman | **Yes — APPROVED** |
| 6 | Phi Beta Sigma | 1914 | ΦΒΣ | man | **Yes — APPROVED** |
| 7 | Zeta Phi Beta | 1920 | ΖΦΒ | woman | **Missing** |
| 8 | Sigma Gamma Rho | 1922 | ΣΓΡ | woman | **Missing** |
| 9 | Iota Phi Theta | 1963 | ΙΦΘ | man | **Missing** |

Greek letter strings are grounded in ASSET-POOL §3 (the 9 sign-pose
reference renders, letters verified correct there).

Each studio's **Org color** and **Org accent** are named swatches in the
artifact (they drive letter-color presets and background options). The
exact swatch values are defined in the artifact's studio definitions —
**pull them from the artifact at build time; do not re-derive them.**
The pool's own evidence of studio palettes so far: ΔΣΘ crimson blazer,
ΦΒΣ royal-blue varsity / white trim, ΑΚΑ pink cardigan / green trim,
ΑΦΑ rendered in gold on the black locs hoodie (engine smoke test).

### 1.2 The 3 styles (per studio)

| Style | Artifact behaviour | Premade asset type |
|---|---|---|
| **3D characters** (default) | Full character, org-dressed, all controls | Whole-character stills, Master Prompt v2 locked style (§5.1) |
| **Illustrated** | Flat illustrated version of the studio character | Whole-character stills in a **new** flat style (style lock does not exist yet — §6, Batch 3) |
| **Classic emoji** | Round emoji face, **no hair-color control** | Face-only stills, expression set (§2.3) |

### 1.3 Controls → asset consequence

| Control (artifact) | Values | Premade or rendered? |
|---|---|---|
| Skin tone | 1–6 | **Digital adjustment** (§3.1) — do NOT premake ×6 |
| Hair color | Original, Jet black, Dark brown, Auburn, Copper, Honey, Blonde, Silver, Burgundy, Purple, Royal blue, Pink (12) — not offered for Classic emoji | **Digital adjustment** (§3.2) — do NOT premake ×12 |
| Words (lettering) | Free text + quick adds (org letters, SPR 2001, `#7` line number) | **Rendered** (§3.3) — zero generation |
| Letter font | Collegiate / Classic / Script / Tall block | Rendered — font files, 2 gaps (§3.3) |
| Letter shape | Straight / Arch up / Arch down | Rendered — curve engine exists |
| Letter color / Outline color | White, Black, Gold, Org color, Org accent, or any color-picker value | Rendered |
| Letter size / position | Sliders | Rendered — size exists; position needs an offset parameter (§3.3) |
| Background | None, Org color, Org accent, White, Black | **Rendered** solid fill (§3.4) — zero generation |

Prototype pricing, for reference only (not an asset decision):
$2.99 individual pack · $9.99 complete bundle (all 3 styles in your tone) ·
$49.99 All Access. Pack-content mapping proposed in §2.4.

---

## 2. The full needed asset list

### 2.1 Hero bases — 27 required

**27 hero bases = 9 orgs × 3 styles.** A "hero base" is the studio
character in that style: neutral smile, eyes open, facing forward,
head-and-upper-body, 1600×1600 master (ENGINE-SPEC §2 canvas), white
background keyed by the engine (or true transparency from the production
API). For 3D heroes the chest is **letter-free** (letters are rendered,
§3.3) but the garment is org-dressed in the studio palette — this is the
one place Phase 1 differs from the old prompts.js "no preset org sets"
rule: the artifact's studio model *is* per-org, and Deezil's Dec 5 scope
message adopts the artifact as the Phase 1 spec.

### 2.2 Static pose variants — 3D style

For stickers, each pose is a **separate sticker**, not an animation frame.
The wave×3 / kiss×3 chains existed only to animate; a sticker pack needs
**one canonical frame per pose**. The proven prototype sticker pack
(`prototype/stickers/`, §4.3) shipped 6: base, wink, laugh, wave, kiss,
sign. This manifest defines **7 per 3D hero** — the proven 6 plus blink,
which is free for every pool set because the frame already exists:

| Pose | Canonical frame | Source rule |
|---|---|---|
| base | base | The hero itself |
| wink | wink | Edit of base (Master Prompt v2) |
| blink | blink | Edit of base |
| laugh | laugh | Edit of base |
| wave | **wave1** (raised hand, palm forward) | Edit of base; wave2/wave3 are spares — bonus stickers only, never required |
| kiss | **kiss3** (hand out to the side of the chin, palm flat — the finished blow-a-kiss pose reads best standing alone) | Chained edit; kiss1/kiss2 are spares |
| sign | base + the org's APPROVED sign hand layer composited (z 20, sleeve tinted to outfit) | ENGINE-SPEC §4 production path — **no new generation**, the 9 hand layers already exist (§4.2) |

**3D total: 9 heroes × 7 poses = 63 sticker bases**, of which each hero
costs 6 generations (base + wink + blink + laugh + wave1 + kiss-chain
counted as its edits) and the sign pose costs 0.

### 2.3 Static pose variants — Illustrated and Classic emoji

- **Illustrated:** same 7-pose pack per hero as 3D (sign included — flat
  hand layers would need flat-style sign composites; reuse the pose from
  the 418² sign references in `deploy/ref/signs/` as the *pose guide*,
  never as production art — they are below pool resolution).
  **9 heroes × 7 = 63 sticker bases.**
- **Classic emoji:** face only — no body, no sign pose, no hair-color
  control (artifact). Pack = **4 expressions per org: smile (base), wink,
  laugh, blowing kiss.** Skin tone 1–6 still applies (digital adjustment,
  §3.1). **9 orgs × 4 = 36 sticker bases.**

**Full build-out premade total: 63 + 63 + 36 = 162 sticker base images.**
Everything else in the product (tones, hair colors, lettering,
backgrounds, die-cut outline) is a render/adjustment layer on top of
these 162 — see §3. That is the entire point of the premade model:
162 gated images carry every combination the controls offer.

### 2.4 Pack mapping (proposed, from the artifact's price points)

- **Individual pack ($2.99)** = one studio × one style × the full pose
  pack (7 stickers for 3D/Illustrated, 4 for Classic emoji), in the
  customer's chosen tone/hair/lettering/background settings.
- **Complete bundle ($9.99)** = one studio × all 3 styles in your tone
  (7 + 7 + 4 = 18 stickers).
- **All Access ($49.99)** = all 9 studios × all 3 styles (162 stickers).

### 2.5 Per-asset production requirements (AAA gate)

Every premade image must pass the existing pool gate before entry
(ENGINE-SPEC §1, MASTER-PROMPT-v2): locked style wording in the prompt;
moves are **edits of that hero's own base, never fresh generations**;
same face, same framing, no seams, no drift; hands complete with five
fingers and fully in frame; no text, logo, or watermark; letters never
baked (except the legacy ΔΣΘ demo, §4.3). Plus, per hero, two one-time
**annotation assets** recorded in `pool-manifest.json` (not images):
`chest_letter_zone` + `chest_letter_curve` anchors, and a hair-region
mask + skin-region mask for the §3 adjustments.

---

## 3. Rendered / adjusted layers — NOT generated assets

### 3.1 Skin tones 1–6 — RECOMMENDATION: digital adjustment, do not premake

The artifact prototype itself treats skin (and hair) as **digital color
adjustments** on one master. Follow it:

- Premake **one canonical tone per hero** (the tone the approved sets and
  reference sheets already use).
- Deliver tones 1–6 as a masked skin-region adjustment at render time:
  remap skin luminance/hue along the locked prompts.js skin ladder —
  proposed mapping 1=fair, 2=light brown, 3=medium brown, 4=caramel
  brown, 5=deep brown, 6=rich dark brown (confirm direction against the
  artifact's 1–6 order at build time) — preserving shading, highlights,
  and facial features; hair, clothing, and background untouched.
- **Why not premake:** 27 heroes × 6 tones = 162 masters before poses
  (972 sticker bases at full pose count) for a control the prototype
  already proves as an adjustment. Premaking also re-opens identity
  drift on every tone.
- **AAA safeguard:** before launch, test-render every hero at tones 1
  and 6 (the extremes). Any hero whose adjustment fails the quality
  mark gets **bookend masters** premade for that hero only (tones 1
  and 6 as edits of its base, poses re-edited from them) — budgeted as
  an exception, not the system.

### 3.2 Hair colors (12) — RECOMMENDATION: digital adjustment, do not premake

- Same model: one hair-region mask per hero; recolor by hue/luminance
  remap preserving strand shading and highlights. **Original** = the
  hero as drawn (no pass). Classic emoji: control not offered, no work.
- Edge cases to validate in Batch 2 test renders: Silver and Blonde
  (luminance lift washes out strand detail if pushed flat), Royal blue
  and Pink (saturated fashion colors — must not bleed into skin/bow
  regions sharing the hue; the ΑΚΑ bow is pink, so her mask boundary is
  the critical test).
- Bald heroes (if any studio hero is generated bald) make the control a
  no-op for that studio — the UI should hide it rather than fake it.

### 3.3 Lettering system — rendered text, never generated

Two different things must not be conflated (artifact note): **Words
lettering is added ON TOP of the art** as a sticker text layer;
**letters printed on clothing stay as drawn** — and under our pool rules
clothing letters are not drawn at all, they are the §5 chest-zone render.
Phase 1 implements Words as its own top layer (z 40 in the ENGINE-SPEC
stack, above the character), independent of the chest zone.

| Component | Status in tree | Gap |
|---|---|---|
| Free Words text | Renderer exists (`engine.py render_letters()` / `render_letters_curved()` — shade + fill + highlight passes through a glyph mask, fabric-luminance modulation) | Words layer needs its own placement zone per hero (default: below-chin / lower-third overlay zone) — annotation only |
| Quick adds: org letters | Greek glyphs render today (Tinos Bold / DejaVu fallback path proven in Tranche 1 proofs) | None |
| Quick adds: `SPR 2001`, `#7` | Latin/numeric text — trivially rendered once a font with those glyphs is chosen | `#7` is a template: the line number is the customer's value, not a literal |
| Font: Classic | **Tinos Bold ships in the handoff** (`project/…/store-demo/fonts/tinos-greek-700-normal.woff2`, `tinos-latin-700-normal.woff2`) — current engine font family | None |
| Font: Tall block | **Bebas Neue ships in the handoff** (`bebas-neue-latin-400-normal.woff2`) | Greek glyph coverage unverified — Words is mostly Latin, org-letter quick adds are Greek; verify before relying on it for Greek |
| Font: Script | **Lobster ships in the handoff** (`lobster-latin-400-normal.woff2`) | Latin only — Greek script quick adds need a fallback (render Greek adds in Classic when Script is chosen) or a Greek script font |
| Font: Collegiate | **MISSING** — no collegiate block font in tree; the ΑΚΑ proofs approximated it with Tinos + `glyph_yscale 1.25` + white keyline (`outline_frac 0.042`) | Source a licensed collegiate block font **with Greek caps** — this is the org-letter font, it is the one real font gap |
| Shape: Straight | Flat renderer exists | None |
| Shape: Arch up / Arch down | Curved renderer exists (quadratic-Bezier centerline, per-glyph rotation to tangent — built for chest curves) | Needs two arch presets (up = negative sag, down = positive sag) parameterised on the same curve code — code, not assets |
| Letter color | Fill pass takes any hex; presets White / Black / Gold / Org color / Org accent resolve to the studio swatches (§1.1) | None |
| Outline color | Outline/keyline pass exists (gated per-set in the curve record today) | Generalise the keyline pass to the Words layer with its own color — code, not assets |
| Size slider | Auto-fit font sizing exists (`_fit_font`) | Expose as a scale range around auto-fit — code |
| Position slider | **Not implemented** — zones are fixed anchors today | Add a zone-offset parameter to the renderer — code, not assets. Do this before any new hero's anchors are treated as final |

Chest-zone letter rendering (the on-clothing letters) is **already
implemented and proven** for the 4 letter-free sets in §4.1 (Tranche 1:
12 renders, pixel-identical registration, zero pixels changed outside
the letter layer), including the curved/Bezier path and the ΑΚΑ
buttoned-set reference-match settings. New heroes each need their zone +
curve measured once (§2.5).

### 3.4 Backgrounds — rendered, zero assets

None (transparent) / Org color / Org accent / White / Black = a solid
fill composited at z 0 behind the keyed character (ENGINE-SPEC §3).
No generation, no per-org asset — the fill color comes from the studio
swatches. With a background selected, the die-cut outline (§3.5) still
traces the character, not the canvas edge.

### 3.5 Die-cut white outline spec (the sticker finish)

From ENGINE-SPEC §6, implemented in `engine.py make_sticker()` and
already matching the approved prototype sticker pack look:

1. Key the character (flood-fill from canvas edges, threshold 230,
   0.7px matte feather — interior whites like teeth/cream tops are
   never eaten).
2. Silhouette = character alpha, dilated (MaxFilter, **~18px at the
   1600px master canvas**), painted **white**.
3. Composite order: background fill (if any) → white silhouette →
   character → sign hand layer (if sign pose) → chest letters → Words
   layer.
4. Trim to the silhouette bbox + 24px pad; transparent outside the
   outline.
5. Exports: **master sticker PNG at native size** and a **1024×1024
   PNG** (the proven prototype sticker size, `prototype/stickers/`);
   the 512×512 fit is the emoji-size export if a pack needs it.

AAA checks per sticker: outline width uniform around hair and hands;
no white halo gaps at locs/braids silhouettes; no interior holes
(between arm and torso) filled or eaten incorrectly; outline survives
the tone/hair adjustments (adjustments run **before** the silhouette
is computed, so the outline always traces the final art).

---

## 4. Inventory — what already exists and is APPROVED

All paths are relative to `engine/` unless they start with
`prototype/` or `deploy/` (relative to `~/workspace/d9-expressions/`).
Every set below is 1600×1600, white background (engine keys it),
letter-free chest, every pose an edit of the set's own base.

### 4.1 APPROVED letter-free sets — 4 sets, 44 manifest entries

For stickers each set yields the **7 poses of §2.2** (wave2/3 and
kiss1/2 exist on disk as spares).

**a) `dst-woman-curls-blazer-letterfree` — ΔΣΘ woman, crimson blazer,
shoulder-length curls — APPROVED (owner, Dec 5)**
`pool/sets/dst-woman-letterfree/`: `base.webp`, `wink.webp`,
`blink.webp`, `laugh.webp`, `wave1.webp` (+ `wave2.webp`, `wave3.webp`
spares), `kiss3.webp` (+ `kiss1.webp`, `kiss2.webp` spares); sign =
base + `pool/sign-hands/dst.png`. Chest zone + curve anchors recorded.
→ **Directly fills the Delta Sigma Theta 3D hero slot, all 7 poses.**

**b) `pbs-man-varsity-letterfree` — ΦΒΣ man, royal-blue varsity, white
trim, short fade with waves — APPROVED (owner, Dec 5 voice call)**
`pool/sets/pbs-man-letterfree/`: `base.png`, `wink.png`, `blink.png`,
`laugh.png`, `wave1.png` (+ `wave2.png`, `wave3.png`), `kiss3.png`
(+ `kiss1.png`, `kiss2.png`); sign = base + `pool/sign-hands/pbs.png`
(hand layer flagged weakest of the nine in its audit — acceptable, but
the first candidate for a regen pass). Chest zone recorded.
→ **Directly fills the Phi Beta Sigma 3D hero slot, all 7 poses.**

**c) `aka-woman-cardigan-letterfree` — ΑΚΑ woman, OPEN pink cardigan,
green trim, long locs, large pink-and-green bow, pearls — APPROVED
(owner, Dec 5 voice call)**
`pool/sets/aka-woman-letterfree/`: `base.png`, `wink.png`, `blink.png`,
`laugh.png`, `wave1.png` (+ `wave2.png`, `wave3.png`), `kiss3.png`
(+ `kiss1.png`, `kiss2.png`); sign = base + `pool/sign-hands/aka.png`.
→ **APPROVED alternate for the AKA 3D slot.** Note the history: this
set's *chest panel* was rejected four times as a letter surface
(ASSET-POOL §8) and superseded for that purpose by the buttoned set
(§4.4). As **sticker art** it is fully approved; the Words layer (§3.3)
sits on top and does not need the chest panel. Recommend: buttoned set
= primary AKA hero, this set = alternate-outfit sticker variant.

**d) `man-locs-hoodie-letterfree` — man, rich dark brown skin, long
black locs, full beard, plain black hoodie — APPROVED**
`pool/sets/man-locs-hoodie-letterfree/`: `base.webp`, `wink.webp`,
`blink.webp`, `laugh.webp`, `wave1.webp` (+ `wave2.webp`, `wave3.webp`),
`kiss3.webp` (+ `kiss1.webp`, `kiss2.webp`). Chest zone recorded (open
center chest between the locs, test-render verified); the engine smoke
test rendered **ΑΦΑ** on this set successfully.
⚠️ **Manifest discrepancy found in this audit:** the set's sign entry
points at `pool/sets/man-locs-hoodie-letterfree/sign.webp`, which
**does not exist on disk** (verified by directory listing). Until that
is corrected, this set's sign pose = base + a sign hand layer
composite, like the other sets — it has no baked sign frame.
→ **Neutral men's set.** Not org-dressed, so it is not a true studio
hero for any org — but in black + rendered gold letters it is the
closest existing stand-in for Alpha Phi Alpha, and a generic filler
for any men's studio in a pinch. It does **not** close the APA gap.

### 4.2 APPROVED sign hand layers — 9 of 9 (Phase 2, owner-approved)

Alpha-isolated hand + forearm, 1024×1024, transparent, plain charcoal
sleeve (tintable to outfit color), `engine/pool/sign-hands/`:
`apa.png`, `aka.png`, `kap.png`, `opp.png`, `dst.png`, `pbs.png`
(flagged weakest — hand-on-chin reads poorly without a chin in frame),
`zpb.png`, `sgr.png`, `ipt.png`. Per-sign verification:
`pool/sign-hands/MANIFEST.md`.
→ **The sign pose for every current and future 3D set is already
covered.** Zero generation needed for 3D sign stickers.

### 4.3 APPROVED-CANDIDATE and reference material (not production heroes)

- **`aka-woman-buttoned-letterfree` — APPROVED-CANDIDATE (11 entries).**
  Same AKA woman re-based in a **buttoned** closed-front pink cardigan
  (owner-directed garment change to mimic the reference exactly).
  `pool/sets/aka-woman-buttoned-letterfree/`: `base.png`, `wink.png`,
  `blink.png`, `laugh.png`, `wave1.png`, `wave2.png`, `wave3.png`,
  `kiss1.png`, `kiss2.png`, `kiss3.png`; sign = base +
  `pool/sign-hands/aka.png`. Letter anchors recorded and proof-verified
  (`~/workspace/your_files/d9-aka-buttoned-proof.png`). **This is the
  intended primary AKA 3D hero — it needs only Deezil's approval, zero
  generation.**
- **Legacy `dst-woman-curls-blazer` prototype set — APPROVED-CANDIDATE
  (11 entries), letters ΔΣΘ baked in.** `prototype/` files
  (`media-generation-d9-proto-dst-*.webp`, sign = `…-sign-v2-…webp`;
  wave3 has a known framing defect). Usable **only** as ΔΣΘ-exact
  stickers. Its finished sticker pack is the die-cut quality proof:
  `prototype/stickers/dst-sticker-{base,wink,laugh,wave,kiss,sign}.png`
  (1024² RGBA) + `dst-sticker-sheet.png`. Do not build Phase 1 on it —
  the letter-free set (§4.1a) supersedes it.
- **Sign pose references — reference only.** `deploy/ref/signs/{apa,aka,
  kap,opp,dst,pbs,zpb,sgr,ipt}.png` (418×418, letters/outfits baked,
  below pool resolution) + `deploy/ref/style.png` (style anchor).
  These are the pose guides for future Illustrated sign poses and for
  any hand-layer regen — **never production sticker art**.
- **Owner benchmarks — reference only.** `examples-from-owner-1-apa-
  wave.jpg`, `examples-from-owner-2-dst-sign.jpg`,
  `examples-from-owner-3-aka.jpg`, plus the two 9-character reference
  sheets behind ASSET-POOL §8 (2D sticker + 3D styles — the Illustrated
  style's visual anchor for Batch 3).

### 4.4 Inventory totals

| Category | Count |
|---|---|
| APPROVED manifest entries | 53 (44 set entries + 9 hand layers) |
| APPROVED-CANDIDATE entries | 22 (11 buttoned AKA + 11 legacy DST) |
| Complete APPROVED letter-free sets | 4 (DST woman, PBS man, AKA woman open cardigan, locs hoodie man) |
| 3D sticker poses ready today (4 approved sets × 7) | 28 (+ 7 more the moment buttoned AKA is approved) |
| Sign hand layers | 9 / 9 APPROVED |
| Illustrated assets | **0** |
| Classic emoji assets | **0** |

---

## 5. GAP table — needed vs in pool vs missing, per org × style

Legend: ✅ covered by APPROVED pool assets · ◐ candidate / stand-in only
(owner decision or partial) · ❌ missing, must generate · R = rendered /
adjusted, no asset needed.

| Studio | 3D hero + 7 poses | Illustrated hero + 7 poses | Classic emoji × 4 expr. | Sign pose | Tones 1–6 / Hair colors | Lettering / Background |
|---|---|---|---|---|---|---|
| Alpha Phi Alpha (ΑΦΑ, man) | ◐ No dedicated hero. Stand-in: `man-locs-hoodie-letterfree` (all poses APPROVED, ΑΦΑ smoke-tested) — black hoodie, not org-dressed. Dedicated black/old-gold varsity hero ❌ | ❌ | ❌ | ✅ `pool/sign-hands/apa.png` | R (§3.1/§3.2) — needs hair/skin masks for whichever hero ships | R (§3.3/§3.4) |
| Alpha Kappa Alpha (ΑΚΑ, woman) | ◐→✅ Primary: buttoned set, all poses, **APPROVED-CANDIDATE** — approval only, no generation. Alternate ✅: open-cardigan set APPROVED | ❌ | ❌ | ✅ `pool/sign-hands/aka.png` | R — pink-bow/hair mask boundary is the critical recolor test | R — chest anchors already recorded for both AKA sets |
| Kappa Alpha Psi (ΚΑΨ, man) | ❌ No men's crimson set exists | ❌ | ❌ | ✅ `pool/sign-hands/kap.png` | R after hero exists | R after anchors measured |
| Omega Psi Phi (ΩΨΦ, man) | ❌ | ❌ | ❌ | ✅ `pool/sign-hands/opp.png` | R after hero exists | R after anchors measured |
| Delta Sigma Theta (ΔΣΘ, woman) | ✅ `dst-woman-curls-blazer-letterfree` — all 7 poses APPROVED; finished sticker-pack proof exists from the legacy set | ❌ | ❌ | ✅ `pool/sign-hands/dst.png` | R — masks to annotate on the approved set | R — zone + curve anchors recorded |
| Phi Beta Sigma (ΦΒΣ, man) | ✅ `pbs-man-varsity-letterfree` — all 7 poses APPROVED | ❌ | ❌ | ✅ `pool/sign-hands/pbs.png` (weakest layer — first regen candidate) | R — masks to annotate | R — zone recorded |
| Zeta Phi Beta (ΖΦΒ, woman) | ❌ No women's royal-blue set; the PBS man cannot substitute (person mismatch) | ❌ | ❌ | ✅ `pool/sign-hands/zpb.png` | R after hero exists | R after anchors measured |
| Sigma Gamma Rho (ΣΓΡ, woman) | ❌ | ❌ | ❌ | ✅ `pool/sign-hands/sgr.png` | R after hero exists | R after anchors measured |
| Iota Phi Theta (ΙΦΘ, man) | ❌ Locs set is a neutral stand-in at best, not an ΙΦΘ hero | ❌ | ❌ | ✅ `pool/sign-hands/ipt.png` | R after hero exists | R after anchors measured |

**Gap totals**

| Gap | Count |
|---|---|
| Hero bases needed (9 × 3 styles) | 27 |
| Heroes covered by APPROVED sets | 2 cleanly (ΔΣΘ 3D, ΦΒΣ 3D) + 1 APPROVED alternate (ΑΚΑ open cardigan) |
| Heroes covered pending one approval | 1 (ΑΚΑ buttoned, 3D) |
| 3D heroes still to generate (dedicated) | **6** — ΑΦΑ, ΚΑΨ, ΩΨΦ, ΖΦΒ, ΣΓΡ, ΙΦΘ |
| Pose-variant generations for those 6 (wink, blink, laugh, wave1, kiss chain ≈ 5 edits each; sign = composite, 0) | **≈30 edits + 6 bases = 36 generations** |
| Illustrated heroes + poses to generate | **9 heroes, 63 sticker bases** (blocked on a flat-style lock, §6 Batch 3) |
| Classic emoji to generate | **9 heroes, 36 expression bases** |
| Sign hand layers | **0 missing** (9/9 APPROVED) |
| Font gaps | **1 real gap** (Collegiate with Greek caps) + 2 coverage verifications (Bebas Greek, Lobster Greek fallback) |
| Renderer code gaps (not assets) | Words-layer position slider (zone offset), generalised outline-color pass for Words, arch up/down presets |
| Data fix | `man-locs-hoodie-letterfree` sign entry points at a non-existent `sign.webp` — correct the manifest entry to the hand-layer composite path |
| Annotation gaps | Hair + skin masks and Words overlay zone for the 4 approved sets; chest zone/curve + masks for every new hero at generation time |

---

## 6. Recommended generation order (reuse-first)

**Batch 0 — decisions and fixes, zero generation.**
1. Deezil approves `aka-woman-buttoned-letterfree` → AKA 3D slot closes
   (35 3D sticker poses ready across 5 sets).
2. Fix the locs-set sign manifest entry (§5).
3. Annotate hair/skin masks + Words overlay zones on the 4 APPROVED
   sets; ship the renderer code gaps (position offset, Words outline
   pass, arch presets) so DST / PBS / AKA / locs stickers are fully
   customisable end-to-end. **Phase 1 can soft-launch on these studios
   after Batch 0 + Batch 2 validation.**

**Batch 1 — the six missing 3D heroes (the core generation batch).**
Per hero: 1 base under Master Prompt v2 (org-dressed, letter-free
chest, studio palette) + edits for wink, blink, laugh, wave1, and the
kiss chain (kiss3 ships; kiss1/2 kept as spares since the chain produces
them anyway) + anchors/masks measured at intake. Sign pose = existing
hand layer, 0 generations. **36 generations total.**
Order inside the batch (women first — the DST/AKA edit workflow is the
most proven; men's sets reuse the PBS workflow):
1. ΖΦΒ woman (royal blue — palette adjacency to the proven PBS set)
2. ΣΓΡ woman
3. ΚΑΨ man (crimson — palette adjacency to the proven DST set)
4. ΩΨΦ man
5. ΑΦΑ man, dedicated varsity (retires the locs stand-in; locs set
   stays in the pool as a neutral extra character)
6. ΙΦΘ man

**Batch 2 — adjustment validation, zero generation.**
Test-render every shipping 3D hero at skin tones 1 and 6 and hair
colors Silver, Blonde, Royal blue, Pink (the §3 stress cases). Pass =
adjustment ships; fail = bookend masters for that hero only (§3.1).
In parallel: source the Collegiate Greek font, verify Bebas/Lobster
Greek coverage, lock the Words fallback rule.

**Batch 3 — Illustrated style (9 heroes × 7 poses = 63).**
Blocked on one creative decision first: a **flat-illustration style
lock** (Master Prompt v2 explicitly forbids flat illustration — it is a
3D-only lock). Write the illustrated style block using the owner's 2D
sticker reference sheet as the visual anchor, generate ONE hero (ΔΣΘ —
its 3D set is the quality mark), get Deezil's approval on the style,
then run the remaining 8 heroes + pose edits in studio order.

**Batch 4 — Classic emoji (9 orgs × 4 expressions = 36).**
One emoji style lock (round face, studio palette accent, no hair-color
control), smile base per org + wink/laugh/kiss expression edits.
Cheapest batch — no bodies, no hands, no sign poses, no chest zones.

**Batch 5 — optional breadth (only if the product asks).**
Wave2/3 and kiss1/2 spares as bonus stickers for sets that have them;
a PBS hand-layer regen (weakest of the nine); extra neutral characters
(the locs-hoodie pattern) as non-org bonus packs. None of this blocks
launch.

**Explicitly NOT in Phase 1:** animation timelines, GIF export, the
engine's §4 rig work, per-tone or per-hair-color premade sets, and any
runtime AI generation. The `engine.py` GIF/emoji-pipeline code stays
as-is for a later phase; Phase 1 uses only its keying, letter-render,
and `make_sticker()` paths.

---

*End of manifest. Companion files: `pool-manifest.json` (asset truth),
`ASSET-POOL.md` (audit history), `ENGINE-SPEC.md` §§3/5/6 (layer stack,
letter rendering, sticker export), `MASTER-PROMPT-v2.md` (generation
prompts for every Batch 1/3/4 image).*
