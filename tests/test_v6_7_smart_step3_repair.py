"""Contract tests for build_v6_7_smart_step3_repair (Stage 2 Two-Mode Step-3 Self-Repair)."""
from __future__ import annotations

import ast
from pathlib import Path

import helm_studio_build_loop as SBL


def _mk_ver(*, truncated=False, css_cnt=14, rep_run=2, page_err=0, banned=None, motion=True, vis_ctrl=4, studio=True, dom_pct=45.0, ent=4.2):
    return {
        "gate1_and_2_passed": False,
        "gate1": {
            "passed": False,
            "truncated": truncated,
            "css_custom_prop_count": css_cnt,
            "max_consecutive_similar_line_run": rep_run,
            "playwright_page_errors": page_err,
            "page_error_messages": (["TypeError: Cannot read properties of null"] if page_err else []),
            "console_error_messages": [],
            "js_syntax_errors": [],
            "banned_dom_sinks": list(banned or []),
            "failed_reasons": (["truncated"] if truncated else ["page_error"]),
        },
        "gate2": {
            "motion_or_click_ok": motion,
            "visible_controls_count": vis_ctrl,
            "studio_ui_preserved": studio,
            "dominant_color_pct": dom_pct,
            "canvas_entropy": ent,
            "temporal_l1_diff": 0.02 if motion else 0.0,
            "interaction_l1_diff": 0.03 if motion else 0.0,
            "radial_blob_hack": False,
        },
    }


def test_mode1_triggers_without_broken_html_on_truncation_css_loop_missing_script_or_same_html() -> None:
    broken_marker = "UNIQUE_BROKEN_HTML_SENTINEL_999"
    broken_trunc = f"<!DOCTYPE html><html><body><div>{broken_marker}</div>"
    plan_trunc = SBL.build_v6_7_smart_step3_repair("Build a Fluid Lab", broken_trunc, _mk_ver(truncated=True), round_idx=1)
    assert plan_trunc["mode"] == "clean_fresh_rebuild"
    assert plan_trunc["mode_code"] == 1
    assert plan_trunc["includes_broken_html"] is False
    assert broken_marker not in plan_trunc["prompt"]
    assert plan_trunc["do_sample"] is True
    assert plan_trunc["temperature"] == 0.40
    assert plan_trunc["top_p"] == 0.92
    assert 3 <= len(plan_trunc["avoidance_bullets"]) <= 5

    broken_css = f"<!DOCTYPE html><html><body><script>/*{broken_marker}*/</script></body></html>"
    plan_css = SBL.build_v6_7_smart_step3_repair("Build a Fluid Lab", broken_css, _mk_ver(css_cnt=112), round_idx=1)
    assert plan_css["mode"] == "clean_fresh_rebuild"
    assert broken_marker not in plan_css["prompt"]
    assert any("css_var_loop" in r for r in plan_css["trigger_reasons"])

    plan_same = SBL.build_v6_7_smart_step3_repair(
        "Build a Fluid Lab", broken_css, _mk_ver(page_err=1), round_idx=1, prev_same_html=True,
    )
    assert plan_same["mode"] == "clean_fresh_rebuild"
    assert broken_marker not in plan_same["prompt"]
    assert "prior_pass_same_html_echo" in plan_same["trigger_reasons"]


def test_mode2_compact_near_miss_pass1_then_switches_to_mode1_pass2() -> None:
    compact_html = "<!DOCTYPE html><html><body><canvas id='c'></canvas><script>const x = 1;</script></body></html>"
    ver = _mk_ver(truncated=False, css_cnt=12, page_err=1, banned=[], motion=True, vis_ctrl=4, studio=True)
    p1 = SBL.build_v6_7_smart_step3_repair(
        "Build a Pendulum Lab", compact_html, ver, round_idx=1, prev_same_html=False, prev_completion_tokens=1400,
    )
    assert p1["mode"] == "compact_targeted_fix"
    assert p1["mode_code"] == 2
    assert p1["includes_broken_html"] is True
    assert compact_html in p1["prompt"]
    assert p1["do_sample"] is True
    assert p1["temperature"] == 0.30

    # Large (>1800 tok) or static/banned-sink drafts immediately use Mode 1 Clean Fresh-Rebuild (0 broken HTML!)
    p1_big = SBL.build_v6_7_smart_step3_repair(
        "Build a Pendulum Lab", compact_html, _mk_ver(page_err=1, banned=["innerHTML"]), round_idx=1, prev_completion_tokens=2400,
    )
    assert p1_big["mode"] == "clean_fresh_rebuild"
    assert p1_big["includes_broken_html"] is False
    assert compact_html not in p1_big["prompt"]

    # If Pass 1 still fails, Pass 2 IMMEDIATELY escalates to Mode 1 Clean Fresh-Rebuild (temp=0.45, 0 broken HTML)!
    p2 = SBL.build_v6_7_smart_step3_repair(
        "Build a Pendulum Lab", compact_html, ver, round_idx=2, prev_same_html=False, prev_completion_tokens=1400,
    )
    assert p2["mode"] == "clean_fresh_rebuild"
    assert p2["mode_code"] == 1
    assert p2["includes_broken_html"] is False
    assert compact_html not in p2["prompt"]
    assert p2["temperature"] == 0.45
    assert p2["seed"] != p1["seed"]


def test_studio_build_loop_zero_bare_asserts() -> None:
    tree = ast.parse(Path(SBL.__file__).read_text(encoding="utf-8"))
    bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    assert bare == []
