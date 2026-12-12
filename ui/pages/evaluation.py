from pathlib import Path

import pandas as pd
import streamlit as st

from services.evaluation_service import get_evaluation_data


# Sayfaya özel CSS

css_path = (
    Path(__file__).resolve().parent.parent
    / "styles"
    / "evaluation.css"
)

st.html(css_path)


# Sayfa başlığı

st.html('<div class="page-kicker">ANALİTİK / DEĞERLENDİRME</div>')
st.title("Performans Değerlendirmesi")

st.caption(
    "NLP, MCP araç seçimi ve sistem başarı metrikleri"
)

st.divider()


# Değerlendirme verilerini getir

try:
    data = get_evaluation_data()

except Exception as error:
    st.error(f"Değerlendirme verileri alınamadı: {error}")
    st.stop()


scenarios = data["scenarios"]
results = data["results"]
metrics = data["metrics"]


# Değer biçimlendirme

def format_percentage(value):

    if value is None:
        return "—"

    return f"%{value:.2f}".replace(".", ",")


def format_time(value):

    if value is None:
        return "—"

    return f"{value:.3f} sn".replace(".", ",")


# Açıklama alanı

st.markdown("""
    <div class="evaluation-intro">
        <h3>Sistem performansı</h3>
        <p>
            Bu sayfada doğal dil işleme doğruluğu,
            MCP araç seçimi, görev tamamlama başarısı
            ve sistemin cevap süreleri değerlendirilir.
        </p>
    </div>
""", unsafe_allow_html=True)


# Genel test bilgileri

scenario_ids = {
    scenario["id"]
    for scenario in scenarios
}

completed_ids = {
    result["scenario_id"]
    for result in results
    if result.get("task_success") is not None
} & scenario_ids

total_scenarios = len(scenarios)
completed_tests = len(completed_ids)

pending_tests = total_scenarios - completed_tests

overview1, overview2, overview3 = st.columns(3)

overview1.metric(
    "Toplam Test Senaryosu",
    total_scenarios
)

overview2.metric(
    "Değerlendirilen Test",
    completed_tests
)

overview3.metric(
    "Bekleyen Test",
    pending_tests
)


progress = (
    completed_tests / total_scenarios
    if total_scenarios else 0
)

st.progress(progress)

st.caption(
    f"{completed_tests} / {total_scenarios} "
    "test senaryosu değerlendirildi."
)


st.divider()


# Performans metrikleri

st.subheader("Performans Metrikleri")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Niyet Doğruluğu (Manuel)",
    format_percentage(metrics["intent_accuracy"])
)

col2.metric(
    "Parametre Çıkarma Doğruluğu",
    format_percentage(metrics["parameter_accuracy"])
)

col3.metric(
    "Doğru MCP Aracı Seçimi",
    format_percentage(metrics["tool_accuracy"])
)


col4, col5, col6 = st.columns(3)

col4.metric(
    "Görev Tamamlama Başarısı",
    format_percentage(metrics["task_success_rate"])
)

col5.metric(
    "Ortalama Cevap Süresi",
    format_time(metrics["average_response_time"])
)

col6.metric(
    "Sipariş Doğrulama Hata Oranı",
    format_percentage(metrics["order_error_rate"])
)

intent_count = sum(
    row.get("intent_correct") is not None
    for row in results
)

st.caption(
    f"Niyet doğruluğu: {intent_count} değerlendirilebilir "
    "senaryo üzerinden manuel inceleme. "
    "Sipariş hata oranı, beklenen doğrulama aracının "
    "atlanmasını ve işlem hatalarını da kapsar."
)

if results:

    successful = sum(
        row.get("task_success") is True
        for row in results
    )

    failed = sum(
        row.get("task_success") is False
        for row in results
    )

    st.markdown(
        f"**Görev sonuçları:** "
        f"{successful} başarılı · {failed} başarısız"
    )

    if successful + failed:
        st.progress(successful / (successful + failed))


st.divider()


# Test senaryoları

st.subheader("Test Senaryoları")

scenario_df = pd.DataFrame(scenarios)

scenario_df["status"] = scenario_df["id"].apply(
    lambda scenario_id:
        "Değerlendirildi"
        if scenario_id in completed_ids
        else "Bekliyor"
)


categories = ["Tümü"] + sorted(
    scenario_df["category"].unique().tolist()
)

selected_category = st.selectbox(
    "Test Kategorisi",
    categories
)

filtered_df = scenario_df.copy()

if selected_category != "Tümü":

    filtered_df = filtered_df[
        filtered_df["category"] == selected_category
    ]


display_df = filtered_df[
    [
        "id",
        "category",
        "query",
        "expected_tool",
        "status"
    ]
].rename(columns={
    "id": "Test ID",
    "category": "Kategori",
    "query": "Kullanıcı Sorgusu",
    "expected_tool": "Beklenen MCP Aracı",
    "status": "Durum"
})


st.dataframe(
    display_df,
    hide_index=True,
    width="stretch"
)


# Test kategorilerinin dağılımı

st.subheader("Test Kategorilerinin Dağılımı")

category_counts = (
    scenario_df["category"]
    .value_counts()
    .rename_axis("Kategori")
    .reset_index(name="Test Sayısı")
)

st.bar_chart(
    category_counts,
    x="Kategori",
    y="Test Sayısı",
    horizontal=True,
    color="#2457C5",
    height=max(280, len(category_counts) * 38)
)


st.divider()


# Gerçek test sonuçları

st.subheader("Test Sonuçları")

if not results:

    st.info(
        "Henüz performans değerlendirmesi yapılmadı. "
        "Agent entegrasyonu tamamlandıktan sonra "
        "gerçek test sonuçları burada görüntülenecektir."
    )

else:

    results_df = pd.DataFrame(results)

    results_df = results_df.rename(columns={
        "scenario_id": "Test ID",
        "intent_correct": "Niyet (Manuel)",
        "parameters_correct": "Parametreler Doğru",
        "tool_correct": "MCP Aracı Doğru",
        "task_success": "Görev Başarılı",
        "response_time": "Cevap Süresi",
        "is_order_test": "Sipariş Testi",
        "order_error": "Sipariş Doğrulama Hatası"
    })

    st.dataframe(
        results_df,
        hide_index=True,
        width="stretch"
    )