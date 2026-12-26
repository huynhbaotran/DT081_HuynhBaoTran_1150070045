import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from dt081.metrics import SortedScores, calibration_error, paired_bootstrap_fast, tpr_at_fpr


@pytest.mark.parametrize("decimals", [2, 8])  # 2 chu so -> nhieu diem trung nhau
def test_sorted_scores_match_sklearn(decimals):
    rng = np.random.default_rng(1)
    y = rng.integers(0, 2, 4000)
    p = np.round(np.clip(rng.normal(0.4 + 0.2 * y, 0.2), 0, 1), decimals)
    k = rng.integers(0, 4000, 4000)
    auc, tpr = SortedScores(y, p).evaluate(np.bincount(k, minlength=4000), 0.05)
    assert auc == pytest.approx(roc_auc_score(y[k], p[k]), abs=1e-12)
    assert tpr == pytest.approx(tpr_at_fpr(y[k], p[k], 0.05), abs=1e-12)


def test_paired_bootstrap_identical_scores_is_zero():
    rng = np.random.default_rng(0)
    y, p = rng.integers(0, 2, 500), rng.random(500)
    r = paired_bootstrap_fast(y, p, p, 20)
    assert r["delta_roc_auc"] == {"point": 0.0, "ci_low": 0.0, "ci_high": 0.0}


def test_calibration_error_extremes():
    assert calibration_error([1, 1, 0, 0], [1, 1, 0, 0]) == 0
    assert calibration_error([0, 0], [1, 1]) == 1
