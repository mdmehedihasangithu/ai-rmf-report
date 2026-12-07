import re

import pytest

from ai_rmf_report import report, rmf
from ai_rmf_report.checks import CheckResult

MAPPING = {
    "checks": {
        "accuracy": {"function": "MEASURE", "category": "M-1"},
        "drift_psi": {"function": "MANAGE", "category": "X-1"},
    },
    "model_info": {
        "owner": {"function": "GOVERN", "category": "G-1"},
        "intended_use": {"function": "MAP", "category": "P-1"},
    },
}

INFO = {"model_name": "credit-lgbm <b>v2</b>", "owner": "risk-analytics team"}

RESULTS = [
    CheckResult("accuracy", {"roc_auc": 0.81}),
    CheckResult("drift_psi", {"psi": 0.04}, passed=True),
    CheckResult("custom_check", {"value": 1.0}),
]


def test_build_report_groups_by_function():
    r = report.build_report(INFO, RESULTS, MAPPING)
    assert list(r["sections"]) == list(rmf.FUNCTIONS)
    assert [i["name"] for i in r["sections"]["GOVERN"]] == ["owner"]
    assert r["sections"]["GOVERN"][0]["value"] == "risk-analytics team"
    assert r["sections"]["MAP"][0]["value"] == report.NOT_PROVIDED      # intended_use missing
    assert [i["name"] for i in r["sections"]["MEASURE"]] == ["accuracy"]
    assert r["sections"]["MEASURE"][0]["metrics"] == {"roc_auc": 0.81}
    assert [i["name"] for i in r["sections"]["MANAGE"]] == ["drift_psi"]
    assert r["sections"]["MANAGE"][0]["passed"] is True
    assert "custom_check" in r["unmapped"]
    assert "model_name" in r["unmapped"]
    assert r["disclaimer"] == report.DISCLAIMER


def test_markdown_has_function_headings_in_order():
    pytest.importorskip("jinja2")
    text = report.render_markdown(report.build_report(INFO, RESULTS, MAPPING))
    lines = text.splitlines()
    positions = []
    for f in rmf.FUNCTIONS:
        matches = [i for i, line in enumerate(lines) if line.startswith(f"## {f}")]
        assert len(matches) == 1, f
        positions.append(matches[0])
    assert positions == sorted(positions)
    assert report.DISCLAIMER in text
    assert "accuracy" in text and "custom_check" in text


def test_html_escapes_and_orders_sections():
    pytest.importorskip("jinja2")
    page = report.render_html(report.build_report(INFO, RESULTS, MAPPING))
    positions = []
    for f in rmf.FUNCTIONS:
        m = re.search(rf"<h2[^>]*>\s*{f}", page)
        assert m is not None, f
        positions.append(m.start())
    assert positions == sorted(positions)
    assert "&lt;b&gt;v2&lt;/b&gt;" in page
    assert "<b>v2</b>" not in page
    assert report.DISCLAIMER in page


def _write_inputs(tmp_path):
    (tmp_path / "model_info.yaml").write_text(
        "model_name: fraud-arf\nversion: v0.1.0\nowner: payments-risk\n", encoding="utf-8")
    rows = ["y_true,y_score,group"]
    for i in range(40):
        y = int(i % 4 == 0)
        rows.append(f"{y},{0.8 if y else 0.2 + 0.01 * (i % 7)},{'A' if i % 2 else 'B'}")
    (tmp_path / "pred.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (tmp_path / "mapping.yaml").write_text(
        "checks:\n"
        "  accuracy: {function: MEASURE, category: M-1}\n"
        "  group_fairness: {function: MEASURE, category: M-2}\n"
        "model_info:\n"
        "  owner: {function: GOVERN, category: G-1}\n", encoding="utf-8")


def test_generate_report_end_to_end(tmp_path):
    pytest.importorskip("jinja2")
    pytest.importorskip("yaml")
    pytest.importorskip("sklearn")
    _write_inputs(tmp_path)
    out, seconds = report.generate_report(
        tmp_path / "model_info.yaml", tmp_path / "pred.csv", tmp_path / "report.md",
        mapping_path=tmp_path / "mapping.yaml")
    text = out.read_text(encoding="utf-8")
    assert out == tmp_path / "report.md"
    assert seconds >= 0
    assert report.DISCLAIMER in text
    assert "## MEASURE" in text
    assert "group_fairness" in text


def test_generate_report_rejects_unknown_format(tmp_path):
    pytest.importorskip("jinja2")
    pytest.importorskip("yaml")
    pytest.importorskip("sklearn")
    _write_inputs(tmp_path)
    with pytest.raises(ValueError):
        report.generate_report(tmp_path / "model_info.yaml", tmp_path / "pred.csv",
                               tmp_path / "report.pdf", mapping_path=tmp_path / "mapping.yaml",
                               fmt="pdf")
