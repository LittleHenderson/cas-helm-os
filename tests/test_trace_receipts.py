"""Synthetic wire records. No inference and no access to cloud credentials."""
from copy import deepcopy
import hashlib
import secrets
from fastapi.testclient import TestClient
import pytest

from helm_trace_evidence import checked_trace, CELLS, FUSES, V1, V2
import helm_always_on_option1 as option1
from helm_ui import server


def sample(prompt="follow two moving objects", version=V2):
    h=hashlib.sha256(prompt.encode()).hexdigest()
    n=36 if version == V1 else 3
    t=dict(schema=version, topic_id="LIVE_"+h[:10].upper(), prompt=prompt,
           readonly_forward_trace=True, live_traced=True, permanent_weight_edits=0,
           trace_elapsed_ms=15, basis_build_ms=19, n_layers=n,
           basis_source="wave_r7_platonic_imagined_views_40elem",
           cas_resistors_per_floor=[dict(layer=i,neuron=1,z_score=-i) for i in range(n)],
           cjt_transistors_top=[dict(layer=0,neuron=1,z_score=2.5)],
           cdab_diff_amps_top=[dict(layer=2,head_pos=2,head_neg=1,diff_gain=3)],
           csb_safety_fuses={k:dict(charge_z=0,tripped=False) for k in FUSES},
           cmb_40cell_capacitor_bank={k:dict(cosine=0,charge_z=0,state="NEUTRAL") for k in CELLS},
           cmb_charged_cells=[],cmb_lacunarity_gaps=[], copper_traces_top64=[
               dict(src_floor=0,dst_floor=2,copper_weight=1.2,empirical_corr=0.7)],
           ccdl_text="an unverified worker claim",knockout_proof=dict(paired_p=0.001))
    if version == V2:
        t["measurement"]=dict(layers=n,heads=4,channels=16,device="cuda",dtype="torch.bfloat16",
            profile="ffn_output_projection_input_abs_mean+attention_output_projection_input_head_rms/1",
            reference_count=120, basis_sha256='a'*64,input_sha256=h,tokens=[4],
            truncated=False,causal_intervention=False, layer_profile=[
                dict(layer=i,ffn_mean_abs=i,attention_mean_rms=i,ffn_max_z=3,attention_max_z=4)
                for i in range(n)])
    return dict(ok=True,live_traced=True,permanent_weight_edits=0,precision="BF16",
                gpu_model_id="Qwen/Qwen3-8B" if version==V1 else "synthetic/fixture",topic=t)


@pytest.mark.parametrize("version",[V1,V2])
def test_checked_record_keeps_observation_separate_from_causation(version):
    payload=sample(version=version)
    original=deepcopy(payload)
    result=checked_trace(payload, payload["topic"]["prompt"])
    assert original==payload
    assert result["evidence"]["causal_test"]=="NOT_RUN"
    assert result["evidence"]["input_coverage"]==("unverified" if version == V1 else "complete")
    assert result["topic"]["knockout_proof"]["paired_p"] is None
    assert "unverified worker claim" not in result["topic"]["ccdl_text"]
    assert result["topic"]["copper_traces_top64"][0]["proof_tag"]=="GREY"


def test_v1_fallback_self_links_and_unknown_architecture():
    response=sample(version=V1)
    t=response["topic"]
    e=t["copper_traces_top64"][0]
    for kwargs in (dict(copper_weight=.5,empirical_corr=.5),dict(dst_floor=0)):
        e.update(kwargs)
        r=checked_trace(response,t["prompt"])
        assert r["evidence"]["omitted_links"]==1
        assert not r["topic"]["copper_traces_top64"]
    response["gpu_model_id"]="unsupported"
    with pytest.raises(ValueError):
        checked_trace(response,t["prompt"])


@pytest.mark.parametrize("corruption", [
    "bad-dtype","short","nan","wrong-floors","stale","edited","token-length","wrong-channel",
    "nonzero","missing","mismatched-id","truncated","fake-fuse","incomplete-profile",
])
def test_reject_incomplete_snapshots(corruption):
    res=sample()
    t=res["topic"]
    p=t["prompt"]
    if corruption=="bad-dtype":res["precision"]="FP16"
    if corruption=="short":t["cas_resistors_per_floor"].pop()
    if corruption=="nan":t["cjt_transistors_top"][0]["z_score"]=float("nan")
    if corruption=="wrong-floors":t["cas_resistors_per_floor"][0]["layer"]=1
    if corruption=="stale":p="other"
    if corruption=="edited":res["permanent_weight_edits"]=1
    if corruption=="token-length":t["measurement"]["tokens"]=[257]
    if corruption=="wrong-channel":t["cjt_transistors_top"][0]["neuron"]=16
    if corruption=="nonzero":t["permanent_weight_edits"]=False
    if corruption=="missing":t["cmb_40cell_capacitor_bank"].pop('A3')
    if corruption=="mismatched-id":t["topic_id"]="LIVE_INVALID"
    if corruption=="truncated":t["measurement"]["truncated"]=True
    if corruption=="fake-fuse":t["csb_safety_fuses"][next(iter(FUSES))]["tripped"]=True
    if corruption=="incomplete-profile":t["measurement"]["layer_profile"].pop()
    with pytest.raises(ValueError):
        checked_trace(res,p)


def test_post_does_not_silently_change_or_overwrite_a_query(monkeypatch):
    monkeypatch.setenv("HELM_PUBLIC_MODE","1")
    monkeypatch.setenv("HELM_UNFETTERED_ACCESS","0")
    monkeypatch.delenv("HELM_ENABLE_TRACE_COMPARISON",raising=False)
    key=secrets.token_hex(24)
    monkeypatch.setenv("HELM_OWNER_APPROVAL_TOKEN",key)
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_URL","https://worker.invalid")
    monkeypatch.setenv("HELM_OPT1_GPU_GATEWAY_TOKEN",secrets.token_hex(24))
    query="Track  movement"
    result=sample(prompt=query)
    calls=[]
    def fake(self,url,token,body,**kwargs):
        assert kwargs["owner_authorized"] is True
        calls.append(body)
        return result
    monkeypatch.setattr(option1.Option1AlwaysOnOrchestrator,"_post_json",fake)
    endpoint="/api/os/trace_topic_circuit"
    with TestClient(server.create_app()) as c:
        assert c.post(endpoint,json={"prompt":query}).status_code==403
        c.headers["X-HELM-Owner-Token"]=key
        for q in ({"prompt":"a"*601},{"prompt":True},{"topic_title":"a"*81},{"prompt":query,"topic":result}):
            assert c.post(endpoint,json=q).status_code==400
        assert not calls
        r=c.post(endpoint,json={"prompt":query})
        assert r.status_code==200 and r.headers["cache-control"]=="no-store"
        assert r.json()["comparison_enabled"] is False
        assert calls==[{"prompt":query,"topic_title":"","action":"trace_topic_circuit"}]
        assert c.post(endpoint,json={"prompt":"other"}).status_code==502
