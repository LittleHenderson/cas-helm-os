(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const player = document.querySelector('.player');
  const scene = $('scene'), pointer = $('pointer'), run = $('run');
  // Cursor positions use the original screenshot's pixel coordinates.
  const tour = [
    ['home', 'Speak or type', $('caption').textContent, [816,290], [649,601], scene.alt],
    ['chat', 'Use a reply', 'Choose Read aloud to hear the answer. Edit message brings your question back for another try.',
      [522,337], [603,337], 'A short answer with Copy, Read aloud and Edit message underneath'],
    ['voices', 'Pick a voice', 'Open Voice studio. Choose a sample to set your reply voice, then close the panel to return to chat.',
      [432,552], [989,280], 'Voice studio with George selected and the Close button at the top right'],
    ['shelf', 'Find an app', 'Select App shelf. Search for Focus Audio, then choose Open on the music player card.',
      [963,398], [198,755], 'The App shelf filtered to the Focus Audio and Local Music player'],
    ['stage', 'Try the player', 'Select Play Calm Focus Hum to start a tone. Stop it with the same button, then choose Back to chat.',
      [462,158], [1335,28], 'Music player with a focus tone and a local audio file selector'],
    ['vault', 'Explore the Vault', 'Search recent items by name. Select Full vault to browse folders and open apps from the details pane.',
      [370,477], [1026,354], 'Vault search with Focus Audio as the matching item'],
    ['plan', 'Plan a task', 'Describe a goal and a time limit. Choose Create plan to review the suggested steps before you act.',
      [708,463], [472,541], 'Planner with a request for a 20-minute daily piano routine'],
    ['mobile', 'On your phone', 'Tap the split rectangle in the top left. Choose App shelf or another destination from the sidebar.',
      [33,31], [112,233], 'The mobile home screen with the sidebar button in the top left']
  ];
  const duration = 7400;
  let current = 0, elapsed = 0, started = 0, timer = 0, playing = false, finished = false;
  const src = name => '/static/guide/' + name + '.jpg';
  const segments = tour.map((step, i) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.title = (i+1) + '. ' + step[1];
    button.setAttribute('aria-label',button.title);
    button.addEventListener('click', () => jump(i));
    $('timeline').append(button);
    return button;
  });

  function updateRun() {
    run.querySelector('use').setAttribute('href', playing ? '#pause' : '#play');
    run.querySelector('span').textContent = playing ? 'Pause' : finished ? 'Replay tour' : elapsed || current ? 'Resume' : 'Play tour';
    document.querySelector('.copy').setAttribute('aria-live',playing ? 'off' : 'polite');
    player.classList.toggle('playing',playing);
  }
  function updateFrame() {
    const step = tour[current];
    const phone = step[0] === 'mobile';
    const second = elapsed >= duration * .43;
    const name = phone && second ? 'menu' : step[0];
    if (scene.getAttribute('src') !== src(name)) {
      scene.src = src(name);
      scene.alt = name === 'menu' ? 'The open mobile sidebar with App shelf under Chat' : step[5];
      $('zoom').classList.toggle('phone',phone);
      if (!reduced.matches && scene.animate) {
        scene.animate([{opacity:.42,transform:'scale(1.018)'},{opacity:1,transform:'scale(1)'}],
          {duration:520,easing:'ease-out'});
      }
    }
    const [x,y] = step[second ? 4 : 3];
    pointer.style.left = (phone ? 50 + (x-195)/844*880/14 : x/14) + '%';
    pointer.style.top = 100*y/(phone ? 844 : 880) + '%';
    segments[current].style.setProperty('--progress', (elapsed/duration*100) + '%');
  }
  function select(i) {
    current = (i + tour.length) % tour.length;
    elapsed = 0;
    finished = false;
    started = performance.now();
    $('index').textContent = '0' + (current+1) + ' / 08';
    $('headline').textContent = tour[current][1];
    $('caption').textContent = tour[current][2];
    segments.forEach((s,n) => {
      s.setAttribute('aria-current',String(current === n));
      s.classList.toggle('past',n < current);
      s.style.removeProperty('--progress');
    });
    pointer.hidden = !playing;
    updateFrame();
    updateRun();
  }
  function pause() {
    if (playing) elapsed = Math.min(duration,performance.now()-started);
    playing = false;
    clearInterval(timer);
    updateRun();
  }
  function jump(index) {
    pause();
    select(index);
    // A still view of the last step shows the open phone menu.
    if (current === tour.length-1) { elapsed = duration*.45; updateFrame(); }
  }
  function tick() {
    elapsed = Math.min(duration,performance.now()-started);
    updateFrame();
    if (elapsed < duration) return;
    if (current + 1 < tour.length) {
      select(current+1);
    } else {
      finished = true;
      pointer.hidden = true;
      pause();
    }
  }
  run.addEventListener('click', () => {
    if (playing) { pause(); return; }
    if (finished) select(0);
    playing = true;
    pointer.hidden = false;
    started = performance.now()-elapsed;
    updateRun();
    tick();
    timer = setInterval(tick, 60);
    if (player.getBoundingClientRect().bottom > innerHeight) player.scrollIntoView({block:'nearest'});
  });
  $('back').addEventListener('click', () => jump(current-1));
  $('advance').addEventListener('click', () => jump(current+1));
  player.addEventListener('keydown', e => {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    e.preventDefault();
    jump(current + (e.key === 'ArrowRight' ? 1 : -1));
    if (segments.includes(e.target)) segments[current].focus();
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden && playing) pause(); });
  document.querySelectorAll('button[data-go]').forEach(b => b.addEventListener('click', () => {
    jump(Number(b.dataset.go));
    player.focus({preventScroll:true});
    player.scrollIntoView({block:'center',behavior:reduced.matches ? 'instant' : 'smooth'});
  }));
  const viewer = $('enlarged');
  $('zoom').addEventListener('click', () => {
    pause();
    $('large-title').textContent = tour[current][1];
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
    const words = search.value.toLowerCase().trim().split(/\s+/);
    for (const article of topics) {
      const title = article.querySelector('h3').textContent;
      for (const entry of article.querySelectorAll('details')) {
        const text = (title + ' ' + entry.textContent).toLowerCase();
        entry.hidden = !words.every(w => text.includes(w));
      }
      article.hidden = !article.querySelector('details:not([hidden])');
    }
    $('empty').hidden = topics.some(t => !t.hidden);
  }
  function reset() { search.value = ''; filter(); search.focus(); }
  search.addEventListener('input',filter);
  $('reset').addEventListener('click',reset);
  document.addEventListener('keydown', e => {
    if (viewer.open || e.ctrlKey || e.altKey || e.metaKey) return;
    if (e.key === 'Escape' && e.target === search) reset();
    if (e.key === '/' && e.target !== search) { e.preventDefault(); search.focus(); }
  });
  if (location.hash === '#how-tour') $('tour').scrollIntoView();

  // Draw the workspace's orbit motif once per size. No continuous background loop.
  const canvas = $('sky');
  function paint() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const ratio = Math.min(2,devicePixelRatio);
    canvas.width = w*ratio;
    canvas.height = h*ratio;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.scale(ratio,ratio);
    let seed = 314159;
    const random = () => (seed = (seed*16807)%2147483647) / 2147483647;
    for (let i=0; i<w*h/3600; i++) {
      ctx.fillStyle = 'rgba(183,207,255,' + (.09 + random()*.34) + ')';
      ctx.beginPath();
      ctx.arc(w*random(),h*random(),random()*.95+.18,0,Math.PI*2);
      ctx.fill();
    }
    const band = ctx.createLinearGradient(0,0,w,0);
    band.addColorStop(0,'#6ccaff40');
    band.addColorStop(.22,'#6ccaff16');
    band.addColorStop(1,'#ba83ff40');
    ctx.strokeStyle = band;
    ctx.lineWidth = .55;
    for(let n=0; n<20; n++) {
      ctx.beginPath();
      ctx.moveTo(0,h*(.9-n*.006));
      ctx.bezierCurveTo(.41*w,h*(1.07+n*.009),.58*w,h*(.12-n*.012),w,h*(.27+n*.009));
      ctx.stroke();
    }
  }
  if ('ResizeObserver' in window) new ResizeObserver(paint).observe(canvas);
  else paint();
})();
