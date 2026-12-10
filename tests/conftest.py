"""Shared guard for everything under tests/: no test may reach cloud storage.

The cognitive loop takes its memory-bucket name from HELM_OPT1_S3_BUCKET when an instance is created and, when a
name is set and the AWS SDK is installed, reads its state files from that bucket and writes them back. A shell
that is set up to run the live system has both, so without this guard the tests would read the real memory
bucket, and a test that files a directive would write to it.
"""
from __future__ import annotations

import pytest


def block_cloud_storage(monkeypatch) -> None:
    """Remove the bucket name and the storage client for the rest of the current test."""
    monkeypatch.delenv("HELM_OPT1_S3_BUCKET", raising=False)
    # Imported here, not when this file is loaded, so the import order of the test modules stays as it was.
    import helm_cognitive_os_loop as cog

    # Also covers a loop instance that was created before the variable was removed: every storage call in the
    # loop is skipped when the client module is missing.
    monkeypatch.setattr(cog, "_BOTO3", None)


@pytest.fixture(autouse=True)
def _no_cloud_storage(monkeypatch):
    block_cloud_storage(monkeypatch)


@pytest.fixture
def cloud_storage_guard():
    """The guard itself, for the test that checks it against a shell with a bucket name and an SDK."""
    return block_cloud_storage
