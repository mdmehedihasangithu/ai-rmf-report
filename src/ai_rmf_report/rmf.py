"""The AI RMF structure and the mapping from this tool's checks to it.

The NIST AI Risk Management Framework (AI RMF 1.0, NIST AI 100-1) organizes
its Core into four functions: GOVERN, MAP, MEASURE and MANAGE, each divided
into categories and subcategories with IDs such as "MEASURE 2.x". This
module holds the four function names (a fixed fact) and loads the mapping
table ``rmf_mapping.yaml``, which says which function and category each
automated check and each documentation field supports.

The detailed category mapping is deliberately left for you to fill in from
the AI RMF document itself (see the TODO in ``rmf_mapping.yaml``). Quote
category IDs exactly as NIST AI 100-1 writes them, and cite the document.
A mapping is a claim that a check provides evidence relevant to a category;
it is not a claim that the category is satisfied.

Milestones: weeks 1-4 (mapping loader and validation), 9-12 (coverage).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

FUNCTIONS = ("GOVERN", "MAP", "MEASURE", "MANAGE")

# Plain-language paraphrases for report headings. Quote NIST's own wording
# (with a citation) in the report template if you prefer.
FUNCTION_SUMMARIES = {
    "GOVERN": "Policies, roles, and accountability for managing AI risk.",
    "MAP": "Context, intended use, and the risks that follow from them.",
    "MEASURE": "Testing, evaluation, and tracking of identified risks.",
    "MANAGE": "Prioritizing, responding to, and monitoring risks over time.",
}

DEFAULT_MAPPING_PATH = Path(__file__).with_name("rmf_mapping.yaml")
PLACEHOLDER = "TODO"


def load_mapping(path: str | Path | None = None) -> dict[str, dict[str, dict[str, Any]]]:
    """Load the mapping YAML (``DEFAULT_MAPPING_PATH`` when ``path`` is None)
    with ``yaml.safe_load`` (import yaml inside this function).

    Expected shape::

        checks:
          accuracy: {function: MEASURE, category: "..."}
        model_info:
          owner: {function: GOVERN, category: "..."}

    ``category`` may be a string or a list of strings. Return the parsed
    dict, with ``"checks"`` and ``"model_info"`` present (empty dicts if
    absent in the file). Raise ``ValueError`` if the file's top level is not
    a mapping.
    """
    raise NotImplementedError("load_mapping")


def validate_mapping(mapping: Mapping[str, Mapping[str, Mapping[str, Any]]],
                     check_names: Sequence[str],
                     info_fields: Sequence[str] = ()) -> list[str]:
    """List every problem in the mapping, one human-readable string per
    problem, each string containing the check or field name it concerns:

    - a name in ``check_names`` (under ``"checks"``) or in ``info_fields``
      (under ``"model_info"``) with no entry;
    - an entry whose ``function`` is not one of ``FUNCTIONS``;
    - an entry whose ``category`` is missing, empty, or still ``PLACEHOLDER``
      (or a list containing an empty value or ``PLACEHOLDER``).

    An entry with several problems yields several strings. An empty list
    means the mapping is ready for a release report.
    """
    raise NotImplementedError("validate_mapping")


def coverage(mapping: Mapping[str, Mapping[str, Mapping[str, Any]]],
             categories: Mapping[str, Sequence[str]]) -> dict[str, float]:
    """Share of the target AI RMF categories that the mapping provides
    evidence for.

    ``categories`` maps a function name to the category IDs the report is
    meant to address (you fill these in from the AI RMF). A category counts
    as covered if at least one entry under ``"checks"`` or ``"model_info"``
    has that ``function`` and lists that category. Return one value per
    function present in ``categories`` (functions with an empty list are
    left out) plus ``"overall"`` = covered / total over all listed
    categories. Categories in the mapping that are not listed are ignored.
    """
    raise NotImplementedError("coverage")
