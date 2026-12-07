"""Automated checks that produce the MEASURE evidence in a report.

Each check takes plain arrays (or a prediction function) so it works with a
model from any tool in the program, and returns a dict of numbers. Whether a
number is acceptable is a judgment for the model owner; set thresholds in
the report configuration and document them, rather than hard-coding them
here.

| Check | Question it answers |
|---|---|
| ``accuracy_metrics`` | How well does the model perform on held-out data? |
| ``noise_robustness`` | How much do scores move under small Gaussian input noise? |
| ``psi`` | Has the score (or a feature) distribution shifted since a reference period? |
| ``group_gaps`` | Do selection and error rates differ between groups? |
| ``explanation_stability`` | Do the most important features stay the same across retrains? |

scikit-learn and scipy are imported inside the functions that need them.

Milestone: weeks 1-4 (test suite).
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np

CHECK_NAMES = ("accuracy", "noise_robustness", "drift_psi", "group_fairness",
               "explanation_stability")


@dataclass
class CheckResult:
    """One check's outcome as it goes into a report.

    ``passed`` is None when no acceptance threshold was set for the check.
    """

    name: str
    metrics: dict[str, Any] = field(default_factory=dict)
    passed: bool | None = None
    notes: str = ""


def accuracy_metrics(y_true: Sequence[int], y_score: Sequence[float],
                     threshold: float = 0.5) -> dict[str, float]:
    """Return ``{"n", "positive_rate", "accuracy", "roc_auc", "brier"}``.

    - ``accuracy``: share of rows where ``int(y_score >= threshold)`` equals
      ``y_true``.
    - ``roc_auc``: ``sklearn.metrics.roc_auc_score``.
    - ``brier``: mean of ``(y_score - y_true) ** 2`` (only meaningful when
      scores are probabilities; say so in the report otherwise).
    """
    raise NotImplementedError("accuracy_metrics")


def noise_robustness(predict_fn: Callable[[Any], Sequence[float]], X, sigma: float = 0.1,
                     n_repeats: int = 5, seed: int = 0,
                     threshold: float = 0.5) -> dict[str, float]:
    """Score change under Gaussian feature noise.

    ``X`` is a 2-D numpy array (or a DataFrame of numeric columns; then call
    ``predict_fn`` with a DataFrame with the same columns). For each of
    ``n_repeats`` repeats, add noise ``N(0, (sigma * std_j)^2)`` to column
    ``j``, where ``std_j`` is the column's standard deviation in ``X``
    (``ddof=0``; a constant column gets no noise), using
    ``numpy.random.default_rng(seed)``. Compare ``predict_fn(noisy)`` with
    ``predict_fn(X)`` row by row and return:

    - ``mean_abs_change``: mean absolute score change over all rows and repeats;
    - ``flip_rate``: share of (row, repeat) pairs where the decision
      ``score >= threshold`` changes;
    - ``sigma``: the ``sigma`` used.
    """
    raise NotImplementedError("noise_robustness")


def psi(expected: Sequence[float], actual: Sequence[float],
        bins: int | Sequence[float] = 10, eps: float = 1e-4) -> float:
    """Population Stability Index of ``actual`` relative to ``expected``.

    - Bin edges: if ``bins`` is an int, the quantiles of ``expected`` at
      ``0, 1/bins, ..., 1`` with duplicate edges removed; otherwise
      ``bins`` is the sorted list of edges itself.
    - Bin ``k`` holds values in ``[edge_k, edge_{k+1})``, except that the
      last bin also holds its upper edge; values below the first edge go in
      the first bin and values above the last edge go in the last bin
      (``numpy.searchsorted`` on the inner edges with ``side="right"`` does
      exactly this).
    - ``e_k``, ``a_k`` = share of each sample in bin ``k``. Replace a share
      of 0 with ``eps`` (do not renormalize).
    - ``PSI = sum_k (a_k - e_k) * ln(a_k / e_k)``.

    A common rule of thumb reads PSI < 0.1 as stable and > 0.25 as a major
    shift; cite a source if you use it.
    """
    raise NotImplementedError("psi")


def group_gaps(y_true: Sequence[int], y_pred: Sequence[int],
               groups: Sequence) -> dict[str, Any]:
    """Selection and error rates per group, and the largest gaps.

    Return::

        {"by_group": {g: {"n", "selection_rate", "tpr", "fpr"}, ...},
         "selection_rate_gap": ..., "tpr_gap": ..., "fpr_gap": ...,
         "equalized_odds_gap": max(tpr_gap, fpr_gap)}

    ``selection_rate`` = mean of ``y_pred``; ``tpr`` = mean of ``y_pred``
    among rows with ``y_true == 1`` (NaN if the group has none); ``fpr`` =
    mean of ``y_pred`` among rows with ``y_true == 0`` (NaN if none). Each
    gap is max minus min over the groups where that rate is defined.
    Report group sizes alongside the gaps: rates from small groups are noisy.
    """
    raise NotImplementedError("group_gaps")


def explanation_stability(importances: np.ndarray, top_k: int = 5) -> dict[str, float]:
    """How stable feature importances are across retrains.

    ``importances`` has one row per retrained model (different seed or
    resample) and one column per feature, for example mean absolute SHAP
    values. Rank features by absolute importance. Over all pairs of rows,
    return:

    - ``mean_spearman`` and ``min_spearman``: Spearman rank correlation of
      the absolute importances (``scipy.stats.spearmanr``);
    - ``mean_top_k_jaccard``: mean Jaccard overlap of the ``top_k`` feature
      sets.

    Raise ``ValueError`` with fewer than two rows.
    """
    raise NotImplementedError("explanation_stability")
