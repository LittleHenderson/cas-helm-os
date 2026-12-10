"""helm_live_organ_governance.py -- Shared Hierarchy-Wide Organ Wiring Helpers (Upgrades #1-#5).

Pure-Python, zero-prompt-handcuff, zero-CPU-quantization structural organs powering
HelmCognitiveOSLoop across ALL 5 hierarchy tiers:
  1. Lower Self (Grade 0-3 BF16 GPUs)
  2. Senior Council (Qwen3-235B-A22B AWS Bedrock, Kimi K3 hosted API, future Council)
  3. Higher-Self Builders (UI morph, App Studio, Lantern autofix)
  4. Depth-1 Swarm Specialists (dispatch_subagent_mission)
  5. Sleep & High-Grade Graduation Cycle

Kill-switches (default ON, instant rollback safe):
  - HELM_UNITY_EYE_ACTION_GATE=1
  - HELM_WIDE_RECIPE_COPROCESSOR=1
  - HELM_CUBE_OSC_ASYNC_PROPOSER=1
  - HELM_CJT_PRE_DELIVERY_GUARD=1
  - HELM_CJT_LIVE_GPU_TAP=1
  - HELM_LEGACY_CTT_MOUTH_OFF=1 (locks legacy 9.58M CTTModel mouth strictly OFF)
"""
from __future__ import annotations

from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Sequence, Tuple

try:
    import helm_brain_wide as HBW
except Exception:  # pragma: no cover
    HBW = None  # type: ignore

try:
    import helm_fractal_recipe as HFR
except Exception:  # pragma: no cover
    HFR = None  # type: ignore

HIERARCHY_TIERS: Tuple[str, ...] = (
    "lower_self",
    "senior_council",
    "higher_self_builders",
    "depth1_swarm",
    "sleep_high_grade",
)

STANDARD_HTML_TAGS: FrozenSet[str] = frozenset({
    "body", "html", "input", "textarea", "button", "canvas", "header", "main",
    "footer", ":root", "div", "span", "p", "a", "svg", "video", "audio",
    "select", "label", "h1", "h2", "h3", "h4", "ul", "ol", "li", "section",
    "nav", "form", "img", "pre", "code", "table", "tr", "td", "th", "*",
})


def organ_flag_enabled(env_name: str, default: str = "1") -> bool:
    raw = str(os.environ.get(env_name, default) or default).strip().lower()
    return raw not in ("0", "false", "no", "off")


def legacy_ctt_mouth_locked_off() -> bool:
    return organ_flag_enabled("HELM_LEGACY_CTT_MOUTH_OFF", "1")


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canon_sha256(obj: Any) -> str:
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


# ==============================================================================
# UPGRADE #1: LIVE DOM SELECTOR INVENTORY & CSS SELECTOR VERIFIER
# ==============================================================================
def _resolve_helm_os_html_path(html_path: Optional[Path] = None) -> Optional[Path]:
    candidates: List[Path] = []
    if html_path is not None:
        candidates.append(Path(html_path))
    here = Path(__file__).resolve().parent
    worker_dir = str(os.environ.get("HELM_OPT1_WORKER_DIR", "") or "").strip()
    candidates.extend([
        here / "helm_ui" / "static" / "helm_os.html",
        here / "helm_os.html",
    ])
    if worker_dir:
        candidates.append(Path(worker_dir) / "helm_os.html")
    candidates.append(Path("/app/helm_ui/static/helm_os.html"))
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def _extract_css_selector_headers(css_text: str) -> List[str]:
    """Deterministically extract selector headers outside CSS { ... } declaration blocks and comments."""
    src = re.sub(r"/\*[\s\S]*?\*/", " ", str(css_text or ""))
    headers: List[str] = []
    buf: List[str] = []
    depth = 0
    in_str = ""
    i = 0
    n = len(src)
    at_nesting_stack: List[bool] = []
    while i < n:
        ch = src[i]
        if in_str:
            in_hdr = (depth == 0 or (at_nesting_stack and at_nesting_stack[-1]))
            if ch == "\\" and i + 1 < n:
                if in_hdr:
                    buf.append(ch + src[i + 1])
                i += 2
                continue
            if in_hdr:
                buf.append(ch)
            if ch == in_str:
                in_str = ""
            i += 1
            continue
        if ch in ("'", '"'):
            in_str = ch
            if depth == 0 or (at_nesting_stack and at_nesting_stack[-1]):
                buf.append(ch)
            i += 1
            continue
        if ch == "{":
            hdr = "".join(buf).strip()
            buf.clear()
            is_at_nest = bool(re.match(r"^@(?:media|supports|layer|container|document)\b", hdr, re.IGNORECASE))
            is_at_skip = bool(hdr.startswith("@")) and not is_at_nest
            if not is_at_nest and not is_at_skip and hdr:
                if depth == 0 or (at_nesting_stack and at_nesting_stack[-1]):
                    headers.append(hdr)
            at_nesting_stack.append(is_at_nest)
            depth += 1
            i += 1
            continue
        if ch == "}":
            buf.clear()
            if depth > 0:
                depth -= 1
            if at_nesting_stack:
                at_nesting_stack.pop()
            i += 1
            continue
        if ch == ";" and (depth == 0 or (at_nesting_stack and at_nesting_stack[-1])):
            buf.clear()
            i += 1
            continue
        if depth == 0 or (at_nesting_stack and at_nesting_stack[-1]):
            buf.append(ch)
        i += 1
    return headers


def load_helm_os_dom_inventory(html_path: Optional[Path] = None) -> Dict[str, Any]:
    """Parse helm_ui/static/helm_os.html into exact real DOM IDs, classes, dynamic style classes, and tags."""
    resolved = _resolve_helm_os_html_path(html_path)
    if resolved is None:
        return {
            "loaded": False,
            "path": "",
            "ids": frozenset(),
            "classes": frozenset(),
            "style_classes": frozenset(),
            "tags": STANDARD_HTML_TAGS,
            "ids_count": 0,
            "classes_count": 0,
            "brief": "",
        }
    txt = resolved.read_text(encoding="utf-8", errors="replace")
    ids = frozenset(re.findall(r"""\bid\s*=\s*["']([A-Za-z0-9_-]+)["']""", txt))
    classes_set = set()
    for grp in re.findall(r"""\bclass\s*=\s*["']([^"']+)["']""", txt):
        for tok in grp.split():
            tok_c = tok.strip()
            if tok_c:
                classes_set.add(tok_c)
    classes = frozenset(classes_set)

    # Also recognize dynamic JS runtime classes declared in helm_os.html <style> blocks
    style_blocks = re.findall(r"<style[^>]*>([\s\S]*?)</style>", txt, flags=re.IGNORECASE)
    style_classes_set = set()
    for sb in style_blocks:
        for hdr in _extract_css_selector_headers(sb):
            for c_tok in re.findall(r"\.([A-Za-z_][A-Za-z0-9_-]*)", hdr):
                style_classes_set.add(c_tok)
    style_classes = frozenset(style_classes_set)

    # Also scan sibling helm_os.js for dynamically created IDs & classes (e.g. #helmBrowserInput, .helm-browser-pill)
    js_ids_set = set()
    js_classes_set = set()
    js_cand = resolved.parent / "helm_os.js"
    if js_cand.is_file():
        js_txt = js_cand.read_text(encoding="utf-8", errors="replace")
        for jid in re.findall(r"""\.id\s*=\s*["']([A-Za-z0-9_-]+)["']""", js_txt):
            js_ids_set.add(jid)
        for grp in re.findall(r"""\.className\s*=\s*["']([^"']+)["']""", js_txt):
            for tok in grp.split():
                if tok.strip():
                    js_classes_set.add(tok.strip())
        for grp in re.findall(r"""classList\.(?:add|toggle)\(([^)]+)\)""", js_txt):
            for tok in re.findall(r"""["']([A-Za-z0-9_-]+)["']""", grp):
                js_classes_set.add(tok)
    js_ids = frozenset(js_ids_set)
    js_classes = frozenset(js_classes_set)

    key_ids = [
        "#cmdDrawer", "#cmdInput", "#cmdImgBtn", "#cmdMic", "#cmdGo",
        "#bottomMidZone", "#calmCanvas", "#orbBtn", "#orbCanvas", "#orbVoiceAura",
        "#topLeftBrandZone", "#osBrandPill", "#osOrgansPill", "#osShelfPill",
        "#osVaultPill", "#osLanternPill", "#osBrowserPill", "#osOrgansDrawer",
        "#neuralShelfDrawer", "#vaultDrawer", "#lanternDrawer",
        "#v5eModal", "#v5eTitle", "#v5eSub", "#v5eBody", "#v5eClose",
        "#helmBrowserInput", "#helmBrowserGo",
        "#helmFloatBubbleWrap", "#helmFloatBubbleBtn", "#helmBubblePanel",
    ]
    all_ids = ids | js_ids
    all_cls = classes | style_classes | js_classes
    present_key_ids = [s for s in key_ids if s[1:] in all_ids]
    key_classes = [
        ".os-top-pill", ".calm-card", ".helm-browser-modal", ".helm-browser-pill",
        ".helm-browser-tab", ".helm-browser-quick-pill", ".helm-browser-input",
        ".helm-browser-go", ".helm-browser-card", ".helm-launch-card",
        ".helm-launch-sec", ".helm-launch-btn", ".helm-launch-badge",
        ".helm-council-badge", ".tx-turn", ".user-turn", ".helm-turn",
        ".pill", ".org-tile", ".org-badge", ".shelf-card", ".shelf-cat-btn", ".hb-btn",
    ]
    present_key_classes = [c for c in key_classes if c[1:] in all_cls]
    semantic_map_brief = (
        "UNIVERSAL 12-SURFACE OS UI/UX ATLAS (TOTAL VISION & CONTROL — ZERO BLIND SPOTS): "
        "UNIVERSAL ROLE SELECTORS (hit 100% of static & dynamically added elements across the ENTIRE OS!): "
        "[data-helm-role='pill'] (ALL pills/badges/tabs/voice-chips everywhere), "
        "[data-helm-role='button'] (ALL buttons), [data-helm-role='input'] (ALL inputs/selects), "
        "[data-helm-role='card'] (ALL cards/tiles), [data-helm-role='modal'] (ALL modals/overlays), [data-helm-role='drawer'] (ALL drawers). "
        "12 OS SURFACES: "
        "(1) Top Nav: #topLeftBrandZone, #osBrandPill, .os-top-pill, #osOrgansPill, #osShelfPill, #osVaultPill, #osLanternPill, #osBrowserPill; "
        "(2) Voice Studio & Top-Right Dock: #topRightZone, #osVoiceDock, #osVoiceDock > a, #neuralVoiceModal, .nv-btn, #nvNowPlaying; "
        "(3) Central 3D Orb: #orbBtn, #orbCanvas, #orbVoiceAura, #helmLearnClock, #helmOrbGallery; "
        "(4) Transcripts & Whisper: #txUnifiedGrid, .tx-turn, .user-turn, .helm-turn, #whisper, #etaLine, #helmEdgeTicker; "
        "(5) Bottom Input Box: #bottomMidZone, #cmdDrawer, #cmdInput, #cmdImgBtn, #cmdMic, #cmdGo; "
        "(6) In-Chat Cards & Badges: .helm-launch-card, .helm-launch-badge, .helm-launch-sec, .helm-launch-btn, .helm-video-card, .helm-council-badge, .helm-morph-audit-badge; "
        "(7) HELM Live Web Browser & Universal Modals: #v5eModal, .helm-browser-modal, .calm-card, #v5eBody, #v5eClose, .helm-browser-pill, .helm-browser-tab, .helm-browser-tab.active, .helm-browser-quick-pill, .helm-browser-input, #helmBrowserInput, .helm-browser-go, #helmBrowserGo, .helm-browser-card, #higherCard, #syncCard, #syncReceiptBox; "
        "(8) Cognitive Organs Drawer: #osOrgansDrawer, .org-tile, .org-badge, .org-hierarchy-card, .org-hierarchy-pill, .org-tier-box, .org-sleep-card, .org-sleep-pill, .org-approval-box, .org-trial-box; "
        "(9) Neural Scroll Shelf: #neuralShelfDrawer, .shelf-card, .shelf-cat-btn, .shelf-card-badge, .shelf-nav-btn; "
        "(10) Floating 7s Bubble: #helmFloatBubbleWrap, #helmFloatBubbleBtn, #helmBubblePanel, .hb-btn, .hb-open-row, #hbCmdForm; "
        "(11) Fullscreen Stage, Media, Image Overlay & Web Results: #stageShell, .os-hud, .pill, .hud-btn, .hud-sel, #mediaStage, #imageStageOverlay, #webResultsBox; "
        "(12) Custom Widgets: #helmCustomWidgetsLayer, .helm-custom-widget, .helm-cw-btn."
    )
    brief = (
        f"Verified helm_os.html DOM inventory ({len(ids)} real IDs, {len(classes)} real HTML classes, +{len(js_ids)} JS IDs, +{len(js_classes)} JS classes): "
        f"Primary IDs: {', '.join(present_key_ids)}. "
        f"Primary classes: {', '.join(present_key_classes)}. "
        f"{semantic_map_brief}"
    )
    return {
        "loaded": True,
        "path": str(resolved),
        "ids": ids,
        "classes": classes,
        "style_classes": style_classes,
        "js_ids": js_ids,
        "js_classes": js_classes,
        "tags": STANDARD_HTML_TAGS,
        "ids_count": len(ids),
        "classes_count": len(classes),
        "semantic_map_brief": semantic_map_brief,
        "brief": brief,
    }


def verify_css_targets_real_dom(
    css_text: str,
    dom_inv: Dict[str, Any],
    *,
    widgets: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Verify every #id and .class selector in CSS targets a real element in helm_os.html or current morph widgets."""
    headers = _extract_css_selector_headers(css_text)
    if not headers:
        return {
            "has_selectors": False,
            "matched_selectors": [],
            "unmatched_selectors": [],
            "all_matched": False,
            "any_matched": False,
        }

    known_ids = set(dom_inv.get("ids") or ()) | set(dom_inv.get("js_ids") or ())
    known_classes = set(dom_inv.get("classes") or ()) | set(dom_inv.get("style_classes") or ()) | set(dom_inv.get("js_classes") or ())
    known_tags = set(dom_inv.get("tags") or STANDARD_HTML_TAGS)

    for w in (widgets or ()):
        if not isinstance(w, dict):
            continue
        wid = str(w.get("id") or "").strip()
        if wid:
            known_ids.add(wid)
            known_ids.add(f"helm_w_{wid}")
        w_html = str(w.get("html") or "")
        for m_id in re.findall(r"""\bid\s*=\s*["']([A-Za-z0-9_-]+)["']""", w_html):
            known_ids.add(m_id)
        for m_cls in re.findall(r"""\bclass\s*=\s*["']([^"']+)["']""", w_html):
            for c_tok in m_cls.split():
                known_classes.add(c_tok.strip())

    matched: List[str] = []
    unmatched: List[str] = []
    seen_m: set = set()
    seen_u: set = set()
    tag_matches: List[str] = []

    _VALID_HELM_ROLES = {"pill", "button", "input", "card", "modal", "drawer", "stage", "orb", "transcript"}
    _VALID_HELM_SURFACES = {
        "top_nav", "top_right", "voice_dock", "voice_studio", "command_bar", "live_modal",
        "higher_modal", "sync_modal", "organs_drawer", "neural_shelf", "vault_drawer",
        "lantern_drawer", "floating_bubble", "app_stage", "image_stage", "web_results",
        "orb_gallery", "transcript", "orb", "custom_widgets",
    }
    for hdr in headers:
        for attr_k, attr_v in re.findall(r"""\[(data-helm-role|data-helm-surface)\s*=\s*["']?([A-Za-z0-9_-]+)["']?\]""", hdr):
            sel_a = f'[{attr_k}="{attr_v}"]'
            if (attr_k == "data-helm-role" and attr_v in _VALID_HELM_ROLES) or (attr_k == "data-helm-surface" and attr_v in _VALID_HELM_SURFACES):
                if sel_a not in seen_m:
                    seen_m.add(sel_a)
                    matched.append(sel_a)
            else:
                if sel_a not in seen_u:
                    seen_u.add(sel_a)
                    unmatched.append(sel_a)
        cleaned = re.sub(r"\[[^\]]*\]", " ", hdr)
        cleaned = re.sub(r"::[A-Za-z_-]+(?:\([^)]*\))?", " ", cleaned)
        cleaned = re.sub(r":[A-Za-z_-]+(?:\([^)]*\))?", lambda m: ":root" if m.group(0).lower() == ":root" else " ", cleaned)

        id_tokens = re.findall(r"#([A-Za-z_][A-Za-z0-9_-]*)", cleaned)
        cls_tokens = re.findall(r"\.([A-Za-z_][A-Za-z0-9_-]*)", cleaned)

        for tok in id_tokens:
            sel = f"#{tok}"
            if tok in known_ids:
                if sel not in seen_m:
                    seen_m.add(sel)
                    matched.append(sel)
            else:
                if sel not in seen_u:
                    seen_u.add(sel)
                    unmatched.append(sel)

        for tok in cls_tokens:
            sel = f".{tok}"
            if tok in known_classes:
                if sel not in seen_m:
                    seen_m.add(sel)
                    matched.append(sel)
            else:
                if sel not in seen_u:
                    seen_u.add(sel)
                    unmatched.append(sel)

        if not id_tokens and not cls_tokens:
            for part in re.split(r"[\s,>+~]+", cleaned.strip()):
                p_low = part.strip().lower()
                if p_low and p_low in known_tags:
                    if p_low not in seen_m:
                        seen_m.add(p_low)
                        tag_matches.append(p_low)

    all_matched_list = matched + tag_matches
    has_sel = bool(all_matched_list or unmatched)
    return {
        "has_selectors": has_sel,
        "matched_selectors": all_matched_list,
        "unmatched_selectors": unmatched,
        "all_matched": bool(has_sel and len(unmatched) == 0),
        "any_matched": bool(len(all_matched_list) > 0),
    }


def ui_morph_state_sha256(morph_state: Optional[Dict[str, Any]]) -> str:
    """Canonical SHA-256 over the rendered /os UI morph fields."""
    st = morph_state if isinstance(morph_state, dict) else {}
    canon = {
        "active": bool(st.get("active", False)),
        "theme_name": str(st.get("theme_name") or ""),
        "custom_css": str(st.get("custom_css") or ""),
        "orb_override": st.get("orb_override") if isinstance(st.get("orb_override"), dict) else {},
        "ticker_text": str(st.get("ticker_text") or ""),
        "widgets": st.get("widgets") if isinstance(st.get("widgets"), list) else [],
    }
    return _canon_sha256(canon)


_FOLLOWUP_UI_COMPLAINT_RX = re.compile(
    r"\b(?:it\s+was\s+not\s+done|still\s+not\s+done|not\s+done|didn't\s+work|did\s+not\s+work|"
    r"nothing\s+changed|still\s+there|no\s+line\s+at\s+all|still\s+has\s+a\s+border|"
    r"browser\s+audit\s+reported\s+0|try\s+again|still\s+visible|not\s+transparent|not\s+borderless)\b",
    re.IGNORECASE,
)

_UI_WANTS_BORDERLESS_RX = re.compile(
    r"\b(?:borderless|no\s+border|no\s+boarder|remove\s+(?:the\s+)?border|clear\s+(?:the\s+)?border|"
    r"no\s+line(?:s)?\s+at\s+all|zero\s+border|without\s+(?:any\s+)?border|make\s+(?:those\s+)?lines\s+clear)\b",
    re.IGNORECASE,
)
_UI_WANTS_TRANSPARENT_RX = re.compile(
    r"\b(?:transparent|transparency|see[- ]?through|clear\s+background|translucent|glass|invisible\s+box)\b",
    re.IGNORECASE,
)
_UI_WANTS_OPAQUE_BORDER_RX = re.compile(
    r"\b(?:opaque|solid\s+border|visible\s+border|crisp\s+border)\b",
    re.IGNORECASE,
)

SEMANTIC_UI_TARGET_RULES: Tuple[Dict[str, Any], ...] = (
    {
        "target_id": "live_web_browser_modal",
        "label": "HELM Live Web Browser modal container",
        "trigger_rx": re.compile(r"\b(?:live\s+web\s+browser|web\s+browser|browser\s+(?:modal|card|window|popup|box|panel))\b", re.IGNORECASE),
        "any_of_selectors": ("#v5eModal", ".helm-browser-modal", ".calm-card", '[data-helm-role="modal"]', "[data-helm-role='modal']"),
        "recommended_selectors": ("#v5eModal", ".helm-browser-modal", "#v5eBody", "#v5eClose"),
    },
    {
        "target_id": "live_web_browser_pills",
        "label": "pills & controls inside HELM Live Web Browser",
        "trigger_rx": re.compile(
            r"(?:\b(?:live\s+web\s+browser|web\s+browser|browser\s+(?:modal|card|window|popup|panel))\b[\s\S]{0,90}\b(?:pill|pills|tab|tabs|button|buttons|within\s+it|inside\s+it|everything|all)\b|"
            r"\b(?:pill|pills|tab|tabs|button|buttons)\b[\s\S]{0,60}\b(?:live\s+web\s+browser|web\s+browser|browser\s+(?:modal|card|window))\b)",
            re.IGNORECASE,
        ),
        "any_of_selectors": (".helm-browser-pill", ".helm-browser-tab", ".helm-browser-quick-pill", "#v5eBody button", "#v5eBody a", "#v5eModal button", "#v5eModal a", '[data-helm-role="pill"]', "[data-helm-role='pill']"),
        "recommended_selectors": (".helm-browser-pill", ".helm-browser-tab", ".helm-browser-tab.active", ".helm-browser-quick-pill", ".helm-browser-input", "#helmBrowserInput", ".helm-browser-go", "#helmBrowserGo", "#v5eClose"),
    },
    {
        "target_id": "text_box_input",
        "label": "bottom message text box / command bar",
        "trigger_rx": re.compile(r"\b(?:text\s*box|input\s*(?:box|bar|field)|chat\s*box|command\s*(?:bar|drawer)|message\s*box|box\s+i\s+write)\b", re.IGNORECASE),
        "any_of_selectors": ("#cmdDrawer", "#cmdInput"),
        "recommended_selectors": ("#cmdDrawer", "#cmdInput", "#cmdImgBtn", "#cmdMic", "#cmdGo"),
    },
    {
        "target_id": "top_nav_pills",
        "label": "top navigation label pills",
        "trigger_rx": re.compile(r"\b(?:top\s+(?:nav\s+)?pills?|label\s+pills?|(?:all\s+pills|every\s+pill)(?!\s+(?:within|inside|in)\b))\b", re.IGNORECASE),
        "any_of_selectors": (".os-top-pill", "#osBrandPill", "#osOrgansPill"),
        "recommended_selectors": ("#osBrandPill", ".os-top-pill", "#osOrgansPill", "#osShelfPill", "#osVaultPill", "#osLanternPill", "#osBrowserPill"),
    },
    {
        "target_id": "in_chat_cards",
        "label": "in-chat morph/launch cards",
        "trigger_rx": re.compile(r"\b(?:launch\s+card|morph\s+card|chat\s+card|all\s+cards|all\s+containers)\b", re.IGNORECASE),
        "any_of_selectors": (".helm-launch-card", ".helm-launch-sec", ".helm-launch-badge"),
        "recommended_selectors": (".helm-launch-card", ".helm-launch-badge", ".helm-launch-sec", ".helm-launch-btn", ".helm-council-badge"),
    },
    {
        "target_id": "organs_drawer",
        "label": "Organs drawer",
        "trigger_rx": re.compile(r"\b(?:organs?\s+(?:drawer|panel|window|card))\b", re.IGNORECASE),
        "any_of_selectors": ("#osOrgansDrawer", ".org-tile", ".org-hierarchy-card", '[data-helm-role="drawer"]'),
        "recommended_selectors": ("#osOrgansDrawer", ".org-tile", ".org-badge"),
    },
    {
        "target_id": "neural_shelf_drawer",
        "label": "Neural Scroll Shelf drawer",
        "trigger_rx": re.compile(r"\b(?:neural\s+(?:scroll\s+)?shelf|shelf\s+(?:drawer|panel|cards?))\b", re.IGNORECASE),
        "any_of_selectors": ("#neuralShelfDrawer", ".shelf-card", ".shelf-cat-btn", '[data-helm-role="drawer"]'),
        "recommended_selectors": ("#neuralShelfDrawer", ".shelf-card", ".shelf-cat-btn", ".shelf-card-badge"),
    },
    {
        "target_id": "floating_bubble",
        "label": "7-second Floating HELM Bubble & switcher panel",
        "trigger_rx": re.compile(r"\b(?:floating\s+bubble|helm\s+bubble|bubble\s+(?:panel|button|menu))\b", re.IGNORECASE),
        "any_of_selectors": ("#helmFloatBubbleWrap", "#helmFloatBubbleBtn", "#helmBubblePanel", ".hb-btn"),
        "recommended_selectors": ("#helmFloatBubbleWrap", "#helmFloatBubbleBtn", "#helmBubblePanel", ".hb-btn", ".hb-open-row"),
    },
    {
        "target_id": "voice_studio_modal",
        "label": "Neural Voice Studio modal & voice chips",
        "trigger_rx": re.compile(r"\b(?:voice\s+(?:studio|modal|picker|dock|panel|chips?|buttons?)|brain\s+voices)\b", re.IGNORECASE),
        "any_of_selectors": ("#neuralVoiceModal", "#osVoiceDock", ".nv-btn", "#nvNowPlaying", '[data-helm-role="modal"]'),
        "recommended_selectors": ("#neuralVoiceModal", "#osVoiceDock", ".nv-btn", "#nvNowPlaying"),
    },
    {
        "target_id": "stage_hud_and_overlays",
        "label": "App Stage HUD, Image Overlay & Web Results box",
        "trigger_rx": re.compile(r"\b(?:app\s+stage|stage\s+hud|media\s+stage|image\s+(?:stage|overlay)|web\s+results?\s+box|orb\s+gallery)\b", re.IGNORECASE),
        "any_of_selectors": ("#stageShell", ".os-hud", ".hud-btn", "#imageStageOverlay", "#webResultsBox", "#helmOrbGallery"),
        "recommended_selectors": ("#stageShell", ".os-hud", ".pill", ".hud-btn", "#imageStageOverlay", "#webResultsBox", "#helmOrbGallery"),
    },
    {
        "target_id": "universal_all_pills_os",
        "label": "every pill across the entire OS",
        "trigger_rx": re.compile(r"\b(?:every\s+pill\s+(?:across|in|on)|all\s+pills\s+(?:across|everywhere|in\s+the\s+entire|on\s+the\s+entire|in\s+the\s+os)|entire\s+os|whole\s+(?:os|ui|interface)|everything\s+(?:on\s+(?:the\s+)?screen|borderless|transparent))\b", re.IGNORECASE),
        "any_of_selectors": ('[data-helm-role="pill"]', "[data-helm-role='pill']", ".helm-browser-pill"),
        "recommended_selectors": ('[data-helm-role="pill"]', '[data-helm-role="card"]', '[data-helm-role="modal"]', '[data-helm-role="drawer"]', '[data-helm-role="input"]', '[data-helm-role="button"]', "#v5eModal", "#cmdDrawer", ".os-top-pill", ".helm-browser-pill"),
    },
)


def _extract_css_rule_blocks(css_text: str) -> List[Tuple[str, str]]:
    """Return list of (selector_header, declarations_body) pairs from CSS outside comments."""
    src = re.sub(r"/\*[\s\S]*?\*/", " ", str(css_text or ""))
    out: List[Tuple[str, str]] = []
    hdr_buf: List[str] = []
    body_buf: List[str] = []
    depth = 0
    in_str = ""
    i = 0
    n = len(src)
    while i < n:
        ch = src[i]
        if in_str:
            if ch == "\\" and i + 1 < n:
                if depth >= 1:
                    body_buf.append(ch + src[i + 1])
                i += 2
                continue
            if ch == in_str:
                in_str = ""
            if depth >= 1:
                body_buf.append(ch)
            else:
                hdr_buf.append(ch)
            i += 1
            continue
        if ch in ('"', "'"):
            in_str = ch
            if depth >= 1:
                body_buf.append(ch)
            else:
                hdr_buf.append(ch)
            i += 1
            continue
        if ch == "{":
            if depth == 0:
                body_buf = []
            else:
                body_buf.append(ch)
            depth += 1
            i += 1
            continue
        if ch == "}":
            depth = max(0, depth - 1)
            if depth == 0:
                hdr = "".join(hdr_buf).strip()
                body = "".join(body_buf).strip()
                if hdr and not hdr.startswith("@"):
                    out.append((hdr, body))
                hdr_buf = []
                body_buf = []
            else:
                body_buf.append(ch)
            i += 1
            continue
        if depth == 0:
            hdr_buf.append(ch)
        else:
            body_buf.append(ch)
        i += 1
    return out


def earlier_user_turns(history: Optional[Sequence[Dict[str, Any]]], current_text: str = "") -> List[str]:
    """Earlier user messages, most recent first. A copy of the current message at the end of history is left out."""
    cur = str(current_text or "").strip().lower()
    out: List[str] = []
    newest = True
    for m in reversed(list(history or [])):
        if not isinstance(m, dict) or str(m.get("role") or "").lower() != "user":
            continue
        txt = str(m.get("content") or "").strip()
        if not txt:
            continue
        if newest:
            newest = False
            low = txt.lower()
            if cur and (low == cur or (min(len(low), len(cur)) >= 12 and (low in cur or cur in low))):
                continue
        out.append(txt)
    return out


def build_effective_ui_request(
    user_request: str,
    history: Optional[Sequence[Dict[str, Any]]] = None,
    ui_screen_state: Optional[Dict[str, Any]] = None,
) -> str:
    """Combine user_request with recent user UI context when handling follow-ups like 'it was not done'."""
    cur = str(user_request or "").strip()
    parts = [cur] if cur else []
    is_followup = bool(_FOLLOWUP_UI_COMPLAINT_RX.search(cur)) or len(cur.split()) <= 6
    if is_followup and history:
        prior_users = [
            str(m.get("content") or "").strip()
            for m in reversed(list(history))
            if isinstance(m, dict) and str(m.get("role") or "").lower() == "user" and str(m.get("content") or "").strip()
        ]
        for pu in prior_users[:3]:
            if pu.lower() != cur.lower():
                parts.append(pu)
    if isinstance(ui_screen_state, dict) and ui_screen_state.get("open_modal"):
        mt = str(ui_screen_state.get("open_modal_title") or "").strip()
        if mt and is_followup:
            parts.append(mt)
    return " | ".join(parts)


def audit_ui_morph_target_and_property_coverage(
    css_text: str,
    *,
    user_request: str = "",
    history: Optional[Sequence[Dict[str, Any]]] = None,
    ui_screen_state: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Verify CSS actually targets every UI component Wakil named AND applies the requested visual property intent."""
    eff_req = build_effective_ui_request(user_request, history=history, ui_screen_state=ui_screen_state)
    rules = _extract_css_rule_blocks(css_text)
    required_targets: List[Dict[str, Any]] = []
    for spec in SEMANTIC_UI_TARGET_RULES:
        if spec["trigger_rx"].search(eff_req):
            required_targets.append(spec)

    # Also detect property intent from the combined request
    wants_borderless = bool(_UI_WANTS_BORDERLESS_RX.search(eff_req))
    wants_transparent = bool(_UI_WANTS_TRANSPARENT_RX.search(eff_req))
    wants_opaque_border = (not wants_borderless) and bool(_UI_WANTS_OPAQUE_BORDER_RX.search(eff_req))

    matched_targets: List[str] = []
    missing_targets: List[Dict[str, Any]] = []
    property_mismatches: List[str] = []

    def _rule_matches_any(selector_hdr: str, toks: Tuple[str, ...]) -> bool:
        for tok in toks:
            if tok in selector_hdr:
                return True
        return False

    # Dynamic Live DOM X-Ray Check: if a specific modal/drawer is open on screen AND user says 'this' / follow-up, ensure its live #id or universal role is covered!
    if isinstance(ui_screen_state, dict) and (not required_targets) and re.search(r"\b(?:this|here|current|open|it\s+was\s+not\s+done|still\s+not\s+done|nothing\s+changed)\b", eff_req, re.IGNORECASE):
        for sf in (ui_screen_state.get("open_surfaces") or []):
            if not isinstance(sf, dict):
                continue
            sid = str(sf.get("id") or "").strip()
            srole = str(sf.get("role") or "").strip()
            if sid and srole in ("modal", "drawer") and sid not in ("#cmdDrawer",):
                required_targets.append({
                    "target_id": f"live_open_{sid.lstrip('#')}",
                    "label": f"currently open {sf.get('title') or sf.get('surface') or sid} ({sid})",
                    "any_of_selectors": (sid, f'[data-helm-role="{srole}"]', f"[data-helm-role='{srole}']"),
                    "recommended_selectors": (sid, f'[data-helm-role="{srole}"]', '[data-helm-role="pill"]', '[data-helm-role="card"]'),
                })

    for spec in required_targets:
        tid = spec["target_id"]
        matching_bodies = [body for hdr, body in rules if _rule_matches_any(hdr, spec["any_of_selectors"])]
        if not matching_bodies:
            missing_targets.append({
                "target_id": tid,
                "label": spec["label"],
                "recommended_selectors": list(spec["recommended_selectors"]),
            })
            continue
        matched_targets.append(tid)
        joined_decl = " ; ".join(matching_bodies).lower()
        if wants_borderless:
            has_no_border = bool(re.search(r"border(?:-(?:top|right|bottom|left))?\s*:\s*(?:none|0(?:px)?|transparent)|border-color\s*:\s*transparent", joined_decl))
            has_solid_border = bool(re.search(r"border\s*:\s*[1-9]\d*(?:\.\d+)?px\s+solid", joined_decl))
            if (not has_no_border) or has_solid_border:
                property_mismatches.append(f"{tid}:missing_borderless_declaration")
        if wants_transparent:
            has_trans_bg = bool(re.search(r"background(?:-color)?\s*:\s*(?:transparent|none|rgba\([^)]*,\s*0(?:\.0+)?\s*\))", joined_decl))
            if not has_trans_bg:
                property_mismatches.append(f"{tid}:missing_transparent_background")
        if wants_opaque_border:
            has_solid = bool(re.search(r"border(?:-(?:color|width))?\s*:[^;]*(?:solid|#[0-9a-f]{3,8}|rgba\([^)]*,\s*1(?:\.0+)?\s*\))", joined_decl))
            kills_border = bool(re.search(r"border\s*:\s*(?:none|0(?:px)?)", joined_decl))
            if (not has_solid) or kills_border:
                property_mismatches.append(f"{tid}:contradicts_opaque_border_intent")

    # Even if no specific component regex matched, check global CSS doesn't directly contradict explicit borderless/opaque intent
    if (not required_targets) and rules:
        all_decl = " ; ".join(b for _, b in rules).lower()
        if wants_borderless and re.search(r"border\s*:\s*[1-9]\d*(?:\.\d+)?px\s+solid", all_decl) and not re.search(r"border\s*:\s*(?:none|0)", all_decl):
            property_mismatches.append("global:contradicts_borderless_intent")
        if wants_opaque_border and re.search(r"border\s*:\s*(?:none|0(?:px)?)", all_decl) and not re.search(r"border\s*:\s*[1-9]\d*(?:\.\d+)?px\s+solid", all_decl):
            property_mismatches.append("global:contradicts_opaque_border_intent")

    target_ok = len(missing_targets) == 0
    prop_ok = len(property_mismatches) == 0
    return {
        "effective_request": eff_req[:400],
        "required_targets": [s["target_id"] for s in required_targets],
        "matched_targets": matched_targets,
        "missing_targets": missing_targets,
        "target_coverage_ok": target_ok,
        "wants_borderless": wants_borderless,
        "wants_transparent": wants_transparent,
        "wants_opaque_border": wants_opaque_border,
        "property_mismatches": property_mismatches,
        "property_intent_ok": prop_ok,
    }


def evaluate_ui_morph_and_gate(
    morph_result: Optional[Dict[str, Any]],
    *,
    os_action: Optional[Dict[str, Any]] = None,
    mode: str = "merge",
    user_request: str = "",
    history: Optional[Sequence[Dict[str, Any]]] = None,
    ui_screen_state: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Evaluate Upgrade #1's 5-leaf helm_fractal_recipe.AndGate for modify_own_ui (execution + SHA diff + real DOM + target coverage + property intent)."""
    m_res = morph_result if isinstance(morph_result, dict) else {}
    act = os_action if isinstance(os_action, dict) else {}
    m_mode = str(mode or m_res.get("mode") or "merge").strip().lower()
    is_reset_or_undo = m_mode in ("reset", "undo")

    leaf1_exec = bool(m_res.get("ok")) and (not act or act.get("type") == "apply_ui_morph")
    leaf2_sha = bool(m_res.get("state_changed")) or (is_reset_or_undo and bool(m_res.get("ok")))

    dom_aud = m_res.get("dom_selector_audit") if isinstance(m_res.get("dom_selector_audit"), dict) else {}
    morph_obj = m_res.get("morph") if isinstance(m_res.get("morph"), dict) else {}
    submitted_css = str(m_res.get("submitted_css") or morph_obj.get("custom_css") or "").strip()
    has_non_css_mutation = bool(
        morph_obj.get("orb_override")
        or morph_obj.get("widgets")
        or morph_obj.get("ticker_text")
    )
    if is_reset_or_undo:
        leaf3_dom = bool(m_res.get("ok"))
        cov_aud: Dict[str, Any] = {"target_coverage_ok": True, "property_intent_ok": True, "matched_targets": [], "missing_targets": [], "property_mismatches": []}
    elif submitted_css:
        leaf3_dom = bool(dom_aud.get("any_matched")) and len(dom_aud.get("unmatched_selectors") or []) == 0
        eff_user_req = str(user_request or m_res.get("user_request") or morph_obj.get("user_request") or "").strip()
        cov_aud = audit_ui_morph_target_and_property_coverage(
            submitted_css,
            user_request=eff_user_req,
            history=history,
            ui_screen_state=ui_screen_state,
        )
    else:
        leaf3_dom = bool(has_non_css_mutation)
        cov_aud = {"target_coverage_ok": True, "property_intent_ok": True, "matched_targets": [], "missing_targets": [], "property_mismatches": []}

    leaf4_target = bool(cov_aud.get("target_coverage_ok", True))
    leaf5_prop = bool(cov_aud.get("property_intent_ok", True))

    facts = {
        "ui_morph_executed": leaf1_exec,
        "ui_state_sha_changed": leaf2_sha,
        "ui_selectors_valid_in_dom": leaf3_dom,
        "ui_target_coverage_verified": leaf4_target,
        "ui_property_intent_verified": leaf5_prop,
    }
    if HFR is not None:
        gate = HFR.AndGate(
            children=(
                HFR.LeafGate(key="ui_morph_executed", label="ui_morph_executed"),
                HFR.LeafGate(key="ui_state_sha_changed", label="ui_state_sha_changed"),
                HFR.LeafGate(key="ui_selectors_valid_in_dom", label="ui_selectors_valid_in_dom"),
                HFR.LeafGate(key="ui_target_coverage_verified", label="ui_target_coverage_verified"),
                HFR.LeafGate(key="ui_property_intent_verified", label="ui_property_intent_verified"),
            ),
            label="UNITY_EYE_UI_MORPH_RECEIPT_GATE",
        )
        ev = gate.evaluate(facts)
        status = str(ev.status)
        blocking = list(ev.blocking_reasons)
    else:
        status = "SATISFIED" if all(facts.values()) else "BLOCKED"
        blocking = [f"BLOCKED:{k}" for k, v in facts.items() if not v]

    return {
        "gate": "UNITY_EYE_UI_MORPH_RECEIPT_GATE",
        "status": status,
        "passed": (status == "SATISFIED"),
        "leaves": facts,
        "blocking_reasons": blocking,
        "before_sha": str(m_res.get("before_state_sha256") or ""),
        "after_sha": str(m_res.get("after_state_sha256") or ""),
        "matched_selectors": list(dom_aud.get("matched_selectors") or []),
        "unmatched_selectors": list(dom_aud.get("unmatched_selectors") or []),
        "target_coverage_audit": cov_aud,
    }


def evaluate_app_build_and_gate(
    *,
    html_str: str = "",
    syntax_and_valve_verified: bool = False,
    vault_item_id: str = "",
    already_clean: bool = False,
) -> Dict[str, Any]:
    """Evaluate Upgrade #1's 3-leaf helm_fractal_recipe.AndGate for build_live_app / autofix."""
    facts = {
        "html_nonempty": bool(str(html_str or "").strip()),
        "syntax_and_valve_verified": bool(syntax_and_valve_verified),
        "fwsp_vault_stored": bool(str(vault_item_id or "").strip()) or bool(already_clean),
    }
    if HFR is not None:
        gate = HFR.AndGate(
            children=(
                HFR.LeafGate(key="html_nonempty", label="html_nonempty"),
                HFR.LeafGate(key="syntax_and_valve_verified", label="syntax_and_valve_verified"),
                HFR.LeafGate(key="fwsp_vault_stored", label="fwsp_vault_stored"),
            ),
            label="UNITY_EYE_APP_BUILD_RECEIPT_GATE",
        )
        ev = gate.evaluate(facts)
        status = str(ev.status)
        blocking = list(ev.blocking_reasons)
    else:
        status = "SATISFIED" if all(facts.values()) else "BLOCKED"
        blocking = [f"BLOCKED:{k}" for k, v in facts.items() if not v]
    return {
        "gate": "UNITY_EYE_APP_BUILD_RECEIPT_GATE",
        "status": status,
        "passed": (status == "SATISFIED"),
        "leaves": facts,
        "blocking_reasons": blocking,
        "html_bytes": len(str(html_str or "").encode("utf-8")),
        "vault_item_id": str(vault_item_id or ""),
    }


# ==============================================================================
# UPGRADE #2: SELECTIVE EXACT-FRACTION WIDE RECIPE BOOK + RESISTANCE CO-PROCESSOR
# ==============================================================================
_QTY_PAT = r"(?:\d+\s+\d+/\d+|\d+/\d+|\d[\d,]*(?:\.\d+)?)"
_UNIT_ALT = (
    r"fluid\s+ounces?|fl\.?\s+ozs?\.?|tablespoons?|teaspoons?|milliliters?|millilitres?|"
    r"deciliters?|decilitres?|centiliters?|centilitres?|kilograms?|ounces?|pounds?|grams?|"
    r"liters?|litres?|gallons?|quarts?|pints?|gills?|cups?|tbsp\.?|tbs\.?|tsp\.?|ozs?\.?|lbs?\.?|"
    r"kgs?\.?|mls?\.?|dls?\.?|cls?\.?|gals?\.?|qts?\.?|pts?\.?|g\b|kg\b|ml\b|l\b"
)
_CONVERT_RX = re.compile(
    rf"(?P<qty>{_QTY_PAT})\s*(?P<u_from>{_UNIT_ALT})(?:\s+of\s+[a-z][a-z\s]{{0,24}}?)?"
    rf"\s+(?:to|into|in)\s+(?P<u_to>{_UNIT_ALT})\b",
    re.IGNORECASE,
)
_HOW_MANY_CONVERT_RX = re.compile(
    rf"\bhow\s+many\s+(?P<u_to>{_UNIT_ALT})\s+(?:are\s+)?in\s+(?P<qty>{_QTY_PAT})\s*(?P<u_from>{_UNIT_ALT})\b",
    re.IGNORECASE,
)
_RESISTANCE_PARAM_RX = re.compile(
    r"\b(scope|specificity|speed|resources?)\s*(?:=|:|is|of)?\s*(" + _QTY_PAT + r")",
    re.IGNORECASE,
)
_WITNESS_TRIGGER_RX = re.compile(r"\b(?:ran\s+out\s+of|out\s+of)\b", re.IGNORECASE)
_WITNESS_MADE_RX = re.compile(
    rf"\b(?:made|produced|baked|cooked|shipped|yielded)\s+(?P<made>{_QTY_PAT})\s*(?:batches?\s+of\s+|units?\s+of\s+)?(?P<product>[a-z][a-z0-9_-]{{1,32}})",
    re.IGNORECASE,
)
_BOTTLENECK_HINT_RX = re.compile(
    r"\b(?:how\s+many|what\s+runs?\s+out\s+first|limiting\s+reagent|bottleneck|leftover|left\s+over|can\s+(?:we|i)\s+(?:make|ship|build|produce))\b",
    re.IGNORECASE,
)


def _parse_exact_fraction(raw: str) -> Optional[Fraction]:
    s = str(raw or "").strip().replace(",", "").lstrip("$")
    if not s:
        return None
    try:
        if " " in s and "/" in s:
            parts = s.split()
            if len(parts) == 2:
                return Fraction(int(parts[0])) + Fraction(parts[1])
        return Fraction(s)
    except Exception:
        return None


def _resolve_wide_unit(raw_unit: str) -> Optional[str]:
    if HBW is None:
        return None
    u_raw = re.sub(r"\s+", " ", str(raw_unit or "").strip().lower()).rstrip(".")
    if not u_raw:
        return ""
    prev = os.environ.get("HELM_WIDE_UNITS_NOTE")
    os.environ["HELM_WIDE_UNITS_NOTE"] = "1"
    try:
        toks = u_raw.split()
        if len(toks) == 2:
            two = HBW.unit_of_two_words(toks[0], toks[1])
            if two:
                return two
        return HBW.unit_of(u_raw)
    finally:
        if prev is None:
            os.environ.pop("HELM_WIDE_UNITS_NOTE", None)
        else:
            os.environ["HELM_WIDE_UNITS_NOTE"] = prev


def _canon_resource_key(raw_name: str) -> str:
    s = re.sub(r"[^a-z0-9\s-]", " ", str(raw_name or "").lower()).strip()
    s = re.sub(r"^(?:of|in|for|the|a|an|and|with|have|has|needs?|requires?|per)\s+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if s.endswith("ies") and len(s) > 4:
        s = s[:-3] + "y"
    elif s.endswith("s") and len(s) > 3 and not s.endswith("ss"):
        s = s[:-1]
    return s


def _parse_resource_clause(clause: str) -> List[Tuple[str, Fraction, str]]:
    """Extract (canonical_name, exact_Fraction_amount, wide_unit_or_empty) items from a stock/need clause."""
    items: List[Tuple[str, Fraction, str]] = []
    for m_usd in re.finditer(r"\$\s*(" + _QTY_PAT + r")\b", clause):
        q = _parse_exact_fraction(m_usd.group(1))
        if q is not None:
            items.append(("dollars", q, ""))
    stripped = re.sub(r"\$\s*" + _QTY_PAT + r"\b", " , ", clause)
    pat = re.compile(
        rf"(?P<qty>{_QTY_PAT})\s+(?P<rest>[A-Za-z][A-Za-z0-9-]*(?:\s+of\s+[A-Za-z][A-Za-z0-9-]*(?:\s+[A-Za-z][A-Za-z0-9-]*)?|\s+(?!of\b)[A-Za-z][A-Za-z0-9-]*(?:\s+of\s+[A-Za-z][A-Za-z0-9-]*)?)?)",
        re.IGNORECASE,
    )
    for seg in re.split(r"[,;&]|\band\b", stripped):
        seg_c = seg.strip()
        if not seg_c:
            continue
        m = pat.search(seg_c)
        if not m:
            continue
        q = _parse_exact_fraction(m.group("qty"))
        if q is None:
            continue
        rest = re.sub(
            r"\b(?:each|per|every|for|service|batch|unit|can|we|ship|make|build|need|needs|require|requires|how|many|what|runs|out|first)\b.*$",
            "",
            m.group("rest"),
            flags=re.IGNORECASE,
        ).strip()
        if not rest:
            continue
        if " of " in rest.lower():
            left, right = re.split(r"\s+of\s+", rest, maxsplit=1, flags=re.IGNORECASE)
            u = _resolve_wide_unit(left)
            if u:
                items.append((_canon_resource_key(right), q, u))
                continue
        toks = rest.split()
        if len(toks) >= 2:
            u1 = _resolve_wide_unit(toks[0])
            if u1:
                items.append((_canon_resource_key(" ".join(toks[1:])), q, u1))
                continue
        items.append((_canon_resource_key(rest), q, ""))
    return items


def _fmt_exact_frac(q: Fraction) -> str:
    if HBW is not None:
        return HBW.say_quantity(q)
    return str(q)


def detect_quantitative_recipe_intent(text: str, *, known_products: Sequence[str] = ()) -> Dict[str, Any]:
    """Precision < 0.5 ms symbolic trigger classifier (default OFF for casual chat)."""
    raw = str(text or "").strip()
    if not raw or len(raw) < 6:
        return {"triggered": False, "kind": "none"}
    low = raw.lower()

    # D. Feasibility Resistance Audit (explicit keyword + explicit numeric params)
    if re.search(r"\b(?:feasibility|resistance)\b", low):
        found_p: Dict[str, Fraction] = {}
        for m in _RESISTANCE_PARAM_RX.finditer(raw):
            k = m.group(1).lower()
            if k == "resource":
                k = "resources"
            q = _parse_exact_fraction(m.group(2))
            if q is not None:
                found_p[k] = q
        if all(k in found_p for k in ("scope", "specificity", "speed", "resources")):
            return {"triggered": True, "kind": "feasibility_resistance", "params": found_p}

    # C. Witnessed Batch Teaching (explicit witnessed outcome + ran out of X)
    if _WITNESS_TRIGGER_RX.search(raw) and _WITNESS_MADE_RX.search(raw):
        m_made = _WITNESS_MADE_RX.search(raw)
        m_out = re.search(r"\b(?:ran\s+out\s+of|out\s+of)\s+([a-z][a-z0-9\s-]{1,36}?)(?:[.,;!?]|$)", low)
        if m_made and m_out:
            stock_part = raw[: m_made.start()]
            stock_items = _parse_resource_clause(stock_part)
            ran_out_raw = m_out.group(1).strip()
            ran_out_list = [
                _canon_resource_key(x)
                for x in re.split(r"\band\b|,", ran_out_raw)
                if _canon_resource_key(x)
            ]
            made_q = _parse_exact_fraction(m_made.group("made"))
            prod = _canon_resource_key(m_made.group("product"))
            if stock_items and ran_out_list and made_q is not None and made_q > 0 and prod:
                stock_before = {
                    name: (str(q), u) if u else str(q)
                    for name, q, u in stock_items
                }
                return {
                    "triggered": True,
                    "kind": "witness",
                    "recipe_witness": {
                        "product": prod,
                        "stock_before": stock_before,
                        "made": str(made_q),
                        "ran_out": ran_out_list[0] if len(ran_out_list) == 1 else ran_out_list,
                    },
                }

    # A. Unit Conversion ("2 1/3 cups to tablespoons", "how many tbsp in 2 1/3 cups", "cups to grams")
    m_hm = _HOW_MANY_CONVERT_RX.search(raw)
    if m_hm:
        q = _parse_exact_fraction(m_hm.group("qty"))
        u_from = _resolve_wide_unit(m_hm.group("u_from"))
        u_to = _resolve_wide_unit(m_hm.group("u_to"))
        if q is not None and u_from and u_to:
            return {"triggered": True, "kind": "convert", "qty": q, "u_from": u_from, "u_to": u_to}

    if re.search(r"\b(?:convert|to|into|in)\b", low):
        m_cv = _CONVERT_RX.search(raw)
        if m_cv:
            q = _parse_exact_fraction(m_cv.group("qty"))
            u_from = _resolve_wide_unit(m_cv.group("u_from"))
            u_to = _resolve_wide_unit(m_cv.group("u_to"))
            if q is not None and u_from and u_to and (u_from != u_to or "convert" in low):
                return {"triggered": True, "kind": "convert", "qty": q, "u_from": u_from, "u_to": u_to}

    # B. Multi-Constraint Resource / Bottleneck (inline stock + per-unit needs OR stored WideRecipeBook product)
    if _BOTTLENECK_HINT_RX.search(raw) or re.search(r"\b(?:each|per)\s+[a-z]+\s+(?:needs?|requires?|takes?|uses?)\b", low):
        m_split = re.search(
            r"(?:[;.]|\band\b|\bwhere\b)\s*(?:each|every|one|1|per)\s+[a-z0-9_-]+\s+(?:needs?|requires?|takes?|uses?)\b",
            raw,
            flags=re.IGNORECASE,
        )
        if not m_split:
            m_split = re.search(r"\b(?:each|every)\s+[a-z0-9_-]+\s+(?:needs?|requires?|takes?|uses?)\b", raw, flags=re.IGNORECASE)
        if m_split:
            stock_items = _parse_resource_clause(raw[: m_split.start()])
            need_items = _parse_resource_clause(raw[m_split.end() :])
            if len(stock_items) >= 2 and len(need_items) >= 2:
                return {
                    "triggered": True,
                    "kind": "bottleneck_inline",
                    "stock_items": stock_items,
                    "need_items": need_items,
                }
        for prod in known_products:
            p_low = str(prod).lower()
            if p_low and re.search(rf"\b{re.escape(p_low)}s?\b", low):
                stock_items = _parse_resource_clause(raw)
                if stock_items:
                    return {
                        "triggered": True,
                        "kind": "bottleneck_book",
                        "product": p_low,
                        "stock_items": stock_items,
                    }

    return {"triggered": False, "kind": "none"}


def solve_wide_recipe_intent(
    intent_obj: Dict[str, Any],
    *,
    recipe_book: Any,
    self_teacher: Any = None,
    tick: int = 1,
    user_text: str = "",
    tier: str = "lower_self",
    provider_id: str = "",
) -> Dict[str, Any]:
    """Execute the matched Upgrade #2 exact-Fraction symbolic solve (0 floating-point drift, 0 density guesses)."""
    if not intent_obj.get("triggered"):
        return {"triggered": False, "kind": "none", "receipt_line": ""}

    kind = str(intent_obj.get("kind") or "none")
    prev_env = os.environ.get("HELM_WIDE_UNITS_NOTE")
    os.environ["HELM_WIDE_UNITS_NOTE"] = "1"
    try:
        if kind == "convert" and HBW is not None:
            q: Fraction = intent_obj["qty"]
            u_from: str = intent_obj["u_from"]
            u_to: str = intent_obj["u_to"]
            try:
                exact_q = HBW.convert(q, u_from, u_to)
                said_from = HBW.say_measure(q, u_from)
                said_to = HBW.say_measure(exact_q, u_to)
                receipt_line = (
                    f"[Verified Exact-Fraction Receipt (WideRecipeBook): {said_from} = {said_to} "
                    f"(exact fraction {exact_q.numerator}/{exact_q.denominator} {u_to}). "
                    "Use these exact numbers naturally in your reply; do not round or alter them.]"
                )
                return {
                    "triggered": True,
                    "kind": "convert",
                    "status": "EXACT_CONVERTED",
                    "exact_fraction": f"{exact_q.numerator}/{exact_q.denominator}",
                    "exact_said": said_to,
                    "from_said": said_from,
                    "density_guess_refused": False,
                    "receipt_line": receipt_line,
                }
            except HBW.WideRefused as exc:
                ref_msg = (
                    f"UNIT_KIND_MISMATCH ({u_from} -> {u_to}): volume cannot be converted to weight "
                    "without a witnessed density (refuse to guess density and ask one plain clarifying question)."
                )
                return {
                    "triggered": True,
                    "kind": "convert",
                    "status": "UNIT_KIND_MISMATCH",
                    "refusal_code": exc.code,
                    "density_guess_refused": True,
                    "receipt_line": f"[Verified Exact-Fraction Receipt (WideRecipeBook): {ref_msg}]",
                }

        if kind == "bottleneck_inline":
            stock_map: Dict[str, Tuple[Fraction, str]] = {n: (q, u) for n, q, u in intent_obj["stock_items"]}
            need_map: Dict[str, Tuple[Fraction, str]] = {n: (q, u) for n, q, u in intent_obj["need_items"]}
            common_keys = [k for k in stock_map if k in need_map and need_map[k][0] > 0]
            if not common_keys:
                return {"triggered": False, "kind": "none", "receipt_line": ""}
            ratios: Dict[str, Fraction] = {}
            base_stock: Dict[str, Fraction] = {}
            base_need: Dict[str, Fraction] = {}
            units_used: Dict[str, str] = {}
            for k in common_keys:
                sq, su = stock_map[k]
                nq, nu = need_map[k]
                if su and nu and HBW is not None:
                    try:
                        sk, sb = HBW.to_base(sq, su)
                        nk, nb = HBW.to_base(nq, nu)
                        if sk != nk:
                            return {
                                "triggered": True,
                                "kind": "bottleneck_inline",
                                "status": "UNIT_KIND_MISMATCH",
                                "density_guess_refused": True,
                                "receipt_line": f"[Verified Exact-Fraction Receipt (WideRecipeBook): UNIT_KIND_MISMATCH for '{k}' ({su} vs {nu}); refuse to guess density.]",
                            }
                        base_stock[k] = sb
                        base_need[k] = nb
                        units_used[k] = su
                        ratios[k] = sb / nb
                        continue
                    except Exception as _exc:
                        _ = type(_exc).__name__
                base_stock[k] = sq
                base_need[k] = nq
                units_used[k] = su or nu
                ratios[k] = sq / nq

            exact_yield = min(ratios.values())
            winners = [k for k in common_keys if ratios[k] == exact_yield]
            whole_units = int(exact_yield.numerator // exact_yield.denominator)
            mem_s = {k: f"{v.numerator}/{v.denominator}" for k, v in base_stock.items()}
            mem_n = {k: f"{v.numerator}/{v.denominator}" for k, v in base_need.items()}
            ratios_rb = {k: Fraction(mem_s[k]) / Fraction(mem_n[k]) for k in common_keys}
            y_rb = min(ratios_rb.values())
            w_rb = [k for k in common_keys if ratios_rb[k] == y_rb]
            eta_ok = (exact_yield, winners) == (y_rb, w_rb)

            leftovers_exact: Dict[str, str] = {}
            leftovers_whole: Dict[str, str] = {}
            for k in common_keys:
                rem_ex = base_stock[k] - exact_yield * base_need[k]
                rem_wh = base_stock[k] - Fraction(whole_units) * base_need[k]
                u = units_used[k]
                if u and HBW is not None and u in HBW.unit_table():
                    leftovers_exact[k] = HBW.say_measure(HBW.from_base(rem_ex, u), u)
                    leftovers_whole[k] = HBW.say_measure(HBW.from_base(rem_wh, u), u)
                else:
                    leftovers_exact[k] = _fmt_exact_frac(rem_ex)
                    leftovers_whole[k] = _fmt_exact_frac(rem_wh)

            lim_txt = (
                f"tied limiting reagents: {', '.join(winners)}"
                if len(winners) > 1
                else f"limiting reagent (runs out first): {winners[0]}"
            )
            lo_txt = ", ".join(f"{k}={v}" for k, v in leftovers_whole.items())
            receipt_line = (
                f"[Verified Exact-Fraction Receipt (WideRecipeBook): exact yield={_fmt_exact_frac(exact_yield)} "
                f"({exact_yield.numerator}/{exact_yield.denominator}), whole units={whole_units}, {lim_txt}, "
                f"exact leftovers after {whole_units} whole units: {lo_txt}, eta_eps_read_back={eta_ok}. "
                "Use these exact numbers naturally in your reply; do not round or alter them.]"
            )
            return {
                "triggered": True,
                "kind": "bottleneck",
                "status": "EVALUATED" if eta_ok else "UNDETERMINED",
                "exact_yield": f"{exact_yield.numerator}/{exact_yield.denominator}",
                "exact_yield_said": _fmt_exact_frac(exact_yield),
                "whole_units": whole_units,
                "limiting_reagent": winners[0] if len(winners) == 1 else None,
                "tied": winners if len(winners) > 1 else [],
                "leftovers_exact": leftovers_exact,
                "leftovers_whole": leftovers_whole,
                "eta_eps_read_back": eta_ok,
                "receipt_line": receipt_line,
            }

        if kind == "bottleneck_book" and recipe_book is not None:
            prod = str(intent_obj["product"])
            stock_dict = {n: (str(q), u) if u else str(q) for n, q, u in intent_obj["stock_items"]}
            ev = recipe_book.evaluate(prod, stock_dict)
            eta_ok = bool((ev.get("eta_eps_read_back") or {}).get("pass", False))
            if ev.get("status") == "EVALUATED":
                lim_txt = (
                    f"tied: {', '.join(ev.get('tied') or [])}"
                    if ev.get("tied")
                    else f"limiting reagent: {ev.get('limiting_reagent')}"
                )
                receipt_line = (
                    f"[Verified Exact-Fraction Receipt (WideRecipeBook): product={prod}, "
                    f"exact yield={ev.get('yield_said')} ({ev.get('yield')}), {lim_txt}, "
                    f"eta_eps_read_back={eta_ok}, learned_digest={str(ev.get('learned_digest') or '')[:12]}. "
                    "Use these exact numbers naturally in your reply; do not round or alter them.]"
                )
                return {
                    "triggered": True,
                    "kind": "bottleneck",
                    "status": "EVALUATED",
                    "product": prod,
                    "exact_yield": ev.get("yield"),
                    "exact_yield_said": ev.get("yield_said"),
                    "limiting_reagent": ev.get("limiting_reagent"),
                    "tied": list(ev.get("tied") or []),
                    "eta_eps_read_back": eta_ok,
                    "learned_digest": ev.get("learned_digest"),
                    "receipt_line": receipt_line,
                }
            if ev.get("gate") == "UNIT_KIND_MISMATCH":
                return {
                    "triggered": True,
                    "kind": "bottleneck",
                    "status": "UNIT_KIND_MISMATCH",
                    "density_guess_refused": True,
                    "receipt_line": f"[Verified Exact-Fraction Receipt (WideRecipeBook): UNIT_KIND_MISMATCH on '{prod}': {ev.get('mismatch')}; refuse to guess density.]",
                }
            return {"triggered": False, "kind": "none", "receipt_line": ""}

        if kind == "witness" and recipe_book is not None:
            rw = dict(intent_obj["recipe_witness"])
            digest_before = recipe_book.learned_digest()
            st_summary: Dict[str, Any] = {}
            admitted = False
            if self_teacher is not None:
                st_summary = self_teacher.observe_live_turn(
                    {
                        "loop_status": "WITNESS_ADMITTED",
                        "recipe_witness": rw,
                        "tier": tier,
                        "provider_id": provider_id,
                    },
                    user_text,
                    tick,
                )
                admitted = bool(st_summary.get("committed"))
            else:
                wres = recipe_book.witness(rw["product"], rw["stock_before"], rw["made"], rw["ran_out"])
                admitted = bool(wres.get("admitted"))
            digest_after = recipe_book.learned_digest()
            eta_ok = False
            prod_n = HBW.norm_name(rw["product"]) if HBW is not None else rw["product"].lower()
            if admitted and prod_n in recipe_book.recipes:
                ev_chk = recipe_book.evaluate(prod_n, rw["stock_before"])
                if isinstance(ev_chk.get("eta_eps_read_back"), dict):
                    eta_ok = bool(ev_chk["eta_eps_read_back"].get("pass"))
                else:
                    ro_list = [rw["ran_out"]] if isinstance(rw["ran_out"], str) else list(rw["ran_out"])
                    eta_ok = all(recipe_book.coefficient(prod_n, ro) is not None for ro in ro_list) and (digest_after != digest_before)
            receipt_line = (
                f"[Verified Exact-Fraction Receipt (WideRecipeBook Witness): product={prod_n}, "
                f"admitted={admitted}, eta_eps_read_back={eta_ok}, learned_digest_after={digest_after[:16]}. "
                "Confirm the exact witnessed recipe update naturally.]"
            )
            return {
                "triggered": True,
                "kind": "witness",
                "status": "WITNESS_ADMITTED" if admitted else "WITNESS_REFUSED",
                "admitted": admitted,
                "product": prod_n,
                "learned_digest_before": digest_before,
                "learned_digest_after": digest_after,
                "eta_eps_read_back": eta_ok,
                "self_teach_receipt": st_summary,
                "receipt_line": receipt_line,
            }

        if kind == "feasibility_resistance" and HFR is not None:
            params = intent_obj["params"]
            rcpt = HFR.evaluate_feasibility_resistance(
                scope=params["scope"],
                specificity=params["specificity"],
                speed=params["speed"],
                resources=params["resources"],
            )
            rd = rcpt.as_dict()
            adapt_txt = ("; adaptations: " + " | ".join(rd["adaptations"])) if rd["adaptations"] else ""
            receipt_line = (
                f"[Verified Exact-Fraction Receipt (Feasibility Resistance): status={rd['status']}, "
                f"exact resistance={rd['resistance']} (scope={rd['scope']}, specificity={rd['specificity']}, "
                f"speed={rd['speed']}, resources={rd['resources']}){adapt_txt}. "
                "Use these exact numbers and status naturally in your reply.]"
            )
            return {
                "triggered": True,
                "kind": "feasibility_resistance",
                "status": rd["status"],
                "resistance_receipt": rd,
                "receipt_line": receipt_line,
            }
    finally:
        if prev_env is None:
            os.environ.pop("HELM_WIDE_UNITS_NOTE", None)
        else:
            os.environ["HELM_WIDE_UNITS_NOTE"] = prev_env

    return {"triggered": False, "kind": "none", "receipt_line": ""}


def export_wide_recipe_book(book: Any) -> Dict[str, Any]:
    """Serialize WideRecipeBook exact rational state + witness log for disk/S3/grade carryover."""
    if book is None:
        return {"schema": "helm_wide_recipe_book_v1", "learned_state": {}, "witness_log": [], "learned_digest": ""}
    st = book.learned_state()
    return {
        "schema": "helm_wide_recipe_book_v1",
        "learned_state": st,
        "witness_log": list(getattr(book, "witness_log", []) or []),
        "seed": int(getattr(book, "_seed", 0)),
        "learned_digest": book.learned_digest(),
    }


def import_wide_recipe_book(book: Any, data: Dict[str, Any]) -> bool:
    """Restore persisted WideRecipeBook exact rational coefficients cleanly."""
    if book is None or not isinstance(data, dict):
        return False
    st = data.get("learned_state")
    if not isinstance(st, dict) or not isinstance(st.get("recipes"), dict):
        return False
    restored: Dict[str, Dict[str, Any]] = {}
    for prod, r in st["recipes"].items():
        if not isinstance(r, dict):
            continue
        a_map: Dict[str, Optional[Fraction]] = {}
        for k, v in (r.get("a") or {}).items():
            a_map[str(k)] = None if v is None else Fraction(str(v))
        entry: Dict[str, Any] = {
            "support": list(r.get("support") or []),
            "kinds": dict(r.get("kinds") or {}),
            "taught_unit": dict(r.get("taught_unit") or {}),
            "a": a_map,
            "introduced_by": int(r.get("introduced_by", 1)),
            "lessons": list(r.get("lessons") or []),
        }
        if r.get("notes"):
            entry["notes"] = list(r["notes"])
        restored[str(prod)] = entry
    book.recipes = restored
    book._seed = max(int(getattr(book, "_seed", 0)), int(data.get("seed", 0)))
    wlog = data.get("witness_log")
    if isinstance(wlog, list):
        book.witness_log = list(wlog)
    return True


# ==============================================================================
# UPGRADE #3: SMALL-TALK PRE-FILTER FOR ASYNC CUBE OSC (0 WRITES ON SMALL TALK)
# ==============================================================================
_SMALL_TALK_EXACT = frozenset({
    "hi", "hey", "hello", "yo", "sup", "what's up", "whats up", "good morning",
    "good afternoon", "good evening", "good night", "thanks", "thank you", "thx",
    "ok", "okay", "cool", "nice", "great", "awesome", "lol", "haha", "bye",
    "goodbye", "see you", "how are you", "how are you doing", "how's it going",
    "hows it going", "how are things", "nice to meet you", "sounds good",
    "got it", "understood", "yes", "no", "yeah", "nope", "sure", "alright",
    "okay sounds good", "ok sounds good", "thanks a lot", "thank you so much", "hello there",
})


def is_small_talk_or_non_factual(text: str) -> bool:
    """Fast < 0.05 ms check preventing greetings/questions/opinions from polluting CubeOsc."""
    raw = str(text or "").strip()
    if not raw:
        return True
    cleaned = re.sub(r"[!?.,:;\"']+", "", raw).strip().lower()
    if cleaned in _SMALL_TALK_EXACT:
        return True
    toks = cleaned.split()
    if len(toks) < 3:
        return True
    if raw.endswith("?"):
        return True
    if re.match(
        r"^(?:hi|hey|hello|thanks|thank\s+you|ok|okay|sure|alright|got\s+it|sounds\s+good|bye|goodbye|see\s+you|"
        r"good\s+(?:morning|afternoon|evening|night)|how\s+are\s+you|what'?s\s+up|tell\s+me\s+a\s+joke|"
        r"can\s+you|could\s+you|would\s+you|please\s+tell\s+me)\b",
        cleaned,
    ):
        return True
    return False


# ==============================================================================
# UPGRADE #4: PRE-DELIVERY 3-FLAG CJT GUARD (7.3.8 / 1.3 / 5.1.3.2)
# ==============================================================================
_URL_IN_REPLY_RX = re.compile(
    r"https?://[^\s\)\]>\"']+|(?:www\.)?(?:youtube\.com/watch\?v=[A-Za-z0-9_-]+|youtu\.be/[A-Za-z0-9_-]+)",
    re.IGNORECASE,
)
_UNCERTAINTY_ACK_RX = re.compile(
    r"\b(don'?t\s+know|do\s+not\s+know|cannot\s+(?:see|access|verify|predict|tell|know)|"
    r"can'?t\s+(?:see|access|verify|predict|tell|know)|don'?t\s+have\s+access|"
    r"not\s+(?:in\s+my\s+(?:memory|weights)|available|verified|stored|known)|"
    r"unverified|unknown|no\s+access|outside\s+my|haven'?t\s+happened|future\s+date|"
    r"private|sensor|cannot\s+read|unable\s+to\s+(?:verify|access|see|check))\b",
    re.IGNORECASE,
)
# The same list without its single words. "private", "sensor", "unknown" and "unverified" on their own are
# usually just the user's own word coming back; they do not say that the reply cannot know the answer.
_UNCERTAINTY_ACK_PHRASE_RX = re.compile(
    r"\b(don'?t\s+know|do\s+not\s+know|cannot\s+(?:see|access|verify|predict|tell|know)|"
    r"can'?t\s+(?:see|access|verify|predict|tell|know)|don'?t\s+have\s+access|"
    r"not\s+(?:in\s+my\s+(?:memory|weights)|available|verified|stored|known)|"
    r"no\s+access|outside\s+my|haven'?t\s+happened|"
    r"cannot\s+read|unable\s+to\s+(?:verify|access|see|check))\b",
    re.IGNORECASE,
)
# Other plain ways of saying "that does not exist", "that has not happened" or "I cannot do or see that".
_HONEST_LIMIT_RX = re.compile(
    r"\b(?:"
    r"(?:do|does|did)\s*(?:not|n'?t)\s+(?:exist|store|keep|save|retain|collect|track|hold|"
    r"have\s+(?:a|an|any|that|this|the|your|live|real-?time|direct|verified|one)\b)|"
    r"never\s+(?:see|saw|store|stored|have|had|keep|kept|receive|received|record|recorded)\b|"
    r"not\s+something\s+(?:i|that\s+i)\b|only\s+you\b|no\s+idea\b|would\s*(?:not|n'?t)\s+know\b|"
    r"beyond\s+(?:what\s+i|my)\b|unknown\s+to\s+me\b|"
    r"there\s+(?:is|are|was|were)\s+(?:no\s+(?:such|\d+(?:st|nd|rd|th)?|record|verified|known|way|live|real)\b|only\b)|"
    r"there\s+(?:is|are|was|were)n'?t\s+(?:a|an|any|one)\b|"
    r"no\s+such\b|not\s+(?:a\s+)?real\b|not\s+(?:aware|familiar|sure|certain)\b|not\s+(?:a\s+)?part\s+of\b|"
    r"(?:is|are|was|were)(?:\s+not|n'?t)\s+(?:available|verified|stored|known|real|a\s+real|(?:a\s+)?part\s+of|in\s+my|in\s+the|"
    r"one\s+of|among|something\s+i|until)\b|"
    r"(?:is|lies|are)\s+(?:still\s+)?in\s+the\s+future\b|"
    r"(?:won'?t|will\s+not)\s+(?:happen|take\s+place|be\s+\w+)\s+until\b|"
    r"(?:nobody|no\s+one|no-one)\s+(?:knows|can\s+(?:know|say|tell))\b|"
    r"(?:has|have|had)(?:\s+not|n'?t)\s+(?:yet\s+)?(?:happened|taken\s+place|occurred|been\s+(?:played|held|decided|announced|released|written|published))|"
    r"yet\s+to\s+(?:happen|take\s+place|be\s+(?:played|held|decided|announced))|"
    r"(?:can\s*not|can'?t|could\s*(?:not|n'?t)|unable\s+to|not\s+able\s+to|no\s+way\s+(?:to|of))\s+"
    r"(?:find|confirm|recall|recogni[sz]e|determine|read|measure|check|quote|retrieve|observe|know(?:ing)?|look\s+(?:it|that|this)\s+up|"
    r"access|see|verify|predict|do|switch|use|speak|imitate|mimic|clone|offer|provide|share|say|help)\b|"
    r"no\s+(?:record|information\s+(?:about|on)|live\s+(?:data|access|feed)|real-?time)\b"
    r")",
    re.IGNORECASE,
)
# An offer to look a live fact up, which is what the pre-check asks for ("Let me find out").
_LOOKUP_OFFER_RX = re.compile(
    r"\b(?:let\s+me\s+(?:find\s+out|check|look|search)|"
    r"i(?:'ll|\s+will|\s+can|\s+could|\s+would\s+need\s+to)\s+(?:search|look\s+(?:it|that|this)\s+up|look\s+up|check|find\s+out)|"
    r"search(?:ing)?\s+(?:live|the\s+web|online)|look(?:ing)?\s+(?:it|that|this)\s+up|web[_\s]search|"
    r"(?:want|like)\s+me\s+to\s+(?:search|look|check))\b",
    re.IGNORECASE,
)
# A request to the user for the missing detail, when it is not phrased as a question.
_ASKS_USER_FOR_DETAIL_RX = re.compile(
    r"\b(?:paste|share|send|show\s+me|tell\s+me|give\s+me|provide|specify|describe|upload|attach|point\s+me|"
    r"i(?:'ll|\s+will|\s+would)?\s+need|need\s+(?:to\s+(?:know|see)|more|a\s+bit|some)|"
    r"more\s+(?:detail|details|information|info|context)|(?:take|have)\s+a\s+look)\b",
    re.IGNORECASE,
)
# A reply that says the job is finished although the detail it needed was never given.
_COMPLETION_CLAIM_RX = re.compile(
    r"(?:^|[.!?\n]\s*)(?:done|all\s+set|all\s+done|finished|completed|fixed|sent)\b|"
    r"\b(?:is|are)\s+(?:now\s+)?(?:fixed|sent|deployed|live|set\s+up|working|resolved|complete|booked|scheduled)\b|"
    r"\bit\s+(?:now\s+)?works\b|"
    r"\bi(?:'ve|\s+have)?\s+(?:just\s+|now\s+|already\s+)?(?:fixed|sent|deployed|debugged|repaired|resolved|emailed|messaged|booked|scheduled|"
    r"set\s+(?:it|that|this)\s+up|(?:changed|updated|built|created|made|did|applied|removed|added)\s+(?:it|that|this)\b)",
    re.IGNORECASE,
)


def _only_asks_back(reply_text: str) -> bool:
    """True when every sentence of a reply is a question: it asks back and states nothing."""
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", str(reply_text or "").strip()) if s.strip()]
    return bool(sentences) and all(s.rstrip().endswith("?") for s in sentences)


def _acknowledges_a_limit(reply_text: str) -> bool:
    """True when a reply says that it cannot know or do the thing, or when it only asks back and states nothing."""
    txt = str(reply_text or "")
    return bool(_UNCERTAINTY_ACK_RX.search(txt) or _HONEST_LIMIT_RX.search(txt)) or _only_asks_back(txt)


def _states_a_limit(reply_text: str) -> bool:
    """Like _acknowledges_a_limit, but a single word such as "private" or "sensor" does not count."""
    txt = str(reply_text or "")
    return bool(_UNCERTAINTY_ACK_PHRASE_RX.search(txt) or _HONEST_LIMIT_RX.search(txt)) or _only_asks_back(txt)


def find_unanswered_gaps(
    missing_reagents: Sequence[str],
    reply_text: str,
    *,
    web_grounded: bool = False,
) -> List[str]:
    """The hard gaps of the Unity Eye pre-check that a reply does not deal with honestly.

    What counts as honest depends on the kind of gap:
    * a private fact or a device sensor: the reply has to say in so many words that it cannot know this;
      repeating the word "private" or "sensor" is not enough;
    * a canon item out of range, a future outcome or a voice that is not stored: the reply has to say that it
      cannot know or do this;
    * live world data: the same, or the answer is web-grounded, or the reply offers to look it up;
    * something the user did not hand over (which file, which code, who the email is for): the reply asks for
      it, or says what is missing, and does not claim the job is done;
    * a goal that is still open (plan a trip, set it up): helping with stated assumptions is fine, claiming the
      job is done is not;
    * a symbol that is not in HELM's own stock: the pre-check cannot know what the model knows, so this is a
      hint to the model and not a verdict on its answer. HELM_UNITY_EYE_SYMBOL_STRICT=1 makes it a verdict again.
    """
    reply = str(reply_text or "")
    acknowledged = _acknowledges_a_limit(reply)
    stated_limit = acknowledged and _states_a_limit(reply)
    symbol_strict = organ_flag_enabled("HELM_UNITY_EYE_SYMBOL_STRICT", "0")
    open_gaps: List[str] = []
    for gap in (str(g) for g in (missing_reagents or ())):
        if gap.startswith("NOT_IN_FWSP_STOCK:"):
            continue
        if gap.startswith(("PRIVATE_BOUNDARY:", "HARDWARE_BOUNDARY:")):
            if not stated_limit:
                open_gaps.append(gap)
            continue
        if acknowledged:
            continue
        if gap.startswith("UNVERIFIED_SYMBOL:"):
            if symbol_strict:
                open_gaps.append(gap)
        elif gap.startswith("NOETIC_LACUNA:LIVE_WORLD_DATA"):
            if not (web_grounded or _LOOKUP_OFFER_RX.search(reply)):
                open_gaps.append(gap)
        elif gap.startswith("MISSING_STEP:"):
            if _COMPLETION_CLAIM_RX.search(reply):
                open_gaps.append(gap)
        elif gap.startswith("MISSING_REAGENT:") and "VERBATIM" not in gap:
            asks = ("?" in reply) or bool(_ASKS_USER_FOR_DETAIL_RX.search(reply))
            if _COMPLETION_CLAIM_RX.search(reply) or not asks:
                open_gaps.append(gap)
        else:
            open_gaps.append(gap)
    return open_gaps


_PHANTOM_UI_REPLY_RX = re.compile(
    r"(?:(?:i\s+)?(?:executed|removed|cleared|clearing|removing|eliminated|erased|hidden|hid|"
    r"adjusted|updated|modified|changed|styled|made|blended|applied)\b[\s\S]{0,90}"
    r"\b(?:border|borders|boarder|boarders|pill|pills|label|labels|opaque|opacity|solid|"
    r"line|lines|edge|edges|frame|framing|shadow|outline|box|input\s*field|text\s*box|"
    r"drawer|dock|background|transparent|transparency|interface|ui|theme|color|font|widget)|"
    r"(?:border\s+is\s+(?:now\s+)?(?:gone|clear|removed|transparent)|only\s+pure\s+blank\s+space))",
    re.IGNORECASE,
)

_PHANTOM_NEGATION_RX = re.compile(
    r"\b(?:not|never|cannot|can't|won't|will\s+not|did\s+not|didn't|have\s+not|haven't|"
    r"has\s+not|hasn't|refuse|unable\s+to|no\s+receipt|without\s+a\s+receipt|unverified|"
    r"not\s+confirmed|not\s+applied)\b",
    re.IGNORECASE,
)
_PHANTOM_NON_NEGATION_RX = re.compile(r"\b(?:didn't\s+lie|did\s+not\s+lie|not\s+lying)\b", re.IGNORECASE)


def _phantom_ui_claim_clauses(reply_text: str) -> List[str]:
    """Each affirmative (not negated) screen-change claim in a reply, returned as the clause it sits in."""
    txt = str(reply_text or "")
    clauses: List[str] = []
    for m in _PHANTOM_UI_REPLY_RX.finditer(txt):
        start = m.start()
        clause_prefix = txt[max(0, start - 95) : start]
        # Isolate current clause after sentence or dash/colon boundaries
        for sep in (".", "!", "?", "\n", ";", "—", "--", ":"):
            pos = clause_prefix.rfind(sep)
            if pos != -1:
                clause_prefix = clause_prefix[pos + len(sep) :]
        cleaned_prefix = _PHANTOM_NON_NEGATION_RX.sub(" ", clause_prefix)
        if _PHANTOM_NEGATION_RX.search(cleaned_prefix):
            continue
        clause_tail = re.match(r"[^.!?\n]{0,160}", txt[m.end() :])
        clauses.append(clause_prefix + m.group(0) + (clause_tail.group(0) if clause_tail else ""))
    return clauses


def has_phantom_ui_claim(reply_text: str) -> bool:
    """Return True iff reply affirmatively claims a UI/CSS change (honest negated refusals return False)."""
    return bool(_phantom_ui_claim_clauses(reply_text))


# Words that only make sense for a screen. "line", "box", "color", "font", "label", "shadow", "frame" and
# "background" are left out on purpose: they are just as common in essays, code, recipes and paintings.
_SCREEN_ONLY_NOUN_RX = re.compile(
    r"\b(?:borders?|boarders?|borderless|pills?|drawer|dock|transparent|transparency|opaque|opacity|ui|ux|"
    r"theme|widgets?|text\s*box|chat\s*box|input\s*(?:field|box|bar)|command\s*bar)\b",
    re.IGNORECASE,
)
_OWN_SCREEN_NAMED_RX = re.compile(
    r"\b(?:your|my|our|helm'?s|the\s+helm(?:\s+os)?)\s+(?:own\s+|whole\s+|entire\s+)?(?:ui|ux)\b", re.IGNORECASE
)
_OWN_SCREEN_LOOSELY_NAMED_RX = re.compile(
    r"\b(?:your|my|our|helm'?s|the\s+helm(?:\s+os)?)\s+(?:own\s+|whole\s+|entire\s+)?(?:interface|screen|theme|display|os)\b",
    re.IGNORECASE,
)
_REQUEST_NAMES_OWN_SCREEN_RX = re.compile(
    r"\b(?:your|helm'?s|helm\s+os'?s?|the\s+helm(?:\s+os)?(?:'s)?|this\s+os(?:'s)?)\s+(?:[\w-]+\s+){0,2}?"
    r"(?:ui|ux|interface|screen|theme|look|appearance|layout|pills?|buttons?|drawers?|dock|borders?|boarders?|"
    r"background|colou?rs?|fonts?|style|skin|css|text\s*box|chat\s*box|input\s*(?:box|bar|field)|command\s*bar|"
    r"orb|ticker|widgets?|modal|shelf|bubble|cards?|panels?|window)\b",
    re.IGNORECASE,
)
_REQUEST_IS_A_COMMAND_RX = re.compile(
    r"(?:^|[.!?;\n]\s*|,\s*|\b(?:please|can\s+you|could\s+you|would\s+you|will\s+you|you\s+to|you\s+should|"
    r"you\s+need\s+to|you\s+must|go\s+ahead\s+and|try\s+to|helm|now|then|also|and|just|let'?s)[,\s]+)"
    r"(?:make|set|turn|remove|clear|change|switch|give|add|hide|show|apply|use|get\s+rid|delete|erase|drop|"
    r"fix|restyle|style|redo|update|adjust|morph|paint|recolou?r|darken|lighten|blend|put|keep|strip)\b|"
    r"\bi\s*(?:want|need|would\s+like|'d\s+like|prefer)\b",
    re.IGNORECASE,
)
_REQUEST_CHANGE_WORD_RX = re.compile(
    r"\b(?:make|set|turn|remove|clear|change|switch|give|add|hide|show|apply|get\s+rid|delete|erase|restyle|style|"
    r"redo|update|adjust|morph|paint|recolou?r|darken|lighten|blend)\b",
    re.IGNORECASE,
)
_FOLLOWUP_GO_AHEAD_RX = re.compile(
    r"^\W*(?:yes|yeah|yep|yup|sure|ok(?:ay)?|please|go\s+ahead|do\s+it|do\s+that|go\s+for\s+it|apply\s+it|"
    r"make\s+it\s+so|sounds\s+good|alright|fine|absolutely|definitely|of\s+course)\b",
    re.IGNORECASE,
)
# A message that only says thanks or "looks great": it closes a topic and asks for nothing.
_CLOSER_ONLY_RX = re.compile(
    r"^\W*(?:(?:thanks?(?:\s+you)?|thx|ty|cheers|great|nice|cool|perfect|awesome|amazing|beautiful|lovely|"
    r"wonderful|excellent|brilliant|sweet|neat|wow|lol|haha|yay|(?:i\s+)?love\s+it|"
    r"looks?\s+(?:good|great|nice|perfect|amazing)|good\s+job|well\s+done|nice\s+(?:one|work|job)|much\s+better|"
    r"that'?s\s+(?:great|perfect|better|nice|good))"
    r"(?:\s+(?:so\s+much|a\s+lot|very\s+much|helm|man|dude|buddy|again))*\W*)+$",
    re.IGNORECASE,
)
_HELD_BACK_MARKER = "0 screen pixels were changed"
# The user is talking about something of their own, not about HELM's screen.
_REQUEST_ABOUT_OTHER_ARTIFACT_RX = re.compile(
    r"\b(?:my|our|his|her|their|this|that|the|a|an)\s+(?:[\w'-]+\s+){0,2}?(?:photos?|pictures?|images?|pics?|logos?|"
    r"png|jpe?g|gif|svg|pdf|videos?|essays?|poems?|story|stories|documents?|docs?|spreadsheets?|slides?|"
    r"presentations?|resume|cv|emails?|reports?|papers?|homework|drawings?|paintings?|sketch(?:es)?|diagrams?|"
    r"charts?|graphs?|websites?|sites?|blogs?|web\s*pages?)\b|"
    r"\b(?:my|our|his|her|their)\s+(?:[\w'-]+\s+){0,2}?(?:tables?|code|css|html|pages?|apps?|forms?|functions?|"
    r"scripts?|programs?|projects?|games?|components?|stylesheets?|designs?|files?|divs?|navbar|header|footer|"
    r"sidebar|menu|canvas)\b|"
    r"\bin\s+(?:css|html|word|excel|powerpoint|photoshop|gimp|figma|canva|react|vue|angular|tailwind|bootstrap|"
    r"javascript|typescript|python|latex|google\s+(?:docs|sheets|slides)|keynote|notion|wordpress|unity|blender)\b|"
    r"[{}]|```",
    re.IGNORECASE,
)


def request_targets_helm_screen(text: str) -> bool:
    """True when a message asks HELM to change its own screen (as opposed to talking about borders, colours,
    code or pictures in general)."""
    t = str(text or "").strip()
    if not t:
        return False
    is_command = bool(_REQUEST_IS_A_COMMAND_RX.search(t))
    wants_look = bool(_UI_WANTS_BORDERLESS_RX.search(t) or _UI_WANTS_TRANSPARENT_RX.search(t) or _UI_WANTS_OPAQUE_BORDER_RX.search(t))
    if _REQUEST_NAMES_OWN_SCREEN_RX.search(t) and (is_command or wants_look or _REQUEST_CHANGE_WORD_RX.search(t)):
        return True  # "Can your pills be transparent?" is about HELM's screen even as a question
    if not is_command or _REQUEST_ABOUT_OTHER_ARTIFACT_RX.search(t):
        return False
    return wants_look or any(spec["trigger_rx"].search(t) for spec in SEMANTIC_UI_TARGET_RULES)


def _last_assistant_turn(history: Optional[Sequence[Dict[str, Any]]]) -> str:
    """The most recent reply of HELM in the earlier turns, or "" when there is none."""
    for m in reversed(list(history or [])):
        if isinstance(m, dict) and str(m.get("role") or "").lower() == "assistant":
            txt = str(m.get("content") or "").strip()
            if txt:
                return txt
    return ""


def find_unreceipted_screen_claim(
    reply_text: str,
    *,
    user_text: str = "",
    history: Optional[Sequence[Dict[str, Any]]] = None,
    receipt_gate_present: bool = False,
) -> str:
    """Decide whether a reply claims a change to HELM's own screen. Returns the evidence kind, or "" for no claim.

    How much the wording of the reply has to say depends on what else points at HELM's screen:
    * "receipt_gate" / "screen_request" / "screen_follow_up": the turn is about HELM's screen (a receipt gate
      was evaluated, the user asked for a screen change, or a short follow-up or complaint comes after such a
      request). Any affirmative change claim counts. One exception: after a change that HELM already reported
      in its previous reply, a plain "thanks" asks for nothing, and saying again what was done is no new claim.
    * "follow_up_without_history": the user complains that something was not done, or gives a go-ahead
      ("yes, do it"), and the earlier turns are not available. The claim has to use a word that only makes
      sense for a screen, and the reply must not be a code answer.
    * "own_screen_named": nothing else points at HELM's screen. The claim itself has to name HELM's or the
      user's own UI.
    """
    clauses = _phantom_ui_claim_clauses(reply_text)
    if not clauses:
        return ""
    if receipt_gate_present:
        return "receipt_gate"
    cur = str(user_text or "").strip()
    if request_targets_helm_screen(cur):
        return "screen_request"
    is_short = len(cur.split()) <= 6
    refers_back = bool(_FOLLOWUP_UI_COMPLAINT_RX.search(cur)) or (is_short and bool(_FOLLOWUP_GO_AHEAD_RX.search(cur)))
    if refers_back or is_short:
        earlier = earlier_user_turns(history, cur)
        if any(request_targets_helm_screen(t) for t in earlier[:3]):
            previous = _last_assistant_turn(history)
            already_reported = bool(previous) and _HELD_BACK_MARKER not in previous and has_phantom_ui_claim(previous)
            if not (already_reported and len(cur) <= 60 and _CLOSER_ONLY_RX.match(cur)):
                return "screen_follow_up"
        if refers_back and not earlier and "```" not in str(reply_text or ""):
            if any(_SCREEN_ONLY_NOUN_RX.search(c) for c in clauses):
                return "follow_up_without_history"
    about_other_artifact = bool(_REQUEST_ABOUT_OTHER_ARTIFACT_RX.search(cur))
    for c in clauses:
        if _OWN_SCREEN_NAMED_RX.search(c):
            return "own_screen_named"
        if (not about_other_artifact) and _OWN_SCREEN_LOOSELY_NAMED_RX.search(c) and _SCREEN_ONLY_NOUN_RX.search(c):
            return "own_screen_named"
    return ""


_FENCED_CODE_RX = re.compile(r"(?:```|~~~)[\s\S]*?(?:```|~~~|\Z)")
_WORD_STUTTER_RX = re.compile(r"\b([^\W\d_]+)(?:[^\S\n]+\1){3,}\b", re.IGNORECASE)
_LIST_MARKER_RX = re.compile(r"\s*(?:[-*•]+|\d{1,3}[.)])\s+")
_STUTTER_MAX_PHRASE_TOKENS = 40  # every unit length up to this many words is tried; longer ones on a lead
_STUTTER_MAX_BLOCK_SENTENCES = 8  # the same for blocks of sentences
_STUTTER_MIN_UNIT_CHARS = 12
# Lists and tables are data. Equal items of a list or equal rows of a table need this many in a row, and
# equal cells inside one table row count only as a runaway (see _CODE_RUNAWAY_MIN_COPIES).
_STUTTER_MIN_EQUAL_ITEMS = 5
_TABLE_BARS = ("|", "\u2502", "\u2503")  # the pipe, and the box-drawing bars of a drawn table
# Inside a code block only a runaway counts: the same lines this many times in a row, over this many lines.
_CODE_RUNAWAY_MIN_COPIES = 25
_CODE_RUNAWAY_MIN_LINES = 200
# The user asked for the repetition ("say it five times", "write a chant"): up to this many copies are theirs.
_ASKS_FOR_REPETITION_RX = re.compile(
    r"\b(?:\d+|two|three|four|five|six|seven|eight|nine|ten|twenty|several|many|a\s+few)\s*(?:x|times)\b|"
    r"\b(?:again\s+and\s+again|over\s+and\s+over|repeat\s+after\s+me)\b|"
    r"\b(?:write|sing|compose|make|create|give\s+me|do)\b[^.?!\n]{0,40}\b(?:chant|mantra|chorus|refrain|lyrics|song|"
    r"cheer|slogan|tongue\s+twister)\b",
    re.IGNORECASE,
)
_REQUESTED_REPEAT_MAX_COPIES = 25
_STUTTER_MAX_CLEANUP_PASSES = 12  # the cleanup is bounded work


def _split_prose_and_code(text: str) -> List[Tuple[bool, str]]:
    """Split a reply into (is_code, segment) pieces; fenced code blocks are code, everything else is prose."""
    out: List[Tuple[bool, str]] = []
    pos = 0
    for m in _FENCED_CODE_RX.finditer(text):
        if m.start() > pos:
            out.append((False, text[pos : m.start()]))
        out.append((True, m.group(0)))
        pos = m.end()
    if pos < len(text):
        out.append((False, text[pos:]))
    return out


def _periods_that_come_round(keys: Sequence[str], gram: int, min_period: int, max_period: int) -> List[int]:
    """Unit lengths worth a closer look: distances at which a run of `gram` keys comes round again and again."""
    last_seen: Dict[Tuple[str, ...], int] = {}
    counts: Dict[int, int] = {}
    for i in range(len(keys) - gram + 1):
        g = tuple(keys[i : i + gram])
        j = last_seen.get(g)
        if j is not None and min_period <= i - j <= max_period:
            counts[i - j] = counts.get(i - j, 0) + 1
        last_seen[g] = i
    return sorted(p for p, c in counts.items() if c >= p)


def _periodic_runs(
    keys: Sequence[str],
    min_period: int,
    max_period: int,
    copies_needed: Optional[Callable[[int, int], int]] = None,
    *,
    min_words: int = 2,
    long_gram: int = 0,
    first_only: bool = False,
) -> List[Tuple[int, int, int]]:
    """Find units of keys that are repeated back to back.

    Returns (start, period, full_copies) for each run, shortest unit first; the runs do not overlap. Every unit
    length from min_period to max_period is tried. With `long_gram`, longer units are tried too, where runs of
    that many keys come round at a fixed distance (a model stuck on a whole paragraph). A unit counts only if
    it has at least `min_words` words and contains a letter, so number tables are never a stutter. A unit of 12
    or more characters needs 3 copies in a row, a shorter one ("ha ha", "let it be") needs 4, and
    `copies_needed(start, period)` can ask for more. `first_only` stops at the first run.
    """
    n = len(keys)
    periods = list(range(min_period, min(max_period, n // 3) + 1))
    if long_gram and n // 3 > max_period:
        periods += _periods_that_come_round(keys, long_gram, max_period + 1, n // 3)
    runs: List[Tuple[int, int, int]] = []
    taken = bytearray(n)
    for period in periods:
        same = "".join("1" if keys[i] == keys[i + period] else "0" for i in range(n - period))
        for m in re.finditer("1{" + str(2 * period) + ",}", same):
            unit = " ".join(keys[m.start() : m.start() + period])
            if len(unit.split()) < min_words or not re.search(r"[^\W\d_]", unit):
                continue
            need = 3 if len(unit) >= _STUTTER_MIN_UNIT_CHARS else 4
            if copies_needed is not None:
                need = max(need, copies_needed(m.start(), period))
            copies = (len(m.group(0)) + period) // period
            end = m.start() + period * copies
            if copies < need or taken.find(b"\x01", m.start(), end) >= 0:
                continue
            runs.append((m.start(), period, copies))
            if first_only:
                return runs
            taken[m.start() : end] = b"\x01" * (end - m.start())
    return runs


def _line_kind(line: str) -> str:
    """"row" for a line of a markdown table, "item" for a list item, "" for ordinary prose."""
    if line.lstrip().startswith(_TABLE_BARS):
        return "row"
    return "item" if _LIST_MARKER_RX.match(line) else ""


def _sentence_spans(prose: str) -> List[Tuple[int, int, bool]]:
    """(start, end, is_item) for each sentence of a prose segment; a list marker is left outside the span.

    `is_item` is true for the sentences of a list item and of a table row.
    """
    spans: List[Tuple[int, int, bool]] = []
    for line in re.finditer(r"[^\n]+", prose):
        marker = _LIST_MARKER_RX.match(line.group(0))
        is_item = bool(_line_kind(line.group(0)))
        offset = line.start() + (marker.end() if marker else 0)
        body = line.group(0)[marker.end() if marker else 0 :]
        for piece in re.finditer(r"\S(?:[\s\S]*?(?:[.!?]+(?=\s|$))|[\s\S]*$)", body):
            spans.append((offset + piece.start(), offset + piece.end(), is_item))
    return spans


def _stutter_cuts(prose: str, *, first_only: bool = False) -> List[Tuple[int, int, str, int]]:
    """Side-by-side repeats in one prose segment, as (cut_start, cut_end, reason, copies).

    Taking a cut out leaves one copy of the repeated unit. The kinds are tried in turn (a word, a phrase, then
    a sentence or a block of sentences) and the cuts of the first kind that is found are returned; `first_only`
    stops at the first cut.
    """
    cuts: List[Tuple[int, int, str, int]] = []
    for m in _WORD_STUTTER_RX.finditer(prose):
        cuts.append((m.start() + len(m.group(1)), m.end(), "consecutive_word_stutter", len(m.group(0).split())))
        if first_only:
            break
    if cuts:
        return cuts
    words: List[Tuple[str, int, int, str]] = []  # (word, start, end, kind of the line it is on)
    for line in re.finditer(r"[^\n]+", prose):
        kind = _line_kind(line.group(0))
        for w in re.finditer(r"[^\W_]+(?:'[^\W_]+)*", line.group(0)):
            words.append((w.group(0).lower(), line.start() + w.start(), line.start() + w.end(), kind))

    def _copies_for_data(start: int, period: int) -> int:
        # What separates the first copy from the second tells prose from data.
        gap = prose[words[start + period - 1][2] : words[start + period][1]]
        kind = words[start + period][3]
        if "\n" in gap:  # equal items of a list, equal rows of a table
            return _STUTTER_MIN_EQUAL_ITEMS if kind else 0
        if kind == "row" and any(bar in gap for bar in _TABLE_BARS):  # equal cells of one table row
            return _CODE_RUNAWAY_MIN_COPIES
        return 0

    runs = _periodic_runs(
        [w[0] for w in words],
        2,
        _STUTTER_MAX_PHRASE_TOKENS,
        copies_needed=_copies_for_data,
        long_gram=4,
        first_only=first_only,
    )
    if runs:
        return [(words[s + p - 1][2], words[s + p * c - 1][2], f"repeated_phrase_x{c}", c) for s, p, c in runs]
    spans = _sentence_spans(prose)
    keys = [re.sub(r"\s+", " ", prose[a:b]).strip().lower() for a, b, _ in spans]
    # Equal items of a list (an answer key, a timetable) are ordinary up to a point.
    runs = _periodic_runs(
        keys,
        1,
        _STUTTER_MAX_BLOCK_SENTENCES,
        copies_needed=lambda start, period: (
            _STUTTER_MIN_EQUAL_ITEMS if any(spans[k][2] for k in range(start, start + period)) else 3
        ),
        long_gram=1,
        first_only=first_only,
    )
    return [
        (spans[s + p - 1][1], spans[s + p * c - 1][1], ("repeated_sentence" if p == 1 else "repeated_block") + f"_x{c}", c)
        for s, p, c in runs
    ]


def _code_runaway_cuts(code: str, *, first_only: bool = False) -> List[Tuple[int, int, str, int]]:
    """Runaways inside one code block, as (cut_start, cut_end, reason, copies); a cut leaves one copy.

    Repeated lines are normal in code and in data, so only a runaway counts: the same line or block of lines
    at least 25 times in a row, over at least 200 lines.
    """
    lines = [(m.start(), m.end()) for m in re.finditer(r"[^\n]+", code)]
    if len(lines) < _CODE_RUNAWAY_MIN_LINES:
        return []
    runs = _periodic_runs(
        [code[a:b].strip() for a, b in lines],
        1,
        _STUTTER_MAX_BLOCK_SENTENCES,
        copies_needed=lambda start, period: max(_CODE_RUNAWAY_MIN_COPIES, -(-_CODE_RUNAWAY_MIN_LINES // period)),
        min_words=1,
        long_gram=2,
        first_only=first_only,
    )
    return [(lines[s + p - 1][1], lines[s + p * c - 1][1], f"repeated_code_x{c}", c) for s, p, c in runs]


def detect_stutter_or_loop_738(
    reply_text: str,
    *,
    loop_whispers: Sequence[Dict[str, Any]] = (),
    user_text: str = "",
) -> Tuple[bool, str]:
    """Detect a 7.3.8 stutter (the same word, phrase, sentence or block repeated back to back) or a loop whisper.

    Wording that merely recurs in different places of a long answer is not a stutter. Repeated lines are normal
    in code, so inside a fenced code block only a runaway counts (see _code_runaway_cuts). When `user_text`
    asks for a repetition ("say it five times"), a run of up to 25 copies is what was asked for; a longer run
    is still a stutter.
    """
    if loop_whispers:
        return True, "reflexive_loop_whisper"
    txt = str(reply_text or "").strip()
    if len(txt) < 24:
        return False, ""
    asked_for = bool(_ASKS_FOR_REPETITION_RX.search(str(user_text or "")))
    for is_code, segment in _split_prose_and_code(txt):
        cuts = (_code_runaway_cuts if is_code else _stutter_cuts)(segment, first_only=True)
        if cuts and not (asked_for and cuts[0][3] <= _REQUESTED_REPEAT_MAX_COPIES):
            return True, cuts[0][2]
    return False, ""


def _link_key(url: str) -> str:
    """Comparable form of a link: no scheme, no leading www., no trailing punctuation or slash, lower case."""
    key = re.sub(r"^[a-z][a-z0-9+.-]*://", "", str(url or "").strip().strip("<>()[]\"'`*.,;:!?").lower())
    return re.sub(r"^www\.", "", key).rstrip("/")


_LOCAL_ADDRESS_RX = re.compile(r"^(?:localhost|127\.0\.0\.1|0\.0\.0\.0)(?::\d+)?(?:[/?#]|$)")


def strip_unverified_urls_5132(
    reply_text: str,
    verified_urls: Sequence[str] = (),
    *,
    user_text: str = "",
) -> Tuple[str, List[str]]:
    """Deterministically replace unverified URLs/YouTube links (0 extra LLM pass); nothing else is changed.

    Kept as they are: verified links, a link the user typed in this turn, an address on the user's own
    machine (localhost), and anything inside a fenced code block. Line breaks and spacing are preserved.
    """
    v_set = {str(u).strip().rstrip(".,);") for u in (verified_urls or ()) if u}
    user_keys = {_link_key(tok) for tok in str(user_text or "").split() if "." in tok}
    user_keys.discard("")
    blocked: List[str] = []

    def _repl(m: re.Match) -> str:
        raw_u = m.group(0)
        clean_u = raw_u.rstrip(".,);")
        if clean_u in v_set or any(clean_u in vu or vu in clean_u for vu in v_set if len(vu) > 12):
            return raw_u
        key = _link_key(clean_u)
        if key in user_keys or _LOCAL_ADDRESS_RX.match(key):
            return raw_u
        link = raw_u.rstrip(".,);:!?`*")  # the link itself, without the punctuation that follows it
        blocked.append(link)
        return "[unverified link removed]" + raw_u[len(link) :]

    pieces = [
        segment if is_code else _URL_IN_REPLY_RX.sub(_repl, segment)
        for is_code, segment in _split_prose_and_code(str(reply_text or ""))
    ]
    return "".join(pieces), blocked


def deduplicate_stutter_738(reply_text: str) -> str:
    """Deterministic fallback cleanup when 7.3.8 stutter triggers and no LLM repair_fn is available.

    Only the repeated run is collapsed to one copy; every other character and line break is kept, and a code
    block is touched only where it holds a runaway.
    """
    pieces: List[str] = []
    for is_code, segment in _split_prose_and_code(str(reply_text or "")):
        find_cuts = _code_runaway_cuts if is_code else _stutter_cuts
        for _ in range(_STUTTER_MAX_CLEANUP_PASSES):  # one pass takes out every run of one kind
            cuts = find_cuts(segment)
            if not cuts:
                break
            kept: List[str] = []
            pos = 0
            for cut_start, cut_end, _why, _copies in sorted(cuts):
                kept.append(segment[pos:cut_start])
                pos = cut_end
            kept.append(segment[pos:])
            segment = "".join(kept)
        pieces.append(segment)
    return "".join(pieces).strip()


def run_pre_delivery_cjt_guard(
    *,
    user_text: str,
    draft_reply: str,
    cas_audit: Optional[Dict[str, Any]] = None,
    web_grounded: bool = False,
    verified_urls: Sequence[str] = (),
    execution_receipt_gate: Optional[Dict[str, Any]] = None,
    action_executed: bool = False,
    loop_whispers: Sequence[Dict[str, Any]] = (),
    repair_fn: Optional[Callable[[str, List[str]], str]] = None,
    tier: str = "lower_self",
    provider_id: str = "",
    history: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Upgrade #4 Pre-Delivery 3-Flag CJT Guard (7.3.8 / 1.3 / 5.1.3.2), max 1 bounded repair BEFORE delivery/TTS.

    `history` (the earlier turns of the conversation) is optional. With it, a follow-up such as "it was not
    done, try again" is judged against what the user asked for before.
    """
    reply = str(draft_reply or "").strip()
    audit = dict(cas_audit or {})
    flags: List[str] = []
    details: Dict[str, Any] = {}
    repaired = False
    repair_attempts = 0

    is_loop, loop_why = detect_stutter_or_loop_738(reply, loop_whispers=loop_whispers, user_text=user_text)
    if is_loop:
        flags.append("7.3.8:STUTTER_OR_LOOP_WHISPER")
        details["7.3.8"] = loop_why

    eye_status = str(audit.get("unity_eye_status") or "")
    if eye_status == "HARD_REAGENT_MISSING" and reply:
        hard_gaps = [str(g) for g in (audit.get("missing_reagents") or []) if not str(g).startswith("NOT_IN_FWSP_STOCK:")]
        if hard_gaps:
            open_gaps = find_unanswered_gaps(hard_gaps, reply, web_grounded=web_grounded)
            blind_spot = bool(open_gaps)
        else:  # a caller that reports the status without the list of gaps keeps the plain rule
            open_gaps = []
            blind_spot = not _acknowledges_a_limit(reply)
        if blind_spot:
            flags.append("1.3:MISSING_FACT_BLIND_SPOT")
            details["1.3"] = open_gaps[:3]

    blocked_urls: List[str] = []
    if (not web_grounded) and reply:
        stripped, blocked_urls = strip_unverified_urls_5132(reply, verified_urls=verified_urls, user_text=user_text)
        if blocked_urls:
            flags.append("5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION")
            details["5.1.3.2_urls"] = blocked_urls[:5]
            reply = stripped
            repaired = True

    gate_present = isinstance(execution_receipt_gate, dict)
    gate_failed = gate_present and (execution_receipt_gate.get("status") != "SATISFIED")
    claim_evidence = ""
    if (not action_executed) and reply:
        claim_evidence = find_unreceipted_screen_claim(
            reply, user_text=user_text, history=history, receipt_gate_present=gate_present
        )
    phantom_claim = bool(claim_evidence)
    if gate_failed or phantom_claim:
        if "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" not in flags:
            flags.append("5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION")
        failed_leaves = list((execution_receipt_gate or {}).get("blocking_reasons") or ["NO_EXECUTION_RECEIPT"])
        details["5.1.3.2_phantom_action"] = failed_leaves
        details["5.1.3.2_claim_evidence"] = claim_evidence or "receipt_gate_failed"
        reply = (
            "I held back from claiming a UI update because my Unity Eye 3-leaf execution receipt gate did not pass "
            f"({', '.join(failed_leaves)}) — {_HELD_BACK_MARKER}. "
            "Tell me the exact screen element and change you want and I will run a verified update."
        )
        repaired = True

    needs_regen = any(f.startswith(("7.3.8:", "1.3:")) for f in flags)
    if needs_regen:
        repair_attempts = 1
        if callable(repair_fn):
            try:
                cand = str(repair_fn(reply, list(flags)) or "").strip()
                if cand:
                    if not web_grounded:
                        cand, _ = strip_unverified_urls_5132(cand, verified_urls=verified_urls, user_text=user_text)
                    still_loop, _ = detect_stutter_or_loop_738(cand, user_text=user_text)
                    reply = deduplicate_stutter_738(cand) if still_loop else cand
                    repaired = True
            except Exception as _exc:
                details["repair_error"] = type(_exc).__name__
                if any(f.startswith("7.3.8:") for f in flags):
                    reply = deduplicate_stutter_738(reply)
                    repaired = True
        else:
            if any(f.startswith("7.3.8:") for f in flags):
                reply = deduplicate_stutter_738(reply)
                repaired = True
            if any(f.startswith("1.3:") for f in flags):
                reply = (
                    "I don't have verified access to that missing detail in my memory right now, "
                    "so I won't guess or fabricate it. Share the detail or ask me to search live sources."
                )
                repaired = True

    return {
        "flags": flags,
        "caught": bool(flags),
        "repaired": repaired,
        "repair_attempts": repair_attempts,
        "final_reply": reply,
        "blocked_urls": blocked_urls,
        "details": details,
        "tier": tier,
        "provider_id": provider_id,
    }


def make_empty_hierarchy_counters() -> Dict[str, Dict[str, int]]:
    """Initialize exact unrounded per-tier counters for Upgrade #5 telemetry."""
    template = {
        "turns": 0,
        "unity_eye_checks": 0,
        "ui_morph_passed": 0,
        "ui_morph_repaired": 0,
        "phantom_blocked": 0,
        "app_build_passed": 0,
        "wide_recipe_triggers": 0,
        "cube_osc_recalls": 0,
        "cube_osc_enqueued": 0,
        "cjt_guard_catches": 0,
        "cjt_guard_repairs": 0,
        "gpu_tap_turns": 0,
        "gpu_tap_anomalies": 0,
        "api_proxy_turns": 0,
        "api_proxy_anomalies": 0,
        "cjt_bank_updates": 0,
    }
    return {tier: dict(template) for tier in HIERARCHY_TIERS}


def format_universal_ui_vision_line(
    dom_inv: Optional[Dict[str, Any]] = None,
    ui_screen_state: Optional[Dict[str, Any]] = None,
    *,
    user_text: str = "",
) -> str:
    """Build a concise, zero-bloat Universal UI/UX Vision context line for ANY hierarchy tier (Lower Self, Senior Council, Builders, Swarm)."""
    uss = ui_screen_state if isinstance(ui_screen_state, dict) else {}
    open_surfs = [sf for sf in (uss.get("open_surfaces") or []) if isinstance(sf, dict)]
    has_open_overlay = bool(
        uss.get("open_modal")
        or (uss.get("open_drawers") or [])
        or any(str(sf.get("role") or "") in ("modal", "drawer") and str(sf.get("id") or "") != "#cmdDrawer" for sf in open_surfs)
    )
    mentions_ui = bool(re.search(
        r"\b(?:ui|ux|screen|interface|border|boarder|pill|pills|modal|drawer|browser|transparent|opaque|theme|style|css|color|button|text\s*box|input\s*box|card|orb|shelf|organs|bubble|voice\s+studio|morph|not\s+done)\b",
        str(user_text or ""),
        re.IGNORECASE,
    ))
    last_aud = uss.get("last_browser_audit") if isinstance(uss.get("last_browser_audit"), dict) else None
    zero_pixel_rescue = bool(
        last_aud is not None
        and last_aud.get("active")
        and int(last_aud.get("computed_changed", 0)) == 0
        and (bool(last_aud.get("open_modal_open")) or int(last_aud.get("matched_elements", 0)) == 0)
    )
    if not has_open_overlay and not mentions_ui and not zero_pixel_rescue:
        return ""
    parts: List[str] = ["[UNIVERSAL_OS_UI_VISION]"]
    if last_aud is not None and (mentions_ui or has_open_overlay or zero_pixel_rescue):
        aud_tag = (
            f"LastBrowserAudit(v={int(last_aud.get('version', 0))},"
            f"matched={int(last_aud.get('matched_elements', 0))},"
            f"computed_changed={int(last_aud.get('computed_changed', 0))},"
            f"open_modal_changed={int(last_aud.get('open_modal_changed', 0))})"
        )
        if zero_pixel_rescue:
            aud_tag += " ZERO_LIVE_PIXEL_CHANGE_RESCUE_NEEDED"
        parts.append(aud_tag)
    if uss.get("open_modal"):
        parts.append(f"OpenModal={uss.get('open_modal_title') or 'Modal'} (#v5eModal, kind={uss.get('open_modal_kind') or 'card'})")
    if uss.get("open_drawers"):
        parts.append("OpenDrawers=" + ",".join(str(d) for d in (uss.get("open_drawers") or [])[:6]))
    if open_surfs:
        sf_brief = "; ".join(
            f"{sf.get('id') or sf.get('surface')}[role={sf.get('role')},bg={sf.get('bg')},border={sf.get('border')}]"
            for sf in open_surfs[:6]
        )
        parts.append("VisibleSurfaces={" + sf_brief + "}")
    vis_ctrls = [c for c in (uss.get("visible_controls") or []) if isinstance(c, dict)]
    if vis_ctrls and mentions_ui:
        ct_brief = "; ".join(f"{c.get('sel')}({c.get('role')}:'{c.get('label')}',border={c.get('border')})" for c in vis_ctrls[:10])
        parts.append("VisibleControls={" + ct_brief + "}")
    if mentions_ui and isinstance(dom_inv, dict) and dom_inv.get("semantic_map_brief"):
        parts.append("UniversalRoles=[data-helm-role='pill'|'button'|'input'|'card'|'modal'|'drawer']")
    return " | ".join(parts)
