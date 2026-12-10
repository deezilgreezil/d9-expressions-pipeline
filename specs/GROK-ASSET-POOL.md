# D9 Expressions — Asset Pool Audit (Phase 1)

Audited Dec 5, 2026 by visual inspection of every candidate (contact sheets
built from the actual files). Quality mark = the approved ΔΣΘ prototype set
and Deezil's three owner-supplied benchmark images. Statuses:
**APPROVED-CANDIDATE** (meets the mark, usable in the engine prototype —
final APPROVED is Deezil's call), **NEEDS-REGEN** (fails the mark or the
framing; do not pool), **MISSING** (doesn't exist). Nothing from the rejected
`asset-library/` is pooled — its three test composites visibly show the
neck seam and mismatched head/body that got that approach killed, confirmed
again in this audit.

## 1. The ΔΣΘ prototype set — `prototype/` (the quality mark, and engine v1's demo set)

All 1600×1600 RGB, white background (engine keys it). Same woman, same
framing, letters ΔΣΘ small on the blazer's left chest in every frame.

| Asset | File | Type | Verdict |
|---|---|---|---|
| base | media-generation-d9-proto-dst-base-0-538e5ceb….webp | base | **APPROVED-CANDIDATE** — clean, on-style, letters correct |
| wink | media-generation-d9-proto-dst-wink-0-a945eb7f….webp | frame | **APPROVED-CANDIDATE** |
| blink | media-generation-d9-proto-dst-blink-0-8faec47a….webp | frame | **APPROVED-CANDIDATE** |
| laugh | media-generation-d9-proto-dst-laugh-0-6b368ae4….webp | frame | **APPROVED-CANDIDATE** |
| wave 1 | media-generation-d9-proto-dst-wave1-0-ab0f3f65….webp | frame | **APPROVED-CANDIDATE** |
| wave 2 | media-generation-d9-proto-dst-wave2-0-65c0f327….webp | frame | **APPROVED-CANDIDATE** |
| wave 3 | media-generation-d9-proto-dst-wave3-0-9c037fd2….webp | frame | **APPROVED-CANDIDATE with a defect** — framing is wider, character shifted left vs wave 1–2 (visible bounce in the loop); background is off-white textured (keys clean at threshold 230, verified). Regen on base framing when this set is redone letter-free |
| kiss 1–3 | media-generation-d9-proto-dst-kiss1/2/3-0-….webp (kiss2/3 also duplicated as dst-kiss-frame2/3.webp) | frames | **APPROVED-CANDIDATE** — chained edits, same framing, hands complete |
| sign v2 | media-generation-d9-proto-dst-sign-v2-0-0ed8f716….webp (dup: dst-sign-v2.webp) | frame | **APPROVED-CANDIDATE** — triangle reads, solid crimson sleeves (v1's striped-cuff drift fixed); hands sit low and partly overlap the chest letters |
| sign v1 | media-generation-d9-proto-dst-sign-0-4f3b5071….webp | frame | **NEEDS-REGEN / superseded by v2 — do not pool** |
| proto GIFs ×6 | proto-blink/wink/laugh (640², 3f), proto-wave (640², 5f), proto-kiss (640², 4f), proto-sign (640², 3f) | reference outputs | Proof the timelines work; the engine rebuilds GIFs from frames, these are not pool assets |
| stickers ×6 + sheet | stickers/dst-sticker-{base,wink,laugh,wave,kiss,sign}.png (1024² RGBA), dst-sticker-sheet.png (3072×2048) | reference outputs | **APPROVED-CANDIDATE as the sticker look** — clean die-cut white outline; engine reproduces this from frames (verified in v1) |

Caveat for the whole set: **letters are baked in (ΔΣΘ)**. Under the engine
spec, production sets are generated letter-free and letters are rendered.
This set is the demo/quality anchor, not the production template.

## 2. Other prototype generations — `prototype/`

| Asset | Size | Verdict |
|---|---|---|
| media-generation-d9-v2-test-aka-woman-0-17bd5466….webp (AKA woman, pink cardigan, bow, pearls) | 1600×1600 | **APPROVED-CANDIDATE as a base only** — style held under Master Prompt v2, letters AKA correct; no move frames exist |
| media-generation-d9-test-male-phi-beta-sigma-0-3766fdf2….webp (ΦΒΣ man; dup: test-male-character.png) | 1600×1600 | **APPROVED-CANDIDATE as a base only** — on-style, letters correct; bust-crop framing differs from the ΔΣΘ set, no move frames |
| media-generation-d9-replication-1-phi-beta-sigm-0-3d502287….webp (ΦΒΣ man, royal blue varsity) | 1600×1600 | **NEEDS-REGEN** — near-photorealistic; the documented v1 style drift |
| media-generation-d9-replication-2-delta-sigma-t-0-34ddddb5….webp (ΔΣΘ woman #2) | 1280×1920 | **NEEDS-REGEN** — different woman, portrait bust framing; not the set character |
| media-generation-d9-replication-3-alpha-phi-alp-0-ca534deb….webp (ΑΦΑ man) | 1120×2240 | **NEEDS-REGEN** — portrait full-torso framing, proportions off the mark |
| media-generation-d9-fresh-character-dst-0-36d17c55….png (full-body ΔΣΘ pantsuit) | 1120×2240 | **NEEDS-REGEN for pool use** — quality is fine and Deezil approved the look, but full-body framing can't mix with the head-and-upper-body set |

## 3. Sign references — `deploy/ref/`

| Asset | Size | Verdict |
|---|---|---|
| style.png (bald AKA woman, pink cardigan) | 1024×1024 RGBA | **APPROVED-CANDIDATE as style reference only** — it's the generation style anchor, not a character asset |
| signs/{aka,apa,dst,ipt,kap,opp,pbs,sgr,zpb}.png — 9 full-character sign renders | 418×418 RGBA each | **APPROVED-CANDIDATE as sign POSE references** — all on-style, letters correct (AKA, ΑΦΑ, ΔΣΘ, ΙΦΘ, ΚΑΨ, ΩΨΦ, ΦΒΣ, ΣΓΡ, ΖΦΒ), poses clear. NOT pool character assets: letters/outfits are baked to one org each, and 418² is below pool resolution |
| signs/{…}_hands.png — 9 hands-only crops | 138–377px, irregular | **NEEDS-REGEN** — rectangular crops that still contain chin/jaw, jewelry, and the source org's sleeves (sgr crop even clips chest letters). Unusable as engine hand layers; the production hand layer must be alpha-isolated hand + forearm with a tintable sleeve |
| Handoff copies of the same 9 sign renders (`project/…/art/org-characters/*.png`, `project/…/generator/ref/signs/*.png`) | 418×418 | Byte-identical duplicates (md5-verified, 3 copies of each) — no separate audit needed |

## 4. Owner benchmark images — quality mark references (not pool assets)

`examples-from-owner-1-apa-wave.jpg` (1254²), `examples-from-owner-2-dst-sign.jpg`
(1024²), `examples-from-owner-3-aka.jpg` (1024²) — the looks Deezil pointed at
("that's what we want"). Reference only: JPG, letters baked, not generated by
our pipeline.

## 5. Rejected / not audited as pool material

- `asset-library/layers/*` and `layers-raw/*` (12 layers + raw gens) and
  `tests/test1–3` — **rejected approach**; test composites re-verified in
  this audit: visible neck seam, head/body skin mismatch, printed-looking
  letters. Do not pool. `ASSET-MATRIX.md` kept as a coverage checklist only.
- `project/…/layered-builder/*.webp`, `store-demo/media/*` — earlier
  experiments from the handoff (baked full characters, one bald AKA woman,
  one skin tone). Not pool material.
- `test-app/`, `local-test/` — mock/stand-in art from the broken preview
  era. Not pool material.

---

## 6. GAP LIST — what still needs generating (no generation done in Phase 1)

Pool unit = one character set (base + wink + blink + laugh + wave×3 +
kiss×3 = 11 frames, letter-free chest) + sign hand layers. Locked options
source: `project/D9-Expressions-handoff/generator/lib/prompts.js`.

**What exists (updated Dec 5, 2026, Phase 3):** THREE complete letter-free
production sets (ΔΣΘ woman — APPROVED by owner; ΦΒΣ man and AKA woman —
APPROVED-CANDIDATE, awaiting owner review), the legacy baked-letters ΔΣΘ
demo set, 9 APPROVED sign hand layers, and 9 sign pose references. See the
Phase 2/3 status section at the end of this file.

**What's missing, in recommended generation order:**

1. **Sign hand layers (9)** — alpha-isolated hand + forearm for each locked
   sign (apa, aka, kap, opp, dst, pbs, zpb, sgr, ipt), neutral sleeve,
   tintable. Blocks the sign move for every future set; cheapest unblock.
2. **Letter-free ΔΣΘ set regen (11 frames)** — same approved character and
   blazer, clean chest zone, wave3 reframed to match wave1–2. Converts the
   demo set into the first production set (any letters render onto it).
3. **ΦΒΣ man full set (11 frames)** — from the approved-candidate base
   look (royal blue varsity, short fade with waves), reframed to the
   standard head-and-upper-body framing. First men's set.
4. **AKA woman full set (11 frames)** — from the approved v2-test base
   (pink cardigan, long locs, bow, pearls).
5. **Skin-tone coverage: 5 more tones × 2 persons (10 sets, 110 frames)** —
   locked skins are fair, light brown, medium brown, caramel brown, deep
   brown, rich dark brown; only one tone exists today. Generate as edits
   recoloring the approved sets where the model holds identity; otherwise
   fresh sets held to the same framing.
6. **Hair coverage** — locked: 15 styles × 6 colors. Realistically: top
   styles first (short fade with waves, long locs, shoulder-length curls,
   box braids, braided bun, short natural, bald) as full sets on the two
   most popular skin tones per person before going wide. Facial hair
   (5 options, men) rides along as set variants in the same pass.
7. **Outfit coverage** — locked: 7 outfits (varsity jacket, cardigan,
   blazer, hoodie, polo, crewneck, suit + bow tie) × 16 colors. Outfits are
   baked per set, so each outfit is a set variant: prioritize varsity,
   cardigan, blazer, hoodie on existing characters; colors beyond each
   org-typical palette come from tint passes on the outfit region, which
   must be validated per set (tint quality is a Phase 2 experiment, not a
   promise).
8. **Headwear / eyewear / jewelry** — locked lists (6 / 5 / 5 incl. "none").
   These are the one place piece-compositing is safe (no neck join): as
   alpha-isolated overlay assets per character framing, generated after
   the base sets exist. Currently **all MISSING** as overlays.

**Phase 2 entry condition:** items 1–4 done and approved → the engine can
sell four letter-free sets with all six moves. Everything else is breadth.

## 7. PHASE 2/3 STATUS (Dec 5, 2026)

- **Gap item 1 — DONE (Phase 2).** All 9 sign hand layers built and
  **APPROVED** by the owner (pool/sign-hands/*.png; pbs flagged weakest).
- **Gap item 2 — DONE (Phase 2), APPROVED (Phase 3).** Letter-free ΔΣΘ set
  at pool/sets/dst-woman-letterfree/ (11 manifest entries incl. the sign
  path via the dst hand layer). Owner approved Dec 5, 2026 ~7:18 PM CT;
  manifest statuses set to APPROVED. The legacy baked-letters ΔΣΘ set
  remains APPROVED-CANDIDATE as a historical demo.
- **Gap item 3 — DONE (Phase 3), APPROVED-CANDIDATE.** ΦΒΣ man letter-free
  set at pool/sets/pbs-man-letterfree/ (base.png, wink, blink, laugh,
  wave1–3, kiss1–3; sign via the pbs hand layer). Base regenerated
  letter-free from the approved test-man base; all moves are edits of that
  base (wave/kiss chained). Audit: same man in every frame; keyed bboxes
  identical on face frames (100,36)–(1504,1592) @1600px; wave3 bbox widens
  only from the raised arm extending further left — head framing unchanged
  on visual check; five fingers on wave/kiss hands; no letters; style
  matches the approved base (no photorealistic drift). No redos needed.
  Review sheet: ~/workspace/your_files/pbs-letterfree-sheet.png.
- **Gap item 4 — DONE (Phase 3), APPROVED-CANDIDATE.** AKA woman
  letter-free set at pool/sets/aka-woman-letterfree/ (same 10 frame files;
  sign via the aka hand layer). Base regenerated letter-free from the
  approved v2-test base; all moves are edits of that base (wave/kiss
  chained). Audit: same woman in every frame; keyed bboxes identical on
  face frames (232,12)–(1368,1596) @1600px; kiss3 bbox touches x=0 only
  from hair at the left edge — the hand is fully inside the frame on
  visual check; five fingers on wave/kiss hands; no letters; style
  matches the approved base. No redos needed.
  Review sheet: ~/workspace/your_files/aka-letterfree-sheet.png.
- **Remaining gaps:** items 5–8 above (skin-tone breadth, hair, outfit
  variants, headwear/eyewear/jewelry overlays) — unchanged.

## 8. CUSTOMIZATION TRANCHE 1 (Dec 5, 2026)

- **Letter rendering — IMPLEMENTED in `engine.py`** (was missing entirely).
  `render_letters()` per ENGINE-SPEC §5: rendered text into the set's
  recorded `chest_letter_zone`, DejaVu Serif Bold (Tinos not in tree),
  shade + fill + highlight passes, applied identically to every frame and
  every output (character/sticker/emoji/GIFs). The engine now loads any
  pool set from `pool-manifest.json` via `--set <character_set id>
  --letters XXX --trim RRGGBB`; the baked-letters legacy set is refused.
  Proof: 12 renders (3 letter-free sets × 2 combos × base+laugh) — all
  letter bboxes inside the recorded zones, registration pixel-identical
  across frames, zero pixels changed outside the letter layer.
  Sheet: `~/workspace/your_files/d9-letter-proof-sheet.png`; audit:
  `~/workspace/your_files/d9-letter-proof-audit.md`; driver:
  `engine/letter_proof.py`. Note: rendered letters are small — the
  recorded zones are the prototype's small left-chest spots; bigger
  center-chest letters would be a zone re-measure (owner's call).
- **Letter contour fix — women's sets (Dec 5, 2026, owner feedback +
  reference sheets).** Owner: on the women the flat letter row floated
  over the bust/garment curve instead of sitting flush like the man's.
  Owner supplied the placement standard (two 9-character reference
  sheets): per-garment placement — side panel for blazers/cardigans/
  jackets, center for hoodies/crews, always bending with the fabric
  (rule now in ENGINE-SPEC §5). Fix in `engine.py`:
  `render_letters_curved()` — per-glyph placement along a recorded
  quadratic-Bezier anchor curve (`chest_letter_curve` in each set's
  manifest base anchors), glyph rotated to the curve tangent, letter
  layer modulated by the garment's local luminance so it sits in the
  fabric shading. DST blazer set: curve on the wearer-left panel, center
  raised ~9px over the bust apex, arm-side end dropping/rotating ~15°.
  AKA cardigan set: zone moved up 0.02 to mid-bust and shifted right to
  [0.655..0.755] after the first curved proof showed the row straddling
  the green front trim (trim slants to ~x 0.62–0.65 at letter height);
  curve starts level at the trim and falls ~15° toward the arm side.
  Men's sets untouched (no curve recorded; flat renderer, as approved).
  Proof: `~/workspace/your_files/d9-letter-proof-women-fixed.png`
  (both women × base/laugh/wave1 + second combo on base, same letters/
  colors as the original proof) + wave GIFs
  `d9-letter-proof-women-wave-dst.gif` / `-aka.gif` — letters verified
  on-panel, in-zone, identical placement across frames, no swimming in
  the GIF frame check. Awaiting owner approval — nothing marked APPROVED
  by this change.
- **CORRECTION — AKA letter placement (Dec 5, 2026, owner rejection).**
  The owner rejected the first curved proof above: in every AKA frame
  the letters sat LOW (row center cy 0.79) on the side panel below the
  bust, down toward the cardigan's lower torso, and read TINY — in
  wave1 they were barely visible. The "verified" claim in the bullet
  above was wrong for the AKA set; the zone [0.655, 0.76, 0.755, 0.83]
  was too low and too small against the owner's reference standard
  (letters LARGE on the UPPER chest panel, as on the reference AKA and
  at the same visual height as the ΔΣΘ blazer letters). DST's placement
  was sanity-checked and left untouched — on-panel, above the blazer
  button, owner-accepted. Fix (this pass): AKA zone moved up to
  [0.66, 0.672, 0.79, 0.778] with curve p0 [0.66, 0.722],
  p1 [0.725, 0.714], p2 [0.79, 0.728] — upper chest panel, just below
  the shoulder/necklace line, on the clean pink panel right of the
  green front trim and below the loc tips, gentle ~5° arc. Rendered
  letters now measure 211×83 px at 1600 (was 158×71; DST 152×61), row
  cy 0.723, pixel-identical across base/laugh/wave1. Corrected anchors
  are recorded in `pool-manifest.json` (aka base entry). New proof:
  `~/workspace/your_files/d9-letter-proof-women-fixed2.png` + AKA wave
  GIF `d9-letter-proof-women-wave-aka2.gif`, generated by
  `engine/letter_proof_women.py` from the manifest anchors and visually
  checked at full size before delivery. Awaiting owner approval —
  nothing marked APPROVED by this correction.
- **SECOND CORRECTION — AKA placement moved to the center panel
  (Dec 5, 2026, owner rejection of fixed2).** The owner rejected fixed2
  too, with the diagnosis that proved correct: the cardigan piece the
  letters were being put on is TOO SMALL because of the collar — one
  letter landed on the collar, the other two on the sweater, none of
  them aligned. Measured on the AKA base frame (1600², color-classified
  row scans): the two green trim bands run at x ≈565–650 and x ≈1000–
  1075; the wearer-left SIDE panel between the right trim and the
  sleeve/locs offers only ~175px of fragmented pink (broken by loc
  strands), while the fixed2 row measured 211px wide — it physically
  could not fit that panel, so glyphs spilled across edges and tilted
  with the panel's fall. The one genuinely wide clean surface on this
  garment is the CENTER front of the pink top between the trim bands:
  ~350px of continuous pink (x 650–1000 at y 1200), clean below the
  crew collar (collar bottom ≈y 1100). Reference check: the owner's
  reference AKA wears a BUTTONED cardigan, so her wide panel is the
  side panel and her letters sit large on it, below the collar, clear
  of the trim — the logic is "a panel actually big enough," and on
  this open-cardigan base that panel is the center front. Fix (this
  pass): AKA zone/curve moved to the center panel — zone
  [0.43, 0.745, 0.60, 0.845], curve p0 [0.44, 0.792],
  p1 [0.515, 0.782], p2 [0.59, 0.792] (gentle ~4° arc). Rendered row
  254×96 px, bbox x 698–952 — ~48px clear of both trim bands, ~110px
  below the collar, pixel-identical across base/laugh/wave1. Proof:
  `~/workspace/your_files/d9-letter-proof-women-fixed3.png` + AKA wave
  GIF `d9-letter-proof-women-wave-aka3.gif` (driver
  `engine/letter_proof_women.py`, now emitting fixed3). Visually
  verified at full size AND in a native-res chest crop before
  delivery: all three glyphs sit entirely on the one pink surface,
  aligned on one arc, touching neither collar nor trim. DST row
  unchanged (control). Awaiting owner approval — nothing marked
  APPROVED by this correction.
- **THIRD CORRECTION — AKA placement matched to the reference sheets
  directly (Dec 5, 2026, owner's direct instruction).** Owner rejected
  fixed3 as well ("you missed the mark") and directed: stop forcing
  panels and overcomplicating it — match the reference sheets'
  placement, size and curve directly so the letters feel sewn into
  the fabric. Approach changed accordingly: both reference sheets
  were MEASURED (visual grounding + pixel checks on the AKA cells),
  not re-theorized. Reference values (recorded in the AKA base
  anchors under `reference_measurements`): letters on the wearer-left
  chest panel starting at the front opening/placket and running
  outward; row width ≈ 0.40 × head width; glyph height ≈ 0.23–0.28 ×
  head height; row span ≈ 0.56–0.81 of the torso bbox width; row
  near-straight with a gentle ~3° rise toward the outer end, glyphs
  upright; dark-green collegiate block letters (row w/h ≈ 1.8) with
  a white appliqué keyline, reading as sewn/printed on. Applied to
  this base: zone [0.535, 0.733, 0.745, 0.847], curve p0
  [0.545, 0.796], p1 [0.638, 0.788], p2 [0.730, 0.787]; rendered row
  325×154 px at 1600 (bbox x 860–1185, y 1190–1344), centerline
  cy 0.79 (shoulder-line anchor: center ≈ shoulders + 1.78 letter
  heights, corroborated by the neckline-gap anchor — the chin anchor
  used in early iterations reads high on this long-necked base).
  Two renderer additions, both gated per-set in the curve record so
  DST and the men's sets render exactly as before: `outline` —
  white appliqué keyline pass (AKA `outline_frac` 0.042), matching
  the reference letters' keyline and keeping glyphs readable over
  any surface; `glyph_yscale` — AKA 1.25, stretching the engine
  font's glyphs vertically to the references' tall block proportions
  (natural font row w/h ≈ 2.5 vs reference ≈ 1.8; rendered AKA row
  now ≈ 2.1). GEOMETRY CONFLICT, stated plainly: the reference
  cardigan is buttoned and her chest panel is wide; this base's
  cardigan is open and its wearer-left side panel is only ~175–200px
  wide, so a reference-size (~325px) row cannot fit that panel
  alone. Per the owner's instruction the measured row was landed
  where the reference measurements put it — starting right of the
  center front and running outward across her left chest — which
  crosses the wearer-left green trim band (x ≈1000–1075) under the
  row; the keyline keeps every glyph fully readable over the
  light-green band, and the row reads as one appliqué across the
  chest, as in the references. Proof:
  `~/workspace/your_files/d9-letter-proof-aka-reference-match.png`
  (base/laugh/wave1 + the owner's 3D reference AKA character at the
  same display size) + chest-zoom pair
  `d9-letter-proof-aka-reference-zoom.png`, driver
  `engine/letter_proof_aka_reference.py`. Visually verified at full
  size against the reference crop before delivery: size, height,
  curve and keyline match the reference read; letter bbox identical
  across base/laugh/wave1 (no swim). Awaiting owner approval —
  nothing marked APPROVED by this correction. DST and ΦΒΣ
  untouched.
- **New breadth set — `man-locs-hoodie-letterfree`, APPROVED-CANDIDATE.**
  Man, rich dark brown skin, long black locs, full beard, plain black
  hoodie (distinct from the ΦΒΣ man on skin, hair, outfit). 10 frames at
  `pool/sets/man-locs-hoodie-letterfree/` (base + wink/blink/laugh +
  wave1–3 + kiss1–3, all edits of the one base, wave/kiss chained) +
  `generation-*.json` sidecars + `letter-zone-test.png`. Audit in the
  manifest note: same man throughout, five fingers verified on zoomed
  hand crops, no letters, no style drift, no redos. Letter zone is on
  the open center chest between the locs (test-render verified). Engine
  smoke test passed (full 4-output run with ΑΦΑ rendered). Review sheet:
  `~/workspace/your_files/man-locs-hoodie-letterfree-sheet.png`.
  Pool now: 64 assets — 42 APPROVED, 22 APPROVED-CANDIDATE.
- **AKA GARMENT CHANGE — new set `aka-woman-buttoned-letterfree`,
  APPROVED-CANDIDATE (Dec 5, 2026, owner-directed).** After four
  rejected letter-placement passes on the open cardigan, the owner
  approved scrapping the garment layout ("You can mimic the reference
  exactly"). The approved AKA woman (same identity — long locs, large
  pink-and-green bow, pearls) was re-based in a BUTTONED closed-front
  pink cardigan with green trim at the neckline/placket/cuffs, exactly
  like the owner's reference sheets: one wide, clean chest panel. The
  open cardigan set (`aka-woman-cardigan-letterfree`) stays in the
  pool untouched until the owner decides; it is no longer the AKA
  letter surface. 11 manifest entries (base + wink/blink/laugh +
  wave1–3 + kiss1–3 + runtime sign entry) at
  `pool/sets/aka-woman-buttoned-letterfree/`, every frame an edit of
  the one new base (wave/kiss chained), letter-free, no redos. Audit:
  same woman in all frames; framing stable (keyed bboxes vary only at
  hair edges from keying noise; head position visually identical on
  the contact sheet); five fingers on wave/kiss hands; style matches
  the approved sets. Letter anchors reuse the reference-match settings
  (dark green #177245 collegiate block, white appliqué keyline,
  glyph_yscale 1.25, gentle ~3° rise) on the wearer-left chest panel:
  zone [0.555, 0.69, 0.755, 0.805], curve p0 [0.565, 0.752] /
  p1 [0.653, 0.744] / p2 [0.74, 0.743]. One anchor iteration: the
  first buttoned proof sat ~0.5 letter heights low vs the reference
  (center 2.82 letter heights below the chin vs the reference's ~2.3);
  the row moved up 0.045 and now sits just under the V point on the
  upper chest. Final proof, visually verified at full size against
  the reference before delivery: letters entirely on the pink panel,
  large and readable, no trim crossing, no collar contact, letter
  bbox pixel-identical across base/laugh/wave1 —
  `~/workspace/your_files/d9-aka-buttoned-proof.png` + chest zoom
  `~/workspace/your_files/d9-aka-buttoned-zoom.png`, driver
  `engine/letter_proof_aka_buttoned.py`. Pool now: 75 assets — the
  new set's 11 are APPROVED-CANDIDATE, owner's call.
