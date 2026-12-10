# sandbox/ (Grok, 2026-12-10). NOT production.

- d9core.candidate.js: a copy of the live d9core.js (core-2.1.0-candidate) with two opt-in patches, both on by default in the sandbox:
  1. opt.suppress: a headwear part may carry S, a hair-suppression layer (m.R = weight). Hair front and back alpha, and their premultiplied colour, are scaled by (1 - S).
  2. opt.skinSplit: skin is recoloured on the skin-material share of each pixel's colour, tracked per layer, instead of a blended weight skin*(1-hair) applied to the mixed colour.
  Passing {suppress:false, skinSplit:false} gives the live behaviour back.
- studio-render.candidate.js: a copy of studio-render.js that also loads S layers and passes the two options.
- studio/: a sandbox copy of the studio. L/ holds the live layers (copied) plus the Track A and Track B layers, and the manifests are built by tools/pipeline/manifest.py.
The live d9core.js and studio-render.js are untouched. Promoting either patch needs Deezil's approval (ENGINE-SPEC rule).

## D9-GROK-003 additions (CANDIDATE, sandbox only)
- Patch 3, wrap rule (d9core.candidate.js + studio copy): a headwear part with hair_rule 'wrap' (gk_durag, gk_headwrap) fills the hair-suppression weight to 1 unless the selected hair has length 'long' (man long_locs, gk_shoulder_twists; woman side_braid, gk_knotless_braids), so long hair hangs below while short hair stays hidden.
- Per-hat masks: every hat's S layer is now its own mask (L/<hat>-suphat, built by tools/pipeline/perhat.py). The old shared mask stays as S_shared; studio-render.candidate.js picks it with supMask:'shared' for before/after renders only.
- studio/L1254/ + hero-{man,woman}-1254.json: 1254 layer set for Phase 1 hero stickers (tools/pipeline/hero_layers.py). Git-ignored because it is derived from approved pool artwork. tools/hero_harness.html renders it with the same candidate engine.

