import math

import numpy as np
import pytest

from ai_rmf_report import checks


def test_accuracy_metrics_hand_computed():
    pytest.importorskip("sklearn")
    y = [0, 0, 1, 1]
    s = [0.1, 0.6, 0.4, 0.9]
    m = checks.accuracy_metrics(y, s, threshold=0.5)
    assert m["n"] == 4
    assert m["positive_rate"] == pytest.approx(0.5)
    assert m["accuracy"] == pytest.approx(0.5)        # predictions [0, 1, 0, 1]
    assert m["roc_auc"] == pytest.approx(0.75)        # 3 of 4 pairs ordered correctly
    assert m["brier"] == pytest.approx(0.185)         # (0.01 + 0.36 + 0.36 + 0.01) / 4


def _linear(X):
    return X[:, 0] * 1.0 + X[:, 1] * 3.0


def test_noise_robustness_scales_noise_by_column_std():
    # Column 0 is +1/-1 (std 1); column 1 is constant (std 0, so no noise).
    # Score change = sigma * N(0, 1), so E|change| = sigma * sqrt(2 / pi).
    X = np.tile([[1.0, 5.0], [-1.0, 5.0]], (250, 1))
    r = checks.noise_robustness(_linear, X, sigma=0.1, n_repeats=5, seed=0)
    assert r["mean_abs_change"] == pytest.approx(0.1 * math.sqrt(2 / math.pi), rel=0.1)
    assert r["flip_rate"] == 0.0                      # scores 14 and 16, far from 0.5
    assert r["sigma"] == 0.1


def test_noise_robustness_zero_for_constant_model():
    X = np.random.default_rng(0).normal(size=(50, 3))
    r = checks.noise_robustness(lambda Z: np.full(len(Z), 0.3), X, sigma=1.0)
    assert r["mean_abs_change"] == 0.0
    assert r["flip_rate"] == 0.0


def test_noise_robustness_flip_rate():
    # Scores 0.4 / 0.6 (std 0.1); sigma 1.0 gives noise N(0, 0.1^2).
    # A decision flips when the noise exceeds 0.1 in the right direction:
    # P(Z > 1) = 0.1587 for either score.
    X = np.tile([[0.4], [0.6]], (500, 1))
    r = checks.noise_robustness(lambda Z: Z[:, 0], X, sigma=1.0, n_repeats=5, seed=1)
    assert r["flip_rate"] == pytest.approx(0.1587, abs=0.03)


def test_psi_hand_computed():
    # Edges [0, 0.5, 1]: expected shares [0.5, 0.5], actual shares [0.75, 0.25].
    # PSI = 0.25 * ln(1.5) + (-0.25) * ln(0.5) = 0.25 * ln(3)
    value = checks.psi([0.1, 0.2, 0.6, 0.7], [0.1, 0.2, 0.3, 0.6], bins=[0.0, 0.5, 1.0])
    assert value == pytest.approx(0.25 * math.log(3))


def test_psi_replaces_empty_bins_with_eps():
    # Expected shares [1, 0] -> [1, 1e-4]; actual shares [0.5, 0.5].
    value = checks.psi([0.1, 0.2, 0.3, 0.4], [0.1, 0.2, 0.6, 0.7], bins=[0.0, 0.5, 1.0], eps=1e-4)
    expected = (0.5 - 1.0) * math.log(0.5 / 1.0) + (0.5 - 1e-4) * math.log(0.5 / 1e-4)
    assert value == pytest.approx(expected)


def test_psi_clips_values_outside_edges():
    # -5 joins the first bin and 9 joins the last, so the shares are unchanged.
    value = checks.psi([0.1, 0.6], [-5.0, 9.0], bins=[0.0, 0.5, 1.0])
    assert value == pytest.approx(0.0)


def test_psi_quantile_bins():
    rng = np.random.default_rng(0)
    x = rng.normal(size=5000)
    assert checks.psi(x, x, bins=10) == pytest.approx(0.0)
    small = checks.psi(x, x + 0.1, bins=10)
    large = checks.psi(x, x + 1.0, bins=10)
    assert 0.0 < small < large


def test_group_gaps_hand_computed():
    y_true = [1, 1, 1, 0, 1, 0, 0, 0]
    y_pred = [1, 1, 0, 1, 1, 1, 0, 0]
    groups = ["A"] * 4 + ["B"] * 4
    # A: selection 3/4, TPR 2/3, FPR 1/1. B: selection 2/4, TPR 1/1, FPR 1/3.
    g = checks.group_gaps(y_true, y_pred, groups)
    assert g["by_group"]["A"]["n"] == 4
    assert g["by_group"]["A"]["selection_rate"] == pytest.approx(0.75)
    assert g["by_group"]["A"]["tpr"] == pytest.approx(2 / 3)
    assert g["by_group"]["A"]["fpr"] == pytest.approx(1.0)
    assert g["by_group"]["B"]["selection_rate"] == pytest.approx(0.5)
    assert g["by_group"]["B"]["tpr"] == pytest.approx(1.0)
    assert g["by_group"]["B"]["fpr"] == pytest.approx(1 / 3)
    assert g["selection_rate_gap"] == pytest.approx(0.25)
    assert g["tpr_gap"] == pytest.approx(1 / 3)
    assert g["fpr_gap"] == pytest.approx(2 / 3)
    assert g["equalized_odds_gap"] == pytest.approx(2 / 3)


def test_group_gaps_skips_undefined_rates():
    # Group C has no positives, so its TPR is undefined and left out of the gap.
    y_true = [1, 1, 1, 0, 1, 0, 0, 0, 0, 0]
    y_pred = [1, 1, 0, 1, 1, 1, 0, 0, 1, 0]
    groups = ["A"] * 4 + ["B"] * 4 + ["C"] * 2
    g = checks.group_gaps(y_true, y_pred, groups)
    assert math.isnan(g["by_group"]["C"]["tpr"])
    assert g["by_group"]["C"]["fpr"] == pytest.approx(0.5)
    assert g["tpr_gap"] == pytest.approx(1 / 3)
    assert g["fpr_gap"] == pytest.approx(2 / 3)


def test_explanation_stability_hand_computed():
    pytest.importorskip("scipy")
    imp = np.array([[4.0, 3.0, 2.0, 1.0],
                    [4.0, 3.0, 2.0, 1.0],
                    [1.0, 2.0, 3.0, 4.0]])
    # Spearman over pairs: (1,2) = 1, (1,3) = -1, (2,3) = -1.
    # Top-2 sets: {0,1}, {0,1}, {2,3} -> Jaccard 1, 0, 0.
    s = checks.explanation_stability(imp, top_k=2)
    assert s["mean_spearman"] == pytest.approx(-1 / 3)
    assert s["min_spearman"] == pytest.approx(-1.0)
    assert s["mean_top_k_jaccard"] == pytest.approx(1 / 3)


def test_explanation_stability_uses_absolute_values():
    pytest.importorskip("scipy")
    imp = np.array([[4.0, -3.0, 2.0, 1.0],
                    [4.0, 3.0, 2.0, 1.0]])
    s = checks.explanation_stability(imp, top_k=2)
    assert s["mean_spearman"] == pytest.approx(1.0)
    assert s["mean_top_k_jaccard"] == pytest.approx(1.0)


def test_explanation_stability_needs_two_runs():
    pytest.importorskip("scipy")
    with pytest.raises(ValueError):
        checks.explanation_stability(np.array([[1.0, 2.0]]))
