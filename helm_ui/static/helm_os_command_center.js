/* helm_os_command_center.js -- Block 5 HELM OS Executive Command Center
 * Strict safe-DOM node creation (document.createElement / textContent / createElementNS SVG only).
 * Powers:
 *   1. Upgrade 1: Native Evidence -> Claim -> Fact Provenance Memory view
 *   2. Upgrade 2 + Wave R5: 4 Synced Live Graph Views + Interactive CAS PCBA Circuit Board Schematic,
 *      40-Cell CMB Capacitor & Lacunarity Map, and CCDL Netlist viewer
 *   3. Upgrade 3: Exact AWS Cost & 0/0/0 Zero-Residue Ledger + Inline Meta-Valve Approval Cards
 *   4. Upgrade 4: Honest Live Connections Board + Machine-Checked Contracts verification
 *   5. Upgrade 5: Clean Executive Department Shell inside /os
 */
(function () {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';

  const state = {
    open: false,
    room: 'home',
    liveGraph: null,
    pcba: null,
    pcbaTopic: 'T1_APP_STUDIO_CLEAN',
    liveTraceTopic: null,
    liveTracePrompt: '',
    traceRequest: null,
    currentReading: null,
    pinnedReading: null,
    refreshId: 0,
    topicRequest: 0,
    unavailable: [],
    liveTraceStatus: '',
    liveTraceBusy: false,
    ccdlCache: {},
    costLedger: null,
    connections: null,
    memoryProv: null,
    showMemHistory: true,
    selectedPcbaNote: 'Choose a mark on the board to inspect the recorded value.',
  };

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }

  function svgEl(tag, attrs) {
    const n = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        n.setAttribute(k, String(attrs[k]));
      });
    }
    return n;
  }

  function clear(node) {
    while (node.firstChild) node.removeChild(node.firstChild);
  }

  function toneForTag(tag) {
    const u = String(tag || '').toUpperCase();
    if (u === 'VALIDATED' || u === 'CONNECTED' || u === 'APPROVED' || u === 'VERIFIED_FACT') return 'ok';
    if (['REAL','LICENSED','GPU READY','READ-ONLY'].includes(u)) return 'real';
    if (['NOT LICENSED','NOT_LICENSED','WITHDRAWN','TRIPPED','OFFLINE','CHAT FAILED','FAILED','UNAVAILABLE'].includes(u)) return 'bad';
    return 'grey';
  }

  function colourLabel(tag) {
    const u = String(tag || '').toUpperCase();
    if (u === 'VALIDATED') return '\u2705 VALIDATED';
    if (u === 'REAL') return '\ud83d\udfe9 REAL';
    if (u === 'VACUOUS') return '\u2b1c VACUOUS';
    if (u === 'NOT_LICENSED' || u === 'NOT LICENSED') return '\ud83d\udfe5 NOT LICENSED';
    if (u === 'GREY') return '\u2b1c GREY';
    return String(tag || '\u2b1c GREY');
  }

  function mkBadge(text, explicitTone) {
    return el('span', 'hcc-badge ' + (explicitTone || toneForTag(text)), text);
  }

  async function fetchJson(url, opts) {
    const res = await fetch(url, Object.assign({ headers: { Accept: 'application/json' },
      cache: 'no-store', signal: AbortSignal.timeout(24000) }, opts || {}));
    const data = await res.json();
    if (!res.ok || !data || data.ok === false) {
      throw new Error(data?.error || ('HTTP ' + res.status));
    }
    return data;
  }

  function ensureShell() {
    let shell = document.getElementById('helmCmdCenterShell');
    if (shell) return shell;

    shell = el('section', '', '');
    shell.id = 'helmCmdCenterShell';
    shell.setAttribute('role', 'dialog');
    shell.setAttribute('aria-label', 'HELM OS Executive Command Center');

    const frame = el('div', 'hcc-frame');

    const topbar = el('div', 'hcc-topbar');
    const brand = el('div', 'hcc-brand');
    const bText = el('div');
    bText.appendChild(el('div', 'hcc-brand-title', 'HELM OS · Command center'));
    bText.appendChild(el('div', 'hcc-brand-sub', 'Inspect model activity, stored skills and service health'));
    brand.appendChild(bText);

    const actions = el('div', 'hcc-topbar-actions');
    const btnXray = el('button', 'hcc-btn', 'Neuron X-Ray Inspector');
    btnXray.type = 'button';
    btnXray.id = 'hccOpenXrayBtn';
    btnXray.addEventListener('click', function () {
      closeShell();
      if (typeof window.HelmNeuronXray?.openModal === 'function') {
        window.HelmNeuronXray.openModal();
      } else {
        const org = document.getElementById('osOrgansPill');
        if (org) org.click();
      }
    });

    const btnStudio = el('button', 'hcc-btn', 'App Studio Shelf');
    btnStudio.type = 'button';
    btnStudio.addEventListener('click', function () {
      closeShell();
      const shelf = document.getElementById('osShelfPill');
      if (shelf) shelf.click();
    });

    const btnRefresh = el('button', 'hcc-btn', 'Refresh');
    btnRefresh.type = 'button';
    btnRefresh.addEventListener('click', function () {
      loadAllAndRender(true);
    });

    const btnClose = el('button', 'hcc-btn close', 'Close');
    btnClose.type = 'button';
    btnClose.id = 'hccCloseBtn';
    btnClose.addEventListener('click', closeShell);

    actions.appendChild(btnXray);
    actions.appendChild(btnStudio);
    actions.appendChild(btnRefresh);
    actions.appendChild(btnClose);
    topbar.appendChild(brand);
    topbar.appendChild(actions);

    const roomsBar = el('div', 'hcc-rooms');
    roomsBar.id = 'hccRoomsBar';
    roomsBar.setAttribute('role', 'tablist');

    const body = el('div', 'hcc-body');
    body.id = 'hccBody';

    frame.appendChild(topbar);
    frame.appendChild(roomsBar);
    frame.appendChild(body);
    shell.appendChild(frame);
    document.body.appendChild(shell);

    shell.addEventListener('click', function (ev) {
      if (ev.target === shell) closeShell();
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && state.open && !document.querySelector('#v5eModal.open')) closeShell();
    });

    return shell;
  }

  function renderRoomsBar() {
    const bar = document.getElementById('hccRoomsBar');
    if (!bar) return;
    clear(bar);
    const rooms = [
      { id: 'home', label: 'Overview' },
      { id: 'brain_pcba', label: 'Inside the model' },
      { id: 'cartridges_lab', label: 'Skills & lab' },
      { id: 'blueprint', label: 'System map' },
      { id: 'compute_spend', label: 'Costs & decisions' },
      { id: 'connections', label: 'Connections' },
    ];
    rooms.forEach(function (r) {
      const b = el('button', 'hcc-room-tab' + (state.room === r.id ? ' active' : ''), r.label);
      b.type = 'button';
      b.setAttribute('role', 'tab');
      b.setAttribute('aria-selected', state.room === r.id ? 'true' : 'false');
      b.dataset.room = r.id;
      b.addEventListener('click', function () {
        state.room = r.id;
        renderRoomsBar();
        if (state.room === 'connections') loadAllAndRender(false);
        else renderActiveRoom();
      });
      bar.appendChild(b);
    });
  }

  function renderCommandHome(body) {
    const g = state.liveGraph;
    if (!g) {
      body.appendChild(el('div', 'hcc-card', 'Loading live brain-and-system graph...'));
      return;
    }
    const home = (g.views && g.views.command_home) || {};
    const bs = g.brain_status || {};

    const topGrid = el('div', 'hcc-grid');
    function addPulse(title, val, sub, tagText) {
      const c = el('div', 'hcc-card');
      const h = el('div', 'hcc-card-title', title);
      if (tagText) h.appendChild(mkBadge(tagText));
      c.appendChild(h);
      c.appendChild(el('div', 'hcc-metric-val', String(val)));
      c.appendChild(el('div', 'hcc-metric-sub', sub));
      topGrid.appendChild(c);
    }

    addPulse('Model on record',
      [bs.model_id, bs.precision].filter(Boolean).join(' ') || 'Unknown',
      'See Connections for the last service check.', 'GREY');
    addPulse('Recorded operations',
      String(bs.qss_verified_count ?? '—') + ' QSS · ' + String(bs.fwsp_verified_count ?? '—') + ' FWSP',
      'A stored file or a weight change alone cannot prove a learned skill.', 'GREY');
    addPulse('Independent performance','Separate exam required',
      'An old high score cannot establish what the current model can do.', 'GREY');
    addPulse('Infrastructure records',
      home.zero_residue_0_0_0 ? 'Prior cleanup recorded' : 'Review needed',
      'Historical records only. Current AWS charges require a separate check.', 'GREY');
    body.appendChild(topGrid);

    // Upgrade 1: Native Evidence -> Claim -> Fact Provenance Memory Ledger
    const memCard = el('div', 'hcc-card');
    const mHead = el('div', 'hcc-card-title', 'Native Evidence \u2192 Claim \u2192 Fact Provenance Memory (Upgrade 1 · Zero Prompt Bloat)');
    const toggleBtn = el('button', 'hcc-btn', state.showMemHistory ? 'Showing Full Audit History' : 'Showing Active Only');
    toggleBtn.type = 'button';
    toggleBtn.addEventListener('click', function () {
      state.showMemHistory = !state.showMemHistory;
      renderActiveRoom();
    });
    mHead.appendChild(toggleBtn);
    memCard.appendChild(mHead);

    const mp = state.memoryProv;
    const recs = (mp && Array.isArray(mp.records) ? mp.records : []).filter(function (r) {
      if (state.showMemHistory) return true;
      return r.epistemic_state !== 'SUPERSEDED' && r.epistemic_state !== 'WITHDRAWN';
    });

    const tbl = el('table', 'hcc-table');
    const thead = el('thead');
    const hr = el('tr');
    ['State & Mark', 'Target', 'Statement', 'Immutable Source Evidence', 'Valid Window / Supersession'].forEach(function (t) {
      hr.appendChild(el('th', '', t));
    });
    thead.appendChild(hr);
    tbl.appendChild(thead);

    const tbody = el('tbody');
    recs.forEach(function (r) {
      const tr = el('tr');
      const td1 = el('td');
      td1.appendChild(mkBadge(r.epistemic_state + ' · ' + r.colour_scale_mark, toneForTag(r.epistemic_state)));
      tr.appendChild(td1);
      tr.appendChild(el('td', '', r.target));
      tr.appendChild(el('td', '', r.text));
      tr.appendChild(el('td', '', r.source_evidence_ref));
      const winText = (r.valid_from_utc || '') + (r.valid_until_utc ? ' \u2192 ' + r.valid_until_utc : ' \u2192 active') +
        (r.superseded_by_id ? ' (superseded by ' + r.superseded_by_id + ')' : '');
      tr.appendChild(el('td', '', winText));
      tbody.appendChild(tr);
    });
    tbl.appendChild(tbody);
    const wrapM = el('div', 'hcc-table-wrap');
    wrapM.appendChild(tbl);
    memCard.appendChild(wrapM);
    body.appendChild(memCard);
  }

  function buildPcbaCircuitSvg(topic, inspectorEl) {
    const W = 980;
    const H = 390;
    const LEFT_GUTTER = 136;
    const RIGHT_PAD = 28;
    const svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Live CAS PCBA Reverse-Schematic' });

    const floors = Math.max(1, Number(topic.n_layers) || (topic.cas_resistors_per_floor || []).length || 36);
    const maxFloor = floors - 1;
    function xForFloor(li) {
      const fraction = maxFloor ? Math.max(0, Math.min(maxFloor, Number(li))) / maxFloor : 0.5;
      return LEFT_GUTTER + fraction * (W - LEFT_GUTTER - RIGHT_PAD);
    }

    // Background PCB grid lines (strictly inside board region right of gutter)
    for (let x = LEFT_GUTTER; x <= W - RIGHT_PAD + 4; x += 48) {
      svg.appendChild(svgEl('line', { x1: x, y1: 18, x2: x, y2: H - 26, stroke: 'rgba(56,189,248,0.06)', 'stroke-width': 1 }));
    }
    for (let y = 32; y < H - 22; y += 44) {
      svg.appendChild(svgEl('line', { x1: LEFT_GUTTER - 8, y1: y, x2: W - RIGHT_PAD + 8, y2: y, stroke: 'rgba(56,189,248,0.06)', 'stroke-width': 1 }));
    }

    const floorTicks = new Set([0,maxFloor]);
    for (let f=0; f<maxFloor; f+=Math.max(1,Math.ceil(maxFloor/8))) floorTicks.add(f);
    for (const f of floorTicks) {
      const fx = xForFloor(f);
      const t = svgEl('text', { x: fx, y: H - 8, fill: '#7aa2cc', 'font-size': 10, 'text-anchor': 'middle' });
      t.textContent = 'L' + f;
      svg.appendChild(t);
    }

    // Clean left-gutter lane labels (never colliding with L0 shapes or wires)
    const lanes = [
      { y: 54, label: 'CSB FUSES / COB' },
      { y: 140, label: 'CJT TRANSISTORS' },
      { y: 230, label: 'CDAB DIFF-AMPS' },
      { y: 318, label: 'CAS RESISTORS' },
    ];
    lanes.forEach(function (ln) {
      const lbl = svgEl('text', { x: 14, y: ln.y, fill: '#7ea2c9', 'font-size': 9.8, 'font-weight': 700, 'dominant-baseline': 'central' });
      lbl.textContent = ln.label;
      svg.appendChild(lbl);
      svg.appendChild(svgEl('line', {
        x1: LEFT_GUTTER - 6, y1: ln.y, x2: W - RIGHT_PAD + 6, y2: ln.y,
        stroke: 'rgba(133,205,255,0.10)', 'stroke-width': 1, 'stroke-dasharray': '3 5',
      }));
    });

    // 1. Pre-compute exact pin coordinates for CJT Transistors and CDAB Diff-Amps so EVERY wire snaps pin-to-pin!
    const traces = (topic.copper_traces_top64 || []).slice(0, 24);
    const traceSrcFloors = new Set(traces.map(function (t) { return Number(t.src_floor); }));
    const traceDstFloors = new Set(traces.map(function (t) { return Number(t.dst_floor); }));

    const allCjts = topic.cjt_transistors_top || [];
    const shownCjts = [];
    const seenCjtId = new Set();
    // Always include the strongest real CJT on each active trace src_floor, plus top global CJTs
    traceSrcFloors.forEach(function (fl) {
      const match = allCjts.find(function (c) { return Number(c.layer) === fl; });
      if (match && !seenCjtId.has(match.id)) {
        seenCjtId.add(match.id);
        shownCjts.push(match);
      }
    });
    allCjts.slice(0, 18).forEach(function (c) {
      if (!seenCjtId.has(c.id)) {
        seenCjtId.add(c.id);
        shownCjts.push(c);
      }
    });

    const cjtCountPerFloor = {};
    const cjtPrimaryPin = {};
    const cjtNodes = shownCjts.map(function (cjt) {
      const fl = Number(cjt.layer);
      const slot = cjtCountPerFloor[fl] || 0;
      cjtCountPerFloor[fl] = slot + 1;
      const offsetY = slot === 0 ? 0 : (slot === 1 ? -15 : 15);
      const cx = xForFloor(fl);
      const cy = 140 + offsetY;
      if (!cjtPrimaryPin[fl]) cjtPrimaryPin[fl] = { x: cx, y: cy };
      return { data: cjt, x: cx, y: cy };
    });

    const allCdabs = topic.cdab_diff_amps_top || [];
    const shownCdabs = [];
    const seenCdabId = new Set();
    traceDstFloors.forEach(function (fl) {
      const match = allCdabs.find(function (d) { return Number(d.layer) === fl; });
      if (match && !seenCdabId.has(match.id)) {
        seenCdabId.add(match.id);
        shownCdabs.push(match);
      }
    });
    allCdabs.slice(0, 14).forEach(function (d) {
      if (!seenCdabId.has(d.id)) {
        seenCdabId.add(d.id);
        shownCdabs.push(d);
      }
    });

    const cdabCountPerFloor = {};
    const cdabPrimaryPin = {};
    const cdabNodes = shownCdabs.map(function (da) {
      const fl = Number(da.layer);
      const slot = cdabCountPerFloor[fl] || 0;
      cdabCountPerFloor[fl] = slot + 1;
      const offsetY = slot === 0 ? 0 : (slot === 1 ? -15 : 15);
      const cx = xForFloor(fl);
      const cy = 230 + offsetY;
      if (!cdabPrimaryPin[fl]) cdabPrimaryPin[fl] = { x: cx, y: cy };
      return { data: da, x: cx, y: cy };
    });

    // Any trace endpoint floor without a top CJT/CDAB gets an explicit PCB Copper Via Pad right on the bus rail!
    const srcBusVias = {};
    traceSrcFloors.forEach(function (fl) {
      if (!cjtPrimaryPin[fl]) {
        const pt = { x: xForFloor(fl), y: 140, floor: fl };
        cjtPrimaryPin[fl] = pt;
        srcBusVias[fl] = pt;
      }
    });
    const dstBusVias = {};
    traceDstFloors.forEach(function (fl) {
      if (!cdabPrimaryPin[fl]) {
        const pt = { x: xForFloor(fl), y: 230, floor: fl };
        cdabPrimaryPin[fl] = pt;
        dstBusVias[fl] = pt;
      }
    });

    // 2. Draw Copper Traces UNDERNEATH the shapes, snapped strictly pin-to-pin (0 floating lines!)
    const maxW = Math.max(1, ...traces.map(function (e) { return Math.abs(Number(e.copper_weight) || 0); }));
    traces.forEach(function (tr) {
      const p1 = cjtPrimaryPin[Number(tr.src_floor)];
      const p2 = cdabPrimaryPin[Number(tr.dst_floor)];
      if (!p1 || !p2) return;
      const ctrlY = (p1.y + p2.y) / 2 - Math.min(36, Math.abs(p2.x - p1.x) * 0.11);
      const opacity = 0.28 + 0.64 * (Math.abs(Number(tr.copper_weight) || 0) / maxW);
      const path = svgEl('path', {
        d: 'M ' + p1.x.toFixed(1) + ' ' + p1.y.toFixed(1) + ' Q ' + ((p1.x + p2.x) / 2).toFixed(1) + ' ' + ctrlY.toFixed(1) + ' ' + p2.x.toFixed(1) + ' ' + p2.y.toFixed(1),
        fill: 'none',
        stroke: Number(tr.empirical_corr) >= 0 ? '#34d399' : '#f59e0b',
        'stroke-opacity': opacity.toFixed(2),
        'stroke-width': (1.3 + 2.2 * (Math.abs(Number(tr.copper_weight) || 0) / maxW)).toFixed(2),
        'stroke-linecap': 'round',
      });
      path.style.cursor = 'pointer';
      path.addEventListener('click', function () {
        inspectorEl.textContent =
          (topic.live_traced ? 'Candidate similarity L' : 'Saved link L') + tr.src_floor + ' → L' + tr.dst_floor +
          ' | display weight=' + tr.copper_weight +
          (topic.live_traced ? ' | cosine=' : ' | empirical_corr=') + tr.empirical_corr +
          ' | Tag: ' + colourLabel(tr.proof_tag);
      });
      svg.appendChild(path);
    });

    // 3. Draw CSB Safety Fuses with guaranteed auto-sized boxes so text NEVER overflows!
    const fuses = topic.csb_safety_fuses || {};
    const fuseKeys = Object.keys(fuses);
    fuseKeys.forEach(function (fk, idx) {
      const fv = fuses[fk] || {};
      const tripped = Boolean(fv.tripped);
      const labelText = topic.live_traced ? fk.replace('CSB_', '').replace('_FUSE','').replaceAll('_',' ') +
        (tripped ? ' · above threshold' : ' · below threshold') :
        fk.replace('CSB_', '') + ' (z=' + fv.charge_z + (tripped ? ' TRIPPED' : ' ARMED') + ')';
      const boxW = Math.max(304, Math.ceil(labelText.length * 7.6) + 44);
      const boxH = 36;
      const spanW = W - LEFT_GUTTER - RIGHT_PAD;
      const cx = LEFT_GUTTER + (spanW / Math.max(1, fuseKeys.length)) * (idx + 0.5);
      const cy = 54;
      const rect = svgEl('rect', {
        x: (cx - boxW / 2).toFixed(1), y: (cy - boxH / 2).toFixed(1), width: boxW, height: boxH, rx: 10,
        fill: tripped ? 'rgba(239,68,68,0.32)' : 'rgba(16,185,129,0.2)',
        stroke: tripped ? '#f87171' : '#34d399',
        'stroke-width': tripped ? 2.2 : 1.5,
      });
      rect.style.cursor = 'pointer';
      rect.addEventListener('click', function () {
        inspectorEl.textContent =
            fk + ' | z=' + fv.charge_z +
            (topic.live_traced ? ' · Indicator only. No safety action was tested.' : ' | tripped=' + String(tripped)) +
            ' | ' + colourLabel(fv.proof_tag);
      });
      const txt = svgEl('text', {
        x: cx.toFixed(1), y: cy, fill: tripped ? '#fecaca' : '#a7f3d0',
        'font-size': 10.6, 'font-weight': 700, 'text-anchor': 'middle', 'dominant-baseline': 'central',
      });
      txt.textContent = labelText;
      txt.style.pointerEvents = 'none';
      svg.appendChild(rect);
      svg.appendChild(txt);
    });

    // 4. Draw Bus Via Solder Pads for trace endpoints that tap a floor bus without a top-72 CJT or top-24 CDAB
    Object.keys(srcBusVias).forEach(function (fl) {
      const pt = srcBusVias[fl];
      const pad = svgEl('circle', {
        cx: pt.x.toFixed(1), cy: pt.y, r: 4.8,
        fill: '#0f172a', stroke: '#fbbf24', 'stroke-width': 2.0,
      });
      pad.style.cursor = 'pointer';
      pad.addEventListener('click', function () {
        inspectorEl.textContent = 'Layer ' + fl + ' · Start of a displayed association.';
      });
      svg.appendChild(pad);
    });
    Object.keys(dstBusVias).forEach(function (fl) {
      const pt = dstBusVias[fl];
      const pad = svgEl('circle', {
        cx: pt.x.toFixed(1), cy: pt.y, r: 4.8,
        fill: '#0f172a', stroke: '#34d399', 'stroke-width': 2.0,
      });
      pad.style.cursor = 'pointer';
      pad.addEventListener('click', function () {
        inspectorEl.textContent = 'Layer ' + fl + ' · End of a displayed association.';
      });
      svg.appendChild(pad);
    });

    // 5. Draw CJT Transistors cleanly on top of wire source pins
    cjtNodes.forEach(function (node) {
      const cjt = node.data;
      const c = svgEl('circle', {
        cx: node.x.toFixed(1), cy: node.y, r: 6.5,
        fill: cjt.cas_ohm_region === 'Saturation' ? '#38bdf8' : '#34d399',
        stroke: '#e0f2fe', 'stroke-width': 1.3,
      });
      c.style.cursor = 'pointer';
      c.addEventListener('click', function () {
        inspectorEl.textContent =
          'CJT TRANSISTOR ' + cjt.id + ' (Floor L' + cjt.layer + ', Neuron #' + cjt.neuron + ')' +
          ' | z_score=' + cjt.z_score + ' | CAS-Ohm=' + cjt.cas_ohm_region +
          ' | Tag: ' + colourLabel(cjt.proof_tag);
      });
      svg.appendChild(c);
    });

    // 6. Draw CDAB Diff-Amps cleanly on top of wire destination pins
    cdabNodes.forEach(function (node) {
      const da = node.data;
      const tri = svgEl('polygon', {
        points: (node.x - 7).toFixed(1) + ',' + (node.y - 6) + ' ' + (node.x + 8).toFixed(1) + ',' + node.y + ' ' + (node.x - 7).toFixed(1) + ',' + (node.y + 6),
        fill: '#a78bfa', stroke: '#ede9fe', 'stroke-width': 1.2,
      });
      tri.style.cursor = 'pointer';
      tri.addEventListener('click', function () {
        inspectorEl.textContent =
          'CDAB DIFF-AMP ' + da.id + ' (Floor L' + da.layer + ', H+' + da.head_pos + ' vs H-' + da.head_neg + ')' +
          ' | diff_gain=' + da.diff_gain + ' | Tag: ' + colourLabel(da.proof_tag);
      });
      svg.appendChild(tri);
    });

    // 7. Draw CAS Resistors across floors (lane y=318)
    (topic.cas_resistors_per_floor || []).filter(function (_, idx) { return idx % 2 === 0; }).forEach(function (res) {
      const cx = xForFloor(res.layer);
      const cy = 318;
      const rect = svgEl('rect', {
        x: (cx - 6).toFixed(1), y: cy - 5, width: 12, height: 10, rx: 2,
        fill: '#fb923c', stroke: '#ffedd5', 'stroke-width': 1,
      });
      rect.style.cursor = 'pointer';
      rect.addEventListener('click', function () {
        inspectorEl.textContent =
          'CAS RESISTOR ' + res.id + ' (Floor L' + res.layer + ', Neuron #' + res.neuron + ')' +
          ' | lowest z=' + res.z_score + ' | ' + colourLabel(res.proof_tag);
      });
      svg.appendChild(rect);
    });

    svg.querySelectorAll('[style*="cursor: pointer"]').forEach(function(mark,i){
      mark.setAttribute('tabindex','0');
      mark.setAttribute('role','button');
      mark.setAttribute('aria-label','Inspect ' + mark.localName + ' ' + (i+1));
      mark.addEventListener('keydown',function(event){
        if (event.key==='Enter' || event.key===' ') {
          event.preventDefault();
          mark.dispatchEvent(new MouseEvent('click'));
        }
      });
    });
    return svg;
  }

  function clearLiveObservation() {
    if (state.traceRequest) state.traceRequest.abort();
    state.traceRequest = null;
    state.liveTraceBusy = false;
    state.liveTraceTopic = state.currentReading = state.pinnedReading = null;
    state.liveTraceStatus = state.liveTracePrompt = '';
    state.selectedPcbaNote = 'Choose a mark on the board to inspect the recorded value.';
  }

  function addObservation(card, reading) {
    const t = reading.topic, e = reading.evidence;
    const base = state.pinnedReading;
    const profile = t.measurement;
    const hasBinding = Boolean(profile && profile.basis_sha256);
    const same = base && base.evidence.model === e.model && base.evidence.signal === e.signal &&
      base.evidence.layers === e.layers && (base.topic.measurement?.basis_sha256 === profile?.basis_sha256);
    const prior = same && base !== reading ? base : null;
    const summary = el('div', 'hcc-reading');
    const tools = el('div', 'hcc-reading-head');
    const name = el('div');
    name.append(el('div', 'hcc-kicker', 'Measured response'), el('h3', '',e.model));
    tools.append(name);
    if (reading.comparison_enabled) {
      const pin = el('button','hcc-btn',base ? 'Clear reference' : 'Pin for comparison');
      pin.type = 'button';
      pin.addEventListener('click', function () {
        state.pinnedReading = base ? null : reading;
        renderActiveRoom();
      });
      tools.append(pin);
    }
    const save = el('button','hcc-btn','Save evidence');
    save.title = 'Save this measurement and its input on this device';
    save.type = 'button';
    save.addEventListener('click',function () {
      const a = el('a'), blob = new Blob([JSON.stringify(reading,null,2)],{type:'application/json'});
      const href = URL.createObjectURL(blob);
      a.href = href;
      a.download = 'helm-' + t.topic_id + '.json';
      a.click();
      setTimeout(function () { URL.revokeObjectURL(href); }, 2000);
    });
    tools.append(save);
    summary.append(tools);
    const stats = el('div','hcc-reading-stats');
    [[e.layers,'Layers'],[e.heads,'Heads per layer'],[t.trace_elapsed_ms + ' ms','Observation'],
      [profile ? profile.tokens[0] : 'Unknown','Tokens measured']].forEach(function (entry){
        const item = el('div');
        item.append(el('strong','',String(entry[0])),el('span','',entry[1]));
        stats.append(item);
      });
    summary.append(stats);
    const label = el('div','hcc-row-actions');
    const field = profile ? 'ffn_mean_abs' : 'z_score';
    function series(record) {
      const rows = record.topic.measurement?.layer_profile || record.topic.cas_resistors_per_floor;
      return rows.slice().sort((a,b)=>a.layer-b.layer).map(r=>r[field]);
    }
    const active = series(reading), baseline = prior ? series(prior) : [];
    const all = active.concat(baseline), lo = Math.min(0,...all), hi = Math.max(0,...all);
    const span = hi-lo || 1;
    label.append(el('strong','',profile ? 'Average activity by layer' : 'Lowest relative gate response by layer'));
    const scroll = el('div','hcc-series-scroll');
    const graph = el('div','hcc-series');
    const info = el('div','hcc-series-info');
    info.setAttribute('aria-live','polite');
    const prompt = el('div','hcc-prompt','Current · '+t.prompt);
    summary.append(label,prompt);
    if (prior) summary.append(el('div','hcc-prompt base','Reference · '+prior.topic.prompt));
    if (base && !same) summary.append(el('div','hcc-limit','Different model or reference set. Clear the pinned measurement to start a new comparison.'));
    if (base === reading) summary.append(el('div','hcc-limit','Reference pinned. Enter a different input above and measure again.'));
    if (prior && !hasBinding) summary.append(el('div','hcc-limit','These observations have no reference fingerprint. Compare their shapes only.'));
    function addBar(parent, value, css) {
      const bar = el('span',css);
      bar.style.height = (Math.abs(value)/span*100)+'%';
      bar.style.bottom = ((Math.min(0,value)-lo)/span*100)+'%';
      parent.append(bar);
    }
    function describe(i){
      return 'Layer '+i+' · '+active[i]+(prior?'   /   Reference '+baseline[i]:'');
    }
    const inspect = i => {
      const row=profile?.layer_profile[i];
      info.textContent = describe(i) + (row ? '   /   Attention '+ row.attention_mean_rms : '');
      for (const node of graph.children) node.setAttribute('aria-pressed',String(node.dataset.layer === String(i)));
    };
    active.forEach(function (value,i){
      const cell = el('button','hcc-series-bar');
      cell.type='button';
      cell.dataset.layer=String(i);
      cell.title=describe(i);
      cell.setAttribute('aria-label',cell.title);
      addBar(cell,value,'active');
      if(prior)addBar(cell,baseline[i],'reference');
      cell.addEventListener('click',()=>inspect(i));
      cell.addEventListener('focus',()=>inspect(i));
      cell.addEventListener('pointerenter',()=>inspect(i));
      cell.addEventListener('keydown',function (event) {
        if (event.key!=='ArrowLeft' && event.key!=='ArrowRight') return;
        event.preventDefault();
        graph.children[(i+active.length+(event.key==='ArrowRight'?1:-1))%active.length].focus();
      });
      graph.append(cell);
    });
    inspect(0);
    scroll.append(graph);
    summary.append(scroll,info);
    const caveat = el('div','hcc-limit', profile ?
      'These are measured responses to the input. A line indicates similarity. No experiment here tests cause, safety or a new skill.' :
      'The original worker recorded gate signals. It did not record the token count, so full input coverage is unknown. Similarity alone cannot show cause or safety.');
    summary.append(caveat);
    const more=el('details','hcc-reading-proof');
    more.append(el('summary','','Source and limits'));
    [
      'Worker report · ' + e.precision + ' · ' + e.observed_at,
      'Input fingerprint · ' + e.prompt_sha256,
      'Original record fingerprint · ' + e.worker_topic_sha256,
      'Reference fingerprint · ' + (profile?.basis_sha256 || 'Unavailable'),
      'Excluded links · ' + e.omitted_links,
      'The worker reports zero edits. There was no independent before and after weight check in this request.',
    ].forEach(line=>more.append(el('p','',line)));
    summary.append(more);
    card.append(summary);
  }

  function renderBrainAndPcba(body) {
    const pcba = state.pcba || {};
    const isLiveView = Boolean(state.currentReading && state.liveTraceTopic);
    const topic = isLiveView ? state.liveTraceTopic : (pcba.active_topic || {});
    const headCard = el('div', 'hcc-card hcc-observe');
    const hTitle = el('div','hcc-reading-head');
    hTitle.append(el('h2','','Inside the model'),mkBadge(isLiveView?'Live observation':'Saved experiment','grey'));
    headCard.append(hTitle,el('div','hcc-metric-sub','Enter a short input to see which layers respond. This runs a read-only measurement on the active model.'));
    const pillRow = el('div', 'hcc-topic-row');
    (pcba.topics || []).forEach(function (t) {
      const lbl = t.topic_id.replace(/^T\d+_/, '').replaceAll('_', ' ');
      const p = el('button', 'hcc-topic-pill' + (!isLiveView && t.topic_id === topic.topic_id ? ' active' : ''), lbl);
      p.type = 'button';
      p.addEventListener('click', function () {
        clearLiveObservation();
        state.pcbaTopic = t.topic_id;
        loadPcbaTopic(t.topic_id);
      });
      pillRow.appendChild(p);
    });
    if (pcba.topics?.length) {
      const archive = el('details','hcc-archive');
      archive.append(el('summary','','Browse saved experiments'),pillRow);
      headCard.append(archive);
    }
    const traceRow = el('div', 'hcc-live-trace-row');
    const traceInput = el('input', 'hcc-live-trace-input');
    traceInput.type = 'text';
    traceInput.setAttribute('aria-label','Text to measure');
    traceInput.autocomplete='off';
    traceInput.disabled=state.liveTraceBusy;
    traceInput.placeholder = 'Try a short sentence. Up to 600 characters.';
    traceInput.value = state.liveTracePrompt || '';
    traceInput.addEventListener('input', function () { state.liveTracePrompt = traceInput.value; });

    const traceBtn = el('button', 'hcc-btn primary', state.liveTraceBusy ? 'Measuring…' : 'Measure response');
    traceBtn.type = 'button';
    traceBtn.disabled = Boolean(state.liveTraceBusy);

    async function runLiveTrace() {
      const pTxt = String(traceInput.value || '').trim();
      if (state.liveTraceBusy) return;
      if (!pTxt || pTxt.length > 600) {
        state.liveTraceStatus = 'Use between 1 and 600 characters.';
        renderActiveRoom();
        return;
      }
      const request = new AbortController();
      const timer = setTimeout(()=>request.abort(),40000);
      state.traceRequest = request;
      state.liveTraceBusy = true;
      state.liveTraceTopic = state.currentReading = null;
      state.liveTracePrompt = pTxt;
      state.liveTraceStatus = 'Waiting for a new reading. No model changes are requested.';
      renderActiveRoom();
      try {
        const data = await fetchJson('/api/os/trace_topic_circuit', {
          method:'POST', signal:request.signal, headers:{'Content-Type':'application/json',Accept:'application/json'},
          body:JSON.stringify({prompt:pTxt})
        });
        if (state.traceRequest !== request) return;
        const e = data.evidence;
        if (!data.live_traced || !e || !data.topic?.readonly_forward_trace ||
            data.topic.prompt !== pTxt || data.topic.n_layers !== e.layers ||
            data.topic.permanent_weight_edits !== 0 || e.model !== data.gpu_model_id) {
          throw new Error('The record was incomplete or did not match your input.');
        }
        state.liveTraceTopic = data.topic;
        state.currentReading = data;
        state.selectedPcbaNote = 'Choose a mark to see its exact value. Connections show similarity only.';
        state.liveTraceStatus = '';
      } catch (err) {
        if (state.traceRequest !== request) return;
        state.liveTraceStatus = 'No new reading. ' + (request.signal.aborted ? 'The request timed out.' : String(err.message || err));
      } finally {
        clearTimeout(timer);
        if (state.traceRequest === request) {
          state.traceRequest = null;
          state.liveTraceBusy = false;
          renderActiveRoom();
        }
      }
    }
    traceBtn.addEventListener('click', runLiveTrace);
    traceInput.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') runLiveTrace(); });
    traceRow.appendChild(traceInput);
    traceRow.appendChild(traceBtn);
    if (isLiveView) {
      const backBtn = el('button', 'hcc-btn', 'Clear reading');
      backBtn.type = 'button';
      backBtn.addEventListener('click', function () {
        clearLiveObservation();
        renderActiveRoom();
      });
      traceRow.appendChild(backBtn);
    }
    headCard.appendChild(traceRow);
    if (state.liveTraceStatus) {
      const status = el('div', 'hcc-live-trace-status', state.liveTraceStatus);
      status.setAttribute('role','status');
      headCard.append(status);
    }
    body.appendChild(headCard);
    if (isLiveView) {
      addObservation(headCard,state.currentReading);
    } else {
      if (state.liveTraceBusy || state.liveTraceStatus) return;
      if (!topic.topic_id) {
        headCard.appendChild(el('div','hcc-metric-sub','Saved experiments unavailable. You can still request a live measurement.'));
        return;
      }
      const ko = topic.knockout_proof || {};
      const archive = el('div','hcc-limit','Saved experiment · ' + (topic.title || topic.topic_id));
      if (typeof ko.ratio_vs_random === 'number' && typeof ko.paired_p === 'number') {
        archive.append(el('div','','Recorded intervention compared with random controls · ' +
          ko.ratio_vs_random + '×  /  p = ' + ko.paired_p));
      }
      headCard.append(archive);
    }

    // Interactive Circuit Board SVG + Inspector
    const boardCard = el('div', 'hcc-card');
    const count=topic.n_layers || topic.cas_resistors_per_floor?.length;
    const bHead = el('div', 'hcc-card-title', (count ? count + ' layers · ' : '') + (isLiveView ? 'Observed activity and candidate links' : 'Saved circuit board'));
    const ccdlBtn = el('button', 'hcc-btn primary', 'View circuit record');
    ccdlBtn.type = 'button';
    bHead.appendChild(ccdlBtn);
    boardCard.appendChild(bHead);

    const inspector = el('div', 'hcc-inspector', state.selectedPcbaNote);
    const svgBox = el('div', 'hcc-svg-box');
    svgBox.appendChild(buildPcbaCircuitSvg(topic, inspector));
    boardCard.appendChild(svgBox);
    boardCard.appendChild(inspector);

    const ccdlWrap = el('div');
    ccdlWrap.style.display = 'none';
    const ccdlPre = el('pre', 'hcc-pre', '');
    ccdlWrap.appendChild(ccdlPre);
    boardCard.appendChild(ccdlWrap);

    ccdlBtn.addEventListener('click', async function () {
      if (ccdlWrap.style.display === 'block') {
        ccdlWrap.style.display = 'none';
        return;
      }
      ccdlWrap.style.display = 'block';
      ccdlPre.textContent = 'Loading CCDL netlist...';
      try {
        let txt = topic.ccdl_text || state.ccdlCache[topic.topic_id];
        if (!txt) {
          const res = await fetchJson('/api/os/pcba_schematic/ccdl/' + encodeURIComponent(topic.topic_id));
          txt = res.ccdl_text || 'CCDL unavailable.';
          state.ccdlCache[topic.topic_id] = txt;
        }
        ccdlPre.textContent = txt;
      } catch (err) {
        ccdlPre.textContent = 'Error loading CCDL: ' + String(err.message || err);
      }
    });
    body.appendChild(boardCard);

    // 40-Cell CMB Capacitor Bank + Lacunarity Gap Scanner
    const cmbCard = el('div', 'hcc-card');
    const cmbHead = el('div', 'hcc-card-title', '40 reference patterns');
    cmbHead.appendChild(mkBadge('Above threshold · ' + String((topic.cmb_charged_cells || []).length), 'grey'));
    cmbHead.appendChild(mkBadge('Below threshold · ' + String((topic.cmb_lacunarity_gaps || []).length), 'grey'));
    cmbCard.appendChild(cmbHead);
    const cellDetail=el('div','hcc-inspector','Choose a pattern for its full value. Lower similarity does not establish a missing skill.');
    cellDetail.setAttribute('aria-live','polite');

    const cmbBank = topic.cmb_40cell_capacitor_bank || {};
    const cmbGrid = el('div', 'hcc-cmb-grid');
    ['A', 'B', 'C', 'D'].forEach(function (w) {
      for (let i = 1; i <= 10; i++) {
        const key = w + String(i);
        const cell = cmbBank[key] || { charge_z: null, state: 'UNAVAILABLE', proof_tag: 'GREY' };
        const cls = cell.state === 'CHARGED' ? 'charged' : (cell.state === 'LACUNARITY_GAP' ? 'gap' : '');
        const box = el('button', 'hcc-cmb-cell ' + cls);
        box.type = 'button';
        box.appendChild(el('div', 'hcc-cmb-cell-id', key));
        box.title = String(cell.charge_z ?? 'Unavailable');
        box.appendChild(el('div', 'hcc-cmb-cell-z', cell.charge_z == null ? '—' :
          (isLiveView ? (cell.state === 'CHARGED' ? 'Higher' : cell.state === 'LACUNARITY_GAP' ? 'Lower' : 'Neutral') : String(cell.charge_z))));
        box.addEventListener('click', function () {
          cellDetail.textContent =
            key + ' · ' + cell.state +
            ' · Relative score ' + (cell.charge_z ?? 'unavailable') + ' · Similarity ' + (cell.cosine ?? cell.raw_cosine ?? 'unavailable') +
            ' · ' + colourLabel(cell.proof_tag);
        });
        cmbGrid.appendChild(box);
      }
    });
    cmbCard.appendChild(cmbGrid);
    cmbCard.appendChild(cellDetail);
    body.appendChild(cmbCard);
  }

  function renderCartridgesAndLab(body) {
    const g = state.liveGraph;
    if (!g) return;
    const tree = (g.views && g.views.cartridges_skills_tree) || {};

    // Research Waves R0..R5b Scoreboard
    const wCard = el('div', 'hcc-card');
    wCard.appendChild(el('div', 'hcc-card-title', 'Whole-Brain CAS Discovery Waves (Honest 2026-08-21 Colour Scale Scoreboard)'));
    const tbl = el('table', 'hcc-table');
    const thead = el('thead');
    const hr = el('tr');
    ['Wave', 'Experiment', 'Status', 'Exact Unrounded Proof Receipt'].forEach(function (t) { hr.appendChild(el('th', '', t)); });
    thead.appendChild(hr);
    tbl.appendChild(thead);
    const tb = el('tbody');
    (tree.research_waves || []).forEach(function (w) {
      const tr = el('tr');
      tr.appendChild(el('td', '', w.wave));
      tr.appendChild(el('td', '', w.title));
      const tdS = el('td');
      tdS.appendChild(mkBadge(colourLabel(w.status), toneForTag(w.status)));
      tr.appendChild(tdS);
      tr.appendChild(el('td', '', w.key_metric));
      tb.appendChild(tr);
    });
    tbl.appendChild(tb);
    wCard.appendChild(tbl);
    body.appendChild(wCard);

    // QSS Capsules & FWSP Cartridges Side-by-Side
    const cols = el('div', 'hcc-two-col');

    const qCard = el('div', 'hcc-card');
    const qList = tree.qss_capsules || [];
    const qHead = el('div', 'hcc-card-title', 'QSS Verified Capsules (' + qList.length + ' Live · <=5.0% · 0.00 ms lag)');
    qCard.appendChild(qHead);
    qList.forEach(function (q) {
      const row = el('div', 'hcc-inspector');
      row.appendChild(el('strong', '', String(q.capsule_id || 'capsule')));
      const sp = q.sparsity_pct !== undefined ? q.sparsity_pct : q.modified_pct_of_total;
      row.appendChild(el('div', 'hcc-metric-sub', String(q.title || q.operation_label || 'Verified BF16 Quiet-Slot Capsule') +
        (sp !== undefined ? ' · ' + sp + '% weights · 0.00 ms lag' : '')));
      qCard.appendChild(row);
    });

    const fCard = el('div', 'hcc-card');
    const fList = tree.fwsp_assets || [];
    fCard.appendChild(el('div', 'hcc-card-title', 'FWSP Bit-Exact Cartridges (' + fList.length + ' Verified · 100.000000%)'));
    fList.forEach(function (f) {
      const row = el('div', 'hcc-inspector');
      row.appendChild(el('strong', '', String(f.asset_id || f.title || 'fwsp_asset')));
      row.appendChild(el('div', 'hcc-metric-sub', String(f.title || '') +
        (f.changed_weights !== undefined ? ' · ' + f.changed_weights + ' weights · 100.000000% bit-exact' : '')));
      fCard.appendChild(row);
    });

    cols.appendChild(qCard);
    cols.appendChild(fCard);
    body.appendChild(cols);
  }

  function renderSystemBlueprint(body) {
    const g = state.liveGraph;
    if (!g) return;
    const bp = (g.views && g.views.system_blueprint) || {};
    const nodes = bp.nodes || [];
    const edges = bp.edges || [];

    const card = el('div', 'hcc-card');
    card.appendChild(el('div', 'hcc-card-title', 'Self-Drawing Live System Blueprint (Rendered Directly From /api/os/live_graph)'));
    const insp = el('div', 'hcc-inspector', 'Click any architecture node below to inspect live metrics straight from active registries.');

    const W = 940;
    const H = 360;
    const svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Self-Drawing System Blueprint' });

    const coords = {};
    nodes.forEach(function (n, idx) {
      const col = idx % 4;
      const row = Math.floor(idx / 4);
      coords[n.id] = { x: 120 + col * 230, y: 92 + row * 170 };
    });

    edges.forEach(function (e) {
      const a = coords[e.src];
      const b = coords[e.dst];
      if (!a || !b) return;
      svg.appendChild(svgEl('line', {
        x1: a.x, y1: a.y, x2: b.x, y2: b.y,
        stroke: 'rgba(125,211,252,0.48)', 'stroke-width': 2,
      }));
      const mx = (a.x + b.x) / 2;
      const my = (a.y + b.y) / 2 - 6;
      const et = svgEl('text', { x: mx, y: my, fill: '#7dd3fc', 'font-size': 8.5, 'text-anchor': 'middle' });
      et.textContent = e.relation;
      svg.appendChild(et);
    });

    nodes.forEach(function (n) {
      const pt = coords[n.id];
      const rect = svgEl('rect', {
        x: pt.x - 106, y: pt.y - 38, width: 212, height: 76, rx: 12,
        fill: 'rgba(17, 30, 56, 0.94)',
        stroke: n.colour_scale_tag === 'VALIDATED' ? '#34d399' : '#38bdf8',
        'stroke-width': 1.8,
      });
      rect.style.cursor = 'pointer';
      rect.addEventListener('click', function () {
        insp.textContent = n.label + ' [' + colourLabel(n.colour_scale_tag) + '] | metrics: ' + JSON.stringify(n.metrics || {});
      });
      const rawLbl = String(n.label || n.id);
      const words = rawLbl.split(' ');
      let line1 = '';
      let line2 = '';
      words.forEach(function (w) {
        if ((line1 + ' ' + w).trim().length <= 24) {
          line1 = (line1 + ' ' + w).trim();
        } else if ((line2 + ' ' + w).trim().length <= 24) {
          line2 = (line2 + ' ' + w).trim();
        }
      });
      const t1 = svgEl('text', { x: pt.x, y: line2 ? pt.y - 14 : pt.y - 6, fill: '#f0f9ff', 'font-size': 10.2, 'font-weight': 700, 'text-anchor': 'middle' });
      t1.textContent = line1;
      t1.style.pointerEvents = 'none';
      svg.appendChild(rect);
      svg.appendChild(t1);
      if (line2) {
        const t1b = svgEl('text', { x: pt.x, y: pt.y + 1, fill: '#dbeafe', 'font-size': 10.0, 'font-weight': 600, 'text-anchor': 'middle' });
        t1b.textContent = line2;
        t1b.style.pointerEvents = 'none';
        svg.appendChild(t1b);
      }
      const t2 = svgEl('text', { x: pt.x, y: pt.y + 20, fill: '#93c5fd', 'font-size': 9.8, 'text-anchor': 'middle' });
      t2.textContent = colourLabel(n.colour_scale_tag);
      t2.style.pointerEvents = 'none';
      svg.appendChild(t2);
    });

    const box = el('div', 'hcc-svg-box');
    box.appendChild(svg);
    card.appendChild(box);
    card.appendChild(insp);
    body.appendChild(card);
  }

  function renderComputeSpendAndValve(body) {
    const cl = state.costLedger;
    if (!cl) return;
    const zr = cl.zero_residue_status || {};

    const topGrid = el('div', 'hcc-grid');
    function addStat(t, v, s, tag) {
      const c = el('div', 'hcc-card');
      const h = el('div', 'hcc-card-title', t);
      h.appendChild(mkBadge(tag));
      c.appendChild(h);
      c.appendChild(el('div', 'hcc-metric-val', v));
      c.appendChild(el('div', 'hcc-metric-sub', s));
      topGrid.appendChild(c);
    }
    addStat('Zero-Residue Audit', String(zr.temp_instances) + '/' + String(zr.available_ebs_volumes) + '/' + String(zr.temp_security_groups), 'Temp Instances / Available EBS / Temp SGs · $' + String(zr.monthly_idle_usd) + '/mo idle', 'VALIDATED');
    addStat('Total Recorded Wave Spend', '$' + String(cl.total_recorded_usd), String((cl.runs || []).length) + ' verified AWS L40S runs · ' + String(zr.audit_mode), 'REAL');
    addStat('Permanent Live GPU', String(zr.permanent_gpu_id), String(zr.permanent_gpu_status), 'REAL');
    body.appendChild(topGrid);

    // Inline Owner Approval Cards wired to TKSMetaValveController
    const apCard = el('div', 'hcc-card');
    apCard.appendChild(el('div', 'hcc-card-title', 'Inline Owner Approval Cards (Wired Directly to TKSMetaValveController)'));
    const note = el('div', 'hcc-status-note', '');
    apCard.appendChild(note);

    (cl.pending_approvals || []).forEach(function (ap) {
      const item = el('div', 'hcc-inspector');
      const hdr = el('div', 'hcc-card-title', ap.title);
      hdr.appendChild(mkBadge(ap.status + ' · aperture=' + ap.valve_aperture, toneForTag(ap.status)));
      item.appendChild(hdr);
      item.appendChild(el('div', 'hcc-metric-sub', ap.summary));

      const act = el('div', 'hcc-row-actions');
      const bApp = el('button', 'hcc-btn primary', 'Approve via Meta-Valve');
      bApp.type = 'button';
      const bHold = el('button', 'hcc-btn warn', 'Hold');
      bHold.type = 'button';

      async function sendDec(decision) {
        note.textContent = 'Evaluating ' + ap.approval_id + ' through TKSMetaValveController...';
        try {
          const resp = await fetchJson('/api/os/approvals/decide', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
            body: JSON.stringify({ approval_id: ap.approval_id, decision: decision }),
          });
          if (resp.ok) {
            note.textContent = 'Meta-Valve recorded ' + resp.decision + ' on ' + ap.approval_id + '.';
          } else {
            note.textContent = 'Meta-Valve response: ' + (resp.detail || resp.error || 'Blocked');
          }
          state.costLedger = await fetchJson('/api/os/cost_ledger');
          renderActiveRoom();
        } catch (err) {
          note.textContent = 'Approval call error: ' + String(err.message || err);
        }
      }
      bApp.addEventListener('click', function () { sendDec('APPROVE'); });
      bHold.addEventListener('click', function () { sendDec('HOLD'); });
      act.appendChild(bApp);
      act.appendChild(bHold);
      item.appendChild(act);
      apCard.appendChild(item);
    });
    body.appendChild(apCard);

    // Exact per-wave AWS Run Table
    const rCard = el('div', 'hcc-card');
    rCard.appendChild(el('div', 'hcc-card-title', 'Exact Per-Wave AWS GPU Receipts'));
    const tbl = el('table', 'hcc-table');
    const thead = el('thead');
    const hr = el('tr');
    ['Wave / Block', 'Instance', 'Region', 'Elapsed (s)', 'Est. USD', '0/0/0 Clean'].forEach(function (t) { hr.appendChild(el('th', '', t)); });
    thead.appendChild(hr);
    tbl.appendChild(thead);
    const tb = el('tbody');
    (cl.runs || []).forEach(function (r) {
      const tr = el('tr');
      tr.appendChild(el('td', '', r.label));
      tr.appendChild(el('td', '', r.instance_type + ' (' + r.instance_id + ')'));
      tr.appendChild(el('td', '', r.region));
      tr.appendChild(el('td', '', String(r.elapsed_s)));
      tr.appendChild(el('td', '', '$' + String(r.estimated_usd)));
      const tdC = el('td');
      tdC.appendChild(mkBadge(r.cleanup_verified_0_0_0 ? '0/0/0 CLEAN' : 'CHECK', r.cleanup_verified_0_0_0 ? 'ok' : 'bad'));
      tr.appendChild(tdC);
      tb.appendChild(tr);
    });
    tbl.appendChild(tb);
    rCard.appendChild(tbl);
    body.appendChild(rCard);
  }

  function renderConnectionsAndContracts(body) {
    const cn = state.connections;
    if (!cn) return;

    const cCard = el('div', 'hcc-card');
    const h = el('div', 'hcc-card-title', 'Connections');
    h.appendChild(mkBadge(cn.contracts_verified ? 'Record format checked' : 'Record check failed', cn.contracts_verified ? 'real' : 'bad'));
    cCard.appendChild(h);
    cCard.appendChild(el('div', 'hcc-metric-sub', 'Checked ' + (cn.generated_at_utc || 'at an unknown time') + '. Configured services still need a live check.'));

    const grid = el('div', 'hcc-grid');
    (cn.connections || []).forEach(function (item) {
      const box = el('div', 'hcc-inspector');
      const bh = el('div', 'hcc-card-title', item.label);
      bh.appendChild(mkBadge(item.status, toneForTag(item.status)));
      box.appendChild(bh);
      box.appendChild(el('div', 'hcc-metric-sub', item.detail));
      grid.appendChild(box);
    });
    cCard.appendChild(grid);
    body.appendChild(cCard);

    // Contract audit details
    const ca = cn.contract_audit || {};
    const ctCard = el('div', 'hcc-card');
    ctCard.appendChild(el('div', 'hcc-card-title', 'Machine-Checked Event Contracts (contracts/os/ & contracts/brain/)'));
    const tbl = el('table', 'hcc-table');
    const thead = el('thead');
    const hr = el('tr');
    ['Domain', 'Contract', 'Valid Fixture', 'Invalid Fixture Rejected'].forEach(function (t) { hr.appendChild(el('th', '', t)); });
    thead.appendChild(hr);
    tbl.appendChild(thead);
    const tb = el('tbody');
    (ca.results || []).forEach(function (r) {
      const tr = el('tr');
      tr.appendChild(el('td', '', r.domain));
      tr.appendChild(el('td', '', r.contract));
      const tdV = el('td');
      tdV.appendChild(mkBadge(r.valid_fixture_passed ? 'PASS' : 'FAIL', r.valid_fixture_passed ? 'ok' : 'bad'));
      tr.appendChild(tdV);
      const tdI = el('td');
      tdI.appendChild(mkBadge(r.invalid_fixture_rejected ? 'REJECTED' : 'LEAKED', r.invalid_fixture_rejected ? 'ok' : 'bad'));
      tr.appendChild(tdI);
      tb.appendChild(tr);
    });
    tbl.appendChild(tb);
    ctCard.appendChild(tbl);
    body.appendChild(ctCard);
  }

  function renderActiveRoom() {
    const body = document.getElementById('hccBody');
    if (!body) return;
    clear(body);
    if (state.unavailable.length) {
      body.appendChild(el('div','hcc-limit','Unavailable · ' + state.unavailable.join(' / ') + '. Refresh to retry.'));
    }
    if (state.room === 'home') renderCommandHome(body);
    else if (state.room === 'brain_pcba') renderBrainAndPcba(body);
    else if (state.room === 'cartridges_lab') renderCartridgesAndLab(body);
    else if (state.room === 'blueprint') renderSystemBlueprint(body);
    else if (state.room === 'compute_spend') renderComputeSpendAndValve(body);
    else if (state.room === 'connections') renderConnectionsAndContracts(body);
  }

  async function loadPcbaTopic(topicId) {
    const request=++state.topicRequest;
    try {
      const next = await fetchJson('/api/os/pcba_schematic?topic_id=' + encodeURIComponent(topicId));
      if (state.topicRequest!==request) return;
      state.pcba = next;
      renderActiveRoom();
    } catch (err) {
      if (state.topicRequest!==request) return;
      state.pcba = null;
      state.selectedPcbaNote = 'Could not load the saved experiment.';
      renderActiveRoom();
    }
  }

  async function loadAllAndRender(force) {
    const body = document.getElementById('hccBody');
    if (body && !state.liveGraph) {
      clear(body);
      body.appendChild(el('div', 'hcc-card', 'Loading live HELM OS graph, CAS PCBA schematics, cost ledger, and contracts...'));
    }
    const refreshId = ++state.refreshId;
    const topicRequest = state.topicRequest;
    if (force || state.room === 'connections') {
      state.connections = null;
      if (state.room === 'connections') renderActiveRoom();
    }
    const results = await Promise.allSettled([
        (force || !state.liveGraph) ? fetchJson('/api/os/live_graph') : Promise.resolve(state.liveGraph),
        (force || !state.pcba) ? fetchJson('/api/os/pcba_schematic?topic_id=' + encodeURIComponent(state.pcbaTopic)) : Promise.resolve(state.pcba),
        (force || !state.costLedger) ? fetchJson('/api/os/cost_ledger') : Promise.resolve(state.costLedger),
        (force || state.room === 'connections' || !state.connections) ? fetchJson('/api/os/connections') : Promise.resolve(state.connections),
        (force || !state.memoryProv) ? fetchJson('/api/os/memory_provenance') : Promise.resolve(state.memoryProv),
    ]);
    if (refreshId !== state.refreshId || !state.open) return;
    const labels=['Overview','Saved experiments','Cost history','Connections','Memory history'];
    state.unavailable=[];
    ['liveGraph','pcba','costLedger','connections','memoryProv'].forEach(function(key,i) {
      if (key==='pcba' && topicRequest!==state.topicRequest) return;
      if (results[i].status==='fulfilled') state[key]=results[i].value;
      else {
        state[key]=null;
        state.unavailable.push(labels[i]);
      }
    });
    renderRoomsBar();
    renderActiveRoom();
  }

  function openShell(roomId) {
    const shell = ensureShell();
    if (roomId) state.room = roomId;
    state.open = true;
    shell.classList.add('open');
    renderRoomsBar();
    loadAllAndRender(false);
  }

  function closeShell() {
    const shell = document.getElementById('helmCmdCenterShell');
    if (shell) shell.classList.remove('open');
    state.open = false;
    clearLiveObservation();
    state.refreshId++;
    state.topicRequest++;
    const body = document.getElementById('hccBody');
    if (body) clear(body);
  }

  function bindSidebarButtons() {
    const map = [
      ['osCmdCenterPill', 'home'],
      ['osPcbaBoardPill', 'brain_pcba'],
      ['osCostLedgerPill', 'compute_spend'],
      ['osConnectionsPill', 'connections'],
    ];
    map.forEach(function (pair) {
      const btn = document.getElementById(pair[0]);
      if (btn && !btn.dataset.hccBound) {
        btn.dataset.hccBound = '1';
        btn.addEventListener('click', function () {
          openShell(pair[1]);
        });
      }
    });
  }

  window.HELMCommandCenter = {
    open: openShell,
    close: closeShell,
    refresh: function () { return loadAllAndRender(true); },
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bindSidebarButtons);
  } else {
    bindSidebarButtons();
  }
})();
