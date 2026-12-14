import numpy as np
import pytest

from dt081.ast_features import load_powershell_xml
from dt081.lmoments import lmoments4
from dt081.metrics import (threshold_for_fpr, threshold_metrics, threshold_youden,
                           tpr_at_fpr)


@pytest.mark.parametrize("seed", range(5))
def test_lmoments_match_lmoments3(seed):
    lm3 = pytest.importorskip("lmoments3")
    x = np.random.default_rng(seed).gamma(2.0, size=200)
    np.testing.assert_allclose(lmoments4(x), lm3.lmom_ratios(x, nmom=4), rtol=1e-9)


def test_lmoments_degenerate():
    assert lmoments4([]) == [0.0, 0.0, 0.0, 0.0]
    assert lmoments4([3, 3, 3, 3, 3]) == [3.0, 0.0, 0.0, 0.0]
    assert lmoments4([1, 2]) == [1.5, 0.0, 0.0, 0.0]


def test_threshold_for_fpr_respects_budget():
    rng = np.random.default_rng(0)
    y = np.r_[np.zeros(10000), np.ones(10000)]
    p = np.r_[rng.normal(0, 1, 10000), rng.normal(2, 1, 10000)]
    for target in (0.001, 0.01, 0.05):
        thr = threshold_for_fpr(y, p, target)
        assert threshold_metrics(y, p, thr)["fpr"] <= target
    assert 0 < tpr_at_fpr(y, p, 0.01) < 1


def test_youden_perfect_separation():
    y = np.array([0, 0, 1, 1])
    p = np.array([0.1, 0.2, 0.8, 0.9])
    m = threshold_metrics(y, p, threshold_youden(y, p))
    assert m["accuracy"] == 1.0


def test_broken_xml_is_reported_not_silently_dropped(tmp_path):
    """Negative test: XML hong phai nam trong danh sach loi."""
    (tmp_path / "benign").mkdir()
    (tmp_path / "malicious").mkdir()
    good = '<Node Type="ScriptBlockAst"><Node Type="NamedBlockAst"/><Node Type="CommandAst"/></Node>'
    (tmp_path / "benign" / "ok.xml").write_text(good, encoding="utf-8")
    (tmp_path / "malicious" / "bad.xml").write_text("<Node Type='x'><unclosed>", encoding="utf-8")
    X, y, names, _, _, errors = load_powershell_xml(tmp_path)
    assert len(X) == 1 and names == ["benign/ok.xml"]
    assert len(errors) == 1 and errors[0]["file"] == "malicious/bad.xml"
