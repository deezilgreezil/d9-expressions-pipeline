# D9 Expressions — All-in-One Engine Spec v1

Written Dec 5, 2026. Direction (Deezil, Dec 5 evening): a **closed asset-pool
engine**. AI generates each asset **once**, to the reference quality mark;
every asset is visually checked before it enters the pool; the engine itself
**never generates** — it composites approved pool assets and animates them on
a rig. One run outputs, every time: (1) character PNG, (2) sticker with
die-cut white outline, (3) emoji 512px, (4) animated GIF. Parts are
interchangeable — the same engine is the generator (pick parts) and the
randomizer (roll parts).

This supersedes the rejected naive layering attempt (`asset-library/`):
that failed on unvetted layers (visible neck seams, printed-looking letters,
no real animation). The difference here is (a) every asset is quality-gated
against the approved prototype set before pool entry, (b) animation is
frame-swap timelines of whole approved frames plus rigid transforms of whole
pieces — never redrawing, never compositing a head onto a foreign neck at
runtime for the hero path (see §4 for when piece-compositing is allowed).

---

## 1. Pool unit: the character set

The atomic pool unit is a **character set**: one character identity
(person × skin tone × hair × hair color × facial hair × outfit, all baked by
the one-time generation) with **11 frames**:

| Frame | Count | Notes |
|---|---|---|
| base | 1 | neutral smile, eyes open, arms down, **letter-free chest** |
| wink | 1 | edit of base |
| blink | 1 | edit of base |
| laugh | 1 | edit of base |
| wave | 3 | chained edits, identical framing |
| kiss | 3 | chained edits, identical framing |
| sign | 1 per sign the set supports | edit of base + sign hand layer |

Generation rules for pool entry (from MASTER-PROMPT-v2, unchanged):
locked style wording in every prompt; moves are always edits of the same
base, never fresh generations; **new sets are generated with NO chest
letters** — a clean chest zone — because the engine renders letters (§5).
A set enters the pool only after a human/visual pass on every frame:
same face, same framing, no seams, no drift, hands complete with 5 fingers.

The one legacy exception is the ΔΣΘ prototype set: its letters are baked
(ΔΣΘ on the blazer chest). It is pool-usable for that exact lettering only
and is flagged `letters_baked` in the manifest. It is the v1 demo set, not
the production template.

## 2. Pool manifest format

`pool-manifest.json` (v1 example ships in this folder). One JSON object:

```json
{
  "manifest_version": 1,
  "canvas": [1600, 1600],
  "assets": [
    {
      "id": "dst-woman-curls-blazer-base",
      "type": "base | frame | hand | style-ref | sign-ref",
      "character_set": "dst-woman-curls-blazer",
      "move": "wave", "step": 2,
      "file": "../prototype/<file>.webp",
      "size": [1600, 1600],
      "background": "white (engine keys it) | transparent",
      "tintable": false,
      "z_order": 10,
      "anchors": {"face_center": [0.50, 0.30],
                  "chest_letter_zone": [0.60, 0.52, 0.78, 0.62],
                  "shoulder_l": [0.24, 0.58], "shoulder_r": [0.76, 0.58]},
      "status": "APPROVED | APPROVED-CANDIDATE | NEEDS-REGEN | MISSING",
      "known_issue": "free text, optional"
    }
  ]
}
```

Rules: the engine loads only `status: APPROVED` assets in production
(`APPROVED-CANDIDATE` allowed in prototype builds, and the run manifest
records which were used). Anchors are normalized 0..1 against the asset
canvas. Every asset records its real pixel size; mismatched-framing frames
are rejected at audit, not silently rescaled into place.

## 3. Layer stack order

Within one composited frame, bottom → top:

1. `z 0` — background (transparent by default; solid/gradient only if the
   product later asks for one)
2. `z 10` — character frame (base or move frame of the chosen set; this is a
   whole approved image, not a stack of body parts)
3. `z 20` — sign hand layer (only for the sign move when the set's sign frame
   isn't pre-composed; alpha-isolated hand + forearm, sleeve tinted to the
   set's outfit colors — see §4)
4. `z 30` — rendered letters (customer's picks) in the chest letter zone
5. `z 40` — optional name text (same treatment as the hosted app: bold serif,
   dark outline, bottom center)

Why the hero path is whole frames: the rejected library composited
head + torso layers and produced the neck seam Deezil killed. Whole approved
frames have no runtime seam by construction. Piece-level compositing is
allowed only where the join is hidden by design (a hand layer whose sleeve
cuff overlaps the arm, letters on a flat chest zone) — never at the neck.

## 4. Rig / animation model

Animation = **frame-swap timelines + rigid transforms of whole frames**.
No per-pixel warping, no redraw, no AI at runtime.

Timelines (v1, implemented in `engine.py`, durations in ms, all loops
ping-pong back to base):

| Move | Timeline |
|---|---|
| blink | base 900 → blink 140 → base 1100 |
| wink | base 800 → wink 450 → base 800 |
| laugh | base 500 → laugh 700 → base 500 |
| wave | base 350 → wave1 220 → wave2 220 → wave3 260 → wave2 220 → base 350 |
| kiss | base 500 → kiss1 450 → kiss2 350 → kiss3 600 → base 500 |
| sign | base 700 → sign 1200 → base 700 |

Rigid transforms permitted on whole frames (applied identically to the
frame's alpha): ±1.5% scale "breathing" on idle holds, ±6px vertical bob —
kept subtle; v1 ships without them (frame-swap only) until a set with
perfectly matched framing exists (the current wave3 framing drift would
turn a bob into a bounce).

Sign move, production path: the sign is a **hand layer** (z 20), not a
regenerated whole frame. Each sign (9 locked: apa, aka, kap, opp, dst, pbs,
zpb, sgr, ipt) gets ONE alpha-isolated hand+forearm asset, generated once
per sleeve family, tintable to outfit colors. The hosted generator proved
why: asking a model to redraw the whole character for a sign kept swapping
in the reference person (the ΔΣΘ-woman bug, Dec 5). A hand layer cannot
change the face. The existing `deploy/ref/signs/*_hands.png` crops are
**not** usable as these layers (rectangular crops containing chin, jewelry
and foreign sleeves — see ASSET-POOL.md); clean isolated hands are a gap.

Background keying: prototype-era frames arrive on white (Muse generation
returns white, not transparency). The engine keys by flood-fill from the
canvas edges through near-white pixels (threshold 230, 0.7px matte feather),
so interior whites (cream top, teeth) are never eaten. Production sets
should be generated with true transparent backgrounds (the OpenAI call
already requests them), making keying a no-op fallback.

## 5. Letter rendering

- Customers pick 1–3 Greek capitals from the locked 24-letter list; repeats
  allowed (ΛΛΛ works — slots are independent).
- Letters are **rendered text**, never baked into a generated asset: spelled
  correctly by construction, zero misspell risk (a misspelled set was a
  failed set under the old flow).
- Placement is **per garment** (rule set Dec 5, 2026 from the owner's
  reference sheets — 2D sticker + 3D sets, 9 characters each):
  - **Structured garments (blazers, cardigans, jackets):** letters sit on
    ONE side panel — the wearer's left chest — sized to that panel and
    following the panel's slant/curve (reference: AKA on the pink cardigan,
    ΑΦΑ/ΚΑΨ/ΙΦΘ on jackets, ΦΒΣ on the blue sweater's side panel). Never a
    flat strip across the whole chest, never straddling a front trim,
    lapel, or placket.
  - **Flat-front tops (hoodies, crewnecks, tees):** letters may run
    center-chest, but still follow the fabric curve (reference: ΩΨΦ on the
    purple hoodie, ΣΓΡ on the blue/yellow top, ΖΦΒ shaped across the top's
    bust line).
  - In every case the letters must read as embroidered ON the fabric —
    bending with the surface, never floating flat over it.
- Implementation (Dec 5, 2026): a set whose chest panel curves records a
  `chest_letter_curve` anchor in the manifest — a quadratic Bezier
  centerline (p0/p1/p2, normalized) for the letter row on its panel.
  `render_letters_curved()` places each glyph on the curve at its
  fractional position along the row, rotated to the curve tangent, with
  the same shade/fill/highlight passes (passes are colorized through a
  glyph mask and alpha-composited — ImageDraw on an RGBA tile replaces
  the alpha channel, so passes must never be drawn directly onto the
  tile). The finished letter layer is modulated by the garment's local
  luminance (blurred, zone-mean-normalized, clamped 0.70–1.05) so letters
  darken where the fabric falls into shadow. Flat-front sets (the ΦΒΣ
  varsity man, the locs hoodie man) record no curve and keep the flat
  renderer. Auto-fit font size still fills the zone width.
- Embroidered look: bold serif Greek font (Tinos Bold ships with the
  handoff store-demo fonts; DejaVu Sans Bold is the local fallback),
  fill = customer's trim color, 2px darker shade offset pass underneath for
  thread depth, 1px soft highlight pass on top, very subtle noise-free
  matte finish. No drop shadow that reads as "printed sticker."
- Letters render identically onto every frame of the set (same zone,
  registered to each frame's own anchors) so GIFs don't swim.

## 6. Export pipeline (one run → four outputs, every time)

Implemented in `engine.py` (Python + PIL) for PNG/sticker/emoji/GIF;
the hosted app's gifenc path remains the browser equivalent.

1. **Character PNG** — keyed base frame, trimmed to alpha bbox + 24px pad,
   transparent. (Legacy baked-letter sets export as-is.)
2. **Sticker PNG** — silhouette of the character alpha, dilated
   (MaxFilter, ~18px at 1600px canvas), painted white, character composited
   on top, trimmed. Matches the approved prototype sticker pack look.
3. **Emoji PNG** — character fit into 512×512, centered, transparent.
4. **Animated GIF** — chosen move's timeline at 640×640, transparent,
   `disposal=2`, looping. (GIF palette grain is inherent; keep canvas ≤640.)

Every run also writes `run-manifest.json`: character set id, anchors used,
each output's path/size/frame count — the receipt that a run used only
approved pool assets.

## 7. Randomizer rules

Interchangeable axes (customer picks OR random roll, same code path):

| Axis | Source | Constraint |
|---|---|---|
| Character set | pool sets | only sets with all 11 frames APPROVED |
| Letters | locked 24, 1–3 slots, repeats OK | rendered, never baked |
| Main / trim colors | locked 16 | trim color drives letters + tintable pieces |
| Sign | locked 9 | set must have the hand layer for that sign in its sleeve family |
| Move (GIF) | 6 locked moves | set must have the frames |

Not interchangeable: person, skin, hair, outfit **within** a set — those
are the set's identity, chosen by picking a different set. (This is the
honest cost of seam-free whole frames: variety comes from more approved
sets, not from runtime part-swapping.) Randomizer = uniform roll over the
axes above, with a no-repeat-character window of 3 for variety rolls.

## 8. What the engine never does

- Never calls an AI model. Never redraws a face. Never composites a head
  onto another character's body. Never ships a frame whose status isn't
  APPROVED (production) — a missing asset is a blocked option in the UI,
  not a silent substitution.
