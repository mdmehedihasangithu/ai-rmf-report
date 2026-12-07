"""Assemble check results and model documentation into a report organized
by the four AI RMF functions, and render it as Markdown or HTML.

Templates (jinja2) go in ``src/ai_rmf_report/templates/``
(``report.md.j2`` and ``report.html.j2``) and are loaded with
``jinja2.Environment(loader=jinja2.PackageLoader("ai_rmf_report", "templates"))``.
Use ``autoescape=True`` for HTML: model descriptions are untrusted text.
Every rendered report must include ``DISCLAIMER``.

Milestones: weeks 5-8 (template and rendering), 9-12 (reports for every tool).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .checks import CheckResult

DISCLAIMER = (
    "This report summarizes automated tests and model documentation, organized "
    "by the four functions of the NIST AI Risk Management Framework (AI RMF 1.0, "
    "NIST AI 100-1). It is not a certification of compliance with the framework "
    "or with any law, and it is not endorsed by NIST. Results apply only to the "
    "model version and data listed."
)
NOT_PROVIDED = "Not provided"


def build_report(model_info: Mapping[str, Any], results: Sequence[CheckResult],
                 mapping: Mapping[str, Mapping[str, Mapping[str, Any]]]) -> dict[str, Any]:
    """Group everything by AI RMF function.

    Return::

        {"model": dict(model_info),
         "sections": {"GOVERN": [...], "MAP": [...], "MEASURE": [...], "MANAGE": [...]},
         "unmapped": [names with no mapping entry],
         "disclaimer": DISCLAIMER}

    - ``sections`` has exactly the keys of ``rmf.FUNCTIONS``, in that order,
      even when a section is empty.
    - For each field in ``mapping["model_info"]`` (in mapping order), add
      ``{"name": field, "category": ..., "value": model_info value or
      NOT_PROVIDED}`` to the section of its function.
    - For each result (in the given order) with an entry in
      ``mapping["checks"]``, add ``{"name", "category", "metrics", "passed",
      "notes"}`` to its function's section; results without an entry go to
      ``unmapped`` by name.
    - Also add to ``unmapped`` every key of ``model_info`` that has no entry
      in ``mapping["model_info"]``.
    """
    raise NotImplementedError("build_report")


def render_markdown(report: Mapping[str, Any]) -> str:
    """Render ``report`` with ``templates/report.md.j2``.

    The output starts with the model name and version from
    ``report["model"]`` (or ``NOT_PROVIDED``), then has one level-2
    heading per function, in ``rmf.FUNCTIONS``
    order, each starting with the function name (for example
    ``## GOVERN`` or ``## GOVERN: policies and accountability``), lists every
    item under its function with its category, shows the unmapped names,
    and includes ``DISCLAIMER``.
    """
    raise NotImplementedError("render_markdown")


def render_html(report: Mapping[str, Any]) -> str:
    """Render ``report`` with ``templates/report.html.j2`` and autoescaping:
    one ``<h2>`` per function in ``rmf.FUNCTIONS`` order whose text starts
    with the function name, the same content as the Markdown version, and
    ``DISCLAIMER``. A self-contained page (inline CSS, no JavaScript)."""
    raise NotImplementedError("render_html")


def generate_report(model_info_path: str | Path, predictions_path: str | Path,
                    out_path: str | Path, mapping_path: str | Path | None = None,
                    reference_predictions_path: str | Path | None = None,
                    extra_results: Sequence[CheckResult] = (),
                    threshold: float = 0.5, fmt: str = "markdown") -> tuple[Path, float]:
    """End-to-end: load inputs, run the checks the inputs allow, build and
    render the report, and write it to ``out_path`` (UTF-8).

    - Always: ``accuracy`` from ``checks.accuracy_metrics``.
    - If the predictions have a ``group`` column: ``group_fairness`` from
      ``checks.group_gaps`` with ``y_pred = y_score >= threshold``.
    - If ``reference_predictions_path`` is given: ``drift_psi`` from
      ``checks.psi`` of the reference ``y_score`` against the current one.
    - Append ``extra_results`` (checks that need the model itself, such as
      noise robustness and explanation stability, run by the calling tool).
    - ``fmt`` is ``"markdown"`` or ``"html"``; raise ``ValueError`` otherwise.

    Return ``(Path(out_path), seconds)`` where ``seconds`` is the wall-clock
    time from start to finish (``time.perf_counter``), the "time to produce
    a report" measure in the evaluation.
    """
    raise NotImplementedError("generate_report")
