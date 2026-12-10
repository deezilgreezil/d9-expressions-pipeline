// D9 engine core-2.1 + SANDBOX CANDIDATE PATCHES (d9core.candidate.js, Grok, 2026-12-10). NOT the live file.
// Patch 1 (opt.suppress, default on): a headwear part may carry S, a hair-suppression layer (m.R = weight); hair front AND back alpha are scaled by (1 - S).
// Patch 3 (hair_rule 'wrap'): see render(); per-hat S masks are data (one mask per hat, built by tools/pipeline/perhat.py).
// Patch 2 (opt.skinSplit, default on): skin is recoloured on the skin-material share of each pixel's colour only, tracked per layer,
//   instead of a blended weight skin*(1-hair) on the mixed colour. Removes the native-orange rim where hair/beard edges mix with skin.
// Original header: D9 engine core-2.1, 512 preview port (CANDIDATE). Same layer order and recolor maths as
// d9engine compose() + finish(), run on 512 layers exported from the APPROVED pool.
(function (root) {
'use strict';
const LUM = [0.2126, 0.7152, 0.0722];
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
const lum = c => c[0] * LUM[0] + c[1] * LUM[1] + c[2] * LUM[2];
const REGION = ['noses', 'lips', 'eyes', 'brows', 'facial_hair'];   // facial_hair: the man's beards (z24)
const OVERLAY = ['glasses', 'earrings', 'necklaces', 'headwear'];   // headwear: the man's hats (z33, after earrings and necklaces)

// a layer: {c: Uint8 RGB premultiplied, m: Uint8 RGB (alpha, material 1, material 2)}, stride 3 each
function render(M, L, sel, opt) {
  const S = M.size, N = S * S;
  const SUP = opt.suppress !== false, SPLIT = opt.skinSplit !== false;
  const skp = new Float32Array(N * 3);   // premultiplied colour contributed by skin-material pixels (patch 2)
  let supW = null;                        // hair suppression weights (patch 1)
  if (SUP && sel.headwear && L.parts.headwear && L.parts.headwear[sel.headwear] && L.parts.headwear[sel.headwear].S) {
    const sm = L.parts.headwear[sel.headwear].S.m; supW = new Float32Array(N); for (let i = 0; i < N; i++) supW[i] = sm[i * 3] / 255;
    // Patch 3 (per-headwear hair rule, Dec 10 owner call): a headwear entry with hair_rule 'wrap' (durag, headwrap) uses its own
    // contour mask only when the chosen hair is tagged length 'long' (locs, braids, twists hang below the wrap); any other hair is hidden.
    const hw = (M.parts && M.parts.headwear || []).find(p => p.id === sel.headwear);
    const hr = sel.hair ? (M.parts && M.parts.hair || []).find(p => p.id === sel.hair) : null;
    if (hw && hw.hair_rule === 'wrap' && !(hr && hr.length === 'long')) supW.fill(1);
  }
  const rgba = new Float32Array(N * 4), skin = new Float32Array(N), hair = new Float32Array(N),
    cover = new Float32Array(N), brow = new Float32Array(N), body = new Float32Array(N), fab = new Float32Array(N);
  function put(layer, o) {
    const c = layer.c, m = layer.m;
    for (let i = 0, j = 0, k = 0; i < N; i++, j += 3, k += 4) {
      let a = m[j] / 255;
      if (o.sup && supW) a *= 1 - supW[i];
      if (!a) continue;
      const ia = 1 - a;
      rgba[k] = c[j] / 255 + rgba[k] * ia; rgba[k + 1] = c[j + 1] / 255 + rgba[k + 1] * ia;
      rgba[k + 2] = c[j + 2] / 255 + rgba[k + 2] * ia; rgba[k + 3] = a + rgba[k + 3] * ia;
      const sw = o.skin ? m[j + o.skin] / 255 : 0;
      const ca = o.sup && supW ? a / Math.max(m[j] / 255, 1e-6) : 1;   // suppressed layers scale their premultiplied colour too
      if (ca !== 1) { rgba[k] += c[j] / 255 * (ca - 1); rgba[k + 1] += c[j + 1] / 255 * (ca - 1); rgba[k + 2] += c[j + 2] / 255 * (ca - 1); }
      for (let t = 0; t < 3; t++) skp[i * 3 + t] = skp[i * 3 + t] * ia + c[j + t] / 255 * ca * sw;
      skin[i] = skin[i] * ia + sw * a;
      hair[i] = hair[i] * ia + (o.hair ? m[j + o.hair] / 255 : 0) * a;
      fab[i] = fab[i] * ia + (o.fab ? m[j + o.fab] / 255 : 0) * a;
      brow[i] = brow[i] * ia;
      if (o.cover && a > cover[i]) cover[i] = a;
      if (o.brow) brow[i] = brow[i] + a * (1 - brow[i]);
      if (o.body) body[i] = a;
      if (o.bodyMax && a > body[i]) body[i] = a;
    }
  }
  const hairPart = sel.hair && L.parts.hair[sel.hair];
  if (hairPart && hairPart.B) put(hairPart.B, {hair: 1, sup: true});
  put(L.model, {skin: 1, fab: 2, body: true});
  if (sel.outfit && L.parts.outfit) put(L.parts.outfit[sel.outfit].L, {skin: 1, fab: 2, bodyMax: true});
  for (const cat of REGION) if (sel[cat]) put(L.parts[cat][sel[cat]].L, {skin: 1, hair: cat === 'facial_hair' ? 2 : 0, brow: cat === 'brows'});
  if (hairPart) put(hairPart.L, {hair: 1, skin: 2, cover: true, sup: true});
  for (const cat of OVERLAY) if (sel[cat]) put(L.parts[cat][sel[cat]].L, {cover: true});

  // finish: straight colour, then the global recolors
  const rgb = new Float32Array(N * 3), A = new Float32Array(N);
  for (let i = 0, k = 0, j = 0; i < N; i++, k += 4, j += 3) {
    const a = rgba[k + 3]; A[i] = a;
    if (a > 1e-4) for (let t = 0; t < 3; t++) rgb[j + t] = Math.min(1, Math.max(0, rgba[k + t] / a));
  }
  const recolor = (w, target, pivot) => {
    const pl = Math.max(lum(pivot), 1e-3);
    for (let i = 0, j = 0; i < N; i++, j += 3) {
      const ww = w[i]; if (ww <= 0) continue;
      const ratio = (rgb[j] * LUM[0] + rgb[j + 1] * LUM[1] + rgb[j + 2] * LUM[2]) / pl;
      for (let t = 0; t < 3; t++) {
        const out = Math.min(1, Math.max(0, Math.min(target[t] * ratio, 1)));
        rgb[j + t] = rgb[j + t] * (1 - ww) + out * ww;
      }
    }
  };
  if (opt.tone) {
    const target = hex(M.tones[opt.tone]), pivot = hex(M.pivots.skin);
    const [x0, y0, x1, y1] = M.head_bbox.map(Math.round);
    let core = new Uint8Array(N);
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
      const i = y * S + x;
      core[i] = skin[i] < 0.15 && body[i] > 0.5 && !(cover[i] > 0.3) ? 1 : 0;
    }
    const r = Math.max(1, Math.round(3 * S / 1254));
    const step = (src, erode) => {
      const out = new Uint8Array(N);
      for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
        const i = y * S + x;
        const nb = [x > 0 ? src[i - 1] : 0, x < S - 1 ? src[i + 1] : 0, y > 0 ? src[i - S] : 0, y < S - 1 ? src[i + S] : 0];
        out[i] = erode ? (src[i] && nb[0] && nb[1] && nb[2] && nb[3] ? 1 : 0) : (src[i] || nb[0] || nb[1] || nb[2] || nb[3] ? 1 : 0);
      }
      return out;
    };
    let prot = core; for (let n = 0; n < r; n++) prot = step(prot, true);
    let dil = prot; for (let n = 0; n < r; n++) dil = step(dil, false);
    const pl = Math.max(lum(pivot), 1e-3), ps = pivot[0] + pivot[1] + pivot[2];
    const weight = new Float32Array(N), bw = new Float32Array(N);
    for (let i = 0, j = 0; i < N; i++, j += 3) {
      let w = skin[i];
      if (dil[i] && !prot[i] && skin[i] > 0.02) {
        const s = Math.max(rgb[j] + rgb[j + 1] + rgb[j + 2], 1e-3);
        const ratio = (rgb[j] * LUM[0] + rgb[j + 1] * LUM[1] + rgb[j + 2] * LUM[2]) / pl;
        let d = 0; for (let t = 0; t < 3; t++) d = Math.max(d, Math.abs(rgb[j + t] / s - pivot[t] / ps));
        if (ratio >= 0.62 && d < 0.045) w = 1;
      }
      if (prot[i]) w = 0;
      w *= 1 - Math.min(1, Math.max(0, hair[i]));
      weight[i] = w; bw[i] = brow[i] * (1 - w);
    }
    const f = Math.min(1, Math.max(0.3, lum(target) / pl));
    for (let i = 0, j = 0; i < N; i++, j += 3) if (bw[i] > 0) for (let t = 0; t < 3; t++) rgb[j + t] = rgb[j + t] * (1 - bw[i]) + rgb[j + t] * f * bw[i];
    if (!SPLIT) recolor(weight, target, pivot);
    else {
      // patch 2: recolour only the skin share. f = skin coverage / pixel alpha, capped by (1 - hair) for beards painted on skin;
      // reclaimed edge-band pixels (w forced to 1) and protected pixels (w forced to 0) keep the original rules.
      for (let i = 0, j = 0; i < N; i++, j += 3) {
        const a = A[i]; if (a <= 1e-4 || weight[i] <= 0) continue;
        let f = Math.min(1, skin[i] / a), sc0, sc1, sc2;
        if (weight[i] >= 0.999 || f <= 1e-3) { f = weight[i]; sc0 = rgb[j]; sc1 = rgb[j + 1]; sc2 = rgb[j + 2]; }
        else {
          f = Math.min(f, 1 - Math.min(1, Math.max(0, hair[i])) * (f >= 0.999 ? 1 : 0));
          const sa = Math.max(skin[i], 1e-4);
          sc0 = Math.min(1, skp[j] / sa); sc1 = Math.min(1, skp[j + 1] / sa); sc2 = Math.min(1, skp[j + 2] / sa);
        }
        const ratio = (sc0 * LUM[0] + sc1 * LUM[1] + sc2 * LUM[2]) / pl, sc = [sc0, sc1, sc2];
        for (let t = 0; t < 3; t++) rgb[j + t] = Math.min(1, Math.max(0, rgb[j + t] + f * (Math.min(1, target[t] * ratio) - sc[t])));
      }
    }
  }
  if (opt.hairColor && (hairPart || sel.facial_hair)) {   // a beard takes the hair colour too
    const w = new Float32Array(N); for (let i = 0; i < N; i++) w[i] = Math.min(1, Math.max(0, hair[i]));
    recolor(w, hex(M.hair_colors[opt.hairColor] || opt.hairColor), hex((hairPart && hairPart.pivot) || M.pivots.hair));
  }
  if (opt.outfitColor) {   // tint_fabric: re-shade the (black) garment to the colour, folds kept
    const vals = [];
    for (let i = 0, j = 0; i < N; i++, j += 3) if (fab[i] > 0.5) vals.push(rgb[j] * LUM[0] + rgb[j + 1] * LUM[1] + rgb[j + 2] * LUM[2]);
    if (vals.length) {
      const v = Float32Array.from(vals).sort(), h = v.length >> 1;
      const ref = Math.max(v.length % 2 ? v[h] : (v[h - 1] + v[h]) / 2, 1e-3), target = hex(opt.outfitColor);
      for (let i = 0, j = 0; i < N; i++, j += 3) {
        const w = Math.min(1, Math.max(0, fab[i])); if (w <= 0) continue;
        const sh = Math.min(1.8, Math.max(0.35, (rgb[j] * LUM[0] + rgb[j + 1] * LUM[1] + rgb[j + 2] * LUM[2]) / ref));
        for (let t = 0; t < 3; t++) rgb[j + t] = rgb[j + t] * (1 - w) + Math.min(1, Math.max(0, target[t] * (0.25 + 0.75 * sh))) * w;
      }
    }
  }
  const out = new Float32Array(N * 4);   // premultiplied
  for (let i = 0, j = 0, k = 0; i < N; i++, j += 3, k += 4) {
    out[k] = rgb[j] * A[i]; out[k + 1] = rgb[j + 1] * A[i]; out[k + 2] = rgb[j + 2] * A[i]; out[k + 3] = A[i];
  }
  if (opt.hand) {        // z35 sign hand, already tone-matched by the engine
    const c = opt.hand.c, m = opt.hand.m;
    for (let i = 0, j = 0, k = 0; i < N; i++, j += 3, k += 4) {
      const a = m[j] / 255; if (!a) continue;
      for (let t = 0; t < 3; t++) out[k + t] = c[j + t] / 255 + out[k + t] * (1 - a);
      out[k + 3] = a + out[k + 3] * (1 - a);
    }
  }
  return out;
}
const api = {render, hex};
if (typeof module !== 'undefined') module.exports = api; else root.D9Core = api;
})(this);
