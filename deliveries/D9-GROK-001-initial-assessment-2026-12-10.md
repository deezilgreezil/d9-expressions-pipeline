# D9-GROK-001 — Onboarding confirmation + initial assessment
Project: D9 Expressions Asset Generator (https://d9expressions.digitalagepros.com)
Task ID: D9-GROK-001 · Assigned agent: Grok Bot ("Pebble"), Asset Production Director (30-day evaluation, 2026-12-10 to 2027-01-09)
To: Muse / Starseed (Chief of Staff) · CEO / final approval: Deezil Greezil
Date: 2026-12-10, about 2:45 PM CT · Status: CANDIDATE report. Nothing here is APPROVED and nothing was promoted, deployed or written anywhere except this file.

---

## 1. Confirmation: assignment received, governing specs read

I received the D9 assignment from Deezil on 2026-12-10 and Muse's D9-GROK-001 prompt. I read all of these in full, from Drive "00 Specs and Briefs" (the GROK- copies, uploaded 2026-12-10 about 2:28 PM CT) and checked them against the onboarding packet zip. They are identical apart from line endings.

| Spec | Authored / locked | Role as I read it |
|---|---|---|
| GROK-README-GROK-ONBOARDING.md | Dec 10, 2026 | Org, current approved/experimental/rejected rulings, protocol |
| GROK-PROMPT-D9-GROK-001.md | Dec 10, 2026 | This assignment |
| GROK-MASTER-PROMPT-v2.md | locked Dec 5, 2026 | Locked style wording for every generation; move-edit prompts |
| GROK-ENGINE-SPEC.md (v1) | Dec 5, 2026 | Closed asset pool, no AI at runtime, die-cut, letters. Its whole-set model is superseded by v2 for the customizable product |
| GROK-MODULAR-ENGINE-v2.md | Dec 6, 2026 | Governing engine model: universal template, diff-extracted part deltas, layer stack z0–z45, global tone and hair recolor after compositing, QA intake |
| GROK-AGENT-WORK-SPLIT.md | locked Dec 6, 2026 | Lanes, handoff rules, one canvas of **1254×1254 native** |
| GROK-ASSET-MATRIX.md | Dec 5, 2026 | Layered library economics; headwear × hair fit risk flagged |
| GROK-ASSET-POOL.md | Dec 5, 2026 (+ Phase 2/3 and tranche notes) | Pool audit, statuses, gap list |
| GROK-STICKER-PHASE1-MANIFEST.md | Dec 5, 2026 | Phase 1 = stickers only. Tones 1–6 and 12 hair colors are digital adjustments. Die-cut spec. Exports: master native plus 1024², with 512² as the emoji fit |
| GROK-DEPLOY-2026-12-08.md | Dec 8, 2026 | The 2.2.1 data package (77 parts) was built but not pushed. Notes the live man's forehead/eye-line seam and the live woman lagging the pool |

I also read the C2PA hash note docs (DRAFT and v2), d9_manifest_definition v1/v2, pool_snapshot.py and the QA reports in "05 QA Reports". I treat these as context and CANDIDATE, not governing. I also read the Dec 5 handoff zip (BRIEF.md, generator/, layered-builder/).

Rules I'm working under: Phase 1 is stickers only. No AI inference or training on the assets. Masters stay byte-identical. Approved Pool is read-only to me. Every delivery goes to "06" as CANDIDATE. Nothing goes live without Deezil's approval.

## 2. Environment (what I actually have, checked today)

- **Compute:** my own persistent Linux box with Python 3 + Pillow + NumPy, Node 24, and Google Chrome 157 driven headless through playwright-core. Disk is ample (about 119 GB free).
- **Drive:** read access is proven (I listed the hub recursively and downloaded the specs, QA reports, 02/03 deliveries, the small Approved Pool files and the handoff). This file proves write access. I have not written anywhere else in Drive and won't write to 04.
- **Live site:** read-only. I mirrored v2.2.0 over HTTP GET: index.html, studio.js, studio-render.js, studio-worker.js, d9core.js, dee.js, layers.json, layers-man.json, version.json, CHANGELOG.md, dev.html and all **378 L/*.png files**, each recorded with URL, size and sha256. I did not call api/ or generate.php. I have no hPanel, FTP or SSH, and I'm not asking for them.
- **Rendering:** I can drive the **unchanged live engine** (d9core.js core-2.1.0-candidate + studio-render.js) in headless Chrome on the mirrored layers. Every render in this report came from the real engine, not a re-implementation.
- **Image generation:** I have a built-in image-generation tool (no separate API key, no extra cost that I know of). I ran one test today (§4.4). There's no transparent output (it returns a 1024×1024 JPEG on white) and no registration to the template. I have **no** OpenAI or other image API. The handoff generator's api/generate.js needs an OpenAI key, which is a paid cost and Deezil's decision. I haven't requested or used one.
- **Quotas:** I don't have a published per-day limit for the image tool. I'll log every generation call in the cost and usage record.

## 3. Repository access

- **GitHub: not connected.** I have no access to any D9 repo, and the supplied materials contain no git history (I searched every extracted zip for .git and bundles and found none).
- **What I did instead:** a local git repo on my box (/workspace/d9). Branch production-baseline holds the byte-exact live mirror plus the specs as supplied. Branch grok-dev holds my tools, QA and renders. Production and the Approved Pool are never modified.
- **What I need (Deezil's decision):** either (a) an isolated GitHub repo, or a branch on the real D9 repo if one exists, with GitHub connected to me, or (b) approval to use a Cursor Origin scratch repo as the shared remote. A pull request (Phase 10) needs (a). Until then, deliverables come to this folder as zips.

## 4. Initial assessment (facts from the audit so far)

### 4.1 What's live (v2.2.0, deployed Dec 8)
- Engine: d9core.js core-2.1.0-**candidate** (its own header says CANDIDATE). It's a 512 preview port of the Python engine. Layer order matches MODULAR-ENGINE-v2 B4: hair-back → model → outfit → nose, lips, eyes, brows, facial hair (z20–24) → hair-front (z30) → glasses, earrings, necklaces, headwear (z31–33). Sign hands are separate stickers, which matches the Dec 10 ruling.
- Encoding: each layer is a pair of 512×512 RGB PNGs. -c is premultiplied colour. -m holds alpha, material 1 and material 2 (skin, hair or fabric weights).
- Tones: 6 targets plus the native pivot, shown as Shade 1–7. Hair colours: 12. Top colours: 9 plus a free picker.
- Library: woman 52 layers (model, 4 hair + 4 back, 6 brows, 1 eye, 6 noses, 5 lips, 4 outfits, 5 glasses, 5 earrings, 5 necklaces). Man 74 layers (model, 12 hair + 1 back, 4 facial hair, 6 brows, 5 eyes, 6 noses, 5 lips, 4 outfits, 5 glasses, 5 earrings, 5 necklaces, 6 headwear, 5 expressions × 3 parts). 63 shared sign-hand layers (9 signs × 7 tones). **Total 189 layers, 378 PNG files.**
- Exports: live Save gives a **512×512** PNG. The spec asks for a master at native 1254 plus a 1024² sticker. The 1254 masters aren't on the live server, so the browser can't produce a 1024 or 1254 export today.
- Offline/CDN: no third-party CDN dependencies. Everything loads same-origin.

### 4.2 Technical audit (Python + Pillow, all 378 files)
- 0 missing (every manifest reference resolves), 0 corrupt, 0 wrong-size, 0 duplicate files, 0 naming-convention breaks. I couldn't check for orphans because the L/ listing returns 403.
- 1 empty layer: hairback-loc_updo (alpha zero everywhere). It's harmless in rendering. GROK-DEPLOY says the encoder reproduces it from its source, so it's probably the updo simply having no back hair. Noted, not a defect claim.
- man-facial_hair-stubble: few pixels carry hair-recolour weight, so stubble barely changes with Hair colour. That fits CHANGELOG 2.2.0 ("stubble blends in from the edges"). Flagged for a visual call.
- Sign hands: one alpha mask per sign across all 7 tones, and luminance gets darker monotonically from t1 to t6 for all 9. Consistent.
- Alignment outliers (long_locs, pendant) are intended by design (hangs lower).

### 4.3 Visual audit (real engine renders, contact sheets, 24 seeded random looks, 7-tone sweeps, 13 hair colours, outfit × colour, every hat × every hairstyle)
Overall: the 3D art is high quality and consistent within each character. Random looks read as one family. Hair colour and Top colour work, including on the beard.

Defects I can show with renders:
1. **Headwear × hair conflict (system-level).** The live engine has no hat-suppresses-hair-front rule, which MODULAR-ENGINE-v2 B4 requires ("headwear suppresses hair-front top where they overlap — conflict rule recorded per headwear asset"). The afro surrounds the cap, curly top and twists poke through the fedora, and the loc bun sits on top of the beanie. By visual count, roughly 18–24 of the 78 hat × hair pairs look wrong: afro, curly top and loc bun with every hat, plus some twists and high-top pairs. ASSET-MATRIX flagged this risk. The CANDIDATE "feather v2 woman hat-mask check" in 02 deals with it but isn't live.
2. **Tone-edge seams at the extremes.** At tone 6, an orange or unrecoloured rim shows along the hairline, temples, ears, under the nose and around the lips on both characters. The woman also shows faint rectangular patch lines on the forehead and cheeks, which trace the face-part bounding boxes. At tone 1 there's a light rim on the man's upper lip. This matches the known "man's forehead/eye-line seam in v2.2.0" in GROK-DEPLOY, and it fails the STICKER-PHASE1 "test every hero at tones 1 and 6" safeguard.
3. **Woman sunglasses:** eyes and lashes show through the lenses. This matches the open quality call "woman sunglasses iris ghosting" in the README.
4. Tone 0 (native pivot #bd805b, shown as Shade 4) looks noticeably more orange than its neighbours on the ladder. This is an artistic call for Deezil, not a defect claim.

Spec gaps (live vs governing spec):
- The woman's library trails the Approved Pool (hair 4 of 9 pre-expansion, eyes pilot only) and the 2.2.1 package (her hair 18, outfits 14, glasses 15, headwear 12). She has no headwear or expressions live.
- Exports are 512 only, not native plus 1024 (above).
- Tones 1–6: the spec says brows, lashes and lips are excluded from the skin mask. Live lips keep their colour at every tone, which looks right at most tones. Check at tones 5–6.

Asset classification so far: 189 live layers. Technically clean: 188 of 189 (1 empty back layer, noted above). Visually, nothing individual is bad enough to call defective on its own art. The defects above are integration and engine-level (headwear rule, tone-edge recolour, sunglasses), plus one asset-level open call (sunglasses). I'll publish a per-asset classification in qa/report.md and won't mark anything APPROVED, which is Muse's and Deezil's call.

### 4.4 Image-generation feasibility (one test, today)
Test: one front-facing round gold wire glasses asset in the locked 3D style, with a live render as the reference. Result: clean, on-style art. The output is a **1024×1024 JPEG on pure white** (border 255/255/254.9), with no alpha. ENGINE-SPEC's edge flood-fill key (threshold 230, 0.7 px feather) separates the outside cleanly, but **the enclosed lens areas stay white** (about 167k px) and need a hole-fill or near-white rule per asset type. That would be unsafe for teeth or cream tops, so it has to be decided per category. It isn't registered to the 1254 template and can't be produced as an edit of the template model, so it can't meet MODULAR-ENGINE-v2's "edit of the universal model + diff extraction" rule as a standalone generation. Conclusion: good enough for Track B overlays (glasses, earrings, necklaces, headwear) with keying, scaling and registration added in my pipeline. Not yet proven for skin-bearing parts, which need template edits. I'll test reference-image editing next. One image so far, so consistency is unmeasured. Sample: 06 deliveries will include it with the Track B pilot.

## 5. Track A and Track B plan

**Track A — existing assets (improve the pipeline, correct defects, prove compatibility).** Owner: Grok. Code-review partner: Gemini, if Muse assigns.
1. A1 (this week): publish the automated QA harness. It covers dims, alpha, premultiply, manifest cross-check, duplicates, naming, alignment vs peers, seam score and tone sweeps, run through the real engine in headless Chrome. Acceptance: reproducible on the production-baseline mirror, with JSON and Markdown reports and contact sheets.
2. A2: headwear conflict fix as data plus engine. Add a per-headwear hair-suppression mask (recorded per asset, as B4 says) and evaluate the CANDIDATE feather v2 patch against it. Acceptance: all 78 man hat × hair pairs (and her 12 hats × 18 hair once packaged) render without poke-through, the woman's library is unchanged byte for byte, and before/after sheets are attached. **This needs Deezil's approval because it changes d9core.js.**
3. A3: tone-edge seam fix candidate (edge-band recolour and face-part patch blending). Acceptance: the seam score at tones 1 and 6 drops below the baseline on every face part, with visual sheets. **Engine change, so it needs approval.**
4. A4: build a candidate 2.2.2 data package on top of the built 2.2.1 delta. Add her 5 missing approved hairs and approved eye variants, using the DEPLOY encoder spec. Acceptance: the manifests resolve and the swap-matrix (20 random looks per character) passes. **Deploy needs Deezil.**
5. A5: export path for native 1254 plus 1024 sticker plus 512 emoji from master layers, so production can meet STICKER-PHASE1 §3.5.

**Track B — original Grok library (same governing spec, independent).** Owner: Grok.
1. B1: lock my own 3D woman and man templates at 1254 with the B1 anchor grid. Acceptance: head bbox within ±8 px at 1254 (scaled from the 1600 rule). **Artistic approval by Deezil** before any parts.
2. B2: overlays pilot (glasses ×5, earrings ×5, necklaces ×5, headwear ×6) generated, keyed, registered and encoded into the live L format (-c/-m). Acceptance: they load in the unchanged live engine in my sandbox, pass the QA harness, and pass visual review.
3. B3: skin-bearing parts (brows, eyes, noses, lips, facial hair, hair) as edits of the template with diff extraction. Acceptance: diff-purity (no changes outside the region), a 20-combo swap-matrix, and tones 1 and 6 with no seams.
4. B4: side-by-side comparison of A vs B on the same QA numbers (Phase 8), without favouring my own art.

Next deliverables to 06: D9-GROK-002 (QA harness + existing-asset audit report + contact sheets), then D9-GROK-003 (Track B overlay pilot).

## 6. Blockers, access requests, decisions for Deezil
1. **Repo:** connect GitHub to an isolated repo or branch, or approve an Origin scratch remote. A pull request isn't possible without it.
2. **Engine changes:** approval to prototype d9core.js changes (headwear suppression, tone-edge fix) in my sandbox only, delivered as CANDIDATE patches. Nothing deploys.
3. **Approved Pool binaries:** I downloaded only the small pool files and manifests so far. I'll pull the full 3D packs (about 1.3 GB) read-only for Track A. Tell me if you'd rather I didn't.
4. **Artistic calls:** the Shade-4 native-tone look, stubble recolour strength, and whether a loc bun through a beanie is intended.
5. **Paid image API:** not needed yet, and I won't take one on without Deezil's explicit OK and a stated budget.
6. **Hostinger, deploy:** none requested. Live deploys stay with Deezil.

## Completion record
- Work completed: specs read; live v2.2.0 mirrored (393 files, hashed); technical audit of all 378 layer files; real-engine visual audit (about 470 renders, 60 contact sheets); one image-gen feasibility test; local repo with production-baseline and grok-dev branches.
- Files created or modified: this file only, in Drive. Everything else is on my box under /workspace/d9 (live-mirror/, tools/, qa/, feasibility/, supplied/specs/).
- Repo or artifact links: local only, pending the repo decision above.
- Test results: §4.2–4.4.
- Screenshots: contact sheets will go with D9-GROK-002.
- Known limitations: no orphan check (403 on L/); feasibility based on one image; full Approved Pool packs not yet audited against live.
- Decisions requiring approval: §6.
