"""Contract tests for Block 3 Wave R5 (CAS PCBA Reverse-Schematic & Lacunarity Board Extractor)."""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np

import helm_cas_pcba_reverse_schematic as R5
import helm_cas_sdg_40_elements_probe as E40


def test_wave_r5_schematic_extraction_ccdl_export_and_edge_cap() -> None:
    rng = np.random.default_rng(23)
    e40_ids = [b["id"] for b in E40.build_40_element_matrix_basis()]
    n_layers, D, H = 6, 512, 8
    e40_sigs = {eid: rng.normal(0.0, 0.5, size=(n_layers * D,)).astype(np.float32) for eid in e40_ids}
    # Strongly boost C6 signature inside synthetic topic activations so C6 becomes CHARGED!
    base_m = rng.normal(0.0, 0.2, size=(4, n_layers, D)).astype(np.float32)
    base_m += 2.5 * e40_sigs["C6"].reshape(1, n_layers, D)
    base_h = rng.normal(0.0, 0.2, size=(4, n_layers, H)).astype(np.float32)
    mu_m = np.zeros((n_layers, D), dtype=np.float32)
    sd_m = np.ones((n_layers, D), dtype=np.float32)
    mu_h = np.zeros((n_layers, H), dtype=np.float32)
    sd_h = np.ones((n_layers, H), dtype=np.float32)

    sch = R5.extract_topic_pcba_schematic(
        "T1_APP_STUDIO_CLEAN", R5.WAVE_R5_6_TOPICS["T1_APP_STUDIO_CLEAN"],
        base_m, base_h, mu_m, sd_m, mu_h, sd_h, e40_sigs, e40_ids,
    )
    assert sch["max_copper_edges_per_floor"] <= R5.MAX_EDGES_PER_FLOOR
    assert sch["cmb_40cell_capacitor_bank"]["C6"]["state"] == "CHARGED"
    assert len(sch["cjt_transistors_top"]) > 0
    assert len(sch["cdab_diff_amps_top"]) > 0

    ccdl = R5.export_schematic_to_ccdl(sch)
    assert "BOARD T1_APP_STUDIO_CLEAN" in ccdl
    assert "END_BOARD T1_APP_STUDIO_CLEAN" in ccdl
    assert "CJT " in ccdl
    assert "TRACE " in ccdl


def test_wave_r5_auroc_and_three_test_verdict_gate() -> None:
    texts, labels = R5.build_cob_loop_vs_clean_corpus()
    assert len(texts) == 24 and sum(labels) == 12
    assert R5.compute_binary_auroc([0.9, 0.8, 0.1, 0.2], [1, 1, 0, 0]) == 1.0
    assert R5.compute_binary_auroc([0.1, 0.2, 0.9, 0.8], [1, 1, 0, 0]) == 0.0

    t1 = {tid: {"ratio_vs_random": 3.5, "paired_p": 0.000999} for tid in R5.WAVE_R5_6_TOPICS}
    v_ok = R5.evaluate_wave_r5_verdicts(t1, 0.94, 0.72, 0.008)
    assert v_ok["overall_verdict"] == "VALIDATED"
    assert v_ok["tests_passed_count"] == 3

    v_fail = R5.evaluate_wave_r5_verdicts({tid: {"ratio_vs_random": 1.0, "paired_p": 0.4} for tid in R5.WAVE_R5_6_TOPICS}, 0.52, 0.10, 0.45)
    assert v_fail["overall_verdict"] == "NOT_LICENSED"
    assert v_fail["tests_passed_count"] == 0


def test_wave_r5_zero_bare_asserts() -> None:
    tree = ast.parse(Path(R5.__file__).read_text(encoding="utf-8"))
    bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    assert bare == []
