# D9 Expressions: Project Record (Grok Bot / "Pebble")
Last updated: 2026-12-10, about 3:00 PM CT. Repo: /workspace/d9 (local git; branches production-baseline and grok-dev).
Rule of precedence: the **supplied governing specs (supplied/specs/GROK-*.md) override** anything inferred from the live site and the preliminary brief (Deezil, t3u). Labels: INFERRED = my reading of code or data; [NEEDS SPEC] = not determined.

## 1. Supplied materials: present / missing
| Brief item | Status | Where |
|---|---|---|
| Master asset specification | PRESENT | GROK-MODULAR-ENGINE-v2 (governing engine), GROK-MASTER-PROMPT-v2 (style), GROK-STICKER-PHASE1-MANIFEST (Phase 1 scope + exports), GROK-AGENT-WORK-SPLIT (1254 canvas), GROK-ENGINE-SPEC v1 (superseded for customizable product), GROK-ASSET-MATRIX, GROK-ASSET-POOL, GROK-DEPLOY-2026-12-08, GROK-README-GROK-ONBOARDING |
| Existing approved artwork | PARTIAL | 04 Approved Pool: small files, manifests and split parts-manifests downloaded; full 3D packs (about 1.3 GB) not yet pulled. D9-LIVE-3D-{woman,man}-approved-parts-L-2026-12-08 (512 L layers) present |
| Character templates | PARTIAL | template and pilot inside approved packs (3d-woman-pilot-parts-APPROVED, 3d-man-pilot); no standalone template-plus-anchor-grid document [NEEDS SPEC: anchor grid values at 1254] |
| Asset manifests | PRESENT (pool-level) / MISSING (engine/pool-manifest.json, per README "Muse workspace, not yet transferred") | per-batch manifest.json in pool packs; CANDIDATE d9_manifest_definition v1/v2 |
| Rendering engine | PRESENT | live d9core.js (JS 512 port); Python d9engine core-1/core-2 (02 Duet, 04 pool); DUET-STARTER-PACK pilot-code (engine.py, part_extract.py, part_compositor.py) |
| Source repository | MISSING | no git history in any supplied zip; no GitHub access |
| Previous candidate deliveries | PRESENT | 01 (Chat assets, about 1.5 GB, listed, not pulled), 02 (Duet engine), 03 (Gemini studio) |
| QA documentation | PRESENT (partial) | 05 QA Reports (7 reports); QA-REPORT-job3-batch1 (referenced in the pool README) not in 05, though a report.md exists inside the hair pack |
| Known defects | NO SINGLE LIST | scattered: README open calls (sunglasses iris ghosting, OPP fist height, ZPB redo), CHANGELOG (deep-set eyes held back), GROK-DEPLOY (man seam) |
| Existing asset generator | PRESENT (handoff) / NOT SUPPLIED (live api/, generate.php) | handoff generator/ = OpenAI image-edit app (api/generate.js, needs a paid key; model env default gpt-image-2.5-sunburst); live api/config.php deliberately excluded |
| Live app | MIRRORED | live-mirror/ (393 files, MIRROR_INVENTORY.json with URL, bytes, sha256) |

## 2. Governing rules (with source)
- Phase 1 = **stickers only**; no animation or GIF. [STICKER-PHASE1 §header; MODULAR-ENGINE-v2 header; README]
- No AI at runtime; engine composites APPROVED pool assets only; missing part = disabled option. [ENGINE-SPEC §8; MODULAR-ENGINE-v2 B2]
- No AI inference, training or data-mining on assets. [README; CANDIDATE manifest_definition v2]
- Masters byte-identical; never re-render, re-shade or re-tone a base; tones only via approved adjustment. [README]
- Canvas: **1254×1254 native**. [AGENT-WORK-SPLIT; DEPLOY encoder]. MODULAR-ENGINE-v2 B1 still says 1600 with ±8 px registration. CONFLICT: resolved to 1254 by AGENT-WORK-SPLIT ("1600→1254 canvas fight"). Registration tolerance at 1254 [NEEDS SPEC] (INFERRED: about ±6 px).
- Preview 512², export master native + 1024² sticker; 512² = emoji fit. [MODULAR-ENGINE-v2 B7; STICKER-PHASE1 §3.5]
- Layer stack: z0 bg, z5 hair-back, z10 model or pose, z20 nose, z21 lips, z22 eyes, z23 brows, z24 facial hair, z30 hair-front, z31 glasses, z32 jewelry, z33 headwear (**suppresses hair-front where they overlap; rule recorded per headwear asset**), z35 sign hand, z40 letters, z45 Words, die-cut last. [MODULAR-ENGINE-v2 B4]
- Sign hands = individual stickers, never composited onto characters (Dec 10 ruling). [README]. This overrides B4 z35 for Phase 1.
- Skin tones 1–6 = one recolour over the union skin mask after compositing, with **brows, lashes and lips excluded**; 12 hair colours, one pass. [MODULAR-ENGINE-v2 B5; AGENT-WORK-SPLIT]
- Test every hero at tones 1 and 6 (AAA safeguard). [STICKER-PHASE1 §3.1]
- Part variants = edits of the universal template model, region-extracted by diff (feather about 6 px at 1600). Diff-purity check; 20-combo swap-matrix; contact sheet per library. [MODULAR-ENGINE-v2 B3, B8]
- Locked style wording in every generation. [MASTER-PROMPT-v2]
- Emoji renders on white or transparent only; non-white bg = automatic fail. [README]
- Three styles, sequential: 3D, then Illustrated, then Emoji. [README]
- Delivery naming <task-id>-<slug>-<YYYY-MM-DD>.<ext> into 06; 04 is read-only; nothing APPROVED without Muse QA + Deezil. [PROMPT D9-GROK-001; AGENT-WORK-SPLIT]

## 3. Live architecture (v2.2.0, reverse-documented)
- Files: index.html → studio.js (UI and state), studio-worker.js (OffscreenCanvas worker) → studio-render.js (layer loader) → d9core.js (render). Page fallback when no worker. dee.js = guided helper. version.json drives a self-reload. dev.html = old test bench.
- Engine: d9core.js "core-2.1, 512 preview port (CANDIDATE)", "same layer order and recolor maths as d9engine compose() + finish()". Changes since v2.0: v2.1 added headwear to OVERLAY; v2.2 added facial_hair to REGION + beard hair colour (diffed vs server .bak files).
- Layer encoding: L/<name>-c.png = premultiplied RGB; L/<name>-m.png = R alpha, G material 1, B material 2 (model: G skin, B fabric; outfit: G skin, B fabric; hair front: G hair, B skin; hair back: G hair; facial hair: B hair; overlays: alpha only). 512×512 RGB. Downscaled from 1254 (BOX/LANCZOS per pack README / DEPLOY).
- Render order: hairback B → model → outfit → noses, lips, eyes, brows, facial_hair → hair L → glasses, earrings, necklaces, headwear. Then un-premultiply, tone recolour (luminance-ratio to target over skin weight + an edge-reclaim band inside head_bbox, 3 px at 1254 scale, chroma gate 0.045, ratio ≥0.62, protected core, brows darkened by f), hair recolour (luminance ratio vs hair pivot), outfit tint (median-luminance shading). Sign hand = separate sticker (z35), pre-toned per tone file.
- No headwear suppression in d9core.js (INFERRED from code; confirmed by renders). The APPROVED man L pack defines a "suppress" map (beanie → afro mask); live dropped it.
- Templates: woman model "model", head_bbox [166.6,102.5,345.4,305.8]; man "man-model", head_bbox [167.8,100.0,342.6,311.9]. Pivots: skin #bd805b, hair #4e4948 (woman hair parts pivot #2d2927).
- Tones: 1 #f4d9c3, 2 #e3b894, 3 #c98f68, 4 #a56d47, 5 #7b4d31, 6 #4d2e1f, plus 0 = native pivot → UI order [1,2,3,0,4,5,6] = "Shade 1–7" = the brief's **seven skin-tone variations** (INFERRED mapping).
- Hair colours (12): black, soft black, espresso, dark brown, chestnut, auburn, copper, honey, blonde, platinum, salt and pepper, gray. Top colours: 9 plus a picker.
- Naming: woman <cat>-<id>, man man-<cat>-<id>, back hair [man-]hairback-<id>, expressions man-expr-<e>-<part>, hands hand-<sign>-t<0..6> (shared). IDs snake_case or pilot-*.
- Sizes: canvas 512 (preview); thumbnails 144 from crop boxes; Save = 512×512 PNG (backdrop and white edge optional). No 1254 or 1024 output live.
- Offline/CDN: none. Same-origin only. No service worker (offline beyond cache [NEEDS SPEC]).
- Versioning: VERSION constant + ?v= query strings + version.json; server keeps .bak-pre-vNN rollback copies; CHANGELOG.md on server.

## 4. Conflicts: spec vs live vs candidates
1. Headwear suppression: required (MODULAR-ENGINE-v2 B4); present in APPROVED man L pack data; **absent in live engine and manifest**. CANDIDATE feather v2 hat-mask patches in 02.
2. Exports: spec = native + 1024; live = 512.
3. Canvas: B1 says 1600; AGENT-WORK-SPLIT locks 1254 → 1254.
4. Man back hair: APPROVED pack has 12; live ships 1 ("as delivered"), contradicting the pack.
5. Woman library: Approved Pool and 2.2.1 package exceed live (deploy blocked, Dec 8).
6. Engine label: live engine is CANDIDATE (core-2.1.0-candidate), yet it is in production.
7. Brief vs spec: brief says "1024 PNG exports"; spec says 1024 sticker + native master (consistent), live doesn't meet either.
8. Brief "hand gestures" for characters vs Dec 10 ruling: sign hands are standalone stickers only.

## 5. Audit status (see qa/report.md, qa/classification.json)
189 layers (D9-GROK-003 wording; nothing here is an approval, which needs Muse QA + Deezil): matches-approved-pack 106 (byte-identical to the APPROVED Dec 8 L pack), matches-approved-pack-content 69 (man layers, re-encoded; provenance to re-verify), unknown 11 (man lip-rim review ×10, stubble), defective 2 (both sunglasses: iris ghosting), incomplete 1 (empty hairback-loc_updo). System defects: headwear × hair, tone-edge seams, missing man back hair, 512-only export. Corrected layer counts (qa/D9-GROK-003-layer-counts.json): woman 46 = 41 parts + model + 4 hair-backs; man 80 = 63 parts + model + 1 hair-back + 15 expression parts; plus 63 shared hand layers = 189 layers / 378 PNGs (D9-GROK-001's 52/74 split was wrong).

## 6. Decisions log
- 2026-12-10: local repo created; production-baseline = live mirror + specs; grok-dev = tools and QA.
- 2026-12-10: D9-GROK-001 delivered to Drive 06 (authorized by Deezil via the parent, t8u).
- Engine changes stay sandbox-only CANDIDATE patches until Deezil approves.
- 2026-12-10 (Deezil, widget answer via the parent): one hair-suppression mask per hat (all hats); durag and headwrap hide hair on top but long locs/braids hang below (short hair stays hidden); thumbs-up hand is out of scope: hands stay org signs only (archived to trackb/archived/rejected/hand-thumbs_up/, review.json verdict out_of_scope); do the Phase 1 hero stickers next.
- 2026-12-10: D9-GROK-003 = Track A1 per Muse GROK-PROMPT-D9-GROK-003.md (QA harness tools/qa_harness.sh, audit, counts, generation log) + the four owner decisions above. Engine Patch 3 (wrap rule) and per-hat masks are sandbox CANDIDATE only.
- 2026-12-10: hero stickers use Classic (Tinos Bold) Greek letters; the Collegiate Greek font is not supplied (labelled, not substituted silently). Woman hair FRONT deltas carry template-blazer residue; a sandbox-derived cleaned copy is used for 1254 heroes only (approved files untouched); approval needed.
- 2026-12-10 4:15 PM CST (Deezil): Greek letters stay Classic serif (Tinos Bold); decided.
- 2026-12-10: STOP POINT until next week. Handoff: deliveries/HANDOFF-2026-12-10-stop-point.md (done/mid-task/next steps). Nothing merged or deployed. D9-GROK-004 items (letters up, woman beret/fedora masks, woman expressions) not started.
