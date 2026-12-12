from pathlib import Path
import streamlit as st


# Sayfaya özel CSS

css_path = (
    Path(__file__).resolve().parent.parent
    / "styles"
    / "assistant.css"
)

st.html(css_path)


# Sayfa başlığı

st.title("Stok ve Sipariş Asistanı")

st.caption(
    "MCP tabanlı akıllı envanter yönetim sistemi"
)

st.divider()


# Karşılama ekranı

if not st.session_state.messages:

    st.markdown("""
        <div class="welcome-section">
            <div class="welcome-icon">📦</div>
            <h2>Size nasıl yardımcı olabilirim?</h2>
            <p>
                Stok, ürün, tedarikçi ve sipariş
                işlemlerinizi tek yerden yönetin.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.caption("Örnek sorgular")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
            <div class="suggestion-card">
                <h4>Ürün ve stok sorgulama</h4>
                <p>Laptop stok durumunu göster.</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("""
            <div class="suggestion-card">
                <h4>Tedarikçi karşılaştırma</h4>
                <p>Laptop tedarikçilerini karşılaştır.</p>
            </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
            <div class="suggestion-card">
                <h4>Kritik stok analizi</h4>
                <p>Stoğu azalan ürünleri listele.</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("""
            <div class="suggestion-card">
                <h4>Sipariş planlama</h4>
                <p>Bütçeme uygun sipariş hazırla.</p>
            </div>
        """, unsafe_allow_html=True)


# Sohbet geçmişi

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Mesaj giriş alanı

if prompt := st.chat_input(
    "Stok veya sipariş hakkında bir şey sorun..."
):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # Geçici arayüz cevabı.
    # Gerçek Agent entegrasyonu henüz yapılmadı.

    st.session_state.messages.append({
        "role": "assistant",
        "content": (
            "AI Agent entegrasyonu henüz tamamlanmadı. "
            "Şu anda arayüz geliştirme modundadır."
        )
    })

    st.rerun()