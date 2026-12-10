/* SANDBOX COPY (studio-render.candidate.js): loads S (hair-suppression) layers and passes engine options. Live file untouched.
   D9 Expressions studio renderer v2.2.0
   Loads the engine's 512 layers on demand and draws a look with the unchanged engine (d9core.js).
   Runs inside studio-worker.js, or on the page itself when a phone can't run the worker. */
(function (G) {
  'use strict';
  var N = 512 * 512;
  var hasOff = typeof OffscreenCanvas !== 'undefined';
  function mk(w, h) {
    if (hasOff) return new OffscreenCanvas(w, h);
    var c = document.createElement('canvas'); c.width = w; c.height = h; return c;
  }
  var M = null, MS = {}, base = '';   // one engine manifest per character; a look names its character in s.ch
  var pending = new Map(), ready = new Map();

  function decodeOne(url) {
    return fetch(url).then(function (r) { if (!r.ok) throw new Error('missing ' + url); return r.blob(); })
      .then(function (b) { return createImageBitmap(b, {premultiplyAlpha: 'none', colorSpaceConversion: 'none'}); })
      .then(function (bm) {   // same decode path as the engine test bench
        var c = mk(512, 512), x = c.getContext('2d', {willReadFrequently: true});
        x.drawImage(bm, 0, 0); if (bm.close) bm.close();
        var d = x.getImageData(0, 0, 512, 512).data, o = new Uint8Array(N * 3);
        for (var i = 0; i < N; i++) { o[i * 3] = d[i * 4]; o[i * 3 + 1] = d[i * 4 + 1]; o[i * 3 + 2] = d[i * 4 + 2]; }
        return o;
      });
  }
  function layer(name) {
    if (ready.has(name)) return Promise.resolve(ready.get(name));
    if (!pending.has(name)) {
      var p = Promise.all([decodeOne(base + 'L/' + name + '-c.png'), decodeOne(base + 'L/' + name + '-m.png')])
        .then(function (cm) { var l = {c: cm[0], m: cm[1]}; ready.set(name, l); pending.delete(name); return l; },
              function (e) { pending.delete(name); throw e; });
      pending.set(name, p);
    }
    return pending.get(name);
  }
  function part(cat, id) { var l = M.parts[cat] || []; for (var i = 0; i < l.length; i++) if (l[i].id === id) return l[i]; return null; }
  function handName(s) { return 'hand-' + s.hand + '-t' + (s.tone || 0); }
  // s.supMask === 'shared' selects the previous shared/suppress-all mask (S_shared) for before/after tests; default = the hat's own mask.
  function sk(p, s) { return s && s.supMask === 'shared' && p.S_shared ? p.S_shared : p.S; }
  function use(s) { M = MS[s && s.ch] || MS.woman; }
  function needs(s) {
    use(s);
    if (s.hand) return [handName(s)];
    var n = [M.model];
    for (var cat in M.parts) {
      var id = s.sel && s.sel[cat]; if (!id) continue;
      var p = part(cat, id); if (!p) continue;
      n.push(p.L); if (p.B) n.push(p.B); if (sk(p, s)) n.push(sk(p, s));
    }
    return n;
  }
  function compose(s) {
    use(s);
    var pre;
    if (s.hand) {
      var h = ready.get(handName(s)); pre = new Float32Array(N * 4);
      for (var i = 0; i < N; i++) { pre[i * 4] = h.c[i * 3] / 255; pre[i * 4 + 1] = h.c[i * 3 + 1] / 255; pre[i * 4 + 2] = h.c[i * 3 + 2] / 255; pre[i * 4 + 3] = h.m[i * 3] / 255; }
    } else {
      var Ls = {model: ready.get(M.model), parts: {}}, sel = {};
      for (var cat in M.parts) {
        Ls.parts[cat] = {};
        var id = s.sel && s.sel[cat], p = id && part(cat, id);
        if (p) { sel[cat] = id; Ls.parts[cat][id] = {L: ready.get(p.L), B: p.B ? ready.get(p.B) : null, S: sk(p, s) ? ready.get(sk(p, s)) : null, pivot: p.pivot}; }
      }
      pre = G.D9Core.render(M, Ls, sel, {tone: s.tone || null, hairColor: s.hairColor || null,
        outfitColor: sel.outfit ? (s.outfitColor || null) : null, hand: null, suppress: s.suppress, skinSplit: s.skinSplit});
    }
    var img = new ImageData(512, 512), d = img.data;   // straight alpha, as the bench draws it
    for (var k = 0, j = 0; j < N; j++, k += 4) {
      var a = pre[k + 3];
      if (a > 0) { d[k] = Math.min(255, pre[k] / a * 255); d[k + 1] = Math.min(255, pre[k + 1] / a * 255); d[k + 2] = Math.min(255, pre[k + 2] / a * 255); }
      d[k + 3] = a * 255;
    }
    return img;
  }
  function render(s) { return Promise.all(needs(s).map(layer)).then(function () { return compose(s); }); }
  function bitmap(img, crop, size) {
    if (!crop) return createImageBitmap(img);
    var c = mk(512, 512); c.getContext('2d').putImageData(img, 0, 0);
    var t = mk(size, size), x = t.getContext('2d'); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high';
    x.drawImage(c, crop[0], crop[1], crop[2], crop[3], 0, 0, size, size);
    return createImageBitmap(t);
  }
  function preload(names, lanes) {
    var q = names.filter(function (n) { return !ready.has(n); });
    var run = function () { if (!q.length) return Promise.resolve(); var n = q.shift(); return layer(n).catch(function () {}).then(run); };
    var w = []; for (var i = 0; i < (lanes || 3); i++) w.push(run());
    return Promise.all(w);
  }
  function init(m, b) {   // m: one manifest (the woman), or {woman: ..., man: ...}
    MS = m && m.model ? {woman: m} : (m || {}); M = MS.woman; base = b || '';
  }
  G.D9Render = {init: init, render: render, bitmap: bitmap, preload: preload, needs: needs, isReady: function (n) { return ready.has(n); }};
})(typeof self !== 'undefined' ? self : this);
