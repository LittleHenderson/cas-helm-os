(function () {
  'use strict';

  const API = '/api/fwsp_os/neuron_xray';
  const MONO = 'ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace';

  function injectStyles() {
    if (document.getElementById('hnx-styles')) return;
    const style = document.createElement('style');
    style.id = 'hnx-styles';
    style.textContent = `
.hnx-root,.hnx-root *{box-sizing:border-box}.hnx-root{color:#dbe7f5;font:13px/1.5 Inter,system-ui,sans-serif;background:#090d18;border:1px solid #243148;border-radius:16px;padding:18px;min-width:0}.hnx-title{margin:0;color:#f2f7ff;font-size:21px;letter-spacing:-.02em}.hnx-sub{margin:5px 0 14px;color:#8fa3bd}.hnx-mono{font-family:${MONO};font-variant-numeric:tabular-nums}.hnx-section{margin-top:14px;padding:14px;background:linear-gradient(145deg,rgba(17,24,39,.94),rgba(9,13,24,.92));border:1px solid #26344a;border-radius:13px;box-shadow:0 12px 35px rgba(0,0,0,.18);min-width:0}.hnx-section h3{margin:0;color:#e9f3ff;font-size:14px;letter-spacing:.02em}.hnx-section-sub{color:#8095b0;font-size:12px;margin:3px 0 11px}.hnx-badges{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.hnx-badge{display:inline-flex;align-items:center;border:1px solid #31506c;border-radius:999px;padding:3px 8px;color:#7dd3fc;background:rgba(56,189,248,.07);font:10px ${MONO};letter-spacing:.035em}.hnx-badge.emerald{color:#6ee7b7;border-color:#236551;background:rgba(52,211,153,.07)}.hnx-badge.violet{color:#c4b5fd;border-color:#62548e;background:rgba(167,139,250,.08)}.hnx-badge.amber{color:#fcd34d;border-color:#84652a;background:rgba(251,191,36,.08)}.hnx-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.hnx-metric{padding:10px;background:#0b1220;border:1px solid #223047;border-radius:9px;min-width:0}.hnx-metric-label{color:#788da8;font:10px ${MONO};text-transform:uppercase;letter-spacing:.06em}.hnx-metric-value{margin-top:4px;color:#eff8ff;font:12px ${MONO};overflow-wrap:anywhere}.hnx-proof{padding:11px;border:1px solid #235a50;background:rgba(52,211,153,.045);border-radius:10px}.hnx-proof.warn{border-color:#84652a;background:rgba(251,191,36,.055)}.hnx-proof-status{color:#6ee7b7;font:11px ${MONO};margin-bottom:8px}.hnx-proof.warn .hnx-proof-status{color:#fcd34d}.hnx-hash{margin:6px 0}.hnx-hash-label{color:#7189a5;font:10px ${MONO}}.hnx-hash code{display:block;color:#b9cbe0;font:10px/1.5 ${MONO};overflow-wrap:anywhere;white-space:normal}.hnx-button,.hnx-item{font:inherit;cursor:pointer}.hnx-button{border:1px solid #31506c;background:#111d2e;color:#a9e5ff;border-radius:8px;padding:7px 10px;margin-top:8px}.hnx-button:hover{border-color:#38bdf8;background:#14263a}.hnx-button:disabled{opacity:.45;cursor:default}.hnx-canvas{display:block;width:100%;background:#080e19;border:1px solid #213047;border-radius:9px;cursor:crosshair;touch-action:pan-y}.hnx-readout{margin-top:9px;padding:9px 10px;min-height:40px;background:#080e19;border-left:2px solid #38bdf8;color:#bcd0e5;font:11px/1.6 ${MONO};white-space:pre-wrap;overflow-wrap:anywhere}.hnx-legend{color:#8298b3;font:10px ${MONO};margin:0 0 7px}.hnx-micro{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}.hnx-scope-pane{min-width:0}.hnx-scope-label{text-align:center;color:#9fb4cb;font:11px ${MONO};margin:0 0 6px;letter-spacing:.07em}.hnx-scope-pane:nth-child(3) .hnx-scope-label{color:#fbbf24}.hnx-search{width:100%;padding:9px 11px;color:#e4f2ff;background:#080e19;border:1px solid #2b3b52;border-radius:8px;outline:none;font:12px ${MONO};margin-bottom:8px}.hnx-search:focus{border-color:#38bdf8;box-shadow:0 0 0 2px rgba(56,189,248,.09)}.hnx-table-scroll{overflow:auto;max-height:390px;border:1px solid #223047;border-radius:9px}.hnx-table{border-collapse:collapse;width:100%;min-width:850px;font:10px ${MONO}}.hnx-table th{position:sticky;top:0;z-index:1;text-align:left;color:#7dd3fc;background:#111c2c;padding:9px;border-bottom:1px solid #314057}.hnx-table td{padding:8px 9px;border-bottom:1px solid #1c293b;color:#c5d5e7;vertical-align:top;white-space:nowrap}.hnx-table td.hnx-location{white-space:normal;min-width:230px}.hnx-table tr:hover td{background:rgba(56,189,248,.035)}.hnx-count{color:#7189a5;font:10px ${MONO};margin:6px 0}.hnx-empty,.hnx-error{padding:14px;border-radius:9px;color:#8298b3;background:#0b1220;border:1px dashed #2b3b52}.hnx-error{color:#fda4af;border-color:#7f3d4b}.hnx-summary-head{margin-bottom:12px}.hnx-summary-group{margin-top:15px}.hnx-summary-group>h3{color:#a9bdd3;font:12px ${MONO};margin:0 0 8px}.hnx-item{display:block;width:100%;text-align:left;padding:12px;margin:7px 0;color:#dceafa;background:rgba(17,24,39,.85);border:1px solid #283950;border-radius:11px}.hnx-item:hover{border-color:#38bdf8;transform:translateY(-1px)}.hnx-item-title{color:#eff8ff;font-weight:650}.hnx-item-meta{color:#8298b3;font:10px/1.65 ${MONO};margin-top:5px;overflow-wrap:anywhere}.hnx-modal{position:fixed;inset:0;z-index:10000;display:none;align-items:center;justify-content:center;padding:22px;background:rgba(2,6,15,.82);backdrop-filter:blur(9px)}.hnx-modal.open{display:flex}.hnx-modal-card{display:flex;flex-direction:column;width:min(1280px,100%);max-height:94vh;background:#090d18;border:1px solid #314057;border-radius:17px;overflow:hidden;box-shadow:0 30px 100px #000}.hnx-modal-head{display:flex;align-items:flex-start;gap:12px;padding:16px 18px;border-bottom:1px solid #243148}.hnx-modal-head>div{flex:1}.hnx-modal-head h2{margin:0;color:#eff8ff}.hnx-modal-head p{margin:3px 0 0;color:#8197b2}.hnx-modal-close{border:1px solid #3a4658;background:#111827;color:#c5d5e7;border-radius:8px;padding:6px 11px;cursor:pointer}.hnx-modal-body{overflow:auto;padding:14px}
@media(max-width:760px){.hnx-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:620px){.hnx-root{padding:11px;border-radius:11px}.hnx-section{padding:10px}.hnx-micro{grid-template-columns:1fr}.hnx-title{font-size:18px}.hnx-modal{padding:5px}.hnx-modal-body{padding:7px}.hnx-metrics{gap:6px}.hnx-metric{padding:8px}}
`;
    document.head.appendChild(style);
  }

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }
  function clear(n) { while (n.firstChild) n.removeChild(n.firstChild); }
  function raw(v) { return v === undefined || v === null || v === '' ? '—' : String(v); }
  function num(v) { const n = Number(v); return Number.isFinite(n) ? n : 0; }
  function pct(v) { return v === undefined || v === null ? '—' : String(v) + '%'; }
  function arr(v) { return Array.isArray(v) ? v : []; }
  function badge(text, tone) { return el('span', 'hnx-badge' + (tone ? ' ' + tone : ''), text); }
  function button(text, fn) {
    const b = el('button', 'hnx-button', text);
    b.type = 'button';
    if (fn) b.addEventListener('click', fn);
    return b;
  }
  function metric(grid, label, value) {
    const m = el('div', 'hnx-metric');
    m.appendChild(el('div', 'hnx-metric-label', label));
    m.appendChild(el('div', 'hnx-metric-value', raw(value)));
    grid.appendChild(m);
  }
  function section(root, title, sub) {
    const s = el('section', 'hnx-section');
    s.appendChild(el('h3', '', title));
    if (sub) s.appendChild(el('div', 'hnx-section-sub', sub));
    root.appendChild(s);
    return s;
  }
  function hashLine(parent, label, value) {
    const row = el('div', 'hnx-hash');
    row.appendChild(el('div', 'hnx-hash-label', label));
    row.appendChild(el('code', '', raw(value)));
    parent.appendChild(row);
  }
  async function getJSON(url) {
    const response = await fetch(url, { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error('HTTP ' + response.status + ' · ' + url);
    const data = await response.json();
    if (data && data.ok === false) throw new Error(data.error || 'Backend returned ok:false');
    return data;
  }
  async function copyText(text, b) {
    const original = b.textContent;
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        const ok = document.execCommand('copy');
        ta.remove();
        if (!ok) throw new Error('Copy unavailable');
      }
      b.textContent = 'Copied ✓';
    } catch (_) { b.textContent = 'Copy failed'; }
    setTimeout(function () { b.textContent = original; }, 1600);
  }
  function fitCanvas(canvas, height) {
    const rect = canvas.getBoundingClientRect();
    const parentWidth = canvas.parentElement ? canvas.parentElement.clientWidth : 0;
    const width = Math.max(260, Math.floor(rect.width || parentWidth || 640));
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.floor(width * ratio);
    canvas.height = Math.floor(height * ratio);
    canvas.style.height = height + 'px';
    const ctx = canvas.getContext('2d');
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    return { ctx: ctx, w: width, h: height };
  }
  function pointer(event, canvas, w, h) {
    const r = canvas.getBoundingClientRect();
    return {
      x: (event.clientX - r.left) * w / (r.width || w),
      y: (event.clientY - r.top) * h / (r.height || h)
    };
  }
  function at(a, r, c, cols) {
    if (!a) return undefined;
    const row = a[r];
    if (row !== undefined && row !== null && typeof row !== 'number' && typeof row !== 'string' && row.length !== undefined) return row[c];
    return a[r * cols + c];
  }

  async function mountSummaryPanel(containerEl, opts) {
    if (!containerEl) throw new Error('mountSummaryPanel requires a container');
    injectStyles();
    opts = opts || {};
    clear(containerEl);
    containerEl.classList.add('hnx-root');
    containerEl.appendChild(el('div', 'hnx-empty', 'Loading Neuron X-Ray surgical ledger…'));
    try {
      const data = await getJSON(opts.summaryUrl || API + '/summary');
      clear(containerEl);
      const head = el('div', 'hnx-summary-head');
      head.appendChild(el('h2', 'hnx-title', 'Neuron X-Ray · Surgical Ledger'));
      head.appendChild(el('div', 'hnx-sub', 'Select an operation to inspect exact locations, untouched-complement proofs, weight microscopes, and raw neuron diffs.'));
      containerEl.appendChild(head);

      function group(title, items, kind) {
        const g = el('div', 'hnx-summary-group');
        g.appendChild(el('h3', '', title + ' · ' + items.length));
        if (!items.length) g.appendChild(el('div', 'hnx-empty', 'No ledger entries returned.'));
        items.forEach(function (item) {
          const qss = kind === 'qss';
          const id = qss ? item.capsule_id : item.asset_id;
          const b = el('button', 'hnx-item');
          b.type = 'button';
          b.appendChild(el('div', 'hnx-item-title', item.title || item.operation_label || id || 'Untitled operation'));
          const badges = el('div', 'hnx-badges');
          badges.appendChild(badge(item.has_before_after_receipt === false ? 'HISTORICAL_NO_PRE_SNAPSHOT' : 'BEFORE/AFTER RECEIPT', item.has_before_after_receipt === false ? 'amber' : 'emerald'));
          if (item.status) badges.appendChild(badge(item.status, 'violet'));
          if (item.complement_exact_match === true || item.untouched_slots_exact_match === true) badges.appendChild(badge('UNTOUCHED EXACT', 'emerald'));
          if (item.bit_exact_recall === true) badges.appendChild(badge('BIT-EXACT RECALL', 'emerald'));
          b.appendChild(badges);
          const meta = qss
            ? [id, item.host_model_id, item.precision, 'modified=' + raw(item.modified_elements), 'targeted_cols=' + raw(item.targeted_cols_count), 'sparsity=' + pct(item.sparsity_pct), 'ΔL2=' + raw(item.global_delta_l2), 'untouched=' + pct(item.untouched_pct), item.neural_uri]
            : [id, item.teacher_model, item.codec_mode, 'changed_weights=' + raw(item.changed_weights), 'slots=' + raw(item.slot_count), 'recall_ms=' + raw(item.recall_ms), item.neural_uri];
          b.appendChild(el('div', 'hnx-item-meta', meta.filter(function (x) { return x !== undefined && x !== null; }).join('\n')));
          b.addEventListener('click', function () { openModal(kind, id); });
          g.appendChild(b);
        });
        containerEl.appendChild(g);
      }
      group('QSS BF16 Transformer Surgeries', arr(data.qss_surgeries), 'qss');
      group('FWSP GF(2^8) Weight-Matrix Cartridges', arr(data.fwsp_cartridges), 'fwsp');
      return data;
    } catch (error) {
      clear(containerEl);
      containerEl.appendChild(el('div', 'hnx-error', 'Unable to load Neuron X-Ray summary: ' + error.message));
      containerEl.appendChild(button('Retry', function () { mountSummaryPanel(containerEl, opts); }));
      return null;
    }
  }

  async function openModal(kind, id) {
    injectStyles();
    const qss = String(kind || 'qss').toLowerCase() !== 'fwsp';
    let modal = document.getElementById('v5eModal');
    if (!modal) {
      modal = el('div', 'hnx-modal');
      modal.id = 'v5eModal';
      const card = el('div', 'hnx-modal-card');
      const head = el('div', 'hnx-modal-head');
      const titles = el('div');
      const h = el('h2'); h.id = 'v5eTitle';
      const sub = el('p'); sub.id = 'v5eSub';
      titles.appendChild(h); titles.appendChild(sub);
      const close = el('button', 'hnx-modal-close', 'Close ✕');
      close.type = 'button';
      close.setAttribute('data-hnx-close', '');
      head.appendChild(titles); head.appendChild(close);
      const body = el('div', 'hnx-modal-body'); body.id = 'v5eBody';
      card.appendChild(head); card.appendChild(body); modal.appendChild(card);
      document.body.appendChild(modal);
    }
    let body = document.getElementById('v5eBody');
    if (!body) { body = el('div'); body.id = 'v5eBody'; modal.appendChild(body); }
    const title = document.getElementById('v5eTitle');
    const sub = document.getElementById('v5eSub');
    if (title) title.textContent = id ? (qss ? 'QSS Neuron X-Ray' : 'FWSP Neuron X-Ray') : 'Neuron X-Ray Surgical Ledger';
    if (sub) sub.textContent = id ? String(id) : 'QSS Transformer surgeries and FWSP W_columns cartridges';
    modal.classList.remove('helm-browser-modal');
    modal.classList.add('helm-xray-modal');
    modal.classList.add('open');
    modal.setAttribute('aria-hidden', 'false');
    if (!modal.__hnxWired) {
      modal.addEventListener('click', function (e) {
        const closer = e.target.closest && e.target.closest('[data-hnx-close],[data-v5e-close]');
        if (e.target === modal || closer) { modal.classList.remove('open'); modal.classList.remove('helm-xray-modal'); modal.setAttribute('aria-hidden', 'true'); }
      });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && modal.classList.contains('open')) { modal.classList.remove('open'); modal.classList.remove('helm-xray-modal'); modal.setAttribute('aria-hidden', 'true'); }
      });
      modal.__hnxWired = true;
    }
    clear(body);
    if (!id) { await mountSummaryPanel(body); return null; }
    body.appendChild(el('div', 'hnx-empty', 'Fetching exact surgical receipt…'));
    try {
      const receipt = await getJSON(API + '/' + (qss ? 'qss' : 'fwsp') + '/' + encodeURIComponent(id));
      renderIntoContainer(body, receipt);
      if (title) title.textContent = receipt.operation_label || receipt.title || (qss ? 'QSS Neuron X-Ray' : 'FWSP Neuron X-Ray');
      if (sub) sub.textContent = receipt.neural_uri || String(id);
      return receipt;
    } catch (error) {
      clear(body);
      body.appendChild(el('div', 'hnx-error', 'Unable to load receipt: ' + error.message));
      return null;
    }
  }

  function renderQssMap(root, d) {
    const stats = arr(d.per_layer_stats);
    const box = section(root, 'Exact Location Map · 36 Transformer Layers', 'Cyan bars: delta_l2. Emerald bars: col_count (independently normalized). Hover or click a layer for exact selected_cols.');
    box.appendChild(el('div', 'hnx-legend', 'model.layers.{L}.mlp.down_proj.weight · layers 0–35'));
    const canvas = el('canvas', 'hnx-canvas');
    const info = el('div', 'hnx-readout');
    box.appendChild(canvas); box.appendChild(info);
    const fit = fitCanvas(canvas, 235), ctx = fit.ctx, w = fit.w, h = fit.h;
    const left = 40, right = 8, top = 14, bottom = 31, plotW = w - left - right, plotH = h - top - bottom;
    const byLayer = {};
    stats.forEach(function (s) { byLayer[num(s.layer_idx)] = s; });
    let maxDelta = 0, maxCols = 0;
    stats.forEach(function (s) { maxDelta = Math.max(maxDelta, num(s.delta_l2)); maxCols = Math.max(maxCols, num(s.col_count)); });
    let selected = stats.length ? num(stats[0].layer_idx) : 0, hover = null;
    const step = plotW / 36;
    function show(L) {
      const s = byLayer[L];
      if (!s) { info.textContent = 'Layer ' + L + ' · no targeted-column receipt data'; return; }
      info.textContent = (s.tensor_name || ('model.layers.' + L + '.mlp.down_proj.weight')) +
        '\nselected_cols = [' + arr(s.selected_cols).join(', ') + ']' +
        '\ncol_count=' + raw(s.col_count) + ' · modified_elements=' + raw(s.modified_elements) +
        ' · delta_l2=' + raw(s.delta_l2) + ' · max_abs_delta=' + raw(s.max_abs_delta) +
        '\nbefore_l2=' + raw(s.before_l2) + ' · after_l2=' + raw(s.after_l2) +
        ' · mean_abs_delta=' + raw(s.mean_abs_delta) + ' · cosine=' + raw(s.cosine_similarity_before_after);
    }
    function draw() {
      const active = hover === null ? selected : hover;
      ctx.clearRect(0, 0, w, h); ctx.fillStyle = '#080e19'; ctx.fillRect(0, 0, w, h);
      ctx.strokeStyle = '#1d2a3c'; ctx.lineWidth = 1;
      for (let i = 0; i <= 4; i++) {
        const y = top + plotH * i / 4;
        ctx.beginPath(); ctx.moveTo(left, y); ctx.lineTo(w - right, y); ctx.stroke();
      }
      ctx.font = '10px ' + MONO; ctx.fillStyle = '#6f849e'; ctx.fillText('ΔL2 / columns', 3, 10);
      for (let L = 0; L < 36; L++) {
        const s = byLayer[L], x = left + L * step;
        if (s) {
          const dh = maxDelta ? num(s.delta_l2) / maxDelta * (plotH - 8) : 0;
          const ch = maxCols ? num(s.col_count) / maxCols * (plotH - 8) : 0;
          ctx.fillStyle = L === active ? '#a78bfa' : '#38bdf8';
          ctx.fillRect(x + 1, top + plotH - dh, Math.max(2, step * .57), dh);
          ctx.fillStyle = '#34d399';
          ctx.fillRect(x + step * .66, top + plotH - ch, Math.max(1, step * .19), ch);
        }
        if (L % 6 === 0 || L === 35) { ctx.fillStyle = '#71869f'; ctx.fillText(String(L), x, h - 10); }
        if (L === active) { ctx.strokeStyle = '#e5f6ff'; ctx.strokeRect(x, top, step, plotH); }
      }
      if (!stats.length) { ctx.fillStyle = '#8298b3'; ctx.fillText('No per-layer statistics supplied', left + 8, top + 25); }
    }
    function hit(e) {
      const p = pointer(e, canvas, w, h), L = Math.floor((p.x - left) / step);
      return p.x >= left && p.x <= w - right && L >= 0 && L < 36 ? L : null;
    }
    canvas.addEventListener('mousemove', function (e) { hover = hit(e); draw(); if (hover !== null) show(hover); });
    canvas.addEventListener('click', function (e) { const L = hit(e); if (L !== null) { selected = L; show(L); draw(); } });
    canvas.addEventListener('mouseleave', function () { hover = null; draw(); show(selected); });
    draw(); show(selected);
  }

  function renderFwspMap(root, d) {
    const sm = d.slot_map || {}, slots = arr(d.slots);
    const targets = new Set(arr(sm.target_rows).map(Number));
    const others = new Set(arr(sm.other_occupied_rows).map(Number));
    const total = Math.max(1, Math.floor(num(sm.total_rows) || 64));
    const box = section(root, 'Exact Location Map · W_columns Slot Matrix', 'Amber: rows occupied by this asset. Violet: other assets. Slate: empty. Hover or click for exact (col_idx, row_idx) coordinates.');
    box.appendChild(el('div', 'hnx-legend', total + ' matrix rows · ' + slots.length + ' occupied asset slots · separate from Qwen Transformer Layers'));
    const canvas = el('canvas', 'hnx-canvas'), info = el('div', 'hnx-readout');
    box.appendChild(canvas); box.appendChild(info);
    const rows = Math.ceil(total / 8), fit = fitCanvas(canvas, Math.max(190, rows * 29 + 42));
    const ctx = fit.ctx, w = fit.w, h = fit.h, left = 10, top = 24;
    const cw = (w - 20) / 8, ch = (h - top - 10) / rows;
    const byRow = {};
    slots.forEach(function (s) { const r = num(s[1]); if (!byRow[r]) byRow[r] = []; byRow[r].push(s); });
    let selected = targets.size ? Array.from(targets)[0] : 0, hover = null;
    function show(r) {
      const state = targets.has(r) ? 'THIS ASSET' : others.has(r) ? 'OTHER ASSET' : 'EMPTY';
      const coordinates = arr(byRow[r]).map(function (s) { return '(' + raw(s[0]) + ', ' + raw(s[1]) + ')'; });
      info.textContent = 'row_idx=' + r + ' · ' + state + '\nThis asset W_columns (col_idx, row_idx): ' + (coordinates.length ? coordinates.join(', ') : 'none');
    }
    function draw() {
      const active = hover === null ? selected : hover;
      ctx.clearRect(0, 0, w, h); ctx.fillStyle = '#080e19'; ctx.fillRect(0, 0, w, h);
      ctx.font = '10px ' + MONO; ctx.fillStyle = '#7f94ad'; ctx.fillText('W_columns row occupancy', left, 14);
      for (let r = 0; r < total; r++) {
        const x = left + (r % 8) * cw, y = top + Math.floor(r / 8) * ch;
        ctx.fillStyle = targets.has(r) ? '#b57b18' : others.has(r) ? '#594b88' : '#172234';
        ctx.fillRect(x + 1, y + 1, cw - 3, ch - 3);
        ctx.fillStyle = targets.has(r) ? '#fff0bd' : '#a8b8cc';
        ctx.fillText(String(r), x + 5, y + Math.min(17, ch - 5));
        if (r === active) { ctx.strokeStyle = '#38bdf8'; ctx.lineWidth = 2; ctx.strokeRect(x + 1, y + 1, cw - 3, ch - 3); ctx.lineWidth = 1; }
      }
    }
    function hit(e) {
      const p = pointer(e, canvas, w, h), c = Math.floor((p.x - left) / cw), rr = Math.floor((p.y - top) / ch);
      const r = rr * 8 + c;
      return c >= 0 && c < 8 && rr >= 0 && rr < rows && r < total ? r : null;
    }
    canvas.addEventListener('mousemove', function (e) { hover = hit(e); draw(); if (hover !== null) show(hover); });
    canvas.addEventListener('click', function (e) { const r = hit(e); if (r !== null) { selected = r; show(r); draw(); } });
    canvas.addEventListener('mouseleave', function () { hover = null; draw(); show(selected); });
    draw(); show(selected);
  }

  function mix(a, b, t) {
    return 'rgb(' + a.map(function (v, i) { return Math.round(v + (b[i] - v) * Math.max(0, Math.min(1, t))); }).join(',') + ')';
  }
  function coolColor(value, max) {
    const v = num(value), t = Math.min(1, Math.abs(v) / (max || 1));
    return v < 0 ? mix([12, 20, 36], [67, 83, 222], t) : mix([15, 25, 40], [56, 189, 248], t);
  }
  function deltaColor(value, max) {
    const t = Math.min(1, Math.abs(num(value)) / (max || 1));
    if (t < .38) return mix([12, 20, 32], [52, 211, 153], t / .38);
    if (t < .74) return mix([52, 211, 153], [251, 191, 36], (t - .38) / .36);
    return mix([251, 191, 36], [232, 80, 190], (t - .74) / .26);
  }

  function renderMicroscope(root, d, qss) {
    const g = d.microscope_grid || {};
    const box = section(root, '3-Panel Weight Microscope · BEFORE | AFTER | DELTA', 'Delta is |After - Before|. Hover or click any panel; all values below remain exact and unrounded.');
    const rows = Math.floor(num(g.rows) || (qss ? arr(g.row_indices).length : arr(g.row_slots).length));
    const cols = Math.floor(num(g.cols) || (qss ? arr(g.col_coords).length : arr(g.col_offsets).length));
    if (!rows || !cols) { box.appendChild(el('div', 'hnx-empty', 'No before/after microscope grid is available. No values are inferred.')); return; }
    const grid = el('div', 'hnx-micro'), readout = el('div', 'hnx-readout', 'Hover a heatmap cell to read its exact coordinate and BF16/u8 values.');
    box.appendChild(grid);
    const before = qss ? g.before_bf16 : g.before_u8, after = qss ? g.after_bf16 : g.after_u8, delta = qss ? g.abs_delta_bf16 : g.abs_delta_u8;
    let normalMax = 0, deltaMax = 0;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      normalMax = Math.max(normalMax, Math.abs(num(at(before, r, c, cols))), Math.abs(num(at(after, r, c, cols))));
      deltaMax = Math.max(deltaMax, Math.abs(num(at(delta, r, c, cols))));
    }
    const panels = ['BEFORE', 'AFTER', 'DELTA · |After - Before|'].map(function (label, i) {
      const pane = el('div', 'hnx-scope-pane');
      pane.appendChild(el('div', 'hnx-scope-label', label));
      const canvas = el('canvas', 'hnx-canvas');
      canvas.setAttribute('aria-label', label + ' weight heatmap');
      pane.appendChild(canvas); grid.appendChild(pane);
      const fit = fitCanvas(canvas, 245);
      return { canvas: canvas, ctx: fit.ctx, w: fit.w, h: fit.h, values: i === 0 ? before : i === 1 ? after : delta, delta: i === 2 };
    });
    function paint(p, active) {
      const ctx = p.ctx, geo = { x: 4, y: 4, w: p.w - 8, h: p.h - 8 };
      const cw = geo.w / cols, ch = geo.h / rows;
      ctx.clearRect(0, 0, p.w, p.h); ctx.fillStyle = '#080e19'; ctx.fillRect(0, 0, p.w, p.h);
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
        const value = at(p.values, r, c, cols);
        ctx.fillStyle = p.delta ? deltaColor(value, deltaMax) : coolColor(value, normalMax);
        const gap = cw > 3 && ch > 3 ? .45 : 0;
        ctx.fillRect(geo.x + c * cw + gap, geo.y + r * ch + gap, Math.max(.5, cw - gap * 2), Math.max(.5, ch - gap * 2));
      }
      if (active) {
        ctx.strokeStyle = '#f3f8ff'; ctx.lineWidth = 1.5;
        ctx.strokeRect(geo.x + active.c * cw, geo.y + active.r * ch, cw, ch);
        ctx.lineWidth = 1;
      }
    }
    function describe(cell) {
      if (!cell) return;
      const r = cell.r, c = cell.c;
      let coordinate;
      if (qss) {
        const cc = arr(g.col_coords)[c] || {};
        coordinate = 'Layer ' + raw(cc.layer_idx) + ' · row ' + raw(arr(g.row_indices)[r]) + ' · col ' + raw(cc.col_idx) +
          '\nmodel.layers.' + raw(cc.layer_idx) + '.mlp.down_proj.weight';
      } else {
        const slot = arr(g.row_slots)[r] || [];
        coordinate = 'W_columns[' + raw(slot[0]) + ', ' + raw(slot[1]) + ', ' + raw(arr(g.col_offsets)[c]) + ']' +
          '\n(col_idx, row_idx, offset)';
      }
      readout.textContent = coordinate + '\nBefore = ' + raw(at(before, r, c, cols)) +
        ' · After = ' + raw(at(after, r, c, cols)) +
        ' · Delta = ' + raw(at(delta, r, c, cols));
    }
    let selected = null, hover = null;
    function refresh(updateText) {
      const active = hover || selected;
      panels.forEach(function (p) { paint(p, active); });
      if (updateText && active) describe(active);
    }
    function cellFrom(e, p) {
      const pt = pointer(e, p.canvas, p.w, p.h);
      if (pt.x < 4 || pt.y < 4 || pt.x >= p.w - 4 || pt.y >= p.h - 4) return null;
      return {
        r: Math.max(0, Math.min(rows - 1, Math.floor((pt.y - 4) / (p.h - 8) * rows))),
        c: Math.max(0, Math.min(cols - 1, Math.floor((pt.x - 4) / (p.w - 8) * cols)))
      };
    }
    panels.forEach(function (p) {
      p.canvas.addEventListener('mousemove', function (e) { hover = cellFrom(e, p); refresh(true); });
      p.canvas.addEventListener('click', function (e) { selected = cellFrom(e, p); hover = selected; refresh(true); });
      p.canvas.addEventListener('mouseleave', function () {
        hover = null; refresh(false);
        if (selected) describe(selected);
        else readout.textContent = 'Hover a heatmap cell to read its exact coordinate and BF16/u8 values.';
      });
      paint(p, null);
    });
    box.appendChild(readout);
  }

  function renderDiffTable(root, d, qss) {
    const source = qss ? arr(d.top_64_changed_neurons) : arr(d.sample_slot_diffs);
    const box = section(root, 'Searchable Exact Raw Neuron Diff Table', qss ? 'top_64_changed_neurons · BF16 values and hexadecimal bit patterns' : 'sample_slot_diffs · GF(2^8) u8 values and hexadecimal bytes');
    const search = el('input', 'hnx-search');
    search.type = 'search'; search.placeholder = 'Search layer, col, row, or hex...'; search.setAttribute('aria-label', 'Search exact neuron diffs');
    const count = el('div', 'hnx-count'), scroll = el('div', 'hnx-table-scroll');
    const table = el('table', 'hnx-table'), thead = document.createElement('thead'), hr = document.createElement('tr');
    ['Exact Location', 'Weight Before', 'Weight After', 'Delta', 'Bit/Hex Before → After'].forEach(function (name) { hr.appendChild(el('th', '', name)); });
    thead.appendChild(hr); table.appendChild(thead);
    const tbody = document.createElement('tbody'); table.appendChild(tbody); scroll.appendChild(table);
    box.appendChild(search); box.appendChild(count); box.appendChild(scroll);
    const records = source.map(function (x) {
      const location = qss
        ? 'Layer ' + raw(x.layer_idx) + ' · row ' + raw(x.row_idx) + ' · col ' + raw(x.col_idx) + '\n' + raw(x.tensor_name)
        : 'W_columns[' + raw(x.col_idx) + ', ' + raw(x.row_idx) + ', ' + raw(x.offset) + ']';
      const record = {
        location: location,
        before: raw(qss ? x.weight_before_bf16 : x.before_u8),
        after: raw(qss ? x.weight_after_bf16 : x.after_u8),
        delta: raw(qss ? x.delta_w : x.delta_u8),
        bits: raw(qss ? x.hex_bf16_before : x.hex_before) + ' → ' + raw(qss ? x.hex_bf16_after : x.hex_after)
      };
      record.key = Object.values(record).join(' ').toLowerCase();
      return record;
    });
    function draw() {
      const needle = search.value.trim().toLowerCase();
      const visible = records.filter(function (r) { return !needle || r.key.indexOf(needle) !== -1; });
      clear(tbody);
      visible.forEach(function (r) {
        const tr = document.createElement('tr');
        const loc = el('td', 'hnx-location', r.location);
        tr.appendChild(loc); tr.appendChild(el('td', '', r.before)); tr.appendChild(el('td', '', r.after));
        tr.appendChild(el('td', '', r.delta)); tr.appendChild(el('td', '', r.bits)); tbody.appendChild(tr);
      });
      if (!visible.length) {
        const tr = document.createElement('tr'), td = el('td', '', records.length ? 'No exact diff rows match this filter.' : 'No raw diff samples supplied. No values are fabricated.');
        td.colSpan = 5; tr.appendChild(td); tbody.appendChild(tr);
      }
      count.textContent = visible.length + ' / ' + records.length + ' exact diff rows';
    }
    search.addEventListener('input', draw); draw();
  }

  function renderProof(root, d, qss) {
    const box = section(root, 'Badge Strip & Untouched Complement / Zero-Crosstalk Proof', 'Cryptographic equality is shown only when supplied by the backend receipt.');
    const card = el('div', 'hnx-proof' + (d.has_before_after_receipt === false ? ' warn' : ''));
    if (d.has_before_after_receipt === false) {
      card.appendChild(el('div', 'hnx-proof-status', 'HISTORICAL_NO_PRE_SNAPSHOT'));
      card.appendChild(el('div', '', 'This is a historical record without a retained pre-operation snapshot. Before/after drift, complement equality, heatmaps, and raw diffs are unavailable and are never inferred or fabricated.'));
    } else if (qss) {
      const p = d.untouched_complement_proof || {};
      const same = p.complement_sha256_before != null && p.complement_sha256_after != null &&
        String(p.complement_sha256_before) === String(p.complement_sha256_after) && p.complement_exact_match !== false;
      card.appendChild(el('div', 'hnx-proof-status', same ? 'COMPLEMENT SHA-256 EXACT MATCH · 0.000000 DRIFT' : 'COMPLEMENT EQUALITY NOT CRYPTOGRAPHICALLY VERIFIED'));
      hashLine(card, 'complement_sha256_before', p.complement_sha256_before);
      hashLine(card, 'complement_sha256_after', p.complement_sha256_after);
      card.appendChild(el('div', 'hnx-mono', 'drift = ' + (same ? '0.000000' : 'NOT PROVEN') +
        ' · untouched_params_count = ' + raw(p.untouched_params_count) + ' · untouched_pct = ' + pct(p.untouched_pct)));
      card.appendChild(el('div', 'hnx-item-meta', '5_MIND locked=' + raw(p.five_mind_locked) + ' · five_mind_delta_l2=' + raw(p.five_mind_delta_l2) + ' · zero_byte_rollback_verified=' + raw(p.zero_byte_rollback_verified)));
    } else {
      const p = d.untouched_slots_proof || {}, recall = d.recall_proof || {};
      const same = p.untouched_slots_sha256_before != null && p.untouched_slots_sha256_after != null &&
        String(p.untouched_slots_sha256_before) === String(p.untouched_slots_sha256_after) && p.untouched_slots_exact_match !== false;
      card.appendChild(el('div', 'hnx-proof-status', same ? 'UNTOUCHED SLOTS SHA-256 EXACT MATCH · 0.000000 CROSSTALK' : 'ZERO-CROSSTALK EQUALITY NOT CRYPTOGRAPHICALLY VERIFIED'));
      hashLine(card, 'untouched_slots_sha256_before', p.untouched_slots_sha256_before);
      hashLine(card, 'untouched_slots_sha256_after', p.untouched_slots_sha256_after);
      card.appendChild(el('div', 'hnx-mono', 'crosstalk_drift = ' + (same && (p.crosstalk_drift === undefined || num(p.crosstalk_drift) === 0) ? '0.000000' : raw(p.crosstalk_drift)) +
        ' · untouched_weights_count = ' + raw(p.untouched_weights_count)));
      hashLine(card, 'recall expected_sha256', recall.expected_sha256);
      hashLine(card, 'recall recalled_sha256', recall.recalled_sha256);
      card.appendChild(el('div', 'hnx-item-meta', 'bit_exact=' + raw(recall.bit_exact) + ' · recall_ms=' + raw(recall.recall_ms) + ' · raw_byte_length=' + raw(recall.raw_byte_length) + ' · stored_byte_length=' + raw(recall.stored_byte_length) + ' · zero_plaintext_hits=' + raw(recall.zero_plaintext_hits)));
    }
    if (d.neural_uri) {
      hashLine(card, 'Content-addressed neural URI', d.neural_uri);
      card.appendChild(button('Copy neural:// address', function (e) { copyText(String(d.neural_uri), e.currentTarget); }));
    }
    box.appendChild(card);
  }

  function renderIntoContainer(containerEl, d) {
    if (!containerEl) throw new Error('renderIntoContainer requires a container');
    injectStyles(); clear(containerEl); containerEl.classList.add('hnx-root');
    d = d || {};
    const qss = d.kind === 'qss_bf16_transformer_surgery' || (!d.kind && !!d.per_layer_stats);
    const kindName = qss ? 'QSS BF16 Transformer Surgery' : 'FWSP GF(2^8) Weight-Matrix Cartridge';
    containerEl.appendChild(el('h2', 'hnx-title', d.operation_label || d.title || kindName));
    containerEl.appendChild(el('div', 'hnx-sub', qss ? raw(d.host_model_id) + (d.host_model_revision ? ' · ' + d.host_model_revision : '') : 'W_columns — separate from Qwen Transformer Layers'));
    const badges = el('div', 'hnx-badges');
    badges.appendChild(badge(kindName, qss ? '' : 'violet'));
    if (d.has_before_after_receipt === false) badges.appendChild(badge('HISTORICAL_NO_PRE_SNAPSHOT', 'amber'));
    else badges.appendChild(badge('BEFORE/AFTER RECEIPT', 'emerald'));
    badges.appendChild(badge('Host: ' + raw(qss ? d.host_model_id : d.teacher_model), 'violet'));
    badges.appendChild(badge((qss ? 'Precision: ' : 'Codec: ') + raw(qss ? d.precision : d.codec_mode)));
    if (qss) {
      badges.appendChild(badge('Valve: ' + (d.valve_approved === true ? 'APPROVED' : d.valve_approved === false ? 'NOT APPROVED' : 'UNKNOWN'), d.valve_approved === true ? 'emerald' : 'amber'));
      const locked = d.untouched_complement_proof && d.untouched_complement_proof.five_mind_locked;
      badges.appendChild(badge('5_MIND: ' + (locked === true ? 'LOCKED' : locked === false ? 'NOT LOCKED' : 'UNKNOWN'), locked === true ? 'emerald' : 'amber'));
    } else if (d.recall_proof && d.recall_proof.bit_exact === true) badges.appendChild(badge('100.000000% BIT-EXACT SHA-256', 'emerald'));
    containerEl.appendChild(badges);
    if (!qss && d.architectural_note) containerEl.appendChild(el('div', 'hnx-sub', d.architectural_note));
    const metrics = el('div', 'hnx-metrics');
    if (qss) {
      metric(metrics, 'modified_elements', d.modified_elements);
      metric(metrics, 'total_elements', d.total_elements !== undefined ? d.total_elements : d.total_elements_in_selected_cols);
      metric(metrics, 'sparsity_pct', pct(d.sparsity_pct));
      metric(metrics, 'global_delta_l2', d.global_delta_l2);
      metric(metrics, 'total_model_params', d.total_model_params);
      metric(metrics, 'targeted_layers_count', d.targeted_layers_count);
      metric(metrics, 'targeted_cols_count', d.targeted_cols_count);
      metric(metrics, 'max_sparsity_cap_pct', pct(d.max_sparsity_cap_pct));
    } else {
      metric(metrics, 'changed_weights', d.changed_weights);
      metric(metrics, 'unchanged_weights', d.unchanged_weights);
      metric(metrics, 'total_target_weights', d.total_target_weights);
      metric(metrics, 'recall_ms', d.recall_proof ? d.recall_proof.recall_ms : d.recall_ms);
      metric(metrics, 'Bit-Exact SHA-256', d.recall_proof && d.recall_proof.bit_exact === true ? '100.000000% Bit-Exact SHA-256' : 'NOT VERIFIED');
      metric(metrics, 'tensor_name', d.tensor_name);
      metric(metrics, 'tensor_shape', Array.isArray(d.tensor_shape) ? d.tensor_shape.join(' × ') : d.tensor_shape);
      metric(metrics, 'occupied slots', arr(d.slots).length);
    }
    containerEl.appendChild(metrics);
    renderProof(containerEl, d, qss);
    if (qss) renderQssMap(containerEl, d); else renderFwspMap(containerEl, d);
    renderMicroscope(containerEl, d, qss);
    renderDiffTable(containerEl, d, qss);
    return containerEl;
  }

  window.HelmNeuronXray = Object.freeze({
    mountSummaryPanel: mountSummaryPanel,
    openModal: openModal,
    renderIntoContainer: renderIntoContainer
  });
})();
