window.HelmApps.register("explorer", function explorer() {
// This sandbox already owns the folders, search, selection and launcher.
// Style its existing nodes, including the new rows it creates after each filter.
(() => {
  'use strict';
  if (document.documentElement.dataset.helmApp !== 'living_vault_explorer') return;
  const rows = document.getElementById('rows');
  const sidebar = document.getElementById('sidebar');
  const heading = document.getElementById('title');
  const kind = document.getElementById('kind');
  if (!rows || !sidebar || !heading || !kind) return;

  const editions = new Map([
    ['7ee9c773',['Ocean','#70dcff','#3159be']],
    ['ad26aeda',['Saffron','#ffdc92','#bf4351']],
    ['4575e27c',['Aurora','#99f9da','#147785']],
    ['4baece67',['Iris','#f3bcff','#7f4acc']],
    ['febadf6e',['Coral','#ffac95','#bd3668']],
    ['cbc396fc',['Moonlight','#d7e3ff','#6569c9']]
  ]);
  const symbols = {
    library:'M3 8l9-5 9 5-9 5zM3 12l9 5 9-5M3 16l9 5 9-5',
    folder:'M3 7V5h7l2 3h9v11H3zM3 10h18',
    app:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
    game:'M7 6h10q3 0 4 6l1 5q0 4-4 1l-3-3H9l-5 4q-3 1-2-3l1-5q1-5 4-5zM6 11h4M8 9v4M16 12h.2M18 10h.2',
    note:'M9 17V6l11-3v12M9 10l11-3M9 17a3 3 0 1 1-6 0 3 3 0 0 1 6 0M20 15a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
    movie:'M3 5h18v14H3zM10 9l5 3-5 3z',
    photo:'M3 4h18v16H3zM3 17l6-6 5 5 3-3 4 4M17 9a2 2 0 1 0-4 0 2 2 0 0 0 4 0',
    file:'M5 3h9l5 5v13H5zM14 3v5h5M9 12h6M9 16h4',
    code:'M8 8l-5 4 5 4M16 8l5 4-5 4M14 4l-4 16',
    sound:'M3 10v4m4-7v10m5-14v18m5-15v12m4-9v6',
    orbit:'M12 2a10 10 0 1 1 0 20 10 10 0 1 1 0-20M4 14Q0 18 2 19q4 2 14-5t3-8M14 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
    fractal:'M12 2l10 18H2zM7 11h10l-5 9zM12 2v9M7 11l-2 9m12-9 2 9',
    mail:'M3 5h18v14H3zM3 6l9 7 9-7',
    stack:'M3 4h18v4H3zM5 8v12h14V8M10 12h4'
  };
  const categories = [
    [/beatforge|synth|rhythm|aether/i,'sound','#89ebd6'],
    [/particle|nexus|noetic state|resonant/i,'orbit','#93cdfc'],
    [/music|audio|song/i,'note','#f5c381'],
    [/movie|video/i,'movie','#e9aff5'],
    [/picture|photo|image/i,'photo','#9debb1'],
    [/archive|whole file/i,'stack','#f0c685'],
    [/mail|draft/i,'mail','#9fc9ff'],
    [/code|script|lantern/i,'code','#71dec5'],
    [/app.*game/i,'app','#c0afff'],
    [/game/i,'game','#ffabc4'],
    [/app|studio/i,'app','#b8abff'],
    [/document|file|note/i,'file','#90ceff']
  ];
  function identify(node) {
    const key = node.dataset.itemId || '';
    const suffix = key.slice(-8);
    if (key === 'vault_apps_3d_games_fractal_odyssey_studio_' + suffix && editions.has(suffix)) {
      const [name, tone, shade] = editions.get(suffix);
      return {symbol:'fractal', tone, shade, subtitle:name + ' palette · ' + suffix};
    }
    const label = node.querySelector('.ve-name')?.textContent || node.firstChild?.textContent || '';
    if (label === 'All files') return {symbol:'library', tone:'var(--ice)'};
    const match = categories.find(([re]) => re.test(label + ' ' + (node.querySelector('small')?.textContent || '')));
    return {symbol:match?.[1] || (key ? 'file' : 'folder'), tone:match?.[2] || 'var(--muted)'};
  }
  function icon({symbol, tone, shade}) {
    const tile = document.createElement('span');
    tile.className = 've-icon';
    tile.setAttribute('aria-hidden','true');
    tile.style.setProperty('--tint', tone);
    if (shade) tile.style.setProperty('--shade', shade);
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns,'svg');
    svg.setAttribute('viewBox','0 0 24 24');
    svg.setAttribute('focusable','false');
    const path = document.createElementNS(ns,'path');
    path.setAttribute('d',symbols[symbol]);
    svg.append(path);
    tile.append(svg);
    return tile;
  }
  function decorate(node) {
    const label = node.firstChild;
    if (!label || label.nodeType !== Node.TEXT_NODE) return;
    const item = identify(node);
    const copy = document.createElement('span');
    copy.className = 've-copy';
    const name = document.createElement('span');
    name.className = 've-name';
    name.append(label);
    copy.append(name);
    if (item.subtitle) {
      // Keeping the sublabel in the button's accessible name distinguishes
      // all six editions without changing their saved titles or IDs.
      const subtitle = document.createElement('span');
      subtitle.className = 've-sub';
      subtitle.textContent = item.subtitle;
      copy.append(subtitle);
    }
    node.prepend(icon(item), copy);
  }

  const style = document.createElement('style');
  style.textContent = `
    :root {
      --ve-panel:#101626; --ve-base:#0b1020; --ve-active:#1c2d48;
      --ve-hover:#1b2439; --ve-edge:#9cb5fa25; --ve-glow:#8387e717;
    }
    :root[data-skin=terminal-green] {
      --ve-panel:#0c211b; --ve-base:#071812; --ve-active:#143e30;
      --ve-hover:#12372c; --ve-edge:var(--line); --ve-glow:#3cd5a414;
    }
    :root[data-skin=kids-bright] {
      --ve-panel:#281f43; --ve-base:#1c1835; --ve-active:#463366;
      --ve-hover:#392750; --ve-edge:var(--line); --ve-glow:#b389e822;
    }
    :root[data-skin=paper-light] {
      --ve-panel:#f9fbff; --ve-base:#edf1fa; --ve-active:#dfe8ff;
      --ve-hover:#f0f4ff; --ve-edge:#b8c7e0; --ve-glow:#969ff617;
    }
    body {
      background:radial-gradient(ellipse at 12% 0,var(--ve-glow),transparent 65%),var(--ve-base);
      font-size:14px;height:100vh;height:100dvh;overflow:hidden
    }
    body>header { padding:16px clamp(16px,2.4vw,32px);border-color:var(--ve-edge);min-width:0;gap:14px }
    body h1 { font-size:clamp(17px,2.2vw,22px);font-weight:700;display:flex;align-items:center;gap:12px;line-height:1.18 }
    #q { flex:0 1 360px;width:auto;color:var(--ink);background:var(--ve-panel);border:1px solid var(--ve-edge);
      border-radius:13px;padding:11px 15px;min-height:44px }
    #q::placeholder { color:var(--muted);opacity:1 }
    #q:focus { border-color:var(--ice) }
    body>main { min-height:0;min-width:0;grid-template-columns:clamp(200px,21%,270px) minmax(0,1fr) clamp(250px,28%,410px) }
    #sidebar,#center,#inspector { min-width:0;min-height:0;scroll-padding:10px }
    #sidebar,#inspector { background:var(--ve-panel);border-color:var(--ve-edge) }
    #sidebar { padding:16px 11px }
    #center { padding:20px clamp(12px,1.65vw,24px) }
    #folder { font-size:16px;letter-spacing:-.017em;padding:0 4px 14px;color:var(--ink);overflow-wrap:anywhere }
    #scope { padding:0 4px 15px }
    #rows { display:grid;gap:6px;grid-template-columns:minmax(0,1fr);background:none!important }
    #sidebar .fbtn,#rows .listrow {
      display:grid;grid-template-columns:auto minmax(0,1fr) auto;justify-content:stretch;
      gap:10px;align-items:center;min-width:0;min-height:44px;padding:10px;
      background:transparent!important;color:var(--ink)!important;border:1px solid transparent!important;
      border-radius:13px;line-height:1.35;transition:background-color .15s,border-color .15s
    }
    #sidebar .fbtn { font-size:13px;gap:8px;color:var(--muted)!important;padding:9px 8px }
    #rows .listrow { margin:0;gap:13px;padding:12px;min-height:60px;background:var(--ve-panel)!important;border-color:var(--ve-edge)!important }
    :is(#sidebar,#rows) button:is(.listrow,.fbtn):hover { background:var(--ve-hover)!important;border-color:var(--ve-edge)!important }
    :is(#sidebar,#rows) button:is(.listrow,.fbtn)[aria-pressed=true] {
      color:var(--ink)!important;background:var(--ve-active)!important;
      border-color:color-mix(in srgb,var(--ice) 32%,transparent)!important;box-shadow:inset 3px 0 var(--ice)
    }
    .ve-copy,.ve-name,.ve-sub { display:block;min-width:0;overflow-wrap:anywhere }
    .ve-name { font-weight:550 }
    .ve-sub { font-size:12px;color:var(--muted);margin-top:4px;font-variant-numeric:tabular-nums }
    .listrow small,.fbtn small,.meta { color:var(--muted);font-size:12px }
    .listrow small { max-width:90px;overflow-wrap:anywhere;text-align:right }
    .fbtn small { font-variant-numeric:tabular-nums }
    .ve-icon {
      --ve-size:38px;display:inline-grid;place-items:center;flex:none;
      width:var(--ve-size);height:var(--ve-size);color:var(--tint);
      background:linear-gradient(140deg,color-mix(in srgb,var(--tint) 23%,transparent),color-mix(in srgb,var(--shade,var(--tint)) 10%,transparent));
      border:1px solid color-mix(in srgb,var(--tint) 23%,transparent);border-radius:30%
    }
    .ve-icon svg { width:57%;height:57%;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round }
    .fbtn .ve-icon { --ve-size:19px;border:none;background:none }
    .fbtn svg { width:96%;height:96% }
    #inspector { padding:clamp(17px,2vw,28px);display:grid;grid-template-columns:50px minmax(0,1fr);align-content:start;align-items:center;gap:13px }
    #inspector>* { grid-column:1/-1;min-width:0;margin:0;overflow-wrap:anywhere }
    #inspector>.ve-icon { grid-column:1;--ve-size:50px }
    #inspector #kind { grid-column:2;font-size:12px;line-height:1.45 }
    #title { font-size:clamp(20px,2vw,27px);line-height:1.2;letter-spacing:-.035em }
    #inspector #ve-edition { color:var(--ice);font-size:13px;margin-top:-6px }
    #launch { color:#091325!important;background:linear-gradient(112deg,var(--ice),var(--violet))!important;
      text-align:center;border-radius:12px;min-height:46px;padding:12px;font-size:14px;border:none!important }
    :root[data-skin=paper-light] #launch { color:#fff!important }
    #launch:enabled:hover { filter:brightness(1.1) }
    #launch:disabled { opacity:.7 }
    #status:empty,#content:empty,#info:empty,#kind:empty,[hidden] {display:none!important}
    #status { color:#ffd0a8;font-size:13px }
    #preview { max-height:min(34vh,260px);border-radius:13px;background:var(--ve-base) }
    #content { font-size:14px;line-height:1.6;color:var(--ink) }
    #info { font-size:12px;padding-top:14px;border-top:1px solid var(--ve-edge);line-height:1.8 }
    @media(min-width:761px) and (max-width:980px) {
      body>main { grid-template-columns:182px minmax(0,1fr) 236px }
      #sidebar { padding-inline:7px }
      #rows .listrow { grid-template-columns:auto minmax(0,1fr);gap:3px 10px }
      .listrow>.ve-icon { grid-row:span 2 }
      .listrow small { grid-column:2;text-align:left;max-width:none }
    }
    @media(max-width:760px) {
      body>header { display:grid;grid-template-columns:minmax(0,1fr) 51%;padding:10px 12px;gap:10px }
      body h1 { font-size:15px;gap:7px }
      h1 .ve-icon { --ve-size:30px }
      #q { width:100%;padding:9px 10px;font-size:14px }
      body>main { grid-template-columns:minmax(0,1fr);grid-template-rows:64px minmax(0,1fr) minmax(148px,36%) }
      #sidebar { border:0;border-bottom:1px solid var(--ve-edge);padding:8px 10px;gap:6px;align-items:center;overflow-y:hidden }
      #sidebar .fbtn { padding:10px 12px;gap:8px;grid-template-columns:auto auto auto;margin:0;min-width:max-content }
      #center { padding:13px 12px }
      #folder { font-size:14px;padding-bottom:10px }
      #rows .listrow { padding:10px;gap:9px }
      .listrow .ve-icon { --ve-size:34px }
      #inspector { padding:13px 16px;border:0;border-top:1px solid var(--ve-edge);gap:7px 10px;grid-template-columns:37px minmax(0,1fr) }
      #inspector>.ve-icon { --ve-size:37px;grid-row:1/3 }
      #inspector #kind { grid-column:2;align-self:end }
      #inspector #title { font-size:17px;grid-column:2;align-self:start }
      #inspector #title:only-child,#inspector #kind:empty + #title { grid-column:1/-1 }
      #inspector #ve-edition { margin:0;font-size:12px;grid-column:2 }
      #launch { min-height:44px;padding:10px }
      #info { padding-top:9px }
    }
    @media(max-width:470px) {
      #rows .listrow { grid-template-columns:auto minmax(0,1fr);gap:3px 10px }
      .listrow>.ve-icon { grid-row:span 2 }
      .listrow small { grid-column:2;text-align:left;max-width:none }
    }
    @media(max-width:760px) and (max-height:440px) {
      body>header { padding:5px 10px }
      body>main { grid-template-columns:1fr 1fr;grid-template-rows:58px minmax(0,1fr) }
      #sidebar { grid-column:1/-1;padding:5px 9px }
      #inspector { border-top:0;border-left:1px solid var(--ve-edge) }
    }
  `;
  document.head.append(style);
  const logo = document.querySelector('header h1');
  if (logo) logo.prepend(icon({symbol:'library',tone:'var(--violet)'}));
  for (const node of sidebar.querySelectorAll('.fbtn')) decorate(node);

  const edition = document.createElement('p');
  edition.id = 've-edition';
  heading.after(edition);
  let badge;
  function showSelection() {
    const button = rows.querySelector('.listrow[aria-pressed=true]');
    const item = button ? identify(button) : null;
    badge?.remove();
    if (item) {
      badge = icon(item);
      kind.before(badge);
    }
    edition.textContent = item?.subtitle || '';
    edition.hidden = !edition.textContent;
    if (edition.hidden) heading.removeAttribute('aria-describedby');
    else heading.setAttribute('aria-describedby',edition.id);
  }
  function showRows() {
    for (const button of rows.querySelectorAll('.listrow')) decorate(button);
  }
  showRows();
  showSelection();
  // The template replaces the rows and title synchronously. Watch only these
  // two mutations and leave the original button nodes and handlers untouched.
  new MutationObserver(showRows).observe(rows, {childList:true});
  new MutationObserver(showSelection).observe(heading, {childList:true});
})();
});
