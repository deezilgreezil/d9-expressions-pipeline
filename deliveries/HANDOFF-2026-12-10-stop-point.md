# Handoff — 2026-12-10 stop point

Written by Pebble (Grok Bot) at about 4:20 PM CST on Dec 10, 2026. The owner asked for a clean stop until next week.
**Nothing was merged or deployed.** The live site, approved art, live-mirror/ and supplied/ are untouched. All engine changes are sandbox-only CANDIDATES.

## 1. Done and committed (local branch grok-dev in /workspace/d9; main was never touched)
- **0f1211d:** production-baseline, a read-only mirror of live D9 Studio v2.2.0 plus the specs.
- **4a5ea7a, 7e0ce06:** D9-GROK-001 audit tools, engine harness, QA renders, PROJECT_RECORD and classification.
- **11fe22c:** D9-GROK-002 Track B pilot (pipeline, 13 candidates, sandbox engine prototype). This is the commit that matches the remote grok-dev Track B push (remote HEAD 46a921fc). Track B reached the remote via tarball, so local SHAs differ from remote SHAs.
- **d9d6943:** D9-GROK-003 owner decisions.
  - One hair-suppression mask per hat. Man: 1,457 → 24 px above the brim over 30 pairs, leaking pairs 2 → 0. Woman reissue hats: 3,973 → 1,632 px, leaking pairs 18 → 8.
  - Durag/headwrap wrap rule: long locs and braids hang below; short hair stays hidden.
  - Thumbs-up hand archived as out of scope.
- **5a6c232:** D9-GROK-003 Phase 1 hero stickers.
  - 6 org garments generated ($0, 6/6 passed).
  - 90 stickers at 1254/1024/512 for APA, KAP, OPP, IPT, ZPB and SGR, 90/90 auto-QA pass.
  - Woman hair-front residue cleaned on the hero layers only.
  - Track A1 QA harness, audit, corrected counts (woman 46 / man 80) and generation log.
- **538031f:** D9-GROK-003 delivery doc. It is on Drive 06 as a Google Doc, with 2 ZIP parts.
- The handoff commit that adds this doc comes on top of these (see git log).

## 2. Mid-task when stopping
These are the owner's D9-GROK-004 decisions from 4:15 PM CST. **None of these were started.** No files were changed for them.
1. **Greek font:** the owner decided to keep Tinos Bold. It is recorded here and in PROJECT_RECORD; nothing else needed.
2. **Letters:** move the org letters up to clear the jacket buttons (APA especially; check all six). Then rerun sticker.py and QA.
3. **Woman masks:** tighten the beret and fedora per-hat masks (plus beanie/cap residue if cheap) so temple hair is hidden. Re-measure all woman hat × hair pairs and make a new before/after sheet.
4. **Woman expressions:** generate wink, blink, laugh and kiss (plus smile if needed) as eyes/lips/brows parts aligned to the woman template, $0. Render ZPB/SGR in those poses × 3 tones and make the sheets.

Also read on Drive 00: **GROK-UPDATE-D9-GROK-003-decisions-2026-12-10.md** (Muse, 3:47 PM CST). Deezil approved 8 Track B candidates:
- knotless braids, headwrap, high puff
- gold rope, shades, durag, chin strap, shoulder twists

These are locked: keep them byte-identical and don't re-render them. Thumbs-up was declined. Four are still pending: cat-eye shades, turtleneck, gold hoops and big-smile expression. Promotion to 04 is Muse's job. This was not yet reflected in trackb/review.json.

## 3. Ordered next steps to resume next week
1. Check Drive "00 Specs and Briefs" for newer GROK- files and follow them.
2. Record the GROK-UPDATE approvals and pending items in trackb/review.json and asset_table.md (verdict: approved by Deezil, not promoted).
3. Finish the D9-GROK-004 items in section 2, in order:
   - move the letters, then rerun stickers and QA
   - tighten the woman masks and re-measure
   - generate the woman expressions, then render the ZPB/SGR poses and sheets
4. Write D9-GROK-004 and upload it to Drive 06 (doc plus ZIP parts under 100 MB, each listed in the doc). Refresh the handoff parts (under 25 MB each).
5. Push status: nothing has been pushed from this box (no remote is configured here). Remote grok-dev is at 46a921fc. The 003 work and this stop point are in the handoff bundle/tarball. **PR #1 stays DRAFT.** No merge to main.
6. Outstanding artistic questions, for Deezil after Muse QA:
   - Engine-patch promotion (wrap rule, per-hat masks, earlier patches).
   - Long-hair list for the wrap rule (is wash_and_go long? side_part_bob?).
   - Woman hair-front residue: approve the cleaned derivative for production, or reissue the deltas.
   - Hero picks: hair, outfits, swatches, letter fills, APA black vs gold, and smile as the men's base.
   - Open items from Muse's update: high-puff band, chin-strap recolor, Shade-4 look, stubble, loc bun/beanie, repo route.
   - Still open from 002: man back-hair count, sunglasses ghosting reissue, 1254 vs 1600 canvas.
7. Remaining build items:
   - the dashboard
   - mobile testing of the studio
   - DST/PBS/AKA (and locs set) heroes, once those approved sets are available locally
   - collegiate font only if the owner reverses today's decision
   - the final Track A vs Track B evaluation (fair QA, no favoring B)

## Where things are
- Repo: /workspace/d9 (branch grok-dev).
- Stop bundle: /workspace/d9-handoff/stop-2026-12-10/, with SHA256SUMS. Reassemble with: cat <name>.part-* > <name>.
- Big hero outputs are kept out of git (1254 masters, 1024 stickers, renders, L1254) but are on the box and in the Drive 06 ZIPs.
