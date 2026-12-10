# D9-GROK-003: Track A1 QA harness + owner decisions (per-hat masks, wrap rule, thumbs-up) + Phase 1 hero stickers

- Agent: Grok Bot ("Pebble"), executor for Deezil Greezil / Digital Age Productions
- Date: 2026-12-10. Start 3:23 PM CST, end 4:10 PM CST (when this doc was uploaded)
- Branch: grok-dev (local repo /workspace/d9). Commits d9d6943 (per-hat masks, wrap rule, thumbs-up) and 5a6c232 (heroes, Track A1, docs). Nothing was pushed or deployed.
- Status: everything below is a **CANDIDATE**. Nothing is APPROVED until Muse QA and Deezil sign it off.

## 0. Coordination check (00 Specs and Briefs)
- I listed folder 00 before starting work. The newest GROK- prompt is **GROK-PROMPT-D9-GROK-003.md** (Muse), modified 3:18 PM CST. GROK-PROMPT-D9-GROK-002.md (2:48 PM CST) was also read; it sets the Track A1 scope.
- Correction: D9-GROK-002 said there was "no new GROK- prompt". That was wrong, because GROK-PROMPT-D9-GROK-002.md was already there. Muse's corrections are applied here: the layer counts are fixed, and the unverified "native pivot shown as Shade 4" claim is **dropped**. The tone-to-Shade mapping stays marked INFERRED.

## 1. Work completed
### Track A1 (Muse GROK-PROMPT-D9-GROK-003): which file covers each item
| Item | Satisfied by |
|---|---|
| QA harness (dims, alpha, premultiply, manifest cross-check, duplicates, naming, alignment, seam score, tone sweeps through the real engine), reproducible on production-baseline | tools/qa_harness.sh (runs make_jobs, seam jobs, headless-Chrome renders with the live engine, audit_existing, seam score, classify, contact sheets, a1_extras). Runs in about 48 s. A second run gave byte-identical outputs except the render-log timestamps. |
| Existing-asset audit (JSON + MD), nothing marked APPROVED | qa/D9-GROK-003-asset-audit.json, qa/report.md. Class names: "matches-approved-pack (byte-identical; not an approval)" 106, "matches-approved-pack-content (re-encoded; provenance to re-verify; not an approval)" 69, unknown 11, defective 2 (both sunglasses: iris ghosting), incomplete 1 (empty hairback-loc_updo) |
| Contact sheet: headwear x hair | qa/contact_sheets/hats_x_hair_man.png (live), trackb/contact/engine_hats_perhat_before_after.png (sandbox) |
| Contact sheet: tone 1 and tone 6 sweeps | qa/contact_sheets/tones_man.png, qa/contact_sheets/tones_woman.png |
| Contact sheet: woman sunglasses | qa/contact_sheets/woman_sunglasses_tones.png (zoomed eye crops confirm the ghosting) |
| Contact sheet: sign hands as individual stickers | qa/contact_sheets/hands.png |
| Corrected counts with the counting method | qa/D9-GROK-003-layer-counts.json: **woman 46** = 41 parts + model + 4 hair-backs; **man 80** = 63 parts + model + 1 hair-back + 15 expression parts; plus 63 shared hand layers = 189 layers / 378 PNGs (c + m). 0 missing files, 0 unreferenced files. D9-GROK-001's 52/74 split was wrong. |
| Image-generation log (calls and cost) | qa/D9-GROK-003-generation-log.json: 21 calls in total (1 in D9-GROK-001, 14 in 002, 6 in 003), all on built-in generation at **$0** |

### Owner decision 1: one hair-suppression mask per hat
- tools/pipeline/perhat.py builds a mask for each hat from that hat's own lower contour. It uses an inset (12 px, or 6 px for wraps), a 24 px edge band and a 3 px feather. Beside the hat, the limit slopes down outward instead of making a flat cut.
- Before this change, all 6 man hats used the same byte-identical shared mask, and so did all 5 woman reissue hats.
- I re-rendered every hat x hair pair through the sandbox candidate engine in headless Chrome (190 jobs, trackb/jobs/perhat.json).
- "Above" means hair pixels above the hat's own brim line.

| Set | Hair px above brim, before → after | Pairs leaking (>40 px), before → after | Hair visible px, before → after |
|---|---|---|---|
| Man, the same 30 pairs as 002 (6 approved hats x 5 approved hairs) | 1,457 → **24** | 2 → **0** | 90,783 → 80,759 |
| Man, all 36 pairs (adds Track B gk_shoulder_twists) | 1,904 → 31 | 3 → 0 | 131,057 → 117,758 |
| Woman reissue batch-2 hats (5 hats x 6 hairs; CANDIDATE hats) | 3,973 → 1,632 | 18 → 8 | 266,077 → 242,808 |

Per hat, the figures are: hair px above the brim before → after, then the count of pairs with any pixel above the brim, before → after.
- Man beanie: 0 → 0
- Man beret: 5 → 0
- Man bucket: 1,834 → 0
- Man cap: 30 → 0
- Man fedora: 35 → 31. These are all small, under 40 px per pair.
- Man flatcap: 0 → 0
- Woman rw_beanie: 529 → 103
- Woman rw_bucket: 1,646 → 0
- Woman rw_cap: 273 → 35
- Woman rw_fedora: 327 → 245
- Woman rw_beret: 1,198 → 1,249

The woman beret and fedora remainders are temple hair showing under the brim. That looks natural, and the metric counts it anyway, so it is conservative. It is listed as an artistic call below.

The woman reissue hats did have the shared-mask problem, so they got their own masks too. They are CANDIDATE hats from the 00 Specs zip (D9-REISSUE-3d-woman-headwear-batch2) and were wired in for testing only. The shawl/bow has no suppression.

Sheets: trackb/contact/engine_hats_perhat_before_after.png (man + woman), _man.png, _woman.png. Metrics: trackb/perhat/perhat_qa.json.

### Owner decision 2: durag (man) and headwrap (woman)
- Engine Patch 3 (sandbox only): a headwear part with hair_rule 'wrap' hides hair on top, and hair tagged length 'long' hangs below.
- Long tags: man long_locs and gk_shoulder_twists; woman side_braid and gk_knotless_braids.
- Visible hair below the wrap, before → after:
  - Durag + long_locs: 0 → 11,485 px
  - Durag + gk_shoulder_twists: 0 → 5,825 px
  - Headwrap + gk_knotless_braids: 0 → 15,718 px (18 px at the wrap edge)
  - Headwrap + side_braid: 0 → 3,763 px
  - Every short hair stays fully hidden: 0 px. That covers afro, fade_waves, cornrows, braid_back, high_top, loc_bun, short_twists, loc_updo, side_part_bob, wash_and_go and gk_high_puff.
- Sheet: trackb/contact/engine_wrap_rule_before_after.png

### Owner decision 3: thumbs-up out of scope
- I moved the thumbs-up hand to trackb/archived/rejected/hand-thumbs_up/. That covers the candidate, the L candidates, the sandbox L and the showcase.
- review.json: verdict out_of_scope (previously accept), with a decision block: 2026-12-10, Deezil, "No, keep hands to the org signs only".
- asset_table.md is updated. manifest.py only wires hands with verdict accept, so it is gone from the sandbox manifests. Recorded in the PROJECT_RECORD decisions log.

### Owner decision 4: Phase 1 hero stickers (STICKER-PHASE1-MANIFEST)
- **Six heroes:**

  | Org | Letters | Character | Hair | Outfit |
  |---|---|---|---|---|
  | APA | ΑΦΑ | man | short_twists | black varsity |
  | KAP | ΚΑΨ | man | fade_waves | crimson varsity |
  | OPP | ΩΨΦ | man | high_top | purple varsity |
  | IPT | ΙΦΘ | man | curly_top | brown varsity |
  | ZPB | ΖΦΒ | woman | wash_and_go | blue blazer |
  | SGR | ΣΓΡ | woman | side_part_bob | blue/gold cardigan |

- No approved org garments existed, so I generated 6 (6 calls on built-in generation, $0, 0 rejects). All 6 passed pipeline auto-QA, with registration residual under 0.82 px. Candidates are in trackb/candidates/<id>/.
- **Renders:** 90 stickers rendered through the sandbox candidate engine at 1254:
  - 6 heroes, base pose, 7 tones (UI order 1, 2, 3, 0, 4, 5, 6)
  - 4 men x 4 extra poses (wink, blink, laugh, kiss; approved 1254 man expression parts) x tones 0/1/6
- **Finish (spec §3.5):**
  - Words layer: the org Greek letters in Classic (Tinos Bold)
  - 14 px white die-cut outline at 1254; nothing outside the outline is kept
  - Exports: master 1254, sticker 1024 transparent, preview 512
  - Base t0 also has plain and org-colour-background variants
- **Automated QA** (trackb/heroes/hero_qa.json): **90/90 pass**. Checks cover dimensions, an alpha border, the outline, and the letters codepoints checked against the font cmap. No glyphs are missing.
- **Track A fix used for heroes only:** the approved woman hair FRONT deltas (side_braid, side_part_bob, wash_and_go) contain template-blazer residue, which shows as dark edge lines and specks over new garments.
  - This is very likely the same source as the "live outfit edge lines" in 002.
  - tools/pipeline/hero_layers.py drops it in a derived 1254 copy. It removes low-hair-material pixels in the garment region below the chin and keeps shading enclosed by the hair.
  - The approved files are untouched. Pixels dropped: 20,340 (side_braid), 22,562 (side_part_bob), 7,772 (wash_and_go).
- Sheets:
  - trackb/contact/heroes_phase1_showcase.png
  - trackb/contact/heroes_phase1_base_7tones.png
  - trackb/contact/heroes_phase1_poses_men.png

**Missing or not done.** Nothing was invented or substituted silently:
1. **Collegiate Greek font**: not supplied. I used Classic (Tinos Bold) and labelled it. Bebas and Graduate have no Greek glyphs.
2. **Org colour swatches**: the Gemini studio artifact (d9-studio-dec8) is not available. I took the colours from its ORGS table as quoted in the specs, and they need confirming.
3. **wave1 / kiss3 hand poses**: they need pose frames that don't exist.
4. **Sign pose**: not done. The Dec 10 ruling makes sign hands standalone stickers only.
5. **Woman expressions**: there are no approved 1254 woman expression parts, so the woman heroes are base pose only.
6. **Approved DST / PBS / AKA / locs sets (pool/sets)**: not available locally, so those orgs are not in this batch.
7. **Illustrated and Emoji styles**: out of scope. The spec says 3D first.

## 2. Files created or modified
- **Engine (sandbox only):** sandbox/d9core.candidate.js, sandbox/studio/d9core.candidate.js (Patch 3), sandbox/studio-render.candidate.js and its copy (sk() / supMask), sandbox/README.md
- **Pipeline:**
  - tools/pipeline/{perhat.py, perhat_jobs.py, perhat_qa.py, manifest.py, process.py (D9_SPEC), hero_layers.py, hero_jobs.py, sticker.py, hero_contact.py}
  - tools/pipeline/spec/phase1_heroes.json, tools/pipeline/README.md
  - tools/hero_harness.html
- **QA:** tools/qa_harness.sh, tools/a1_extras.py, qa/D9-GROK-003-*.json, qa/jobs_sunglasses.json, qa/contact_sheets/woman_sunglasses_tones.png
- **Track B:**
  - trackb/perhat/
  - trackb/candidates/{man-outfit-apa_varsity, man-outfit-kap_varsity, man-outfit-opp_varsity, man-outfit-ipt_varsity, woman-outfit-zpb_blazer, woman-outfit-sgr_cardigan}
  - trackb/raw/*-a1.jpg (6)
  - trackb/heroes/ (512 previews in git; the 1254 and 1024 files are git-ignored but included in the ZIP)
  - trackb/contact/ (new sheets), trackb/archived/rejected/hand-thumbs_up/, review.json, asset_table.md
- **Records:** PROJECT_RECORD.md (corrected audit wording, corrected counts, decisions log)
- **Git-ignored** (derived from supplied or approved artwork, or too large): sandbox/studio/L1254/, trackb/renders/heroes/, the hero 1254/1024 PNGs, supplied/extracted/

## 3. Repo / artifact links
- Local repo /workspace/d9, branch grok-dev, HEAD 5a6c232 plus a final doc-only commit. Not pushed. The GitHub repo is public, and supplied/ material stays out of git.
- Drive 06: this doc (as a Google Doc) plus D9-GROK-003-heroes-perhat-candidates-2026-12-10.zip
- Handoff tarballs: /workspace/d9-handoff/D9-GROK-003-*.tar.gz (each part under 25 MB)

## 4. Test results
- Track A1 harness: reproducible (second run byte-identical apart from timestamps). 189 layers, 0 missing, 0 unreferenced.
- Per-hat masks: man pairs leaking 2 → 0 (30 pairs). Woman reissue pairs leaking 18 → 8.
- Wrap rule: 4 of 4 long pairs show hair below; 11 of 11 short pairs stay hidden.
- Heroes: 90/90 auto-QA pass. 6/6 garment generations pass. Letters verified against the font cmap.

## 5. Screenshots
Every image is in the repo and in the ZIP:
- trackb/contact/engine_hats_perhat_before_after.png
- trackb/contact/engine_wrap_rule_before_after.png
- trackb/contact/heroes_phase1_showcase.png
- trackb/contact/heroes_phase1_base_7tones.png
- trackb/contact/heroes_phase1_poses_men.png
- qa/contact_sheets/woman_sunglasses_tones.png, hats_x_hair_man.png, tones_man.png, tones_woman.png, hands.png

## 6. Known limitations
- The woman beret and fedora still show temple hair under the brim (8 pairs over 40 px).
- The man fedora has a 31 px total above the brim, spread across its pairs.
- In the APA hero, two jacket buttons peek out behind the letters, because the words zone overlaps the buttons.
- side_braid is not used by any hero. In its cleaned test render, the braid has a straight inner edge where the approved delta was cut along the template lapel.
- The garment model fabric channel at 1254 differs from live 512 (mean 36–58 levels). It only matters for outfit tint, which the heroes don't use.
- Hero colours come from the quoted ORGS table, not the original artifact.
- Woman heroes have no expressions.

## 7. Decisions requiring approval (Muse QA, then Deezil)
1. Promote engine Patch 3 (wrap rule) and the per-hat masks from sandbox to production. The approved engine is unchanged until then.
2. Accept the woman beret/fedora temple hair as natural, or tighten those masks.
3. Long-hair list for the wrap rule: is wash_and_go long? What about side_part_bob?
4. Woman hair-front residue fix: approve the cleaned derivative for production (it would also fix the live outfit edge lines), or reissue the hair deltas.
5. Hero picks: hair per hero, outfits, colour swatches, letter fill colours, APA black jacket vs gold, and smile as the men's base expression.
6. Font: source a licensed Collegiate Greek font, or approve Classic (Tinos).
7. Words-zone placement (APA button overlap).
8. Still open from 002: man back-hair count, sunglasses ghosting reissue, 1254 vs 1600 canvas.

## 8. Metrics
- Image generations this delivery: 6 (6 pass, 0 reject). Running total: 21 calls.
- Cost: $0 (built-in generation only; no paid API).
- Human interventions: 0 during the run. The owner's four decisions came in before the run.
- Engine renders: 190 (per-hat/wrap) + 90 (heroes) + 14 (woman hero re-render after the residue fix), plus the test sets and the Track A1 harness renders.
