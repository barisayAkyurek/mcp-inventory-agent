from statistics import mean


def calculate_percentage(values):
    """
    True ve False değerlerinden başarı yüzdesi hesaplar.
    Değerlendirilmemiş None değerlerini hesaba katmaz.
    """

    evaluated = [
        value for value in values
        if value is not None
    ]

    if not evaluated:
        return None

    correct = sum(
        value is True for value in evaluated
    )

    return round(
        correct / len(evaluated) * 100,
        2
    )


def calculate_intent_accuracy(results):

    return calculate_percentage([
        result.get("intent_correct")
        for result in results
    ])


def calculate_parameter_accuracy(results):

    return calculate_percentage([
        result.get("parameters_correct")
        for result in results
    ])


def calculate_tool_accuracy(results):

    return calculate_percentage([
        result.get("tool_correct")
        for result in results
    ])


def calculate_task_success_rate(results):

    return calculate_percentage([
        result.get("task_success")
        for result in results
    ])


def calculate_average_response_time(results):

    response_times = [
        result["response_time"]
        for result in results
        if result.get("response_time") is not None
    ]

    if not response_times:
        return None

    return round(mean(response_times), 3)


def calculate_order_error_rate(results):

    order_results = [
        result.get("order_error")
        for result in results
        if result.get("is_order_test") is True
    ]

    return calculate_percentage(order_results)


def calculate_all_metrics(results):

    return {
        "total_tests": len(results),

        "intent_accuracy":
            calculate_intent_accuracy(results),

        "parameter_accuracy":
            calculate_parameter_accuracy(results),

        "tool_accuracy":
            calculate_tool_accuracy(results),

        "task_success_rate":
            calculate_task_success_rate(results),

        "average_response_time":
            calculate_average_response_time(results),

        "order_error_rate":
            calculate_order_error_rate(results)
    }