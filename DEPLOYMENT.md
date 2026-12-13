# D9 Expressions — Deployment & Recovery (2026-12-13)

## Permanent backup (LIVE)
- URL: https://deezilgreezil.github.io/d9-expressions-pipeline/ (redirects to live-mirror/)
- Repo: deezilgreezil/d9-expressions-pipeline, branch `gh-pages` (from main @077dd1a)
- Added on gh-pages only: root `index.html` redirect, `.nojekyll`, this file. `live-mirror/` untouched.
- Source: Dec 10, 2026 Sticker Studio v2.2.0 production snapshot, 393 files, sha256 all verified vs MIRROR_INVENTORY.json.
- Fully static, all relative paths — no path fixes needed for Pages subpath hosting. No api/config.php dependency in snapshot (client-side compositing: studio.js + studio-render.js Worker/OffscreenCanvas, PNG via canvas toBlob/download).

## Audit (2026-12-13)
- Inventory 393/393 present, 0 hash mismatches. Layers: 378 PNGs, all 512x512.
- Woman manifest: 41 layer refs, 0 missing color/mask pairs; parts noses6 lips5 eyes1 brows6 hair4 outfit4 glasses5 earrings5 necklaces5; 9 org hands; 6 skin tones; hair colors.
- Man manifest: 63 layer refs, 0 missing pairs; brows6 eyes5 noses6 lips5 glasses5 earrings5 headwear6 necklaces5 hair12 outfit4 facial_hair4; 9 hands; 6 tones.
- Orgs in code: AKA APA DST IPT KAP OPP PBS SGR ZPB (all nine).

## Tests
- Local Pages-subpath simulation: 393/393 assets HTTP 200, zero 404s.
- Live Pages: root 200, live-mirror/ 200, studio.js/layers.json/layers-man.json/version.json/model+hand PNGs 200 with correct sizes.
- Headless Chrome unavailable in agent VM (WebGL policy block) — interactive desktop/mobile/touch/double-tap/console test NOT executed; needs a real-browser pass. Code paths present: download/toBlob, Worker render, org selection. No dblclick/touch handlers found in studio.js (relies on native click/tap).

## Production (Hostinger) — STILL DOWN at last check
- https://d9expressions.digitalagepros.com/ = Hostinger 404; main domain 200. Subdomain folder empty/removed. Known docroot hint: /public_html/d9expressions.
- Restore package: d9expressions-hostinger-restore-2026-12-13.zip (live-mirror contents at zip root + README-UPLOAD.txt with exact hPanel steps). Never overwrite a surviving api/config.php.
- Claude has no usage left (Deezil, Dec 13) — Crosswalk task n14nru assignment is superseded; restoration is ours via hPanel browser session or Deezil upload.
