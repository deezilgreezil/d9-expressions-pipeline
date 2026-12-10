# D9 Track B pipeline (tools/pipeline/)

Grok, 2026-12-10, branch grok-dev. The run order below is what produced the Track B pilot. Nothing here writes to the live
site, the live mirror, or any approved master. All outputs go to trackb/ and sandbox/.

| Step | Script | What it does |
|---|---|---|
| 1 Spec in | spec/pilot.json | One entry per asset: character, category, variant, the gap it fills, the change sentence, options (suppress, white_ok, thresholds). |
| 2 Prompt | prompt_prefix + change + prompt_suffix (spec/pilot.json) | Edit instruction against the approved bald template of the same character. Pinned framing, style, lighting, white background. |
| 3 Generate | built-in image generation (GenerateImage, called from the agent, not a paid API) | Reference image: trackb/refs/ref-<character>-1024.png (the approved 1254 template on white). Raw JPEGs land in trackb/raw/<id>-a<n>.jpg, logged in trackb/generation_log.json. |
| 4-9 Extract | process.py <id> <raw> <attempt> | Upscale to 1254. Register to the template (ORB + RANSAC similarity outside the edit zone; ECC silhouette fallback). Check tolerances (scale 0.97-1.03, rotation < 1 deg, median residual < 2 px). Diff against the template inside a category zone built from the template anchors. Run a purity check on structural drift outside the zone. Clean the mask (morphology, small components, hole fill for hats and outfits). Build alpha: feathered inside the body, un-matted against white outside it, with generated background dropped everywhere ("an overlay cannot erase"), so enclosed regions such as lenses come out right with no white keying. Extend edge colour so soft edges carry no baked native skin. Build materials the way the engine reads them: hair G=hair, B=skin (scalp in partings plus the unmixed skin share of fringe pixels); hair back G=1; facial hair G=skin, B=hair; outfits G=skin, B=fabric; region and expression G=skin from a template-colour skin classifier. Split the hair back from the front where hair falls outside the body silhouette below the ears. Build hat hair-suppression masks (above-brim or suppress-all). Write 1254 masters plus 512 L layers (c = premultiplied RGB, m = alpha/mat1/mat2, the same encoding as the live L export, checked against man-hair-afro), plus thumbnails and a per-asset qa-a<n>.json (alpha validation, border, leftover white, pieces, registration, purity). |
| hand | hand.py <id> <raw> | Sign-hand sticker: flood-key the white, drop enclosed white pockets, fit to hand-zpb framing, split skin from sleeve, and bake the 7 tone stickers with the engine's luminance-ratio recolour. |
| 10 Review | trackb/review.json | Visual verdict per asset, written after looking at every render. Rejects and their reasons are logged here. |
| 11 Manifest | manifest.py | Builds sandbox/studio/layers.json and layers-man.json: live entries + Track A wiring (approved man long_locs back layer, approved hat hair-suppression masks as S layers) + accepted Track B candidates (status CANDIDATE, ids prefixed gk_). Also writes trackb/candidate-manifest.json. The live manifests are never edited. |
| A | trackA_layers.py | Encodes the approved man hair-back and hat-suppression 1254 masters (04 Approved Pool, read-only) into sandbox L layers. |
| 13-14 Render | render_candidates.py, compare_jobs.py + ../render_engine.js + ../harness2.html | Headless Chrome drives the real engine: engine=live (unchanged d9core.js) or engine=candidate (sandbox/d9core.candidate.js), with manifests=live or manifests=sandbox. |
| 15 QA | qa_compare.py, contact.py | The same QA for Track A and Track B layers (size, empty, border, leftover white, specks), hat poke-through before/after, warm native-tone rim at t6 before/after, and contact sheets. |

To repeat a run: start python3 -m http.server 8765 in /workspace/d9, then run
process.py for each raw, then manifest.py, render_candidates.py, compare_jobs.py, the render_engine.js runs, and qa_compare.py.
Python: tools/pyenv/bin/python (a venv with opencv-python-headless and scipy, both free).

## D9-GROK-003
- perhat.py / perhat_jobs.py / perhat_qa.py: per-hat suppression masks, the 190-job before/after set and metrics (trackb/perhat/perhat_qa.json).
- process.py honours D9_SPEC=<spec json> (phase1_heroes.json = the 6 missing-org hero garments).
- hero_layers.py (1254 layers + woman hair-front residue cleaning), hero_jobs.py (90 jobs), sticker.py (words layer, die-cut, 1254/1024/512 exports, hero_qa.json; pass org ids to rerun a subset), hero_contact.py (sheets).
- ../qa_harness.sh + ../a1_extras.py: Track A1 QA harness (reproducible; about 48 s).

