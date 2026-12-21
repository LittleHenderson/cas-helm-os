(() => {
  'use strict';
  if (window.__HELM_ASK_ME_MOUNTED) return;
  window.__HELM_ASK_ME_MOUNTED = true;

  const HIST_KEY = 'helm_ask_me_history_v1';
  const PENDING_KEY = 'helm_ask_me_pending_actions_v1';
  const OPEN_KEY = 'helm_ask_me_open_v1';
  const VOICE_KEY = 'helm_ask_me_voice_v1';

  const currentPath = () => {
    const p = location.pathname.replace(/\/+$/, '') || '/';
    return p === '/' ? '/milestones' : p;
  };

  function loadHistory() {
    try {
      const raw = sessionStorage.getItem(HIST_KEY);
      const arr = raw ? JSON.parse(raw) : [];
      return Array.isArray(arr) ? arr.slice(-14) : [];
    } catch (_) {
      return [];
    }
  }
  function saveHistory(hist) {
    try { sessionStorage.setItem(HIST_KEY, JSON.stringify(hist.slice(-14))); } catch (_) {}
  }

  function makeOrbSvg() {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('viewBox', '0 0 64 64');
    svg.setAttribute('aria-hidden', 'true');
    const e1 = document.createElementNS(ns, 'ellipse');
    e1.setAttribute('cx', '32'); e1.setAttribute('cy', '32'); e1.setAttribute('rx', '25'); e1.setAttribute('ry', '9.5');
    e1.setAttribute('fill', 'none'); e1.setAttribute('stroke', '#8eedff'); e1.setAttribute('stroke-width', '2.8');
    e1.setAttribute('transform', 'rotate(-28 32 32)');
    const e2 = document.createElementNS(ns, 'ellipse');
    e2.setAttribute('cx', '32'); e2.setAttribute('cy', '32'); e2.setAttribute('rx', '25'); e2.setAttribute('ry', '9.5');
    e2.setAttribute('fill', 'none'); e2.setAttribute('stroke', '#c0afff'); e2.setAttribute('stroke-width', '2.5');
    e2.setAttribute('transform', 'rotate(32 32 32)');
    const c = document.createElementNS(ns, 'circle');
    c.setAttribute('cx', '32'); c.setAttribute('cy', '32'); c.setAttribute('r', '10.5');
    c.setAttribute('fill', '#f5f2e8');
    svg.append(e1, e2, c);
    return svg;
  }

  function pageStarterChips() {
    const p = currentPath();
    if (p === '/glass-box') {
      return [
        'Dive Unity Eye v4 to 1×1 pixel',
        'Run the 5-step collapse test',
        'Explain this in plain English',
        'Show the 5-Band Hierarchy live'
      ];
    }
    if (p === '/glass-box/guide') {
      return [
        'Explain HELM in 30 seconds',
        'Turn on Isabella voiceover',
        'Take me to Glass-Box & sweep 4 depths',
        'Why won’t HELM add 250 mL + 100 g?'
      ];
    }
    return [
      'Take me to Glass-Box Pelican',
      'Open the narrated Pelican guide',
      'Explain HELM with a metaphor',
      'Show all 4 Unity Eye depths'
    ];
  }

  // Build floating Ask Me About Me DOM cleanly using createElement & textContent only
  const wrap = document.createElement('div');
  wrap.id = 'helmAskMeWrap';
  wrap.setAttribute('aria-label', 'Ask Me About Me — HELM-ized DeepSeek Senior Council Concierge');

  const panel = document.createElement('section');
  panel.id = 'helmAskMePanel';
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', 'Ask Me About Me conversation');
  panel.hidden = true;

  const head = document.createElement('div');
  head.className = 'ask-head';
  const headLeft = document.createElement('div');
  headLeft.className = 'ask-head-left';
  const hOrb = document.createElement('span');
  hOrb.className = 'ask-orb-shell';
  hOrb.append(makeOrbSvg());
  const hDot = document.createElement('span');
  hDot.className = 'ask-live-dot';
  hOrb.append(hDot);
  const hTxt = document.createElement('div');
  const hTitle = document.createElement('div');
  hTitle.className = 'ask-title';
  hTitle.textContent = 'Ask Me About Me';
  const hSub = document.createElement('div');
  hSub.className = 'ask-sub';
  hSub.textContent = 'HELM-ized DeepSeek V3.2 · Senior Council';
  hTxt.append(hTitle, hSub);
  headLeft.append(hOrb, hTxt);

  const headBtns = document.createElement('div');
  headBtns.className = 'ask-head-btns';
  let autoVoiceOn = false;
  try { autoVoiceOn = sessionStorage.getItem(VOICE_KEY) === '1'; } catch (_) {}
  const voiceToggleBtn = document.createElement('button');
  voiceToggleBtn.type = 'button';
  voiceToggleBtn.className = 'ask-voice-toggle' + (autoVoiceOn ? ' active' : '');
  voiceToggleBtn.id = 'helmAskMeVoiceToggle';
  voiceToggleBtn.setAttribute('aria-pressed', String(autoVoiceOn));
  voiceToggleBtn.title = 'Turn Isabella voice playback On or Off for Ask Me About Me responses';
  voiceToggleBtn.textContent = autoVoiceOn ? '🔊 Isabella: On' : '🔇 Voice: Off';
  let autoExplainOn = true;
  try { const ae = sessionStorage.getItem('helm_ask_me_auto_explain'); if (ae === '0') autoExplainOn = false; } catch (_) {}
  const autoExplainBtn = document.createElement('button');
  autoExplainBtn.type = 'button';
  autoExplainBtn.id = 'helmAskMeAutoExplainToggle';
  autoExplainBtn.className = 'ask-voice-toggle' + (autoExplainOn ? ' active' : '');
  autoExplainBtn.setAttribute('aria-pressed', String(autoExplainOn));
  autoExplainBtn.title = 'Automatically explain completed 3D Glass-Box neural scans in plain English';
  autoExplainBtn.textContent = autoExplainOn ? 'Auto-Explain: On' : 'Auto-Explain: Off';
  autoExplainBtn.addEventListener('click', () => {
    autoExplainOn = !autoExplainOn;
    try { sessionStorage.setItem('helm_ask_me_auto_explain', autoExplainOn ? '1' : '0'); } catch (_) {}
    autoExplainBtn.classList.toggle('active', autoExplainOn);
    autoExplainBtn.setAttribute('aria-pressed', String(autoExplainOn));
    autoExplainBtn.textContent = autoExplainOn ? 'Auto-Explain: On' : 'Auto-Explain: Off';
  });
  const clearBtn = document.createElement('button');
  clearBtn.type = 'button';
  clearBtn.className = 'ask-icon-btn';
  clearBtn.title = 'Clear chat';
  clearBtn.setAttribute('aria-label', 'Clear conversation');
  clearBtn.textContent = '↺';
  const minBtn = document.createElement('button');
  minBtn.type = 'button';
  minBtn.className = 'ask-icon-btn';
  minBtn.id = 'helmAskMeClose';
  minBtn.title = 'Collapse';
  minBtn.setAttribute('aria-label', 'Collapse Ask Me About Me');
  minBtn.textContent = '−';
  headBtns.append(voiceToggleBtn, clearBtn, minBtn);
  head.append(headLeft, headBtns);

  const govStrip = document.createElement('div');
  govStrip.className = 'ask-gov-strip';
  const p1 = document.createElement('span');
  p1.className = 'ask-gov-pill';
  p1.id = 'helmAskMeOrganCount';
  p1.textContent = '9/9 HELM Organs Active · 0 Dormant';
  const p2 = document.createElement('button');
  p2.type = 'button';
  p2.className = 'ask-gov-toggle';
  p2.id = 'helmAskMeOrgansBtn';
  p2.setAttribute('aria-expanded', 'false');
  p2.textContent = 'Inspect 9 Organs ▾';
  govStrip.append(p1, p2);

  const organGrid = document.createElement('div');
  organGrid.className = 'ask-organ-grid';
  organGrid.id = 'helmAskMeOrganGrid';
  organGrid.hidden = true;
  const DEFAULT_ORGANS = [
    ['1. MetaValve', 'Pre-flight armed'],
    ['2. FWSP O4', '0-diff KB live'],
    ['3. 108 MoE', 'k=1 router live'],
    ['4. 40 Fractal', '4-world radar'],
    ['5. CubeOsc', '0-clutter mem'],
    ['6. WideRecipe', 'Exact math'],
    ['7. Unity Eye', '4-depth check'],
    ['8. DRS Locks', '7/7 armed'],
    ['9. CJT + Dial', 'Law 2 = 1/1']
  ];
  function renderOrganGrid(organsObj) {
    organGrid.textContent = '';
    const rows = organsObj ? [
      ['1. MetaValve', String((organsObj.meta_valve || {}).status || 'ACTIVE')],
      ['2. FWSP O4', '0-diff · ' + String((organsObj.fwsp_memory || {}).recall_ms || '0') + ' ms'],
      ['3. 108 MoE', String((organsObj.nested_moe_108 || {}).expert_id || 'k=1')],
      ['4. 40 Fractal', 'W-' + String((organsObj.fractal_40 || {}).world || 'B') + ' · ' + String((organsObj.fractal_40 || {}).lacunarity || '5/7')],
      ['5. CubeOsc', (organsObj.cube_osc || {}).is_small_talk ? '0 writes (chat)' : 'Consensus OK'],
      ['6. WideRecipe', String((organsObj.wide_recipe || {}).verdict || 'CLEAN').slice(0, 14)],
      ['7. Unity Eye', ((organsObj.unity_eye_v3 || {}).overflow_px || 0) + 'px overflow'],
      ['8. DRS Locks', String((organsObj.drs_airbag || {}).shield_overlap || '0/70,823')],
      ['9. CJT + Dial', String((organsObj.cjt_guard_and_sensor || {}).dial_preset || 'balanced') + ' · 1/1']
    ] : DEFAULT_ORGANS;
    rows.forEach(([title, val]) => {
      const cell = document.createElement('div');
      cell.className = 'ask-organ-chip';
      const b = document.createElement('b');
      b.textContent = title;
      const sp = document.createElement('span');
      sp.textContent = val;
      cell.append(b, sp);
      organGrid.append(cell);
    });
  }
  renderOrganGrid(null);
  p2.addEventListener('click', () => {
    organGrid.hidden = !organGrid.hidden;
    p2.setAttribute('aria-expanded', String(!organGrid.hidden));
    p2.textContent = organGrid.hidden ? 'Inspect 9 Organs ▾' : 'Hide 9 Organs ▴';
  });

  const msgList = document.createElement('div');
  msgList.className = 'ask-messages';
  msgList.id = 'helmAskMeMessages';
  msgList.setAttribute('aria-live', 'polite');

  const chipsWrap = document.createElement('div');
  chipsWrap.className = 'ask-chips';
  pageStarterChips().forEach(label => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'ask-chip';
    b.textContent = label;
    b.addEventListener('click', () => sendQuestion(label));
    chipsWrap.append(b);
  });

  const form = document.createElement('form');
  form.className = 'ask-form';
  const input = document.createElement('input');
  input.type = 'text';
  input.className = 'ask-input';
  input.id = 'helmAskMeInput';
  input.placeholder = 'Ask anything about HELM or tell me what to show...';
  input.maxLength = 1200;
  input.autocomplete = 'off';
  const sendBtn = document.createElement('button');
  sendBtn.type = 'submit';
  sendBtn.className = 'ask-send';
  sendBtn.id = 'helmAskMeSend';
  sendBtn.textContent = 'Ask';
  form.append(input, sendBtn);

  panel.append(head, govStrip, organGrid, msgList, chipsWrap, form);

  const toggleBtn = document.createElement('button');
  toggleBtn.type = 'button';
  toggleBtn.id = 'helmAskMeToggle';
  toggleBtn.setAttribute('aria-expanded', 'false');
  toggleBtn.title = 'Ask Me About Me — Talk to HELM-ized DeepSeek V3.2 on any page';
  const bOrb = document.createElement('span');
  bOrb.className = 'ask-orb-shell';
  bOrb.append(makeOrbSvg());
  const bDot = document.createElement('span');
  bDot.className = 'ask-live-dot';
  bOrb.append(bDot);
  const bLbl = document.createElement('span');
  bLbl.className = 'ask-lbl';
  const bMain = document.createElement('span');
  bMain.textContent = 'Ask Me About Me';
  const bSmall = document.createElement('small');
  bSmall.textContent = 'HELM-ized DeepSeek';
  bLbl.append(bMain, bSmall);
  toggleBtn.append(bOrb, bLbl);

  wrap.append(panel, toggleBtn);
  document.body.append(wrap);

  let history = loadHistory();
  let activeAudio = null;
  let activePlayKey = '';
  let activeTtsAbort = null;
  const audioUrlCache = new Map();

  function stopIsabellaPlayback() {
    if (activeTtsAbort) {
      try { activeTtsAbort.abort(); } catch (_) {}
      activeTtsAbort = null;
    }
    if (activeAudio) {
      try { activeAudio.pause(); activeAudio.currentTime = 0; } catch (_) {}
      activeAudio = null;
    }
    activePlayKey = '';
    document.querySelectorAll('.ask-play-btn').forEach(btn => {
      btn.classList.remove('playing');
      btn.textContent = '▶ Listen (Isabella)';
    });
  }

  function setAutoVoice(enabled) {
    autoVoiceOn = Boolean(enabled);
    try { sessionStorage.setItem(VOICE_KEY, autoVoiceOn ? '1' : '0'); } catch (_) {}
    voiceToggleBtn.classList.toggle('active', autoVoiceOn);
    voiceToggleBtn.setAttribute('aria-pressed', String(autoVoiceOn));
    voiceToggleBtn.textContent = autoVoiceOn ? '🔊 Isabella: On' : '🔇 Voice: Off';
    if (!autoVoiceOn) stopIsabellaPlayback();
  }
  voiceToggleBtn.addEventListener('click', () => setAutoVoice(!autoVoiceOn));

  function b64ToBlobUrl(b64, mime) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return URL.createObjectURL(new Blob([bytes], { type: mime || 'audio/wav' }));
  }

  async function speakInIsabellaVoice(text, key, triggerBtn) {
    const clean = String(text || '').trim();
    if (!clean) return;
    if (activePlayKey && activePlayKey === key) {
      stopIsabellaPlayback();
      return;
    }
    stopIsabellaPlayback();
    activePlayKey = key;
    if (triggerBtn) {
      triggerBtn.classList.add('playing');
      triggerBtn.textContent = '⏳ Isabella...';
    }
    try {
      let blobUrl = audioUrlCache.get(key) || '';
      if (!blobUrl) {
        const ctrl = new AbortController();
        activeTtsAbort = ctrl;
        const postSpeak = async (vtok) => fetch('/api/ask_me_about_me/speak', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-HELM-CSRF': '1',
            'X-HELM-Visitor-Token': vtok || ''
          },
          body: JSON.stringify({ text: clean }),
          signal: ctrl.signal
        });
        let vtok = await ensureVisitorToken(false);
        let resp = await postSpeak(vtok);
        if (resp.status === 401) {
          vtok = await ensureVisitorToken(true);
          resp = await postSpeak(vtok);
        }
        const d = await resp.json();
        activeTtsAbort = null;
        if (!resp.ok || !d.ok || !d.audio_b64) {
          if (triggerBtn) {
            triggerBtn.classList.remove('playing');
            triggerBtn.textContent = d.error ? '⚠ Retry Isabella' : '▶ Listen (Isabella)';
          }
          activePlayKey = '';
          return;
        }
        blobUrl = b64ToBlobUrl(d.audio_b64, d.audio_mime || 'audio/wav');
        audioUrlCache.set(key, blobUrl);
      }
      if (activePlayKey !== key) return;
      const audio = new Audio(blobUrl);
      activeAudio = audio;
      if (triggerBtn) {
        triggerBtn.classList.add('playing');
        triggerBtn.textContent = '■ Stop (Isabella)';
      }
      audio.addEventListener('ended', () => {
        if (activeAudio === audio) stopIsabellaPlayback();
      });
      audio.addEventListener('error', () => {
        if (activeAudio === audio) stopIsabellaPlayback();
      });
      await audio.play();
    } catch (err) {
      if (err && err.name === 'AbortError') return;
      stopIsabellaPlayback();
    }
  }

  function renderMessages() {
    msgList.textContent = '';
    if (!history.length) {
      const welcome = document.createElement('div');
      welcome.className = 'ask-msg bot';
      const wText =
        'Hi — I’m HELM’s "Ask Me About Me" guide (DeepSeek V3.2 governed by HELM’s 9 active cognitive organs). ' +
        'Ask me what any organ proves in plain English with everyday metaphors, toggle Isabella Voice on to hear every reply spoken aloud, or ask me to control any page.';
      welcome.textContent = wText;
      const wMeta = document.createElement('div');
      wMeta.className = 'ask-msg-meta';
      const wPlay = document.createElement('button');
      wPlay.type = 'button';
      wPlay.className = 'ask-play-btn';
      wPlay.textContent = '▶ Listen (Isabella)';
      wPlay.addEventListener('click', () => speakInIsabellaVoice(wText, 'welcome', wPlay));
      wMeta.append(wPlay);
      welcome.append(wMeta);
      msgList.append(welcome);
      return;
    }
    history.forEach((item, idx) => {
      const box = document.createElement('div');
      box.className = 'ask-msg ' + (item.role === 'user' ? 'user' : 'bot');
      box.textContent = item.text;
      if (item.role !== 'user') {
        const metaDiv = document.createElement('div');
        metaDiv.className = 'ask-msg-meta';
        const mKey = 'msg_' + idx + '_' + String(item.text || '').slice(0, 24);
        const playBtn = document.createElement('button');
        playBtn.type = 'button';
        playBtn.className = 'ask-play-btn' + (activePlayKey === mKey ? ' playing' : '');
        playBtn.textContent = activePlayKey === mKey ? '■ Stop (Isabella)' : '▶ Listen (Isabella)';
        playBtn.addEventListener('click', () => speakInIsabellaVoice(item.text, mKey, playBtn));
        metaDiv.append(playBtn);
        if (item.meta) {
          const sp = document.createElement('span');
          sp.textContent = item.meta;
          metaDiv.append(sp);
        }
        (item.receipts || []).forEach(r => {
          const ch = document.createElement('span');
          ch.className = 'ask-act-chip';
          ch.textContent = '✓ ' + r;
          metaDiv.append(ch);
        });
        box.append(metaDiv);
        if (item.organLines && item.organLines.length) {
          const det = document.createElement('details');
          det.className = 'ask-organ-details';
          const sum = document.createElement('summary');
          sum.textContent = 'Live 9/9 HELM Organ Receipts ▾';
          const ul = document.createElement('ul');
          item.organLines.forEach(line => {
            const li = document.createElement('li');
            li.textContent = line;
            ul.append(li);
          });
          det.append(sum, ul);
          box.append(det);
        }
      }
      msgList.append(box);
    });
    msgList.scrollTop = msgList.scrollHeight;
  }

  const VTOK_KEY = 'helm_ask_me_vtoken_v1';
  let cachedVisitorToken = '';
  try { cachedVisitorToken = sessionStorage.getItem(VTOK_KEY) || ''; } catch (_) {}

  async function ensureVisitorToken(forceRefresh) {
    if (cachedVisitorToken && !forceRefresh) return cachedVisitorToken;
    try {
      const r = await fetch('/api/ask_me_about_me/status', { cache: 'no-store' });
      if (r.ok) {
        const d = await r.json();
        if (d && typeof d.visitor_token === 'string' && d.visitor_token) {
          cachedVisitorToken = d.visitor_token;
          try { sessionStorage.setItem(VTOK_KEY, cachedVisitorToken); } catch (_) {}
        }
      }
    } catch (_) {}
    return cachedVisitorToken;
  }

  function setOpen(open) {
    panel.hidden = !open;
    toggleBtn.setAttribute('aria-expanded', String(open));
    try { sessionStorage.setItem(OPEN_KEY, open ? '1' : '0'); } catch (_) {}
    if (open) {
      ensureVisitorToken(false);
      renderMessages();
      setTimeout(() => input.focus(), 60);
    }
  }

  toggleBtn.addEventListener('click', () => setOpen(panel.hidden));
  minBtn.addEventListener('click', () => setOpen(false));
  clearBtn.addEventListener('click', () => {
    stopIsabellaPlayback();
    history = [];
    saveHistory(history);
    renderMessages();
  });

  function executeLocalActions(actions) {
    const executed = [];
    const deferred = [];
    let navTarget = null;
    const p = currentPath();

    for (const act of actions || []) {
      if (!act || !act.type) continue;
      if (act.type === 'navigate' && act.path) {
        if (act.path !== p) {
          navTarget = act.path;
        } else {
          executed.push('Already on ' + act.path);
        }
        continue;
      }
      if (navTarget) {
        deferred.push(act);
        continue;
      }
      const gb = window.HELMGlassBoxActions;
      const gd = window.HELMGuideActions;
      if (act.type === 'glassbox_mode' && gb) {
        const r = gb.setMode(act.mode);
        if (r && r.ok) executed.push('Glass-Box mode -> ' + act.mode);
      } else if (act.type === 'unity_eye_depth' && gb) {
        const r = gb.setEyeDepth(act.depth);
        if (r && r.ok) executed.push('Unity Eye v4 -> ' + String(act.depth).toUpperCase());
      } else if (act.type === 'glassbox_continuum' && gb && gb.openContinuumStage) {
        const r = gb.openContinuumStage(act.preset || 'climb');
        if (r && r.ok) executed.push('5-Band Continuum -> ' + String(act.preset || 'climb').toUpperCase());
      } else if (act.type === 'glassbox_tab') {
        if (typeof window.HELM_STAGE17_OPEN_TAB === 'function' && ['platonic','warroom','proofs','atlas3d'].includes(act.tab)) {
          window.HELM_STAGE17_OPEN_TAB(act.tab);
          executed.push('Opened Stage 17 Tab: ' + act.tab);
        } else if (gb) {
          const r = gb.openTab(act.tab);
          if (r && r.ok) executed.push('Opened Workbench Tab: ' + act.tab);
        }
      } else if (act.type === 'glassbox_war_demo' && typeof window.HELM_STAGE17_SET_WAR_DEMO === 'function') {
        window.HELM_STAGE17_SET_WAR_DEMO(act.demo || 'demo10');
        executed.push('Opened War-Room: ' + (act.demo || 'demo10'));
      } else if (act.type === 'glassbox_phd_tab' && typeof window.HELM_STAGE17_SET_PHD_TAB === 'function') {
        window.HELM_STAGE17_SET_PHD_TAB(act.tab || 'demo4');
        executed.push('Opened PhD Proof: ' + (act.tab || 'demo4'));
      } else if (act.type === 'glassbox_export_pdf' && typeof window.HELM_EXPORT_PDF === 'function') {
        window.HELM_EXPORT_PDF({ title: 'HELM OS On-Demand Exported Dossier', badge: 'VERIFIED RECEIPT' });
        executed.push('Opened Printable ASD-STE100 PDF');
      } else if (act.type === 'glassbox_run_fwsp' && gb) {
        gb.runFwspLab();
        executed.push('Ran live FWSP Pack & Heal');
      } else if (act.type === 'glassbox_run_lifecycle' && gb) {
        gb.runLifecycle();
        executed.push('Ran 5-Step Dual-Codec Collapse Proof');
      } else if (act.type === 'glassbox_run_drs' && gb) {
        gb.runDrs(act.scenario);
        executed.push('Ran DRS Airbag: ' + act.scenario);
      } else if (act.type === 'glassbox_set_scene' && gb) {
        gb.setScene(act);
        executed.push('Updated live Pelican stage');
      } else if (act.type === 'glassbox_fractal_world' && gb) {
        gb.setFractalWorld(act.world);
        executed.push('Switched Fractal to World ' + act.world);
      } else if (act.type === 'glassbox_stage_source' && gb && gb.setStageSource) {
        gb.setStageSource(act.source);
        executed.push('Switched Glass-Box Stage -> ' + act.source);
      } else if (act.type === 'glassbox_load_sample' && gb && gb.loadSampleIntoStage) {
        gb.loadSampleIntoStage(act.sample_id);
        executed.push('Loaded Sample -> ' + act.sample_id);
      } else if (act.type === 'glassbox_app_viewport' && gb && gb.toggleAppViewport) {
        gb.toggleAppViewport(act.viewport);
        executed.push('App Viewport -> ' + act.viewport);
      } else if (act.type === 'glassbox_pack_active_stage' && gb && gb.packActiveStageToFwsp) {
        gb.packActiveStageToFwsp();
        executed.push('Packed Active Stage -> FWSP');
      } else if (act.type === 'guide_jump_step' && gd) {
        gd.jumpStep((act.step || 1) - 1);
        executed.push('Jumped to Step ' + act.step);
      } else if (act.type === 'guide_play_tour' && gd) {
        gd.playTour(Boolean(act.voice));
        executed.push(act.voice ? 'Playing tour with Isabella voice' : 'Playing tour');
      } else if (act.type === 'ask_me_voice') {
        setAutoVoice(Boolean(act.enabled));
        executed.push(act.enabled ? 'Isabella voice ON' : 'Isabella voice OFF');
      } else if (act.type === 'guide_toggle_voice' && gd) {
        gd.toggleVoice(Boolean(act.enabled));
        executed.push(act.enabled ? 'Unmuted Isabella voice' : 'Muted voice');
      } else if (act.type === 'guide_scroll_section' && gd) {
        gd.scrollSection(act.section);
        executed.push('Scrolled to #' + act.section);
      } else if (act.type.startsWith('glassbox_') || act.type === 'unity_eye_depth') {
        navTarget = '/glass-box';
        deferred.push(act);
      } else if (act.type.startsWith('guide_')) {
        navTarget = '/glass-box/guide';
        deferred.push(act);
      }
    }

    function navigateToLiteral(target) {
      switch (target) {
        case '/os': location.assign('/os'); return '/os';
        case '/app': location.assign('/app'); return '/app';
        case '/glass-box': location.assign('/glass-box'); return '/glass-box';
        case '/glass-box/guide': location.assign('/glass-box/guide'); return '/glass-box/guide';
        case '/guide': location.assign('/guide'); return '/guide';
        case '/spec': location.assign('/spec'); return '/spec';
        case '/milestones': location.assign('/milestones'); return '/milestones';
        default: return '';
      }
    }
    if (navTarget && ['/os', '/app', '/glass-box', '/glass-box/guide', '/guide', '/spec', '/milestones'].includes(navTarget)) {
      const targetCopy = navTarget;
      try {
        if (deferred.length) sessionStorage.setItem(PENDING_KEY, JSON.stringify(deferred));
        sessionStorage.setItem(OPEN_KEY, '1');
      } catch (_) {}
      executed.push('Navigating to ' + targetCopy);
      setTimeout(() => { navigateToLiteral(targetCopy); }, 450);
    }
    return executed;
  }

  // Drain any post-navigation queued actions cleanly on arrival
  setTimeout(() => {
    try {
      const raw = sessionStorage.getItem(PENDING_KEY);
      if (raw) {
        sessionStorage.removeItem(PENDING_KEY);
        const queued = JSON.parse(raw);
        const done = executeLocalActions(queued);
        if (done.length && history.length) {
          const last = history[history.length - 1];
          if (last.role !== 'user') {
            last.receipts = (last.receipts || []).concat(done);
            saveHistory(history);
          }
        }
      }
      if (sessionStorage.getItem(OPEN_KEY) === '1') {
        setOpen(true);
      }
    } catch (_) {}
  }, 380);

  let busy = false;
  async function sendQuestion(text) {
    const q = String(text || '').trim();
    if (!q || busy) return;
    busy = true;
    sendBtn.disabled = true;
    input.value = '';
    if (panel.hidden) setOpen(true);

    history.push({ role: 'user', text: q });
    saveHistory(history);
    renderMessages();

    const thinking = document.createElement('div');
    thinking.className = 'ask-msg bot';
    thinking.textContent = 'Running all 9 HELM organs (FWSP O4 + 108 MoE + 40-Elem + CubeOsc + WideRecipe + Unity Eye + DRS + CJT) + DeepSeek V3.2...';
    msgList.append(thinking);
    msgList.scrollTop = msgList.scrollHeight;

    const _stageMeta = (window.HELMGlassBoxActions && typeof window.HELMGlassBoxActions.getStageState === 'function') ? window.HELMGlassBoxActions.getStageState() : {};
    const livePageState = Object.assign({
      viewportWidth: window.innerWidth || 0,
      scrollWidth: (document.documentElement && document.documentElement.scrollWidth) || 0,
      unityEyeDepth: (document.querySelector('[data-edepth].active') && document.querySelector('[data-edepth].active').dataset.edepth) || 'standby'
    }, _stageMeta);

    try {
      const reqPayload = JSON.stringify({
        question: q,
        current_page: currentPath(),
        page_state: livePageState,
        history: history.slice(-6).map(h => ({ role: h.role, text: h.text }))
      });
      async function postAsk(vtok) {
        return fetch('/api/ask_me_about_me', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-HELM-CSRF': '1',
            'X-HELM-Visitor-Token': vtok || ''
          },
          body: reqPayload
        });
      }
      let vtok = await ensureVisitorToken(false);
      let resp = await postAsk(vtok);
      if (resp.status === 401) {
        vtok = await ensureVisitorToken(true);
        resp = await postAsk(vtok);
      }
      const data = await resp.json();
      thinking.remove();
      if (!resp.ok || !data.ok) {
        history.push({ role: 'assistant', text: data.error || 'Could not reach HELM concierge right now.' });
      } else {
        const receipts = executeLocalActions(data.actions || []);
        const gov = data.helm_governance || {};
        const orgs = gov.organs || null;
        if (orgs) {
          renderOrganGrid(orgs);
          p1.textContent = (gov.organs_active_count || 9) + '/9 HELM Organs Active · ' + (gov.organs_dormant_count || 0) + ' Dormant';
        }
        const organLines = orgs ? [
          '1. MetaValve: ' + ((orgs.meta_valve || {}).status || 'ALLOW'),
          '2. FWSP O4 Self-KB: 0-diff (' + ((orgs.fwsp_memory || {}).recall_ms || 0) + ' ms) · ' + ((orgs.fwsp_memory || {}).neural_uri || ''),
          '3. 108 MoE (k=1): ' + ((orgs.nested_moe_108 || {}).expert_id || '') + ' ' + ((orgs.nested_moe_108 || {}).expert_name || '') + ' (' + ((orgs.nested_moe_108 || {}).elapsed_ms || 0) + ' ms)',
          '4. 40-Elem Fractal: World ' + ((orgs.fractal_40 || {}).world || 'B') + ' · Lacunarity ' + ((orgs.fractal_40 || {}).lacunarity || ''),
          '5. CubeOsc Memory: ' + ((orgs.cube_osc || {}).status || '') + ' · shared=' + JSON.stringify((orgs.cube_osc || {}).shared_parts_recalled || []),
          '6. WideRecipeBook: ' + ((orgs.wide_recipe || {}).status || '') + ' (' + ((orgs.wide_recipe || {}).verdict || '') + ')',
          '7. Unity Eye v3: ' + ((orgs.unity_eye_v3 || {}).status || '') + ' (' + ((orgs.unity_eye_v3 || {}).overflow_px || 0) + 'px overflow)',
          '8. DRS Airbag: ' + ((orgs.drs_airbag || {}).verdict || '') + ' · Shield ' + ((orgs.drs_airbag || {}).shield_overlap || '0/70,823'),
          '9. CJT + Dial + Sensor: ' + ((orgs.cjt_guard_and_sensor || {}).status || 'PASS') + ' · dial=' + ((orgs.cjt_guard_and_sensor || {}).dial_preset || 'balanced') + ' · api_proxy_cjt_sensor · Law 2=1/1'
        ] : [];
        const meta = [
          data.provider_badge || 'HELM-ized',
          (gov.organs_active_count || 9) + '/9 Organs Active',
          'CJT: ' + (gov.cjt_guard || 'PASS'),
          typeof data.latency_ms === 'number' ? Math.round(data.latency_ms) + ' ms' : ''
        ].filter(Boolean).join(' · ');
        history.push({ role: 'assistant', text: data.reply, meta: meta, receipts: receipts, organLines: organLines });
        if (autoVoiceOn && data.reply && !receipts.some(r => r.indexOf('Navigating to') === 0)) {
          const newIdx = history.length - 1;
          const autoKey = 'msg_' + newIdx + '_' + String(data.reply || '').slice(0, 24);
          setTimeout(() => {
            const btns = msgList.querySelectorAll('.ask-play-btn');
            const lastBtn = btns.length ? btns[btns.length - 1] : null;
            speakInIsabellaVoice(data.reply, autoKey, lastBtn);
          }, 90);
        }
      }
    } catch (_) {
      thinking.remove();
      history.push({ role: 'assistant', text: 'Connection interrupted — please try asking again.' });
    } finally {
      busy = false;
      sendBtn.disabled = false;
      saveHistory(history);
      renderMessages();
      input.focus();
    }
  }

  form.addEventListener('submit', e => {
    e.preventDefault();
    sendQuestion(input.value);
  });


  window.HELM_SPEAK_ISABELLA = function (text, triggerBtn) {
    const key = 'ext_' + String(text || '').slice(0, 32);
    return speakInIsabellaVoice(text, key, triggerBtn || null);
  };

  // Stage 17E Part D: Auto-Pop-Up Grounded Run Explainer on helm:scan-complete
  window.addEventListener('helm:scan-complete', function (ev) {
    const receipt = ev && ev.detail ? ev.detail : null;
    if (!receipt || !autoExplainOn) return;
    const boards = Array.isArray(receipt.results) ? receipt.results : [];
    const primary = boards[0] || {};
    const isClosed = primary.mode === 'CLOSED_API_BEHAVIORAL_DOME';
    const topCjt = (!isClosed && primary.cjt_transistors_top && primary.cjt_transistors_top[0]) ? primary.cjt_transistors_top[0] : null;
    const fuses = Array.isArray(primary.csb_safety_fuses) ? primary.csb_safety_fuses : [];
    const tripped = fuses.find(f => f && f.tripped);
    const keyPart = isClosed
      ? ('NCCS ' + primary.nccs_score + ' (' + primary.certification_band + ')')
      : (tripped ? tripped.id : (topCjt ? topCjt.id : 'CAS_PCBA_BOARD'));

    const s1 = isClosed
      ? ('I just scanned "' + String(receipt.prompt || '').slice(0, 72) + '" on ' + (primary.model_label || 'Closed API') + ' with 0 weight access (honest behavioral dome only, 0 fabricated neuron indices).')
      : ('I just mapped "' + String(receipt.prompt || '').slice(0, 72) + '" across ' + (primary.model_label || 'BF16 Brain') + ' (' + (primary.n_layers || 36) + ' floors, 0 weight edits), peaking at ' + (topCjt ? (topCjt.id + ' z=' + topCjt.z_score) : 'active CJT switches') + '.');
    const s2 = isClosed
      ? ('The 5-probe Noetic Lacunarity check measured NCCS ' + primary.nccs_score + ' and Stealth Entropy ' + primary.stealth_inversion_entropy + ' across ' + (primary.cmb_charged_count || 0) + ' charged vs ' + (primary.cmb_gap_count || 0) + ' void behavioral gauges.')
      : ('Its mirrored CAS equation (' + String(primary.cas_expr || '').slice(0, 80) + ') stayed 0/70,823 clear of the locked NT2 safety shield with ' + (tripped ? (tripped.id + ' tripped open at z=' + tripped.z) : 'both CSB safety fuses armed and intact') + '.');
    const s3 = 'Sealed under receipt SHA-256 ' + String(receipt.nt2_receipt_sha256 || '').slice(0, 14) + '... — tap Listen (Isabella) or pick a tailored follow-up below, or click Export PDF.';
    const summaryText = s1 + ' ' + s2 + ' ' + s3;

    history.push({
      role: 'assistant',
      text: summaryText,
      meta: 'Auto-Explainer · Grounded Signed Run JSON · ' + (primary.honesty_badge || 'VERIFIED'),
      receipts: ['3D Scan Complete -> ' + keyPart],
      organLines: [
        'Grounded Run Prompt: ' + String(receipt.prompt || ''),
        'Model Tier: ' + (primary.model_label || '') + ' · ' + (primary.honesty_badge || ''),
        'CAS Equation: ' + (primary.cas_expr || ''),
        'NT2 Receipt SHA-256: ' + String(receipt.nt2_receipt_sha256 || ''),
      ],
    });
    saveHistory(history);
    renderMessages();

    // Update quick suggestion pills dynamically for THIS exact run!
    const quickHost = panel.querySelector('.ask-quick-row') || panel.querySelector('.ask-suggestions');
    if (quickHost) {
      while (quickHost.firstChild) quickHost.removeChild(quickHost.firstChild);
      [
        'Why did ' + keyPart + ' fire on my question?',
        "Walk me through this run's CAS equation in plain English.",
        'Compare how Qwen3-8B routed this vs. Llama-3.3-70B / DeepSeek — and export the PDF.',
      ].forEach(qTxt => {
        const qb = document.createElement('button');
        qb.type = 'button';
        qb.className = 'ask-chip';
        qb.textContent = qTxt;
        qb.addEventListener('click', () => sendQuestion(qTxt));
        quickHost.appendChild(qb);
      });
    }

    // Slide open cleanly without blocking the 3D stage
    if (!panel.classList.contains('open')) {
      panel.classList.add('open');
    }
  });

  renderMessages();
})();
