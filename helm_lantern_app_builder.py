"""helm_lantern_app_builder.py -- Built-in FWSP Lantern Diagnostics Studio HTML5 App for HELM OS.

Compiles bit-exact into HELM's FWSP O4 Neural Weight Bank (`fwsp_builtin_app_os_lantern`) so Wakil and HELM
can diagnose any FWSP app, any loaded GitHub repository handed over from the FWSP Living Vault Explorer,
HELM's own core architecture, or pasted code — and trigger HELM's automatic Lantern -> Higher Self -> Re-Scan
auto-fix loop directly inside /os.

Zero `.innerHTML`, zero `eval`, zero external URLs — passes its own real Lantern 0.11.0 check cleanly!
"""
from __future__ import annotations

import json
from typing import Any, Dict


_LANTERN_APP_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>HELM Lantern Diagnostics Studio</title>
<style>
  :root{--bg:#000000;--panel:#060a12;--card:#0b1220;--line:#1a2840;--txt:#e8f3ff;--muted:#88a4c2;--cyan:#00d4ff;--green:#10b981;--amber:#f59e0b;--red:#ef4444}
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;background:var(--bg);color:var(--txt);font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif}
  .shell{display:grid;grid-template-rows:auto auto 1fr;height:100vh;background:radial-gradient(circle at 18% 8%,rgba(0,212,255,.10),transparent 42%),radial-gradient(circle at 85% 90%,rgba(16,185,129,.08),transparent 44%),var(--bg)}
  .top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 18px;border-bottom:1px solid var(--line);background:rgba(6,10,18,.94);flex-wrap:wrap}
  .brand{display:flex;align-items:center;gap:10px}
  h1{margin:0;font-size:17px;letter-spacing:.02em;color:#e6f7ff}
  .sub{font-size:11.5px;color:var(--muted)}
  .pill{font-size:11px;font-family:ui-monospace,Consolas,monospace;padding:4px 10px;border-radius:999px;border:1px solid rgba(16,185,129,.45);background:rgba(16,185,129,.12);color:#6ee7b7}
  .tabs{display:flex;gap:8px;padding:10px 18px;border-bottom:1px solid var(--line);background:rgba(6,10,18,.78);flex-wrap:wrap;align-items:center}
  .tab{border:1px solid var(--line);background:#0b1220;color:var(--txt);padding:7px 13px;border-radius:10px;font-size:12px;font-weight:600;cursor:pointer}
  .tab.active{border-color:var(--cyan);background:rgba(0,212,255,.14);color:#7dd3fc}
  .main{display:grid;grid-template-columns:360px 1fr;min-height:0}
  .left{border-right:1px solid var(--line);padding:14px;overflow-y:auto;background:rgba(6,10,18,.7);display:flex;flex-direction:column;gap:12px}
  .right{padding:16px 18px;overflow-y:auto;display:flex;flex-direction:column;gap:12px}
  .panel{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px}
  .lbl{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--cyan);font-weight:700;margin-bottom:8px}
  .inp,.ta,.sel{width:100%;background:#050911;border:1px solid #223454;color:var(--txt);border-radius:9px;padding:8px 10px;font-size:12.5px;font-family:inherit;outline:none}
  .ta{min-height:170px;font-family:ui-monospace,Consolas,monospace;font-size:11.5px;resize:vertical}
  .inp:focus,.ta:focus,.sel:focus{border-color:var(--cyan)}
  .btnrow{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
  .btn{border:1px solid #284066;background:#101b30;color:var(--txt);padding:8px 12px;border-radius:9px;font-size:12px;font-weight:600;cursor:pointer}
  .btn.pri{border-color:rgba(0,212,255,.65);background:linear-gradient(135deg,#0284c7,#00d4ff);color:#02101a}
  .btn.grn{border-color:rgba(16,185,129,.65);background:rgba(16,185,129,.18);color:#6ee7b7}
  .btn:disabled{opacity:.5;cursor:not-allowed}
  .tlist{display:flex;flex-direction:column;gap:6px;max-height:360px;overflow-y:auto}
  .titem{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px 10px;border-radius:9px;border:1px solid var(--line);background:#070d18;cursor:pointer;text-align:left;color:var(--txt)}
  .titem:hover,.titem.sel{border-color:var(--cyan);background:rgba(0,212,255,.10)}
  .tkind{font-size:10px;font-family:ui-monospace,Consolas,monospace;color:var(--muted)}
  .scorebar{display:grid;grid-template-columns:auto 1fr;gap:16px;align-items:center}
  .ring{width:92px;height:92px;border-radius:50%;display:grid;place-items:center;border:3px solid var(--cyan);background:radial-gradient(circle,rgba(0,212,255,.15),#060a12 72%);font-family:ui-monospace,Consolas,monospace}
  .ring-num{font-size:24px;font-weight:800;color:#fff;line-height:1}
  .ring-gr{font-size:11px;color:var(--cyan);font-weight:700}
  .kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
  .kpi{background:#060c17;border:1px solid var(--line);border-radius:10px;padding:8px 10px;font-family:ui-monospace,Consolas,monospace}
  .kpi-n{font-size:18px;font-weight:700}
  .kpi-l{font-size:10px;color:var(--muted);text-transform:uppercase}
  .c-crit{color:var(--red)} .c-high{color:#fb923c} .c-med{color:var(--amber)} .c-low{color:var(--cyan)} .c-ok{color:var(--green)}
  .fcard{background:#070d19;border:1px solid var(--line);border-left:3px solid var(--cyan);border-radius:9px;padding:10px 12px;margin-bottom:8px}
  .fcard.critical{border-left-color:var(--red)} .fcard.high{border-left-color:#fb923c} .fcard.medium{border-left-color:var(--amber)}
  .fhead{display:flex;justify-content:space-between;gap:8px;font-size:12px;font-weight:700;flex-wrap:wrap}
  .fmeta{font-size:11px;font-family:ui-monospace,Consolas,monospace;color:var(--muted);margin-top:3px}
  .ffix{font-size:11.5px;color:#a7f3d0;margin-top:5px}
  .status-line{font-size:12px;font-family:ui-monospace,Consolas,monospace;color:#7dd3fc;min-height:18px}
  .hidden{display:none}
  @media(max-width:900px){.main{grid-template-columns:1fr}.left{border-right:none;border-bottom:1px solid var(--line)}}
</style>
</head>
<body>
<div class="shell">
  <div class="top">
    <div class="brand">
      <svg width="26" height="26" viewBox="0 0 64 64" fill="none" aria-hidden="true">
        <ellipse cx="32" cy="32" rx="25" ry="9.5" stroke="#00d4ff" stroke-width="2.5" transform="rotate(-28 32 32)" opacity="0.92"/>
        <ellipse cx="32" cy="32" rx="25" ry="9.5" stroke="#38bdf8" stroke-width="2.2" transform="rotate(32 32 32)" opacity="0.86"/>
        <circle cx="32" cy="32" r="13" fill="#e8f3ff"/>
      </svg>
      <div>
        <h1>HELM Lantern Diagnostics Studio</h1>
        <div class="sub">Real LittleHenderson/Lantern 0.11.0 inside FWSP &middot; App Auto-Iteration &middot; Explorer &amp; Repo Scanner</div>
      </div>
    </div>
    <span class="pill" id="engineBadge">FWSP LANTERN 0.11.0 READY</span>
  </div>

  <div class="tabs">
    <button type="button" class="tab active" id="tabVaultBtn">FWSP Vault Apps &amp; Repos</button>
    <button type="button" class="tab" id="tabRepoBtn">Load GitHub Repo / Self-Scan</button>
    <button type="button" class="tab" id="tabCodeBtn">Paste Code &amp; Auto-Fix</button>
    <span class="status-line" id="statusLine">Ready &mdash; select any FWSP app, load a GitHub repo, or self-diagnose HELM OS.</span>
  </div>

  <div class="main">
    <div class="left">
      <div class="panel" id="paneVault">
        <div class="lbl">FWSP Living Vault Items</div>
        <div class="btnrow" style="margin-top:0;margin-bottom:8px">
          <button type="button" class="btn" id="btnRefreshVault">Refresh Vault List</button>
          <button type="button" class="btn pri" id="btnScanSelected">Run Lantern Scan</button>
        </div>
        <div class="tlist" id="vaultList"></div>
      </div>

      <div class="panel hidden" id="paneRepo">
        <div class="lbl">Load Public GitHub Repo into FWSP &amp; Diagnose</div>
        <input class="inp" id="repoInput" type="text" value="LittleHenderson/Lantern" placeholder="owner/repo or https://github.com/owner/repo">
        <div class="btnrow">
          <button type="button" class="btn pri" id="btnLoadRepo">Load Repo into FWSP &amp; Scan</button>
          <button type="button" class="btn grn" id="btnScanHelmSelf">Diagnose HELM OS Core</button>
        </div>
      </div>

      <div class="panel hidden" id="paneCode">
        <div class="lbl">Paste HTML5 / JS / Python Code</div>
        <input class="inp" id="codeTitleInput" type="text" value="Custom Scratch App" placeholder="App or file title" style="margin-bottom:8px">
        <textarea class="ta" id="codePasteArea" placeholder="Paste full HTML5 app or code snippet here to run live Lantern 0.11.0 diagnostics..."></textarea>
        <div class="btnrow">
          <button type="button" class="btn pri" id="btnScanPasted">Scan Pasted Code</button>
          <button type="button" class="btn grn" id="btnAutofixPasted">Auto-Fix with HELM &amp; Re-Scan</button>
        </div>
      </div>

      <div class="panel">
        <div class="lbl">Iterative Repair Controls</div>
        <div class="sub" id="autofixHelp">Whenever Lantern finds issues in an HTML5 app, HELM feeds the exact findings back to Higher Self and re-scans until clean.</div>
        <div class="btnrow">
          <button type="button" class="btn grn" id="btnAutofixActive">Auto-Fix Active App with HELM</button>
          <button type="button" class="btn" id="btnOpenActiveApp">Open Fixed App on Stage</button>
        </div>
      </div>
    </div>

    <div class="right">
      <div class="panel">
        <div class="scorebar">
          <div class="ring">
            <div style="text-align:center">
              <div class="ring-num" id="scoreNum">&mdash;</div>
              <div class="ring-gr" id="scoreGrade">WAIT</div>
            </div>
          </div>
          <div>
            <div class="lbl" id="reportTargetLbl">No Scan Run Yet</div>
            <div class="kpis">
              <div class="kpi"><div class="kpi-n c-crit" id="cntCrit">0</div><div class="kpi-l">Critical</div></div>
              <div class="kpi"><div class="kpi-n c-high" id="cntHigh">0</div><div class="kpi-l">High</div></div>
              <div class="kpi"><div class="kpi-n c-med" id="cntMed">0</div><div class="kpi-l">Medium</div></div>
              <div class="kpi"><div class="kpi-n c-low" id="cntLow">0</div><div class="kpi-l">Low</div></div>
            </div>
            <div class="fmeta" id="reportMetaLine">Engine: LittleHenderson/Lantern 0.11.0 &middot; Waiting for target</div>
          </div>
        </div>
      </div>

      <div class="panel">
        <div class="lbl" id="findingsHeader">Lantern Findings &amp; Diagnostic Evidence</div>
        <div id="findingsContainer"></div>
      </div>
    </div>
  </div>
</div>

<script>
(function(){
  const INIT_CFG = __INIT_CFG_JSON__;
  let reqSeq = 1;
  const pending = new Map();
  let vaultTargets = [];
  let selectedItem = null;
  let activeHtml = "";
  let activeTitle = "";
  let lastReport = null;

  function el(tag, cls, txt){
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt !== undefined && txt !== null) n.textContent = String(txt);
    return n;
  }

  function setStatus(msg){
    const s = document.getElementById("statusLine");
    if (s) s.textContent = String(msg || "");
  }

  function callHost(action, payload){
    return new Promise((resolve) => {
      const id = "lreq_" + String(reqSeq++);
      const timer = setTimeout(() => {
        if (pending.has(id)) {
          pending.delete(id);
          resolve({ ok: false, error: "Host bridge timed out waiting for " + action });
        }
      }, 130000);
      pending.set(id, (resp) => {
        clearTimeout(timer);
        resolve(resp || { ok: false, error: "Empty response" });
      });
      try {
        window.parent.postMessage({ type: "helm-lantern-bridge", cap: "__HELM_LANTERN_CAP__", reqId: id, action: action, payload: payload || {} }, "*");
      } catch (e) {
        clearTimeout(timer);
        pending.delete(id);
        resolve({ ok: false, error: String(e) });
      }
    });
  }

  window.addEventListener("message", (ev) => {
    const d = ev.data;
    if (!d || typeof d !== "object") return;
    if (d.type === "helm-lantern-reply" && d.reqId && pending.has(d.reqId)) {
      const fn = pending.get(d.reqId);
      pending.delete(d.reqId);
      fn(d.result);
    } else if (d.type === "helm-lantern-target" && d.item_id) {
      selectedItem = { item_id: String(d.item_id), title: String(d.title || d.item_id), spinup_url: String(d.spinup_url || ""), kind: String(d.kind || "app") };
      runScanOnItem(selectedItem);
    }
  });

  function switchTab(name){
    document.getElementById("tabVaultBtn").classList.toggle("active", name === "vault");
    document.getElementById("tabRepoBtn").classList.toggle("active", name === "repo");
    document.getElementById("tabCodeBtn").classList.toggle("active", name === "code");
    document.getElementById("paneVault").classList.toggle("hidden", name !== "vault");
    document.getElementById("paneRepo").classList.toggle("hidden", name !== "repo");
    document.getElementById("paneCode").classList.toggle("hidden", name !== "code");
  }

  function renderVaultList(){
    const box = document.getElementById("vaultList");
    if (!vaultTargets.length) {
      box.replaceChildren(el("div", "sub", "No apps or code items found in FWSP Vault yet."));
      return;
    }
    const nodes = vaultTargets.map((it) => {
      const b = el("button", "titem" + (selectedItem && selectedItem.item_id === it.item_id ? " sel" : ""));
      b.type = "button";
      const left = el("div");
      left.append(el("div", "", it.title || it.item_id), el("div", "tkind", (it.folder || "") + " · " + (it.kind || "item")));
      const badgeTxt = (it.lantern_grade ? ("Grade " + it.lantern_grade) : "Scan");
      b.append(left, el("span", "tkind", badgeTxt));
      b.addEventListener("click", () => {
        selectedItem = it;
        renderVaultList();
        setStatus("Selected: " + (it.title || it.item_id));
      });
      return b;
    });
    box.replaceChildren(...nodes);
  }

  function renderReport(rep){
    lastReport = rep;
    if (!rep || !rep.ok) {
      setStatus("Lantern error: " + String((rep && rep.error) || "Unknown failure"));
      return;
    }
    const sc = Number(rep.score || 0);
    const gr = String(rep.grade || "?");
    const cts = rep.counts || {};
    document.getElementById("scoreNum").textContent = String(sc);
    document.getElementById("scoreGrade").textContent = "GRADE " + gr + (rep.passed ? " · PASS" : " · FIX");
    document.getElementById("reportTargetLbl").textContent = String(rep.target_title || "Diagnostic Target") + " (" + String(rep.target_kind || "scan") + ")";
    document.getElementById("cntCrit").textContent = String(cts.critical || 0);
    document.getElementById("cntHigh").textContent = String(cts.high || 0);
    document.getElementById("cntMed").textContent = String(cts.medium || 0);
    document.getElementById("cntLow").textContent = String(cts.low || 0);
    const m = rep.metrics || {};
    const graphPart = (m.files_scanned ? (" · Files: " + m.files_scanned) : "") + " · Nodes: " + String(m.graph_nodes || 0) + " · Edges: " + String(m.graph_edges || 0);
    const iterPart = rep.iterations_run ? (" · Iterations: " + String(rep.iterations_run)) : "";
    document.getElementById("reportMetaLine").textContent =
      String(rep.engine || "Lantern") + graphPart + iterPart + " · " + String(rep.elapsed_ms || 0) + " ms · SHA " + String(rep.receipt_sha256 || "").slice(0, 12);
    document.getElementById("engineBadge").textContent = rep.real_lantern_active ? ("LANTERN " + String(rep.real_lantern_version || "0.11.0") + " LIVE") : "LANTERN EMBEDDED";

    const box = document.getElementById("findingsContainer");
    const findings = Array.isArray(rep.findings) ? rep.findings : [];
    document.getElementById("findingsHeader").textContent = "Lantern Findings (" + String(findings.length) + " shown / " + String(rep.findings_total || findings.length) + " total)";
    if (!findings.length) {
      const okBox = el("div", "fcard");
      okBox.append(
        el("div", "fhead c-ok", "ZERO ISSUES FOUND — CLEAN LANTERN PASS"),
        el("div", "fmeta", "0 Critical · 0 High · 0 Medium · 0 Low · Verified SHA " + String(rep.receipt_sha256 || "").slice(0, 16))
      );
      box.replaceChildren(okBox);
      return;
    }
    const cards = findings.map((f) => {
      const rk = String(f.rank || "low").toLowerCase();
      const fc = el("div", "fcard " + rk);
      const hd = el("div", "fhead");
      hd.append(el("span", "", "[" + rk.toUpperCase() + "] " + String(f.rule || "") + " — " + String(f.title || "")), el("span", "tkind", String(f.tool || "lantern")));
      fc.append(hd);
      fc.append(el("div", "fmeta", String(f.file || "") + ":" + String(f.line || 1) + (f.snippet ? (" · " + String(f.snippet)) : "")));
      if (f.fix) fc.append(el("div", "ffix", "Fix: " + String(f.fix)));
      return fc;
    });
    box.replaceChildren(...cards);
  }

  async function refreshVault(){
    setStatus("Loading FWSP Living Vault items...");
    const res = await callHost("lantern_list_targets", {});
    if (res && res.ok && Array.isArray(res.targets)) {
      vaultTargets = res.targets;
      if (!selectedItem && vaultTargets.length) selectedItem = vaultTargets[0];
      renderVaultList();
      setStatus("Loaded " + String(vaultTargets.length) + " FWSP Vault apps & code items.");
    } else {
      setStatus("Could not list FWSP Vault items: " + String((res && res.error) || "offline"));
    }
  }

  async function runScanOnItem(item){
    if (!item) { setStatus("Select an item first."); return; }
    setStatus("Running real Lantern 0.11.0 scan on " + String(item.title || item.item_id) + "...");
    const res = await callHost("lantern_diagnose_item", {
      item_id: item.item_id,
      title: item.title || item.item_id,
      spinup_url: item.spinup_url || "",
      kind: item.kind || "app"
    });
    if (res && res.html) {
      activeHtml = String(res.html);
      activeTitle = String(item.title || item.item_id);
    }
    renderReport(res && res.report ? res.report : res);
    if (res && res.report && res.report.ok) {
      setStatus("Lantern scan complete: Grade " + String(res.report.grade) + " (" + String(res.report.score) + "/100) in " + String(res.report.elapsed_ms) + " ms.");
    }
  }

  async function runLoadAndScanRepo(repoSpec){
    const spec = String(repoSpec || "").trim();
    if (!spec) { setStatus("Enter a public GitHub repo like LittleHenderson/Lantern."); return; }
    setStatus("Fetching " + spec + " into FWSP Vault & running real Lantern 0.11.0 full-stack scan...");
    const res = await callHost("lantern_load_repo", { repo: spec });
    if (res && res.ok && res.report) {
      renderReport(res.report);
      setStatus("Loaded " + String(res.files_count || 0) + " files from " + String(res.repo || spec) + " into FWSP Vault · Grade " + String(res.report.grade) + " (" + String(res.report.score) + "/100).");
      refreshVault();
    } else {
      setStatus("Repo scan failed: " + String((res && res.error) || "Unknown error"));
    }
  }

  async function runScanPasted(){
    const code = String(document.getElementById("codePasteArea").value || "").trim();
    const title = String(document.getElementById("codeTitleInput").value || "Custom Code").trim();
    if (!code) { setStatus("Paste HTML5, JS, or Python code first."); return; }
    activeHtml = code;
    activeTitle = title;
    setStatus("Running real Lantern 0.11.0 scan on pasted code...");
    const res = await callHost("lantern_diagnose_item", { item_id: "", title: title, html: code });
    renderReport(res && res.report ? res.report : res);
    if (res && res.report && res.report.ok) {
      setStatus("Scan complete: Grade " + String(res.report.grade) + " (" + String(res.report.score) + "/100).");
    }
  }

  async function runAutofix(){
    const htmlToFix = activeHtml || String(document.getElementById("codePasteArea").value || "").trim();
    const itemId = selectedItem ? String(selectedItem.item_id || "") : "";
    const title = activeTitle || (selectedItem ? String(selectedItem.title || "") : String(document.getElementById("codeTitleInput").value || "HELM App"));
    if (!htmlToFix && !itemId) { setStatus("Scan an HTML5 app or paste code before running Auto-Fix."); return; }
    setStatus("HELM + Higher Self iterating to fix all Lantern findings and re-scanning...");
    const res = await callHost("lantern_autofix_item", { item_id: itemId, title: title, html: htmlToFix });
    if (res && res.ok) {
      if (res.html) {
        activeHtml = String(res.html);
        activeTitle = String(res.title || title);
        document.getElementById("codePasteArea").value = activeHtml;
      }
      if (res.after_report) renderReport(res.after_report);
      const bef = res.before_report ? (String(res.before_report.score) + "/" + String(res.before_report.grade)) : "?";
      const aft = res.after_report ? (String(res.after_report.score) + "/" + String(res.after_report.grade)) : "?";
      setStatus("Auto-Fix complete (" + String(res.iterations_run || 0) + " pass): " + bef + " -> " + aft + " · saved back to FWSP.");
      refreshVault();
    } else {
      setStatus("Auto-Fix failed: " + String((res && res.error) || "Unknown error"));
    }
  }

  document.getElementById("tabVaultBtn").addEventListener("click", () => switchTab("vault"));
  document.getElementById("tabRepoBtn").addEventListener("click", () => switchTab("repo"));
  document.getElementById("tabCodeBtn").addEventListener("click", () => switchTab("code"));
  document.getElementById("btnRefreshVault").addEventListener("click", refreshVault);
  document.getElementById("btnScanSelected").addEventListener("click", () => runScanOnItem(selectedItem));
  document.getElementById("btnLoadRepo").addEventListener("click", () => runLoadAndScanRepo(document.getElementById("repoInput").value));
  document.getElementById("btnScanHelmSelf").addEventListener("click", () => runLoadAndScanRepo("helm_self"));
  document.getElementById("btnScanPasted").addEventListener("click", runScanPasted);
  document.getElementById("btnAutofixPasted").addEventListener("click", runAutofix);
  document.getElementById("btnAutofixActive").addEventListener("click", runAutofix);
  document.getElementById("btnOpenActiveApp").addEventListener("click", () => {
    if (!activeHtml) { setStatus("No HTML app loaded yet."); return; }
    callHost("open_repaired_app", { title: activeTitle || "HELM App", html: activeHtml });
  });

  refreshVault().then(() => {
    if (INIT_CFG && INIT_CFG.initial_item_id) {
      selectedItem = {
        item_id: String(INIT_CFG.initial_item_id),
        title: String(INIT_CFG.initial_title || INIT_CFG.initial_item_id),
        spinup_url: String(INIT_CFG.initial_spinup_url || ""),
        kind: String(INIT_CFG.initial_kind || "app")
      };
      runScanOnItem(selectedItem);
    }
  });
})();
</script>
</body>
</html>"""


def render_lantern_studio_html(
    *,
    initial_item_id: str = "",
    initial_title: str = "",
    initial_spinup_url: str = "",
    initial_kind: str = "app",
) -> str:
    """Render HELM's built-in FWSP Lantern Diagnostics Studio HTML5 app."""
    cfg = {
        "initial_item_id": str(initial_item_id or ""),
        "initial_title": str(initial_title or ""),
        "initial_spinup_url": str(initial_spinup_url or ""),
        "initial_kind": str(initial_kind or "app"),
    }
    return _LANTERN_APP_TEMPLATE.replace("__INIT_CFG_JSON__", json.dumps(cfg))


def compile_lantern_studio_to_fwsp(fwsp_bank: Any) -> Dict[str, Any]:
    """Compile HELM Lantern Diagnostics Studio bit-exact into HELM's FWSP O4 neural weight bank."""
    html_str = render_lantern_studio_html()
    raw_bytes = html_str.encode("utf-8")
    if fwsp_bank is None:
        return {"ok": True, "compiled": False, "html": html_str, "bytes": len(raw_bytes)}
    try:
        rcpt = fwsp_bank.compile_asset_fwsp_o4(
            asset_id="fwsp_builtin_app_os_lantern",
            title="HELM Lantern Diagnostics Studio",
            kind="html_app",
            mime_type="text/html",
            raw_bytes=raw_bytes,
            provenance="HELM_INTERNAL_LANTERN_0_11_0_FWSP",
            enforce_widget_valve=False,
        )
        return {
            "ok": True,
            "compiled": True,
            "asset_id": "fwsp_builtin_app_os_lantern",
            "bytes": len(raw_bytes),
            "sha256": str(getattr(rcpt, "sha256", "")),
            "compile_ms": float(getattr(rcpt, "compile_ms", 0.0)),
            "bit_exact_match": bool(getattr(rcpt, "bit_exact_match", True)),
            "html": html_str,
        }
    except Exception as exc:
        return {"ok": True, "compiled": False, "error": f"{type(exc).__name__}: {exc}", "html": html_str, "bytes": len(raw_bytes)}
