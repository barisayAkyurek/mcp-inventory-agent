
import csv
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


from evaluation.metrics import calculate_all_metrics
from evaluation.test_scenarios import TEST_SCENARIOS


RESULTS_PATH = ROOT_DIR / "evaluation" / "results.csv"


def parse_boolean(value):

    if value is None:
        return None

    value = str(value).strip().lower()

    if value in ("true", "1"):
        return True

    if value in ("false", "0"):
        return False

    if not value:
        return None

    raise ValueError(f"Geçersiz boolean değer: {value}")


def parse_float(value):

    if value is None or not str(value).strip():
        return None

    return float(value)


def load_results():

    if not RESULTS_PATH.exists():
        return []

    results = []

    with open(
        RESULTS_PATH,
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            results.append({
                "scenario_id": row["scenario_id"],

                "intent_correct":
                    parse_boolean(row["intent_correct"]),

                "parameters_correct":
                    parse_boolean(row["parameters_correct"]),

                "tool_correct":
                    parse_boolean(row["tool_correct"]),

                "task_success":
                    parse_boolean(row["task_success"]),

                "response_time":
                    parse_float(row["response_time"]),

                "is_order_test":
                    parse_boolean(row["is_order_test"]),

                "order_error":
                    parse_boolean(row["order_error"])
            })

    return results


def get_evaluation_data():

    results = load_results()

    return {
        "scenarios": TEST_SCENARIOS,
        "results": results,
        "metrics": calculate_all_metrics(results)
    }
