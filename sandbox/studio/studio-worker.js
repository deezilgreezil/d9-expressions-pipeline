/* D9 Expressions render worker v2.2.0: draws looks off the page's main thread so taps stay instant. */
importScripts('d9core.js?v=2.2.0', 'studio-render.js?v=2.2.0');
var jobs = [], running = false, gen = 0;
onmessage = function (e) {
  var m = e.data;
  if (m.type === 'init') { D9Render.init(m.M, ''); postMessage({type: 'hello'}); return; }
  if (m.type === 'preload') { D9Render.preload(m.names, m.lanes); return; }
  if (m.type === 'gen') { gen = m.gen; jobs = jobs.filter(function (j) { return j.kind !== 'thumb' || j.gen === gen; }); return; }
  if (m.kind === 'main') { jobs = jobs.filter(function (j) { return j.kind !== 'main'; }); jobs.unshift(m); }
  else jobs.push(m);
  pump();
};
function pump() {
  if (running) return; running = true;
  (function next() {
    if (!jobs.length) { running = false; return; }
    var i = -1; for (var k = 0; k < jobs.length; k++) if (jobs[k].kind !== 'thumb') { i = k; break; }
    var j = jobs.splice(i >= 0 ? i : 0, 1)[0];
    if (j.kind === 'thumb' && j.gen !== gen) return next();
    var t = performance.now();
    D9Render.render(j.state).then(function (img) { return D9Render.bitmap(img, j.crop, j.size); })
      .then(function (bm) { postMessage({id: j.id, kind: j.kind, key: j.key, bm: bm, ms: performance.now() - t}, [bm]); },
            function (err) { postMessage({id: j.id, kind: j.kind, key: j.key, error: String(err && err.message || err)}); })
      .then(function () { setTimeout(next, 0); });
  })();
}
