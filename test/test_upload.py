import os
import subprocess as sp
from unittest.mock import Mock

import pytest

from bioconda_utils.containers import upload


@pytest.mark.parametrize("explicit_token", [None, "explicit-test-token"])
def test_anaconda_upload_passes_token_only_in_child_environment(
    monkeypatch, tmp_path, explicit_token
):
    package = tmp_path / "example.conda"
    package.touch()
    monkeypatch.setenv("ANACONDA_TOKEN", "ci-test-token")
    monkeypatch.setenv("BINSTAR_API_TOKEN", "inherited-test-token")
    monkeypatch.setenv("ANACONDA_API_TOKEN", "another-test-token")
    run = Mock()
    monkeypatch.setattr(upload, "run", run)

    assert upload.anaconda_upload(package, token=explicit_token, label="test")

    token = explicit_token or "ci-test-token"
    run.assert_called_once_with(
        ["anaconda", "upload", str(package), "--label", "test"],
        env={**os.environ, "BINSTAR_API_TOKEN": token},
        secrets=[token],
        stdin=sp.DEVNULL,
    )
    assert os.environ["BINSTAR_API_TOKEN"] == "inherited-test-token"
