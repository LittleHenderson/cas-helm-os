window.HelmApps.register("flagship", function flagship() {
  "use strict";
  const byId = id => document.getElementById(id);
  const style = document.createElement("style");
  document.head.append(style);
  function node(tag, name, text) {
    const el = document.createElement(tag);
    el.className = name;
    if (text) el.textContent = text;
    return el;
  }
  const root = byId("helmFpsRoot");
  if (root) {
    const scene = root.querySelector(":scope > canvas");
    if (!scene) {
      root.append(node("p","notice","The 3D scene needs WebGL. Enable hardware acceleration in your browser and reopen Orbital Noetic."));
      return;
    }
    root.firstElementChild.nextElementSibling.classList.add("flight");
    style.textContent = `
      .flight > div:first-child > div,.flight > div:nth-child(6) > div {
        background:#0b1022dc!important;border:1px solid #c5d7ff3b!important; border-radius:17px!important;
        padding:12px 16px!important; backdrop-filter:blur(15px); font-family:system-ui!important;
      }
      .flight > div:first-child > div:first-child > div:first-child { color:#c6dfff!important; font:750 15px system-ui!important; letter-spacing:.14em }
      .flight > div:first-child > div:first-child > div+div { line-height:1.6; color:#c0c6df!important }
      .flight > canvas { border-color:#b7c2ff99!important; box-shadow:0 0 42px #8ae8ff33 }
      .flight > div:nth-child(6) > div > div { font-family:system-ui!important }
      #helmFpsRoot > canvas { touch-action:none }
      .flight-toggle,.pad,.flight-intro { position:absolute; z-index:30; color:white; font:600 14px system-ui }
      .flight-toggle { top:20px;left:50%; transform:translateX(-50%); background:#121627d9; border:1px solid #b3cbff88; border-radius:22px; padding:10px 20px }
      .flight-intro { inset:0; display:grid; place-items:center; background:linear-gradient(90deg,#070b17ed 0%,#070c19cf 32%,#070c1825 78%),linear-gradient(0deg,#070b1796,transparent 80%); justify-items:start; padding:6vw }
      .flight-panel { display:grid; justify-items:start; gap:18px; max-width:min(500px,88vw) }
      .flight-panel h1 { margin:0; font-size:clamp(46px,7vw,102px); letter-spacing:-.065em; line-height:.95; color:#f8fbff; text-shadow:0 4px 60px #92acff33 }
      .flight-panel h1 span { display:block; color:#aad9ff }
      .flight-panel small { font-size:11px; text-transform:uppercase; letter-spacing:.25em; color:#abfff6 }
      .flight-panel p { font:450 clamp(14px,1.4vw,17px)/1.55 system-ui; color:#d5deee; margin:0; max-width:37ch }
      .flight-panel button { color:#10162c; background:linear-gradient(115deg,#b2ebff,#b5acff); padding:15px 30px; border-radius:15px; font-weight:750; font-size:16px }
      .flight-panel button:hover { box-shadow:0 4px 42px #99cfff55; transform:translateY(-1px) }
      html[data-hold] .flight,html[data-hold] .flight-toggle,html[data-hold] .pad,.flight-intro[hidden] { display:none }
      .pad { display:none; left:10px; bottom:110px; grid-template-columns:repeat(3,44px); gap:5px; touch-action:none }
      .pad button { font-size:17px; background:#141936c9; min-height:44px; padding:0; touch-action:none; border-color:#d1e2ff55 }
      .pad button:active { background:#6398f5 }
      .pad button:first-child { grid-column:2 }
      .pad button:nth-child(2) { grid-column:1 }
      .pad button:last-child { grid-column:3 }
      .pad.right { left:auto; right:10px; width:70px; grid-template-columns:1fr }
      .pad.right button { grid-column:1; font-size:13px }
      @media(pointer:coarse),(max-width:800px){.pad{display:grid}}
      @media(max-width:1100px) { .flight > div:first-child > div:first-child { max-width:32vw } }
      @media(max-width:800px) {
        .flight > div:first-child > div:first-child,.flight > div:nth-child(6) > div:last-child > div:last-child { display:none }
        .flight-toggle { left:12px; transform:none }
        .flight > div:first-child { justify-content:end!important }
        .flight > canvas { width:72px; height:72px }
        .flight > div:nth-child(6) { gap:5px!important; left:6px!important; right:6px!important }
        .flight > div:nth-child(6) > div { min-width:0!important; padding:8px!important; max-width:50% }
        .flight-intro { background:#070b17ae }
      }
      @media(max-height:430px){.flight-panel{gap:9px}.flight-panel p,.flight > canvas{display:none}.flight-panel h1 span{display:inline}.pad{bottom:70px}.flight-intro{padding:4vw}}
    `;
    const intro = node("div","flight-intro");
    const panel = node("div","flight-panel");
    const start = node("button","enter","Enter station  →");
    const pause = node("button","flight-toggle","Ⅱ  Pause");
    const title = node("h1","","Orbital ");
    title.append(node("span","","Noetic"));
    panel.append(node("small","","Station  /  01     ·     Survival"),title,
      node("p","","Keep the station online. Move with WASD or the arrow keys. Drag to look around. Use the on-screen controls on touch devices."), start);
    intro.append(panel); root.append(intro,pause);
    const hold = paused => {
      document.documentElement.toggleAttribute("data-hold",paused);
      intro.hidden = !paused;
      if (paused) start.focus({preventScroll:true});
      else { start.textContent="Resume  →"; scene.tabIndex=0; scene.focus({preventScroll:true}); }
    };
    // Render the original scene once for the title screen.
    requestAnimationFrame(()=>hold(true));
    start.onclick = () => hold(false);
    pause.onclick = () => hold(true);
    window.addEventListener("keydown", e => {
      if (e.code === "KeyP" && !e.repeat) hold(intro.hidden);
      if (!intro.hidden && e.code !== "Tab") e.stopImmediatePropagation();
    },true);
    document.addEventListener("visibilitychange",()=>{if(document.hidden)hold(true)});
    const key = (code,down) => window.dispatchEvent(new KeyboardEvent(down?"keydown":"keyup",{code}));
    const pad = node("div","pad"), right = node("div","pad right");
    for(const [code,label,description] of [
      ["KeyW","↑","Forward"],["KeyA","←","Left"],["KeyS","↓","Back"],["KeyD","→","Right"],
      ["Space","Jump","Jump"],["KeyF","Action","Action"],["KeyR","Reset","Reload"]
    ]) {
      const b = node("button","",code==="KeyR"?"Reload":label);
      b.setAttribute("aria-label",description);
      b.onpointerdown = ev=>{b.setPointerCapture(ev.pointerId);key(code,true)};
      b.onlostpointercapture = ()=>key(code,false);
      (label.length>1?right:pad).append(b);
    }
    root.append(pad,right);
    let touch;
    scene.addEventListener("pointerdown",e=>{
      if (e.pointerType==="touch") {
        e.preventDefault(); scene.setPointerCapture(e.pointerId); touch=e;
      }
    });
    scene.addEventListener("pointermove",e=>{
      if (touch?.pointerId !== e.pointerId) return;
      const dx=e.clientX-touch.clientX,dy=e.clientY-touch.clientY;
      window.dispatchEvent(new CustomEvent("flightPan",{detail:[dx,dy]}));
      touch=e;
    });
    scene.addEventListener("lostpointercapture",()=>{touch=null});
    return;
  }
  if (!byId("paneVault")) return;
  style.textContent = `
    :root { --bg:#080a13; --card:#141829; --txt:#f4f6ff; --muted:#b4bfd8; --cyan:#accfff; --green:#86ebd3; --line:#afbcf02e; --red:#ff9bae }
    html body { font:14px/1.5 system-ui,sans-serif; color:var(--txt) }
    .shell { background:radial-gradient(ellipse 78% 78% at 16% 0%,#191e36,transparent),#090b15 }
    .top,.tabs { background:transparent; padding:16px clamp(16px,3vw,48px) }
    .top { padding-top:24px; border:0 }
    .brand h1 { font-size:24px; letter-spacing:-.04em }
    .sub,.status-line,.fmeta,.tkind { font:400 13px/1.5 system-ui; color:var(--muted) }
    .status-line { flex:1; min-width:190px; text-align:right }
    .pill { color:var(--violet); background:#b297ff12; border-color:var(--line) }
    .tab,.btn,.inp,.ta { padding:10px 14px; border-radius:12px; border:1px solid var(--line); font-size:13px; line-height:1.5 }
    .btn,.tab { background:#22263a }
    .tab.active,.btn.pri { color:#101523; background:linear-gradient(115deg,#ace1ff,#bfb3ff); font-weight:700 }
    .btn.grn { color:#8be5d1; background:#84efc716; border-color:#84efc72e }
    .main { grid-template-columns:minmax(340px,38%) minmax(0,1fr); max-width:1600px; width:100%; margin:auto }
    .left,.right { background:none; padding:20px clamp(14px,2.3vw,36px); min-width:0; gap:16px }
    .left { padding-right:8px; border:0 }
    .panel { padding:clamp(14px,1.6vw,25px); border-radius:20px; background:linear-gradient(140deg,#1a2033,#101321); overflow-wrap:anywhere }
    .lbl { color:var(--ink); letter-spacing:-.015em; text-transform:none; font-size:16px; margin-bottom:14px }
    .ring { width:104px; height:104px; border-color:#ada8ff87; box-shadow:0 0 34px #8976ff30,inset 0 0 32px #8976ff30 }
    .kpi { border-radius:13px; padding:13px; background:#0d1020 }
    .kpi-n { font:700 21px system-ui }
    .kpi-l { font:500 12px system-ui; text-transform:none }
    .titem { padding:12px; border-radius:12px; background:#0d1120; font-size:13px }
    .ta { min-height:220px; line-height:1.6 }
    @media(max-width:880px){
      html,body {height:auto!important; overflow:auto!important}
      .shell,.main,.left,.right { display:block; height:auto; overflow:visible }
      .left,.right { padding:0 12px }
      .panel { margin:14px 0 }
      .status-line { text-align:left; width:100%; flex:auto }
      .tabs { padding:8px 14px 15px; display:grid; grid-template-columns:repeat(3,1fr); gap:6px }
      .tab { padding:9px 4px }
      .tabs span { grid-column:1/-1 }
      .pill { display:none }
      .scorebar { display:block }
      .ring { margin:0 auto 16px }
      .kpi { padding:8px 5px; text-align:center }
      .kpi-l { font-size:11px }
    }
  `;
  document.querySelector(".brand h1").textContent="Lantern Studio";
  document.querySelector(".brand .sub").textContent="Inspect an app, a repository or a snippet of code.";
  byId("engineBadge").textContent="Lantern 0.11.0";
  byId("statusLine").setAttribute("role","status");
  for (const [id,text] of Object.entries({
    tabVaultBtn:"Vault",tabRepoBtn:"Repository",tabCodeBtn:"Code",btnRefreshVault:"Refresh",btnScanSelected:"Scan selection",
    btnLoadRepo:"Load and scan",btnScanHelmSelf:"Check HELM OS",btnScanPasted:"Scan code",btnAutofixPasted:"Repair and recheck",
    btnAutofixActive:"Repair active app",btnOpenActiveApp:"Open repaired app",reportTargetLbl:"No scan yet",scoreGrade:"Ready",
    autofixHelp:"Review the findings first. Repair sends the app and findings to Higher Self for another pass."
  })) if (byId(id)) byId(id).textContent=text;
  for (const id of ["repoInput","codeTitleInput","codePasteArea"]) byId(id).setAttribute("aria-label",byId(id).placeholder);
});
