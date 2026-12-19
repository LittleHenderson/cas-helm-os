(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const player = document.querySelector('.player');
  const scene = $('scene'), pointer = $('pointer'), run = $('run');
  const termTech = $('term-tech'), termPlain = $('term-plain');
  const voiceToggle = $('voiceToggle'), narrationAudio = $('narrationAudio');
  const tourVideo = $('tourVideo'), videoSoundToggle = $('videoSoundToggle');

  // Format: [imageKey, stepHeadline, captionText, firstPointerXY, secondPointerXY, imageAlt, techTerm, plainEnglishTerm]
  // Coordinates use the exact 1400x880 desktop capture (or 390x844 for phone_hero).
  const tour = [
    [
      'hero',
      'Operate the live sunset stage',
      $('caption').textContent,
      [261, 135],
      [734, 135],
      scene.alt,
      'ExactFraction 2-Bone IK & Prompt Load',
      'Zero-Slip Bike Gears & Speed Control'
    ],
    [
      'xray',
      'Look inside the 36-layer brain',
      'Select Mechanic · X-Ray in the top bar. Green layers (0–21) stay permanently locked to protect 70,823 safety, honesty, and memory wires. Gold layers (22–35) show the late decision floor where 32 isolated switches were proven 29.0x stronger than random groups.',
      [261, 135],
      [1240, 210],
      'Mechanic X-Ray mode overlaying the 36 neural layers and exact bike kinematics on the sunset stage',
      '36-Layer Mechanic X-Ray & 70,823 Disallow Shield',
      'Live Glass-Box Circuit-Breaker Map'
    ],
    [
      'fwsp_lab',
      'Fold data into math and self-heal corruption',
      'Open Organ Workbench (9) -> Tab 1. FWSP Lab and click Pack -> Erase 2 -> Recall. HELM encodes your live Pelican settings into neural math tables with zero readable plaintext, intentionally deletes 2 rows, heals them automatically, and recovers 0-byte diff in under 1 millisecond.',
      [734, 135],
      [1241, 238],
      'Tab 1 FWSP Lab showing live sub-millisecond pack, erase 2 rows, self-heal, and 0-byte diff recall with a clickable neural URI',
      'FWSP v2.1 (gf256_mds) & Neural URI',
      'Self-Healing Neural Math Filing Cabinet'
    ],
    [
      'fwsp_lifecycle',
      'Pack, unload to zero, and re-open this whole app',
      'Scroll inside Tab 1 and click Run 5-Step Dual-Codec Proof. HELM packs all 3 files of this live showcase (116,971 bytes) into BOTH MDS and O4 neural banks, launches live out of storage, saves your settings, clears active memory back to 0.0 residue, and re-opens cold.',
      [983, 325],
      [983, 460],
      'Full-App 5-Step Dual-Codec FWSP Lifecycle showing PASSED (MDS + O4), Collapse Residual 0, and Absent After Rollback true',
      '5-Step Dual-Codec FWSP Lifecycle (MDS + O4)',
      'Store Whole Live App, Collapse to Zero, Re-Open Cold'
    ],
    [
      'unity_eye',
      'Give the AI real multi-zoom pixel eyes',
      'Select Unity Eye v3 in the top bar (or Tab 2 -> Capture & Inspect Live Canvas). HELM captures 2 real browser frames 250 ms apart and scores 11 views — whole screen (d1), 4 quadrants (d2), 4 border edges (d3), and motion between frames (d4) — proving real pixels moved.',
      [884, 255],
      [1120, 420],
      'Tab 2 Unity Eye v3 displaying real live canvas inspection metrics d1 through d4 and PASS_ALIVE_CONCERT in 10.33 ms',
      'Unity Eye v3 (d1-d4 Multi-Scale Vision)',
      '4-Zoom Real Pixel Eyes (Zero Bluffing)'
    ],
    [
      'drs_airbag',
      'Test the 7-lock self-repair safety airbag',
      'Select DRS Airbag (Tab 3) to test 8 real repair scenarios. Any shortcut that touches the live 24/7 GPU, compresses weights onto CPU, touches any of the 70,823 protected wires, or loses even 1 check is blocked automatically. Case #8 stages a verified patch for human review.',
      [1100, 310],
      [1180, 560],
      'Tab 3 X-Ray & DRS showing layer L32 selected and Case #8 STAGED_PENDING_OWNER_REVIEW with all 7 safety locks passing',
      'DRS (Differential Replication Surgery) 7-Lock Airbag',
      'Fail-Closed Self-Repair Safety System'
    ],
    [
      'wide_recipe',
      'Compute exact fractions — and refuse to guess',
      'Open Tab 4. WideRecipe, choose Density Refusal (mL+g), and click Run Exact Check. Ordinary AIs silently invent fake conversions when adding 250 mL of liquid to 100 g of powder. HELM keeps exact fractions when units match and honestly refuses when density is missing.',
      [1116, 222],
      [1207, 294],
      'Tab 4 WideRecipeBook demonstrating live exact-fraction refusal on incompatible volume-to-weight units 250 mL + 100 g',
      'WideRecipeBook Exact-Fraction Co-Processor',
      'Exact Calculator That Refuses to Guess'
    ],
    [
      'moe_108',
      'Route any task to 1 of 108 on-call specialists',
      'Open Tab 5. 108 MoE, type any request, and click Route k=1. In under 1 millisecond, HELM routes the job to the single best specialist out of 108 (such as C3 UI/UX) and reveals its clickable neural:// address instead of waking up 108 models at once.',
      [1204, 238],
      [1140, 440],
      'Tab 5 108 MoE routing a UI design query to specialist C3 UI/UX in 0.650 ms with clickable neural://nested_moe/C3 address',
      '108-Specialist Nested MoE (k=1) & neural://',
      '108 On-Call Experts in One Addressable Bank'
    ],
    [
      'fractal_40',
      'Scan 4 worlds to catch hidden blind spots',
      'Open Tab 6. 40-Elem Fractal and click Evaluate 40 Elements. HELM maps reasoning across 40 lenses in 4 worlds (Physical, Emotional, Mental, Purpose) and measures Lacunarity (missing coverage gaps like 5/7) plus Mirror Balance (8:5:2) before answering.',
      [1069, 262],
      [1110, 480],
      'Tab 6 40-Element Noetic Fractal radar evaluating 40 viewpoints with Lacunarity 5/7 and Mirror 8:5:2 balance',
      '40-Element Noetic Fractal & Lacunarity',
      '4-World Blind-Spot Radar'
    ],
    [
      'cube_cjt',
      'Link shared facts and stop AI bluffing',
      'Open Tab 7. CubeOsc and click Find Common Parts (and explore Tab 8. CJT & Dial). CubeOsc discovers shared parts across concepts ("drivetrain") with zero writes on casual chat, while CJT checks every reply pre-delivery to catch bluffing or made-up math.',
      [1040, 238],
      [1120, 460],
      'Tab 7 CubeOsc finding shared part drivetrain across two objects in 4.89 ms alongside Tab 8 CJT Honesty Guard',
      'Async CTT CubeOsc & CJT 3-Flag Guard',
      'Fact-Link Memory & Pre-Delivery Lie Detector'
    ],
    [
      'receipts_vault',
      'Audit every pass and honest failure in the vault',
      'Open Tab 9. Receipts Vault to inspect exact unrounded AWS test results: Track 3 zero-prompt Quiet-Slot Surgery beating heavy prompt rulebooks (113/184 vs 94/184 and 76/184), Option 1 climbing to 143/184, 6/6 cross-model 4B/8B portability, and honest failures kept on record.',
      [1285, 97],
      [1120, 450],
      'Tab 9 Receipts Vault showing exact Track 0 through Track 4 bar charts, Option 2A/2B scores, and Solo HELM provenance badges',
      'Tracks 0-4, Option 2A/2B & Provenance Vault',
      'Open Scientific Lab Notebook (Zero Hidden Failures)'
    ],
    [
      'phone_hero',
      'Run the full showcase cleanly on your phone',
      'On a 390px phone screen, the sunset pelican rides unobstructed above a compact 45-pixel telemetry bar with zero side-scrolling. Tap Controls to adjust sliders or tap Organ Workbench (9) to test every real HELM breakthrough from your pocket.',
      [195, 760],
      [295, 130],
      'Mobile 390x844 view of Glass-Box Pelican with the pelican riding unobstructed above the compact bottom telemetry bar',
      'Responsive 390px Mobile Glass-Box',
      'Zero-Overflow Pocket Walkthrough'
    ]
  ];

  const silentDuration = 7800;
  let current = 0, elapsed = 0, started = 0, timer = 0, playing = false, finished = false;
  let voiceOn = false;
  let audioManifest = null;
  let manifestPromise = null;

  const src = name => '/static/glass_box_guide/' + name + '.jpg';
  const pad2 = n => (n < 10 ? '0' + n : String(n));

  function loadManifest() {
    if (audioManifest) return Promise.resolve(audioManifest);
    if (!manifestPromise) {
      manifestPromise = fetch('/static/glass_box_guide/pelican-narration-manifest.json', { cache: 'no-store' })
        .then(r => (r.ok ? r.json() : null))
        .then(data => {
          if (data && Array.isArray(data.steps) && data.steps.length === tour.length) {
            audioManifest = data;
          }
          return audioManifest;
        })
        .catch(() => null);
    }
    return manifestPromise;
  }

  function stepDurationMs(i) {
    if (voiceOn && audioManifest && audioManifest.steps[i]) {
      return Math.max(2000, Math.round(audioManifest.steps[i].duration_sec * 1000));
    }
    return silentDuration;
  }

  function stopNarrationAudio() {
    if (narrationAudio && !narrationAudio.paused) {
      narrationAudio.pause();
    }
  }

  function syncAudioToStep(i, shouldPlay) {
    if (!narrationAudio || !voiceOn) return;
    loadManifest().then(man => {
      if (!voiceOn || !man || !man.steps[i]) return;
      const targetSec = Number(man.steps[i].start_sec) || 0;
      const applySeekAndPlay = () => {
        try {
          if (Math.abs((narrationAudio.currentTime || 0) - targetSec) > 0.25) {
            narrationAudio.currentTime = targetSec;
          }
        } catch (_) {}
        if (shouldPlay && playing && voiceOn) {
          if (tourVideo && !tourVideo.paused) tourVideo.pause();
          const p = narrationAudio.play();
          if (p && typeof p.catch === 'function') p.catch(() => {});
        }
      };
      if (narrationAudio.readyState >= 1) {
        applySeekAndPlay();
      } else {
        narrationAudio.addEventListener('loadedmetadata', applySeekAndPlay, { once: true });
        narrationAudio.load();
      }
    });
  }

  function updateVoiceUI() {
    if (!voiceToggle) return;
    voiceToggle.classList.toggle('active', voiceOn);
    voiceToggle.setAttribute('aria-pressed', String(voiceOn));
    const u = voiceToggle.querySelector('use');
    if (u) u.setAttribute('href', voiceOn ? '#vol-on' : '#vol-off');
    const sp = voiceToggle.querySelector('span');
    if (sp) sp.textContent = voiceOn ? 'Voice: On (George)' : 'Voice: Muted';
  }

  const segments = tour.map((step, i) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.title = pad2(i + 1) + '. ' + step[1];
    button.setAttribute('aria-label', button.title);
    button.addEventListener('click', () => jump(i));
    $('timeline').append(button);
    return button;
  });

  function updateRun() {
    run.querySelector('use').setAttribute('href', playing ? '#pause' : '#play');
    run.querySelector('span').textContent = playing ? 'Pause' : finished ? 'Replay tour' : elapsed || current ? 'Resume' : 'Play tour';
    document.querySelector('.copy').setAttribute('aria-live', playing ? 'off' : 'polite');
    player.classList.toggle('playing', playing);
  }

  function updateFrame() {
    const step = tour[current];
    const dur = stepDurationMs(current);
    const phone = step[0] === 'phone_hero';
    const second = elapsed >= dur * 0.43;
    const name = step[0];
    if (scene.getAttribute('src') !== src(name)) {
      scene.src = src(name);
      scene.alt = step[5];
      $('zoom').classList.toggle('phone', phone);
      if (!reduced.matches && scene.animate) {
        scene.animate(
          [{ opacity: 0.42, transform: 'scale(1.018)' }, { opacity: 1, transform: 'scale(1)' }],
          { duration: 520, easing: 'ease-out' }
        );
      }
    }
    const [x, y] = step[second ? 4 : 3];
    pointer.style.left = (phone ? 50 + (x - 195) / 844 * 880 / 14 : x / 14) + '%';
    pointer.style.top = (100 * y / (phone ? 844 : 880)) + '%';
    segments[current].style.setProperty('--progress', Math.min(100, elapsed / dur * 100) + '%');
  }

  function select(i) {
    current = (i + tour.length) % tour.length;
    elapsed = 0;
    finished = false;
    started = performance.now();
    $('index').textContent = pad2(current + 1) + ' / ' + pad2(tour.length);
    $('headline').textContent = tour[current][1];
    $('caption').textContent = tour[current][2];
    if (termTech) termTech.textContent = tour[current][6];
    if (termPlain) termPlain.textContent = tour[current][7];
    segments.forEach((s, n) => {
      s.setAttribute('aria-current', String(current === n));
      s.classList.toggle('past', n < current);
      s.style.removeProperty('--progress');
    });
    pointer.hidden = !playing;
    updateFrame();
    updateRun();
    if (voiceOn && playing) {
      syncAudioToStep(current, true);
    }
  }

  function pause() {
    const dur = stepDurationMs(current);
    if (playing) elapsed = Math.min(dur, performance.now() - started);
    playing = false;
    clearInterval(timer);
    stopNarrationAudio();
    updateRun();
  }

  function startTour(seekCurrentAudio) {
    if (finished) select(0);
    playing = true;
    pointer.hidden = false;
    started = performance.now() - elapsed;
    updateRun();
    if (voiceOn && seekCurrentAudio) {
      syncAudioToStep(current, true);
    } else if (voiceOn && narrationAudio) {
      if (tourVideo && !tourVideo.paused) tourVideo.pause();
      const p = narrationAudio.play();
      if (p && typeof p.catch === 'function') p.catch(() => {});
    }
    tick();
    timer = setInterval(tick, 60);
    if (player.getBoundingClientRect().bottom > innerHeight) player.scrollIntoView({ block: 'nearest' });
  }

  function jump(index) {
    const wasPlaying = playing;
    pause();
    select(index);
    if (wasPlaying || voiceOn) {
      startTour(true);
    }
  }

  function tick() {
    const dur = stepDurationMs(current);
    if (voiceOn && audioManifest && narrationAudio && !narrationAudio.paused && narrationAudio.readyState >= 2) {
      const st = audioManifest.steps[current];
      if (st) {
        const audioElapsed = (narrationAudio.currentTime - st.start_sec) * 1000;
        if (audioElapsed >= 0) {
          elapsed = Math.min(dur, audioElapsed);
          started = performance.now() - elapsed;
        }
      }
    } else {
      elapsed = Math.min(dur, performance.now() - started);
    }
    updateFrame();
    if (elapsed < dur) return;
    if (current + 1 < tour.length) {
      select(current + 1);
    } else {
      finished = true;
      pointer.hidden = true;
      pause();
    }
  }

  run.addEventListener('click', () => {
    if (playing) { pause(); return; }
    startTour(elapsed === 0);
  });

  if (voiceToggle) {
    voiceToggle.addEventListener('click', () => {
      voiceOn = !voiceOn;
      updateVoiceUI();
      if (voiceOn) {
        loadManifest().then(() => {
          if (!voiceOn) return;
          if (playing) {
            elapsed = 0;
            started = performance.now();
            syncAudioToStep(current, true);
          } else {
            elapsed = 0;
            startTour(true);
          }
        });
      } else {
        stopNarrationAudio();
        started = performance.now() - Math.min(silentDuration, elapsed);
      }
    });
    updateVoiceUI();
  }

  function updateVideoSoundUI() {
    if (!tourVideo || !videoSoundToggle) return;
    const unmuted = !tourVideo.muted && tourVideo.volume > 0;
    videoSoundToggle.classList.toggle('active', unmuted);
    videoSoundToggle.setAttribute('aria-pressed', String(unmuted));
    const u = videoSoundToggle.querySelector('use');
    if (u) u.setAttribute('href', unmuted ? '#vol-on' : '#vol-off');
    const sp = videoSoundToggle.querySelector('span');
    if (sp) sp.textContent = unmuted ? 'Mute voice' : 'Unmute voice';
  }

  if (tourVideo && videoSoundToggle) {
    videoSoundToggle.addEventListener('click', () => {
      const willUnmute = tourVideo.muted || tourVideo.volume === 0;
      if (willUnmute) {
        if (playing) pause();
        tourVideo.muted = false;
        if (tourVideo.volume === 0) tourVideo.volume = 1.0;
        if (tourVideo.paused) {
          const p = tourVideo.play();
          if (p && typeof p.catch === 'function') p.catch(() => {});
        }
      } else {
        tourVideo.muted = true;
      }
      updateVideoSoundUI();
    });
    tourVideo.addEventListener('volumechange', updateVideoSoundUI);
    tourVideo.addEventListener('play', () => {
      if (!tourVideo.muted && playing) pause();
      updateVideoSoundUI();
    });
    updateVideoSoundUI();
  }

  $('back').addEventListener('click', () => jump(current - 1));
  $('advance').addEventListener('click', () => jump(current + 1));

  player.addEventListener('keydown', e => {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    e.preventDefault();
    jump(current + (e.key === 'ArrowRight' ? 1 : -1));
    if (segments.includes(e.target)) segments[current].focus();
  });

  document.addEventListener('visibilitychange', () => { if (document.hidden && playing) pause(); });

  document.querySelectorAll('button[data-go]').forEach(b => b.addEventListener('click', () => {
    jump(Number(b.dataset.go));
    player.focus({ preventScroll: true });
    player.scrollIntoView({ block: 'center', behavior: reduced.matches ? 'instant' : 'smooth' });
  }));

  const viewer = $('enlarged');
  $('zoom').addEventListener('click', () => {
    pause();
    $('large-title').textContent = tour[current][1] + ' — ' + tour[current][7];
    $('large-caption').textContent = tour[current][2];
    $('large').src = scene.src;
    $('large').alt = scene.alt;
    viewer.showModal();
  });
  $('dismiss').addEventListener('click', () => viewer.close());
  viewer.addEventListener('click', e => { if (e.target === viewer) viewer.close(); });

  select(0);

  const search = $('find');
  const topics = [...document.querySelectorAll('.topics article')];
  function filter() {
    const words = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    for (const article of topics) {
      const title = article.querySelector('h3').textContent;
      for (const entry of article.querySelectorAll('details')) {
        const text = (title + ' ' + entry.textContent).toLowerCase();
        entry.hidden = words.length > 0 && !words.every(w => text.includes(w));
      }
      article.hidden = !article.querySelector('details:not([hidden])');
    }
    $('empty').hidden = topics.some(t => !t.hidden);
  }
  function reset() { search.value = ''; filter(); search.focus(); }
  search.addEventListener('input', filter);
  $('reset').addEventListener('click', reset);

  document.addEventListener('keydown', e => {
    if (viewer.open || e.ctrlKey || e.altKey || e.metaKey) return;
    if (e.key === 'Escape' && e.target === search) reset();
    if (e.key === '/' && e.target !== search) { e.preventDefault(); search.focus(); }
  });

  // Draw the exact HELM OS starfield and orbit motif once per viewport size.
  const canvas = $('sky');
  function paint() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    const ratio = Math.min(2, devicePixelRatio || 1);
    canvas.width = w * ratio;
    canvas.height = h * ratio;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.scale(ratio, ratio);
    let seed = 314159;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < w * h / 3600; i++) {
      ctx.fillStyle = 'rgba(183,207,255,' + (0.09 + random() * 0.34) + ')';
      ctx.beginPath();
      ctx.arc(w * random(), h * random(), random() * 0.95 + 0.18, 0, Math.PI * 2);
      ctx.fill();
    }
    const band = ctx.createLinearGradient(0, 0, w, 0);
    band.addColorStop(0, '#6ccaff40');
    band.addColorStop(0.22, '#6ccaff16');
    band.addColorStop(1, '#ba83ff40');
    ctx.strokeStyle = band;
    ctx.lineWidth = 0.55;
    for (let n = 0; n < 20; n++) {
      ctx.beginPath();
      ctx.moveTo(0, h * (0.9 - n * 0.006));
      ctx.bezierCurveTo(0.41 * w, h * (1.07 + n * 0.009), 0.58 * w, h * (0.12 - n * 0.012), w, h * (0.27 + n * 0.009));
      ctx.stroke();
    }
  }
  if ('ResizeObserver' in window) new ResizeObserver(paint).observe(canvas);
  else paint();
})();
