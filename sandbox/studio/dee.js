/* Dee, the D9 Expressions helper v2.2.0. Walks people through the Sticker Studio using window.D9App. */
(function () {
  'use strict';
  if (window.__deeLoaded) return; window.__deeLoaded = true;

  var css = [
    '#dee-btn{display:inline-flex;align-items:center;gap:6px;height:44px;min-width:44px;padding:0 14px 0 6px;border-radius:999px;border:1px solid #d4b26a;background:#14110f;color:#f8f4ec;font:600 14px/1 ui-sans-serif,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}',
    '#dee-btn.float{position:fixed;right:calc(16px + env(safe-area-inset-right,0px));bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:60;box-shadow:0 8px 24px rgba(0,0,0,.25)}',
    '#dee-btn .face{width:32px;height:32px;border-radius:50%;background:#d4b26a;color:#14110f;display:grid;place-items:center;font:700 15px/1 Georgia,serif}',
    '#dee-btn:active{transform:scale(.96)}',
    '#dee-panel{position:fixed;z-index:70;right:16px;top:70px;width:360px;max-width:calc(100vw - 32px);max-height:min(560px,calc(100dvh - 90px));display:flex;flex-direction:column;background:#17110f;color:#f3ece2;border:1px solid #3b2f25;border-radius:20px;box-shadow:0 20px 60px rgba(0,0,0,.4);font:15px/1.45 ui-sans-serif,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;touch-action:manipulation}',
    '#dee-panel[hidden]{display:none}',
    '#dee-panel *{box-sizing:border-box;touch-action:manipulation;-webkit-tap-highlight-color:transparent}',
    '.dee-head{display:flex;align-items:center;gap:10px;padding:12px 12px 10px 14px;border-bottom:1px solid #2e241c}',
    '.dee-head .face{width:34px;height:34px;border-radius:50%;background:#d4b26a;color:#14110f;display:grid;place-items:center;font:700 16px/1 Georgia,serif;flex:none}',
    '.dee-head b{display:block;font-size:15px}.dee-head small{color:#b8a998;font-size:12px}',
    '.dee-x{margin-left:auto;width:44px;height:44px;border-radius:50%;border:0;background:transparent;color:#f3ece2;font-size:22px;cursor:pointer}',
    '.dee-log{flex:1;min-height:120px;overflow-y:auto;overscroll-behavior:contain;padding:12px 14px;display:flex;flex-direction:column;gap:8px}',
    '.dee-msg{max-width:88%;padding:9px 12px;border-radius:14px;white-space:pre-line}',
    '.dee-msg.bot{background:#241b15;align-self:flex-start;border-bottom-left-radius:4px}',
    '.dee-msg.me{background:#f3c45a;color:#17110f;align-self:flex-end;border-bottom-right-radius:4px}',
    '.dee-chips{display:flex;flex-wrap:wrap;gap:6px;padding:0 14px 10px}',
    '.dee-chip{min-height:44px;padding:0 14px;border-radius:999px;border:1px solid #4a3b2e;background:transparent;color:#f3ece2;font:inherit;font-size:14px;cursor:pointer}',
    '.dee-chip.main{background:#f3c45a;border-color:#f3c45a;color:#17110f;font-weight:700}',
    '.dee-chip:active{transform:scale(.96)}',
    '.dee-form{display:flex;gap:8px;padding:10px 12px calc(12px + env(safe-area-inset-bottom,0px));border-top:1px solid #2e241c}',
    '.dee-form input{flex:1;min-width:0;height:44px;padding:0 14px;border-radius:999px;border:1px solid #4a3b2e;background:#0f0b09;color:#f3ece2;font-size:16px}',
    '.dee-form button{height:44px;padding:0 16px;border-radius:999px;border:0;background:#f3c45a;color:#17110f;font-weight:700;font-size:15px;cursor:pointer}',
    '@media (hover:hover){.dee-chip:hover{border-color:#f3c45a}#dee-btn:hover{border-color:#f3c45a}}',
    '@media (max-width:599px){#dee-btn .lbl{display:none}#dee-btn{padding:0 6px}',
    '#dee-panel{left:0;right:0;top:auto;bottom:0;width:100%;max-width:none;max-height:72dvh;border-radius:20px 20px 0 0;border-bottom:0}}'
  ].join('\n');
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var btn = document.createElement('button'); btn.type = 'button'; btn.id = 'dee-btn';
  btn.setAttribute('aria-haspopup', 'dialog'); btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-label', 'Ask Dee for help');
  btn.innerHTML = '<span class="face" aria-hidden="true">D</span><span class="lbl">Ask Dee</span>';
  var slot = document.getElementById('dee-slot');
  if (slot) slot.parentNode.insertBefore(btn, slot); else { btn.classList.add('float'); document.body.appendChild(btn); }

  var panel = document.createElement('div'); panel.id = 'dee-panel'; panel.hidden = true;
  panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-label', 'Dee, your sticker helper');
  panel.innerHTML = '<div class="dee-head"><span class="face" aria-hidden="true">D</span><div><b>Dee</b><small>Your sticker helper</small></div>' +
    '<button type="button" class="dee-x" aria-label="Close Dee">×</button></div>' +
    '<div class="dee-log" aria-live="polite"></div><div class="dee-chips"></div>' +
    '<form class="dee-form"><input type="text" placeholder="Ask me anything" aria-label="Message Dee" enterkeyhint="send" autocomplete="off"><button type="submit">Send</button></form>';
  document.body.appendChild(panel);
  var log = panel.querySelector('.dee-log'), chips = panel.querySelector('.dee-chips'), input = panel.querySelector('input');

  function say(text, who) { var d = document.createElement('div'); d.className = 'dee-msg ' + (who || 'bot'); d.textContent = text; log.appendChild(d); log.scrollTop = log.scrollHeight; }
  function setChips(list) {
    chips.textContent = '';
    list.forEach(function (c) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'dee-chip' + (c.main ? ' main' : ''); b.textContent = c.label;
      b.addEventListener('click', function () { say(c.label, 'me'); c.run(); });
      chips.appendChild(b);
    });
  }
  var QUICK = function () {
    return [{label: 'Build my sticker', main: true, run: startGuide}, {label: 'How it works', run: function () { reply('how'); }},
      {label: 'What does it cost?', run: function () { reply('price'); }}, {label: 'Saving my sticker', run: function () { reply('save'); }}];
  };
  var opened = false;
  function open() {
    panel.hidden = false; btn.setAttribute('aria-expanded', 'true');
    if (!opened) { opened = true; say('Hi, I’m Dee. I can walk you through making your sticker one step at a time, or answer a question.'); setChips(QUICK()); }
    if (window.matchMedia('(min-width:600px)').matches) input.focus();
  }
  function close() { panel.hidden = true; btn.setAttribute('aria-expanded', 'false'); btn.focus(); }
  btn.addEventListener('click', function () { if (panel.hidden) open(); else close(); });
  panel.querySelector('.dee-x').addEventListener('click', close);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) close(); });

  /* ---------- guided build ---------- */
  var STEPS = [
    {key: 'ch', ask: 'First, who is your sticker: her or him?'},
    {key: 'tone', ask: 'Pick a skin shade.'},
    {key: 'hair', ask: 'Now a hairstyle.'},
    {key: 'facial_hair', ask: 'Any facial hair?'},
    {key: 'hairColor', ask: 'What hair colour?'},
    {key: 'expr', ask: 'Pick an expression, or None to choose the face parts yourself.'},
    {key: 'brows', ask: 'Pick the brows.'},
    {key: 'eyes', ask: 'Which eyes?'},
    {key: 'noses', ask: 'Which nose?'},
    {key: 'lips', ask: 'And the lips?'},
    {key: 'outfit', ask: 'Time for the outfit.'},
    {key: 'outfitColor', ask: 'Pick a colour for the top.'},
    {key: 'glasses', ask: 'Any glasses?'},
    {key: 'earrings', ask: 'Earrings?'},
    {key: 'necklaces', ask: 'A necklace?'},
    {key: 'headwear', ask: 'A hat?'},
    {key: 'backdrop', ask: 'Last one: a backdrop behind your sticker, or keep it clear?'}
  ];
  var step = -1;
  function app() { return window.D9App; }
  function group(key) { var g = app() && app().groups(); if (!g) return null; for (var i = 0; i < g.length; i++) if (g[i].key === key) return g[i]; return null; }
  function startGuide() {
    if (!app()) { say('The studio is still loading. Give it a second and tap Build my sticker again.'); setChips(QUICK()); return; }
    app().ready.then(function () { step = -1; nextStep(); });
  }
  function nextStep() {
    step++;
    while (step < STEPS.length) {
      var g = group(STEPS[step].key);
      if (g && !g.disabled && g.options.length > 1) break;
      step++;
    }
    if (step >= STEPS.length) { finish(); return; }
    var s = STEPS[step], g2 = group(s.key);
    app().highlight(s.key);
    say(s.ask + ' Tap one here or in the studio.');
    var cur = app().value(s.key);
    var list = g2.options.map(function (o) {
      return {label: (JSON.stringify(o.v) === JSON.stringify(cur) ? '✓ ' : '') + o.label, run: function () { app().choose(s.key, o.v); nextStep(); }};
    });
    list.push({label: 'Keep this, next', main: true, run: nextStep});
    list.push({label: 'Stop', run: function () { say('No problem. Everything you picked stays on your sticker.'); setChips(QUICK()); }});
    setChips(list);
  }
  function finish() {
    say('Your sticker is ready. Tap Save sticker to download it as a PNG or keep it in My stickers.');
    setChips([{label: 'Save sticker', main: true, run: function () { app().openSave(); close(); }},
      {label: 'Start over', run: function () { app().reset(); startGuide(); }}, {label: 'Something else', run: function () { setChips(QUICK()); }}]);
  }

  /* ---------- answers ---------- */
  var ANSWERS = {
    how: 'Pick a category along the bottom (or on the right on a computer): Skin, Hair, Face, Outfit, Accessories, Poses and Backdrop. Every tap changes your sticker straight away. Undo and Redo sit under the sticker, Shuffle makes a random look, and Save sticker downloads it.',
    price: 'Character packs are $2.99 and the full bundle is $9.99. Checkout isn’t on this page yet, so there’s nothing to pay here today.',
    save: 'Tap Save sticker under your sticker. You’ll see it on light and dark, then you can download a see-through PNG, share it from your phone, or keep it in My stickers on this device to edit later.',
    letters: 'Greek letters for all nine organizations are coming soon. Until then, the Poses tab has a hand sign for each of the nine.',
    man: 'He’s here. Open Skin and tap Him under Character. Hair has 12 hairstyles and facial hair for him, Face has his expressions, eyes, noses and lips, Outfit has four tops you can recolour, and Accessories has glasses, earrings, necklaces and hats.',
    shoes: 'Shoes come with the full-body characters, which are on the way.',
    animated: 'Animated stickers are planned. For now, stickers save as still PNGs.',
    code: 'You don’t need an access code. The studio is open to everyone.',
    pose: 'Open the Poses tab and pick an organization to make its hand sign as a sticker. It uses your skin shade. Tap Back to character to return to your full look.',
    expressions: 'He has expressions now: pick Him under Skin, then Face, then Expression for a smile, wink, blink, laugh or kiss. Expressions for her are coming soon.',
    help: 'If something isn’t working, reload the page once. Your current look is kept on this device. If it still won’t work, tell me what you see and I’ll try to help.'
  };
  var RULES = [
    [/price|cost|how much|\$|pay|buy|bundle|pack/i, 'price'],
    [/save|download|png|export|share|keep|library|my stickers/i, 'save'],
    [/greek|letter|alpha|delta|sigma|omega|kappa|zeta|iota|phi|organi[sz]ation|sorority|fraternity|frat/i, 'letters'],
    [/\bman\b|\bmen\b|\bhim\b|\bhe\b|male|guy|boy|brother|character/i, 'man'],
    [/shoe|sneaker|boot|heel|foot/i, 'shoes'],
    [/animat|gif|moving|video/i, 'animated'],
    [/code|password|log ?in|sign ?in|account/i, 'code'],
    [/pose|hand ?sign|gesture|hand/i, 'pose'],
    [/express|smile|wink|emotion|face/i, 'expressions'],
    [/how|start|work|use|what (can|do)/i, 'how'],
    [/help|broken|bug|support|not working|stuck/i, 'help']
  ];
  function reply(k) { say(ANSWERS[k]); setChips(k === 'save' ? [{label: 'Save sticker', main: true, run: function () { app() && app().openSave(); close(); }}].concat(QUICK().slice(1)) : QUICK()); }
  panel.querySelector('form').addEventListener('submit', function (e) {
    e.preventDefault(); var t = input.value.trim(); if (!t) return; input.value = ''; say(t, 'me');
    if (/build|make|create|design|guide|walk/i.test(t)) { startGuide(); return; }
    for (var i = 0; i < RULES.length; i++) if (RULES[i][0].test(t)) { reply(RULES[i][1]); return; }
    say('I’m not sure about that one. I can help you build your sticker, explain how saving works, or tell you what’s coming soon.'); setChips(QUICK());
  });
})();
