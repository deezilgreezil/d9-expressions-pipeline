| Asset | Gap it fills | Attempts | Registration (scale / median resid px) | Drift out/in | Auto-QA | Visual verdict | Notes |
|---|---|---|---|---|---|---|---|
| man-hair-shoulder_twists | man back-hair layer | 1 | 1.0039 / 0.823 (orb) | 0.032 | PASS | ACCEPT | Front + back layers; back layer 15.5k px at 1254. Residual: faint warm hairline line at the darkest tone (t6). |
| man-facial_hair-chin_strap | new facial hair | 1 | 0.999 / 0.239 (orb) | 0.099 | PASS | ACCEPT | Recolours with hair colour; reads thin at t6. |
| man-headwear-durag | hat-over-hair mask test | 1 | 1.0004 / 0.279 (orb) | 0.135 | PASS | ACCEPT | Suppress-all hair mask (artistic call: a durag hides all hair). |
| man-glasses-shades | fixed sunglasses (opaque lenses) | 1 | 0.9989 / 0.476  | 0.121 | PASS | ACCEPT | Opaque lenses; no ghost eyes at any tone. |
| man-necklaces-gold_rope | new accessory | 1 | 0.9982 / 0.428 (orb) | 0.246 | PASS | ACCEPT | Clean over jacket and hoodie. |
| woman-hair-high_puff | new woman hair | 1 | 0.9984 / 0.233 (orb) | 0.0 | PASS | ACCEPT | No back layer needed. Slicked edges read as a band under light hair colours (blonde/gray). |
| woman-hair-knotless_braids | woman back-hair layer | 1 | 1.0208 / 0.776 (orb) | 0.086 | PASS | ACCEPT | Front + back layers (72k px back). Residual: thin outline near the ears at t6. |
| woman-headwear-headwrap | woman headwear (none live) | 1 | 0.9987 / 0.896 (orb) | 0.071 | PASS | ACCEPT | First woman headwear; suppress-all hair mask. |
| woman-glasses-shades_cateye | fixed sunglasses (opaque lenses) | 1 | 0.9958 / 0.71  | 0.135 | PASS | ACCEPT | Opaque lenses. |
| woman-outfit-turtleneck | new clothing | 1 | 0.9999 / 0.854 (orb) | 0.227 | PASS | ACCEPT | Covers the template blazer fully (9 px uncovered); tints cleanly. |
| woman-earrings-gold_hoops | new accessory | 1 | 0.9986 / 0.647 (orb) | 0.709 | PASS | ACCEPT | Clean. |
| woman-expression-big_smile | woman expressions (none live) | 2 | 1.0 / 0.0 (ecc-silhouette) | 0.468 | PASS | ACCEPT | Attempt 1 REJECTED: generator resized the head (registration scale 0.979, outside 0.97-1.03 with poor residual; face drift 0.9x zone). Attempt 2 accepted; split into eyes + lips region slots. Residual: brows lighter at t6, small chin texture. |
| hand-thumbs_up | new sign-hand gesture (tone-bake test) | 1 | n/a / n/a  | n/a | PASS | ACCEPT | Sign hand sticker, 7 tones baked with the engine's recolour maths; framing matched to hand-zpb (bbox 197-316 vs 191-315). |
