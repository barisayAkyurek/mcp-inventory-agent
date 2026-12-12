import pytest

from ui.services import evaluation_service


CSV_HEADER = (
    "scenario_id,intent_correct,parameters_correct,"
    "tool_correct,task_success,response_time,"
    "is_order_test,order_error\n"
)


def test_empty_csv(tmp_path, monkeypatch):

    csv_path = tmp_path / "results.csv"

    csv_path.write_text(
        CSV_HEADER,
        encoding="utf-8"
    )

    monkeypatch.setattr(
        evaluation_service,
        "RESULTS_PATH",
        csv_path
    )

    data = evaluation_service.get_evaluation_data()

    assert len(data["scenarios"]) == 20
    assert data["results"] == []
    assert data["metrics"]["total_tests"] == 0
    assert data["metrics"]["intent_accuracy"] is None


def test_missing_csv(tmp_path, monkeypatch):

    monkeypatch.setattr(
        evaluation_service,
        "RESULTS_PATH",
        tmp_path / "missing.csv"
    )

    assert evaluation_service.load_results() == []


def test_csv_with_results(tmp_path, monkeypatch):

    csv_path = tmp_path / "results.csv"

    csv_path.write_text(
        CSV_HEADER
        + "T01,true,true,true,true,2.0,false,\n"
        + "T18,true,false,true,false,4.0,true,true\n"
        + "T19,false,true,false,true,3.0,true,false\n",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        evaluation_service,
        "RESULTS_PATH",
        csv_path
    )

    data = evaluation_service.get_evaluation_data()

    metrics = data["metrics"]

    assert len(data["results"]) == 3
    assert metrics["total_tests"] == 3
    assert metrics["intent_accuracy"] == 66.67
    assert metrics["parameter_accuracy"] == 66.67
    assert metrics["tool_accuracy"] == 66.67
    assert metrics["task_success_rate"] == 66.67
    assert metrics["average_response_time"] == 3.0
    assert metrics["order_error_rate"] == 50.0


def test_invalid_boolean():

    with pytest.raises(ValueError):

        evaluation_service.parse_boolean("invalid")


def test_invalid_response_time():

    with pytest.raises(ValueError):

        evaluation_service.parse_float("invalid")


def test_missing_values():

    assert evaluation_service.parse_boolean("") is None
    assert evaluation_service.parse_boolean(None) is None
    assert evaluation_service.parse_float("") is None
    assert evaluation_service.parse_float(None) is None


def test_boolean_conversion():

    assert evaluation_service.parse_boolean("true") is True
    assert evaluation_service.parse_boolean("false") is False
    assert evaluation_service.parse_boolean("1") is True
    assert evaluation_service.parse_boolean("0") is False