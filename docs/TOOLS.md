# Tools

Read-only audit and render helpers for the v2.2.0 mirror. They read `live-mirror/` and write under `qa/`. They do not modify `live-mirror/` or `specs/`.

Run every command from the repository root. Each script finds that root as the parent of `tools/`.

## Requirements

- Python 3 with [Pillow](https://pypi.org/project/Pillow/) and [NumPy](https://pypi.org/project/numpy/).
- Node.js.
- `playwright-core`, installed from the lockfile:

  ```bash
  npm ci --prefix tools
  ```

- Google Chrome at `/usr/bin/google-chrome`. `tools/render_engine.js` launches that binary.
- A static server rooted at the repository, so the harness can load the mirrored engine. Default port is 8765 (`PORT` overrides it):

  ```bash
  python3 -m http.server "${PORT:-8765}"
  ```

`qa/renders/` is gitignored. Full engine renders are produced locally and are not in the branch. Contact sheets already checked in live under `qa/contact_sheets/`.

## Order

1. `audit_existing.py` — layer audit. No earlier input.
2. `make_jobs.py` and `seam_check.py jobs` — render job lists. The seam job list needs `qa/existing_audit.json`.
3. `render_engine.js` — composites, one job file at a time, while the static server is running.
4. `seam_check.py score` — needs `qa/renders/seams/`.
5. `classify.py` — needs the audit, `qa/live_vs_supplied_L.json` (checked in; not produced by these scripts), and `qa/seam_check.json`.
6. `contact_sheets.py` — needs the audit and the render directories below.

## audit_existing.py

Reads `live-mirror/layers.json`, `live-mirror/layers-man.json`, and every referenced `live-mirror/L/*-c.png` / `*-m.png` pair. Checks size, mode, naming, alpha, premultiply, material weights, alignment, and hand-tone luminance.

```bash
python3 tools/audit_existing.py
```

Writes `qa/existing_audit.json` and prints a summary.

## make_jobs.py

Builds render jobs for the live engine: one frame per part, 12 seeded random looks per character, tone / hair-colour / outfit sweeps, every man hat × hairstyle, and every sign hand × tone.

```bash
python3 tools/make_jobs.py
```

Writes `qa/jobs_parts.json`, `qa/jobs_random.json`, `qa/jobs_sweeps.json`, `qa/jobs_hats.json`, and `qa/jobs_hands.json`. Prints the count of each.

## seam_check.py

Measures the colour step across each face-part bounding box in live-engine renders at tones 1 and 6.

```bash
python3 tools/seam_check.py jobs
python3 tools/seam_check.py score
```

`jobs` reads `qa/existing_audit.json` and writes `qa/jobs_seams.json`.

`score` reads `qa/renders/seams/<layer>__t1.png` and `<layer>__t6.png` and writes `qa/seam_check.json`. It prints the 25 strongest steps.

## render_engine.js

Renders a job file through the unchanged live engine (`live-mirror/d9core.js` and `live-mirror/studio-render.js`) in headless Chrome. Start the static server first. Install `playwright-core` first (`npm ci --prefix tools`).

```bash
node tools/render_engine.js qa/jobs_parts.json  qa/renders/parts
node tools/render_engine.js qa/jobs_random.json qa/renders/random
node tools/render_engine.js qa/jobs_sweeps.json qa/renders/sweeps
node tools/render_engine.js qa/jobs_hats.json   qa/renders/hats
node tools/render_engine.js qa/jobs_hands.json  qa/renders/hands
node tools/render_engine.js qa/jobs_seams.json  qa/renders/seams
```

Arguments are `<jobs.json> <outdir>`. Each job's `file` is written into `<outdir>`, plus `<outdir>/_render_log.json`. The script opens `http://127.0.0.1:$PORT/tools/harness.html` (port 8765 if `PORT` is unset).

## harness.html

Not a command. `render_engine.js` loads it. The page fetches `live-mirror/layers.json` and `live-mirror/layers-man.json`, then calls `D9Render` from the mirrored `studio-render.js` and `d9core.js`. Open it only through the static server above, not as a `file://` URL.

## classify.py

Turns the audit, the live-versus-supplied layer comparison, and the seam scores into a per-layer class and a Markdown report. Overwrites both outputs.

```bash
python3 tools/classify.py
```

Reads `qa/existing_audit.json`, `qa/live_vs_supplied_L.json`, and `qa/seam_check.json`. Writes `qa/classification.json` and `qa/report.md`.

## contact_sheets.py

Builds labeled sheets from engine renders and from the raw `live-mirror/L` pairs (straight colour, alpha from the mask's red channel).

```bash
python3 tools/contact_sheets.py
```

Reads `qa/existing_audit.json`, `live-mirror/L/`, and:

| Directory | Sheet |
|---|---|
| `qa/renders/parts/` | `qa/contact_sheets/engine_<character>_<category>.png` |
| `qa/renders/random/` | `qa/contact_sheets/random_<character>.png` |
| `qa/renders/sweeps/` | `tones_`, `haircolor_`, `outfits_` |
| `qa/renders/hats/` | `qa/contact_sheets/hats_x_hair_man.png` |
| `qa/renders/hands/` | `qa/contact_sheets/hands.png` |

Raw-layer sheets are `qa/contact_sheets/raw_<character>_<category>.png`. The script prints each path it writes.
