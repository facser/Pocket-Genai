// 角色卡讀卡機（瀏覽器版）：與 notebook 第 5 節同一套流程
// 切數字（直行投影）→ MNIST 式正規化（20×20、依重心置中於 28×28）→ int8 MLP 推論
(async () => {
  const $ = id => document.getElementById(id);
  const cv = $('pad'), ctx = cv.getContext('2d', { willReadFrequently: true });
  const ABIL = ['力量', '敏捷', '體質', '智力', '感知', '魅力'];
  const sheet = {};
  let idx = 0, current = null;

  // ---------- 載入模型 ----------
  const meta = await d20Data('model/mlp_int8.json');
  const buf = await d20Data('model/mlp_int8.bin', 'bin');
  const L = meta.layers.map(l => ({
    ...l,
    w: new Int8Array(buf, l.w_offset, l.in * l.out),
    b: new Float32Array(buf.slice(l.b_offset, l.b_offset + l.out * 4)),
  }));
  function forward(x) {
    let h = x;
    for (const l of L) {
      const o = new Float32Array(l.out);
      for (let i = 0; i < l.in; i++) {
        const v = h[i]; if (!v) continue;
        const row = i * l.out;
        for (let j = 0; j < l.out; j++) o[j] += v * l.w[row + j];
      }
      for (let j = 0; j < l.out; j++) { o[j] = o[j] * l.scale + l.b[j]; if (l.activation === 'relu' && o[j] < 0) o[j] = 0; }
      h = o;
    }
    const m = Math.max(...h), e = h.map(v => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0);
    return Array.from(e, v => v / s);
  }

  // ---------- 手寫板 ----------
  function clear() { ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, cv.width, cv.height); $('seen').innerHTML = ''; $('result').innerHTML = '用滑鼠或手指寫一個 3 到 18 的數字。'; current = null; $('ok').disabled = true; }
  let drawing = false, last = null;
  const pos = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) * cv.width / r.width, (e.clientY - r.top) * cv.height / r.height]; };
  cv.addEventListener('pointerdown', e => { drawing = true; last = pos(e); cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointermove', e => {
    if (!drawing) return;
    const p = pos(e);
    ctx.strokeStyle = '#111'; ctx.lineWidth = 18; ctx.lineCap = ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(...last); ctx.lineTo(...p); ctx.stroke(); last = p;
  });
  const end = () => { if (drawing) { drawing = false; setTimeout(recognize, 60); } };
  cv.addEventListener('pointerup', end); cv.addEventListener('pointerleave', end);

  // ---------- 切數字與正規化 ----------
  function ink() {
    const d = ctx.getImageData(0, 0, cv.width, cv.height).data, a = new Float32Array(cv.width * cv.height);
    for (let i = 0; i < a.length; i++) a[i] = 1 - d[i * 4] / 255;
    return a;
  }
  function split(a) {
    const W = cv.width, H = cv.height, col = new Array(W).fill(false), runs = [];
    for (let x = 0; x < W; x++) for (let y = 0; y < H; y++) if (a[y * W + x] > .2) { col[x] = true; break; }
    let s = null;
    for (let x = 0; x <= W; x++) {
      if (x < W && col[x]) { if (s === null) s = x; }
      else if (s !== null) { if (x - s > 6) runs.push([s, x]); s = null; }
    }
    return runs;
  }
  function toMnist(a, x0, x1) {
    const W = cv.width, H = cv.height;
    let y0 = H, y1 = 0;
    for (let y = 0; y < H; y++) for (let x = x0; x < x1; x++) if (a[y * W + x] > .2) { if (y < y0) y0 = y; if (y > y1) y1 = y; }
    const w = x1 - x0, h = y1 - y0 + 1, s = 20 / Math.max(w, h);
    const off = document.createElement('canvas'); off.width = off.height = 28;
    const o = off.getContext('2d', { willReadFrequently: true });
    o.fillStyle = '#fff'; o.fillRect(0, 0, 28, 28); o.imageSmoothingQuality = 'high';
    const dw = Math.max(1, Math.round(w * s)), dh = Math.max(1, Math.round(h * s));
    o.drawImage(cv, x0, y0, w, h, (28 - dw) / 2, (28 - dh) / 2, dw, dh);
    let px = o.getImageData(0, 0, 28, 28).data, v = new Float32Array(784), m = 0, cx = 0, cy = 0;
    for (let i = 0; i < 784; i++) { v[i] = 1 - px[i * 4] / 255; m += v[i]; cx += v[i] * (i % 28); cy += v[i] * Math.floor(i / 28); }
    const sx = Math.round(14 - cx / m), sy = Math.round(14 - cy / m), out = new Float32Array(784);
    for (let y = 0; y < 28; y++) for (let x = 0; x < 28; x++) {
      const nx = x + sx, ny = y + sy;
      if (nx >= 0 && nx < 28 && ny >= 0 && ny < 28) out[ny * 28 + nx] = v[y * 28 + x];
    }
    return out;
  }
  function preview(vec) {
    const c = document.createElement('canvas'); c.width = c.height = 28;
    const g = c.getContext('2d'), im = g.createImageData(28, 28);
    for (let i = 0; i < 784; i++) { const k = 255 - vec[i] * 255; im.data.set([k * .95, k * .92, k * .86, 255], i * 4); }
    g.putImageData(im, 0, 0); return c;
  }

  // ---------- 辨識 ----------
  function recognize() {
    const a = ink(), runs = split(a);
    $('seen').innerHTML = '';
    if (!runs.length) return;
    const digits = runs.slice(0, 2).map(([x0, x1]) => {
      const v = toMnist(a, x0, x1), p = forward(v), d = p.indexOf(Math.max(...p));
      const fig = document.createElement('figure'); fig.append(preview(v));
      const cap = document.createElement('figcaption'); cap.innerHTML = `<b>${d}</b> ${(p[d] * 100).toFixed(0)}%`; fig.append(cap);
      $('seen').append(fig);
      return d;
    });
    const value = +digits.join(''), mod = Math.floor((value - 10) / 2);
    const valid = value >= 3 && value <= 18;
    current = valid ? value : null;
    $('ok').disabled = !valid || idx >= ABIL.length;
    $('result').innerHTML = valid
      ? `讀到 <b class="big">${value}</b>，調整值 <b class="big">${mod >= 0 ? '+' : ''}${mod}</b>`
      : `讀到 <b class="big">${value}</b>：不是合法的屬性值（3–18），請重寫。`;
  }

  // ---------- 角色卡 ----------
  function renderSheet() {
    $('sheet').innerHTML = ABIL.map((n, i) => {
      const v = sheet[n], m = v != null ? Math.floor((v - 10) / 2) : null;
      return `<div class="cell${i === idx ? ' now' : ''}"><small>${n}</small><b>${v ?? '—'}</b><span>${m == null ? '' : (m >= 0 ? '+' : '') + m}</span></div>`;
    }).join('');
    $('ask').textContent = idx < ABIL.length ? `請寫下「${ABIL[idx]}」的屬性值` : '六項屬性都讀完了！';
    $('json').textContent = JSON.stringify({ abilities: Object.fromEntries(Object.entries(sheet).map(([k, v]) => [k, { score: v, modifier: Math.floor((v - 10) / 2) }])) }, null, 1);
  }
  $('ok').addEventListener('click', () => { if (current == null || idx >= ABIL.length) return; sheet[ABIL[idx++]] = current; renderSheet(); clear(); });
  $('clear').addEventListener('click', clear);
  $('reset').addEventListener('click', () => { for (const k in sheet) delete sheet[k]; idx = 0; renderSheet(); clear(); });
  clear(); renderSheet();
  $('status').textContent = `模型已載入：${L.map(l => l.out).join('-')} 全連接網路，int8 權重 ${(buf.byteLength / 1024).toFixed(0)} KB，全部在你的瀏覽器裡計算。`;
})().catch(e => { document.getElementById('status').textContent = '模型載入失敗：' + e.message; });
