window.HelmApps.register("studios", function studios() {
// Enhancements are confined to these fifteen saved builds inside their own sandbox.
(() => {
  'use strict';
  const catalog = [
    'beatforge_54637ad6','beatforge_studio_09404cca','aether_drift_3a66be7f',
    'neon_synthbeat_rhythm_trainer_29a298e4','neon_synthwave_rhythm_trainer_31f51922',
    'cas_v7_4_noetic_state_engine_4062bc4e','solar_nexus_the_gravity_observatory_6ed70aef',
    'neural_particle_flock_fluid_resonance_lab_d1a08ff2','resonant_fields_a_quantum_of_motion_472acd19',
    ...['7ee9c773','ad26aeda','4575e27c','4baece67','febadf6e','cbc396fc'].map(s => 'fractal_odyssey_studio_' + s)
  ];
  const slot = catalog.findIndex(key => document.documentElement.dataset.helmApp === 'vault_apps_3d_games_' + key);
  if (slot < 0) return;
  const app = slot + 3;
  const $ = selector => document.querySelector(selector);
  const all = selector => Array.from(document.querySelectorAll(selector));
  const el = (tag, parent, text, cls) => {
    const node = document.createElement(tag);
    if (text != null) node.textContent = text;
    if (cls) node.className = cls;
    if (parent) parent.append(node);
    return node;
  };
  const box = (parent, cls) => el('div', parent, '', cls);
  const button = (parent, name, key, fn, cls) => {
    const b = el('button', parent, name, cls);
    if (key) b.id = key;
    b.type = 'button';
    b.addEventListener('click', fn);
    return b;
  };
  const press = (button, active) => button.setAttribute('aria-pressed', String(active));
  const css = rules => el('style', document.head, rules);
  const body = document.body;
  body.classList.add('hs');
  const accent = ['#74e6db','#a7ceff','#d7b8ff','#87f0de','#ffa5ea','#89e2c6','#ffd082','#97ebbf','#9ed6ff'][slot] || '#b7cbff';
  body.style.setProperty('--tone', accent);
  css(
    'html:has(.hs){height:auto;overflow:auto}body.hs{margin:0;height:auto;min-height:100vh;padding:clamp(14px,3vw,36px);display:block;text-align:left;overflow:visible;color:var(--ink);font:15px/1.45 system-ui,sans-serif;background:radial-gradient(ellipse at 10% 0%,color-mix(in srgb,var(--tone) 10%,transparent),transparent 70%),#090d18}' +
    '.hs *{box-sizing:border-box}.hs .board{width:min(100%,1020px);margin:auto;position:relative;z-index:1}.hs .deck{padding:clamp(12px,2.5vw,24px);display:grid;gap:16px;border-radius:22px;border:1px solid var(--line);background:linear-gradient(145deg,#182235f2,#0d1221f7);box-shadow:0 20px 70px #0003}' +
    '.hs .lead{margin-bottom:18px}.hs .lead h1{font-size:clamp(23px,4vw,34px);line-height:1.15;letter-spacing:-.04em;position:static;transform:none;margin:6px 0;text-align:left;color:var(--ink);text-shadow:none;font-weight:700}.hs .hint{font-size:14px;color:var(--muted);margin:5px 0 0}.hs .tag,.hs .readout{font:600 12px/1.5 system-ui;letter-spacing:.12em;text-transform:uppercase;color:var(--tone)}' +
    '.hs .line{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.hs .spread{justify-content:space-between}.hs .rail{display:grid;gap:8px;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr)}.hs .deck>*{min-width:0}' +
    '.hs button,.hs select{font:600 14px/1.25 system-ui;min-width:0;min-height:42px;padding:9px 13px;flex:0 1 auto;color:var(--ink);border-radius:11px;border:1px solid var(--line);background:#222c41;box-shadow:none;cursor:pointer;transition:background .13s,border-color .13s}.hs button:hover,.hs select:hover{background:#303f58;border-color:var(--tone);box-shadow:none;color:white}.hs button:disabled{opacity:.46;cursor:default}' +
    '.hs button:is(.primary,[aria-pressed=true],.strike){background:var(--tone);color:#07111e;border-color:transparent}.hs :focus-visible{outline:3px solid var(--ice);outline-offset:3px}.hs input[type=range]{width:100%;min-width:54px;margin:0;height:28px;appearance:auto;cursor:pointer;accent-color:var(--tone)}.hs .dial{flex:auto;min-width:118px;display:grid;gap:4px}.hs .dial label{color:var(--muted);font-size:14px;margin:0}.hs output{color:var(--tone);float:right;font-variant-numeric:tabular-nums}.hs .screen{position:relative;display:block;inset:auto;margin:0;width:100%;height:auto;border:1px solid var(--line);border-radius:15px;background-color:#070d18;box-shadow:none;cursor:default}' +
    '@media(max-width:480px){.hs button{font-size:13px;padding:8px}.hs .rail{gap:5px}.hs .hint{font-size:13px}}'
  );
  css(
    '.hs input[type=range]{padding:0;border:none;background:transparent;box-shadow:none}.hs button[aria-pressed=true]{box-shadow:inset 0 -3px 0 #0617304d}' +
    ':root:is([data-skin=terminal-green],[data-skin=kids-bright]) body.hs button:is(.primary,[aria-pressed=true],.strike){color:#070e18!important;background:var(--ice)!important;border-color:var(--ice)!important}' +
    ':root[data-skin=paper-light] body.hs button:is(.primary,[aria-pressed=true],.strike){color:white!important;background:#405391!important;border-color:transparent!important}' +
    ':root[data-skin=paper-light] body.hs button:is([aria-pressed=true],.strike) small{color:inherit!important}:root[data-skin=paper-light] body.hs .face:before{background:#f6f9ff}:root[data-skin=paper-light] body.hs .face{box-shadow:0 0 0 5px #c4ccec}'
  );
  const mount = box(null, 'board');
  mount.setAttribute('role','main');
  function intro(category, title, hint) {
    const heading = box(mount, 'lead');
    el('div', heading, category, 'tag');
    el('h1', heading, title);
    el('p', heading, hint, 'hint');
  }
  function dial(parent, name, key, min, max, value, change, step = 1) {
    const row = box(parent, 'dial');
    const label = el('label', row, name);
    label.htmlFor = key;
    const output = el('output', label, value);
    const input = el('input', row);
    Object.assign(input, {type:'range', min, max, step, value, id:key});
    input.addEventListener('input', () => {
      output.textContent = input.value;
      change(+input.value);
    });
    return input;
  }
  function setValue(input, value) {
    input.value = value;
    input.dispatchEvent(new Event('input'));
  }
  function flash(node) {
    clearTimeout(node._flash);
    node.classList.add('strike');
    node._flash = setTimeout(() => node.classList.remove('strike'), 120);
  }
  // One audio path for the instruments. Each transient has a scheduled stop,
  // even when the transport is paused or reset mid-note.
  let audio, bus, analyser, muted = false;
  function audioUnavailable() {
    if (!mount.querySelector('.audio-note')) {
      const message = el('p', mount, 'Sound is unavailable in this browser. The visual controls still work.', 'hint audio-note');
      message.setAttribute('role','status');
    }
    return false;
  }
  function unlock() {
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) return audioUnavailable();
    if (!audio) {
      try { audio = new Audio(); } catch (_) { return audioUnavailable(); }
      bus = audio.createGain();
      analyser = audio.createAnalyser();
      analyser.fftSize = 512;
      bus.connect(analyser).connect(audio.destination);
    }
    if (audio.state === 'suspended') audio.resume().catch(audioUnavailable);
    return true;
  }
  function soundToggle(parent) {
    const toggle = button(parent, 'Sound on', 'studioSound', () => {
      muted = !muted;
      if (audio) bus.gain.setTargetAtTime(muted ? 0 : 1, audio.currentTime, .01);
      toggle.textContent = muted ? 'Sound off' : 'Sound on';
      press(toggle, !muted);
    });
    press(toggle, true);
  }
  function note(hz, seconds = .3, shape = 'sine', level = .16, kick = false) {
    if (!unlock() || muted) return;
    const osc = audio.createOscillator(), gain = audio.createGain(), t = audio.currentTime;
    osc.type = shape;
    osc.frequency.setValueAtTime(hz, t);
    if (kick) osc.frequency.exponentialRampToValueAtTime(36, t + .16);
    gain.gain.setValueAtTime(0, t);
    gain.gain.linearRampToValueAtTime(level, t + .004);
    gain.gain.exponentialRampToValueAtTime(.0001, t + seconds);
    osc.connect(gain).connect(bus);
    osc.start(t);
    osc.stop(t + seconds + .02);
  }
  // Recalculate against the previous deadline to avoid drift from slow frames.
  function clock(tick, period) {
    let timer, next;
    function advance() {
      tick();
      const now = performance.now(), interval = period();
      next = next + interval <= now ? now + interval : next + interval;
      timer = setTimeout(advance, next - now);
    }
    return {
      start() { clearTimeout(timer); next = performance.now(); advance(); },
      stop() { clearTimeout(timer); }
    };
  }

  function forge() {
    const studio = app === 4;
    intro(studio ? 'Four-octave synth' : 'Drum machine', studio ? 'BeatForge Studio' : 'BeatForge',
      'Play a pad or key. Switch steps on and off to shape your loop.');
    const deck = box(mount, 'deck');
    const mixer = box(deck, 'line spread');
    const bpm = dial(mixer, 'Tempo · BPM', studio ? 'bpmSlider' : 'bpm', studio ? 40 : 60, studio ? 180 : 240, 120, () => {});
    bpm.previousElementSibling.firstElementChild.id = studio ? 'bpmValue' : 'bpm-value';
    const transport = box(mixer, 'line');
    const kit = studio ? ['Kick','Snare','Hi-Hat','Cymbal'] : ['Kick','Snare','Hat'];
    let step = 0, running = false, drawId = 0;
    const rows = box(deck, 'hs-pattern');
    const pads = [], cells = [];
    const canvas = el('canvas', deck, '', 'screen');
    canvas.id = 'visualizer';
    canvas.width = 920;
    canvas.height = 88;
    canvas.setAttribute('aria-label', 'Output waveform');
    const ctx = canvas.getContext('2d'), data = new Uint8Array(512);
    function waveform() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.beginPath();
      if (analyser) analyser.getByteTimeDomainData(data);
      for (let i = 0; i < data.length; i++) {
        const y = analyser ? 44 + (data[i] - 128) * .58 : 44;
        ctx.lineTo(i * canvas.width / 511, y);
      }
      ctx.strokeStyle = accent;
      ctx.lineWidth = 2;
      ctx.stroke();
      drawId = running || (audio?.state === 'running' && data.some(n => n !== 128)) ? requestAnimationFrame(waveform) : 0;
    }
    function scope() { if (!drawId) drawId = requestAnimationFrame(waveform); }
    function hit(i) {
      flash(pads[i]);
      if (!i) note(160, .36, 'sine', .36, true);
      else {
        // Compose bright, short metallic hits with a quieter lower snare body.
        if (i === 1) note(185, .21, 'triangle');
        for (const f of [1, 1.43, 2.13, 3.25]) note([0, 720, 2320, 1680][i] * f, [0,.13,.08,.38][i], 'square', .018);
      }
      scope();
    }
    function seed() {
      cells.forEach((row, i) => row.forEach((b, j) => {
        press(b, [[0,4],[2,6],[1,3,5,7],[7]][i].includes(j));
        b.classList.remove('head');
      }));
      step = 0;
    }
    kit.forEach((name, i) => {
      const row = box(rows, 'hs-step');
      pads.push(button(row, name, ['kick','snare','hihat','cymbal'][i], () => hit(i), 'pad'));
      cells.push(Array.from({length:8}, (_, j) => {
        const cell = button(row, '', '', () => press(cell, cell.getAttribute('aria-pressed') !== 'true'), 'cell');
        cell.setAttribute('aria-label', name + ' step ' + (j + 1));
        return cell;
      }));
    });
    seed();
    const seq = clock(() => {
      cells.forEach((row, i) => row.forEach((b,j) => {
        b.classList.toggle('head', j === step);
        if (step === j && b.getAttribute('aria-pressed') === 'true') hit(i);
      }));
      step = (step + 1) % 8;
    }, () => 30000 / +bpm.value);
    const keys = box(deck, 'hs-keys');
    keys.id = 'synthKeys';
    const notes = studio ? ['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B'] : ['F'];
    for (let octave = 4; octave <= 7; octave++) notes.forEach((name, i) => {
      const midi = (octave + 1) * 12 + (studio ? i : 5);
      const freq = 440 * 2 ** ((midi - 69) / 12);
      const key = button(keys, name + octave, '', () => {
        note(freq, .68, studio ? 'triangle' : 'sine');
        flash(key);
        scope();
      }, 'hs-key' + (name.includes('♯') ? ' sharp' : ''));
      key.dataset.freq = freq;
    });
    function play() {
      if (running) return;
      running = true;
      start.disabled = true;
      pause.disabled = false;
      unlock();
      seq.start();
      scope();
    }
    function stop() {
      running = false;
      seq.stop();
      pause.disabled = true;
      start.disabled = false;
    }
    const start = button(transport, 'Play', studio ? 'playBtn' : 'play', play, 'primary');
    const pause = button(transport, 'Pause', studio ? 'pauseBtn' : 'pause', stop);
    pause.disabled = true;
    if (studio) button(transport, 'Restart', 'startBtn', () => { stop(); step = 0; play(); });
    button(transport, 'Reset', studio ? 'resetBtn' : 'reset', () => { stop(); seed(); setValue(bpm,120); });
    soundToggle(transport);
    document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
    css(
      '.hs .hs-pattern{display:grid;gap:6px}.hs .hs-step{display:grid;gap:6px;grid-template-columns:76px repeat(8,minmax(0,1fr))}.hs .hs-step button{min-height:40px;padding:4px;height:auto;width:auto;aspect-ratio:auto;border:1px solid var(--line);border-radius:9px}.hs .cell:nth-child(even){background-color:#313d52}.hs .cell.head{outline:2px solid white;outline-offset:-4px}.hs .cell[aria-pressed=true]{background:var(--tone)}.hs .hs-step:nth-child(even){--tone:#c6adff}.hs .dial{margin-right:12px}' +
      '.hs .hs-keys{display:grid;grid-template-columns:repeat(' + (studio ? 12 : 4) + ', minmax(0,1fr));gap:4px}.hs .hs-keys .hs-key:not(.strike){background:#e1edf7;color:#1f2a3d}.hs .hs-keys .sharp:not(.strike){color:#cad5ee;background:#090f21}.hs .hs-keys button{padding:4px;border-radius:7px;font-size:13px}.hs #visualizer{background:repeating-linear-gradient(90deg,#10192b 0 31px,#24344d 32px);min-height:54px;max-height:92px}' +
      '@media(max-width:590px){.hs .hs-step{gap:3px;grid-template-columns:54px repeat(8,minmax(0,1fr))}.hs .hs-step button{padding:1px;font-size:12px;border-radius:6px}.hs .hs-keys{grid-template-columns:repeat(' + (studio ? 6 : 4) + ',minmax(0,1fr))}}'
    );
    waveform();
  }

  function drift() {
    intro('Ambient instrument', 'Aether Drift', 'Layer chords, then sweep the filter. Select a chord again to release it.');
    const canvas = $('#waveform-canvas'), pause = $('#play-pause');
    const deck = box(mount, 'deck');
    canvas.className = 'screen';
    deck.append(canvas);
    const keys = box(deck, 'rail chords');
    const active = new Map();
    let filter, paused = false;
    const params = [
      ['Cmaj7',[60,64,67,71],'C E G B','#8de6ff'], ['Dm9',[62,65,69,72,76],'D F A C E','#f7d687'],
      ['Am7',[57,60,64,67],'A C E G','#c7a3ff'], ['Eo6',[64,67,70,73],'E G B D♭','#ffb48f']
    ];
    function tune() {
      if (!filter) return;
      const depth = +slider.value / 350;
      filter.frequency.setTargetAtTime(320 + depth * 1800, audio.currentTime, .03);
      filter.Q.setTargetAtTime(.7 + depth * 3, audio.currentTime, .03);
    }
    function release(key) {
      const voice = active.get(key);
      voice.volume.gain.setTargetAtTime(0, audio.currentTime, .04);
      voice.sources.forEach(osc => osc.stop(audio.currentTime + .25));
      active.delete(key);
      press(key, false);
    }
    for (const [chord, pitches, names, color] of params) {
      const key = button(keys, chord, '', () => {
        if (paused) pause.click();
        if (active.has(key)) return release(key);
        if (!unlock()) return;
        if (!filter) {
          filter = audio.createBiquadFilter();
          filter.type = 'lowpass';
          filter.connect(bus);
          tune();
        }
        const volume = audio.createGain();
        volume.connect(filter);
        volume.gain.value = 0;
        volume.gain.setTargetAtTime(.022, audio.currentTime, .05);
        const sources = pitches.map(midi => {
          const osc = audio.createOscillator();
          osc.frequency.value = 440 * 2 ** ((midi - 69) / 12);
          osc.connect(volume);
          osc.start();
          return osc;
        });
        active.set(key, {sources, volume});
        press(key, true);
      });
      el('small', key, names);
      key.style.setProperty('--tone', color);
      key.dataset.chord = chord;
      press(key, false);
    }
    const line = box(deck, 'line');
    const slider = dial(line, 'Filter resonance', 'filter-resonance', 0, 350, 100, tune);
    line.append(pause);
    pause.addEventListener('click', () => {
      paused = pause.textContent === 'Play';
      if (audio) bus.gain.setTargetAtTime(paused ? 0 : 1, audio.currentTime, .02);
    });
    button(line, 'Reset', 'reset', () => {
      active.forEach((voice, key) => release(key));
      setValue(slider, 100);
      if (paused) pause.click();
    });
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && !paused) pause.click();
    });
    css(
      '.hs #waveform-canvas{height:clamp(150px,37vh,410px);background:radial-gradient(ellipse at center,#32244b,#090e1d 70%)}.hs .chords button{padding:20px 8px;color:var(--tone);font-size:clamp(17px,2vw,24px);background:color-mix(in srgb,var(--tone) 10%,#101529);border-top:3px solid var(--tone)}.hs .chords button[aria-pressed=true]{color:#111626;background:var(--tone)}.hs .chords small{display:block;margin-top:6px;opacity:.85;font-size:12px;letter-spacing:.15em}' +
      '@media(max-width:550px){.hs .chords{grid-template-columns:1fr 1fr;grid-auto-flow:row}.hs .chords button{padding:12px 5px}.hs .line .dial{flex-basis:100%}}'
    );
  }

  function trainer() {
    const wave = app === 7;
    intro('Rhythm trainer', wave ? 'Neon Synthwave' : 'Neon Synthbeat',
      'Choose a meter and tap a steady pulse. The higher click marks the first beat of each bar.');
    const deck = box(mount, 'deck rhythm'), face = box(deck, 'face');
    const count = el('strong', face, '1', 'beat');
    count.id = 'currentBeat';
    const subtitle = el('span', face, '', 'meterName');
    const panel = box(deck, 'settings');
    let current = 0, meter = '4/4', playing = false, times = [];
    function size() { return parseInt(meter, 10); }
    function paint() {
      count.textContent = String(current + 1);
      subtitle.textContent = meter + ' time';
      face.style.setProperty('--sweep', (current + 1) / size() * 360 + 'deg');
    }
    const timer = clock(() => {
      paint();
      note(current === 0 ? 1230 : 820, .075, 'sine', .13);
      current = (current + 1) % size();
    }, () => 60000 / +slider.value);
    const slider = dial(panel, 'Tempo · BPM', 'bpmSlider', wave ? 30 : 40, 240, 120, () => {
      if (playing) timer.start();
    });
    slider.previousElementSibling.firstElementChild.id = 'bpmDisplay';
    const meters = box(panel, 'line');
    const choices = ['4/4','3/4','6/8','12/8',wave ? 'Custom' : '5/4'];
    const custom = el('select', panel);
    custom.id = 'customMeter';
    custom.setAttribute('aria-label','Custom meter');
    custom.hidden = true;
    for (const denominator of [4,8]) for (let i = 1; i <= 16; i++) el('option', custom, i + '/' + denominator);
    custom.value = '7/8';
    function select(m) {
      meter = m;
      current = 0;
      paint();
      if (playing) timer.start();
    }
    custom.onchange = () => select(custom.value);
    choices.forEach((m, i) => {
      const special = m === 'Custom';
      const b = button(meters, m, 'ts-' + m.replace('/','').toLowerCase(), () => {
        [...meters.children].forEach(node => press(node, node === b));
        custom.hidden = !special;
        select(special ? custom.value : m);
      });
      b.dataset.sign = m;
      press(b, !i);
    });
    const tap = button(panel, 'Tap tempo', wave ? 'tapButton' : 'tapTempo', () => {
      const now = performance.now();
      if (now - times.at(-1) > 60000 / +slider.min + 200) times = [];
      times = times.slice(-3).concat(now);
      if (times.length > 1) {
        const bpm = Math.round(60000 * (times.length - 1) / (now - times[0]));
        if (bpm >= +slider.min && bpm <= +slider.max) setValue(slider, bpm);
      }
      if (!playing) note(820, .075);
      flash(tap);
    });
    const line = box(panel, 'line');
    function stop() {
      timer.stop();
      playing = false;
      play.textContent = 'Play';
    }
    const play = button(line, 'Play', wave ? 'playButton' : 'playBtn', () => {
      if (playing) return stop();
      playing = true;
      play.textContent = 'Pause';
      timer.start();
    }, 'primary');
    button(line, 'Reset', 'resetBtn', () => {
      stop();
      times = [];
      current = 0;
      setValue(slider, 120);
      meters.firstElementChild.click();
    });
    soundToggle(line);
    document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
    paint();
    css(
      '.hs .rhythm{grid-template-columns:1fr 1fr;align-items:center;gap:clamp(16px,4vw,50px);padding:clamp(18px,4vw,48px)}.hs .face{position:relative;display:grid;align-content:center;text-align:center;aspect-ratio:1;width:min(100%,340px,52vh);margin:auto;isolation:isolate;border-radius:50%;background:conic-gradient(var(--tone) var(--sweep),#36425c var(--sweep));box-shadow:0 0 42px color-mix(in srgb,var(--tone) 12%,transparent)}.hs .face:before{content:"";position:absolute;inset:8px;border-radius:50%;z-index:-1;background:radial-gradient(circle at center,#252d43,#0b1120)}.hs .beat{font-size:clamp(48px,9vw,94px);line-height:1.14;font-variant-numeric:tabular-nums}.hs .meterName{color:var(--tone)}.hs .settings{display:grid;gap:19px}.hs #bpmDisplay{font-size:24px;font-weight:600}.hs .settings button{flex:auto}.hs .settings #tapTempo,.hs .settings #tapButton{height:64px;width:100%;border-radius:16px;font-size:16px;border:1px dashed var(--tone)}.hs #tapTempo:before,.hs #tapTempo:after{display:none}.hs [hidden]{display:none!important}' +
      '@media(max-width:680px){.hs .rhythm{grid-template-columns:1fr}.hs .face{max-width:230px}.hs .settings{gap:12px}}'
    );
  }

  function noetic() {
    intro('CAS v7.4   /   Simulation', 'Noetic State Engine',
      'Start the simulation to see how the three changing values affect the weighted score Θ.');
    const shell = box(mount, 'deck');
    const field = box(shell, 'state-field');
    const canvas = $('#canvas'), controls = $('#controls'), status = $('#status');
    field.append(canvas);
    const standby = box(field, 'standby');
    standby.textContent = 'Ready to simulate';
    const footer = box(shell, 'line spread');
    footer.append(controls);
    const badge = el('span', footer, 'Ready', 'tag');
    badge.id = 'simulationState';
    badge.setAttribute('role','status');
    shell.append(status);
    const start = $('#startBtn'), pause = $('#pauseBtn'), reset = $('#resetBtn');
    controls.append(start, pause, reset);
    start.classList.add('primary');
    const update = state => {
      start.disabled = state === 'Running';
      pause.disabled = !start.disabled;
      start.textContent = state === 'Paused' ? 'Resume' : 'Start';
      standby.hidden = state !== 'Ready';
      badge.textContent = state;
    };
    start.addEventListener('click', () => update('Running'));
    pause.addEventListener('click', () => update('Paused'));
    reset.addEventListener('click', () => {
      update('Ready');
      canvas.getContext('2d').clearRect(0,0,canvas.width,canvas.height);
    });
    document.addEventListener('visibilitychange', () => { if (document.hidden) pause.click(); });
    update('Ready');
    css(
      '.hs .state-field{position:relative;width:100%;height:clamp(300px,57vh,620px);overflow:hidden;border-radius:15px;background:#040b12}.hs .state-field #canvas{position:absolute;top:50px;left:10px;width:calc(100% - 20px);height:calc(100% - 100px)}' +
      '.hs #status,.hs #controls{position:static;transform:none}.hs #status{padding:14px;border-radius:12px;background:#090f1c;color:var(--tone);font:14px/1.8 ui-monospace,monospace;overflow-wrap:anywhere}.hs .standby:not([hidden]){display:grid;place-content:center;position:absolute;inset:0;background:repeating-radial-gradient(circle,#80dbc516 0 1px,transparent 1px 35px),radial-gradient(circle,#214455,transparent 60%);color:#dafff9;letter-spacing:.03em}.hs #controls{gap:6px;flex-wrap:wrap}'
    );
    // The original module initializes on DOMContentLoaded.
    setTimeout(() => window.dispatchEvent(new Event('resize')), 0);
  }

  function solar() {
    intro('Gravity observatory', 'Solar Nexus',
      'Tap the sky to add a comet. Select a world below to follow it. Planet sizes and distances are illustrative.');
    const deck = box(mount, 'deck');
    const stage = $('#canvas-container'), canvas = $('#solarCanvas');
    const hud = $('#hud'), cards = $('#planet-info'), controls = $('.controls');
    const slider = $('#speed-slider');
    slider.setAttribute('aria-label','Simulation speed');
    deck.append(stage, controls, hud, cards);
    const marker = box(stage, 'tracker');
    canvas.setAttribute('aria-label','Solar system. Select a point to add a comet.');
    const model = NeuralWeights, sim = model.simulation;
    const worlds = [...cards.children];
    const initialRadii = model.planets.map(planet => planet.radius);
    function place(reset = false) {
      const radius = Math.min(canvas.width,canvas.height) / 2;
      model.planets.forEach((planet, i) => {
        planet.radius = Math.max(2, initialRadii[i] * Math.min(.73,radius / 480));
        if (!i) {
          planet.x = canvas.width / 2;
          planet.y = canvas.height / 2;
        } else {
          if (reset || !sim.simTimeSeconds) planet.angle = i * 2.4;
          planet.distance = radius * (.08 + i * .103);
          planet.x = canvas.width / 2 + Math.cos(planet.angle) * planet.distance;
          planet.y = canvas.height / 2 + Math.sin(planet.angle) * planet.distance;
        }
      });
    }
    function selection(planet) {
      marker.hidden = !planet;
      worlds.forEach(card => press(card, card.dataset.planet === planet?.name));
    }
    worlds.forEach((card, i) => {
      card.setAttribute('role','button');
      card.tabIndex = 0;
      card.style.setProperty('--planet', model.planets[i].color);
      card.addEventListener('keydown', e => {
        if (['Enter',' '].includes(e.key)) { e.preventDefault(); card.click(); }
      });
      card.addEventListener('click', () => selection(model.planets[i]));
    });
    selection(null);
    const draw = window.render;
    // The original loop invokes render every frame but never increments elapsed
    // time, positions the Sun, or shows which orbit the user selected.
    let previous = performance.now();
    window.render = function() {
      const now = performance.now();
      if (sim.running) sim.realTimeSeconds += Math.min(.25, (now - previous) / 1000);
      previous = now;
      draw();
      if (sim.selectedPlanet) {
        const {x, y} = sim.selectedPlanet;
        marker.style.transform = 'translate(' + x + 'px,' + y + 'px)';
      }
    };
    $('#reset').addEventListener('click', () => {
      sim.realTimeSeconds = 0;
      setValue(slider, 1);
      selection(null);
      place(true);
      sim.ctx.clearRect(0,0,canvas.width,canvas.height);
    });
    canvas.addEventListener('click', () => {
      if (model.comets.length > 80) model.comets.shift();
    });
    window.addEventListener('resize', () => place());
    css(
      '.hs #canvas-container{height:clamp(280px,51vh,590px);position:relative;margin:0 auto}.hs #solarCanvas{display:block;width:100%;height:100%;border:0;cursor:crosshair;border-radius:15px}.hs .tracker{position:absolute;top:-15px;left:-15px;border-radius:50%;border:1.5px solid white;width:30px;height:30px;pointer-events:none}' +
      '.hs .controls,.hs #hud{position:static;max-width:none;display:flex;flex-wrap:wrap;margin:0;align-items:center;gap:10px 16px;background:none;border:0;box-shadow:none;padding:0;color:var(--muted)}.hs #hud{font-size:13px;justify-content:space-evenly;font-variant-numeric:tabular-nums}.hs #hud span,.hs .slider-label{color:var(--ink)}.hs .controls>div{flex:auto;display:flex;align-items:center;gap:6px}.hs .controls .slider-label{margin:0}.hs #speed-slider{width:auto;flex:auto}.hs #speed-value{min-width:44px;color:var(--tone)}' +
      '.hs #planet-info{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:8px;background:none;padding:0;margin:0}.hs .planet-card{padding:12px;background:#141d30;margin:0;color:var(--muted);width:auto;border:1px solid var(--line);border-radius:14px}.hs .planet-card:is(:hover,[aria-pressed=true]){border-color:var(--tone);background:#202c44;box-shadow:none}.hs .planet-card h3{display:flex;align-items:center;gap:9px;color:var(--ink);font-size:15px}.hs .planet-card h3:before{content:"";width:10px;height:10px;background:var(--planet);border-radius:50%;box-shadow:0 0 10px var(--planet)}.hs .planet-card p{font-size:12px}.hs .planet-card p:last-child{margin-bottom:0}' +
      '@media(max-width:550px){.hs .controls>div{order:-1;flex-basis:100%}.hs .controls button{flex:1}.hs #planet-info{grid-template-columns:1fr 1fr}.hs .planet-card{padding:9px}.hs #hud{font-size:12px;gap:6px 12px}}'
    );
  }

  function particlesLab() {
    const flock = app === 10;
    const canvas = $('#canvas'), controls = $('.controls'), hud = $('.hud');
    mount.append(canvas);
    const panel = box(mount, 'deck float');
    const top = box(panel, 'line spread');
    el('strong', top, flock ? 'Neural Particle Flock' : 'Resonant Fields');
    const collapse = button(top, 'Hide controls', 'foldControls', () => {
      controls.hidden = !controls.hidden;
      collapse.textContent = controls.hidden ? 'Show controls' : 'Hide controls';
      collapse.setAttribute('aria-expanded',String(!controls.hidden));
    });
    collapse.setAttribute('aria-expanded','true');
    el('p', panel, 'Move to attract. Tap to send a pulse.', 'hint');
    panel.append(controls);
    mount.append(hud);
    controls.querySelectorAll('input, select').forEach(node => {
      const label = node.parentElement.querySelector('label');
      label.htmlFor = node.id;
      if (node.type !== 'range') return;
      const output = el('output', label, node.value);
      node.addEventListener('input', () => {
        output.textContent = node.value;
        if (node.id === 'trailLength') {
          // A single shift per update could never shrink an existing trail.
          particles.forEach(p => {
            if (p.trail.length > +node.value) {
              if (flock) p.trail.splice(0, p.trail.length - Number(node.value));
              else p.trail.length = Number(node.value);
            }
          });
        }
      });
    });
    const pause = $('#pauseBtn');
    $('#resetBtn').addEventListener('click', () => {
      if (pause.textContent === 'Resume') pause.click();
    });
    canvas.addEventListener('pointermove', e => {
      if (e.pointerType !== 'mouse') canvas.dispatchEvent(new MouseEvent('mousemove',{clientX:e.clientX,clientY:e.clientY}));
    });
    // Keep the original forces and themes. Coalesce trail segments by particle
    // so the longest setting doesn't issue 50,000 independent fills per frame.
    function trail(p, context, color) {
      context.strokeStyle = color;
      context.lineWidth = 2;
      context.beginPath();
      let last = p;
      context.moveTo(p.x, p.y);
      for (let j = 0; j < p.trail.length; j++) {
        const point = p.trail[flock ? p.trail.length - j - 1 : j];
        if (Math.abs(point.x - last.x) > canvas.width / 2 || Math.abs(point.y - last.y) > canvas.height / 2) context.moveTo(point.x, point.y);
        else context.lineTo(point.x, point.y);
        last = point;
      }
      context.stroke();
    }
    const pen = canvas.getContext('2d');
    if (flock) {
      // The template divides by zero on its first frame, poisoning every
      // subsequent interpolated FPS value without this finite seed.
      const originalFrame = window.animate;
      window.animate = function(now) {
        if (!Number.isFinite(fps)) fps = 0;
        if (!lastTime || lastTime === now) lastTime = now - 16;
        originalFrame(now);
      };
      Particle.prototype.draw = function() {
        trail(this, pen, currentTheme.gradient[0]);
        pen.fillStyle = currentTheme.particle;
        pen.beginPath();
        pen.arc(this.x,this.y,this.size,0,Math.PI * 2);
        pen.fill();
      };
    } else {
      window.render = function() {
        if (paused) return;
        const palette = colors[colorThemeSelect.value];
        pen.fillStyle = 'rgba(3,6,16,.22)';
        pen.fillRect(0,0,canvas.width,canvas.height);
        particles.forEach((p,i) => {
          trail(p,pen,'rgba(' + palette[(i+1) % 3] + ',.38)');
          pen.fillStyle = 'rgb(' + palette[i % 3] + ')';
          pen.beginPath();
          pen.arc(p.x,p.y,2.5,0,2*Math.PI);
          pen.fill();
        });
        if (mouse.clickTime > 0) {
          pen.beginPath();
          pen.arc(mouse.x,mouse.y,150 - 10 * mouse.clickTime,0,2*Math.PI);
          pen.strokeStyle = '#c6efff88';
          pen.stroke();
        }
      };
    }
    css(
      'body.hs{padding:0;overflow:hidden;height:100vh}.hs .board{width:100%;height:100%}.hs #canvas{position:absolute;display:block;inset:0;width:100%;height:100%;touch-action:none;cursor:crosshair}.hs .float{position:absolute;inset:14px auto auto 14px;z-index:5;padding:16px;gap:4px;width:min(332px,calc(100% - 28px));max-height:calc(100vh - 84px);overflow:auto}.hs .float strong{font-size:16px;letter-spacing:-.03em}.hs .float .hint{margin:0;font-size:13px}.hs #foldControls{min-height:34px;font-size:12px;padding:7px}' +
      '.hs .float .controls:not([hidden]){display:grid;gap:8px;margin:10px 0 0;padding:0;transform:none;position:static;grid-template-columns:1fr;backdrop-filter:none;background:none}.hs .controls[hidden]{display:none}.hs .controls>div{display:grid;gap:2px}.hs .controls label{margin:0;color:var(--muted)}.hs .controls>div:last-child{grid-template-columns:1fr 1fr;gap:8px;margin-top:6px}.hs .hud{position:absolute;display:flex;gap:18px;inset:auto auto 14px 14px;color:var(--muted);font-size:13px;pointer-events:none}.hs .hud span{font-variant-numeric:tabular-nums;color:var(--ink)}' +
      '@media(max-width:550px){.hs .float .controls:not([hidden]){grid-template-columns:1fr 1fr;align-items:start}.hs .controls>div:last-child{grid-column:1/-1}.hs .controls select{width:100%;font-size:12px;min-height:34px;padding:5px}.hs .float .controls label{font-size:12px;min-width:0}}'
    );
  }

  function fractal() {
    // Each saved edition keeps its own range limits, keyboard commands and
    // opening palette. The six share the same corrected complex-plane mapping.
    const editions = [
      ['Ocean', ['101935','204586','36bce3','c4ffff','8672db'], -.8, .156],
      ['Saffron', ['231235','9a354a','fa884b','fff0a4','ff5074'], -.4, .6],
      ['Aurora', ['0a1c39','17568a','0eb597','ddffbb','27c1ee'], -.70176,-.3842],
      ['Iris', ['180f36','583c9e','c576dc','ffe4f8','4b9cf7'], -.7269,.1889],
      ['Coral', ['09182d','015c7a','ff576d','fff7cc','f78a59'], .285,.01],
      ['Moonlight', ['101428','343c75','8998df','f1edff','91ffff'], -.835,-.2321]
    ];
    const variant = app - 12;
    let palette = variant, julia = false, cx = -.5, cy = 0, magnification = 1;
    intro('Fractal Odyssey   /   ' + editions[variant][0], 'Fractal Odyssey Studio',
      'Tap the image to zoom in at that point. Use the arrow keys to pan or Shift + tap to zoom out.');
    const deck = box(mount, 'deck fractals'), stage = box(deck,'fractal-stage'), panel = box(deck,'settings');
    const canvas = el('canvas', stage, '', 'screen');
    canvas.id = 'appCanvas';
    canvas.tabIndex = 0;
    canvas.width = 800;
    canvas.height = 600;
    canvas.setAttribute('aria-label','Fractal view. Use arrow keys to move and plus or minus to zoom.');
    const hud = box(stage,'line spread');
    const hudZoom = el('strong', hud), coordinates = el('span',hud);
    hudZoom.id = variant < 2 ? 'zoomHUD' : 'zoomReadout';
    coordinates.id = variant < 2 ? 'coordHUD' : 'coordReadout';
    const ctx = canvas.getContext('2d', {alpha:false});
    const w = canvas.width, h = canvas.height;
    const pixels = ctx.createImageData(w,h);
    const toolbar = box(panel, 'line spread');
    const title = el('strong', toolbar, 'Mandelbrot');
    title.id = 'fractalMode';
    soundToggle(toolbar);
    const mode = button(panel, 'Explore Julia', [12,13,15].includes(app) ? 'toggleMode' : 'modeToggle', () => {
      julia = !julia;
      title.textContent = julia ? 'Julia' : 'Mandelbrot';
      mode.textContent = 'Explore ' + (julia ? 'Mandelbrot' : 'Julia');
      reset();
    }, 'primary');
    const paletteButton = button(panel, '', ['colorPalette','colorPalette','paletteCycle','colorPalette','paletteBtn','paletteBtn'][variant], () => cycle(1));
    paletteButton.className = 'change-palette';
    const sample = el('span', paletteButton, '', 'colors');
    const paletteName = el('span', paletteButton);
    const group = box(panel, 'rail');
    const minus = button(group,'−','zoomOut', () => zoomBy(.5));
    button(group,'Reset view','resetView',reset);
    const plus = button(group,'+','zoomIn', () => zoomBy(2));
    minus.setAttribute('aria-label','Zoom out');
    plus.setAttribute('aria-label','Zoom in');
    const original = $('#iterationSlider,#iterationDepth,#iterations,#iterDepth,#iterSlider');
    const slider = dial(panel,'Iterations',original.id,Number(original.min),Number(original.max),Number(original.value),schedule,Number(original.step) || 1);
    slider.previousElementSibling.firstElementChild.id = 'iterReadout';
    const range = app === 12 ? dial(panel,'Zoom','zoomLevel',1,100,1,value => {
      magnification = value;
      schedule();
    }) : null;
    const tips = el('p', panel, 'Increase iterations to reveal detail around the boundary.', 'hint');
    if (app === 15) tips.textContent += ' Use Space or R to cycle palettes.';
    const maxZoom = range ? 100 : 1e9;
    let frame = 0, colors, serial = 0;
    function ramp() {
      const [name, hex] = editions[palette];
      paletteName.textContent = 'Palette · ' + name;
      sample.style.background = 'linear-gradient(90deg,#' + hex.join(',#') + ')';
      body.style.setProperty('--tone','#' + hex[3]);
      const swatches = hex.map(s => s.match(/../g).map(channel => parseInt(channel,16)));
      colors = Array.from({length:1024},(_, i) => {
        const pos = i * swatches.length / 1024;
        const left = Math.floor(pos);
        return swatches[left].map((n, c) => Math.round(n + (swatches[(left+1) % swatches.length][c] - n) * (pos-left)));
      });
    }
    function cycle(sign) {
      palette = (palette + sign + editions.length) % editions.length;
      ramp();
      note(660, .095, 'sine', .045);
      schedule();
    }
    function reset() {
      cx = julia ? 0 : -.5;
      cy = 0;
      magnification = 1;
      schedule();
    }
    function zoomBy(factor, x = .5, y = .5) {
      const span = 3.45 / magnification;
      const amount = Math.max(1,Math.min(maxZoom,magnification * factor));
      if (amount === magnification) return;
      cx += (x - .5) * span;
      cy -= (y - .5) * span * h / w;
      magnification = amount;
      schedule();
    }
    canvas.addEventListener('click', e => {
      const r = canvas.getBoundingClientRect();
      zoomBy(e.shiftKey ? .5 : 2, (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
    });
    window.addEventListener('keydown', e => {
      if (e.ctrlKey || e.metaKey || e.altKey || e.target.closest('input,select,button')) return;
      const move = .4 / magnification;
      if (e.key === 'ArrowLeft') cx -= move;
      else if (e.key === 'ArrowRight') cx += move;
      else if (e.key === 'ArrowUp') cy += move;
      else if (e.key === 'ArrowDown') cy -= move;
      else if (e.key === '+' || e.key === '=') zoomBy(2);
      else if (e.key === '-') zoomBy(.5);
      else if (e.key === ' ' && app === 17) zoomBy(.5);
      else if (e.key === ' ' && app === 15) cycle(1);
      else if (e.key === 'r' && app === 15) cycle(-1);
      else if (e.key === 'r' || (e.key === ' ' && app === 16)) reset();
      else return;
      e.preventDefault();
      schedule();
    });
    function schedule() {
      cancelAnimationFrame(frame);
      minus.disabled = magnification <= 1;
      plus.disabled = magnification >= maxZoom;
      hudZoom.textContent = magnification.toLocaleString('en-US') + '×';
      const digits = Math.min(12,Math.ceil(Math.log10(magnification)) + 3);
      coordinates.textContent = cx.toFixed(digits) + ', ' + cy.toFixed(digits);
      if (range) {
        range.value = magnification;
        range.previousElementSibling.firstElementChild.textContent = range.value;
      }
      canvas.setAttribute('aria-busy','true');
      const scale = 3.45 / (w * magnification), max = +slider.value;
      const [, , jx, jy] = editions[variant];
      const data = pixels.data;
      let y = 0;
      // Slice long iterations across frames. Superseded paints are cancelled
      // on the next input so zoom or dragging a slider never queues full images.
      function paint() {
        const start = performance.now(), from = y;
        for (; y < h; y++) {
          if (y > from && performance.now() - start > 9) break;
          const py = cy + (h / 2 - y) * scale;
          for (let x = 0; x < w; x++) {
            const px = cx + (x - w / 2) * scale;
            const re = julia ? jx : px, im = julia ? jy : py;
            let zr = julia ? px : 0, zi = julia ? py : 0, count = 0;
            const q = (px - .25) ** 2 + py * py;
            if (!julia && (q * (q + px - .25) <= .25 * py * py || (px + 1) ** 2 + py * py < .0625)) count = max;
            while (count < max && zr * zr + zi * zi <= 4) {
              const real = zr * zr - zi * zi + re;
              zi = 2 * zr * zi + im;
              zr = real;
              count++;
            }
            const offset = (y * w + x) * 4;
            let color = null;
            if (count < max) {
              const smooth = count + 1 - Math.log2(Math.log2(zr * zr + zi * zi) * .5);
              color = colors[Math.floor(135 * Math.sqrt(Math.max(0,smooth))) % 1024];
            }
            data[offset] = color ? color[0] : 6;
            data[offset+1] = color ? color[1] : 9;
            data[offset+2] = color ? color[2] : 22;
            data[offset+3] = 255;
          }
        }
        ctx.putImageData(pixels,0,0,0,from,w,y - from);
        if (y < h) frame = requestAnimationFrame(paint);
        else {
          canvas.dataset.paint = String(++serial);
          canvas.setAttribute('aria-busy','false');
        }
      }
      frame = requestAnimationFrame(paint);
    }
    css(
      '.hs .fractals{grid-template-columns:minmax(0,1fr) 254px;align-items:center;gap:24px}.hs .settings{display:grid;gap:15px;align-content:start}.hs .settings .dial{min-width:0}.hs .settings strong{font-size:18px;letter-spacing:-.03em}.hs #studioSound{font-size:12px;padding:7px;min-height:34px}.hs .change-palette{display:flex;gap:10px;align-items:center}.hs .colors{width:44px;height:22px;border-radius:6px}.hs #appCanvas{cursor:zoom-in;aspect-ratio:4/3;touch-action:manipulation}.hs .fractal-stage .line{margin-top:12px;color:var(--muted);font:12px/1.4 ui-monospace,monospace;overflow-wrap:anywhere}.hs .fractal-stage strong{color:var(--tone)}.hs .settings .rail{grid-template-columns:1fr 2.7fr 1fr}.hs :is(#zoomOut,#zoomIn){font-size:19px;padding:5px}' +
      '@media(max-width:800px){.hs .fractals{grid-template-columns:1fr;gap:14px}.hs .settings{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.hs .settings>:is(.line,.rail,.hint,.dial){grid-column:1/-1}.hs .colors{width:21px;height:15px;flex-shrink:0}.hs .change-palette{gap:6px}.hs .settings button{font-size:13px;padding:8px}}'
    );
    ramp();
    schedule();
  }

  // Keep the original scene canvases and simulation controls when applicable.
  // Only remove the old layout after the saved elements have been moved.
  const originalNodes = Array.from(body.children).filter(n => !n.matches('script,style,link'));
  body.append(mount);
  if (app <= 4) forge();
  else if (app === 5) drift();
  else if (app <= 7) trainer();
  else if (app === 8) noetic();
  else if (app === 9) solar();
  else if (app <= 11) particlesLab();
  else fractal();
  for (const n of originalNodes) if (!mount.contains(n)) n.remove();
  body.dataset.studio = String(app);
  window.dispatchEvent(new Event('resize'));
})();
});
