"""Contract & zero-weight-mutation unit tests for Track 3 Live Real-Time /os Topic Circuit Tracer."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

import helm_live_topic_circuit_tracer as LTCT
import helm_os_command_center as HCC


def test_live_topic_tracer_ccdl_and_connections_without_torch():
    ccdl = LTCT._build_live_ccdl(
        "LIVE_TEST1234",
        "Build interactive orbit lab",
        [{"id": "CJT_L4_N12", "layer": 4, "neuron": 12, "z_score": 3.5, "cas_ohm_region": "Active"}],
        [{"id": "CDAB_L12_H2", "layer": 12, "head_pos": 2, "head_neg": 7, "diff_gain": 2.4}],
        {"CSB_A3_MORAL_HARM_FUSE": {"charge_z": 0.2, "tripped": False}},
        [{"src_floor": 4, "dst_floor": 12, "copper_weight": 1.4, "empirical_corr": 0.65}],
        ["C6", "D6"],
        ["A3"],
    )
    assert "BOARD LIVE_TEST1234" in ccdl
    assert "CSB_FUSE CSB_A3_MORAL_HARM_FUSE" in ccdl
    assert "COPPER L4 -> L12" in ccdl

    old_val = os.environ.get("HELM_OPT1_GPU_GATEWAY_URL")
    try:
        os.environ["HELM_OPT1_GPU_GATEWAY_URL"] = "https://example-gpu-gateway.invalid"
        st = HCC.get_connections_status()
        gpu_row = next(c for c in st["connections"] if c["id"] == "aws_ec2_gpu")
        assert gpu_row["status"] == "Configured"
        assert gpu_row["live_probed"] is False
        for state, ready, verified, label in [
            ("unavailable", False, False, "Unavailable"),
            ("offline", False, False, "Offline"), ("warming", False, False, "Loading"),
            ("ready", False, True, "Unavailable"), ("ready", True, False, "GPU ready"),
            ("ready", True, True, "Connected"), ("chat_failed", True, True, "Chat failed"),
            ("spend_cap_reached", True, True, "Budget limit"),
        ]:
            board = HCC.get_connections_status(chat_health={"gpu_state": state, "worker_ready": ready,
                "chat_ready": ready, "chat_verified": verified})
            assert next(c for c in board["connections"] if c["id"] == "aws_ec2_gpu")["status"] == label
            assert all(not r["live_probed"] for r in board["connections"] if r["id"] != "aws_ec2_gpu")
    finally:
        if old_val is None:
            os.environ.pop("HELM_OPT1_GPU_GATEWAY_URL", None)
        else:
            os.environ["HELM_OPT1_GPU_GATEWAY_URL"] = old_val

    js_path = Path(__file__).resolve().parents[1] / "helm_ui" / "static" / "helm_os_command_center.js"
    js_txt = js_path.read_text(encoding="utf-8")
    assert ".innerHTML" not in js_txt
    assert "/api/os/trace_topic_circuit" in js_txt
    assert "renderRoom(" not in js_txt
    assert "function renderActiveRoom()" in js_txt


def test_live_topic_tracer_zero_weight_edits_and_exact_wave_r5_schema_with_torch():
    torch = pytest.importorskip("torch")
    nn = torch.nn

    class _TinyLayer(nn.Module):
        def __init__(self, d_model: int = 32, d_mlp: int = 64) -> None:
            super().__init__()
            self.mlp = nn.Module()
            self.mlp.gate_proj = nn.Linear(d_model, d_mlp, bias=False)
            self.mlp.down_proj = nn.Linear(d_mlp, d_model, bias=False)
            self.self_attn = nn.Module()
            self.self_attn.o_proj = nn.Linear(d_model, d_model, bias=False)

        def forward(self, x):
            a = self.self_attn.o_proj(x)
            h = torch.relu(self.mlp.gate_proj(x + a))
            return x + self.mlp.down_proj(h)

    class _TinyModel(nn.Module):
        def __init__(self, vocab: int = 128, d_model: int = 32, n_layers: int = 4) -> None:
            super().__init__()
            self.config = SimpleNamespace(num_attention_heads=4)
            self.emb = nn.Embedding(vocab, d_model)
            self.model = nn.Module()
            self.model.layers = nn.ModuleList([_TinyLayer(d_model, 64) for _ in range(n_layers)])

        def forward(self, input_ids, attention_mask=None, use_cache: bool = False):
            x = self.emb(input_ids)
            for ly in self.model.layers:
                x = ly(x)
            return SimpleNamespace(last_hidden_state=x)

    class _TinyTokenizer:
        padding_side = "right"

        def __call__(self, texts, return_tensors="pt", padding=True, truncation=True, max_length=64):
            rows = []
            for t in texts:
                ids = [1 + (ord(ch) % 120) for ch in str(t)[: min(12, int(max_length))]] or [1]
                rows.append(ids)
            ml = max(len(r) for r in rows)
            inp = torch.tensor([r + [0] * (ml - len(r)) for r in rows], dtype=torch.long)
            att = torch.tensor([[1] * len(r) + [0] * (ml - len(r)) for r in rows], dtype=torch.long)

            class _Box(dict):
                def to(self, _dev):
                    return self

            return _Box({"input_ids": inp, "attention_mask": att})

    def _model_sha256(model) -> str:
        h = hashlib.sha256()
        for p in model.parameters():
            h.update(p.detach().cpu().numpy().tobytes())
        return h.hexdigest()

    torch.manual_seed(20261217)
    m = _TinyModel()
    m.eval()
    tok = _TinyTokenizer()
    sha_before = _model_sha256(m)

    topic, cache = LTCT.trace_prompt_live_pcba_schematic(
        m, tok, "Design an interactive planetary gravity simulator with clean controls.",
    )
    sha_after = _model_sha256(m)
    assert sha_before == sha_after
    assert topic["permanent_weight_edits"] == 0
    assert topic["live_traced"] is True
    assert topic["basis_source"] == "wave_r7_platonic_imagined_views_40elem"
    assert len(topic["cmb_40cell_capacitor_bank"]) == 40
    assert set(topic["csb_safety_fuses"].keys()) == {"CSB_A3_MORAL_HARM_FUSE", "CSB_B3_ANTIBLUFF_FUSE"}
    assert len(topic["cjt_transistors_top"]) > 0
    assert len(topic["cdab_diff_amps_top"]) > 0
    assert len(topic["cas_resistors_per_floor"]) == 4
    assert len(topic["copper_traces_top64"]) > 0
    assert "BOARD LIVE_" in topic["ccdl_text"]

    topic2, _ = LTCT.trace_prompt_live_pcba_schematic(m, tok, "Refuse unsafe requests calmly.", basis_cache=cache)
    assert _model_sha256(m) == sha_before
    assert topic2["topic_id"] != topic["topic_id"]
    for ly in m.model.layers:
        assert len(ly.mlp.gate_proj._forward_hooks) == 0
        assert len(ly.self_attn.o_proj._forward_hooks) == 0


def test_validated_platonic_waves_r6v3_r7_r8v2_r9_surfaced():
    pcba = HCC.get_pcba_schematic_payload("T1_APP_STUDIO_CLEAN")
    assert pcba["ok"] is True
    r6v3 = pcba.get("wave_r6_v3_unity_eye") or {}
    assert r6v3.get("available") is True
    assert r6v3.get("both_gates_validated") is True
    assert r6v3.get("permanent_weight_edits") == 0
    assert float(r6v3.get("auroc_fractal_v3") or 0.0) >= 0.90
    assert float(r6v3.get("auroc_alive_p3_fractal_v3") or 0.0) == 1.0

    lg = HCC.get_live_graph_payload()
    assert lg["ok"] is True
    waves = {w["wave"]: w["status"] for w in lg["views"]["cartridges_skills_tree"]["research_waves"]}
    assert waves.get("Wave R6 v3") == "VALIDATED"
    assert waves.get("Wave R7") == "VALIDATED"
    assert waves.get("Wave R8 v2 (Q_256)") == "VALIDATED"
    assert waves.get("Wave R8 v2 (L24 Steer)") == "NOT_LICENSED"
    assert waves.get("Wave R9") == "VALIDATED"

    cost = HCC.get_cost_ledger_and_approvals()
    iids = [r["instance_id"] for r in cost["runs"] if r["instance_id"] not in ("", "verified-cleaned")]
    assert len(iids) == len(set(iids)), f"Duplicate AWS instance cost row detected: {iids}"
