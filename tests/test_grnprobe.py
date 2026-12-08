import json
import os
import sys

import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analysis
import grnprobe as gp
import run_extension


def test_identical_channels_have_zero_distance():
    x = torch.ones(16, 1).repeat(1, 4)
    assert gp.channel_cosine_distance(x) == pytest.approx(0.0, abs=1e-12)


def test_orthogonal_channels_include_diagonal():
    x = torch.eye(2)
    assert gp.channel_cosine_distance(x) == pytest.approx(0.25)


def test_opposite_channels():
    x = torch.tensor([[1.0, -1.0], [2.0, -2.0]])
    assert gp.channel_cosine_distance(x) == pytest.approx(0.5)


def test_grn_zeroed_is_identity_and_restores():
    from timm.layers.grn import GlobalResponseNorm
    grn = GlobalResponseNorm(8)
    with torch.no_grad():
        grn.weight.normal_()
        grn.bias.normal_()

    class M(torch.nn.Module):
        pass
    mlp = torch.nn.Module()
    mlp.grn = grn
    model = M()
    model.blocks = [type("B", (), {"mlp": mlp})()]
    x = torch.randn(1, 3, 3, 8)
    before = grn(x).clone()
    saved = gp.set_grn(model, enabled=False)
    assert torch.equal(grn(x), x)
    gp.set_grn(model, enabled=True, saved=saved)
    assert torch.equal(grn(x), before)


def test_mcnemar_counts():
    r = analysis.mcnemar_exact([1, 1, 0, 1], [0, 1, 1, 0])
    assert (r["on_only"], r["off_only"], r["discordant"]) == (2, 1, 3)


def test_classify_labels():
    assert analysis.classify([0.03, 0.05], 10) == "H1 diversity"
    assert analysis.classify([-0.005, 0.005], 10) == "H0 scale only"
    assert analysis.classify([-0.005, 0.005], 1) == "H2 redundant"
    assert analysis.classify([0.0, 0.05], 10) == "inconclusive"


def test_preflight_refuses_changed_seal(tmp_path):
    (tmp_path / "f.txt").write_text("a")
    (tmp_path / "results").mkdir()
    (tmp_path / "results/freeze.json").write_text(json.dumps({"files": {"f.txt": "0" * 64}}))
    with pytest.raises(SystemExit):
        run_extension.preflight(str(tmp_path), str(tmp_path / "out"))


def test_preflight_refuses_existing_results(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results/freeze.json").write_text(json.dumps({"files": {}}))
    out = tmp_path / "out"
    out.mkdir()
    (out / "results.json").write_text("{}")
    with pytest.raises(SystemExit):
        run_extension.preflight(str(tmp_path), str(out))
