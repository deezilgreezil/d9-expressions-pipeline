# D9 Expressions: existing-asset audit (live v2.2.0, mirrored 2026-12-10)

Scope: all 189 live layers (378 PNG files) from https://d9expressions.digitalagepros.com, mirrored read-only. Renders come from the **unchanged live engine** (d9core.js core-2.1.0-candidate + studio-render.js) in headless Chrome 157 (tools/render_engine.js, tools/harness.html). Governing specs: supplied/specs (GROK-*). Status: CANDIDATE. Nothing here approves anything.

## Counts by character / category

| character | category | layers |
|---|---|---|
| man | brows | 6 |
| man | earrings | 5 |
| man | expr_brows | 5 |
| man | expr_eyes | 5 |
| man | expr_lips | 5 |
| man | eyes | 5 |
| man | facial_hair | 4 |
| man | glasses | 5 |
| man | hair | 12 |
| man | hairback | 1 |
| man | headwear | 6 |
| man | lips | 5 |
| man | model | 1 |
| man | necklaces | 5 |
| man | noses | 6 |
| man | outfit | 4 |
| shared | hand | 63 |
| woman | brows | 6 |
| woman | earrings | 5 |
| woman | eyes | 1 |
| woman | glasses | 5 |
| woman | hair | 4 |
| woman | hairback | 4 |
| woman | lips | 5 |
| woman | model | 1 |
| woman | necklaces | 5 |
| woman | noses | 6 |
| woman | outfit | 4 |

## Classification

| class | layers |
|---|---|
| likely-approved | 106 |
| likely-approved (provenance to re-verify) | 69 |
| unknown | 11 |
| defective | 2 |
| incomplete | 1 |

## Technical findings (automated: tools/audit_existing.py, qa/existing_audit.json)

- 0 missing files, 0 corrupt, 0 wrong size (all 512x512 RGB; alpha in m.R), 0 duplicate pairs, 0 filename-case duplicates, 0 naming-convention breaks.
- Orphans: not checkable (L/ listing returns 403).
- 1 empty layer: hairback-loc_updo.
- 1 low hair-weight layer: man-facial_hair-stubble.
- Alignment notes (by design): man-hair-long_locs (+52 px), man-necklaces-pendant (+46 px).
- Sign hands: 1 mask per sign across 7 tones; luminance falls monotonically from t1 to t6 for all 9.
- Provenance: woman + hands: 217 of 218 files byte-identical to the APPROVED Dec 8 L pack (the odd one is a corrupt file in the pack, not on live). Man: 160 files differ from the Dec 8 man L pack (median mean abs diff 0.11/255; facial hair and long locs differ most, consistent with the CHANGELOG 2.2.0 cleanups).

## Visual / system findings (real-engine renders, inspected by eye)

| id | severity | finding | evidence |
|---|---|---|---|
| HEADWEAR-HAIR | High | No hat-suppresses-hair-front rule in live d9core.js (MODULAR-ENGINE-v2 B4 requires one per headwear asset). By visual count, roughly 18-24 of 78 man hat x hair pairs show poke-through: afro, curly_top and loc_bun with every hat, plus some twists and high-top pairs. The APPROVED Dec 8 man L pack carries headwear-beanie-suppress-afro-m.png and a "suppress" key in its layers.json, but live dropped both and the live engine has no suppress support. | qa/contact_sheets/hats_x_hair_man.png, qa/renders/zoom/zoom_sheet.png |
| TONE-EDGE | High | Unrecoloured or orange rim at the hairline, temples, ears, under the nose and around the lips at tone 6 (and a light rim at tone 1). Faint rectangular face-part patch lines on the woman at tone 6. Matches the "man forehead/eye-line seam in v2.2.0" in GROK-DEPLOY. Fails the STICKER-PHASE1 tone 1/6 safeguard. | qa/renders/zoom2/z.png, qa/renders/zoom/tones_zoom.png, qa/seam_check.json |
| MAN-HAIRBACK | Medium | APPROVED man L pack has back-hair layers for all 12 styles; live ships only long_locs (CHANGELOG: "ship without a back layer, as delivered"). Conflict between the pack and live. | qa/live_vs_supplied_L.json |
| EXPORT-SIZE | Medium | Live export is 512x512 only; STICKER-PHASE1 3.5 requires master native (1254) + 1024x1024. No 1254 masters on the server. | live-mirror/studio.js stickerCanvas() |
| WOMAN-LAG | Medium | Woman live library trails the pool: 4 of 9 pre-expansion hair, eyes pilot only, no headwear or expressions; the 2.2.1 package (77 parts) built Dec 8 is not deployed. | GROK-DEPLOY-2026-12-08.md |
| TONE0 | Low (artistic) | Native pivot shade (#bd805b, shown as Shade 4) is visibly more orange than the ladder around it. | qa/contact_sheets/tones_*.png |
| PACK-CORRUPT | Low | Supplied Drive pack D9-LIVE-3D-woman-approved-parts-L-2026-12-08.zip has a truncated hand-zpb-t4-c.png (32,768 bytes, undecodable). The live copy is fine. | qa/live_vs_supplied_L.json |

## Per-layer exceptions

- **glasses-glasses_sunglasses**: defective. eyes and lashes visible through the dark lenses ("sunglasses iris ghosting", the open quality call in GROK-README)
- **hairback-loc_updo**: incomplete. back-hair layer is empty (alpha 0); harmless, probably intended for an updo
- **man-expr-blink-lips**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-expr-kiss-lips**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-expr-laugh-lips**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-expr-smile-lips**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-expr-wink-lips**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-facial_hair-stubble**: unknown. barely follows Hair colour (low m.B hair weight); CHANGELOG 2.2.0 says it blends from the edges. Needs an artistic call
- **man-glasses-sunglasses**: defective. eyes visible through the dark lenses (same ghosting as the woman's pair)
- **man-lips-lips_cupid**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-lips-lips_full**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-lips-lips_thin**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-lips-lips_wide**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?
- **man-lips-pilot-lips**: unknown. light rim along the upper lip line, strongest at tone 1 (seam score step about 20/255 at the patch edge). Verify: highlight or halo?

## Contact sheets

qa/contact_sheets/: engine_<char>_<cat>.png (every option on the default look), raw_<char>_<cat>.png (straight-alpha layers on a checker), random_<char>.png (12 seeded shuffles), tones_*, haircolor_*, outfits_*, hats_x_hair_man.png, hands.png.
