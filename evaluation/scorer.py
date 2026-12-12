
import json
import unicodedata


def normalize_text(value):
    """
    Metin karşılaştırmalarında büyük/küçük harf
    ve Türkçe karakter farklılıklarını normalleştirir.
    """

    value = value.strip().casefold()
    value = value.replace("ı", "i")

    value = unicodedata.normalize("NFKD", value)

    return "".join(
        char for char in value
        if not unicodedata.combining(char)
    )


def values_match(actual, expected):
    """
    İki parametre değerini karşılaştırır.
    """

    if isinstance(expected, bool):
        return actual is expected

    if isinstance(expected, str):
        return (
            isinstance(actual, str)
            and normalize_text(actual)
            == normalize_text(expected)
        )

    if isinstance(expected, (int, float)):
        return (
            isinstance(actual, (int, float))
            and not isinstance(actual, bool)
            and actual == expected
        )

    return actual == expected


def parameters_match(actual, expected):
    """
    Beklenen ve gerçekleşen araç parametrelerini
    karşılaştırır.
    """

    if not isinstance(actual, dict):
        return False

    if actual.keys() != expected.keys():
        return False

    return all(
        values_match(actual[key], expected[key])
        for key in expected
    )


def get_matching_calls(tool_history, tool_name):
    """
    Beklenen araca ait çağrıları döndürür.
    """

    return [
        call
        for call in tool_history
        if call.get("tool") == tool_name
    ]


def evaluate_tool(scenario, tool_history):
    """
    Beklenen MCP aracının çağrılıp
    çağrılmadığını kontrol eder.
    """

    matching_calls = get_matching_calls(
        tool_history,
        scenario["expected_tool"]
    )

    return bool(matching_calls)


def evaluate_parameters(scenario, tool_history):
    """
    Beklenen aracın doğru parametrelerle
    çağrılıp çağrılmadığını kontrol eder.
    """

    matching_calls = get_matching_calls(
        tool_history,
        scenario["expected_tool"]
    )

    correct = any(
        parameters_match(
            call.get("arguments"),
            scenario["expected_parameters"]
        )
        for call in matching_calls
    )

    if not correct:
        return False

    # Sipariş oluşturma senaryosunda ilk
    # sipariş planını da kontrol et.

    if "expected_plan_parameters" in scenario:

        plan_calls = get_matching_calls(
            tool_history,
            "validate_order_plan"
        )

        return any(
            parameters_match(
                call.get("arguments"),
                scenario["expected_plan_parameters"]
            )
            and not call.get("result", {}).get("isError")
            for call in plan_calls
        )

    return True


def extract_tool_result(observation):
    """
    MCP aracının sonucunu Python veri yapısına dönüştürür.
    """

    if not isinstance(observation, dict):
        return None

    if observation.get("isError"):
        return None

    structured = observation.get("structuredContent")

    if isinstance(structured, dict):

        if "result" in structured:
            return structured["result"]

        return structured

    if isinstance(structured, list):
        return structured

    parsed_items = []

    for item in observation.get("content", []):

        if item.get("type") != "text":
            continue

        try:

            parsed_items.append(
                json.loads(item["text"])
            )

        except (json.JSONDecodeError, KeyError, TypeError):
            continue

    if not parsed_items:
        return None

    if len(parsed_items) == 1:
        return parsed_items[0]

    return parsed_items


def as_records(result):
    """
    Tekil sözlük veya sözlük listesini
    ortak bir liste yapısına dönüştürür.
    """

    if isinstance(result, dict):
        return [result]

    if isinstance(result, list):

        if all(isinstance(item, dict) for item in result):
            return result

    return None


def result_matches(result, expected):
    """
    MCP sonucunu senaryonun beklenen
    veri alanlarıyla karşılaştırır.
    """

    if result is None:
        return False

    # Ürün listelerinin karşılaştırılması

    if "product_ids" in expected:

        records = as_records(result)

        if records is None:
            return False

        if any("id" not in item for item in records):
            return False

        actual_ids = [item["id"] for item in records]

        return sorted(actual_ids) == sorted(
            expected["product_ids"]
        )

    # Tedarikçi listelerinin karşılaştırılması

    if "supplier_ids" in expected:

        records = as_records(result)

        if records is None:
            return False

        if any(
            "supplier_id" not in item
            for item in records
        ):
            return False

        actual_ids = [
            item["supplier_id"]
            for item in records
        ]

        return sorted(actual_ids) == sorted(
            expected["supplier_ids"]
        )

    # En ucuz tedarikçinin kontrolü

    if (
        "supplier_id" in expected
        and "unit_price" in expected
    ):

        records = as_records(result)

        if not records:
            return False

        if any(
            "unit_price" not in item
            for item in records
        ):
            return False

        cheapest = min(
            records,
            key=lambda item: item["unit_price"]
        )

        return (
            cheapest.get("supplier_id")
            == expected["supplier_id"]

            and values_match(
                cheapest.get("unit_price"),
                expected["unit_price"]
            )
        )

    # Tekil araç sonuçlarının karşılaştırılması

    if not isinstance(result, dict):
        return False

    for key, expected_value in expected.items():

        # Sipariş oluşturulup oluşturulmadığı
        # ayrıca veritabanından kontrol edilecek.

        if key == "order_created":
            continue

        if key not in result:
            return False

        actual_value = result[key]

        if key == "errors":

            if not isinstance(actual_value, list):
                return False

            actual_errors = sorted(
                normalize_text(error)
                for error in actual_value
            )

            expected_errors = sorted(
                normalize_text(error)
                for error in expected_value
            )

            if actual_errors != expected_errors:
                return False

        elif not values_match(
            actual_value,
            expected_value
        ):
            return False

    return True


def evaluate_tool_result(scenario, tool_history):
    """
    Beklenen aracın doğru parametrelerle çağrılması
    sonucunda doğru veri dönüp dönmediğini kontrol eder.
    """

    matching_calls = get_matching_calls(
        tool_history,
        scenario["expected_tool"]
    )

    for call in matching_calls:

        if not parameters_match(
            call.get("arguments"),
            scenario["expected_parameters"]
        ):
            continue

        result = extract_tool_result(
            call.get("result")
        )

        if result_matches(
            result,
            scenario["expected_result"]
        ):
            return True

    return False
