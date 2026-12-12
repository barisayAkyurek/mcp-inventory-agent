
from evaluation.scorer import (
    normalize_text,
    parameters_match,
    evaluate_tool,
    evaluate_parameters
)


SCENARIO = {
    "expected_tool": "check_stock",
    "expected_parameters": {
        "product_id": 1
    }
}


def test_normalize_text():

    assert normalize_text("Laptop") == "laptop"
    assert normalize_text("KULAKLIK") == "kulaklik"
    assert normalize_text("Kulaklık") == "kulaklik"


def test_correct_parameters():

    assert parameters_match(
        {"product_id": 1},
        {"product_id": 1}
    )


def test_wrong_parameters():

    assert not parameters_match(
        {"product_id": 2},
        {"product_id": 1}
    )


def test_missing_parameters():

    assert not parameters_match(
        {},
        {"product_id": 1}
    )


def test_extra_parameters():

    assert not parameters_match(
        {"product_id": 1, "extra": True},
        {"product_id": 1}
    )


def test_text_parameters():

    assert parameters_match(
        {"query": "laptop"},
        {"query": "Laptop"}
    )


def test_boolean_parameters():

    assert not parameters_match(
        {"confirmed": 1},
        {"confirmed": True}
    )


def test_correct_tool():

    history = [{
        "tool": "check_stock",
        "arguments": {"product_id": 1}
    }]

    assert evaluate_tool(SCENARIO, history)
    assert evaluate_parameters(SCENARIO, history)


def test_wrong_tool():

    history = [{
        "tool": "search_products",
        "arguments": {"query": "Laptop"}
    }]

    assert not evaluate_tool(SCENARIO, history)
    assert not evaluate_parameters(SCENARIO, history)


def test_correct_tool_wrong_parameters():

    history = [{
        "tool": "check_stock",
        "arguments": {"product_id": 2}
    }]

    assert evaluate_tool(SCENARIO, history)
    assert not evaluate_parameters(SCENARIO, history)


def test_multiple_tools():

    history = [
        {
            "tool": "search_products",
            "arguments": {"query": "Laptop"}
        },
        {
            "tool": "check_stock",
            "arguments": {"product_id": 1}
        }
    ]

    assert evaluate_tool(SCENARIO, history)
    assert evaluate_parameters(SCENARIO, history)


def test_empty_history():

    assert not evaluate_tool(SCENARIO, [])
    assert not evaluate_parameters(SCENARIO, [])


def test_order_plan_parameters():

    scenario = {
        "expected_tool": "create_order",
        "expected_plan_parameters": {
            "budget": 50000
        },
        "expected_parameters": {
            "budget": 44000,
            "confirmed": True
        }
    }

    history = [
        {
            "tool": "validate_order_plan",
            "arguments": {"budget": 50000},
            "result": {"isError": False}
        },
        {
            "tool": "create_order",
            "arguments": {
                "budget": 44000,
                "confirmed": True
            }
        }
    ]

    assert evaluate_parameters(scenario, history)

    assert not evaluate_parameters(
        scenario,
        history[1:]
    )


from evaluation.scorer import (
    extract_tool_result,
    result_matches,
    evaluate_tool_result
)


def test_extract_structured_result():

    observation = {
        "structuredContent": {
            "result": [{"id": 1}]
        },
        "isError": False
    }

    assert extract_tool_result(
        observation
    ) == [{"id": 1}]


def test_extract_json_result():

    observation = {
        "content": [{
            "type": "text",
            "text": '{"valid": true, "total_price": 44000}'
        }],
        "isError": False
    }

    assert extract_tool_result(observation) == {
        "valid": True,
        "total_price": 44000
    }


def test_extract_error_result():

    observation = {
        "isError": True,
        "content": []
    }

    assert extract_tool_result(observation) is None


def test_extract_invalid_json():

    observation = {
        "content": [{
            "type": "text",
            "text": "Gecersiz JSON"
        }],
        "isError": False
    }

    assert extract_tool_result(observation) is None


def test_product_list_result():

    assert result_matches(
        [{"id": 4}, {"id": 1}, {"id": 8}],
        {"product_ids": [1, 4, 8]}
    )


def test_wrong_product_list():

    assert not result_matches(
        [{"id": 1}, {"id": 2}],
        {"product_ids": [1, 4]}
    )


def test_empty_product_list():

    assert result_matches(
        [],
        {"product_ids": []}
    )


def test_supplier_list_result():

    assert result_matches(
        [{"supplier_id": 2}, {"supplier_id": 1}],
        {"supplier_ids": [1, 2]}
    )


def test_cheapest_supplier():

    result = [
        {"supplier_id": 1, "unit_price": 22000},
        {"supplier_id": 2, "unit_price": 21000}
    ]

    assert result_matches(
        result,
        {"supplier_id": 2, "unit_price": 21000}
    )

    assert not result_matches(
        result,
        {"supplier_id": 1, "unit_price": 22000}
    )


def test_stock_result():

    assert result_matches(
        {
            "id": 1,
            "stock": 3,
            "stock_status": "critical"
        },
        {
            "stock": 3,
            "stock_status": "critical"
        }
    )


def test_invalid_order_result():

    assert result_matches(
        {
            "valid": False,
            "errors": ["Bütçe aşılıyor."]
        },
        {
            "valid": False,
            "errors": ["Bütçe aşılıyor."]
        }
    )


def test_wrong_order_result():

    assert not result_matches(
        {"valid": True},
        {"valid": False}
    )


def test_evaluate_tool_result():

    scenario = {
        "expected_tool": "check_stock",
        "expected_parameters": {
            "product_id": 1
        },
        "expected_result": {
            "stock": 3
        }
    }

    history = [{
        "tool": "check_stock",
        "arguments": {"product_id": 1},
        "result": {
            "structuredContent": {
                "stock": 3
            },
            "isError": False
        }
    }]

    assert evaluate_tool_result(
        scenario,
        history
    )


def test_result_with_wrong_parameters():

    scenario = {
        "expected_tool": "check_stock",
        "expected_parameters": {
            "product_id": 1
        },
        "expected_result": {
            "stock": 3
        }
    }

    history = [{
        "tool": "check_stock",
        "arguments": {"product_id": 2},
        "result": {
            "structuredContent": {
                "stock": 3
            },
            "isError": False
        }
    }]

    assert not evaluate_tool_result(
        scenario,
        history
    )
