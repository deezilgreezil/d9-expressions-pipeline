/* D9 Expressions Sticker Studio v2.2.0
   The page: tabs, options, history, saving. Drawing happens in studio-worker.js (or on the page as a fallback). */
(function () {
  'use strict';
  var VERSION = '2.2.0';
  var $ = function (id) { return document.getElementById(id); };
  var M = null, engine = null, state = null;
  var MS = {}, CHARS = [['woman', 'Her'], ['man', 'Him']], perChar = {};   // M is the character on screen
  var history = [], hIndex = -1;
  var activeTab = 'skin';
  var thumbs = new Map(), thumbGen = 0, readyResolve;
  var readyP = new Promise(function (r) { readyResolve = r; });

  /* ---------- labels ---------- */
  var NAMES = {
    hair: {loc_updo: 'Loc updo', side_braid: 'Side braid', side_part_bob: 'Side-part bob', wash_and_go: 'Wash and go'},
    brows: {'pilot-brows': 'Classic', brows_angular: 'Angular', brows_feathered: 'Feathered', brows_flat: 'Flat', brows_soft: 'Soft', brows_straight: 'Straight'},
    eyes: {'pilot-eyes': 'Classic'},
    noses: {'pilot-nose': 'Classic', nose_broad: 'Broad', nose_button: 'Button', nose_defined: 'Defined', nose_narrow: 'Narrow', nose_upturned: 'Upturned'},
    lips: {'pilot-lips': 'Classic', lips_cupid: "Cupid's bow", lips_lower_full: 'Full lower', lips_round: 'Round', lips_thin: 'Thin'},
    outfit: {cardigan: 'Cardigan', crewneck: 'Crewneck', hoodie: 'Hoodie', varsity: 'Varsity jacket'},
    glasses: {cat_eye: 'Cat-eye', glasses: 'Classic', glasses_aviator: 'Aviator', glasses_square: 'Square', glasses_sunglasses: 'Sunglasses'},
    earrings: {earrings: 'Classic', earrings_creole: 'Creole hoops', earrings_diamond: 'Diamond', earrings_drop: 'Drop', earrings_pearl: 'Pearl'},
    necklaces: {necklace: 'Classic', necklace_chain: 'Chain', necklace_pearl: 'Pearls', necklace_pendant: 'Pendant', necklace_silver: 'Silver'}
  };
  var MAN_NAMES = {
    brows: {'pilot-brows': 'Classic', brows_angled: 'Angled', brows_arched: 'Arched', brows_dense: 'Full', brows_flat: 'Flat', brows_soft: 'Soft'},
    glasses: {wire: 'Wire', square: 'Square', aviator: 'Aviator', sunglasses: 'Sunglasses', round: 'Round'},
    earrings: {stud: 'Stud', pearl: 'Pearl', diamond: 'Diamond', hoop: 'Hoop', drop: 'Drop'},
    headwear: {beanie: 'Beanie', cap: 'Cap', fedora: 'Fedora', bucket: 'Bucket hat', beret: 'Beret', flatcap: 'Flat cap'},
    expr: {smile: 'Smile', wink: 'Wink', blink: 'Blink', laugh: 'Laugh', kiss: 'Kiss'},
    eyes: {'pilot-eyes': 'Classic', eyes_down: 'Downturned', eyes_hooded: 'Hooded', eyes_round: 'Round', eyes_wide: 'Wide'},
    noses: {'pilot-nose': 'Classic', nose_button: 'Button', nose_narrow: 'Narrow', nose_sharp: 'Sharp', nose_up: 'Upturned', nose_wide: 'Wide'},
    lips: {'pilot-lips': 'Classic', lips_cupid: "Cupid's bow", lips_full: 'Full', lips_thin: 'Thin', lips_wide: 'Wide'},
    hair: {afro: 'Afro', braid_back: 'Braids back', buzz: 'Buzz cut', cornrows: 'Cornrows', curly_top: 'Curly top', fade_waves: 'Waves',
      high_top: 'High top', lineup: 'Line-up', loc_bun: 'Loc bun', long_locs: 'Long locs', short_twists: 'Twists', taper: 'Taper'},
    facial_hair: {stubble: 'Stubble', mustache: 'Moustache', goatee: 'Goatee', full_beard: 'Full beard'},
    outfit: {blazer: 'Blazer', cardigan: 'Cardigan', crewneck: 'Crewneck', hoodie: 'Hoodie'},
    necklaces: {chain: 'Gold chain', cuban: 'Cuban link', pearl_chain: 'Pearl', pendant: 'Pendant', silver: 'Silver chain'}
  };
  var ORGS = {aka: 'Alpha Kappa Alpha', apa: 'Alpha Phi Alpha', dst: 'Delta Sigma Theta', ipt: 'Iota Phi Theta', kap: 'Kappa Alpha Psi',
    opp: 'Omega Psi Phi', pbs: 'Phi Beta Sigma', sgr: 'Sigma Gamma Rho', zpb: 'Zeta Phi Beta'};
  var OUTFIT_COLORS = [['Pink', '#f4a6c6'], ['Apple green', '#2e8b3d'], ['Crimson', '#9e1b32'], ['Cream', '#f3e6c4'], ['Royal blue', '#1f45a8'],
    ['Royal purple', '#5b2a86'], ['Old gold', '#c9a227'], ['White', '#f7f7f7'], ['Charcoal brown', '#4a3a30']];
  var BACKDROPS = [['none', 'Clear', null], ['ivory', 'Ivory', '#f5eee2'], ['champagne', 'Champagne', '#dcc08a'], ['stone', 'Stone', '#b9b1a6'], ['ink', 'Ink', '#1b1714']];
  var CROPS = {hair: [66, 0, 380, 380], brows: [196, 132, 120, 120], eyes: [196, 146, 120, 120], noses: [206, 186, 100, 100],
    lips: [206, 216, 100, 100], glasses: [166, 100, 180, 180], earrings: [136, 120, 240, 240], necklaces: [136, 240, 240, 240],
    outfit: [76, 172, 340, 340], hand: [0, 0, 512, 512],
    headwear: [96, 0, 320, 320], expr: [166, 96, 180, 180], ch: [96, 30, 320, 320], facial_hair: [166, 160, 180, 180]};
  function pretty(id) { var s = String(id).replace(/^pilot-.*/, 'classic').replace(/_/g, ' '); return s.charAt(0).toUpperCase() + s.slice(1); }
  function label(cat, id) { var n = M && M.character === 'man' ? MAN_NAMES : NAMES; return (n[cat] && n[cat][id]) || pretty(id); }

  var ICONS = {
    skin: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
    hair: '<path d="M5 14c0-6 3-10 7-10s7 4 7 10"/><path d="M5 14c0 3 1 5 3 6M19 14c0 3-1 5-3 6"/><circle cx="12" cy="12" r="3.5"/>',
    face: '<circle cx="12" cy="12" r="9"/><path d="M8.5 10h.01M15.5 10h.01M8.5 15c1 1.2 2.2 1.8 3.5 1.8s2.5-.6 3.5-1.8"/>',
    outfit: '<path d="M8 3l4 3 4-3 5 4-3 4-2-1v11H8V10l-2 1-3-4z"/>',
    shoes: '<path d="M3 16c0-3 1-6 2-8h4l1 3c2 2 6 3 9 3 1 0 2 1 2 2v2H3z"/>',
    extras: '<circle cx="7" cy="14" r="3.5"/><circle cx="17" cy="14" r="3.5"/><path d="M10.5 14h3M3.5 14L2 9M20.5 14L22 9"/>',
    letters: '<path d="M4 20L9 4l5 16M6 14h6M15 4h5M17.5 4v16"/>',
    poses: '<path d="M8 13V5a1.5 1.5 0 013 0v6M11 11V4a1.5 1.5 0 013 0v7M14 11V6a1.5 1.5 0 013 0v8c0 4-3 7-6.5 7S5 18 5 15v-3a1.5 1.5 0 013 0"/>',
    backdrop: '<rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="12" cy="12" r="5"/>'
  };
  function icon(name) { return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' + ICONS[name] + '</svg>'; }

  /* ---------- state ---------- */
  function charOf(s) { return s && MS[s.ch] ? s.ch : 'woman'; }
  function isExpr(p) { return !!p.expr; }
  function defaults(ch) {
    ch = MS[ch] ? ch : (state ? state.ch : 'woman'); var M = MS[ch];
    var first = function (cat, pref) { var l = M.parts[cat] || []; for (var i = 0; i < l.length; i++) if (l[i].id === pref) return pref; return l[0] && l[0].id; };
    return {sel: {brows: first('brows', 'pilot-brows'), noses: first('noses', 'pilot-nose'), lips: first('lips', 'pilot-lips'),
      eyes: first('eyes', 'pilot-eyes'), hair: first('hair', ch === 'man' ? 'taper' : 'wash_and_go')}, tone: 0, hairColor: null, outfitColor: null,
      hand: null, backdrop: 'none', edge: false, ch: ch, expr: null};
  }
  function clone(s) { return JSON.parse(JSON.stringify(s)); }
  function same(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
  function clean(s) {   // keep only what this build of the art supports
    var ch = charOf(s), M = MS[ch];
    var d = defaults(ch); if (!s || typeof s !== 'object') return d;
    var out = clone(d); out.sel = {};
    var sel = s.sel || {};
    for (var cat in M.parts) {
      var id = sel[cat];
      if (id && M.parts[cat].some(function (p) { return p.id === id && !isExpr(p); })) out.sel[cat] = id;
    }
    out.expr = s.expr && M.expressions && M.expressions[s.expr] ? s.expr : null;
    ['brows', 'noses', 'lips', 'eyes'].forEach(function (c) { if (!out.sel[c]) out.sel[c] = d.sel[c]; });
    out.tone = M.tones[s.tone] || s.tone === 0 ? +s.tone || 0 : 0;
    out.hairColor = s.hairColor && M.hair_colors[s.hairColor] ? s.hairColor : null;
    out.outfitColor = typeof s.outfitColor === 'string' && /^#[0-9a-f]{6}$/i.test(s.outfitColor) ? s.outfitColor : null;
    out.hand = s.hand && M.hands.indexOf(s.hand) > -1 ? s.hand : null;
    out.backdrop = BACKDROPS.some(function (b) { return b[0] === s.backdrop; }) ? s.backdrop : 'none';
    out.edge = !!s.edge;
    return out;
  }
  function renderKey(s) { return JSON.stringify({ch: s.ch, sel: s.sel, expr: s.expr || null, tone: s.tone, hairColor: s.hairColor, outfitColor: s.sel.outfit ? s.outfitColor : null, hand: s.hand}); }
  function drawState(s) {   // what the engine draws: an expression swaps in its own brows, eyes and lips
    var d = clone(s), e = s.expr && MS[charOf(s)].expressions;
    if (e && e[s.expr]) for (var cat in e[s.expr]) d.sel[cat] = 'expr-' + s.expr;
    delete d.expr; return d;
  }
  function useChar(ch) {
    if (M === MS[ch]) return false;
    M = MS[ch]; GROUPS = groups(); return true;
  }

  function commit(next, opts) {
    next = clean(next);
    if (same(next, state)) return;
    var prevKey = renderKey(state);
    state = next;
    history = history.slice(0, hIndex + 1); history.push(clone(state));
    if (history.length > 60) history.shift();
    hIndex = history.length - 1;
    if (useChar(state.ch)) opts = {rebuild: true};
    afterChange(prevKey !== renderKey(state), opts);
  }
  function jump(to) {
    if (to < 0 || to >= history.length) return;
    var prevKey = renderKey(state);
    hIndex = to; state = clone(history[hIndex]); useChar(state.ch);
    afterChange(prevKey !== renderKey(state), {rebuild: true});
  }
  function afterChange(redraw, opts) {
    perChar[state.ch] = {sel: clone(state.sel), expr: state.expr, hairColor: state.hairColor, outfitColor: state.outfitColor};
    try { localStorage.setItem('d9x.look', JSON.stringify(state)); localStorage.setItem('d9x.chars', JSON.stringify(perChar)); } catch (e) {}
    syncPressed();
    if (opts && opts.rebuild) buildOptions();
    updateTools();
    paintStage();
    if (redraw) { drawMain(); scheduleThumbs(); }
    document.dispatchEvent(new CustomEvent('d9:change', {detail: clone(state)}));
  }

  /* ---------- option groups ---------- */
  function groups() {
    var G = [];
    if (MS.man) G.push({key: 'ch', tab: 'skin', title: 'Character', type: 'thumb', crop: CROPS.ch,
      options: CHARS.filter(function (c) { return MS[c[0]]; }).map(function (c) { return {v: c[0], label: c[1]}; }),
      get: function (s) { return s.ch; },
      set: function (s, v) {
        if (s.ch === v) return;
        var keep = perChar[v] || {}, d = defaults(v);
        s.ch = v; s.sel = keep.sel ? clone(keep.sel) : d.sel; s.expr = keep.expr || null; s.hand = null;
        s.hairColor = keep.hairColor || null; s.outfitColor = keep.outfitColor || null;
      }});
    var toneOrder = [1, 2, 3, 0, 4, 5, 6].filter(function (t) { return t === 0 || M.tones[t]; });
    G.push({key: 'tone', tab: 'skin', title: 'Skin shade', type: 'swatch',
      options: toneOrder.map(function (t, i) { return {v: t, label: 'Shade ' + (i + 1), color: t ? M.tones[t] : M.pivots.skin}; }),
      get: function (s) { return s.tone; }, set: function (s, v) { s.tone = v; }});
    var partGroup = function (cat, tab, title, none, noneLabel) {
      if (!M.parts[cat]) return;
      var list = M.parts[cat].filter(function (p) { return !isExpr(p); }).sort(function (a, b) { return (/^pilot-/.test(b.id) ? 1 : 0) - (/^pilot-/.test(a.id) ? 1 : 0); });
      var opts = (none ? [{v: null, label: noneLabel || 'None'}] : []).concat(list.map(function (p) { return {v: p.id, label: label(cat, p.id)}; }));
      G.push({key: cat, tab: tab, title: title, type: 'thumb', crop: CROPS[cat], options: opts,
        get: function (s) { return s.sel[cat] || null; },
        set: function (s, v) { if (v === null) delete s.sel[cat]; else s.sel[cat] = v; s.hand = null; }});
    };
    partGroup('hair', 'hair', 'Hairstyle', true);
    partGroup('facial_hair', 'hair', 'Facial hair', true);
    if (M.parts.hair) G.push({key: 'hairColor', tab: 'hair', title: 'Hair colour', type: 'swatch',
      options: [{v: null, label: 'Natural', color: M.pivots.hair}].concat(Object.keys(M.hair_colors).map(function (k) { return {v: k, label: pretty(k), color: M.hair_colors[k]}; })),
      get: function (s) { return s.hairColor; }, set: function (s, v) { s.hairColor = v; s.hand = null; },
      disabled: function (s) { return !s.sel.hair && !s.sel.facial_hair; },
      disabledNote: M.parts.facial_hair ? 'Pick a hairstyle or facial hair to colour it.' : 'Pick a hairstyle to colour it.'});
    if (M.expressions) G.push({key: 'expr', tab: 'face', title: 'Expression', type: 'thumb', crop: CROPS.expr,
      options: [{v: null, label: 'None'}].concat(Object.keys(M.expressions).map(function (k) { return {v: k, label: label('expr', k)}; })),
      get: function (s) { return s.expr || null; }, set: function (s, v) { s.expr = v; s.hand = null; }});
    partGroup('brows', 'face', 'Brows'); partGroup('eyes', 'face', 'Eyes'); partGroup('noses', 'face', 'Nose'); partGroup('lips', 'face', 'Lips');
    G.forEach(function (g) {
      if (['brows', 'eyes', 'lips'].indexOf(g.key) < 0 || !M.expressions) return;
      g.disabled = function (s) { return !!s.expr; };
      g.disabledNote = 'The expression sets the brows, eyes and lips. Choose None under Expression to change them.';
    });
    var him = M.character === 'man';
    partGroup('outfit', 'outfit', 'Top', true, him ? 'Jacket' : 'Blazer');
    if (M.parts.outfit) G.push({key: 'outfitColor', tab: 'outfit', title: 'Top colour', type: 'swatch', picker: true,
      options: [{v: null, label: 'Original', color: null}].concat(OUTFIT_COLORS.map(function (c) { return {v: c[1], label: c[0], color: c[1]}; })),
      get: function (s) { return s.outfitColor; }, set: function (s, v) { s.outfitColor = v; s.hand = null; },
      disabled: function (s) { return !s.sel.outfit; }, disabledNote: him ? 'His jacket keeps its colour. Pick a top to colour it.' : 'The blazer keeps its colour. Pick another top to colour it.'});
    partGroup('glasses', 'extras', 'Glasses', true); partGroup('earrings', 'extras', 'Earrings', true); partGroup('necklaces', 'extras', 'Necklace', true);
    partGroup('headwear', 'extras', 'Hat', true);
    G.push({key: 'hand', tab: 'poses', title: 'Hand signs', type: 'thumb', crop: CROPS.hand, wide: true,
      options: [{v: null, label: 'None'}].concat(M.hands.map(function (h) { return {v: h, label: ORGS[h] || h.toUpperCase()}; })),
      get: function (s) { return s.hand; }, set: function (s, v) { s.hand = v; },
      note: 'A hand sign is its own sticker, shown in your skin shade.'});
    G.push({key: 'backdrop', tab: 'backdrop', title: 'Backdrop', type: 'swatch',
      options: BACKDROPS.map(function (b) { return {v: b[0], label: b[1], color: b[2]}; }),
      get: function (s) { return s.backdrop; }, set: function (s, v) { s.backdrop = v; }});
    G.push({key: 'edge', tab: 'backdrop', title: 'Sticker edge', type: 'chip',
      options: [{v: false, label: 'No edge'}, {v: true, label: 'White edge'}],
      get: function (s) { return s.edge; }, set: function (s, v) { s.edge = v; }});
    return G;
  }
  var GROUPS = [];
  var TABS = [
    {id: 'skin', label: 'Skin'},
    {id: 'hair', label: 'Hair'},
    {id: 'face', label: 'Face', soon: {woman: 'Smiles, winks and other expressions for her are coming soon.'}},
    {id: 'outfit', label: 'Outfit'},
    {id: 'shoes', label: 'Shoes', only: 'Full-body characters are on the way, and shoes come with them.'},
    {id: 'extras', label: 'Accessories'},
    {id: 'letters', label: 'Letters', only: 'Greek letters for all nine organizations are coming soon.'},
    {id: 'poses', label: 'Poses', soon: 'More poses and gestures are coming soon.'},
    {id: 'backdrop', label: 'Backdrop'}
  ];

  /* ---------- building the panel ---------- */
  function buildTabs() {
    var nav = $('tabs'); nav.textContent = '';
    TABS.forEach(function (t) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'tab'; b.id = 'tab-' + t.id;
      b.setAttribute('role', 'tab'); b.setAttribute('aria-controls', 'options'); b.dataset.tab = t.id;
      b.innerHTML = icon(t.id) + '<span>' + t.label + '</span>' + (t.only ? '<em>Soon</em>' : '');
      b.addEventListener('click', function () { openTab(t.id, true); });
      nav.appendChild(b);
    });
  }
  function openTab(id, user) {
    if (!TABS.some(function (t) { return t.id === id; })) return;
    activeTab = id;
    var tabs = document.querySelectorAll('.tab');
    for (var i = 0; i < tabs.length; i++) {
      var on = tabs[i].dataset.tab === id;
      tabs[i].setAttribute('aria-selected', String(on)); tabs[i].tabIndex = on ? 0 : -1;
      if (on && user && tabs[i].scrollIntoView) { try { tabs[i].scrollIntoView({block: 'nearest', inline: 'nearest'}); } catch (e) {} }
    }
    if (user) document.body.classList.remove('collapsed');
    buildOptions();
  }
  function buildOptions() {
    var box = $('options'); box.textContent = '';
    box.setAttribute('aria-labelledby', 'tab-' + activeTab);
    var tab = TABS.filter(function (t) { return t.id === activeTab; })[0];
    var mine = GROUPS.filter(function (g) { return g.tab === activeTab; });
    var only = tab.only || (!mine.length && tab.empty);
    if (only) {
      var soon = document.createElement('div'); soon.className = 'soon';
      soon.innerHTML = '<div class="soon-mark">' + icon(tab.id) + '</div><h3>Coming soon</h3><p></p>';
      soon.querySelector('p').textContent = only;
      box.appendChild(soon); return;
    }
    mine.forEach(function (g) { box.appendChild(buildGroup(g)); });
    var sn = tab.soon && (typeof tab.soon === 'string' ? tab.soon : tab.soon[state.ch]);
    if (sn) { var n = document.createElement('p'); n.className = 'note soon-note'; n.textContent = sn; box.appendChild(n); }
    scheduleThumbs();
  }
  function buildGroup(g) {
    var sec = document.createElement('section'); sec.className = 'group'; sec.dataset.key = g.key;
    var h = document.createElement('h3'); h.textContent = g.title; sec.appendChild(h);
    var row = document.createElement('div'); row.className = 'opts ' + g.type + (g.wide ? ' wide' : ''); row.setAttribute('role', 'group'); row.setAttribute('aria-label', g.title);
    sec.appendChild(row);
    var off = g.disabled && g.disabled(state);
    g.options.forEach(function (o) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'opt'; b.dataset.key = g.key; b.dataset.v = JSON.stringify(o.v);
      b.setAttribute('aria-pressed', String(g.get(state) === o.v)); b.setAttribute('aria-label', o.label);
      if (off && o.v !== null) b.disabled = true;
      if (g.type === 'swatch') {
        b.className += ' sw'; b.title = o.label;
        b.style.setProperty('--c', o.color || 'conic-gradient(from 30deg,#2a211d,#7a5136,#d8c3a5,#2a211d)');
        if (!o.color) b.classList.add('none');
      } else if (g.type === 'thumb') {
        b.className += ' th';
        var art = document.createElement('span'); art.className = 'art';
        if (o.v === null) { art.classList.add('empty'); art.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'; }
        else { var c = document.createElement('canvas'); c.width = c.height = 144; art.appendChild(c); art.classList.add('wait'); }
        var t = document.createElement('span'); t.className = 'lab'; t.textContent = o.label;
        b.appendChild(art); b.appendChild(t);
      } else { b.className += ' chip'; b.textContent = o.label; }
      b.addEventListener('click', function () { choose(g.key, o.v, b); });
      row.appendChild(b);
    });
    if (g.picker) {
      var pk = document.createElement('input'); pk.type = 'color'; pk.className = 'picker'; pk.value = state.outfitColor || '#9e1b32';
      pk.title = 'Any colour'; pk.setAttribute('aria-label', 'Pick any top colour'); if (off) pk.disabled = true;
      pk.addEventListener('input', function () { previewColor(pk.value); });
      pk.addEventListener('change', function () { choose('outfitColor', pk.value); });
      row.appendChild(pk);
    }
    if (off && g.disabledNote) { var dn = document.createElement('p'); dn.className = 'note'; dn.textContent = g.disabledNote; sec.appendChild(dn); }
    if (g.note) { var nn = document.createElement('p'); nn.className = 'note'; nn.textContent = g.note; sec.appendChild(nn); }
    return sec;
  }
  function groupBy(key) { for (var i = 0; i < GROUPS.length; i++) if (GROUPS[i].key === key) return GROUPS[i]; return null; }
  function choose(key, v, btn) {
    var g = groupBy(key); if (!g) return;
    if (btn) {   // instant feedback on the tapped button, before anything else runs
      var sibs = btn.parentNode.querySelectorAll('.opt');
      for (var i = 0; i < sibs.length; i++) sibs[i].setAttribute('aria-pressed', String(sibs[i] === btn));
    }
    var next = clone(state); g.set(next, v);
    commit(next, {rebuild: key === 'hair' || key === 'facial_hair' || key === 'outfit' || key === 'expr' || key === 'ch'});
  }
  function syncPressed() {
    var bs = document.querySelectorAll('.opt');
    for (var i = 0; i < bs.length; i++) {
      var g = groupBy(bs[i].dataset.key); if (!g) continue;
      bs[i].setAttribute('aria-pressed', String(JSON.stringify(g.get(state)) === bs[i].dataset.v));
    }
  }

  /* ---------- drawing ---------- */
  var mainBusy = false, mainNext = false, firstDraw = true;
  function drawMain() {
    if (mainBusy) { mainNext = true; return; }
    mainBusy = true; mainNext = false;
    var s = clone(state);
    $('stage').classList.add('busy');
    engine.render({kind: 'main', state: drawState(s)}).then(function (r) {
      var c = $('sticker'), x = c.getContext('2d');
      x.clearRect(0, 0, 512, 512); x.drawImage(r.bm, 0, 0); if (r.bm.close) r.bm.close();
      lastSticker = renderKey(s);
      paintEdge();
      if (firstDraw) { firstDraw = false; $('stage').classList.remove('loading'); readyResolve(); }
      $('handBanner').hidden = !s.hand;
    }, function (e) {
      $('loadMsg').textContent = 'Some art didn’t load. Check your connection and reload the page.';
      console.warn('D9 render', e);
    }).then(function () {
      mainBusy = false; $('stage').classList.remove('busy');
      if (mainNext) drawMain();
    });
  }
  var lastSticker = null;
  function previewColor(hex) {   // live drag of the colour picker: draw, but don't add history yet
    var s = clone(state); s.outfitColor = hex; s.hand = null;
    engine.render({kind: 'main', state: drawState(s)}).then(function (r) { var x = $('sticker').getContext('2d'); x.clearRect(0, 0, 512, 512); x.drawImage(r.bm, 0, 0); paintEdge(); }, function () {});
  }
  function paintStage() {
    var bd = BACKDROPS.filter(function (b) { return b[0] === state.backdrop; })[0];
    $('backdrop').style.background = bd && bd[2] ? bd[2] : 'transparent';
    $('backdrop').hidden = !(bd && bd[2]);
  }
  function edgeCanvas(src, px) {   // white die-cut edge from the sticker's own outline
    var sil = document.createElement('canvas'); sil.width = sil.height = 512;
    var sx = sil.getContext('2d'); sx.drawImage(src, 0, 0); sx.globalCompositeOperation = 'source-in'; sx.fillStyle = '#fff'; sx.fillRect(0, 0, 512, 512);
    var out = document.createElement('canvas'); out.width = out.height = 512; var ox = out.getContext('2d');
    for (var a = 0; a < 24; a++) { var t = a / 24 * Math.PI * 2; ox.drawImage(sil, Math.cos(t) * px, Math.sin(t) * px); }
    ox.drawImage(sil, 0, 0);
    return out;
  }
  function paintEdge() {
    var e = $('edge'), x = e.getContext('2d'); x.clearRect(0, 0, 512, 512);
    if (state.edge) x.drawImage(edgeCanvas($('sticker'), 9), 0, 0);
  }

  /* ---------- thumbnails ---------- */
  var thumbTimer = 0;
  function scheduleThumbs() { clearTimeout(thumbTimer); thumbTimer = setTimeout(makeThumbs, 120); }
  function makeThumbs() {
    if (!engine) return;
    thumbGen++; engine.gen(thumbGen);
    var gen = thumbGen;
    GROUPS.filter(function (g) { return g.tab === activeTab && g.type === 'thumb'; }).forEach(function (g) {
      g.options.forEach(function (o) {
        if (o.v === null) return;
        var s = clone(state); g.set(s, o.v);
        if (g.key !== 'hand') s.hand = null;
        var key = g.key + '|' + renderKey(clean(s));
        var btn = document.querySelector('.opt[data-key="' + g.key + '"][data-v=\'' + JSON.stringify(o.v) + '\']');
        if (!btn) return;
        var cv = btn.querySelector('canvas');
        if (thumbs.has(key)) { paintThumb(cv, thumbs.get(key)); return; }
        engine.render({kind: 'thumb', gen: gen, state: drawState(clean(s)), crop: g.crop, size: 144}).then(function (r) {
          var keep = document.createElement('canvas'); keep.width = keep.height = 144; keep.getContext('2d').drawImage(r.bm, 0, 0);
          if (r.bm.close) r.bm.close();
          if (thumbs.size > 400) thumbs.clear();
          thumbs.set(key, keep);
          if (cv && cv.isConnected) paintThumb(cv, keep);
        }, function () {});
      });
    });
  }
  function paintThumb(cv, src) { if (!cv) return; var x = cv.getContext('2d'); x.clearRect(0, 0, 144, 144); x.drawImage(src, 0, 0); cv.parentNode.classList.remove('wait'); }

  /* ---------- tools ---------- */
  function updateTools() {
    $('undo').disabled = hIndex <= 0; $('redo').disabled = hIndex >= history.length - 1;
  }
  function randomLook() {
    var pick = function (a) { return a[Math.floor(Math.random() * a.length)]; };
    var s = clone(state); s.sel = {}; s.hand = null;
    s.expr = M.expressions && Math.random() < 0.5 ? pick(Object.keys(M.expressions)) : null;
    for (var cat in M.parts) {
      var ids = M.parts[cat].filter(function (p) { return !isExpr(p); }).map(function (p) { return p.id; });
      var optional = ['hair', 'facial_hair', 'outfit', 'glasses', 'earrings', 'necklaces', 'headwear'].indexOf(cat) > -1;
      if (optional && Math.random() < (cat === 'hair' ? 0.1 : cat === 'headwear' ? 0.6 : cat === 'facial_hair' ? 0.5 : 0.4)) continue;
      s.sel[cat] = pick(ids);
    }
    s.tone = pick([0, 1, 2, 3, 4, 5, 6].filter(function (t) { return t === 0 || M.tones[t]; }));
    s.hairColor = pick([null].concat(Object.keys(M.hair_colors)));
    s.outfitColor = pick([null, null].concat(OUTFIT_COLORS.map(function (c) { return c[1]; })));
    commit(s, {rebuild: true});
  }

  /* ---------- export ---------- */
  function stickerCanvas(size) {
    size = size || 512;
    var c = document.createElement('canvas'); c.width = c.height = size; var x = c.getContext('2d');
    var bd = BACKDROPS.filter(function (b) { return b[0] === state.backdrop; })[0];
    if (bd && bd[2]) { x.fillStyle = bd[2]; x.beginPath(); x.arc(size / 2, size / 2, size / 2, 0, Math.PI * 2); x.fill(); }
    if (state.edge) x.drawImage(edgeCanvas($('sticker'), 9), 0, 0, size, size);
    x.drawImage($('sticker'), 0, 0, size, size);
    return c;
  }
  function fileName() { var d = new Date(), p = function (n) { return String(n).padStart(2, '0'); };
    return 'd9-sticker-' + d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + '-' + p(d.getHours()) + p(d.getMinutes()) + '.png'; }
  function toBlob(c) { return new Promise(function (res) { c.toBlob(res, 'image/png'); }); }
  var exportBlob = null, exportUrl = null;
  function openSave() {
    readyP.then(function () {
      var c = stickerCanvas(512);
      ['prevLight', 'prevDark'].forEach(function (id) { var p = $(id), x = p.getContext('2d'); x.clearRect(0, 0, p.width, p.height); x.drawImage(c, 0, 0, p.width, p.height); });
      exportBlob = null; $('saveMsg').textContent = '';
      toBlob(c).then(function (b) {
        exportBlob = b; if (exportUrl) URL.revokeObjectURL(exportUrl); exportUrl = URL.createObjectURL(b);
        var a = $('dlBtn'); a.href = exportUrl; a.download = fileName();
      });
      var canShare = false;
      try { canShare = !!(navigator.canShare && navigator.canShare({files: [new File([new Blob(['x'])], 'x.png', {type: 'image/png'})]})); } catch (e) {}
      $('shareBtn').hidden = !canShare;
      openSheet('saveSheet');
    });
  }
  function share() {
    if (!exportBlob) return;
    var f = new File([exportBlob], fileName(), {type: 'image/png'});
    navigator.share({files: [f], title: 'My D9 sticker'}).catch(function () {});
  }

  /* ---------- my stickers ---------- */
  function savedList() { try { return JSON.parse(localStorage.getItem('d9x.saved') || '[]'); } catch (e) { return []; } }
  function saveToLibrary() {
    var c = stickerCanvas(160), list = savedList();
    list.unshift({id: Date.now().toString(36), at: new Date().toISOString(), state: clone(state), thumb: c.toDataURL('image/png')});
    list = list.slice(0, 30);
    try { localStorage.setItem('d9x.saved', JSON.stringify(list)); $('saveMsg').textContent = 'Saved to My stickers on this device.'; }
    catch (e) { $('saveMsg').textContent = 'This browser is out of room for saved stickers. Delete a few in My stickers and try again.'; }
    updateLibCount();
  }
  function updateLibCount() { var n = savedList().length; $('libCount').textContent = n ? String(n) : ''; $('libCount').hidden = !n; }
  function openLibrary() {
    var grid = $('libGrid'), list = savedList(); grid.textContent = '';
    $('libEmpty').hidden = list.length > 0;
    list.forEach(function (it) {
      var cell = document.createElement('div'); cell.className = 'lib-item';
      var open = document.createElement('button'); open.type = 'button'; open.className = 'lib-open';
      open.setAttribute('aria-label', 'Open sticker saved ' + new Date(it.at).toLocaleString());
      var img = new Image(); img.alt = ''; img.src = it.thumb; open.appendChild(img);
      open.addEventListener('click', function () { commit(it.state, {rebuild: true}); closeSheet('libSheet'); });
      var del = document.createElement('button'); del.type = 'button'; del.className = 'lib-del'; del.setAttribute('aria-label', 'Delete this saved sticker'); del.textContent = '×';
      del.addEventListener('click', function () {
        var l = savedList().filter(function (x) { return x.id !== it.id; });
        try { localStorage.setItem('d9x.saved', JSON.stringify(l)); } catch (e) {}
        updateLibCount(); openLibrary();
      });
      cell.appendChild(open); cell.appendChild(del); grid.appendChild(cell);
    });
    openSheet('libSheet');
  }

  /* ---------- sheets ---------- */
  var lastFocus = null;
  function openSheet(id) { lastFocus = document.activeElement; var s = $(id); s.hidden = false; document.body.classList.add('sheet-open'); var f = s.querySelector('.sheet-close'); if (f) f.focus(); }
  function closeSheet(id) { $(id).hidden = true; if (!document.querySelector('.sheet:not([hidden])')) document.body.classList.remove('sheet-open'); if (lastFocus && lastFocus.focus) lastFocus.focus(); }

  /* ---------- engine: worker first, page fallback ---------- */
  function workerEngine() {
    return new Promise(function (resolve, reject) {
      if (typeof Worker === 'undefined' || typeof OffscreenCanvas === 'undefined') return reject(new Error('no worker'));
      try { if (!new OffscreenCanvas(1, 1).getContext('2d')) return reject(new Error('no offscreen 2d')); } catch (e) { return reject(e); }
      var w; try { w = new Worker('studio-worker.js?v=' + VERSION); } catch (e) { return reject(e); }
      var seq = 0, waits = new Map(), done = false;
      var timer = setTimeout(function () { if (!done) { done = true; w.terminate(); reject(new Error('worker timeout')); } }, 8000);
      w.onerror = function (e) { if (!done) { done = true; clearTimeout(timer); reject(e); } };
      w.onmessage = function (e) {
        var m = e.data;
        if (m.type === 'hello') { if (!done) { done = true; clearTimeout(timer); resolve(api); } return; }
        var p = waits.get(m.id); if (!p) return; waits.delete(m.id);
        if (m.error) p.reject(new Error(m.error)); else p.resolve(m);
      };
      var api = {
        mode: 'worker',
        render: function (job) { return new Promise(function (res, rej) { job.id = ++seq; waits.set(job.id, {resolve: res, reject: rej}); w.postMessage(job); }); },
        gen: function (g) { w.postMessage({type: 'gen', gen: g}); },
        preload: function (names, lanes) { w.postMessage({type: 'preload', names: names, lanes: lanes}); }
      };
      w.postMessage({type: 'init', M: MS});
    });
  }
  function loadScript(src) { return new Promise(function (res, rej) { var s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s); }); }
  function pageEngine() {
    return loadScript('d9core.js?v=' + VERSION).then(function () { return loadScript('studio-render.js?v=' + VERSION); }).then(function () {
      D9Render.init(MS, '');
      var q = Promise.resolve(), gen = 0;
      return {
        mode: 'page',
        render: function (job) {   // one at a time, and after the browser has painted the tap
          var run = function () {
            if (job.kind === 'thumb' && job.gen !== gen) return Promise.reject(new Error('stale'));
            return new Promise(function (r) { requestAnimationFrame(function () { setTimeout(r, 0); }); })
              .then(function () { return D9Render.render(job.state); })
              .then(function (img) { return D9Render.bitmap(img, job.crop, job.size); })
              .then(function (bm) { return {bm: bm}; });
          };
          var p = q.then(run, run); q = p.catch(function () {}); return p;
        },
        gen: function (g) { gen = g; },
        preload: function (names, lanes) { D9Render.preload(names, lanes); }
      };
    });
  }
  function preloadList() {
    var first = [], rest = [];
    var add = function (list, n) { if (n && list.indexOf(n) < 0) list.push(n); };
    var cur = drawState(state);
    [state.ch].concat(Object.keys(MS).filter(function (c) { return c !== state.ch; })).forEach(function (ch) {
      var m = MS[ch]; add(ch === state.ch ? first : rest, m.model);
      for (var cat in m.parts) m.parts[cat].forEach(function (p) {
        var on = ch === state.ch && cur.sel[cat] === p.id;
        add(on ? first : rest, p.L); if (p.B) add(on ? first : rest, p.B);
      });
    });
    return first.concat(rest);   // hand signs load only when someone opens Poses
  }

  /* ---------- start ---------- */
  function wire() {
    $('undo').addEventListener('click', function () { jump(hIndex - 1); });
    $('redo').addEventListener('click', function () { jump(hIndex + 1); });
    $('shuffle').addEventListener('click', randomLook);
    $('reset').addEventListener('click', function () { commit(defaults(state.ch), {rebuild: true}); });
    $('saveBtn').addEventListener('click', openSave);
    $('libBtn').addEventListener('click', openLibrary);
    $('shareBtn').addEventListener('click', share);
    $('keepBtn').addEventListener('click', saveToLibrary);
    $('backToChar').addEventListener('click', function () { choose('hand', null); });
    $('grip').addEventListener('click', function () {
      var c = document.body.classList.toggle('collapsed'); $('grip').setAttribute('aria-expanded', String(!c));
      $('grip').querySelector('span').textContent = c ? 'Show options' : 'Hide options';
    });
    var surf = document.querySelectorAll('.surface [data-surface]');
    for (var i = 0; i < surf.length; i++) surf[i].addEventListener('click', function () {
      $('stage').dataset.surface = this.dataset.surface;
      for (var j = 0; j < surf.length; j++) surf[j].setAttribute('aria-pressed', String(surf[j] === this));
    });
    var closers = document.querySelectorAll('[data-close]');
    for (var k = 0; k < closers.length; k++) closers[k].addEventListener('click', function () { closeSheet(this.dataset.close); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { var open = document.querySelector('.sheet:not([hidden])'); if (open) closeSheet(open.id); }
      var mod = e.metaKey || e.ctrlKey; if (!mod || /input|textarea/i.test((e.target || {}).tagName || '')) return;
      if (e.key.toLowerCase() === 'z') { e.preventDefault(); if (e.shiftKey) jump(hIndex + 1); else jump(hIndex - 1); }
      if (e.key.toLowerCase() === 'y') { e.preventDefault(); jump(hIndex + 1); }
    });
    $('tabs').addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      var ids = TABS.map(function (t) { return t.id; }), i = ids.indexOf(activeTab);
      i = (i + (e.key === 'ArrowRight' ? 1 : ids.length - 1)) % ids.length; openTab(ids[i], true); $('tab-' + ids[i]).focus();
    });
  }
  function checkVersion() {
    fetch('version.json', {cache: 'no-store'}).then(function (r) { return r.json(); }).then(function (j) {
      if (!j || !j.version || j.version === VERSION) return;
      var k = 'd9x.reloaded.' + j.version;
      try { if (sessionStorage.getItem(k)) return; sessionStorage.setItem(k, '1'); } catch (e) { return; }
      var u = new URL(location.href); u.searchParams.set('v', j.version); location.replace(u.toString());
    }).catch(function () {});
  }
  function start() {
    $('ver').textContent = 'v' + VERSION;
    checkVersion();
    wire();
    var get = function (u) { return fetch(u + '?v=' + VERSION).then(function (r) { if (!r.ok) throw new Error(u); return r.json(); }); };
    Promise.all([get('layers.json'), get('layers-man.json').catch(function (e) { console.warn('D9: man not loaded', e); return null; })]).then(function (ms) {
      MS = {woman: ms[0]}; ms[0].character = 'woman';
      if (ms[1]) {   // his expressions draw as extra brows, eyes and lips the panel doesn't list on their own
        var m = ms[1]; MS.man = m;
        Object.keys(m.expressions || {}).forEach(function (e) {
          for (var cat in m.expressions[e]) (m.parts[cat] = m.parts[cat] || []).push({id: 'expr-' + e, L: m.expressions[e][cat], expr: true});
        });
      }
      try { perChar = JSON.parse(localStorage.getItem('d9x.chars') || '{}') || {}; } catch (e) { perChar = {}; }
      for (var pc in perChar) if (!MS[pc] || !perChar[pc] || typeof perChar[pc] !== 'object') delete perChar[pc];
      var saved = null; try { saved = JSON.parse(localStorage.getItem('d9x.look') || 'null'); } catch (e) {}
      try {   // looks saved before 2.2.0 had no hair for him: give him his default once
        if (MS.man && localStorage.getItem('d9x.manhair') !== '1') {
          var dh = defaults('man').sel.hair;
          if (perChar.man && perChar.man.sel && !perChar.man.sel.hair) perChar.man.sel.hair = dh;
          if (saved && saved.ch === 'man' && saved.sel && !saved.sel.hair) saved.sel.hair = dh;
          localStorage.setItem('d9x.manhair', '1');
        }
      } catch (e) {}
      state = clean(saved); M = MS[state.ch]; GROUPS = groups(); history = [clone(state)]; hIndex = 0;
      buildTabs(); openTab('skin'); updateTools(); paintStage(); updateLibCount();
      return workerEngine().catch(function (e) { console.info('D9: drawing on the page', e && e.message); return pageEngine(); });
    }).then(function (eng) {
      engine = eng; window.D9App.engine = eng.mode;
      engine.preload(preloadList(), 3);
      drawMain(); scheduleThumbs();
    }).catch(function (e) {
      $('loadMsg').textContent = 'The studio couldn’t start. Check your connection and reload the page.';
      console.error(e);
    });
  }

  /* ---------- for Dee and other helpers ---------- */
  window.D9App = {
    version: VERSION,
    ready: readyP,
    tabs: function () { return TABS.map(function (t) { return {id: t.id, label: t.label, soon: !!t.only}; }); },
    groups: function () {
      return GROUPS.map(function (g) {
        return {key: g.key, tab: g.tab, title: g.title, disabled: !!(g.disabled && g.disabled(state)), disabledNote: g.disabledNote || '',
          options: g.options.map(function (o) { return {v: o.v, label: o.label}; })};
      });
    },
    value: function (key) { var g = groupBy(key); return g ? g.get(state) : undefined; },
    choose: function (key, v) {
      var g = groupBy(key); if (!g) return false;
      if (activeTab !== g.tab) openTab(g.tab, true);
      var btn = document.querySelector('.opt[data-key="' + key + '"][data-v=\'' + JSON.stringify(v) + '\']');
      choose(key, v, btn); return true;
    },
    openTab: function (id) { openTab(id, true); },
    highlight: function (key) {
      var g = groupBy(key); if (!g) return; if (activeTab !== g.tab) openTab(g.tab, true);
      var sec = document.querySelector('.group[data-key="' + key + '"]');
      if (sec) { sec.classList.remove('flash'); void sec.offsetWidth; sec.classList.add('flash'); try { sec.scrollIntoView({block: 'nearest', behavior: 'smooth'}); } catch (e) {} }
    },
    openSave: openSave, openLibrary: openLibrary, shuffle: randomLook,
    undo: function () { jump(hIndex - 1); }, reset: function () { commit(defaults(state.ch), {rebuild: true}); },
    character: function () { return state && state.ch; }, characters: function () { return Object.keys(MS); }
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
