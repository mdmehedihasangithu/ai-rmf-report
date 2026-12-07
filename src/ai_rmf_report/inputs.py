"""Inputs from the other tools: a model description and a predictions table.

The GOVERN and MAP sections of a report come mostly from documentation that
people write, not from tests. Each tool supplies a short ``model_info.yaml``
with the fields in ``MODEL_INFO_FIELDS``. Missing fields are reported as
missing; they are never filled in automatically.

The MEASURE checks need a predictions table (CSV) exported by the tool:
one row per test example with ``y_true``, ``y_score``, and optionally
``group`` (a fairness grouping such as an age band, never a direct
identifier) and ``period`` (for drift).

Milestone: weeks 1-4.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

MODEL_INFO_FIELDS = (
    "model_name",
    "version",
    "source_tool",
    "owner",
    "human_oversight",
    "intended_use",
    "out_of_scope_uses",
    "training_data",
    "known_limitations",
    "monitoring_plan",
    "incident_response",
)

REQUIRED_PREDICTION_COLUMNS = ("y_true", "y_score")
OPTIONAL_PREDICTION_COLUMNS = ("group", "period")


def load_model_info(path: str | Path) -> dict[str, Any]:
    """Read a model description YAML with ``yaml.safe_load`` (import yaml
    inside this function) and return it as a dict. Raise ``ValueError`` if
    the top level is not a mapping. Do not fill in missing fields."""
    raise NotImplementedError("load_model_info")


def missing_model_info(info: dict[str, Any]) -> list[str]:
    """Fields of ``MODEL_INFO_FIELDS`` (in that order) that are absent, None,
    or empty (empty string, list or dict) in ``info``."""
    raise NotImplementedError("missing_model_info")


def load_predictions(path: str | Path) -> pd.DataFrame:
    """Read a predictions CSV.

    - Raise ``ValueError`` if a column in ``REQUIRED_PREDICTION_COLUMNS`` is
      missing or if ``y_true`` contains values other than 0 and 1.
    - Return ``y_true`` as int and ``y_score`` as float; keep any other
      columns unchanged.
    """
    raise NotImplementedError("load_predictions")
