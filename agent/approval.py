import json

APPROVAL_RULES = """
Siparis planlama kurallari:

- Kullanici siparis vermek veya somut siparis plani olusturmak
  istiyorsa once urun ve tedarikci bilgilerini araclarla ogren.
- Miktar, butce ve maksimum teslimat suresi bilinmiyorsa sor.
- Uygun teklifi sec ve validate_order_plan araciyla dogrula.
- Sadece secilen tek plan icin dogrulama iste.
- Kullanici sadece bilgi veya tedarikci karsilastirmasi
  istiyorsa onay bekleyen siparis plani olusturma.
- Siparisin olusturuldugunu asla iddia etme;
  onay isini uygulama katmani yonetir.
"""


def payload(observation):
    if observation.get("isError"):
        return {}

    structured = observation.get("structuredContent")

    if isinstance(structured, dict):
        result = structured.get("result", structured)

        if isinstance(result, dict):
            return result

    for item in observation.get("content", []):
        if item.get("type") == "text":
            try:
                result = json.loads(item["text"])

                if isinstance(result, dict):
                    return result

            except (ValueError, KeyError):
                pass

    return {}


def make_pending_order(arguments, observation):
    data = payload(observation)

    if data.get("valid") is not True:
        return None

    return {
        "arguments": dict(arguments),
        "total_price": data["total_price"],
        "delivery_days": data["delivery_days"]
    }


def plan_summary(plan):
    args = plan["arguments"]

    return (
        "Siparis plani dogrulandi.\n"
        f"Urun ID: {args['product_id']}\n"
        f"Tedarikci ID: {args['supplier_id']}\n"
        f"Miktar: {args['quantity']} adet\n"
        f"Toplam tutar: {plan['total_price']:.2f} TL\n"
        f"Teslimat: {plan['delivery_days']} gun\n"
        f"Butce: {args['budget']:.2f} TL\n"
        f"Maksimum teslimat: {args['max_delivery_days']} gun\n"
        "Siparis olusturmak icin ONAYLA, "
        "vazgecmek icin IPTAL yazin."
    )


async def confirm_order(plan, call_tool):
    arguments = plan["arguments"].copy()

    arguments["budget"] = min(
        arguments["budget"],
        plan["total_price"]
    )

    arguments["max_delivery_days"] = min(
        arguments["max_delivery_days"],
        plan["delivery_days"]
    )

    validation = await call_tool(
        "validate_order_plan",
        arguments
    )

    data = payload(validation)

    if (
        data.get("valid") is not True
        or data.get("total_price") != plan["total_price"]
        or data.get("delivery_days") != plan["delivery_days"]
    ):
        return (
            "Plan degisti veya artik gecerli degil. "
            "Yeni bir plan isteyin.",
            "error"
        )

    result = await call_tool(
        "create_order",
        {**arguments, "confirmed": True}
    )

    data = payload(result)

    if "order_id" not in data:
        return (
            "Siparis basarisi dogrulanamadi. "
            "Tekrar onaylamadan once siparis kaydini kontrol edin.",
            "error"
        )

    return (
        f"Siparis olusturuldu!\n"
        f"Siparis ID: {data['order_id']}\n"
        f"Miktar: {data['quantity']}\n"
        f"Toplam tutar: {data['total_price']:.2f} TL\n"
        f"Durum: {data['status']}",
        "completed"
    )