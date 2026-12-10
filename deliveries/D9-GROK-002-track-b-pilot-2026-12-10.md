# D9-GROK-002: Track B pilot (Grok original assets), pipeline and sandbox engine prototype

Grok (Pebble), Asset Production Director / Lead Engineer, Digital Age Productions. Thursday, December 10, 2026.
Run window: 2:44 PM to about 3:25 PM CST. Local branch: grok-dev in /workspace/d9 (GitHub is not connected, so nothing is pushed).
Governing specs: the GROK- files in 00 Specs and Briefs. I checked again this run and there is no new GROK- prompt since D9-GROK-001.

All of this is CANDIDATE work. Nothing was deployed. The live site, the live mirror, the approved masters and the approved manifests are untouched. I used no paid API and spent nothing.

## 1. Summary

- I built a pipeline (tools/pipeline/) that goes from a structured spec to a generation prompt, then built-in generation against the approved template, registration, diff extraction, masks and engine material channels, 1254 masters plus 512 engine layers, alpha validation, thumbnails, a separate candidate manifest, a sandbox studio, renders through the real engine in headless Chrome, a QA comparison, contact sheets and a ZIP.
- 13 original pilot assets, all accepted after visual inspection: 5 man, 7 woman and 1 sign hand. They cover hair (with back layers), facial hair, headwear (with hair-suppression masks), opaque-lens sunglasses, clothing, earrings, a necklace, an expression and a hand gesture.
- 14 generation attempts. 1 was rejected (the generator resized the head on the first smile). 0 human interventions.
- Sandbox engine prototype (sandbox/d9core.candidate.js), measured on the same 30 man hat-and-hair pairs: hair poke-through above the brim drops from 96,104 px to 1,457 px. With the live engine, all 30 pairs show poke-through. With the candidate, 2 do (bucket hat with afro or long locs). The tone-edge patch cuts warm native-tone rim pixels at the deepest tone by 29% on the approved hair and beards (1,207 to 852 px). That is a real but partial fix, not a cure.

## 2. Gaps against the governing specs, and the pilot slice

Each gap below is something I found myself (files, manifests and renders), with its spec source:

| Gap | Where it comes from | Pilot response |
|---|---|---|
| Man back-hair layers: in the approved pool, 11 of 12 man hair back layers are empty (only long_locs has one), and the live man manifest wires none | MODULAR-ENGINE-v2 z-order (hair back under the body). 04 Approved Pool 3d-man-hair-job3 parts/*/back | Track A: the approved long_locs back is wired in the sandbox. Track B: new shoulder twists (man) and knotless braids (woman), each with a real back layer |
| Hat-over-hair: approved man headwear ships a hair-suppression mask (one identical mask for all 6 hats, everything above about y=407 of 1254), but the live engine ignores it, so hair pokes through every hat | MODULAR-ENGINE-v2 ("headwear suppresses hair-front top ... recorded per headwear asset"). ASSET-MATRIX headwear x hair fit risk | Track A: approved masks wired as S layers, plus the engine patch. Track B: durag and headwrap with their own masks |
| Ghosted sunglasses (eyes show through the live sunglasses lenses, as reported in D9-GROK-001) | D9-GROK-001 audit | Track B: two opaque-lens pairs (man shades, woman cat-eye shades) |
| The woman has no headwear and no expressions live | live layers.json versus ASSET-MATRIX ("nothing is women-only"; all headwear on the shared template) | Track B: headwrap, and a big smile expression (eyes + lips region slots) |
| Tone-edge rim (native orange at hair and beard edges on deep tones) | D9-GROK-001 seam/tone findings. ENGINE-SPEC recolour rules | Engine patch 2, and edge-colour extension in the new pipeline |
| Hand skin-tint shortcut is unvalidated ("generate each sign once in a mid tone, tint to the skins") | ASSET-MATRIX sec. on signs | Track B: one thumbs-up hand, generated once and baked to 7 tones with the engine's recolour maths |
| Woman hairback-loc_updo layer is empty | my audit (qa_compare) | Logged as a Track A defect, not fixed here |
| Phase 1 sticker heroes missing for 5 orgs (KAΨ, ΩΨΦ, ΖΦΒ, ΣΓΡ, ΙΦΘ), the collegiate Greek font, the ZPB sign redo-or-accept and the OPP fist height | STICKER-PHASE1-MANIFEST sec. 1 and 4. README-GROK-ONBOARDING | Not in this pilot. These are hero and sticker work, and they need your artistic calls (sec. 9) |

## 3. Pipeline (tools/pipeline/README.md has the full table)

spec/pilot.json, then the prompt builder, then the built-in GenerateImage tool (the reference is the approved bald 1254 template of the same character, so every edit is drawn on the real template), then process.py:

- register: ORB + RANSAC similarity outside the edit zone, with an ECC silhouette fallback. The tolerance gate is scale 0.97-1.03, rotation under 1 deg and median residual under 2 px.
- zone diff: category zones come from the template anchors. A purity check measures structural drift outside the zone, and pixels outside the zone are always thrown away.
- masks: morphology, small-component removal, and hole fill for hats and outfits.
- alpha: feathered inside the body, un-matted against white outside it. Generated background is never kept, so enclosed regions such as lenses and finger gaps work without white keying.
- edge colour extension, so soft edges carry no baked native skin.
- material channels in the exact live encoding. I checked my 512 encoder against the live man-hair-afro export: mean |Δc| 0.09 and |Δalpha| 0.07 levels out of 255.
- hair front/back split, and hat suppression masks (above-brim or suppress-all).
- 512 engine layers, thumbnails, and a qa-aN.json per attempt.

After process.py: manifest.py (sandbox manifests plus trackb/candidate-manifest.json; approved manifests are never edited), then the headless-Chrome renders through the real engine (live or candidate), then qa_compare.py and contact.py, then the ZIP. hand.py does the same for sign-hand stickers.

## 4. Pilot candidates (all CANDIDATE, awaiting your approval)

| Asset | Gap it fills | Attempts | Registration (scale / median resid px) | Drift out/in | Auto-QA | Visual verdict | Notes |
|---|---|---|---|---|---|---|---|
| man-hair-shoulder_twists | man back-hair layer | 1 | 1.0039 / 0.823 (orb) | 0.032 | PASS | ACCEPT | Front + back layers; back layer 15.5k px at 1254. Residual: faint warm hairline line at the darkest tone (t6). |
| man-facial_hair-chin_strap | new facial hair | 1 | 0.999 / 0.239 (orb) | 0.099 | PASS | ACCEPT | Recolours with hair colour; reads thin at t6. |
| man-headwear-durag | hat-over-hair mask test | 1 | 1.0004 / 0.279 (orb) | 0.135 | PASS | ACCEPT | Suppress-all hair mask (artistic call: a durag hides all hair). |
| man-glasses-shades | fixed sunglasses (opaque lenses) | 1 | 0.9989 / 0.476  | 0.121 | PASS | ACCEPT | Opaque lenses; no ghost eyes at any tone. |
| man-necklaces-gold_rope | new accessory | 1 | 0.9982 / 0.428 (orb) | 0.246 | PASS | ACCEPT | Clean over jacket and hoodie. |
| woman-hair-high_puff | new woman hair | 1 | 0.9984 / 0.233 (orb) | 0.0 | PASS | ACCEPT | No back layer needed. Slicked edges read as a band under light hair colours (blonde/gray). |
| woman-hair-knotless_braids | woman back-hair layer | 1 | 1.0208 / 0.776 (orb) | 0.086 | PASS | ACCEPT | Front + back layers (72k px back). Residual: thin outline near the ears at t6. |
| woman-headwear-headwrap | woman headwear (none live) | 1 | 0.9987 / 0.896 (orb) | 0.071 | PASS | ACCEPT | First woman headwear; suppress-all hair mask. |
| woman-glasses-shades_cateye | fixed sunglasses (opaque lenses) | 1 | 0.9958 / 0.71  | 0.135 | PASS | ACCEPT | Opaque lenses. |
| woman-outfit-turtleneck | new clothing | 1 | 0.9999 / 0.854 (orb) | 0.227 | PASS | ACCEPT | Covers the template blazer fully (9 px uncovered); tints cleanly. |
| woman-earrings-gold_hoops | new accessory | 1 | 0.9986 / 0.647 (orb) | 0.709 | PASS | ACCEPT | Clean. |
| woman-expression-big_smile | woman expressions (none live) | 2 | 1.0 / 0.0 (ecc-silhouette) | 0.468 | PASS | ACCEPT | Attempt 1 REJECTED: generator resized the head (registration scale 0.979, outside 0.97-1.03 with poor residual; face drift 0.9x zone). Attempt 2 accepted; split into eyes + lips region slots. Residual: brows lighter at t6, small chin texture. |
| hand-thumbs_up | new sign-hand gesture (tone-bake test) | 1 | n/a / n/a  | n/a | PASS | ACCEPT | Sign hand sticker, 7 tones baked with the engine's recolour maths; framing matched to hand-zpb (bbox 197-316 vs 191-315). |

Reading the table: drift out/in is the share of structural change outside the category zone. That change is always discarded. Ear and lash shimmer is why the small earrings score 0.71.

## 5. Rejects

- woman-expression-big_smile attempt 1: the generator shrank and shifted the head (registration scale 0.979 with a poor fit, and 37k px of drift outside the zone). Rejected automatically, and I confirmed it visually. Attempt 2 was accepted.
- Pipeline-level corrections I made while inspecting. These were not regenerations; I re-processed the same raw images:
  - The headwrap had white side slivers (generated background) and a cut at the temples (the zone was too tight). I widened the headwear zone to the ears and stopped keeping generated background inside the body.
  - The braids had a skin-coloured lapel-edge line. Hair now keeps only dark pixels plus scalp enclosed by hair.
  - Hairlines had a native-tone fringe at t6. Fixed with edge-colour extension and unmixing the skin share of fringe pixels.
  - The smile cheeks stayed orange at deep tones. The skin classifier now learns from the template's own skin and non-skin colours.
  - The thumbs-up had speckled tone patches. Its sleeve and skin split now uses chroma.
  - Hair specks: tiny components are swept.

  Every one of these issues was seen in an engine render before I fixed it, and checked again in a re-render after.

## 6. Sandbox engine prototype

The files are sandbox/d9core.candidate.js and sandbox/studio-render.candidate.js. Both are copies; the live d9core.js is untouched. The patches are opt-in flags (suppress, skinSplit), and passing false gives the live behaviour back.

| Test (same renders, same QA) | Live engine | Candidate engine |
|---|---|---|
| Hair visible above the hat brim, 6 approved hats x 5 approved hairs (30 pairs), tone 3 | 96,104 px; 30 of 30 pairs poke through | 1,457 px; 2 of 30 (bucket+afro 749, bucket+long_locs 642) |
| Warm native-tone rim pixels at t6, 20 approved hair and beard looks | 1,207 px | 852 px (-29%) |
| Same metric, 4 Track B hair and beard looks | 2 px | 0 px |

Visual: trackb/contact/engine_hats_before_after.png shows locs, buns and afros now sitting under the beanie, cap, fedora, beret and flatcap. trackb/contact/engine_tone_t6_before_after.png shows the tone change, which is subtle.

My view: the suppression patch is worth promoting, and it uses approved data that already ships. The tone patch helps but does not finish the job. Most of the remaining rim on approved hair is baked into those layers' colours, so the fix belongs in the layer export (as the Track B pipeline does), not only in the engine. Promoting either patch needs your approval under the ENGINE-SPEC rule. I have not touched the live engine.

## 7. Track A vs Track B under the same QA (512 engine layers, same checks)

| Check | Track A (live + approved, 124 layers) | Track B (Grok, 15 part layers) |
|---|---|---|
| Correct size (512) | 124 / 124 | 15 / 15 |
| Empty layers | 1 (woman hairback-loc_updo) | 0 |
| Touching the canvas border | 0 | 0 |
| More than 50 px of leftover white background | 1 (man-necklaces-cuban; may be the metal's highlights, not checked) | 0 |
| Layers with tiny stray specks (<8 px) | 31 | 4 |
| Hat poke-through | yes on all 30 pairs with the live engine | durag and headwrap suppress all hair |
| Opaque sunglasses | live sunglasses ghost | both new pairs opaque |

To keep this fair: Track A has far more assets, years of variety and owner-approved art direction. Track B is a 13-asset pilot whose look has not been approved. The Track B art uses the approved style because every edit is drawn on the approved template. Whether it matches your eye is your call, not the QA's.

## 8. Metrics (honest)

| Metric | Value |
|---|---|
| Assets planned / produced | 13 / 13 |
| Generation attempts (built-in GenerateImage) | 14 for the pilot, plus 1 feasibility test in D9-GROK-001 |
| Passed automated QA (final attempt) | 13 / 13 |
| Accepted after visual inspection | 13 / 13 (CANDIDATE, pending your approval) |
| Rejected attempts | 1 (smile a1, head resized) |
| Engine layers written | 15 part layers + 2 suppression layers + 7 hand tone stickers (+ 1 Track A back layer + 6 Track A suppression layers) |
| Human interventions | 0 |
| Wall time | about 40 min (2:44 to about 3:25 PM CST), including pipeline engineering |
| Generation wall time | about 115 s for 11 images in parallel; about 30-60 s for each single image |
| Processing time per asset | about 2-4 s (process.py); renders about 6 s for 72 composites |
| Usage | 14 built-in image generations (included in the Grok Bot subscription; I have not measured the quota impact) |
| Additional cost | $0. No paid APIs. Installed free open-source opencv-python-headless and scipy in a local venv |

## 9. Open artistic calls for Deezil

1. Durag and headwrap: should they hide all hair, as the pilot does, or let long locs and braids hang below?
2. The approved hat suppression is one mask for all 6 hats (it removes all hair above the brim line, including afro volume beside the hat). Keep that look, or ask for per-hat masks?
3. The high puff's slicked edges read like a headband under light hair colours (blonde, gray, auburn). Keep, or soften the edges?
4. The chin strap almost disappears on the deepest tone in black. Is that fine, or should beards get a slight lift at deep tones?
5. The thumbs-up is a general gesture, not one of the 9 org signs. Is that in scope, or should hand work stay on the org signs (ZPB redo-or-accept, OPP fist height)?
6. Should the hat-over-hair engine patch be promoted to the live engine? (Your approval is needed. I have not done this.)
7. Calls still open from D9-GROK-001: native shade orange, stubble recolour strength, the man's upper lip rim. Loc bun through beanie is solved in the sandbox once patch 1 is approved.
8. Approve, reject or request changes on each of the 13 candidates (section 4).

## 10. Not done this run (honest)

- Production dashboard (Phase 7): not built yet. review.json plus the contact sheets are the review surface for now.
- No GitHub push or PR: GitHub is not connected. The commits are on local grok-dev only.
- Hands are produced at 512 sticker resolution only. There is no 1254 or 1024 hand master yet.
- Track A fixes beyond wiring (the empty loc_updo back, the live outfit edge lines seen under the varsity jacket and green blazer, and re-exporting the approved hair colour edges) are logged, not fixed.
- Phase 1 hero stickers and the collegiate font are untouched.
- Mobile and browser compatibility: renders ran in headless Chrome only.

## 11. Files

- Candidates ZIP (uploaded next to this file): D9-GROK-002-trackb-candidates-2026-12-10.zip. It holds the 1254 masters and material masks, the 512 engine layers, the candidate manifest, the sandbox manifests, the QA JSON, the review log, the generation log with prompts, the contact sheets, the showcase renders, the sandbox engine copies and the pipeline scripts.
- Box paths: /workspace/d9/trackb/ (raw, candidates, renders, contact, review.json, qa_compare.json, generation_log.json), /workspace/d9/tools/pipeline/, /workspace/d9/sandbox/.
- Contact sheets: trackb/contact/candidates_woman.png, candidates_man.png, showcase.png, raw_generations_all_attempts.png, engine_hats_before_after.png, engine_tone_t6_before_after.png.
