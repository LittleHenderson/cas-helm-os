(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const player = document.querySelector('.player');
  const scene = $('scene'), pointer = $('pointer'), run = $('run');
  const proveText = $('prove-text'), metaphorText = $('metaphor-text');
  const termTech = $('term-tech'), termPlain = $('term-plain');
  const voiceToggle = $('voiceToggle'), narrationAudio = $('narrationAudio');
  const tourVideo = $('tourVideo'), videoSoundToggle = $('videoSoundToggle');

  // Format: [imageKey, stepHeadline, captionText, firstPointerXY, secondPointerXY, imageAlt, techTerm, plainEnglishTerm, whatProving, metaphor]
  const tour = [
    [
      'hero',
      'Operate the live sunset stage',
      $('caption').textContent,
      [261, 135],
      [734, 135],
      scene.alt,
      'ExactFraction 2-Bone IK & Prompt Load',
      'Zero-Slip Bike Gears & Speed Control',
      'Exact precision that never slips or drifts over time.',
      'A master Swiss watch where every gear tooth locks cleanly forever instead of rounding decimals.'
    ],
    [
      'xray',
      'Look inside the 36-layer brain',
      'Select Mechanic · X-Ray in the top bar. Hover or click any bar: green layers (0–21) stay permanently locked solid over 70,823 safety, honesty, and memory wires, while gold layers (22–35) pulse honestly when you ping a live Stage 13 probe.',
      [261, 135],
      [1240, 210],
      'Mechanic X-Ray mode overlaying the 36 neural layers and exact bike kinematics on the sunset stage',
      '36-Layer Mechanic X-Ray & 70,823 Disallow Shield',
      'Live Glass-Box Circuit-Breaker Map',
      'You can look inside an AI brain instead of trusting a sealed black box.',
      'An airliner circuit-breaker wall where safety switches sit behind a steel fence while decision switches are clearly labeled.'
    ],
    [
      'fwsp_lab',
      'Fold data into math and self-heal corruption',
      'Open Organ Workbench (9) -> Tab 1. FWSP Lab and click Pack -> Erase 2 -> Recall. HELM encodes live settings into unreadable neural math, destroys 2 rows on purpose, heals them automatically, and recovers 0-byte diff in under 1 millisecond.',
      [734, 135],
      [1241, 238],
      'Tab 1 FWSP Lab showing live sub-millisecond pack, erase 2 rows, self-heal, and 0-byte diff recall with a clickable neural URI',
      'FWSP v2.1 (gf256_mds) & Neural URI',
      'Self-Healing Neural Math Filing Cabinet',
      'An AI can store files inside pure math and heal missing pieces by itself.',
      'A self-repairing safe that scrambles a blueprint into math puzzle pieces and rebuilds the exact original even if 2 pieces are destroyed.'
    ],
    [
      'fwsp_lifecycle',
      'Pack, unload to zero, and re-open this whole app',
      'Scroll inside Tab 1 and click Run 5-Step Dual-Codec Proof. HELM folds all 3 files of this live showcase into BOTH MDS and O4 neural banks, runs live from storage, clears active memory back to 0.0 residue, and re-opens cold.',
      [983, 325],
      [983, 460],
      'Full-App 5-Step Dual-Codec FWSP Lifecycle showing PASSED (MDS + O4), Collapse Residual 0, and Absent After Rollback true',
      '5-Step Dual-Codec FWSP Lifecycle (MDS + O4)',
      'Store Whole Live App, Collapse to Zero, Re-Open Cold',
      'An entire working live app can live inside neural storage, clear to zero clutter, and return untouched.',
      'A pop-up workshop that unfolds in a blink, works live with all your tools, folds back into a locked box leaving zero dust, and unfolds identically tomorrow.'
    ],
    [
      'unity_eye',
      'Experience all 4 real pixel vision depths',
      'Click Unity Eye v4 in the top bar on /glass-box to inspect all 4 vision families live: D1 Whole Scene, D2 4-Corner Zoom, D3 4-Border Edge Seams, and D4 Live Motion Heatmap — then dive recursively all the way to 1x1 pixels in Step 13.',
      [884, 255],
      [1120, 420],
      'Tab 2 Unity Eye v3 displaying real live canvas inspection metrics across all 4 depths d1 through d4 and PASS_ALIVE_CONCERT',
      'Unity Eye v3 (d1-d4 4-Depth Multi-Scale Vision)',
      '4-Depth Interactive Real Pixel Eyes',
      'An AI can actually inspect its own screen at 4 zoom depths instead of bluffing that its UI worked.',
      'A quality inspector checking a billboard from the street (D1), zooming into all 4 corners (D2), sliding a ruler along all 4 edges (D3), and shining a motion camera (D4).'
    ],
    [
      'drs_airbag',
      'Test the 7-lock self-repair safety airbag',
      'Select DRS Airbag (Tab 3) to test 8 real repair scenarios. Editing the live 24/7 server, low-precision shortcuts, touching any of the 70,823 protected wires, or losing even 1 check trips an instant block. Case #8 stages a spotless fix for human review.',
      [1100, 310],
      [1180, 560],
      'Tab 3 X-Ray & DRS showing layer L32 selected and Case #8 STAGED_PENDING_OWNER_REVIEW with all 7 safety locks passing',
      'DRS (Differential Replication Surgery) 7-Lock Airbag',
      'Fail-Closed Self-Repair Safety System',
      'An AI can fix its own recurring blind spots without ever risking the live system.',
      'A crash-test lab with 7 automatic airbags — any reckless shortcut trips an instant lock so only verified fixes ever reach a human.'
    ],
    [
      'wide_recipe',
      'Compute exact fractions — and refuse to guess',
      'Open Tab 4. WideRecipe, choose Density Refusal (mL+g), and click Run Exact Check. Ordinary AI invents fake numbers when asked to add 250 mL of liquid to 100 g of powder; HELM computes exact fractions when valid and honestly refuses when density is missing.',
      [1116, 222],
      [1207, 294],
      'Tab 4 WideRecipeBook demonstrating live exact-fraction refusal on incompatible volume-to-weight units 250 mL + 100 g',
      'WideRecipeBook Exact-Fraction Co-Processor',
      'Exact Calculator That Refuses to Guess',
      'An AI can admit when a fact is missing instead of inventing a confident lie.',
      'An honest pharmacist who refuses to mix milliliters and grams without knowing the density, rather than guessing a dangerous dose.'
    ],
    [
      'moe_108',
      'Route any task to 1 of 108 on-call specialists',
      'Open Tab 5. 108 MoE, type any request, and click Route k=1. In under 1 millisecond, HELM wakes only the single best specialist out of 108 (like C3 UI/UX) and shows its exact clickable neural:// address.',
      [1204, 238],
      [1140, 440],
      'Tab 5 108 MoE routing a UI design query to specialist C3 UI/UX in 0.650 ms with clickable neural://nested_moe/C3 address',
      '108-Specialist Nested MoE (k=1) & neural://',
      '108 On-Call Experts in One Addressable Bank',
      'One lean AI brain can wield 108 specialized skills without bloating or slowing down.',
      'A hospital switchboard with 108 doctors on call — describe your need and it rings the exact right specialist in under a millisecond.'
    ],
    [
      'fractal_40',
      'Scan 4 worlds to catch hidden blind spots',
      'Open Tab 6. 40-Elem Fractal and click Depth 1-4 World buttons (Physical, Emotional, Mental, Purpose). HELM scores 40 viewpoints across all 4 worlds and reports the exact fraction of missing gaps (Lacunarity) before answering.',
      [1069, 262],
      [1110, 480],
      'Tab 6 40-Element Noetic Fractal radar evaluating 40 viewpoints with Lacunarity 5/7 and Mirror 8:5:2 balance',
      '40-Element Noetic Fractal & Lacunarity',
      '4-World Blind-Spot Radar',
      'An AI can spot what it forgot to think about before speaking.',
      'A pilot four-point preflight checklist (Physical, Human, Logic, Purpose) that counts every unchecked item out loud.'
    ],
    [
      'cube_cjt',
      'Link shared facts and stop AI bluffing',
      'Open Tab 7. CubeOsc and click Find Common Parts (and check Tab 8. CJT & Dial). CubeOsc links shared facts while writing zero clutter on casual small talk, and CJT runs a lie detector before any answer reaches you.',
      [1040, 238],
      [1120, 460],
      'Tab 7 CubeOsc finding shared part drivetrain across two objects in 4.89 ms alongside Tab 8 CJT Honesty Guard',
      'Async CTT CubeOsc & CJT 3-Flag Guard',
      'Fact-Link Memory & Pre-Delivery Lie Detector',
      'Memory stays free of small-talk clutter and every reply passes an honesty check before delivery.',
      'A sharp librarian paired with a strict fact-checking editor who throws away chitchat and catches bluffs before printing.'
    ],
    [
      'receipts_vault',
      'Audit every pass and honest failure in the vault',
      'Open Tab 9. Receipts Vault to inspect exact unrounded AWS test results: Track 3 zero-prompt targeted surgery scored 113/184 vs. 94/184 and 76/184 for heavy prompt walls, Option 1 hit 143/184, 6/6 4B/8B portability, and honest failures remain visible.',
      [1285, 97],
      [1120, 450],
      'Tab 9 Receipts Vault showing exact Track 0 through Track 4 bar charts, Option 2A/2B scores, and Solo HELM provenance badges',
      'Tracks 0-4, Option 2A/2B & Provenance Vault',
      'Open Scientific Lab Notebook (Zero Hidden Failures)',
      'Real science shows every unrounded score — wins and honest failures side by side.',
      'A publicly audited report card where zero-clutter neural upgrades beat bloated prompt rulebooks across 920 blind tests.'
    ],
    [
      'phone_hero',
      'Run the full showcase cleanly on your phone',
      'On a 390px phone screen, the sunset pelican rides unobstructed above a slim 45-pixel telemetry bar with zero side-scrolling. Tap Open Glass-Box to zoom all 4 vision depths, or tap Ask Me About Me on any page to talk directly to HELM.',
      [195, 760],
      [295, 130],
      'Mobile 390x844 view of Glass-Box Pelican with the pelican riding unobstructed above the compact bottom telemetry bar',
      'Responsive 390px Mobile Glass-Box',
      'Zero-Overflow Pocket Walkthrough',
      'Everything works cleanly from boardroom screens down to a smartphone in your pocket.',
      'A cockpit built for both a wall monitor and a pocket phone from day one — zero clipped buttons, zero sideways scrolling.'
    ],
    [
      'unity_eye_v4_1x1',
      'Dive 4->4->4 down to exact 1x1 atomic pixels',
      'Click Unity Eye v4 -> L6 (64x) or L10 (1x1px), or click anywhere on the Pelican. HELM zooms recursively in <=41 sparse tiles (instead of 1,048,576 brute-force squares), switching from wide DINOv2 vision to WCAG contrast physics to glowing 1x1 RGB pixel hex codes — scoring 93.75% vs 75.00% macro-only on AWS GPU.',
      [755, 290],
      [1175, 480],
      'Live Unity Eye v4 recursive 4 to 4 to 4 microscope zoomed 1024x to Level 10 showing Stage 3 Atomic 1x1 RGB pixel grid on the Pelican beak',
      'Unity Eye v4 (L0-L10 3-Stage Auto-Lens)',
      'Camera -> Jeweler Loupe -> 1x1 Pixel Microscope',
      'An AI can pinpoint a visual flaw down to a single colored pixel in ~35 smart glances instead of checking a million tiles.',
      'Switching smoothly from a wide camera (DINOv2) to a jeweler loupe (exact contrast & edge math) to an electron microscope reading individual pixel hex codes.'
    ],
    [
      'defect_moe_4of4',
      'Auto-wake the single right specialist from a pixel flaw',
      'Open Tab 5. 108 MoE and click any of the 4 Stage 14 defect tests (D1 Layout -> C3, D3 Phone Clip -> E068, D4 Freeze -> C4, L5-7 Contrast -> E069). Seeing the pixel floor automatically rings the 1 exact expert out of 108 in <1 ms with 0.0% blending and verifies the healed pixels.',
      [1160, 260],
      [1140, 480],
      'Tab 5 showing Stage 14 Part B defect-driven auto-dispatch waking E068 Motion Graphics and SVG/CSS with neural://nested_moe/E068 and VERIFIED HEALED',
      'Defect-Driven 108-MoE Auto-Dispatch (k=1, 0.0% Blend)',
      'Pixel-to-Surgeon Automatic Specialist Switchboard',
      'Pinpointing a visual bug automatically calls the single exact specialist out of 108 with zero skill muddying and verifies the fix.',
      'A smart ER X-ray that spots the exact broken bone and immediately pages the one right specialist surgeon in under a millisecond — 4 out of 4 exact matches.'
    ],
    [
      'continuum_5band',
      'Climb the 5-Band Ladder and distill skills back offline',
      'Click 5-Band Ladder in the top bar and press Auto-Climb 1->5->Absorb (or drag the Cognitive Pressure slider). Routine tasks stay 100% offline in Bands 1-2; hard disputes climb through Bands 3-5 with 0 prompt bloat and stream verified lessons back down so Bands 1-2 solve them offline next time. Meta-Valve STOP halts at Band 0.',
      [960, 52],
      [700, 480],
      'Live 5-Band Vertical Hierarchy Ladder showing Senior Council seats A, B, C streaming emerald downward absorption pulses back into the local Pelican brain',
      '5-Band Vertical Hierarchy Continuum & Downward Absorption',
      'Smooth Offline-First Intelligence Ladder That Teaches Downward',
      'Simple work stays fast and 100% offline, tough problems climb smoothly under Meta-Valve control, and hard-won Council solutions flow back down to your local brain.',
      'A craftsman shop: the apprentice handles daily work solo (Band 1) or grabs a local specialist manual (Band 2); only rare puzzles climb to master architects (Bands 3-5), who then write the lesson straight back into the apprentice handbook.'
    ],
    [
      'stage13_batch1',
      'Catch loops early, test fairly, and map safe brain states',
      'Open Tab 3. X-Ray & DRS and click Run Stage 13 Batch 1 Live Probe (or ping live from the X-Ray card). Early Loop Detector watches layers 32-35 in 0.2319 ms/word (89.5833% accuracy >=16 words early, 0.0 drift), Operating Atlas cuts layer-transfer error 2.79x, Shadow-Sham blocks unfair claims, and static FWSP memory stays 100% untouched.',
      [1110, 620],
      [1150, 740],
      'Tab 3 displaying live Stage 13 Batch 1 Early Loop Detector, Operating Atlas prospective abort guard, Shadow-Sham Holm p-value, and 100% untouched FWSP recall',
      'Stage 13 Batch 1 (Early Loop + Shadow-Sham + Operating Atlas)',
      'Stall-Warning Sensor, Blind Referee & Safe Flight Envelope',
      'HELM catches runaway repetition 16+ words early, blocks bad surgery before running, proves every claim against a fair control, and leaves lossless FWSP memory untouched.',
      'A pilot stall-warning horn, a blindfolded referee checking every claim, and a safe flight-envelope map — while the black-box flight recorder stays completely sealed.'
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
    if (sp) sp.textContent = voiceOn ? 'Voice: On (Isabella)' : 'Voice: Muted';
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
    if (proveText) proveText.textContent = tour[current][8];
    if (metaphorText) metaphorText.textContent = tour[current][9];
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

  function setVoiceEnabled(enable) {
    voiceOn = Boolean(enable);
    updateVoiceUI();
    if (voiceOn) {
      loadManifest().then(() => {
        if (!voiceOn) return;
        elapsed = 0;
        if (playing) {
          started = performance.now();
          syncAudioToStep(current, true);
        } else {
          startTour(true);
        }
      });
    } else {
      stopNarrationAudio();
      started = performance.now() - Math.min(silentDuration, elapsed);
    }
  }

  if (voiceToggle) {
    voiceToggle.addEventListener('click', () => setVoiceEnabled(!voiceOn));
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
    $('large-caption').textContent = 'Proving: ' + tour[current][8] + ' Think of it like: ' + tour[current][9];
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

  // Verified action API for site-wide "Ask Me About Me" concierge
  window.HELMGuideActions = {
    jumpStep(stepIdx) {
      const idx = Math.max(0, Math.min(tour.length - 1, Number(stepIdx) || 0));
      jump(idx);
      player.scrollIntoView({ block: 'center', behavior: reduced.matches ? 'instant' : 'smooth' });
      return { ok: true, step: idx + 1, headline: tour[idx][1] };
    },
    playTour(withVoice) {
      if (withVoice) setVoiceEnabled(true);
      else if (!playing) startTour(true);
      player.scrollIntoView({ block: 'center', behavior: reduced.matches ? 'instant' : 'smooth' });
      return { ok: true, playing: true, voice: voiceOn };
    },
    toggleVoice(enable) {
      setVoiceEnabled(enable === undefined ? !voiceOn : Boolean(enable));
      return { ok: true, voice: voiceOn };
    },
    scrollSection(id) {
      const el = $(String(id || 'topics'));
      if (!el) return { ok: false, error: 'section_not_found' };
      el.scrollIntoView({ block: 'start', behavior: reduced.matches ? 'instant' : 'smooth' });
      return { ok: true, section: el.id };
    }
  };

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

// Stage 16E: Neural voice narration for the Platonic Concept Mileage Chart walkthrough card (Isabella, zero robot TTS)
(() => {
  const btn = document.getElementById('platonicGuideVoiceBtn');
  if (!btn) return;
  let activeAudio = null;
  let activeUrl = null;
  const scriptText =
    'Imagine five mapmakers from different countries drawing road maps of the same cities. ' +
    'Even if one flips the page upside down, tilts it sideways, or switches miles to kilometers, the mileage chart between every pair of cities stays identical to zero drift. ' +
    'Our full-precision experiments show that completely different AI brains from seven billion up to seventy billion weights organize ideas on that exact same shared mileage chart, ' +
    'so one tiny frozen pocket translator reads all of them cleanly without editing a single brain weight.';

  function setPlayingUI(isPlaying) {
    btn.classList.toggle('active', isPlaying);
    btn.setAttribute('aria-pressed', String(isPlaying));
    const u = btn.querySelector('use');
    if (u) u.setAttribute('href', isPlaying ? '#vol-on' : '#vol-off');
    const sp = btn.querySelector('span');
    if (sp) sp.textContent = isPlaying ? 'Stop walkthrough voice (Isabella)' : 'Listen to plain-English walkthrough (Isabella)';
  }

  function stopAudio() {
    if (activeAudio) {
      try { activeAudio.pause(); } catch (_) {}
      activeAudio = null;
    }
    if (activeUrl) {
      try { URL.revokeObjectURL(activeUrl); } catch (_) {}
      activeUrl = null;
    }
    setPlayingUI(false);
  }

  btn.addEventListener('click', async () => {
    if (activeAudio) {
      stopAudio();
      return;
    }
    const sp = btn.querySelector('span');
    if (sp) sp.textContent = 'Synthesizing Isabella neural voice...';
    try {
      const stRes = await fetch('/api/ask_me_about_me/status', { cache: 'no-store' });
      const stData = stRes.ok ? await stRes.json() : {};
      const tok = stData.visitor_token || '';
      const spRes = await fetch('/api/ask_me_about_me/speak', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-HELM-Visitor-Token': tok },
        body: JSON.stringify({ text: scriptText }),
      });
      if (!spRes.ok) throw new Error('speak failed');
      const spData = await spRes.json();
      const b64 = spData.audio_b64 || (Array.isArray(spData.audio_b64_chunks) ? spData.audio_b64_chunks[0] : '');
      if (!b64) throw new Error('empty audio');
      const bin = atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const blob = new Blob([bytes], { type: 'audio/wav' });
      activeUrl = URL.createObjectURL(blob);
      activeAudio = new Audio(activeUrl);
      activeAudio.addEventListener('ended', stopAudio);
      activeAudio.addEventListener('error', stopAudio);
      setPlayingUI(true);
      await activeAudio.play();
    } catch (_) {
      stopAudio();
    }
  });
})();

;(function(){
  document.addEventListener('click', function(e){
    const btn = e.target && e.target.closest ? e.target.closest('.pill-speak-btn') : null;
    if (!btn) return;
    const txt = btn.getAttribute('data-isabella') || '';
    if (txt && typeof window.HELM_SPEAK_ISABELLA === 'function') {
      window.HELM_SPEAK_ISABELLA(txt, btn);
    }
  });
})();
