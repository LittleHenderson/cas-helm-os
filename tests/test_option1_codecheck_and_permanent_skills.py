"""Option 1 & Permanent-on-Reboot Skill Persistence contract tests (executed in AWS CodeBuild)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import helm_apprentice_forge as AF
import helm_higher_self_bridge as HSB


def test_js_verifier_catches_shot1_stray_backslash():
    bad_js = (
        "const canvas = document.getElementById('c');\n"
        "function handleCanvasClick(e) {\n"
        "  const x = e.clientX;\\n  zoom *= 1.5;\n"
        "}\n"
        "canvas.addEventListener('click', handleCanvasClick);\n"
    )
    ok, err = HSB._check_js_syntax_pure_python(bad_js)
    assert not ok
    assert "js_stray_backslash_line_" in err


def test_js_verifier_catches_shot2_const_reassignment():
    bad_js = (
        "const canvas = document.getElementById('c');\n"
        "const maxIter = 200;\n"
        "function updateIterDepth(val) {\n"
        "  maxIter = parseInt(val, 10);\n"
        "}\n"
        "canvas.addEventListener('click', () => updateIterDepth(300));\n"
    )
    ok, err = HSB._check_js_syntax_pure_python(bad_js)
    assert not ok
    assert "js_const_reassignment_line_" in err
    assert "maxIter" in err


def test_js_verifier_catches_raf_imagedata_browser_freeze():
    freeze_js = (
        "const canvas = document.getElementById('c');\n"
        "const ctx = canvas.getContext('2d');\n"
        "function loop() {\n"
        "  const img = ctx.createImageData(200, 200);\n"
        "  ctx.putImageData(img, 0, 0);\n"
        "  requestAnimationFrame(loop);\n"
        "}\n"
        "canvas.addEventListener('click', loop);\n"
    )
    ok, err = HSB._check_js_syntax_pure_python(freeze_js)
    assert not ok
    assert "js_raf_imagedata_freeze_risk" in err


def test_js_verifier_accepts_clean_interactive_canvas_and_enforces_requested_controls():
    html = (
        "<canvas id='appCanvas' width='400' height='300'></canvas>"
        "<button id='modeBtn'>Toggle Mode</button>"
        "<button id='resetBtn'>Reset View</button>"
        "<button id='paletteBtn'>Palette</button>"
        "<input id='iterSlider' type='range' min='50' max='300' value='120'>"
    )
    js = (
        "const canvas = document.getElementById('appCanvas');\n"
        "const ctx = canvas.getContext('2d');\n"
        "let maxIter = 120;\n"
        "let mode = 'mandelbrot';\n"
        "let paletteIdx = 0;\n"
        "const palettes = ['#0ea5e9', '#a855f7', '#f59e0b'];\n"
        "function draw() {\n"
        "  const clean = 'ok\\nline'.replace(/\\s+/g, ' ');\n"
        "  const img = ctx.createImageData(canvas.width, canvas.height);\n"
        "  ctx.putImageData(img, 0, 0);\n"
        "}\n"
        "document.getElementById('modeBtn').addEventListener('click', () => { mode = mode === 'mandelbrot' ? 'julia' : 'mandelbrot'; draw(); });\n"
        "document.getElementById('resetBtn').addEventListener('click', () => { maxIter = 120; draw(); });\n"
        "document.getElementById('paletteBtn').addEventListener('click', () => { paletteIdx = (paletteIdx + 1) % palettes.length; draw(); });\n"
        "document.getElementById('iterSlider').addEventListener('input', (e) => { maxIter = +e.target.value; draw(); });\n"
        "draw();\n"
    )
    ok, err = HSB.verify_studio_js_code(
        html,
        js,
        user_request="Interactive fractal explorer with mode toggle, color palette switcher, slider, and Reset View button",
    )
    assert ok and err == "OK"

    # Missing palette control must fail when user asked for a color palette switcher
    html_no_pal = html.replace("<button id='paletteBtn'>Palette</button>", "")
    js_no_pal = js.replace(
        "document.getElementById('paletteBtn').addEventListener('click', () => { paletteIdx = (paletteIdx + 1) % palettes.length; draw(); });\n",
        "",
    )
    ok2, err2 = HSB.verify_studio_js_code(
        html_no_pal,
        js_no_pal,
        user_request="Interactive fractal explorer with color palette switcher",
    )
    assert not ok2
    assert "missing_requested_control:color_palette_switcher" in err2


def test_apprentice_forge_s3_helpers_safe_when_offline(monkeypatch):
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    assert AF._s3_hydrate_apprentice_skills(force=True) == []
    assert AF._s3_persist_apprentice_skill({"capsule_id": "apprentice_offline_test"}) is False


def test_quiet_slot_surgeon_accepts_backward_compatible_max_len_kwargs():
    import ast
    tree = ast.parse((ROOT / "helm_quiet_slot_surgeon.py").read_text(encoding="utf-8"))
    funcs = {
        n.name: {a.arg for a in n.args.args + n.args.kwonlyargs}
        for n in tree.body
        if isinstance(n, ast.FunctionDef)
    }
    assert {"task_max_len", "eng_max_len", "eng_system_prompt"} <= funcs["measure_quiet_slot_profiles_streaming"]
    assert "max_len" in funcs["compute_calib_ortho_grads_streaming"]
    assert "max_len" in funcs["shadow_optimize_sparse_neurons"]


def test_js_verifier_no_false_positive_on_array_index_or_shadowed_const():
    js = (
        "const canvas = document.getElementById('c');\n"
        "const data = new Uint8ClampedArray(16);\n"
        "function a() { const px = 1; const i = 0; data[i] = 255; }\n"
        "function b() { for (let px = 0; px < 4; px++) { const i = px * 4; data[i] = 128; } }\n"
        "canvas.addEventListener('click', b);\n"
    )
    ok, err = HSB._check_js_syntax_pure_python(js)
    assert ok and err == "OK"
