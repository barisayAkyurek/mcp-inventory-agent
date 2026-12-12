from pathlib import Path
import streamlit as st
import pandas as pd

from services.inventory_service import (
    get_all_products,
    get_product_details
)


st.html(Path(__file__).resolve().parent.parent / "styles" / "inventory.css")
st.html('<div class="page-kicker">ÇALIŞMA ALANI / ENVANTER</div>')
st.title("Stok ve Envanter")

st.caption(
    "Ürünleri, stok seviyelerini ve envanter durumunu inceleyin."
)

st.divider()


# Veri tabanından ürünleri getir

try:
    products = get_all_products()

except Exception as error:
    st.error(f"Veri tabanına bağlanılamadı: {error}")
    st.stop()


if not products:
    st.info("Veri tabanında ürün bulunamadı.")
    st.stop()


df = pd.DataFrame(products)


# Stok istatistikleri

total_products = len(df)

total_stock = int(df["stock"].sum())

critical_stock = int(
    (df["stock_status"] == "Kritik").sum()
)

out_of_stock = int(
    (df["stock_status"] == "Stok Yok").sum()
)


col1, col2, col3, col4 = st.columns(4)

col1.metric("Toplam Ürün Çeşidi", total_products)
col2.metric("Toplam Stok", total_stock)
col3.metric("Kritik Stok", critical_stock)
col4.metric("Stokta Olmayan", out_of_stock)


st.divider()


# Arama ve filtreleme

st.subheader("Ürün Listesi")

filter1, filter2, filter3 = st.columns([2, 1, 1])

with filter1:
    search_query = st.text_input(
        "Ürün Ara",
        placeholder="Ürün adı giriniz..."
    )

with filter2:
    categories = ["Tümü"] + sorted(
        df["category"].unique().tolist()
    )

    selected_category = st.selectbox(
        "Kategori",
        categories
    )

with filter3:
    selected_status = st.selectbox(
        "Stok Durumu",
        ["Tümü", "Yeterli", "Kritik", "Stok Yok"]
    )


# Filtreleri uygula

filtered_df = df.copy()

if search_query.strip():
    filtered_df = filtered_df[
        filtered_df["name"].str.contains(
            search_query.strip(),
            case=False,
            regex=False,
            na=False
        )
    ]

if selected_category != "Tümü":
    filtered_df = filtered_df[
        filtered_df["category"] == selected_category
    ]

if selected_status != "Tümü":
    filtered_df = filtered_df[
        filtered_df["stock_status"] == selected_status
    ]


# Tabloyu hazırla

display_df = filtered_df.rename(columns={
    "id": "Ürün ID",
    "name": "Ürün Adı",
    "category": "Kategori",
    "price": "Birim Fiyat",
    "stock": "Mevcut Stok",
    "min_stock": "Minimum Stok",
    "stock_status": "Stok Durumu"
})


st.caption(
    f"{len(filtered_df)} / {total_products} ürün gösteriliyor."
)

st.dataframe(
    display_df,
    hide_index=True,
    width="stretch",
    column_config={
        "Birim Fiyat": st.column_config.NumberColumn(
            "Birim Fiyat",
            format="%.2f TL"
        )
    }
)


# Stok grafiği

st.divider()

st.subheader("Stok Seviyeleri")

chart_df = df.set_index("name")[
    ["stock", "min_stock"]
].rename(columns={
    "stock": "Mevcut Stok",
    "min_stock": "Minimum Stok"
})

st.bar_chart(
    chart_df,
    stack=False,
    color=["#2457C5", "#94A3B8"],
    height=300
)


# Ürün detayları

st.divider()

st.subheader("Ürün Detayları")

product_options = {
    product["id"]: product["name"]
    for product in products
}

selected_product_id = st.selectbox(
    "İncelemek istediğiniz ürünü seçin",
    options=list(product_options.keys()),
    format_func=lambda product_id: product_options[product_id]
)


try:
    details = get_product_details(selected_product_id)

except Exception as error:
    st.error(f"Ürün detayları alınamadı: {error}")
    st.stop()


product = details["product"]
suppliers = details["suppliers"]
alternatives = details["alternatives"]


# Stok durumlarının Türkçe karşılıkları

status_labels = {
    "critical": "Kritik",
    "sufficient": "Yeterli",
    "out_of_stock": "Stok Yok"
}

stock_status = status_labels.get(
    product["stock_status"],
    product["stock_status"]
)


# Ürün bilgileri

st.markdown(f"### {product['name']}")

st.caption(
    f"Ürün ID: {product['id']} | "
    f"Kategori: {product['category']}"
)

detail1, detail2, detail3, detail4 = st.columns(4)

detail1.metric(
    "Birim Fiyat",
    f"{product['price']:,.2f} TL"
)

detail2.metric(
    "Mevcut Stok",
    product["stock"]
)

detail3.metric(
    "Minimum Stok",
    product["min_stock"]
)

detail4.metric(
    "Stok Durumu",
    stock_status
)


if product["stock_status"] == "out_of_stock":
    st.error("Bu ürün şu anda stokta bulunmuyor.")

elif product["stock_status"] == "critical":
    st.warning("Bu ürün kritik stok seviyesinde.")

else:
    st.success("Bu ürünün stok seviyesi yeterli.")


# Tedarikçi teklifleri

st.divider()

st.subheader("Tedarikçi Teklifleri")

if suppliers:

    supplier_df = pd.DataFrame(suppliers)

    supplier_df = supplier_df[
        [
            "supplier_name",
            "unit_price",
            "available_quantity",
            "delivery_days"
        ]
    ].rename(columns={
        "supplier_name": "Tedarikçi",
        "unit_price": "Birim Fiyat",
        "available_quantity": "Mevcut Miktar",
        "delivery_days": "Teslimat Süresi"
    })

    st.dataframe(
        supplier_df,
        hide_index=True,
        width="stretch",
        column_config={
            "Birim Fiyat": st.column_config.NumberColumn(
                format="%.2f TL"
            ),
            "Teslimat Süresi": st.column_config.NumberColumn(
                format="%d gün"
            )
        }
    )

    cheapest_supplier = min(
        suppliers,
        key=lambda supplier: supplier["unit_price"]
    )

    fastest_supplier = min(
        suppliers,
        key=lambda supplier: supplier["delivery_days"]
    )

    supplier_col1, supplier_col2 = st.columns(2)

    with supplier_col1:
        st.markdown("**En Uygun Fiyatlı Tedarikçi**")

        st.metric(
            cheapest_supplier["supplier_name"],
            f"{cheapest_supplier['unit_price']:,.2f} TL"
        )

    with supplier_col2:
        st.markdown("**En Hızlı Teslimat**")

        st.metric(
            fastest_supplier["supplier_name"],
            f"{fastest_supplier['delivery_days']} gün"
        )

else:
    st.info("Bu ürün için tedarikçi teklifi bulunamadı.")


# Alternatif ürünler

st.divider()

st.subheader("Alternatif Ürünler")

st.caption(
    "Aynı kategoride bulunan ve stokta mevcut olan ürünler."
)

if alternatives:

    alternative_df = pd.DataFrame(alternatives)

    alternative_df = alternative_df[
        [
            "name",
            "category",
            "price",
            "stock"
        ]
    ].rename(columns={
        "name": "Ürün Adı",
        "category": "Kategori",
        "price": "Birim Fiyat",
        "stock": "Mevcut Stok"
    })

    st.dataframe(
        alternative_df,
        hide_index=True,
        width="stretch",
        column_config={
            "Birim Fiyat": st.column_config.NumberColumn(
                format="%.2f TL"
            )
        }
    )

else:
    st.info("Bu ürün için alternatif ürün bulunamadı.")