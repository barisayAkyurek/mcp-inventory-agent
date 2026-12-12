from pathlib import Path
import streamlit as st

from components.sidebar import render_sidebar


# Sayfa ayarları

st.set_page_config(
    page_title="Inventory AI",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Dosya yolları

BASE_DIR = Path(__file__).resolve().parent
STYLES_DIR = BASE_DIR / "styles"


# Ortak CSS dosyaları

st.html(STYLES_DIR / "global.css")
st.html(STYLES_DIR / "sidebar.css")


# Sohbet geçmişi

if "messages" not in st.session_state:
    st.session_state.messages = []


# Sayfa tanımlamaları

assistant_page = st.Page(
    "pages/assistant.py",
    title="AI Asistan",
    icon="💬",
    default=True
)

inventory_page = st.Page(
    "pages/inventory.py",
    title="Stok ve Envanter",
    icon="📦",
    url_path="inventory"
)

evaluation_page = st.Page(
    "pages/evaluation.py",
    title="Performans Değerlendirmesi",
    icon="📊",
    url_path="evaluation"
)


# Sayfa yönetimi

navigation = st.navigation(
    [
        assistant_page,
        inventory_page,
        evaluation_page
    ],
    position="hidden"
)


# Ortak sol menü

render_sidebar(
    assistant_page,
    inventory_page,
    evaluation_page
)


# Seçilen sayfayı çalıştır

navigation.run()