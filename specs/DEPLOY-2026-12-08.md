# D9 website push — scope & result (Dec 8, 2026)

**Order:** Deezil — "push these new changes to the website" for D9 (Duet out of usage).
**Outcome: the update package is BUILT and VERIFIED locally, but NOT pushed.**
No usable deploy path from this VM exists (details below). Nothing was written
to the server; the live site is untouched and still on Studio v2.2.0.

## What "new changes" consists of (verified against the live site)

The live Studio loads parts data-driven: `layers.json` (woman) /
`layers-man.json` (man) list parts as `{id, L, pivot?, B?}`; the renderer
fetches `L/<L>-c.png` + `L/<L>-m.png` (512×512 engine layers). So a parts
update = new L file pairs + manifest entries. No code changes are needed —
the engine (`d9core.js`) and renderer already handle every category involved,
including headwear.

Newly approved Dec 8 and NOT yet live — the push delta (58 parts, 144 files):

| Batch | Category | Parts | New L files | Manifest change |
|---|---|---|---|---|
| 3D woman hair expansion | hair (front+back) | 14 | 56 | hair 4 → 18 |
| 3D woman outfits expansion b1 | outfit | 10 | 20 | outfit 4 → 14 |
| 3D woman glasses expansion b1 | glasses | 10 | 20 | glasses 5 → 15 |
| 3D woman headwear expansion b1 | headwear (NEW for her) | 12 | 24 | headwear 0 → 12 |
| 3D man headwear expansion b1 | headwear | 12 | 24 | headwear 6 → 18 |

Excluded per Deezil's declines: man hair expansion, man outfits expansion.
Also excluded: the Studio seam fix (man's forehead/eye-line seam in v2.2.0) —
that is a code fix in Gemini's lane, not part of this data push.

Plus a version bump 2.2.0 → 2.2.1 (version.json, studio.js VERSION constant,
index.html script query strings) so returning visitors' browsers pick up the
new manifests — the same mechanism Duet's 2.1 → 2.2 pushes used. Diffs against
the live files were verified to be version strings only; studio.js passes
`node --check`. dee.js, studio-render.js, d9core.js and api/ are untouched
(api/config.php is NOT in the package and must never be overwritten).

## How the L layers were produced

Using the established engine encoding (documented in
`~/workspace/d9-man-engine/build_man.py`, computed at native 1254, resized to
512 LANCZOS): `-c` = premultiplied part RGB × region mask; `-m` = material
weights — overlay (mask,0,0); outfit (alpha, skin-mask, 1); hair front
(mask, recolor, mask−recolor); hair back (mask, recolor, 0).
The encoder was validated against the live set first: re-encoding the live
`hairback-loc_updo` from its source pack reproduces the live files with mean
error 0.00007 (front: 0.002). The expansion packs' hair "recolor" map was
verified numerically as the hair-material channel (recolor pixels mean RGB
47/35/28 = hair; non-recolor in-mask pixels 162/108/77 = skin), which is what
justifies skin := mask − recolor for hair fronts.

## Verification (local, with the real engine)

Rendered with the live `d9core.js` in Node, using the live model/base layers
fetched from the site + the new package layers, via the updated manifests:

- Woman, new hair (spiral_ringlets) + new outfit (wrap_front_satin_blouse) +
  new glasses (plum_heart_sunglasses) + new headwear (pillbox_side_bow):
  renders at tones 1 and 6; cheek skin mean moves (226,196,184) → (95,46,38)
  — skin tones work through the new parts.
- Hair recolor works: ringlet pixels (36,23,18) default → (108,87,58) with
  hairColor=blonde.
- Man + new headwear (western_cattleman_hat) at tone 3: renders clean.
- All 144 new L files are 512×512 RGB; all 58 new manifest entries resolve to
  files present in the package. Proof renders are in the package `proof/`.

## Deploy access — the blocker (checked, not assumed)

- **This assistant's outbound FTP and SSH are disabled at the platform level**
  (the sandbox refused both connections outright). No file-transfer route to
  Hostinger can run from here at all.
- No credentials exist on this VM either: Secure Vault has no Hostinger login,
  no Hostinger connector exists, no `.netrc`/FTP config, no deploy scripts;
  `~/.ssh` holds only the VM's default key (no Hostinger config/known hosts).
- Every historical deploy (Dec 5 launch, Dee, Studio v2.1/v2.2) went through
  **hPanel in a browser** or Duet working from Deezil's iMac — i.e., access
  lives with Deezil's Hostinger account, not on this machine.

**To finish the push, one of these is needed:**
1. Deezil (or Duet when usage returns) uploads one file in hPanel:
   `~/workspace/d9-expressions/deploy-2026-12-08/d9-update-2026-12-08.zip`
   into `/public_html/d9expressions` and extracts it there
   (step-by-step in the package's `DEPLOY-NOTES.md`; ~2 minutes), or
2. A browser session on hPanel handed to an agent that can drive it, or
3. FTP access enabled for the assistant + the account's FTP username/password
   saved through the Secure Vault (never pasted in chat).

After any of those, live verification is: version.json shows 2.2.1, Her hair
picker shows 18 styles, and /L/hair-spiral_ringlets-c.png returns 200.

## Observed extra gap (not in this push's scope)

The live woman's manifest is behind the Approved Pool beyond today's batches:
she has only 4 of her 9 pre-expansion approved hair styles live, and her
approved eyes variants (batch 2, L exports already built in
`~/workspace/d9-eyes-L/`) are not in the live manifest at all (live eyes =
pilot only), despite v2.2.0 being described as integrating them. Adding those
is the same kind of package (L files exist for the eyes; the 5 missing hair
styles would need L exports built from their pool packs) — a follow-up push
once Deezil confirms he wants it.

## Package

`~/workspace/d9-expressions/deploy-2026-12-08/` — `d9-update-2026-12-08.zip`
ready to upload; `build_package.py` reproduces the original build and
`build_package_ext.py` the extension below; `_live-originals/` holds the
pre-update manifests for rollback. (File counts/size superseded by the
addendum: 206 files, ~4.5 MB.)

## Addendum — extension for the two re-presented man batches (Dec 8, ~5:00 PM CT)

Deezil approved both batches he had originally declined (the declines were
only because the approval items carried no images; re-presented with
pictures, he approved both, and both were promoted to Drive "04 Approved
Pool" and verified there):

| Batch | Category | Parts | New L files | Manifest change |
|---|---|---|---|---|
| 3D man outfits expansion b1 | outfit | 10 | 20 | outfit 4 → 14 |
| 3D man hair expansion b1 | hair (front+back) | 9 | 36 | hair 12 → 21 |

The "Excluded per Deezil's declines" line in the original scope above no
longer applies. Same encoding and method as the original build (outfit
-m = (delta alpha, skin-mask, 1); hair front -m = (mask, recolor,
clip(mask−recolor)); hair back -m = (mask, recolor, 0); native 1254 →
512 LANCZOS), man naming per the live manifest (`man-outfit-<v>`,
`man-hair-<v>`, `man-hairback-<v>`, hair pivot #4e4948). Version stays
2.2.1; api/ still not in the package; `_live-originals/` rollback copies
unchanged (they remain the true pre-update manifests for both builds).

**New package totals: 77 parts, 200 new L files, 206 zip entries,
~4.5 MB.** Updated final category counts — Her: hair 18, outfit 14,
glasses 15, headwear 12. Him: hair 21, outfit 14, headwear 18 (all other
categories unchanged).

Verification of the extension (live `d9core.js` in Node, live man base
layers, updated manifest):
- All 19 new parts render individually: PASS 19/19 (each changes >30 px
  vs the same selection without the part, coverage >20,000).
- Full new look (coily_box_fade hair + herringbone_sport_coat outfit):
  cheek skin mean (157,139,124) at tone 1 → (51,30,20) at tone 6 —
  skin tones work through the new parts; tone 1 vs 6 differ on 20,823 px.
- Hair recolor works on the new hair: blonde vs default changes 6,263 px.
- All 200 L files are 512×512; all 77 added manifest entries (both
  manifests, both builds) resolve to files present in the package.
- Proof renders: `proof/man-ext-t1.png`, `proof/man-ext-t6.png`.

Upload and rollback instructions are unchanged apart from the counts —
see the package's updated `DEPLOY-NOTES.md` (200 L files; Him hair 21,
outfits 14; extra spot-check URL /L/man-hair-coily_box_fade-c.png).
The package on disk (`d9-update-2026-12-08.zip`, rebuilt after this
extension) is the updated one; the deploy blocker above (no deploy path
from this VM) still stands.
