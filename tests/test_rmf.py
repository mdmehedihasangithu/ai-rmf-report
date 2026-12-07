import pytest

from ai_rmf_report import checks, inputs, rmf


def test_skeleton_mapping_lists_every_check_and_field():
    yaml = pytest.importorskip("yaml")
    data = yaml.safe_load(rmf.DEFAULT_MAPPING_PATH.read_text(encoding="utf-8"))
    assert set(data["checks"]) == set(checks.CHECK_NAMES)
    assert set(data["model_info"]) == set(inputs.MODEL_INFO_FIELDS)
    for section in ("checks", "model_info"):
        for entry in data[section].values():
            assert entry["function"] in rmf.FUNCTIONS


def test_load_mapping_default_and_custom(tmp_path):
    pytest.importorskip("yaml")
    default = rmf.load_mapping()
    assert set(default["checks"]) == set(checks.CHECK_NAMES)
    path = tmp_path / "m.yaml"
    path.write_text("checks:\n  accuracy: {function: MEASURE, category: M-1}\n", encoding="utf-8")
    custom = rmf.load_mapping(path)
    assert custom["checks"]["accuracy"] == {"function": "MEASURE", "category": "M-1"}
    assert custom["model_info"] == {}


def test_load_mapping_rejects_non_mapping(tmp_path):
    pytest.importorskip("yaml")
    path = tmp_path / "bad.yaml"
    path.write_text("- just\n- a list\n", encoding="utf-8")
    with pytest.raises(ValueError):
        rmf.load_mapping(path)


def test_validate_mapping_finds_each_problem():
    mapping = {
        "checks": {
            "accuracy": {"function": "MEASURE", "category": ["M-1", "M-2"]},
            "drift_psi": {"function": "MEASUREMENT", "category": "M-3"},   # bad function
            "group_fairness": {"function": "MEASURE", "category": "TODO"},  # placeholder
        },
        "model_info": {"owner": {"function": "GOVERN", "category": "G-1"}},
    }
    problems = rmf.validate_mapping(
        mapping, check_names=["accuracy", "drift_psi", "group_fairness", "noise_robustness"],
        info_fields=["owner"])
    assert len(problems) == 3
    for name in ("drift_psi", "group_fairness", "noise_robustness"):
        assert any(name in p for p in problems)


def test_validate_mapping_clean():
    mapping = {"checks": {"accuracy": {"function": "MEASURE", "category": "M-1"}},
               "model_info": {}}
    assert rmf.validate_mapping(mapping, check_names=["accuracy"]) == []


def test_skeleton_mapping_is_not_ready_until_filled_in():
    pytest.importorskip("yaml")
    problems = rmf.validate_mapping(rmf.load_mapping(), checks.CHECK_NAMES,
                                    inputs.MODEL_INFO_FIELDS)
    # every entry still has category TODO
    assert len(problems) == len(checks.CHECK_NAMES) + len(inputs.MODEL_INFO_FIELDS)


def test_coverage_by_function():
    # Placeholder IDs: the real ones come from the AI RMF document.
    categories = {"GOVERN": ["G-1", "G-2"], "MEASURE": ["M-1", "M-2"], "MANAGE": ["X-1"], "MAP": []}
    mapping = {
        "checks": {
            "accuracy": {"function": "MEASURE", "category": ["M-1"]},
            "drift_psi": {"function": "MANAGE", "category": "X-1"},
            "stray": {"function": "MEASURE", "category": "M-9"},      # not a target: ignored
            "wrong_fn": {"function": "GOVERN", "category": "M-2"},    # M-2 is a MEASURE target
        },
        "model_info": {"owner": {"function": "GOVERN", "category": "G-1"}},
    }
    cov = rmf.coverage(mapping, categories)
    assert set(cov) == {"GOVERN", "MEASURE", "MANAGE", "overall"}
    assert cov["GOVERN"] == pytest.approx(0.5)
    assert cov["MEASURE"] == pytest.approx(0.5)
    assert cov["MANAGE"] == pytest.approx(1.0)
    assert cov["overall"] == pytest.approx(3 / 5)
