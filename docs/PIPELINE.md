# Track B pipeline and sandbox studio

Candidate work only. These commands read `live-mirror/` and write under `trackb/` and `sandbox/`. They do not edit `live-mirror/` or `specs/`, and they do not deploy.

`tools/pipeline/common.py` sets the tree root to `/workspace/d9` and every script inserts that path on `sys.path`. If this clone lives somewhere else, link it there before running Python:

```bash
ln -sfn "$(pwd)" /workspace/d9
```

Python needs NumPy, Pillow, opencv-python-headless, and SciPy (the pilot used `tools/pyenv`). `common.py` also loads template anchors from the Duet starter pack and the man approved pool under `supplied/extracted/`. Those packs are not in this repo. `manifest.py`, `render_candidates.py`, `compare_jobs.py`, `qa_compare.py`, and `contact.py` import that module, so a fresh process run needs the packs at those paths. The pilot outputs already in `trackb/` and `sandbox/` do not.

## Pipeline

Run from the repo root, server first when a step renders:

```bash
python3 -m http.server 8765
```

| Step | Command | Writes |
|---|---|---|
| One part from a raw generation | `python3 tools/pipeline/process.py <asset_id> <raw.jpg> [attempt]` | `trackb/candidates/<id>/` (1254 masters, masks, `qa-a<n>.json`) and 512 layers |
| Sign-hand sticker | `python3 tools/pipeline/hand.py <id> <raw.jpg> [attempt]` | Seven tone layers, fitted to `hand-zpb` |
| Approved man back-hair and hat masks | `python3 tools/pipeline/trackA_layers.py` | Sandbox L layers plus `sandbox/trackA_layers.json`. Needs the approved pool. |
| Sandbox manifests | `python3 tools/pipeline/manifest.py` | `sandbox/studio/layers.json`, `layers-man.json`, and `trackb/candidate-manifest.json`. Live manifests are only read. |
| Candidate render jobs | `python3 tools/pipeline/render_candidates.py [asset_id ...]` | `trackb/jobs/candidates.json` |
| Before/after and showcase jobs | `python3 tools/pipeline/compare_jobs.py` | `trackb/jobs/hats.json`, `tone.json`, `showcase.json` |
| Composites | `node tools/render_engine.js <jobs.json> <outdir>` | PNGs plus `_render_log.json`. Needs `npm ci --prefix tools` and Chrome at `/usr/bin/google-chrome`. See [TOOLS.md](TOOLS.md). |
| Same QA for both tracks | `python3 tools/pipeline/qa_compare.py` | `trackb/qa_compare.json`. Expects `trackb/renders/hats_before`, `hats_after`, `tone_before`, and `tone_after`. |
| Contact sheet | `python3 tools/pipeline/contact.py <srcdir> <out.png> [prefix]` | One labeled sheet. `TILE` sets the cell size (default 220). |

`spec/pilot.json` is the asset list (character, category, variant, gap, change sentence). Generation itself is not a script: the pilot called image generation against `trackb/refs/ref-<character>-1024.png` and stored JPEGs in `trackb/raw/`. Verdicts live in `trackb/review.json`. The step table in `tools/pipeline/README.md` matches this order.

`tools/pipeline/README.md` names `tools/harness2.html` for choosing `engine=live` or `engine=candidate`. That file is not in this branch. The checked-in driver is `tools/render_engine.js`, which opens `tools/harness.html` and the untouched live-mirror engine. Showcase composites shipped with the pilot are in `trackb/renders/showcase/`. Full before/after renders are not in the branch.

## Sandbox studio

`sandbox/studio/` is a copy of Sticker Studio v2.2.0. Its `L/` holds the live layers plus Track A and Track B layers. Its manifests are the sandbox manifests. `sandbox/studio/d9core.js` and `studio-render.js` are copies of the live engine. The page and `studio-worker.js` load those copies.

```bash
python3 -m http.server 8765 --directory sandbox/studio
```

Open http://127.0.0.1:8765/ . Do not open the files with `file://`. Nothing here writes to `live-mirror/`.

The candidate engine is separate: `sandbox/d9core.candidate.js` (same bytes as `sandbox/studio/d9core.candidate.js`) and `sandbox/studio-render.candidate.js` (same bytes as `sandbox/studio/studio-render.candidate.js`). Two patches default on:

1. `opt.suppress` — a headwear part may carry `S` (mask red = weight). Hair front and back alpha, and their premultiplied colour, are scaled by `(1 - S)`.
2. `opt.skinSplit` — skin is recoloured on the skin-material share of each pixel, tracked per layer.

Passing `{suppress:false, skinSplit:false}` restores live behaviour. To try the patches in the studio, point `studio-worker.js` `importScripts` and the page fallback in `studio.js` at `d9core.candidate.js` and `studio-render.candidate.js`. Leave `live-mirror/` as it is. Promoting either patch needs owner approval.
