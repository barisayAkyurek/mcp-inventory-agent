from evaluation.metrics import (
    calculate_percentage,
    calculate_all_metrics
)


def test_calculate_percentage():

    assert calculate_percentage(
        [True, True, False, True]
    ) == 75.0


def test_ignore_none_values():

    assert calculate_percentage(
        [True, False, None]
    ) == 50.0


def test_empty_percentage():

    assert calculate_percentage([]) is None


def test_all_metrics():

    results = [
        {
            "intent_correct": True,
            "parameters_correct": True,
            "tool_correct": True,
            "task_success": True,
            "response_time": 2.0,
            "is_order_test": False,
            "order_error": None
        },
        {
            "intent_correct": True,
            "parameters_correct": False,
            "tool_correct": True,
            "task_success": False,
            "response_time": 4.0,
            "is_order_test": True,
            "order_error": True
        },
        {
            "intent_correct": False,
            "parameters_correct": True,
            "tool_correct": False,
            "task_success": True,
            "response_time": 3.0,
            "is_order_test": True,
            "order_error": False
        }
    ]

    metrics = calculate_all_metrics(results)

    assert metrics["total_tests"] == 3
    assert metrics["intent_accuracy"] == 66.67
    assert metrics["parameter_accuracy"] == 66.67
    assert metrics["tool_accuracy"] == 66.67
    assert metrics["task_success_rate"] == 66.67
    assert metrics["average_response_time"] == 3.0
    assert metrics["order_error_rate"] == 50.0


def test_empty_results():

    metrics = calculate_all_metrics([])

    assert metrics["total_tests"] == 0
    assert metrics["intent_accuracy"] is None
    assert metrics["parameter_accuracy"] is None
    assert metrics["tool_accuracy"] is None
    assert metrics["task_success_rate"] is None
    assert metrics["average_response_time"] is None
    assert metrics["order_error_rate"] is None


def test_no_order_tests():

    results = [
        {
            "is_order_test": False,
            "order_error": None
        }
    ]

    metrics = calculate_all_metrics(results)

    assert metrics["order_error_rate"] is None