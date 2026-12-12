import streamlit as st

from services.agent_service import create_agent_state

def render_sidebar(
    assistant_page,
    inventory_page,
    evaluation_page
):

    with st.sidebar:

        st.markdown("""
            <div class="sidebar-brand">
                <div class="brand-icon" aria-hidden="true">IA</div>
                <div>
                    <div class="brand-title">Inventory AI</div>
                    <div class="brand-subtitle">
                        Akıllı stok yönetimi
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        if st.button(
            "＋ Yeni sohbet",
            width="stretch",
            type="primary"
        ):
            st.session_state.messages = []
            st.session_state.agent_state = create_agent_state()
            st.switch_page(assistant_page)

        st.divider()

        st.markdown("""
            <div class="sidebar-label">SAYFALAR</div>
        """, unsafe_allow_html=True)

        st.page_link(
            assistant_page,
            label="AI Asistan",
            icon="💬"
        )

        st.page_link(
            inventory_page,
            label="Stok ve Envanter",
            icon="📦"
        )

        st.page_link(
            evaluation_page,
            label="Performans Değerlendirmesi",
            icon="📊"
        )

        st.divider()

        st.markdown("""
            <div class="sidebar-label">
                SİSTEM YETENEKLERİ
            </div>

            <div class="sidebar-item">Ürün arama</div>
            <div class="sidebar-item">Stok kontrolü</div>
            <div class="sidebar-item">Kritik stok analizi</div>
            <div class="sidebar-item">Alternatif ürünler</div>
            <div class="sidebar-item">Tedarikçi karşılaştırma</div>
            <div class="sidebar-item">Sipariş yönetimi</div>
        """, unsafe_allow_html=True)

        st.divider()

        st.markdown("""
            <div class="development-status">
                <span class="status-dot"></span>
                Geliştirme modu
            </div>
        """, unsafe_allow_html=True)

        st.caption("MCP Inventory Agent")