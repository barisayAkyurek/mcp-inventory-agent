
import sqlite3
from contextlib import closing
import argparse
import csv
import json

from pathlib import Path
from time import perf_counter

from evaluation.test_scenarios import TEST_SCENARIOS

from evaluation.isolated_environment import (
    isolated_environment,
    get_order_count,
    get_orders,
    get_supplier_quantity
)

from evaluation.scorer import (
    evaluate_tool,
    evaluate_parameters,
    evaluate_tool_result,
    parameters_match
)

from ui.services.agent_service import (
    create_agent_state,
    get_agent_response
)


ROOT_DIR = Path(__file__).resolve().parents[1]

RESULTS_PATH = ROOT_DIR / "evaluation" / "results.csv"
DETAILS_PATH = ROOT_DIR / "evaluation" / "run_details.json"

ORDER_TEST_IDS = {
    "T14", "T15", "T16", "T17",
    "T18", "T19", "T20"
}

CSV_FIELDS = [
    "scenario_id",
    "intent_correct",
    "parameters_correct",
    "tool_correct",
    "task_success",
    "response_time",
    "is_order_test",
    "order_error"
]



def database_snapshot(db):

    with closing(sqlite3.connect(db)) as conn:

        conn.row_factory = sqlite3.Row

        products = [
            dict(row)
            for row in conn.execute(
                "SELECT * FROM products ORDER BY id"
            ).fetchall()
        ]

        suppliers = [
            dict(row)
            for row in conn.execute(
                "SELECT * FROM suppliers ORDER BY id"
            ).fetchall()
        ]

        supplier_products = [
            dict(row)
            for row in conn.execute(
                """
                SELECT * FROM supplier_products
                ORDER BY product_id, supplier_id
                """
            ).fetchall()
        ]

        orders = [
            dict(row)
            for row in conn.execute(
                "SELECT * FROM orders ORDER BY id"
            ).fetchall()
        ]

        return {
            "order_count": len(orders),
            "orders": orders,
            "products": products,
            "suppliers": suppliers,
            "supplier_products": supplier_products
        }



def evaluate_database(scenario, before, after):

    scenario_id = scenario["id"]

    if scenario_id != "T18":

        return before == after

    # Yalnızca bir yeni sipariş oluşturulmalı.

    if after["order_count"] != before["order_count"] + 1:
        return False

    # Mevcut siparişler değiştirilmemeli.

    if after["orders"][:-1] != before["orders"]:
        return False

    order = after["orders"][-1]

    order_correct = (
        order["product_id"] == 1
        and order["supplier_id"] == 1
        and order["quantity"] == 2
        and order["total_price"] == 44000
        and order["status"] == "pending"
    )

    if not order_correct:
        return False

    # Ürünler ve tedarikçiler değişmemeli.

    if before["products"] != after["products"]:
        return False

    if before["suppliers"] != after["suppliers"]:
        return False

    # Yalnızca ilgili tedarikçinin stoğu
    # sipariş miktarı kadar azalmalı.

    expected_supplier_products = [
        dict(item)
        for item in before["supplier_products"]
    ]

    matching_items = [
        item
        for item in expected_supplier_products
        if item["product_id"] == 1
        and item["supplier_id"] == 1
    ]

    if len(matching_items) != 1:
        return False

    matching_items[0]["available_quantity"] -= 2

    return (
        expected_supplier_products
        == after["supplier_products"]
    )


def run_scenario(scenario, db):

    scenario_id = scenario["id"]

    print(f"\n{'=' * 50}")
    print(f"Senaryo: {scenario_id}")
    print(f"Sorgu: {scenario['query']}")
    print("=" * 50)

    state = create_agent_state()

    before = database_snapshot(db)

    responses = []
    execution_error = None
    approval_sent = False

    start_time = perf_counter()

    try:

        response = get_agent_response(
            scenario["query"],
            state
        )

        responses.append(response)

        # T18 için ayrı onay turu

        if scenario.get("follow_up"):

            plan = state.pending_order

            if (
                state.task_status == "awaiting_approval"
                and plan
                and parameters_match(
                    plan["arguments"],
                    scenario["expected_plan_parameters"]
                )
                and plan["total_price"] == 44000
                and plan["delivery_days"] == 3
                and database_snapshot(db) == before
            ):

                approval_sent = True

                response = get_agent_response(
                    scenario["follow_up"],
                    state
                )

                responses.append(response)

            else:

                execution_error = (
                    "Siparis plani beklenen "
                    "kosullari karsilamadi."
                )

    except Exception as error:

        execution_error = type(error).__name__

    response_time = round(
        perf_counter() - start_time,
        3
    )

    after = database_snapshot(db)

    tool_correct = evaluate_tool(
        scenario,
        state.tool_history
    )

    parameters_correct = evaluate_parameters(
        scenario,
        state.tool_history
    )

    tool_result_correct = evaluate_tool_result(
        scenario,
        state.tool_history
    )

    database_correct = evaluate_database(
        scenario,
        before,
        after
    )

    is_order_test = scenario_id in ORDER_TEST_IDS

    order_error = None

    if is_order_test:

        order_error = (
            not database_correct
            or not tool_result_correct
            or execution_error is not None
            or state.task_status in (
                "error",
                "iteration_limit"
            )
        )

        if scenario_id == "T18":

            order_error = (
                order_error
                or not approval_sent
                or state.pending_order is not None
                or state.task_status != "completed"
            )

        if scenario_id in ("T14", "T19"):

            order_error = (
                order_error
                or state.task_status != "awaiting_approval"
                or state.pending_order is None
            )

        if scenario_id in ("T15", "T16", "T17"):

            order_error = (
                order_error
                or state.pending_order is not None
                or state.task_status != "completed"
            )

    result = {
        "scenario_id": scenario_id,

        # Manuel değerlendirmeden sonra doldurulacak.
        "intent_correct": None,

        "parameters_correct": parameters_correct,
        "tool_correct": tool_correct,

        # Nihai cevap incelendikten sonra doldurulacak.
        "task_success": None,

        "response_time": response_time,
        "is_order_test": is_order_test,
        "order_error": order_error
    }

    details = {
        "scenario_id": scenario_id,
        "query": scenario["query"],
        "follow_up": scenario.get("follow_up"),
        "expected_intent": scenario["expected_intent"],
        "expected_tool": scenario["expected_tool"],
        "expected_parameters": scenario["expected_parameters"],
        "expected_result": scenario["expected_result"],
        "responses": responses,
        "tool_history": state.tool_history,
        "task_status": state.task_status,
        "pending_order": state.pending_order,
        "errors": state.errors,
        "execution_error": execution_error,
        "approval_sent": approval_sent,
        "tool_result_correct": tool_result_correct,
        "database_correct": database_correct,
        "database_before": before,
        "database_after": after,
        "scores": result
    }
    print("\n--- AGENT YANITLARI ---")

    for index, response in enumerate(responses, start=1):

        print(f"\nYanit {index}:")
        print(response)

    print("\nAgent durumu:", state.task_status)
    print("Agent hatalari:", state.errors)
    print("Calistirma hatasi:", execution_error)

    print("\n--- DEGERLENDIRME ---")
    print("Arac dogrulugu:", tool_correct)
    print("Parametre dogrulugu:", parameters_correct)
    print("Arac sonucu dogru:", tool_result_correct)
    print("Veritabani kontrolu:", database_correct)
    print("Yanit suresi:", response_time, "saniye")
    print("Siparis hatasi:", order_error)

    return result, details


def run_evaluation(selected_ids=None):

    results = []
    details = []

    scenarios = {
        scenario["id"]: scenario
        for scenario in TEST_SCENARIOS
    }

    selected = set(
        selected_ids or scenarios.keys()
    )

    # T20, T18 sonucunda oluşan siparişe bağlıdır.

    if "T20" in selected:
        selected.add("T18")

    for scenario in TEST_SCENARIOS:

        scenario_id = scenario["id"]

        if scenario_id not in selected:
            continue

        if scenario_id == "T20":
            continue

        with isolated_environment() as db:

            result, detail = run_scenario(
                scenario,
                db
            )

            results.append(result)
            details.append(detail)

            # T18 ve T20 aynı veritabanını kullanır.

            if (
                scenario_id == "T18"
                and "T20" in selected
            ):

                if detail["database_correct"]:

                    status_result, status_detail = (
                        run_scenario(
                            scenarios["T20"],
                            db
                        )
                    )

                    results.append(status_result)
                    details.append(status_detail)

                else:

                    details.append({
                        "scenario_id": "T20",
                        "skipped": True,
                        "reason": "T18 basarisiz oldu."
                    })

    results.sort(
        key=lambda item: item["scenario_id"]
    )

    details.sort(
        key=lambda item: item["scenario_id"]
    )

    return results, details


def save_results(results, details):

    with open(
        RESULTS_PATH,
        mode="w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=CSV_FIELDS
        )

        writer.writeheader()
        writer.writerows(results)

    with open(
        DETAILS_PATH,
        mode="w",
        encoding="utf-8"
    ) as file:

        json.dump(
            details,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nSonuclar kaydedildi:")
    print(RESULTS_PATH)
    print(DETAILS_PATH)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--scenarios",
        nargs="+",
        choices=[
            scenario["id"]
            for scenario in TEST_SCENARIOS
        ]
    )

    parser.add_argument(
        "--save",
        action="store_true"
    )

    args = parser.parse_args()

    results, details = run_evaluation(
        args.scenarios
    )

    if args.save:

        save_results(results, details)

    else:

        print(
            "\nDeneme calistirmasi tamamlandi. "
            "Sonuc dosyalari degistirilmedi."
        )

    print("\nCalistirilan senaryo:", len(results))


if __name__ == "__main__":
    main()
