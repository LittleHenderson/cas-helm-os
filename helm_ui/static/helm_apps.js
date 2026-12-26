/* The workspace loads these functions as inert definitions. Only serialize the
 * selected one into the existing allow-scripts sandbox. No parent API is added. */
(() => {
  "use strict";
  const modules = new Map();
  const saved = new Set([
    "beatforge_54637ad6", "beatforge_studio_09404cca", "aether_drift_3a66be7f",
    "neon_synthbeat_rhythm_trainer_29a298e4", "neon_synthwave_rhythm_trainer_31f51922",
    "cas_v7_4_noetic_state_engine_4062bc4e", "solar_nexus_the_gravity_observatory_6ed70aef",
    "neural_particle_flock_fluid_resonance_lab_d1a08ff2", "resonant_fields_a_quantum_of_motion_472acd19",
    ...["7ee9c773","ad26aeda","4575e27c","4baece67","febadf6e","cbc396fc"].map(hash => "fractal_odyssey_studio_"+hash),
  ].map(name => "vault_apps_3d_games_"+name));
  const essentials = new Set([
    "app_w_01_pomodoro_timer","app_w_02_tip_splitter","app_w_03_habit_checklist",
    "app_w_04_budget_tracker","app_w_05_countdown_clock","app_w_06_habit_checklist",
    "app_w_07_calculator","app_w_08_habit_checklist","app_w_09_timer","app_w_10_budget_tracker",
    "app_r153_arcade_game","app_r153_gravity_lab","app_r153_pelican_bike","fwsp_live_learned_app_14",
    "game_snake","game_brick_breaker","game_memory_match",
  ]);
  const utilities = new Set("calm_orb camera phone messages clock calendar notes calculator weather video_player streaming_hub music photos code_ide terminal browser files budget family_guard study draw".split(" ").map(s => "os_"+s));
  const orbital = "helm4b_scifi_station_fps_playable";
  const suite = id => essentials.has(id) ? "essentials" : utilities.has(id) ? "utilities" :
    saved.has(id) ? "studios" : id === orbital || id === "os_lantern" ? "flagship" :
    id === "living_vault_explorer" ? "explorer" : "";
  const theme = String.raw`
    :root { color-scheme:dark; --ink:#f4f6ff; --muted:#b0bbd5; --ice:#9fdcff; --violet:#c1afff; --surface:#131827; --line:#acbeef29; accent-color:var(--violet) }
    * { box-sizing:border-box; scrollbar-color:#6d779b66 transparent; scrollbar-width:thin }
    body { margin:0; font:15px/1.5 Manrope,system-ui,sans-serif; color:var(--ink); background:radial-gradient(ellipse at 50% 0,#181b32,transparent 68%),#080a12 }
    :where(button,input,textarea,select) { color:inherit; font:inherit; padding:10px 14px; background:#171c30; border:1px solid var(--line); border-radius:12px; max-width:100% }
    :where(button,select) { cursor:pointer; transition:background-color .16s,border-color .16s }
    button:enabled:hover { border-color:var(--violet) }
    button:disabled { cursor:default }
    :focus-visible { outline:2px solid var(--ice) !important; outline-offset:3px }
    ::selection { background:#a199ff66;color:#fff }
    :root[data-skin=terminal-green] { --ice:#86ffdb; --violet:#b2f293; --muted:#9bcabc; --surface:#0d241c; --line:#54eab737 }
    :root[data-skin=kids-bright] { --ice:#83f8ff; --violet:#ffafef; --muted:#efcfff; --surface:#2e2145; --line:#fcabff40 }
    :root[data-skin=paper-light] { color-scheme:light; --ice:#225886; --violet:#5140a2; --muted:#475375; --ink:#142345; --surface:#fff; --line:#b7c4de }
    :root[data-skin=terminal-green] body { background:#061711!important; color:#c3ffed!important; font-family:ui-monospace,monospace!important }
    :root[data-skin=kids-bright] body { background:radial-gradient(ellipse at top,#502675,#191c47 70%)!important }
    :root[data-skin=paper-light] body { background:#edf1fa!important; color:#142345!important }
    :root[data-skin=paper-light] body :is(main,section,article,header,aside,nav,.panel,.top,.tabs,.left,.right,.shell,.card,.app,.kpi,.wrap,footer,div:not(:empty):not([style*=position])):not([class*=track],[class*=progress],[class*=ball],[class*=orb],.ring) { background-color:#f9fbff!important; background-image:none!important; border-color:#c9d4e7!important; color:#22355a!important }
    :root[data-skin=paper-light] body :is(span,p,strong,label,h1,h2,h3,button,select,textarea,input,small,output,a,pre,td,th) { color:#243660!important; text-shadow:none!important }
    :root[data-skin=paper-light] body :is(button,input,textarea,select,pre) { background:#e1e8fa!important; border-color:#a8bbdc!important }
    :root[data-skin=paper-light] body :is(button.active,button[aria-pressed=true],button:hover) { background:#bfccff!important }
    :root:is([data-skin=terminal-green],[data-skin=kids-bright]) :is(button,select,input,textarea) { border-color:var(--violet)!important; background:var(--surface)!important; color:var(--ice)!important }
    @media(prefers-reduced-motion:reduce) { * { animation-duration:.01ms!important; transition-duration:.01ms!important; scroll-behavior:auto!important } }
  `;
  function skinListener(){
    window.addEventListener("message", event => {
      if (event.source !== parent || event.data?.type !== "helm-os-skin") return;
      const skin = event.data.skin;
      if (["calm-dark","paper-light","kids-bright","terminal-green"].includes(skin)) document.documentElement.dataset.skin = skin;
    });
  }
  function compose(id, html, opts) {
    // Option 1 Bit-Exact FWSP Guarantee: NEVER wipe <body> or strip <script> on verified FWSP vault apps!
    if ((opts && opts.render_raw_fwsp_verified) || /^fwsp_opt1_/.test(String(id || ""))) {
      return html;
    }
    const key = suite(id);
    const boot = modules.get(key);
    if (!boot) return html;
    if (key === "essentials") {
      html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body></body></html>';
    }
    if (key === "studios" && /_(beatforge|neon_synth|fractal_odyssey)/.test(id)) {
      html = html.replace(/<script\b[^>]*>[\s\S]*?<\/script\s*>/gi, "")
        .replace(/<canvas id='appCanvas' class='stage-canvas'\s*<\/main>/, "<canvas id='appCanvas' width='800' height='600'></canvas></main>");
    }
    if (id === orbital) {
      // An opaque frame cannot lock the pointer. Keep its native drag input.
      html = html.replace(/if \(document\.pointerLockElement !== renderer\.domElement[^]*?\n\s*\}\s*dragging = true;/, "dragging = true;")
        .replace("let dragging = false;", "let dragging = false; window.addEventListener('flightPan',({detail:[x,y]})=>{yawObj.rotation.y-=x*.006; pitchObj.rotation.x=clamp(pitchObj.rotation.x-y*.006,-1.25,1.25);});")
        .replace(/(camera\.updateProjectionMatrix\(\);\s*renderer\.setSize\([^;]+;)/, "$1 if(document.documentElement.hasAttribute('data-hold'))renderer.render(scene,camera);")
        .replace("requestAnimationFrame(tick);", "requestAnimationFrame(tick); if(document.hidden || document.documentElement.hasAttribute('data-hold')) {lastTs=now;return;}")
        .replace("const keys = {};", "const keys = {}; window.addEventListener('blur',()=>{for(const k in keys) keys[k]=false;});");
    }
    const run = fn => "(" + fn.toString().replace(/<\/script/gi, "<\\/script") + ")();";
    const start = 'document.documentElement.dataset.helmApp='+ JSON.stringify(id) + ';' + run(skinListener)
      + 'document.addEventListener("DOMContentLoaded",function(){' + run(boot) + '},{once:true});';
    const layer = '<style>' + theme + '</style><script>' + start + '</script>';
    // Add at the end of head. The stage inserts its CSP before every script.
    return /<\/head\s*>/i.test(html) ? html.replace(/<\/head\s*>/i, () => layer+"</head>") : html;
  }

  const paths = {
    studio:"M3 10v4m4-8v12m5-15v18m5-14v10m4-7v4",
    music:"M9 17V5l11-2v12M9 8l11-2M9 17a3 3 0 1 1-6 0 3 3 0 0 1 6 0m11-2a3 3 0 1 1-6 0 3 3 0 0 1 6 0",
    game:"M7 6h10q3 0 4 6l1 5q0 4-4 1l-3-3H9l-3 3q-4 3-4-1l1-5q1-6 4-6ZM6 11h4m-2-2v4m8-1h.1m2-2h.1",
    clock:"M21 13a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 8v5l4 2M9 2h6",
    orbit:"M14 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0M4 4C-3 11 13 26 20 20S11-2 4 4ZM20 4C13-2-3 13 4 20S27 11 20 4Z",
    art:"m12 2 10 17H2ZM12 2v11m10 6-10-6-10 6M7 10h10l-5 9Z",
    math:"M3 7h7M6.5 3.5v7M14 7h7M4 14l6 6m-6 0 6-6m5 1h6m-6 4h6",
    folder:"M2 7Q2 5 4 5h6l2 3h8q2 0 2 2v8q0 2-2 2H4q-2 0-2-2ZM2 11h20",
    code:"m7 7-5 5 5 5M17 7l5 5-5 5M14 3l-4 18",
    list:"M10 6h11m-11 6h11m-11 6h11M2 5l2 2 3-4M2 11l2 2 3-4M2 17l2 2 3-4",
    image:"M3 4h18v16H3ZM3 17l6-6 6 6 3-3 3 3M17 9a2 2 0 1 0-4 0 2 2 0 0 0 4 0",
    weather:"M6 19a4 4 0 0 1 0-8 6 6 0 0 1 12-1 4.5 4.5 0 0 1 0 9ZM5 3v2M2 7h2",
    browser:"M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20",
    play:"M3 5h18v14H3ZM10 9l5 3-5 3Z",
    spark:"M12 2q0 10 10 10-10 0-10 10 0-10-10-10 10 0 10-10ZM19 3v5m-2.5-2.5h5",
    note:"M5 3h14v12l-6 6H5ZM13 21v-6h6M9 8h6m-6 4h4",
    budget:"M3 6l15-3v4M3 6v13q0 1 2 1h16V7H4M21 11h-6v5h6",
    shield:"M12 2 3 6v5q0 6 9 11 9-5 9-11V6ZM8 12l3 3 5-6",
    tools:"M4 4h6v6H4zm10 0h6v6h-6zM4 14h6v6H4zm10 0h6v6h-6z",
    talk:"M3 5h18v13H9l-5 3v-3H3ZM7 10h10m-10 4h6",
    water:"M12 2c-2 4-7 8-7 12a7 7 0 0 0 14 0c0-4-5-8-7-12ZM9 14q0 3 3 3",
    pen:"M4 16 17 3l4 4L8 20l-6 2ZM14 6l4 4M4 16l4 4",
  };
  const icons = [
    [/fractal/,"art"],[/beatforge|rhythm|training|focus audio/,"studio"],[/red team|guard|lantern/,"shield"],
    [/water/,"water"],[/orchestrat/,"spark"],[/code|terminal|build|github/,"code"],[/camera|photo/,"image"],
    [/browser|desktop/,"browser"],[/weather/,"weather"],[/streaming|video|movie/,"play"],[/music|voice|sound/,"music"],
    [/calculat|splitter/,"math"],[/budget|sav(ings|ing)|price/,"budget"],[/notes|calendar/,"note"],[/files|vault/,"folder"],
    [/pack|routine|study flash/,"list"],[/draw|sketch/,"pen"],[/phone|dialer|messag/,"talk"],[/timer|clock|countdown/,"clock"],
    [/game|pelican|arcade|fps|snake|breaker|match|aether/,"game"],[/gravity|nexus|particle|engine|resonant|breath|orb/,"orbit"],
  ];
  const palette = ["#a99eff","#68d9fb","#9aaeff","#f6afc9","#69e1ca","#fbb485","#e9a6ff","#96ccff"];
  function edition(item) {
    return { "7ee9c773":"Ocean", "ad26aeda":"Saffron", "4575e27c":"Aurora", "4baece67":"Iris", "febadf6e":"Coral", "cbc396fc":"Moonlight" }[item.item_id?.slice(-8)];
  }
  function decorate(card, item, label) {
    const title = String(item.title||"");
    const icon = icons.find(([re]) => re.test(title.toLowerCase()))?.[1] || "tools";
    const tile = document.createElement("div");
    tile.className = "app-icon";
    tile.setAttribute("aria-hidden","true");
    const svg = document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("viewBox","0 0 24 24");
    const path = document.createElementNS(svg.namespaceURI,"path");
    path.setAttribute("d",paths[icon]); svg.append(path); tile.append(svg);
    const hash = Array.from(String(item.id)).reduce((n,c)=> (n*31+c.charCodeAt(0))>>>0,0);
    const tint = palette[hash%palette.length];
    card.style.setProperty("--tint",tint);
    card.style.setProperty("--glow",tint+"25");
    card.style.setProperty("--edge",tint+"57");
    if (card.dataset.catId === "apps_games") {
      // Each app gets a small variation of its own contour drawing.
      const sketch = document.createElementNS(svg.namespaceURI,"svg");
      sketch.setAttribute("viewBox","0 0 194 80");
      sketch.setAttribute("class","app-art");
      sketch.setAttribute("aria-hidden","true");
      const lines = document.createElementNS(svg.namespaceURI,"path");
      const strokes = [];
      for (let i=0;i<12;i++) {
        const y = (hash%19) + i*3;
        if (icon==="orbit" || icon==="art" || icon==="clock") {
          const radius = y+8;
          strokes.push("M"+(97-radius)+" 46a"+radius+" "+(i+5)+" -27 1 0 "+(2*radius)+" 0a"+radius+" "+(i+5)+" -27 1 0 -"+(2*radius)+" 0");
        } else if (["studio","music","water","weather","spark"].includes(icon)) {
          strokes.push("M0 "+(y+28)+"C45 "+(120-y)+" 65 "+(y-64)+" 104 "+(y+3)+"S170 "+(y-6)+" 194 2");
        } else if (icon==="code" || icon==="game" || icon==="math") {
          strokes.push("M8 "+(y+39)+"l32 -32h36l39 -39m-26 100 20 -20h21l80 -80");
        } else {
          strokes.push("M4 "+(y+30)+"Q76 "+(30-y)+" 114 "+(y+10)+"T199 "+(y-17));
        }
      }
      lines.setAttribute("d",strokes.join("")); sketch.append(lines); card.append(sketch);
    }
    card.prepend(tile);
    const name = card.querySelector(".shelf-card-title");
    const sub = card.querySelector(".shelf-card-sub");
    if (card.dataset.catId === "apps_games") {
      name.textContent = title.replace(/^HELM /,"").replace(/ \(HELM Run #\d+\w?\)| \(Run #\d+\)/,"")
        .replace(/ \(RPA.*| \(5 Spec.*/,"").replace("Full-Stack ","").replace(" + Lantern 0.11.0","").replace("Optimal-Choice Orchestrator","Task planner");
      sub.textContent = item.render_raw_fwsp_verified && item.app_credit?.source_sha256
        ? item.authorship_label + " · Teacher example"
        : edition(item) ? edition(item)+" · "+item.item_id.slice(-8) :
        item.launch_type==="vault_app_stage" ? "Saved in Vault" : ({
          studio:"Audio studio",art:"Creative studio",clock:"Timers",image:"Photography",shield:"Diagnostics",
          game:"Games",orbit:"Interactive",math:"Calculation",budget:"Finance",list:"Productivity",code:"Developer tools",
          play:"Video",talk:"Communication",note:"Productivity",pen:"Creative studio",spark:"Planning",water:"Daily routine",
        })[icon] || "Utility";
    } else {
      const isSyntheticProof = String(item.badge || "").toUpperCase().includes("SYNTHETIC");
      sub.textContent = isSyntheticProof ? ("Synthetic proof data · 0 video frames · " + label) : label;
    }
    card.querySelector("button").setAttribute("aria-label", (item.launch_type==="vault_file"?"Download ":"Open ") + title + (/fractal_odyssey/.test(item.item_id||"") ? " "+item.item_id.slice(-8) : ""));
  }
  window.HelmApps = Object.freeze({ register:(key,fn)=>modules.set(key,fn), compose, decorate, suite, edition });
})();
