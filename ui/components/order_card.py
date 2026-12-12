
import streamlit as st


def format_currency(value):

    formatted = f"{value:,.2f}"

    formatted = (
        formatted
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )

    return f"{formatted} TL"


def render_order_card(state):

    if state.task_status != "awaiting_approval":
        return None

    if not state.pending_order:
        return None

    plan = state.pending_order
    arguments = plan["arguments"]

    quantity = arguments["quantity"]
    budget = arguments["budget"]
    max_delivery_days = arguments["max_delivery_days"]

    total_price = plan["total_price"]
    delivery_days = plan["delivery_days"]

    remaining_budget = budget - total_price

    budget_usage = (
        total_price / budget
        if budget > 0
        else 0
    )

    with st.container(border=True):

        st.markdown(
            "**📋 Sipariş Planı** · :orange[Onay bekliyor]"
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.caption("Ürün ID")
            st.markdown(f"**{arguments['product_id']}**")

            st.caption("Toplam tutar")
            st.markdown(f"**{format_currency(total_price)}**")

        with col2:

            st.caption("Tedarikçi ID")
            st.markdown(f"**{arguments['supplier_id']}**")

            st.caption("Belirlenen bütçe")
            st.markdown(f"**{format_currency(budget)}**")

        with col3:

            st.caption("Miktar")
            st.markdown(f"**{quantity} adet**")

            st.caption("Teslimat")
            st.markdown(
                f"**{delivery_days} / {max_delivery_days} gün**"
            )

        st.caption(
            f"Bütçe kullanımı: %{budget_usage * 100:.0f}"
            f"  |  Kalan: {format_currency(remaining_budget)}"
        )

        st.progress(
            min(max(budget_usage, 0.0), 1.0)
        )

        approve_col, cancel_col = st.columns(2)

        with approve_col:

            if st.button(
                "✓ Siparişi Onayla",
                type="primary",
                width="stretch",
                key="approve_order"
            ):
                return "ONAYLA"

        with cancel_col:

            if st.button(
                "✕ Siparişi İptal Et",
                width="stretch",
                key="cancel_order"
            ):
                return "IPTAL"

    return None
