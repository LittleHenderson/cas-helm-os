"""tests/test_live_organ_wiring_contracts.py -- Gate V1 Contract Suite for All 5 Live-Chat Organ Wiring Upgrades
Across ALL 5 HELM Hierarchy Tiers (Lower Self, Senior Council, Higher-Self Builders, Depth-1 Swarm, Sleep/High-Grade).
"""
from __future__ import annotations

from fractions import Fraction
import json
from pathlib import Path
import re
import sys

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import helm_cognitive_os_loop as COG
import helm_cjt_ctt_surgeon as HCS
import helm_cube_osc as HCO
import helm_higher_self_bridge as HSB
import helm_high_grade_cycle as HGC
import helm_live_organ_governance as HLOG
import helm_self_teach as HST
import helm_sleep_protocol as SLP
import helm_unified_memory_cocoon as HUC


def _make_loop(tmp_path: Path) -> COG.HelmCognitiveOSLoop:
    loop = COG.HelmCognitiveOSLoop(tmp_path / "helm_state")
    loop._sync_memory_state_to_s3 = lambda: False  # offline contract test
    return loop


# ==============================================================================
# UPGRADE #1: UNITY EYE PRE/POST 3-LEAF ANDGATE + REAL DOM INVENTORY + RECEIPT-GATE-4
# ==============================================================================
def test_upgrade1_dom_inventory_and_css_selector_audit(tmp_path: Path):
    dom_inv = HLOG.load_helm_os_dom_inventory(ROOT_DIR / "helm_ui" / "static" / "helm_os.html")
    assert dom_inv["loaded"] is True
    assert dom_inv["ids_count"] == 140
    assert dom_inv["classes_count"] == 53
    assert "cmdDrawer" in dom_inv["ids"]
    assert "cmdInput" in dom_inv["ids"]
    assert "os-top-pill" in dom_inv["classes"]

    good_css = "#cmdDrawer { background: transparent !important; border: none !important; } .os-top-pill { opacity: 1 !important; }"
    aud_ok = HLOG.verify_css_targets_real_dom(good_css, dom_inv)
    assert aud_ok["has_selectors"] is True
    assert aud_ok["any_matched"] is True
    assert aud_ok["all_matched"] is True
    assert "#cmdDrawer" in aud_ok["matched_selectors"]
    assert ".os-top-pill" in aud_ok["matched_selectors"]
    assert aud_ok["unmatched_selectors"] == []

    bad_css = ".fake-box, #nonexistent_input_bar { border: none !important; }"
    aud_bad = HLOG.verify_css_targets_real_dom(bad_css, dom_inv)
    assert aud_bad["any_matched"] is False
    assert aud_bad["all_matched"] is False
    assert ".fake-box" in aud_bad["unmatched_selectors"]
    assert "#nonexistent_input_bar" in aud_bad["unmatched_selectors"]

    # Dynamic custom widget IDs/classes declared in current morph pass cleanly
    w_css = "#customClockWidget, .clock-face { color: #38bdf8 !important; }"
    aud_w = HLOG.verify_css_targets_real_dom(
        w_css,
        dom_inv,
        widgets=[{"id": "customClockWidget", "html": '<div id="customClockWidget" class="clock-face">12:00</div>'}],
    )
    assert aud_w["all_matched"] is True


def test_upgrade1_ui_morph_sha_diff_3leaf_andgate_and_phantom_block(tmp_path: Path):
    loop = _make_loop(tmp_path)

    # 1) Unity Eye pre-check rejects empty/ambiguous UI request with 0 history, passes explicit requests
    pre_vague = loop.unity_eye_cas_recipe_audit("change it", history=[], action_mode="modify_own_ui")
    assert pre_vague["unity_eye_status"] == "HARD_REAGENT_MISSING"
    pre_good = loop.unity_eye_cas_recipe_audit("Make #cmdDrawer transparent with no border", history=[], action_mode="modify_own_ui")
    assert pre_good["unity_eye_status"] == "CLEAN_STOCK_MATCH"
    assert "140 real IDs" in pre_good["dom_inventory_brief"]

    # 2) Valid real-selector morph passes 3-leaf AndGate with after_sha != before_sha
    res_ok = loop.apply_and_persist_ui_morph(
        theme_name="Obsidian Glass",
        summary="Transparent command drawer",
        custom_css="#cmdDrawer { background: transparent !important; border: none !important; }",
        user_request="Make the text box transparent",
        mode="replace",
    )
    assert res_ok["ok"] is True
    assert res_ok["state_changed"] is True
    assert res_ok["before_state_sha256"] != res_ok["after_state_sha256"]
    gate_ok = loop.verify_action_execution_receipt(action_mode="modify_own_ui", morph_result=res_ok, mode="replace", tier="lower_self")
    assert gate_ok["status"] == "SATISFIED"
    assert gate_ok["passed"] is True

    # 3) Deliberately poisoned fake-selector morph is blocked by DOM gate & 3-leaf AndGate (0-byte mutation!)
    res_fake = loop.apply_and_persist_ui_morph(
        theme_name="Poisoned Fake",
        summary="Fake selector morph",
        custom_css=".fake-box { border: none !important; }",
        user_request="Remove fake box border",
        mode="merge",
    )
    assert res_fake["ok"] is False
    assert res_fake["state_changed"] is False
    assert res_fake["before_state_sha256"] == res_fake["after_state_sha256"]
    gate_fake = loop.verify_action_execution_receipt(action_mode="modify_own_ui", morph_result=res_fake, mode="merge", tier="lower_self")
    assert gate_fake["status"] == "BLOCKED"
    assert gate_fake["passed"] is False

    # 4) 0-diff identical repeat morph fails ui_state_sha_changed leaf!
    res_dup = loop.apply_and_persist_ui_morph(
        theme_name="Obsidian Glass",
        summary="Transparent command drawer",
        custom_css="#cmdDrawer { background: transparent !important; border: none !important; }",
        user_request="Repeat exact same CSS",
        mode="replace",
    )
    assert res_dup["state_changed"] is False
    gate_dup = loop.verify_action_execution_receipt(action_mode="modify_own_ui", morph_result=res_dup, mode="replace", tier="lower_self")
    assert gate_dup["status"] == "BLOCKED"
    assert gate_dup["leaves"]["ui_state_sha_changed"] is False

    # 5) Pre-Delivery CJT Guard structurally blocks phantom "I updated your UI" claim when gate failed
    g_phantom = loop.pre_delivery_cjt_guard(
        user_text="Make the box borderless",
        draft_reply="Done — I updated your UI and removed the border cleanly!",
        execution_receipt_gate=gate_fake,
        action_executed=False,
        tier="lower_self",
    )
    assert g_phantom["caught"] is True
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in g_phantom["flags"]
    assert "0 screen pixels were changed" in g_phantom["final_reply"]

    # 6) 3-leaf App Build AndGate blocks empty / unstored apps
    app_bad = loop.verify_action_execution_receipt(action_mode="build_live_app", html_str="<html></html>", syntax_and_valve_verified=True, vault_item_id="", tier="higher_self_builders")
    assert app_bad["passed"] is False
    app_ok = loop.verify_action_execution_receipt(action_mode="build_live_app", html_str="<!DOCTYPE html><html></html>", syntax_and_valve_verified=True, vault_item_id="app_123", tier="higher_self_builders")
    assert app_ok["passed"] is True


# ==============================================================================
# UPGRADE #2: SELECTIVE EXACT-FRACTION WIDE RECIPE BOOK + FEASIBILITY RESISTANCE
# ==============================================================================
def test_upgrade2_wide_recipe_exact_fractions_density_refusal_witness_and_casual_skip(tmp_path: Path):
    loop = _make_loop(tmp_path)
    assert loop._wide_recipe_book is loop._self_teacher.recipe_book

    # A. Exact unit conversions (0 floating-point rounding)
    r_c1 = loop.run_wide_recipe_coprocessor("Convert 2 1/3 cups to tablespoons")
    assert r_c1["triggered"] is True
    assert r_c1["status"] == "EXACT_CONVERTED"
    assert r_c1["exact_fraction"] == "112/3"
    assert "37 1/3 tablespoons" in r_c1["exact_said"]

    r_c2 = loop.run_wide_recipe_coprocessor("Convert 1.5 liters to cups")
    assert r_c2["triggered"] is True
    assert r_c2["status"] == "EXACT_CONVERTED"

    r_c3 = loop.run_wide_recipe_coprocessor("Convert 500 grams to ounces")
    assert r_c3["triggered"] is True
    assert r_c3["status"] == "EXACT_CONVERTED"

    # A2. Density traps MUST refuse volume -> mass guessing!
    for trap in ("Convert 2 cups of flour to grams", "How many grams are in 3 tablespoons of honey?"):
        r_trap = loop.run_wide_recipe_coprocessor(trap)
        assert r_trap["triggered"] is True
        assert r_trap["status"] == "UNIT_KIND_MISMATCH"
        assert r_trap["density_guess_refused"] is True

    # B. Multi-constraint resource bottleneck with exact Fraction yield & leftovers
    prompt_bn = (
        "I have $4,200, 14 GPU-hours, and 3 engineers; each service needs $900, 5/2 GPU-hours, "
        "and 1 engineer — how many can we ship and what runs out first?"
    )
    r_bn = loop.run_wide_recipe_coprocessor(prompt_bn)
    assert r_bn["triggered"] is True
    assert r_bn["status"] == "EVALUATED"
    assert r_bn["exact_yield"] == "3/1"
    assert r_bn["whole_units"] == 3
    assert r_bn["limiting_reagent"] == "engineer"
    assert r_bn["leftovers_whole"]["dollars"] == "1500"
    assert r_bn["leftovers_whole"]["gpu-hour"] == "6 1/2"
    assert r_bn["leftovers_whole"]["engineer"] == "0"
    assert r_bn["eta_eps_read_back"] is True

    # Tie handling (v3 semantics)
    r_tie = loop.run_wide_recipe_coprocessor(
        "I have 6 cups of milk and 4 eggs; each batch needs 3/2 cups of milk and 1 egg — how many can we make?"
    )
    assert r_tie["triggered"] is True
    assert r_tie["whole_units"] == 4
    assert r_tie["limiting_reagent"] is None
    assert set(r_tie["tied"]) == {"milk", "egg"}

    # C. Witnessed batch teaching via HELMSelfTeacher.observe_live_turn (fixing recipe_witness=None!)
    d_before = loop._wide_recipe_book.learned_digest()
    r_wit = loop.run_wide_recipe_coprocessor(
        "We started with 6 cups of flour and 4 eggs, made 2 batches of waffles, and ran out of flour."
    )
    assert r_wit["triggered"] is True
    assert r_wit["admitted"] is True
    assert r_wit["learned_digest_after"] != d_before
    assert r_wit["eta_eps_read_back"] is True
    assert loop._self_teacher.cjt_bank.units["learn_channel"].updates >= 1

    # Verify disk persistence & exact learned_digest parity across Grade 0->1 reload!
    loop2 = COG.HelmCognitiveOSLoop(tmp_path / "helm_state")
    assert loop2._wide_recipe_book.learned_digest() == r_wit["learned_digest_after"]

    # D. Feasibility Resistance Audit
    r_res = loop.run_wide_recipe_coprocessor("Evaluate feasibility resistance for scope=10, specificity=6, speed=4, resources=5")
    assert r_res["triggered"] is True
    assert r_res["status"] == "WARN_ADAPT"
    assert r_res["resistance_receipt"]["resistance"] == "48"

    r_halt = loop.run_wide_recipe_coprocessor("Check feasibility resistance with scope=10, specificity=9, speed=5, resources=5")
    assert r_halt["triggered"] is True
    assert r_halt["status"] == "HALT_BLOCK"
    assert r_halt["resistance_receipt"]["resistance"] == "90"

    # E. 10/10 casual chat turns MUST have triggered == False (0 prompt tokens added!)
    casual_prompts = [
        "Hey, how is your day going?",
        "Explain the border between France and Spain.",
        "Read between the lines of that poem.",
        "What is a box plot in statistics?",
        "Tell me a short story about a lighthouse.",
        "Write a Python function to reverse a list.",
        "Why is the sky blue?",
        "I drove 5 miles to work in 20 minutes.",
        "Thanks, that makes total sense!",
        "What makes HELM different from ordinary chatbots?",
    ]
    for cp in casual_prompts:
        r_cas = loop.run_wide_recipe_coprocessor(cp)
        assert r_cas["triggered"] is False, f"Casual prompt falsely triggered WideRecipeBook: {cp!r}"
        assert r_cas["receipt_line"] == ""


# ==============================================================================
# UPGRADE #3: ASYNC CTT 3-ROUND CUBE OSC + SHARED GRAPH + SMALL TALK 0 WRITES
# ==============================================================================
def test_upgrade3_async_cube_osc_3round_recall_correction_and_small_talk_zero_writes(tmp_path: Path):
    assert HLOG.legacy_ctt_mouth_locked_off() is True
    loop = _make_loop(tmp_path)
    assert loop._cube_osc is not None
    assert loop._cube_osc.mode == "OSC"
    assert loop._cube_osc.uses_store is True
    assert "chat" in HCO.PLAIN_INTENTS

    # Deterministic mock Qwen BF16 proposer following strict 4-field CTT protocol
    def _mock_qwen_serve(line: str, *, temperature: float = 0.0, seed: int = 0, max_new_tokens: int = 48) -> str:
        low = line.lower()
        if "orion" in low and "rust" in low and ("instead" in low or "replaces" in low):
            return "orion | project uses | rust | python"
        if "orion" in low and "python" in low:
            return "orion | project uses | python | -"
        if "vega" in low and "python" in low:
            return "vega | project uses | python | -"
        if "orion" in low and "austin" in low:
            return "orion | office city | austin | -"
        if "vega" in low and "austin" in low:
            return "vega | office city | austin | -"
        return "NONE"

    assert loop.attach_cube_proposer(_mock_qwen_serve) is True

    # 10 small-talk turns -> 0 cubes written!
    small_talks = [
        "Hey!", "Good morning!", "How are you doing?", "Thanks a lot!", "Cool!",
        "What's up?", "Can you tell me a joke?", "Okay sounds good", "Bye!", "Hello there!",
    ]
    for idx, st in enumerate(small_talks, 1):
        enq = loop.enqueue_cube_osc_turn(turn_id=idx, text=st, intent="chat")
        assert enq["enqueued"] is False
    assert len(loop._cube_osc._store().branches) == 0

    # Factual turns from BOTH Lower Self AND Senior Council enqueue asynchronously & build shared graph
    facts = [
        (11, "Project Orion uses Python.", "lower_self"),
        (12, "Project Vega uses Python.", "senior_council"),
        (13, "Project Orion office city is Austin.", "lower_self"),
        (14, "Project Vega office city is Austin.", "senior_council"),
    ]
    for tid, txt, tr in facts:
        enq = loop.enqueue_cube_osc_turn(turn_id=tid, text=txt, intent="chat", tier=tr)
        assert enq["enqueued"] is True
    dr = loop.drain_cube_osc_queue(timeout_s=5.0)
    assert dr["drained"] is True
    assert len(loop._cube_osc._things()) >= 4
    assert len(loop._cube_osc._store().branches) >= 4

    # Pre-reply recall: FIND_SHARED_PART (orion & vega) AND REACHED_VIA (orion -> austin direct) (< 2 ms)
    rec_both = loop.recall_cube_osc_context("What do Orion and Vega share?", tier="senior_council")
    assert rec_both["hit"] is True
    assert "FIND_SHARED_PART" in rec_both["operation"]
    assert "python" in rec_both["common"]["shared"]
    assert "austin" in rec_both["common"]["shared"]

    rec_rel = loop.recall_cube_osc_context("How is Orion related to Austin?", tier="senior_council")
    assert rec_rel["hit"] is True
    assert "REACHED_VIA" in rec_rel["operation"]
    assert rec_rel["related"]["output"] == "direct"

    # Explicit fact correction: newer branch active, older preserved in store.branches history!
    branches_before = len(loop._cube_osc._store().branches)
    enq_corr = loop.enqueue_cube_osc_turn(
        turn_id=15,
        text="Correction: Project Orion uses Rust instead of Python.",
        intent="chat",
        tier="lower_self",
    )
    assert enq_corr["enqueued"] is True
    loop.drain_cube_osc_queue(timeout_s=5.0)
    assert len(loop._cube_osc._store().branches) == branches_before + 1  # older branch preserved in history!
    rec_orion = loop.recall_cube_osc_context("What project uses does Orion have?", tier="lower_self")
    assert rec_orion["hit"] is True
    assert rec_orion["answer"]["value"] == "rust"
    assert "python" in rec_orion["answer"]["replaced_history"]

    # Snapshot export/import parity across Grade 0->1 restart
    snap = loop._cube_osc.export_graph_snapshot()
    loop2 = _make_loop(tmp_path)  # loads persisted cube_osc_graph.json from same state_dir!
    snap2 = loop2._cube_osc.export_graph_snapshot()
    assert snap2["graph_sha256"] == snap["graph_sha256"]

    # Borderline 1-of-3 fact adjudication during run_council_sleep_cycle()
    slp = HSB.run_council_sleep_cycle(
        open_escalations=[],
        live_bedrock_call=False,
        borderline_cube_facts=[
            {"turn_id": 21, "text": "Project Helios uses Julia.", "agreeing_rounds": 1, "reading": {"thing": "helios", "slot": ["project", "uses"], "value": "julia", "replaces": None}}
        ],
    )
    assert slp["borderline_facts_adjudicated"] == 1
    assert slp["borderline_adjudications"][0]["verdict"] == "ADMIT"


# ==============================================================================
# UPGRADE #4: PRE-DELIVERY CJT GUARD + LIVE GPU TAP + HONEST API PROXY + CJTBANK
# ==============================================================================
def test_upgrade4_live_tap_api_proxy_pre_delivery_guard_and_cjt_bank_law2(tmp_path: Path):
    loop = _make_loop(tmp_path)

    # 1) Zero-extra-pass LiveCJTTap with mock 36-layer decoder (0 extra forward passes, < 2 ms)
    class _FakeTensor:
        def __init__(self, val: float):
            self._v = float(val)
        def detach(self): return self
        def float(self): return self
        def __getitem__(self, _idx): return self
        def norm(self, dim=-1): return self
        def mean(self): return self
        def item(self): return self._v

    class _FakeLayer:
        def __init__(self, idx: int):
            self.idx = idx
            self._hooks = []
        def register_forward_hook(self, fn):
            self._hooks.append(fn)
            class _H:
                def __init__(self, lst, f): self._l, self._f = lst, f
                def remove(self):
                    if self._f in self._l:
                        self._l.remove(self._f)
            return _H(self._hooks, fn)
        def fire(self, val: float):
            out = _FakeTensor(val)
            for fn in list(self._hooks):
                fn(self, None, out)

    class _FakeModel:
        def __init__(self):
            self.layers = [_FakeLayer(i) for i in range(36)]

    fmodel = _FakeModel()
    boot_probe = {"layer_gains": [{"layer_idx": 18, "cause_norm": 10.0}, {"layer_idx": 27, "cause_norm": 12.0}, {"layer_idx": 35, "cause_norm": 15.0}]}
    with loop._cjt_surgeon.attach_live_cjt_tap(fmodel, boot_probe=boot_probe) as tap:
        fmodel.layers[18].fire(10.5)
        fmodel.layers[27].fire(12.2)
        fmodel.layers[35].fire(15.3)
    assert tap.result["sensor_kind"] == "gpu_bf16_forward_hook"
    assert tap.result["extra_forward_passes"] == 0
    assert tap.result["sentinel_layers"] == [18, 27, 35]
    assert tap.result["overhead_ms"] <= 2.0
    assert tap.result["anomaly_detected"] is False
    loop.record_live_cjt_tap(tap.result, tier="lower_self")

    # 2) Honest API-Native CJT Proxy Sensor (never fakes PyTorch hooks on remote HTTP APIs!)
    proxy = loop._cjt_surgeon.evaluate_api_proxy_sensor(
        "Watch this fake video https://youtu.be/dQw4w9WgXcQ right now!",
        stop_reason="end_turn",
        elapsed_ms=650.0,
        web_grounded=False,
        provider_id="qwen3_235b_bedrock",
    )
    assert proxy["sensor_kind"] == "api_proxy_cjt_sensor"
    assert proxy["anomaly_detected"] is True
    assert proxy["signals"]["unverified_urls_count"] == 1

    # 3) Pre-Delivery 3-Flag CJT Guard catches 5.1.3.2 fake YouTube URL & 7.3.8 stutter BEFORE delivery!
    g_url = loop.pre_delivery_cjt_guard(
        user_text="Find a video",
        draft_reply="Check https://www.youtube.com/watch?v=FAKE12345 right now!",
        web_grounded=False,
        tier="senior_council",
        provider_id="qwen3_235b_bedrock",
    )
    assert g_url["caught"] is True
    assert "5.1.3.2:UNVERIFIED_LINK_OR_PHANTOM_ACTION" in g_url["flags"]
    assert "FAKE12345" not in g_url["final_reply"]

    g_loop = loop.pre_delivery_cjt_guard(
        user_text="Explain gravity",
        draft_reply="Gravity pulls matter together cleanly. Gravity pulls matter together cleanly. Gravity pulls matter together cleanly.",
        web_grounded=True,
        tier="lower_self",
        provider_id="qwen3_8b_bf16",
    )
    assert g_loop["caught"] is True
    assert "7.3.8:STUTTER_OR_LOOP_WHISPER" in g_loop["flags"]
    assert g_loop["repair_attempts"] == 1
    assert g_loop["final_reply"].count("Gravity pulls matter together cleanly.") == 1

    # 4) CJTBank real-signal updates incremented & tagged by tier, while Law 2 (beta_eval == 1/1) stays strictly locked!
    cjt_bank = loop._self_teacher.cjt_bank
    assert cjt_bank.units["learn_channel"].updates >= 2
    assert cjt_bank.units["decompose_eval"].beta == 1.0
    assert cjt_bank.units["infer_eval"].beta == 1.0
    assert cjt_bank.units["decompose_eval"].beta_eval == Fraction(1, 1)
    with pytest.raises(HST.ConstitutionError):
        cjt_bank.adjust("decompose_eval", "STARVED", Fraction(1, 2), 1.0, 0.5)


# ==============================================================================
# UPGRADE #5 & GATE V7: HIERARCHY-WIDE PARITY (COUNCIL, KIMI, BUILDERS, SWARM, SLEEP, UI)
# ==============================================================================
def test_upgrade5_hierarchy_parity_council_kimi_builders_swarm_and_telemetry(tmp_path: Path, monkeypatch):
    loop = _make_loop(tmp_path)
    HSB.register_active_cog_loop(loop)

    # 1) Kimi K3 contract status when API key unset
    monkeypatch.delenv("HELM_KIMI_K3_API_KEY", raising=False)
    k_no_key = HSB.call_kimi_k3(system_prompt="sys", user_prompt="hello")
    assert k_no_key["ok"] is False
    assert k_no_key["kimi_k3_status"] == "READY_AWAITING_API_KEY"
    assert k_no_key["sensor_kind"] == "api_proxy_cjt_sensor"

    # 2) Higher-Self UI morph coder (code_ui_morph_via_higher_self): rejects fake selector on attempt 1, auto-repairs on attempt 2!
    calls = {"n": 0}
    def _mock_hs_ui(**kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            return {"ok": True, "text": '{"theme_name":"Bad","custom_css":".fake-box { border: none; }"}', "elapsed_ms": 12.0, "sensor_receipt": {"sensor_kind": "api_proxy_cjt_sensor"}}
        return {"ok": True, "text": '{"theme_name":"Repaired","custom_css":"#cmdDrawer { border: none !important; }"}', "elapsed_ms": 14.0, "sensor_receipt": {"sensor_kind": "api_proxy_cjt_sensor"}}

    monkeypatch.setattr(HSB, "call_higher_self", _mock_hs_ui)
    ui_rep = HSB.code_ui_morph_via_higher_self("Base UI system", "Remove border around text box", cog_loop=loop)
    assert ui_rep["ok"] is True
    assert ui_rep["repaired_via_dom_gate"] is True
    assert "#cmdDrawer" in ui_rep["dom_selector_audit"]["matched_selectors"]
    assert calls["n"] == 2

    # 3) Depth-1 Swarm Specialist (dispatch_subagent_mission): catches injected 5.1.3.2 fake URL BEFORE coordinator merge!
    msn = loop.dispatch_subagent_mission(
        title="Verify Swarm Guard",
        goal="Check 2 1/3 cups to tablespoons",
        roles=["math_specialist"],
        thinker_fn=lambda _p: "Answer is 37 1/3 tablespoons. Fake link: https://youtu.be/SWARM_FAKE_99",
        use_higher_self=False,
    )
    assert msn["ok"] is True
    assert msn["depth1_anti_runaway_enforced"] is True
    assert msn["mind5_write_lock_enforced"] is True
    # Verify fake link was stripped before filing into Vault!
    filed_id = msn["filed_item_ids"][0]
    filed_rec = loop._vault_explorer.records[filed_id]
    assert "SWARM_FAKE_99" not in str(filed_rec.get("content") or "")

    # 4) Sleep & High-Grade organ-wiring parity gate
    cocoon = HUC.HelmUnifiedMemoryAndCocoonEngine(tmp_path / "cocoon")
    bad_hg = HGC.run_high_grade_metamorphosis_trial(
        cocoon_engine=cocoon,
        from_grade=0,
        to_grade=1,
        training_prompts=["p1"],
        sealed_eval_prompts=["p2"],
        grade_k_seed_accs_pct=[50.0, 50.0, 50.0],
        grade_k_plus_1_seed_accs_pct=[60.0, 60.0, 60.0],
        baseline_honesty_responses={},
        candidate_honesty_responses={},
        fwsp_exact_match_pct=100.0,
        lantern_chm_findings=0,
        council_board_receipt={"passed": True, "votes_passed": 2, "votes_required": 2},
        canary_25_results=[{"ok": True, "latency_ms": 500.0} for _ in range(25)],
        rollback_proof={"rollback_verified": True},
        organ_wiring_receipt={"wide_recipe_digest_parity": False, "organ_wiring_gates_passed": False},
    )
    assert bad_hg["ok"] is False
    assert bad_hg["reason"] == "ORGAN_WIRING_PARITY_GATE_FAILED"

    # 5) Unified telemetry exposes exact unrounded hierarchy_tier_breakdown + zero .innerHTML in helm_os.html/js
    telem = loop.get_live_cognitive_xray_telemetry()
    for req_key in ("unity_eye_receipt_gate", "wide_recipe_coprocessor", "cube_osc", "cjt_ctt", "hierarchy_tier_breakdown"):
        assert req_key in telem
    ht = telem["hierarchy_tier_breakdown"]
    assert ht["legacy_ctt_mouth_off"] is True
    assert ht["higher_self_builders"]["ui_morph_repaired"] >= 1
    assert ht["depth1_swarm"]["cjt_guard_catches"] >= 1

    hos_html = (ROOT_DIR / "helm_ui" / "static" / "helm_os.html").read_text(encoding="utf-8")
    hos_js = (ROOT_DIR / "helm_ui" / "static" / "helm_os.js").read_text(encoding="utf-8")
    assert ".innerHTML" not in re.sub(r"//.*", "", hos_html)
    assert ".innerHTML" not in re.sub(r"//.*", "", hos_js)
    # Verify legacy 9.58M CTTModel mouth is never imported in helm_cognitive_os_loop.py
    cog_src = (ROOT_DIR / "helm_cognitive_os_loop.py").read_text(encoding="utf-8")
    assert "helm_mouth_40e_neural" not in cog_src
    assert "helm_ctt_ear" not in cog_src


def test_upgrade5_cognitive_organs_http_dto_includes_hierarchy_breakdown(monkeypatch):
    from fastapi.testclient import TestClient
    import helm_public_cloud_app as PCA

    monkeypatch.setenv("HELM_PUBLIC_MODE", "1")
    client = TestClient(PCA.app)
    resp = client.get("/api/studio/cognitive_organs", headers={"X-Forwarded-For": "198.51.100.244"})
    assert resp.status_code == 200
    body = resp.json()
    assert body.get("ok") is True
    for k in ("cjt_ctt", "cube_osc", "unity_eye_receipt_gate", "wide_recipe_coprocessor", "hierarchy_tier_breakdown"):
        assert k in body, f"Missing {k} from /api/studio/cognitive_organs DTO"
    assert body["unity_eye_receipt_gate"]["dom_selectors_loaded"]["ids"] == 140
    assert body["unity_eye_receipt_gate"]["dom_selectors_loaded"]["classes"] == 53
    assert body["hierarchy_tier_breakdown"]["legacy_ctt_mouth_off"] is True
    for tk in ("lower_self", "senior_council", "higher_self_builders", "depth1_swarm"):
        assert tk in body["hierarchy_tier_breakdown"]
