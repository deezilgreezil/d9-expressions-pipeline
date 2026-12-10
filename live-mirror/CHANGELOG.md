# D9 Expressions changelog

## 2.2.0 (Dec 8, 2026): The rest of his parts
- His packs reissued as APPROVED (Drive Approved Pool, Dec 8 at 3:14 to 3:16 PM CT) are now in the studio: 12 hairstyles, 4 facial hair styles, 4 tops (blazer, cardigan, crewneck, hoodie), 5 necklaces, 4 more eyes, 5 more noses and 4 more lips. Every asset and template was checked as APPROVED in its manifest before use. 39 new layers: L/man-*.png and layers-man.json; his 41 earlier layers are byte-for-byte unchanged.
- New for him: Hairstyle and Facial hair under Hair, with Hair colour colouring both; Top and Top colour under Outfit (no top keeps his black jacket); Necklace under Accessories.
- Long locs use the batch-2 back-hair layer, so the locs fall behind his shoulders. His other styles ship without a back layer, as delivered.
- Facial hair is drawn as a face part (after the brows, before the hairstyle), as in the Python engine. Only the beard itself is laid on, so the nose and lips you pick still show; stubble blends in from the edges.
- Held back: the deep-set eyes. They are APPROVED but leave a line across the cheeks and brown patches above the eyes that don't follow the skin shade. Flagged for a fix.
- Two clean-ups made during testing: the long locs' tips no longer show specks of the top's colour through them, and stubble no longer leaves a stray dark tuft on the fuller lips.
- Looks saved in this browser before 2.2.0 had no hair for him; he now gets his default Taper once, and after that his hair is whatever you pick.
- Tested on a staging page before going live: both characters at shade 1 and shade 5, all new parts, hair and top colours, a phone-size screen and Dee's guided build.
- d9core.js: facial_hair added after brows, and Hair colour also colours a beard. Nothing changes for the woman.
- Dee walks him through hair, facial hair and eyes, and answers what he has now.
- Rollback: copy the .bak-pre-v22 files back over index.html, studio.js, studio-render.js, studio-worker.js, d9core.js, dee.js, version.json, layers-man.json and CHANGELOG.md.

## 2.1.0 (Dec 8, 2026): The 3D man joins
- New Character choice under Skin: Her or Him. Each keeps its own look, so switching back and forth loses nothing, and Undo works across the switch.
- The man uses the same engine and recolour maths as the woman, at all seven skin shades. His art is converted from the APPROVED packs in the Drive Approved Pool (model, 6 brows, classic eyes, nose and lips, 5 glasses with the batch-2 wire frames, 5 earrings, 6 hats, 5 expressions) into 512 layers: L/man-*.png and layers-man.json.
- New for him: Expression under Face (smile, wink, blink, laugh, kiss; an expression sets the brows, eyes and lips) and Hat under Accessories.
- Not yet for him, shown as coming soon: hairstyles, tops and necklaces, plus more eyes, noses and lips. Those packs were CANDIDATE when this build started.
- d9core.js: one change, "headwear" added to the overlay list so hats draw after earrings, as in the Python engine. Nothing changes for the woman.
- Dee now asks Her or Him first, offers his expressions and hats, and answers questions about him.
- Tested both characters at shade 1 and shade 5, on a phone-size screen and a computer.
- Rollback: copy the .bak-pre-v21 files back over index.html, studio.js, studio-render.js, studio-worker.js, d9core.js, dee.js and version.json.

## 2.0.0 (Dec 8, 2026): Sticker Studio
The live builder is now a consumer sticker studio. The drawing engine (d9core.js core-2.1) and all approved art in L/ are unchanged.

Layout and look
- Sticker preview is the main thing on screen. On phones the options sit in a bottom panel that can be hidden; on computers they sit beside a fixed preview.
- New D9 brand: nine-dot mark, ink, ivory and champagne gold, so no single organization's colours lead. Light and dark mode.
- Consumer labels: "Classic", "Cupid's bow", "Side-part bob", "Shade 1-7" and so on, instead of file names.

Categories (with picture thumbnails drawn from your current look)
- Skin, Hair (style and colour), Face (brows, eyes, nose, lips), Outfit (top and colour, plus any-colour picker), Accessories (glasses, earrings, necklace), Poses (hand signs for all nine organizations), Backdrop (colour and white sticker edge).
- Shoes and Letters are shown as "Coming soon". No art exists for them yet, so nothing is faked. More characters (including the man) and more expressions are noted as coming soon.

Tools
- Undo, Redo (also Ctrl/Cmd+Z, Shift+Ctrl/Cmd+Z), Shuffle and Reset.
- Your look is kept on the device between visits.
- Save sticker: preview on light and dark, download a transparent 512 x 512 PNG, share from phones that support it, or keep it in My stickers (up to 30, on this device).

Taps and speed
- Keeps the 1.0.1 tap fix: no double-tap zoom, pinch-zoom still works, every button reacts on the first tap with instant pressed feedback.
- Drawing runs in a background worker (studio-worker.js), so taps never wait on drawing. Phones without worker support draw on the page after the tap has painted.
- The art for your current look loads first; the rest loads in the background, and hand signs load only when Poses is opened.
- version.json lets an old cached page reload itself once when a new version goes live.

Dee
- Dee now lives in the header (floating button if the header slot is missing), opens as a bottom sheet on phones, and walks through the new tabs step by step, highlighting each section.

Team tools
- The old test bench with "Check every option" moved to dev.html (team only, not indexed). It is not linked from the studio.

Files: index.html, studio.js, studio-render.js, studio-worker.js, dee.js, dev.html, version.json, CHANGELOG.md.
Backups on the server: index.html.bak-pre-v2, dee.js.bak-pre-v2.
Rollback: copy index.html.bak-pre-v2 over index.html and dee.js.bak-pre-v2 over dee.js. The new files can stay; nothing else uses them.

Not changed: d9core.js, layers.json, L/, api/, generate.php.

## 1.0.1 (Dec 8, 2026): Tap fix
- touch-action: manipulation on the page, so double-tapping no longer zooms; pinch-zoom still works.
- Drawing deferred one frame so the tapped button shows its pressed state at once.
- Inputs at 16px so iPhones don't zoom when typing to Dee.
- Backup: index.html.bak-pre-tapfix.

## 1.0.0 (Dec 8, 2026): Engine test bench live
- Test bench page with Dee replaced the Dec 5 build. Backups: *.bak-pre-bench.
