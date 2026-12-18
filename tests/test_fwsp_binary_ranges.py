"""Browser byte seeks through the public, read-only FWSP cartridge endpoint."""
import hashlib
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
import helm_fwsp_neural_os as fwsp
from helm_ui.server import create_app


BASE = "/api/fwsp_os/stream/"
DATA = b"\x00\x08ftypabcdefghij"


@pytest.fixture()
def stream(monkeypatch):
    class Sample:
        assets = {"movie": True, "code": True, "changed": True, "bad": True}

        def recall_asset_fwsp(self, asset_id, **_):
            digest = hashlib.sha256(DATA).hexdigest()
            info = SimpleNamespace(
                tier="test", asset_id=asset_id, expected_sha256=digest, recalled_sha256=digest,
                bit_exact_match=asset_id != "bad", byte_length=len(DATA),
                mime_type="text/html" if asset_id == "code" else "video/mp4", fwsp_recall_ms=1,
            )
            return (DATA if asset_id != "changed" else DATA[::-1]), info

    monkeypatch.setattr(fwsp.FWSPNeuralAssetBank, "load_cartridge", staticmethod(lambda *a, **kw: Sample()))
    with TestClient(create_app()) as client:
        yield client


def test_full_metadata_and_partial(stream):
    full = stream.get(BASE + "movie")
    assert full.status_code == 200 and full.content == DATA
    meta = stream.head(BASE + "movie", headers={"Range": "bytes=1-3"})
    assert meta.status_code == 200 and not meta.content
    assert int(meta.headers["content-length"]) == len(DATA)
    assert meta.headers["etag"] == '"' + hashlib.sha256(DATA).hexdigest() + '"'
    cases = (("0-0", 0, 0), ("4-9", 4, 9), ("6-", 6, 15),
             ("9-99", 9, 15), ("-7", 9, 15), ("-30", 0, 15))
    for spec, first, last in cases:
        resp = stream.get(BASE + "movie", headers={"Range": "ByTeS=" + spec, "If-Range": meta.headers["etag"]})
        assert resp.status_code == 206
        assert resp.headers["accept-ranges"] == "bytes"
        assert resp.headers["content-range"] == f"bytes {first}-{last}/{len(DATA)}"
        assert resp.headers["content-length"] == str(last-first+1)
        assert resp.content == DATA[first:last+1]
        assert resp.headers["etag"] == meta.headers["etag"]


def test_invalid_and_unsupported_seek(stream):
    for spec in ("-0", "-", "7-5", "500-501", "0-b", "9"*250 + "-"):
        resp = stream.get(BASE + "movie", headers={"Range": "bytes=" + spec})
        assert resp.status_code == 416 and not resp.content
        assert resp.headers["content-range"] == f"bytes */{len(DATA)}"
    for params in ({"Range":"bytes=1-4,6-8"}, {"Range":"seconds=0-3"},
                   {"Range":"bytes=1-3", "If-Range":'"older"'}):
        resp = stream.get(BASE + "movie", headers=params)
        assert resp.status_code == 200 and resp.content == DATA
        assert "content-range" not in resp.headers


def test_integrity_and_scripts(stream):
    for key in ("changed","bad"):
        resp = stream.get(BASE + key, headers={"Range":"bytes=0-2"})
        assert resp.status_code == 502 and DATA[:3] not in resp.content
    assert stream.get(BASE + "missing").status_code == 404
    raw = stream.get(BASE + "code")
    assert raw.headers["content-type"] == "application/octet-stream"
    assert raw.headers["content-disposition"] == "attachment"
    assert raw.headers["x-content-type-options"] == "nosniff"
    assert "sandbox" in raw.headers["content-security-policy"]
