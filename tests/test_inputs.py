import pytest

from ai_rmf_report import inputs


def test_missing_model_info_in_field_order():
    info = {"model_name": "credit-lgbm", "version": "", "owner": "risk-analytics team",
            "known_limitations": [], "extra_field": "ignored"}
    expected = [f for f in inputs.MODEL_INFO_FIELDS if f not in ("model_name", "owner")]
    assert inputs.missing_model_info(info) == expected


def test_load_model_info(tmp_path):
    pytest.importorskip("yaml")
    path = tmp_path / "model_info.yaml"
    path.write_text("model_name: fraud-arf\nversion: v0.1.0\nowner: payments-risk\n",
                    encoding="utf-8")
    info = inputs.load_model_info(path)
    assert info == {"model_name": "fraud-arf", "version": "v0.1.0", "owner": "payments-risk"}


def test_load_model_info_rejects_non_mapping(tmp_path):
    pytest.importorskip("yaml")
    path = tmp_path / "model_info.yaml"
    path.write_text("- a\n- b\n", encoding="utf-8")
    with pytest.raises(ValueError):
        inputs.load_model_info(path)


def test_load_predictions(tmp_path):
    path = tmp_path / "pred.csv"
    path.write_text("y_true,y_score,group\n1,0.9,A\n0,0.2,B\n0,0.4,A\n", encoding="utf-8")
    df = inputs.load_predictions(path)
    assert list(df["y_true"]) == [1, 0, 0]
    assert df["y_score"].dtype.kind == "f"
    assert list(df["group"]) == ["A", "B", "A"]


def test_load_predictions_requires_columns(tmp_path):
    path = tmp_path / "pred.csv"
    path.write_text("label,y_score\n1,0.9\n", encoding="utf-8")
    with pytest.raises(ValueError):
        inputs.load_predictions(path)


def test_load_predictions_requires_binary_labels(tmp_path):
    path = tmp_path / "pred.csv"
    path.write_text("y_true,y_score\n1,0.9\n2,0.1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        inputs.load_predictions(path)
