window.HelmApps.register("utilities", function utilities() {
// Enhance the built-in utilities only. Each instance lives for the life of its frame.
(() => {
  'use strict';
  const id = document.documentElement.dataset.helmApp;
  const apps = {
    os_calm_orb: ['Breathe', '4 · 4 · 6', 'Follow the light through each breath. Stop whenever you like.', 'M2 12Q7 1 12 12T22 12 M2 17Q7 6 12 17T22 17'],
    os_camera: ['Camera', 'Photo', 'Preview a photo here. Closing this view clears it.', 'M3 7H8L10 4H14L16 7H21V20H3Z M16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0'],
    os_phone: ['Dialer', 'Preview', 'Prepare a number here, then use your phone to call. Contacts below are examples.', 'M6 3H9L11 8L8 11Q10 15 14 16L17 13L21 15V19Q20 23 13 20Q4 16 3 7Q3 4 6 3Z'],
    os_messages: ['Messages', 'Drafts', 'Keep drafts together while this app is open. Send them in your messaging app.', 'M3 5H21V17H10L5 21V17H3Z M7 10H17 M7 13H13'],
    os_clock: ['Focus timer', 'Local time', 'Set a focus interval. Keep this window open for the reminder.', 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M12 7V12L16 14'],
    os_calendar: ['Calendar', 'Agenda', 'Pick a day and add a plan. This list lasts until you leave the app.', 'M3 6H21V21H3Z M3 11H21 M8 3V8 M16 3V8 M8 15H10'],
    os_notes: ['Notes', 'Scratchpad', 'Pin ideas for this session. Use Ctrl or ⌘ + Enter to pin from the keyboard.', 'M5 3H19V15L13 21H5Z M13 21V15H19 M9 8H15 M9 11H13'],
    os_calculator: ['Calculator', 'Math & units', 'Choose an operation or a conversion. Press Enter to calculate.', 'M4 7H10 M7 4V10 M15 7H21 M5 15L10 20 M5 20L10 15 M15 16H21 M15 19H21'],
    os_weather: ['Weather', 'Waypoints', 'Prepare a forecast question for HELM Chat. This planner has no live weather feed.', 'M6 19a4 4 0 1 1 0-8 6 6 0 1 1 11-1 4.5 4.5 0 1 1 0 9Z'],
    os_video_player: ['Video player', 'Local video', 'Choose a video from this device. You control when it starts.', 'M3 5H21V19H3Z M10 9L15 12L10 15Z'],
    os_streaming_hub: ['Streaming hub', 'Watch timer', 'Choose a service and start a reminder here. Play the title in its own app. This timer cannot sign you in or stop playback.', 'M3 4H21V17H3Z M8 21H16 M10 8L15 11L10 14Z'],
    os_music: ['Focus audio', 'Sound studio', 'Tune a continuous tone or listen to a track from your device.', 'M3 10V14 M7 7V17 M11 3V21 M15 8V16 M19 6V18 M23 10V14'],
    os_photos: ['Photo viewer', 'Local photo', 'Choose an image to zoom and rotate. The original stays unchanged.', 'M3 4H21V20H3Z M3 17L9 11L14 16L17 13L21 17 M17 8h.01'],
    os_code_ide: ['Code pad', 'JavaScript', 'Edit text and find named functions. The scan uses text patterns only. Your code stays unexecuted.', 'M8 7L3 12L8 17 M16 7L21 12L16 17 M14 4L10 20'],
    os_terminal: ['Terminal', 'Practice', 'Try the built-in commands. This terminal has no access to your device shell.', 'M3 5H21V19H3Z M7 9L10 12L7 15 M13 15H17'],
    os_browser: ['Browser', 'Query planner', 'Review one question or address here. Paste it into Browser in the HELM sidebar for live results.', 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M3 12H21 M12 3Q4 12 12 21Q20 12 12 3Z'],
    os_files: ['Files', 'Drafts', 'Organize text files in this session. Use the shared Vault separately for storage.', 'M3 5H10L12 8H21V20H3Z M3 11H21'],
    os_budget: ['Budget', 'Ledger · USD', 'Track expenses in this session. Negative amounts count as credits.', 'M20 8V5H4V20H20V16 M21 11H14V16H21Z M5 8H20'],
    os_family_guard: ['Family guard', 'Practice', 'Try a screen break reminder. It runs only while open and cannot lock devices, apps or accounts.', 'M12 3L4 6V12Q4 17 12 21Q20 17 20 12V6Z M9 12L11 14L15 10'],
    os_study: ['Flashcards', 'Multiplication', 'Practice the 2 to 12 times tables. Press Enter to check, then again for the next card.', 'M4 7H20V21H4Z M7 3H17 M9 11L15 17 M15 11L9 17'],
    os_draw: ['Sketchpad', 'Canvas', 'Draw with a mouse, pen or finger. With the canvas focused, use arrows to move and Space to switch the pen on or off.', 'M4 20L5 15L17 3L21 7L9 19Z M14 6L18 10 M13 20H21']
  };
  if (!Object.hasOwn(apps, id)) return;
  const $ = name => document.getElementById(name);
  const wrap = document.querySelector('.wrap');
  if (!wrap?.querySelector('h1') || !wrap.querySelector('.sub')) return;
  const el = (tag, cls, ...children) => {
    const node = document.createElement(tag);
    node.className = cls;
    node.append(...children);
    return node;
  };
  const btn = (label, act) => {
    const b = el('button', '', label);
    b.type = 'button';
    b.onclick = act;
    return b;
  };
  const row = (...args) => el('div', 'row', ...args);
  const field = (node, label, flex = 1) => {
    const box = el('label', 'u-field', el('span', '', label));
    box.style.flexGrow = flex;
    node.before(box);
    box.append(node);
    node.setAttribute('aria-label', label);
    return box;
  };
  const enter = (node, target) => node.addEventListener('keydown', event => {
    if (event.key === 'Enter' && !event.isComposing) {
      event.preventDefault();
      target.click();
    }
  });
  const hint = (node, message) => {
    node.setCustomValidity(message);
    node.reportValidity();
    node.setCustomValidity('');
  };
  const display = node => { node.classList.add('u-display'); node.setAttribute('role', 'status'); };
  const [name, tag, blurb, pathData] = apps[id];
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const path = document.createElementNS(svg.namespaceURI, 'path');
  path.setAttribute('d', pathData);
  svg.append(path);
  wrap.classList.add('u-app');
  wrap.querySelector('h1').replaceChildren(svg, el('span', 'u-title', name), el('span', 'u-tag', tag));
  wrap.querySelector('.sub').textContent = blurb;
  document.head.append(el('style', '', `

  body .wrap.u-app {
    --accent: var(--ice);
    --tint: color-mix(in srgb,var(--accent) 10%, transparent);
    --wash: linear-gradient(118deg,var(--tint), transparent 76%);
    --panel: color-mix(in srgb,var(--surface) 72%,#070d1d);
    width: min(100%, 750px); max-width: 100%; min-width: 0; margin-block:auto; padding: clamp(16px,4.2vw,36px);
    background: radial-gradient(ellipse at 0 0,var(--tint), transparent 55%),var(--surface);
    border: 1px solid var(--line); border-radius: 24px;
    font: 15px/1.5 system-ui,sans-serif; color:var(--ink); overflow-wrap:anywhere;
  }
  [data-helm-app]:is([data-helm-app="os_messages"],[data-helm-app="os_notes"],[data-helm-app="os_music"],[data-helm-app="os_study"],[data-helm-app="os_photos"],[data-helm-app="os_draw"],[data-helm-app="os_streaming_hub"]) .wrap.u-app { --accent:var(--violet); }
  body:is([data-skin="kids-bright"],[data-skin="terminal-green"],[data-skin="paper-light"]) .wrap.u-app {
    --surface:var(--card); --ink:var(--acc2); --accent:var(--acc); --panel:var(--bg);
  }
  body[data-skin="paper-light"] .wrap.u-app { --ink:#15243d;--accent:#2051ac;--muted:#38476a; color-scheme: light; }
  body[data-skin="paper-light"] .u-app :is(select,input,textarea,button) { background:#f1f5ff; color:#173352 }
  body[data-skin="terminal-green"] .wrap.u-app {--ink:#adffcc;--muted:#73d395;}
  .u-app :is([hidden],.u-field[hidden]) {display:none!important}
  .u-app h1 { display:flex; align-items:center; gap:12px; flex-wrap:wrap; margin:0; line-height:1.18; letter-spacing:-.035em; color:inherit; font-size:clamp(23px,4vw,32px) }
  .u-app h1 svg { width:44px;height:44px;padding:9px;fill:none;stroke:var(--accent);stroke-width:1.75;stroke-linejoin:round;stroke-linecap:round;background:var(--tint);border:1px solid var(--line);border-radius:14px }
  .u-title { flex:1 1 auto }
  .u-tag { font:600 11px/1.4 system-ui;letter-spacing:.13em;text-transform:uppercase;color:var(--accent) }
  .u-app p.sub { padding:0 0 20px; margin:14px 0 22px; font:400 14px/1.6 system-ui;color:var(--muted);border-bottom:1px solid var(--line) }
  .u-app .row { display:flex;align-items:end;gap:10px;flex-wrap:wrap;margin:12px 0 }
  .u-app :is(.row > *,button,select,input,textarea) { min-width:0;max-width:100% }
  .u-app :is(button,select,input,textarea) { min-height:44px;border-radius:12px;font-size:15px;line-height:1.35;letter-spacing:normal; font-weight:500 }
  .u-app :is(input,select,textarea) {background:var(--panel);color:var(--ink)}
  .u-app ::placeholder {color:var(--muted);opacity:.82}
  .u-app button {cursor:pointer}
  .u-app button:disabled {opacity:.58;cursor:default}
  .u-app button[aria-pressed="true"],.u-app button.pri { background:var(--accent); color:#0b1427;border-color:transparent;font-weight:675 }
  .u-app button:hover:enabled {filter:brightness(1.14)}
  .u-app :focus-visible {outline:2px solid var(--accent);outline-offset:3px;}
  .u-field { display:grid; gap:6px; flex:1 1 105px; grid-template-columns:minmax(0,1fr); }
  .u-field > span { font-size:12px;font-weight:600;letter-spacing:.02em;color:var(--muted) }
  .u-field :is(input,select),.u-app .row input[type=file] {width:100%!important;accent-color:var(--accent)}
  .u-app :is(input[type=file],input[type=color]) {padding:5px}
  .u-app ::file-selector-button {padding:7px 10px;margin-right:10px;border-radius:7px;border:0;background:var(--tint);color:var(--accent);cursor:pointer}
  .u-app .box,.u-app textarea,.u-app .u-panel { display:block;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:16px;margin-top:14px;color:var(--ink);line-height:1.6;white-space:pre-wrap;max-width:100%;resize:vertical }
  .u-app .box:not(#log) {font:500 15px/1.5 system-ui}
  .u-app .u-display, .u-app .box.u-display:not(#log) {
    background:var(--wash),var(--panel); padding:clamp(18px,5vw,32px); border-radius:19px;
    font:620 clamp(27px,6vw,48px)/1.2 system-ui!important; letter-spacing:-.04em; font-variant-numeric:tabular-nums; text-align:center;
  }
  .u-app .u-entry {display:flex;align-items:center;flex-wrap:wrap;gap:12px;padding:11px 0;border-top:1px solid var(--line)}
  .u-entry:first-child {border-top:none;padding-top:0}
  .u-entry:last-child {padding-bottom:0}
  .u-entry>span {flex:1;min-width:6em;white-space:pre-wrap}
  .u-entry small {display:block;color:var(--accent);font:600 13px/1.6 system-ui}
  .u-entry button {font-size:13px}
  .u-app .u-meta {color:var(--muted);margin:14px 0 0;font-size:14px}
  .u-app #pad:not(textarea) {max-width:350px!important; padding:8px 0}
  .u-app #pad button {font-size:21px;min-height:50px;background:var(--tint);color:var(--ink)}
  .u-app #num {letter-spacing:.06em;font-variant-numeric:tabular-nums}
  .u-app #log, .u-app #ed, .u-app #cmd {font:500 15px/1.7 ui-monospace,Consolas,monospace;}
  .u-app #ed {min-height:230px}
  .u-app #log {resize:none}
  [data-helm-app="os_terminal"] .u-app #log {background:var(--wash),var(--panel);color:var(--accent)}
  .u-app #thread .u-entry>span,.u-app #evList .u-entry>span {border-inline-start:3px solid var(--accent);padding-inline-start:12px}
  .u-app #tbl .u-entry>span {display:flex;align-items:center;gap:14px;justify-content:space-between;font-size:18px;font-variant-numeric:tabular-nums}
  .u-app #tbl small {min-width:0}
  .u-app #qbox.u-display {padding-block:clamp(36px,8vh,74px);font-size:clamp(32px,8vw,64px)!important}
  .u-app #wx {border:none;background:none;padding:0;font-size:14px;color:var(--muted)}
  [data-helm-app="os_weather"] .u-app textarea {background:var(--wash),var(--panel);font-size:17px;min-height:140px}
  .u-app .u-viewfinder {
    position:relative; display:grid; place-content:center; min-height:clamp(170px,25vh,260px);
    border-radius:16px; border:1px solid var(--line); margin-block:12px 20px;
    background: radial-gradient(circle at 50% 45%,var(--tint),transparent 50%),var(--panel)
  }
  .u-app .u-viewfinder::before,.u-app .u-viewfinder::after {
    content:"";width:26px;height:26px;position:absolute;inset:20px auto auto 20px;
    border:2px solid var(--line);border-right:none;border-bottom:none;border-radius:9px 0 0;
  }
  .u-app .u-viewfinder::after {inset:auto 20px 20px auto;transform:rotate(180deg)}
  .u-app .u-viewfinder svg {width:54px;height:54px;fill:none;stroke:var(--accent);stroke-width:1;stroke-linejoin:round;opacity:.85;margin:auto}
  .u-app .u-viewfinder span {margin-top:8px;color:var(--muted);font-size:14px}
  .u-app #shot {max-height:46vh;object-fit:contain}
  .u-app #orb {background:radial-gradient(circle at 35% 27%,#f5fdff,#9fdcff 18%,#927efb 48%,#393e80 75%,#899cfa)!important;box-shadow:0 0 0 10px #9fdcff0e,0 0 0 22px #9fdcff0a,0 0 66px #8677ed66;margin:42px auto 54px!important}
  @media(prefers-reduced-motion:reduce){.u-app #orb{transition:none!important;transform:none!important}}
  .u-app .u-week {display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin-bottom:20px}
  .u-app .u-week button {padding:10px 0;font:600 14px/1.6 system-ui;white-space:pre-line}
  .u-app .u-photo {display:grid;place-items:center;overflow:auto;height:clamp(200px,44vh,430px);border-radius:14px;background:repeating-conic-gradient(#0e1422 0 25%,#151d2d 25% 50%) 0/22px 22px}
  .u-app .u-photo img {max-width:none!important;max-height:none!important;}
  .u-app video,.u-app audio {display:block;max-width:100%;margin:16px 0}
  .u-app video {aspect-ratio:16/9}
  .u-app .u-wave {width:100%;height:92px;display:flex;align-items:center;gap:1%;justify-content:center;border-radius:16px;background:var(--wash),var(--panel);margin-bottom:20px}
  .u-wave i {display:block;width:1.2%;border-radius:5px;background:linear-gradient(var(--ice),var(--violet));opacity:.46}
  .u-wave.active i {opacity:1}
  @media(prefers-reduced-motion:no-preference){.u-wave.active i {animation:uPulse .85s alternate infinite ease-in-out}}
  @keyframes uPulse{to{transform:scaleY(.35)}}
  .u-app #c {touch-action:none; width:100%;height:auto;cursor:crosshair}
  .u-app .u-track {display:block;width:100%;height:8px;margin-top:14px;accent-color:var(--accent)}
  @media(max-width:510px){
    .u-app .u-field { flex-basis:100% }
    .u-app input,.u-app select,.u-app textarea {font-size:16px}
    .u-app .row > button {flex-grow:1}
    .u-app .u-tag{display:none}
    .u-app .box {padding:12px}
    .u-app .row{gap:8px}
  }
`));

  // Shared session lists render literal text. Removing an item is reversible.
  function list(host, empty, onUpdate, onRecall) {
    const items = [];
    const undo = btn('Undo removal', () => {
      if (!snapshot) return;
      items.splice(0, items.length, ...snapshot);
      snapshot = null;
      redraw();
    });
    let snapshot = null;
    host.after(undo);
    undo.style.marginTop = '12px';
    function redraw() {
      undo.hidden = !snapshot;
      host.replaceChildren();
      if (!items.length) host.append(empty);
      items.forEach((item, i) => {
        const text = el('span', '', el('small', '', item.label), item.value);
        const remove = btn('Remove', () => {
          snapshot = items.slice();
          items.splice(i, 1);
          redraw();
          undo.focus();
        });
        remove.setAttribute('aria-label', 'Remove ' + item.label);
        const line = el('div', 'u-entry', text);
        if (onRecall) line.append(btn('Use again', () => onRecall(item)));
        line.append(remove);
        host.append(line);
      });
      if (onUpdate) onUpdate(items);
    }
    redraw();
    return {
      add(item, order) {
        snapshot = null;
        items.unshift(item);
        if (order) items.sort(order);
        redraw();
      },
      clear() {
        if (!items.length) return;
        snapshot = items.splice(0);
        redraw();
      }
    };
  }

  function textInput(label, initial = '') {
    const node = el('input', '');
    node.type = 'text';
    node.value = initial;
    node.placeholder = label;
    return node;
  }

  function wireDraft(first, second, submit, host, empty, getItem, onUpdate) {
    const entries = list(host, empty, onUpdate, item => {
      if (second.value.trim()) return hint(second, 'Finish or clear the current draft first.');
      first.value = item.first;
      second.value = item.second;
      second.focus();
    });
    const save = () => {
      if (!second.value.trim()) return hint(second, 'Add some text first.');
      entries.add({first:first.value, second:second.value, ...getItem(first.value.trim(), second.value)});
      second.value = '';
      second.focus();
    };
    submit.onclick = save;
    enter(second, submit);
  }

  // A wall-clock deadline keeps the three reminders accurate in background tabs.
  function timer(minutes, start, pause, reset, readout, atEnd, onState) {
    const meter = el('progress', 'u-track');
    meter.setAttribute('aria-label', 'Remaining time');
    readout.after(meter);
    display(readout);
    readout.setAttribute('role', 'timer');
    let task, until = 0, left = 0;
    function show() {
      const sec = Math.ceil(left / 1000);
      meter.value = left;
      readout.textContent = String(Math.floor(sec / 60)).padStart(2, '0') + ':' + String(sec % 60).padStart(2, '0');
    }
    function state(mode) {
      const playing = mode === 'running';
      start.disabled = playing;
      start.textContent = mode === 'paused' ? 'Resume' : startLabel;
      if (pause) pause.disabled = !playing;
      minutes.disabled = playing || mode === 'paused';
      onState?.(mode);
    }
    const startLabel = start.textContent;
    function sync() {
      left = Math.max(0, until - Date.now());
      show();
      if (!left) {
        clearInterval(task);
        state('done');
        atEnd();
      }
    }
    function prepare() {
      clearInterval(task);
      left = minutes.validity.valid ? minutes.valueAsNumber * 60000 : 0;
      meter.max = left || 1;
      show();
      state('ready');
    }
    minutes.required = true;
    minutes.oninput = prepare;
    if (reset) reset.onclick = prepare;
    if (pause) pause.onclick = () => {
      clearInterval(task);
      sync();
      if (left > 0) state('paused');
    };
    start.onclick = () => {
      if (!minutes.reportValidity()) return;
      if (!minutes.disabled) prepare();
      until = Date.now() + left;
      state('running');
      task = setInterval(sync, 250);
      sync();
    };
    enter(minutes, start);
    prepare();
    return prepare;
  }

  function bindMedia(picker, media, status, before) {
    let url = '', label = '';
    const release = () => {
      if (url) URL.revokeObjectURL(url);
      url = '';
    };
    picker.onchange = () => {
      const file = picker.files[0];
      if (!file) return;
      before?.();
      media.pause();
      release();
      label = file.name;
      url = URL.createObjectURL(file);
      status.textContent = 'Opening ' + label + '…';
      media.src = url;
      picker.value = '';
    };
    media.onloadedmetadata = () => {
      const duration = Number.isFinite(media.duration) ? ' · ' + Math.round(media.duration) + ' sec' : '';
      status.textContent = 'Ready · ' + label + duration;
    };
    media.onplaying = () => { status.textContent = 'Playing · ' + label; };
    media.onpause = () => { if (!media.error && media.readyState > 0) status.textContent = 'Paused · ' + label; };
    media.onended = () => { status.textContent = 'Finished · ' + label; };
    media.onerror = () => { status.textContent = 'This file could not play. Try another file or format.'; release(); };
    status.setAttribute('role', 'status');
    window.addEventListener('pagehide', release, {once:true});
  }

  switch (id) {
    case 'os_calm_orb': {
      const cue = $('cue'), orb = $('orb'), toggle = $('goBtn');
      const sequence = [['Breathe in', 4, 1.32], ['Hold gently', 4, 1.32], ['Breathe out', 6, .82]];
      let interval, phase = 0, rounds = 0, end = 0;
      const count = el('p', 'u-meta', 'Inhale 4s   ·   Hold 4s   ·   Exhale 6s');
      toggle.after(count);
      cue.textContent = 'Ready when you are';
      cue.setAttribute('role', 'status');
      toggle.setAttribute('aria-pressed','false');
      function next() {
        const [text, duration, scale] = sequence[phase];
        orb.style.transitionDuration = duration + 's';
        orb.style.transform = 'scale(' + scale + ')';
        cue.textContent = text;
        end = Date.now() + duration * 1000;
      }
      function tick() {
        if (Date.now() >= end) {
          phase = (phase + 1) % 3;
          if (!phase) rounds++;
          next();
        }
        count.textContent = Math.ceil((end - Date.now()) / 1000) + ' sec · Cycle ' + (rounds + 1);
      }
      toggle.onclick = () => {
        if (interval) {
          clearInterval(interval);
          interval = 0;
          orb.style.transitionDuration = '0.6s';
          orb.style.transform = 'scale(1)';
          cue.textContent = 'Paused';
          count.textContent = rounds + ' full ' + (rounds === 1 ? 'cycle' : 'cycles');
          toggle.textContent = 'Start Calm Cycle';
        } else {
          phase = rounds = 0;
          next();
          tick();
          interval = setInterval(tick, 200);
          toggle.textContent = 'Stop';
        }
        toggle.setAttribute('aria-pressed', String(Boolean(interval)));
      };
      break;
    }
    case 'os_camera': {
      const vid = $('vid'), msg = $('camMsg'), shot = $('shot');
      const target = el('div','u-viewfinder',svg.cloneNode(true),el('span','','Photo preview'));
      shot.before(target);
      let current;
      const pick = el('input', '');
      pick.type = 'file';
      pick.accept = 'image/*';
      pick.id = 'photoPicker';
      const discard = btn('Discard photo', () => {
        current = null;
        shot.getContext('2d').clearRect(0, 0, shot.width, shot.height);
        target.hidden = canUseLens;
        shot.style.display = 'none';
        discard.hidden = true;
        msg.textContent = 'Photo cleared.';
      });
      discard.hidden = true;
      const controls = row(pick, discard);
      msg.before(controls);
      field(pick, 'Choose from device', 3);
      msg.setAttribute('role', 'status');
      const canUseLens = window.origin !== 'null' && Boolean(navigator.mediaDevices?.getUserMedia);
      target.hidden = canUseLens;
      if (!canUseLens) {
        // An opaque frame can't request a live camera. Keep capture user-initiated.
        vid.hidden = true;
        $('snapBtn').hidden = $('stopCam').hidden = true;
        const take = el('input', '');
        take.type = 'file';
        take.accept = 'image/*';
        take.hidden = true;
        controls.append(take);
        let facing = 'user';
        $('startCam').textContent = 'Take or choose photo';
        $('startCam').onclick = () => { take.setAttribute('capture', facing); take.click(); };
        $('flipCam').textContent = 'Camera · Front';
        $('flipCam').onclick = () => {
          facing = facing === 'user' ? 'environment' : 'user';
          $('flipCam').textContent = 'Camera · ' + (facing === 'user' ? 'Front' : 'Rear');
        };
        msg.textContent = 'Live preview is unavailable in this frame. Mobile devices may offer camera capture in the picker.';
        take.onchange = () => showPhoto(take);
      } else {
        const capture = $('snapBtn').onclick;
        $('snapBtn').onclick = () => {
          if (!vid.videoWidth) { msg.textContent = 'Open the lens and wait for the preview.'; return; }
          capture();
          discard.hidden = false;
        };
        window.addEventListener('pagehide', () => $('stopCam').click(), {once:true});
      }
      function showPhoto(input) {
        const file = input.files[0];
        if (!file) return;
        input.value = '';
        const img = new Image();
        const url = URL.createObjectURL(file);
        current = img;
        img.onload = () => {
          URL.revokeObjectURL(url);
          if (current !== img) return;
          const scale = Math.min(1, 1920 / Math.max(img.width, img.height));
          shot.width = Math.max(1, Math.round(img.width * scale));
          shot.height = Math.max(1, Math.round(img.height * scale));
          shot.getContext('2d').drawImage(img, 0, 0, shot.width, shot.height);
          shot.style.display = 'block';
          target.hidden = true;
          discard.hidden = false;
          msg.textContent = file.name + ' · ' + img.width + ' × ' + img.height;
        };
        img.onerror = () => {
          URL.revokeObjectURL(url);
          if (current === img) msg.textContent = 'This image could not open. Try a JPEG or PNG.';
        };
        img.src = url;
      }
      pick.onchange = () => showPhoto(pick);
      break;
    }
    case 'os_phone': {
      const num = $('num'), log = $('log');
      const back = btn('Delete digit', () => { num.value = num.value.slice(0,-1); review(); });
      const review = () => { log.textContent = 'Preview only. No calls are placed.'; };
      $('clrBtn').after(back);
      $('clrBtn').addEventListener('click', review);
      $('pad').addEventListener('click', review);
      num.oninput = review;
      num.placeholder = 'Phone number';
      num.autocomplete = 'off';
      field(num, 'Number', 3);
      const contacts = row();
      for (const [label, number] of [['Mom','555-0101'], ['Home','555-0102']]) {
        contacts.append(btn(label + ' · ' + number, () => { num.value = number; review(); }));
      }
      log.before(contacts);
      log.setAttribute('role', 'status');
      review();
      $('callBtn').textContent = 'Review number';
      $('callBtn').onclick = () => {
        const v = num.value.trim();
        log.textContent = /^\+?[\d*#() .-]+$/.test(v) && /\d/.test(v)
          ? 'Ready to dial on your phone · ' + v + '\nNo call was placed.'
          : 'Enter a phone number to review.';
      };
      enter(num, $('callBtn'));
      break;
    }
    case 'os_messages': {
      field($('to'), 'Recipient');
      field($('msgIn'), 'Message', 4);
      $('sendBtn').textContent = 'Save draft';
      wireDraft($('to'), $('msgIn'), $('sendBtn'), $('thread'), 'Your saved drafts will appear here.',
        (to, value) => ({label:to || 'No recipient', value}));
      break;
    }
    case 'os_clock': {
      const now = $('now');
      now.textContent = new Date().toLocaleTimeString();
      const state = el('p', 'u-meta');
      state.setAttribute('role', 'status');
      wrap.append(state);
      field($('mins'), 'Minutes');
      const ready = timer($('mins'), $('stBtn'), $('paBtn'), $('rsBtn'), $('cd'),
        () => { state.textContent = 'Time for a break.'; },
        mode => { state.textContent = {ready:'Choose a duration from 1 to 180 minutes.', running:'Focus session in progress', paused:'Paused'}[mode] || ''; });
      const presets = row();
      for (const n of [5, 15, 25, 45]) presets.append(btn(n + ' min', () => {
        if ($('mins').disabled) { state.textContent = 'Reset the timer to change its duration.'; return; }
        $('mins').value = n;
        ready();
      }));
      presets.style.justifyContent = 'center';
      now.after(presets);
      break;
    }
    case 'os_calendar': {
      const date = $('evDate'), input = $('evTxt'), add = $('addEv');
      const week = el('div', 'u-week');
      const format = d => [d.getFullYear(), String(d.getMonth()+1).padStart(2,'0'), String(d.getDate()).padStart(2,'0')].join('-');
      date.value = format(new Date());
      date.required = true;
      date.min = '0100-01-01';
      date.max = '9999-12-31';
      date.parentNode.before(week);
      field(date, 'Day');
      field(input, 'Appointment or goal', 3);
      function drawWeek() {
        if (!date.validity.valid) return;
        const d = new Date(date.value + 'T12:00:00');
        d.setDate(d.getDate() - (d.getDay() + 6) % 7);
        week.replaceChildren();
        for (let i=0; i<7; i++) {
          const key = format(d);
          const day = btn(d.toLocaleDateString(undefined, {weekday:'short'}) + '\n' + d.getDate(),
            () => { date.value = key; drawWeek(); input.focus(); });
          day.setAttribute('aria-pressed', String(key === date.value));
          day.setAttribute('aria-label', d.toDateString());
          week.append(day);
          d.setDate(d.getDate()+1);
        }
      }
      drawWeek();
      date.onchange = drawWeek;
      const events = list($('evList'), 'Nothing scheduled yet.');
      add.onclick = () => {
        if (!date.reportValidity()) return;
        if (!input.value.trim()) return hint(input, 'Add an appointment or goal.');
        events.add({label:date.value, value:input.value.trim()}, (a,b) => a.label.localeCompare(b.label));
        input.value = '';
        input.focus();
      };
      enter(input, add);
      break;
    }
    case 'os_notes': {
      const pad = $('pad'), clear = $('clrBtn');
      const pins = list($('pinned'), 'No pinned notes yet.', null, item => {
        if (pad.value.trim()) return hint(pad, 'Pin or clear the current note first.');
        pad.value = item.value;
        pad.oninput();
        pad.focus();
      });
      pad.setAttribute('aria-label', 'Note');
      pad.placeholder = 'Start writing…';
      let cleared = '';
      pad.oninput = () => {
        const w = pad.value.trim() ? pad.value.trim().split(/\s+/).length : 0;
        const lines = pad.value ? pad.value.split('\n').length : 0;
        $('cnt').textContent = w + (w === 1 ? ' word' : ' words') + ' · ' + lines + (lines === 1 ? ' line' : ' lines');
        if (pad.value) cleared = '';
        clear.textContent = cleared ? 'Undo clear' : 'Clear';
      };
      clear.onclick = () => {
        const previous = pad.value;
        pad.value = cleared;
        cleared = previous;
        pad.oninput();
        pad.focus();
      };
      pad.oninput();
      $('saveBtn').onclick = () => {
        if (!pad.value.trim()) return hint(pad, 'Write a note before pinning it.');
        pins.add({label:new Date().toLocaleTimeString(), value:pad.value});
        pad.value = '';
        pad.oninput();
        pad.focus();
      };
      pad.onkeydown = e => {
        if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
          e.preventDefault();
          $('saveBtn').click();
        }
      };
      break;
    }
    case 'os_calculator': {
      const a = $('a'), b = $('b'), op = $('op'), result = $('res');
      field(a, 'First number');
      field(op, 'Operation');
      const rhs = field(b, 'Second number');
      op.add(new Option('km → mi', 'km2mi'));
      op.add(new Option('kg → lb', 'kg2lb'));
      op.add(new Option('√', 'root'));
      display(result);
      const formula = el('p', 'u-meta');
      result.before(formula);
      const functions = {
        add:(x,y)=>x+y, sub:(x,y)=>x-y, mul:(x,y)=>x*y, div:(x,y)=>x/y, pow:(x,y)=>x**y,
        c2f:x=>x*9/5+32, f2c:x=>(x-32)*5/9, mi2km:x=>x*1.609344, km2mi:x=>x/1.609344,
        lb2kg:x=>x*.45359237, kg2lb:x=>x/.45359237, root:Math.sqrt
      };
      function compute() {
        const fn = functions[op.value];
        rhs.hidden = fn.length === 1;
        const x = a.valueAsNumber, y = b.valueAsNumber;
        const operation = op.selectedOptions[0].text;
        formula.textContent = '';
        if (!Number.isFinite(x) || (!rhs.hidden && !Number.isFinite(y))) {
          result.textContent = 'Enter a number';
          return;
        }
        const out = fn(x,y);
        formula.textContent = [x, operation, rhs.hidden ? '' : y].join(' ');
        result.textContent = Number.isFinite(out) ? String(Number(out.toPrecision(13))) :
          op.value === 'div' && y === 0 ? 'Cannot divide by zero' : 'Undefined';
      }
      a.oninput = b.oninput = op.onchange = $('go').onclick = compute;
      enter(a, $('go'));
      enter(b, $('go'));
      compute();
      break;
    }
    case 'os_weather': {
      const city = $('city'), ask = $('chk'), forecast = $('wx');
      const day = el('select', '');
      for (const span of ['Today','Tomorrow','This weekend','Next week']) day.add(new Option(span,span));
      ask.before(day);
      field(city, 'Location', 3);
      field(day, 'When');
      forecast.setAttribute('role', 'status');
      const query = el('textarea', '');
      query.readOnly = true;
      query.rows = 3;
      query.style.width = '100%';
      query.setAttribute('aria-label', 'Forecast question');
      const select = btn('Select question', () => { query.focus(); query.select(); });
      wrap.append(query, row(select));
      ask.textContent = 'Prepare question';
      function ready() {
        const place = city.value.trim();
        query.hidden = select.hidden = !place;
        forecast.textContent = place ? 'Select and copy this question to use in Chat.' : 'Enter a location.';
        query.value = place ? 'What is the forecast for ' + place + ' ' + day.value.toLowerCase() + '? Include temperatures and the chance of rain. Cite a current weather source.' : '';
      }
      city.oninput = day.onchange = ready;
      ask.onclick = () => { ready(); if (!query.hidden) select.click(); };
      enter(city, ask);
      ready();
      break;
    }
    case 'os_video_player': {
      const vp = $('vp'), speed = $('spd'), mute = $('muteBtn');
      field($('fileIn'), 'Video', 4);
      field(speed, 'Speed');
      const stage = el('div','u-viewfinder',svg.cloneNode(true),el('span','','Your video will appear here'));
      vp.before(stage);
      vp.hidden = true;
      bindMedia($('fileIn'), vp, $('vstat'), () => { stage.hidden = true; vp.hidden = false; });
      $('vstat').textContent = 'Choose a file, then press Play. Playback stays on this device.';
      const sync = () => {
        mute.textContent = vp.muted ? 'Unmute' : 'Mute';
        mute.setAttribute('aria-pressed', String(vp.muted));
      };
      vp.onvolumechange = sync;
      sync();
      vp.addEventListener('loadedmetadata', () => { vp.playbackRate = Number(speed.value); });
      speed.onchange = () => { vp.defaultPlaybackRate = vp.playbackRate = Number(speed.value); };
      vp.onratechange = () => {
        if (![...speed.options].some(option => Number(option.value) === vp.playbackRate)) {
          speed.add(new Option(vp.playbackRate + 'x', vp.playbackRate));
        }
        speed.value = String(vp.playbackRate);
      };
      break;
    }
    case 'os_streaming_hub': {
      const svc = $('svc'), duration = $('lim'), begin = $('bioBtn'), output = $('sbox');
      ['Netflix','YouTube','HELM Vault'].forEach((label,i) => { svc.options[i].text = label; });
      const title = textInput('Optional title');
      begin.before(title);
      field(svc, 'Service');
      field(title, 'What will you watch?', 2);
      field(duration, 'Minutes');
      const reset = btn('Reset');
      begin.textContent = 'Start timer';
      begin.after(reset);
      const state = el('p','u-meta');
      state.setAttribute('role','status');
      wrap.append(state);
      timer(duration,begin,null,reset,output,
        () => { state.textContent = 'Watch time is up. Pause playback and take a break.'; },
        mode => {
          const active = mode === 'running';
          svc.disabled = title.disabled = active;
          state.textContent = active ? ['Watching on ' + svc.value,title.value.trim()].filter(Boolean).join(' · ') : 'Choose a duration from 10 to 180 minutes.';
        });
      break;
    }
    case 'os_music': {
      const play = $('toneBtn'), frequency = $('freq'), player = $('ap'), status = $('ast');
      field(frequency, 'Tone');
      const volume = el('input','');
      volume.type = 'range';
      volume.min = '0';
      volume.max = '100';
      volume.value = '40';
      frequency.parentNode.after(volume);
      field(volume,'Tone volume');
      player.before($('audIn'));
      field($('audIn'), 'Local track');
      const wave = el('div','u-wave');
      wave.setAttribute('aria-hidden', 'true');
      for (let i=0; i<43; i++) {
        const bar = el('i','');
        bar.style.height = 8 + Math.abs(Math.cos(i*.5)*Math.sin(i*.11)) * 72 + '%';
        bar.style.animationDelay = (-i * .08) + 's';
        wave.append(bar);
      }
      play.parentNode.before(wave);
      let context, tone, gain;
      const indicate = () => {
        wave.classList.toggle('active', Boolean(tone) || !player.paused);
        play.textContent = tone ? 'Stop Focus Hum' : 'Play Calm Focus Hum';
        play.setAttribute('aria-pressed', String(Boolean(tone)));
        if (tone) status.textContent = 'Focus tone · ' + frequency.value + ' Hz · ' + volume.value + '%';
      };
      function stopTone() {
        if (!tone) return;
        const previous = tone;
        const previousGain = gain;
        tone = null;
        previousGain.gain.setTargetAtTime(0, context.currentTime, .008);
        previous.onended = () => { previous.disconnect(); previousGain.disconnect(); };
        previous.stop(context.currentTime + .06);
        status.textContent = 'Tone stopped.';
        indicate();
      }
      bindMedia($('audIn'),player,status,stopTone);
      player.addEventListener('play', () => { stopTone(); indicate(); });
      player.addEventListener('pause', () => {
        if (tone) status.textContent = 'Focus tone · ' + frequency.value + ' Hz';
        indicate();
      });
      play.onclick = async () => {
        if (tone) { stopTone(); return; }
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) { status.textContent = 'Your browser does not support tone playback.'; return; }
        let active;
        try {
          player.pause();
          context = context || new AC();
          active = context.createOscillator();
          gain = context.createGain();
          active.frequency.value = Number(frequency.value);
          gain.gain.value = 0;
          gain.gain.setTargetAtTime(Number(volume.value)*.002, context.currentTime,.01);
          active.connect(gain);
          gain.connect(context.destination);
          active.start();
          tone = active;
          indicate();
          if (context.state !== 'running') {
            status.textContent = 'Starting audio…';
            await context.resume();
            if (active === tone) indicate();
          }
        } catch (_) {
          if (tone && tone !== active) return;
          stopTone();
          status.textContent = 'Audio could not start. Check browser playback permissions and try again.';
        }
      };
      frequency.onchange = () => {
        if (tone) tone.frequency.setTargetAtTime(Number(frequency.value),context.currentTime,.02);
        indicate();
      };
      volume.oninput = () => {
        if (tone) gain.gain.setTargetAtTime(Number(volume.value)*.002, context.currentTime,.01);
        indicate();
      };
      window.addEventListener('pagehide', () => { stopTone(); context?.close().catch(()=>{}); }, {once:true});
      indicate();
      break;
    }
    case 'os_photos': {
      const img = $('im'), host = img.parentNode, rotate = $('rotBtn'), picker = $('pin'), status = $('pst');
      let rotation = 0, url;
      const zoom = el('input','');
      zoom.type = 'range';
      zoom.min = '100';
      zoom.max = '300';
      zoom.step = '10';
      zoom.value = '100';
      rotate.before(zoom);
      field(picker, 'Photo', 3);
      field(zoom, 'Zoom');
      const fit = btn('Fit', () => { zoom.value='100'; rotation=0; redraw(); });
      rotate.after(fit);
      host.className = 'u-photo';
      const surface = el('div','');
      surface.style.position = 'relative';
      host.append(surface);
      surface.append(img);
      img.style.position = 'absolute';
      img.style.top = img.style.left = '50%';
      const placeholder = el('span','u-meta','Choose a photo to begin.');
      host.append(placeholder);
      status.setAttribute('role','status');
      status.textContent = 'Rotate and zoom to inspect the details.';
      function lock(value) {
        rotate.disabled = zoom.disabled = fit.disabled = value;
        img.style.display = value ? 'none' : 'block';
        placeholder.hidden = !value;
        surface.hidden = value;
      }
      function redraw() {
        if (rotate.disabled || !img.naturalWidth) return;
        const w = rotation%180 ? img.naturalHeight : img.naturalWidth;
        const h = rotation%180 ? img.naturalWidth : img.naturalHeight;
        const scale = Math.min((host.clientWidth-8)/w, (host.clientHeight-8)/h)*Number(zoom.value)/100;
        img.style.width = img.naturalWidth*scale + 'px';
        img.style.height = img.naturalHeight*scale + 'px';
        img.style.transform = 'translate(-50%,-50%) rotate(' + rotation + 'deg)';
        surface.style.width = w*scale + 'px';
        surface.style.height = h*scale + 'px';
        status.textContent = img.alt + ' · ' + img.naturalWidth + ' × ' + img.naturalHeight + ' · ' + rotation + '° · ' + zoom.value + '%';
      }
      lock(true);
      zoom.oninput = redraw;
      rotate.onclick = () => { rotation = (rotation + 90)%360; redraw(); };
      picker.onchange = () => {
        const file = picker.files[0];
        if (!file) return;
        if (url) URL.revokeObjectURL(url);
        lock(true);
        img.alt = file.name;
        url = URL.createObjectURL(file);
        img.onload = () => { lock(false); fit.click(); };
        img.onerror = () => {
          lock(true);
          status.textContent = 'This image could not open. Try a JPEG or PNG.';
        };
        img.src = url;
        picker.value = '';
      };
      window.addEventListener('resize', redraw);
      window.addEventListener('pagehide', () => { if (url) URL.revokeObjectURL(url); }, {once:true});
      break;
    }
    case 'os_code_ide': {
      const editor = $('ed'), scan = $('runBtn'), info = $('out'), skin = $('skinSel');
      editor.setAttribute('aria-label', 'Code');
      editor.spellcheck = false;
      editor.autocapitalize = 'off';
      editor.value = editor.value.replace(/\/\/ Edit freely.*/, '// Add your own function here.');
      editor.style.tabSize = '2';
      info.setAttribute('role', 'status');
      info.textContent = 'Select Find functions to list named declarations.';
      scan.textContent = 'Find functions';
      field(skin,'Theme');
      skin.value = document.body.dataset.skin || 'calm-dark';
      skin.onchange = () => {
        document.documentElement.dataset.skin = document.body.dataset.skin = skin.value;
        info.textContent = 'Theme · ' + skin.selectedOptions[0].text.replace('UI Skin: ', '');
      };
      scan.onclick = () => {
        const matches = [];
        const pattern = /^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s+([a-zA-Z_$][\w$]*)\s*\(/;
        editor.value.split('\n').forEach((line, i) => {
          const m = line.match(pattern);
          if (m) matches.push('Line ' + (i+1) + ' · ' + m[1]);
        });
        info.textContent = matches.length ? matches.join('\n') : 'No matching function declarations.';
      };
      break;
    }
    case 'os_terminal': {
      const terminal = $('log'), cmd = $('cmd'), run = $('ex');
      terminal.setAttribute('role','log');
      terminal.style.height = 'clamp(200px,42vh,410px)';
      terminal.style.whiteSpace = 'pre-wrap';
      terminal.textContent = 'HELM  /  Local command console\nType help or select a command.';
      cmd.setAttribute('aria-label','Command');
      cmd.autocomplete = 'off';
      cmd.spellcheck = false;
      const history = [];
      let pos = 0;
      const commands = {
        help:()=>'Commands · ' + Object.keys(commands).join('   '),
        vault:()=>'Use Vault in the HELM sidebar to find files or open apps. This console has no file access.',
        time:()=>new Date().toLocaleString(),
        skin:()=>{
          const green = document.body.dataset.skin !== 'terminal-green';
          document.documentElement.dataset.skin = document.body.dataset.skin = green ? 'terminal-green' : 'calm-dark';
          return green ? 'Theme · Terminal green' : 'Theme · Calm dark';
        },
        calm:()=>'Take a moment away from the screen when your task is complete.',
        clear:()=>''
      };
      function execute() {
        const input = cmd.value.trim();
        if (!input) return;
        const key = input.toLowerCase();
        const response = Object.hasOwn(commands,key) ? commands[key]() : 'Unavailable here. Type help for local commands.';
        terminal.textContent = key === 'clear' ? '' :
          (terminal.textContent + '\n\nhelm › ' + input + '\n' + response).slice(-16000);
        terminal.scrollTop = terminal.scrollHeight;
        history.push(input);
        if (history.length > 50) history.shift();
        pos = history.length;
        cmd.value = '';
        cmd.focus();
      }
      const suggestions = row();
      Object.keys(commands).forEach(key => suggestions.append(btn(key,() => {
        if (cmd.value) { cmd.focus(); return; }
        cmd.value = key;
        execute();
      })));
      wrap.append(suggestions);
      run.onclick = execute;
      cmd.onkeydown = e => {
        if (e.isComposing) return;
        if (e.key === 'Enter') execute();
        if (['ArrowUp','ArrowDown'].includes(e.key)) {
          e.preventDefault();
          pos = Math.min(history.length, Math.max(0, pos + (e.key === 'ArrowUp' ? -1 : 1)));
          cmd.value = history[pos] || '';
        }
      };
      break;
    }
    case 'os_browser': {
      const query = $('q'), review = $('go'), result = $('res');
      field(query,'Question or address',4);
      review.textContent = 'Review';
      result.textContent = 'Ready to review. Keep passwords and private details out of your query.';
      result.setAttribute('role','status');
      const select = btn('Select text', () => { query.focus(); query.select(); });
      select.hidden = true;
      wrap.append(row(select));
      query.oninput = () => {
        select.hidden = true;
        result.textContent = 'Press Enter to review.';
      };
      review.onclick = () => {
        const text = query.value.trim();
        select.hidden = true;
        if (!text) { result.textContent = 'Add a web question or address first.'; return; }
        if (/ignore\s+previous|system\s+override|password|wire\s+\$/i.test(text)) {
          result.textContent = 'Review your wording. Keep passwords, private information and sensitive instructions out of searches.';
          return;
        }
        if (/^[a-z][\w+.-]*:\S/i.test(text)) {
          try {
            const address = new URL(text);
            if (!['http:','https:'].includes(address.protocol) || address.username || address.password) throw new Error();
            result.textContent = 'Website · ' + address.host + '\nCheck the address before opening it in Browser.';
          } catch {
            result.textContent = 'Enter an HTTP or HTTPS address without sign-in details.';
            return;
          }
        } else result.textContent = 'Search question · ' + text + '\nCopy it to Browser in the sidebar to search.';
        select.hidden = false;
      };
      enter(query,review);
      break;
    }
    case 'os_files': {
      const file = $('fn'), body = $('fc'), counter = el('p','u-meta');
      field(file,'Name');
      field(body,'Text',3);
      $('addF').textContent = 'Save draft';
      $('flist').before(counter);
      wireDraft(file,body,$('addF'),$('flist'),'No text files in this session.',
        (name, value) => {
          const bytes = new TextEncoder().encode(value).length;
          return {value, bytes, label:(name || 'doc.txt') + ' · ' + bytes + ' B'};
        },
        entries => {
          const size = entries.reduce((sum, e) => sum + e.bytes, 0);
          counter.textContent = entries.length + ' drafts · ' + size + ' UTF-8 bytes · ' + (size*2) + ' B at 16 bits per byte · ' + (size*4) + ' B at 32 bits per byte';
        });
      break;
    }
    case 'os_budget': {
      const item = $('lbl'), amount = $('amt'), add = $('addR'), total = el('div','');
      field(item, 'Item', 3);
      field(amount, 'Amount in USD');
      display(total);
      amount.inputMode = 'decimal';
      const heading = el('p','u-meta');
      $('tbl').before(heading,total);
      const usd = cents => {
        const magnitude = Math.abs(cents);
        return (cents < 0 ? '−' : '') + '\u0024' + Math.floor(magnitude/100).toLocaleString('en-US') + '.' + String(magnitude%100).padStart(2,'0');
      };
      let range = 0;
      const ledger = list($('tbl'), 'No entries yet.', entries => {
        range = entries.reduce((sum,e)=>sum+Math.abs(e.cents),0);
        heading.textContent = 'Total · ' + entries.length + (entries.length===1 ? ' item' : ' items');
        total.textContent = usd(entries.reduce((sum,e)=>sum+e.cents,0));
        $('clrR').disabled = !entries.length;
      });
      add.onclick = () => {
        const parsed = amount.value.match(/^(-?)(\d*)(?:\.(\d{0,2}))?$/);
        if (!parsed || !Number.isFinite(amount.valueAsNumber)) return hint(amount,'Enter an amount with up to two decimal places.');
        const cents = (Number(parsed[2])*100 + Number((parsed[3]||'').padEnd(2,'0'))) * (parsed[1] ? -1 : 1);
        if (!Number.isSafeInteger(range + Math.abs(cents))) return hint(amount,'Use a smaller amount.');
        ledger.add({label:item.value.trim() || 'Item', value:usd(cents), cents});
        item.value = amount.value = '';
        item.focus();
      };
      $('clrR').onclick = ledger.clear;
      enter(amount,add);
      break;
    }
    case 'os_family_guard': {
      const profile = $('prof'), cap = $('cap'), start = $('armBtn'), pin = $('pinIn'), pause = $('ovrBtn');
      ['Child','Teen · Study','Adult · Focus'].forEach((label,i) => { profile.options[i].text = label; });
      field(profile, 'Practice profile', 3);
      field(cap, 'Minutes');
      start.textContent = 'Start reminder';
      pin.type = 'text';
      pin.placeholder = '1234';
      pin.autocomplete = 'off';
      pin.inputMode = 'numeric';
      pin.maxLength = 4;
      field(pin, 'Practice PIN · 1234');
      pause.textContent = 'Pause reminder';
      const state = el('p','u-meta');
      state.setAttribute('role','status');
      const reset = btn('Reset');
      pause.after(reset);
      wrap.append(state);
      // The example PIN only pauses the demo. Never collect a parent credential.
      const demoPause = btn('Pause');
      const refresh = timer(cap,start,demoPause,reset,$('gst'),
        () => { state.textContent = 'Time for a screen break. Return when you’re ready.'; },
        mode => {
          profile.disabled = mode === 'running' || mode === 'paused';
          pin.disabled = pause.disabled = mode !== 'running';
          pin.value = '';
          state.textContent = mode === 'running' ? profile.value + ' · Reminder active' :
            mode === 'paused' ? 'Reminder paused.' : 'Use only the practice PIN shown here.';
        });
      profile.onchange = () => {
        cap.value = [30,60,25][profile.selectedIndex];
        refresh();
      };
      pause.onclick = () => {
        const matches = pin.value === '1234';
        pin.value = '';
        if (matches) demoPause.click();
        else { state.textContent = 'Use the practice PIN 1234. The timer is still running.'; pin.focus(); }
      };
      enter(pin,pause);
      break;
    }
    case 'os_study': {
      const question = $('qbox'), answer = $('ans'), check = $('chk'), next = $('nxt'), score = $('sc');
      let a = 7, b = 8, right = 0, attempts = 0, streak = 0;
      display(question);
      score.setAttribute('role','status');
      answer.setAttribute('aria-label','Answer');
      answer.inputMode = 'numeric';
      const update = message => {
        score.textContent = (message ? message + '\n' : '') + 'Score: ' + right + ' / ' + attempts + ' · Streak ' + streak;
      };
      update('');
      next.onclick = () => {
        const last = a*100 + b;
        const index = Math.floor(Math.random()*121);
        a = 2 + index%11;
        b = 2 + Math.floor(index/11);
        if (a*100 + b === last) a = a===12 ? 2 : a+1;
        question.textContent = a + ' × ' + b + ' = ?';
        check.disabled = answer.disabled = false;
        answer.value = '';
        update('');
        answer.focus();
      };
      check.onclick = () => {
        if (!Number.isInteger(answer.valueAsNumber)) return hint(answer,'Enter a whole number.');
        const correct = answer.valueAsNumber === a*b;
        attempts++;
        if (correct) { right++; streak++; }
        else streak = 0;
        update(correct ? 'Correct!' : 'The answer is ' + (a*b) + '.');
        check.disabled = answer.disabled = true;
        next.focus();
      };
      enter(answer,check);
      break;
    }
    case 'os_draw': {
      const canvas = $('c'), width = $('sz'), color = $('col'), clear = $('clr');
      const ctx = canvas.getContext('2d');
      if (!ctx) break;
      canvas.tabIndex = 0;
      canvas.setAttribute('aria-label','Drawing surface');
      canvas.style.border = 'none';
      canvas.style.outlineOffset = '3px';
      field(color,'Ink');
      field(width,'Brush width',2);
      const label = width.previousElementSibling;
      width.oninput = () => { label.textContent = 'Brush · ' + width.value + ' px'; };
      width.oninput();
      const history = [], future = [];
      let pointer = null, x=canvas.width/2, y=canvas.height/2, pen=false;
      const snapshot = () => ctx.getImageData(0,0,canvas.width,canvas.height);
      const undo = btn('Undo',() => {
        if (!history.length) return;
        future.push(snapshot());
        ctx.putImageData(history.pop(),0,0);
        update();
      });
      const redo = btn('Redo',() => {
        if (!future.length) return;
        history.push(snapshot());
        ctx.putImageData(future.pop(),0,0);
        update();
      });
      clear.before(undo, redo);
      const position = el('p','u-meta');
      wrap.append(position);
      function update() {
        undo.disabled = !history.length;
        redo.disabled = !future.length;
        position.textContent = (pen ? 'Pen down' : 'Pen up') + ' · ' + Math.round(x) + ', ' + Math.round(y);
      }
      function checkpoint() {
        if (history.length >= 12) history.shift();
        history.push(snapshot());
        future.length = 0;
      }
      function stroke(a,b,dot=false) {
        if (dot) {
          ctx.fillStyle = color.value;
          ctx.beginPath();
          ctx.arc(a,b, Number(width.value)/2,0,Math.PI*2);
          ctx.fill();
        } else {
          ctx.strokeStyle = color.value;
          ctx.lineWidth = Number(width.value);
          ctx.lineCap = 'round';
          ctx.beginPath();
          ctx.moveTo(x,y);
          ctx.lineTo(a,b);
          ctx.stroke();
        }
      }
      function move(a,b,dot=false) {
        const nextX = Math.max(0,Math.min(canvas.width,a)), nextY = Math.max(0,Math.min(canvas.height,b));
        if (pen) stroke(nextX,nextY,dot);
        x = nextX;
        y = nextY;
        update();
      }
      function draw(e,dot) {
        const r = canvas.getBoundingClientRect();
        move((e.clientX-r.left)*canvas.width/r.width, (e.clientY-r.top)*canvas.height/r.height,dot);
      }
      canvas.onpointerdown = e => {
        if (pointer !== null || e.button !== 0) return;
        canvas.setPointerCapture(e.pointerId);
        pointer = e.pointerId;
        checkpoint();
        pen = true;
        draw(e,true);
      };
      canvas.onpointermove = e => { if (e.pointerId === pointer) draw(e,false); };
      canvas.onpointerup = canvas.onpointercancel = canvas.onlostpointercapture = e => {
        if (e.pointerId === pointer) {
          pointer = null;
          pen = false;
          update();
        }
      };
      canvas.onkeydown = e => {
        if (pointer !== null) return;
        const delta = {ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowDown:[0,1],ArrowUp:[0,-1]}[e.key];
        if (delta) {
          e.preventDefault();
          const step = e.shiftKey ? 10 : 2;
          move(x+delta[0]*step,y+delta[1]*step);
        } else if (e.key === ' ') {
          e.preventDefault();
          if (e.repeat) return;
          pen = !pen;
          if (pen) { checkpoint(); move(x,y,true); }
          update();
        }
      };
      canvas.onblur = () => { if (pointer === null) { pen = false; update(); } };
      clear.onclick = () => {
        checkpoint();
        ctx.clearRect(0,0,canvas.width,canvas.height);
        update();
      };
      update();
      break;
    }
  }
})();
});
