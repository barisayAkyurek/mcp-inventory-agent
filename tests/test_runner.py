
from copy import deepcopy

from evaluation.runner import (
    database_snapshot,
    evaluate_database,
    run_scenario,
    run_evaluation,
    save_results
)

from evaluation.isolated_environment import (
    isolated_environment
)

from evaluation.test_scenarios import TEST_SCENARIOS

from evaluation import runner


SCENARIOS = {
    scenario["id"]: scenario
    for scenario in TEST_SCENARIOS
}


def test_database_snapshot():

    with isolated_environment() as db:

        snapshot = database_snapshot(db)

        assert snapshot["order_count"] == 0
        assert len(snapshot["products"]) == 8
        assert len(snapshot["suppliers"]) == 3
        assert len(snapshot["supplier_products"]) == 12


def test_unchanged_database():

    with isolated_environment() as db:

        before = database_snapshot(db)
        after = database_snapshot(db)

        assert evaluate_database(
            SCENARIOS["T01"],
            before,
            after
        )


def test_unexpected_product_change():

    with isolated_environment() as db:

        before = database_snapshot(db)
        after = deepcopy(before)

        after["products"][0]["stock"] += 1

        assert not evaluate_database(
            SCENARIOS["T01"],
            before,
            after
        )


def test_unexpected_supplier_stock_change():

    with isolated_environment() as db:

        before = database_snapshot(db)
        after = deepcopy(before)

        after["supplier_products"][-1][
            "available_quantity"
        ] -= 1

        assert not evaluate_database(
            SCENARIOS["T19"],
            before,
            after
        )


def test_unexpected_order_creation():

    with isolated_environment() as db:

        before = database_snapshot(db)
        after = deepcopy(before)

        after["order_count"] = 1

        after["orders"].append({
            "id": 1,
            "product_id": 1,
            "supplier_id": 1,
            "quantity": 2,
            "total_price": 44000,
            "status": "pending"
        })

        assert not evaluate_database(
            SCENARIOS["T19"],
            before,
            after
        )


def create_expected_order_snapshot(before):

    after = deepcopy(before)

    after["order_count"] += 1

    after["orders"].append({
        "id": 1,
        "product_id": 1,
        "supplier_id": 1,
        "quantity": 2,
        "total_price": 44000,
        "status": "pending"
    })

    for item in after["supplier_products"]:

        if (
            item["product_id"] == 1
            and item["supplier_id"] == 1
        ):

            item["available_quantity"] -= 2

    return after


def test_correct_order_creation():

    with isolated_environment() as db:

        before = database_snapshot(db)

        after = create_expected_order_snapshot(
            before
        )

        assert evaluate_database(
            SCENARIOS["T18"],
            before,
            after
        )


def test_wrong_order_quantity():

    with isolated_environment() as db:

        before = database_snapshot(db)

        after = create_expected_order_snapshot(
            before
        )

        after["orders"][0]["quantity"] = 3

        assert not evaluate_database(
            SCENARIOS["T18"],
            before,
            after
        )


def test_wrong_order_price():

    with isolated_environment() as db:

        before = database_snapshot(db)

        after = create_expected_order_snapshot(
            before
        )

        after["orders"][0]["total_price"] = 45000

        assert not evaluate_database(
            SCENARIOS["T18"],
            before,
            after
        )


def test_wrong_supplier_stock_update():

    with isolated_environment() as db:

        before = database_snapshot(db)

        after = create_expected_order_snapshot(
            before
        )

        for item in after["supplier_products"]:

            if (
                item["product_id"] == 1
                and item["supplier_id"] == 1
            ):

                item["available_quantity"] -= 1

        assert not evaluate_database(
            SCENARIOS["T18"],
            before,
            after
        )


def test_run_scenario(monkeypatch):

    def fake_agent_response(message, state):

        state.start_turn(message)

        state.tool_history.append({
            "turn": state.turn_count,
            "tool": "search_products",
            "arguments": {
                "query": "Laptop"
            },
            "result": {
                "structuredContent": {
                    "result": [{"id": 1}]
                },
                "isError": False
            }
        })

        state.task_status = "completed"

        return "Laptop ürünü bulundu."

    monkeypatch.setattr(
        runner,
        "get_agent_response",
        fake_agent_response
    )

    with isolated_environment() as db:

        result, details = run_scenario(
            SCENARIOS["T01"],
            db
        )

        assert result["tool_correct"] is True
        assert result["parameters_correct"] is True
        assert result["intent_correct"] is None
        assert result["task_success"] is None
        assert result["response_time"] >= 0

        assert details["tool_result_correct"] is True
        assert details["database_correct"] is True


def test_execution_error(monkeypatch):

    def fake_agent_response(message, state):

        raise RuntimeError("Test error")

    monkeypatch.setattr(
        runner,
        "get_agent_response",
        fake_agent_response
    )

    with isolated_environment() as db:

        result, details = run_scenario(
            SCENARIOS["T01"],
            db
        )

        assert result["tool_correct"] is False
        assert result["parameters_correct"] is False

        assert details["execution_error"] == (
            "RuntimeError"
        )

        assert details["database_correct"] is True


def test_save_results(tmp_path, monkeypatch):

    csv_path = tmp_path / "results.csv"
    json_path = tmp_path / "run_details.json"

    monkeypatch.setattr(
        runner,
        "RESULTS_PATH",
        csv_path
    )

    monkeypatch.setattr(
        runner,
        "DETAILS_PATH",
        json_path
    )

    results = [{
        "scenario_id": "T01",
        "intent_correct": None,
        "parameters_correct": True,
        "tool_correct": True,
        "task_success": None,
        "response_time": 3.5,
        "is_order_test": False,
        "order_error": None
    }]

    details = [{
        "scenario_id": "T01",
        "database_correct": True
    }]

    save_results(results, details)

    assert csv_path.exists()
    assert json_path.exists()

    assert "T01" in csv_path.read_text(
        encoding="utf-8"
    )

    assert "T01" in json_path.read_text(
        encoding="utf-8"
    )


def test_order_status_dependency(monkeypatch):

    executed = []

    def fake_run_scenario(scenario, db):

        executed.append(
            (scenario["id"], db)
        )

        return (
            {"scenario_id": scenario["id"]},
            {
                "scenario_id": scenario["id"],
                "database_correct": True
            }
        )

    monkeypatch.setattr(
        runner,
        "run_scenario",
        fake_run_scenario
    )

    results, details = run_evaluation(["T20"])

    assert len(results) == 2

    assert executed[0][0] == "T18"
    assert executed[1][0] == "T20"

    assert executed[0][1] == executed[1][1]


def test_failed_order_skips_status(monkeypatch):

    executed = []

    def fake_run_scenario(scenario, db):

        executed.append(scenario["id"])

        return (
            {"scenario_id": scenario["id"]},
            {
                "scenario_id": scenario["id"],
                "database_correct": False
            }
        )

    monkeypatch.setattr(
        runner,
        "run_scenario",
        fake_run_scenario
    )

    results, details = run_evaluation(["T20"])

    assert executed == ["T18"]
    assert len(results) == 1

    skipped = next(
        item for item in details
        if item["scenario_id"] == "T20"
    )

    assert skipped["skipped"] is True
