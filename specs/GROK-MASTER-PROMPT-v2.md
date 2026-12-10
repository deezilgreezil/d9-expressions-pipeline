# D9 Expressions — Locked Master Prompt v2

Locked Dec 5, 2026 by Deezil. This is the single source of truth for every
character generation, in the app and in direct prototype generation. Do not
change it without Deezil's word. The handoff's `generator/lib/prompts.js`
remains the production code; this file is the locked wording it must match.

## What v2 fixes

Replication test Dec 5, 2026 (direct Muse generation, 3 fresh characters):
ΦΒΣ man / royal blue, ΔΣΘ woman / crimson, ΑΦΑ man / black and old-gold —
letters, colors, outfits and person were correct 3 for 3. The failure was
**style drift**: the ΦΒΣ man came back near-photorealistic while the other
two came back stylized 3D cartoon. The handoff prompt said "polished 3D
cartoon style" but relied on an attached style reference to carry that. v2
spells the style out in words so it holds even with no reference attached.

## Locked style (say it in every generation)

> Stylized polished 3D animated-movie character render — sculpted smooth
> forms, large expressive eyes, soft studio lighting. NOT photorealistic,
> NOT a photograph, NOT flat illustration, NOT anime.

## Base character prompt (fill the brackets from the customer's locked picks only)

```
Stylized polished 3D animated-movie character render, sculpted smooth forms,
large expressive eyes, soft studio lighting. NOT photorealistic, NOT a
photograph, NOT flat illustration, NOT anime.

Create a NEW character in that style. Chest lettering: exactly [N] Greek
capital letter(s), in this order left to right: [LETTERS] ([letter names]).
Colors: main [color1], trim and lettering [color2].
Person: adult [woman/man], [skin] skin, [hairColor] [hair], facial hair:
[facialHair for men, none for women].
Outfit: [outfit] in those colors.
Headwear: [headwear]. Eyewear: [eyewear]. Jewelry: [jewelry].
Add nothing that is not listed.
Pose: facing forward, warm smile with both eyes open and looking straight at
the viewer, both arms relaxed at the sides, hands out of frame.
Head and upper body, centered, fully transparent background.
Spell the letters exactly. No other text, no logo, no watermark.
```

Background note: the production API call requests a transparent background.
Muse direct prototype generation returns a white background instead — that is
an engine setting, not a prompt failure. Do not "fix" it by changing the
prompt; the production call handles it.

## Move prompts (edits of the SAME base image — never a fresh generation)

Prefix every move with: "Edit the first attached image. Keep everything
exactly the same: size, position, face shape, hair, accessories, outfit,
lettering, colors, lighting and transparent background. Do not redraw or move
the character."

- **wink:** Change only the eyes: one eye closed in a happy curve, the other open.
- **blink:** Change only the eyes and eyelids: both eyes gently closed.
- **laugh:** Change only the face: laughing out loud, mouth open, eyes closed in happy curves.
- **wave (3 frames, chained):** 1) Add one raised hand beside the face on the
  right side of the picture, open palm forward, fingers straight up, with a
  matching sleeve. Natural hand with five fingers, complete and solid, no
  fading or erased areas, fully inside the frame. 2) Tilt only the raised hand
  and forearm slightly to the left, as in a wave. Change nothing else.
  3) Tilt only the raised hand and forearm slightly to the right, as in a
  wave. Change nothing else.
- **kiss (3 frames, chained):** 1) Blowing a kiss: fingertips touching the
  lips, lips puckered, eyes closed. Natural hand with five fingers. No heart.
  2) Move only the hand forward to just below the chin, palm up. Keep the
  puckered lips and closed eyes. No heart. 3) Move only the hand out to the
  side of the chin, open palm held flat. Keep the puckered lips and closed
  eyes. No heart.
- **sign:** Make the exact hand sign shown in the second attached image, with
  matching sleeves, held clear of the face and clear of the chest lettering.
  Copy only the hand sign from the second image, nothing else. Every hand has
  five fingers. Do not add stripes, cuffs, or any sleeve detail that is not on
  the base character. (Tightened Dec 5: the ΔΣΘ sign test added striped cuffs
  that are not in the base and the arm partly covered the Δ.)

## Rules that never change

1. Customers pick only from the locked lists in `prompts.js` (letters,
   colors, person, skin, hair, hair color, facial hair, outfit, headwear,
   eyewear, jewelry, sign). They never type free instructions.
2. No preset org sets — customers build their own lettering and colors.
3. One base character is generated and saved; every move is an edit of that
   same image. Stickers are a separate upsell, built from that same image.
4. Letters must be spelled exactly, in order, every time. A misspelled set is
   a failed set — regenerate, do not ship it.
5. Do not add anything not listed in the picks: no extra text, logo,
   watermark, background, or accessory.

## Replication log

- Dec 5, 2026 — v1 prompt, direct generation: ΦΒΣ man (royal blue), ΔΣΘ
  woman (crimson), ΑΦΑ man (black/old-gold) — 3/3 correct on picks, style
  drifted realistic vs cartoon. → v2 written to lock style in words.
- Dec 5, 2026 — v2 test: AKA woman, pink cardigan, green trim, long locs,
  large pink-and-green bow, pearls (benchmark example). Result: style held —
  stylized 3D cartoon, same family as the ΔΣΘ/ΑΦΑ replications; letters,
  colors, bow, pearls all correct. (Greek ΑΚΑ renders as AKA glyphs — the
  capitals are visually identical.) v2 LOCKED.
- Dec 5, 2026 — cost check: all Muse prototype generations to date cost
  $0.00 out of pocket (covered by the Muse Power subscription). Production
  OpenAI cost per set remains estimated only — high ~$0.58, medium ~$0.15,
  low ~$0.06 output-only — until the one real API test measures the true
  charge.
