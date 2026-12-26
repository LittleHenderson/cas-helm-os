"""Read-only, host-owned presentation for Living Vault snapshots.

The worker supplies records only. Launch targets come from the built-in catalog,
and every request is resolved again by the host using the selected item ID.
"""
from helm_fwsp_vault_explorer import DEFAULT_FOLDERS, _BUILTIN_FWSP_CATALOG

# The recent inventory can roll older built-ins off its last page. Keep the
# official launchers visible without treating a catalog entry as a successful load.
BUILTINS = [
    {key: item[key] for key in ("item_id", "folder", "title", "kind", "mime_type")}
    for item in _BUILTIN_FWSP_CATALOG if item.get("spinup_url") or item.get("stream_url")
]
APP_IDS = {
    item["item_id"]: item["fwsp_catalog_asset_id"]
    for item in _BUILTIN_FWSP_CATALOG if item.get("spinup_url")
}
MEDIA_IDS = {
    item["item_id"]: item["fwsp_catalog_asset_id"]
    for item in _BUILTIN_FWSP_CATALOG if item.get("stream_url")
}

# Classify the served workspace separately from an unverified stored byline.
# This module owns the public Vault aliases. Never trust record-supplied launch targets.
def app_credit(release_id, author, assisted_ids):
    claimed = str(author or "").strip().casefold().partition(":")[0]
    original = {
        "lower_self": "HELM (unverified)",
        "helm_4b": "HELM (unverified)",
        "higher_self": "Higher Self (unverified)",
        "senior_council": "Senior Council (unverified)",
    }.get(claimed, "Unverified")
    return {
        "original_author_claim": original,
        "served_version_author": "Astra / OS Engineering" if release_id in assisted_ids else "Unverified",
        "runtime_intelligence": "Unknown",
        "execution_receipt": None,
    }


def vault_credit(row, assisted_ids):
    item_id = str(row.get("item_id") or "")
    if item_id in APP_IDS:
        asset = APP_IDS[item_id]
        release_id = {
            "os_lantern": "app:lantern_studio",
            "helm4b_scifi_station_fps_playable": "game:orbital_noetic_fps",
        }.get(asset, "fwsp:" + asset)
        return app_credit(release_id, None, assisted_ids)
    if not item_id.startswith("fwsp_builtin_") and row.get("kind") in ("html_app", "studio_app"):
        return app_credit("vault_app:" + item_id, row.get("author"), assisted_ids)
    return None


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>HELM FWSP Living Vault Explorer</title>
<style>
* { box-sizing:border-box }
body {
  margin:0; background:#090d17; color:#f1f5ff; font:14px/1.5 system-ui,sans-serif; color-scheme:dark;
  height:100vh; display:grid; grid-template-rows:auto minmax(0,1fr);
}
header { display:flex; align-items:center; padding:16px 24px; gap:14px; border-bottom:1px solid #252f42 }
h1,h2,p { margin:0 }
h1 { font-size:18px; font-weight:600; letter-spacing:-.03em }
h2 { font-size:20px; line-height:1.3; font-weight:600; letter-spacing:-.02em; overflow-wrap:anywhere }
button,input { font:inherit; color:inherit; border:0; border-radius:10px }
button { cursor:pointer; text-align:left; background:none }
button:focus-visible,input:focus-visible { outline:2px solid #8fd7ff; outline-offset:2px }
button:hover { background:#192338 }
input { min-width:0; width:min(310px,46%); margin-left:auto; background:#121b2d; padding:10px 14px; border:1px solid #2d3850 }
main { display:grid; grid-template-columns:minmax(185px,18%) minmax(0,1fr) minmax(275px,28%); min-height:0 }
nav,section,aside { overflow:auto; padding:20px 14px; overscroll-behavior:contain }
nav { background:#0d1320; border-right:1px solid #252f42 }
aside { padding:24px; background:#0d1320; border-left:1px solid #252f42 }
aside>*+* { margin-top:16px }
section { padding:18px 22px }
.fbtn,.listrow { display:flex; width:100%; gap:12px; align-items:center; justify-content:space-between; padding:10px 12px; margin-bottom:3px }
.fbtn { font-size:13px; color:#c2ccdc }
.listrow { padding:14px 12px; overflow-wrap:anywhere }
.fbtn[aria-pressed=true],.listrow[aria-pressed=true] { background:#1a3148; color:#ace1ff }
.meta,small { color:#a0b0c8; font-size:12px }
small { flex-shrink:0 }
.meta { overflow-wrap:anywhere }
#folder { padding:4px 12px 14px; font-weight:600 }
#launch { color:#061627; background:#94d4fc; padding:11px 16px; font-weight:650 }
#launch:hover { background:#bbe4ff }
#launch:disabled { opacity:.65; cursor:progress }
#status { color:#ffca9b }
#info { white-space:pre-line }
#preview { width:100%; max-height:240px; object-fit:contain; border-radius:10px }
#scope { padding:0 10px 12px }
#content { white-space:pre-wrap; overflow-wrap:anywhere; color:#becadd; font-size:13px }
@media(max-width:760px) {
  header { padding:10px 12px }
  h1 { font-size:15px }
  main { grid-template-columns:minmax(0,1fr); grid-template-rows:58px minmax(0,1fr) minmax(138px,38%) }
  nav { display:flex; gap:6px; padding:8px }
  .fbtn { flex:none; width:auto; white-space:nowrap; margin:0 }
  aside,section { padding:12px }
  aside>*+* { margin-top:9px }
  h2 { font-size:16px }
  .listrow { padding:10px 8px }
  #folder { padding:0 8px 8px }
}
</style>
</head>
<body>
<header>
  <h1>HELM · Living Vault</h1>
  <input type="search" id="q" placeholder="Search this folder" aria-label="Search this folder">
</header>
<main>
  <nav id="sidebar" aria-label="Folders"></nav>
  <section id="center" aria-label="Vault items"><p id="folder"></p><p class="meta" id="scope" hidden></p><div id="rows"></div></section>
  <aside id="inspector" aria-label="Selected item">
    <div class="meta" id="kind"></div>
    <h2 id="title"></h2>
    <button type="button" id="launch" hidden></button>
    <p id="status" role="status"></p>
    <img id="preview" alt="" hidden>
    <p id="content"></p>
    <p class="meta" id="info"></p>
  </aside>
</main>
<script>
const cap = "__HELM_EXPLORER_CAP__";
const data = __HELM_SNAP_JSON__;
const byId = id => document.getElementById(id);
const search = byId("q");
const launch = byId("launch");
const statusText = byId("status");
const records = data.records;
if (data.scope) {
  byId("scope").textContent = data.scope;
  byId("scope").hidden = false;
}
const folders = new Set([...data.folders, ...records.map(row => row.folder)].filter(Boolean));
let folder = folders.has(data.initial_folder) ? data.initial_folder : "/Apps & 3D Games";
let selected = null;
let sequence = 0;
let pending = null;
function control(cls, title, detail) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = cls;
  button.textContent = title;
  const note = document.createElement("small");
  note.textContent = detail;
  button.append(note);
  return button;
}
function showLaunch() {
  launch.hidden = !selected?.actionLabel;
  launch.disabled = !!pending;
  launch.setAttribute("aria-busy", String(!!pending));
  launch.textContent = pending ? "Opening…" : selected?.actionLabel || "";
}
function finish(message, cancel) {
  if (pending) {
    if (cancel) window.parent.postMessage({type:"helm-explorer-cancel", cap, reqId:pending.reqId}, "*");
    clearTimeout(pending.timer);
    pending = null;
  }
  statusText.textContent = message;
  showLaunch();
}
function details(row) {
  if (!row) return "";
  const lines = [];
  if (row.synthetic_proof) {
    lines.push("SYNTHETIC PROOF DATA · 0 video frames (not playable video)");
  }
  lines.push(...[row.appCreditText || row.author, row.status].filter(Boolean));
  const size = Number(row.byte_size || row.media_bytes || row.byte_length);
  if (size > 0) lines.push(size.toLocaleString() + " bytes");
  if (row.fwsp_compiled === true) lines.push("Compiled in FWSP");
  if (Number.isFinite(row.fwsp_recall_ms)) lines.push("Recall · " + row.fwsp_recall_ms + " ms");
  const report = row.meta?.lantern_report || row.lantern_report;
  if (report?.grade) {
    lines.push("Lantern grade " + report.grade + (Number.isFinite(report.score) ? " · " + report.score + "/100" : ""));
    const counts = report.counts;
    if (counts) lines.push(["critical","high","medium","low"].filter(k => Number.isFinite(counts[k])).map(k => counts[k] + " " + k).join(" · "));
  }
  if (row.sha256) lines.push((row.sha256.length === 64 ? "SHA-256 " : "SHA-256 prefix ") + row.sha256);
  return lines.join("\n");
}
function select(row) {
  selected = row;
  finish("", true);
  for (const node of byId("rows").children) {
    node.setAttribute("aria-pressed", String(node.dataset.itemId === selected?.item_id));
  }
  byId("kind").textContent = row ? [row.folder, row.synthetic_proof ? (row.synthetic_badge || "SYNTHETIC PROOF DATA · 0 video frames") : row.kind].filter(Boolean).join(" · ") : "";
  byId("title").textContent = row ? row.title || row.item_id : "No matching items";
  byId("content").textContent = row
    ? (row.synthetic_proof
      ? (row.synthetic_disclosure || "Synthetic proof file — repeated codec/storage test data (0 video frames, not playable video).")
      : (row.content || ""))
    : "Try another folder or search.";
  byId("info").textContent = details(row);
  const photo = byId("preview");
  photo.hidden = true;
  photo.removeAttribute("src");
  const url = row?.photo_preview_url;
  if (row?.kind === "photo" && typeof url === "string" && url.length <= 180000 &&
      /^data:image\/(?:png|jpeg|webp|gif);base64,[A-Za-z0-9+/]+=*$/i.test(url)) {
    photo.alt = row.title || "Photo preview";
    photo.onload = () => { if (selected === row) photo.hidden = false; };
    photo.src = url;
  }
  byId("inspector").scrollTop = 0;
}
function render() {
  const query = search.value.trim().toLowerCase();
  const matches = records.filter(r => (!folder || r.folder === folder) &&
    (!query || [r.title, r.content, r.kind, r.author, r.hierarchy_role, r.when_conditions, r.synthetic_badge, r.synthetic_disclosure].join(" ").toLowerCase().includes(query)));
  byId("folder").textContent = (folder || "All files") + " · " + matches.length;
  byId("rows").replaceChildren(...matches.map(row => {
    const rowDetail = row.synthetic_proof ? "synthetic proof · 0 frames" : (row.kind || "");
    const button = control("listrow", row.title || row.item_id, rowDetail);
    button.dataset.itemId = row.item_id;
    button.onclick = () => select(row);
    return button;
  }));
  byId("center").scrollTop = 0;
  select(matches.includes(selected) ? selected : matches[0] || null);
}
const buttons = new Map();
function chooseFolder(next) {
  folder = next;
  search.value = "";
  for (const [name, button] of buttons) button.setAttribute("aria-pressed", String(name === folder));
  render();
}
for (const name of ["", ...folders]) {
  const count = name ? records.filter(r => r.folder === name).length : records.length;
  const button = control("fbtn", name || "All files", count);
  button.onclick = () => chooseFolder(name);
  byId("sidebar").append(button);
  buttons.set(name, button);
}
search.addEventListener("input", render);
launch.onclick = () => {
  if (!selected?.actionLabel || pending) return;
  const reqId = ++sequence;
  const timer = setTimeout(() => finish("Opening timed out. Try again.", true), 35000);
  pending = {reqId, timer};
  statusText.textContent = "";
  showLaunch();
  window.parent.postMessage({type:"helm-explorer-launch", cap, reqId, item_id:selected.item_id}, "*");
};
window.addEventListener("message", event => {
  const reply = event.data;
  if (event.source !== window.parent || !pending || reply?.type !== "helm-explorer-error" ||
      reply.reqId !== pending.reqId) return;
  finish(reply.reason || "Could not open this item. Try again.", false);
});
chooseFolder(folder);
</script>
</body>
</html>"""
