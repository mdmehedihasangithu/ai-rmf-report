import ai_rmf_report
from ai_rmf_report import checks, inputs, report, rmf


def test_version_is_set():
    assert ai_rmf_report.__version__


def test_four_functions_in_order():
    assert rmf.FUNCTIONS == ("GOVERN", "MAP", "MEASURE", "MANAGE")
    assert set(rmf.FUNCTION_SUMMARIES) == set(rmf.FUNCTIONS)


def test_check_names_are_unique():
    assert len(set(checks.CHECK_NAMES)) == len(checks.CHECK_NAMES)
    assert len(set(inputs.MODEL_INFO_FIELDS)) == len(inputs.MODEL_INFO_FIELDS)


def test_default_mapping_file_ships_with_package():
    assert rmf.DEFAULT_MAPPING_PATH.exists()


def test_disclaimer_does_not_claim_compliance():
    text = report.DISCLAIMER.lower()
    assert "not a certification" in text
    assert "not endorsed by nist" in text


def test_check_result_defaults():
    r = checks.CheckResult("accuracy", {"roc_auc": 0.8})
    assert r.passed is None
    assert r.notes == ""
