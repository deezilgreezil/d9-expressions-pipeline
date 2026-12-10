# sandbox/ (Grok, 2026-12-10). NOT production.

- d9core.candidate.js: a copy of the live d9core.js (core-2.1.0-candidate) with two opt-in patches, both on by default in the sandbox:
  1. opt.suppress: a headwear part may carry S, a hair-suppression layer (m.R = weight). Hair front and back alpha, and their premultiplied colour, are scaled by (1 - S).
  2. opt.skinSplit: skin is recoloured on the skin-material share of each pixel's colour, tracked per layer, instead of a blended weight skin*(1-hair) applied to the mixed colour.
  Passing {suppress:false, skinSplit:false} gives the live behaviour back.
- studio-render.candidate.js: a copy of studio-render.js that also loads S layers and passes the two options.
- studio/: a sandbox copy of the studio. L/ holds the live layers (copied) plus the Track A and Track B layers, and the manifests are built by tools/pipeline/manifest.py.
The live d9core.js and studio-render.js are untouched. Promoting either patch needs Deezil's approval (ENGINE-SPEC rule).
