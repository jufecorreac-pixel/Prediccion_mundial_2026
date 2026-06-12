"""
Entry point de la aplicación Streamlit.
Ejecutar: streamlit run app/main.py
"""
import sys
from pathlib import Path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

import streamlit as st
from app.ui import inject_css

st.set_page_config(
    page_title="Predicción Mundial 2026",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

# Inicializar estado de navegación
if "page" not in st.session_state:
    st.session_state.page = "overview"
if "selected_fixture" not in st.session_state:
    st.session_state.selected_fixture = None

# Sidebar
with st.sidebar:
    st.markdown(
        """
        <div style="background:linear-gradient(120deg,#0aa14e 0%,#0e4c92 50%,#d52b1e 100%);
                    border-radius:12px;padding:16px;text-align:center;margin-bottom:14px">
          <div style="font-size:2rem">🏆</div>
          <div style="color:white;font-weight:800;font-size:1.15rem">Mundial 2026</div>
          <div style="color:rgba(255,255,255,0.85);font-size:0.8rem">Herramienta de predicción</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("🏟️ Partidos y grupos", use_container_width=True,
                 type="primary" if st.session_state.page == "overview" else "secondary"):
        st.session_state.page = "overview"
        st.rerun()

    if st.session_state.selected_fixture and st.button(
        "🔍 Partido seleccionado", use_container_width=True,
        type="primary" if st.session_state.page == "detail" else "secondary"
    ):
        st.session_state.page = "detail"
        st.rerun()

    st.markdown("---")

    with st.expander("ℹ️ Acerca del modelo"):
        st.markdown("""
        **Metodología:**
        - Goles esperados con modelo Dixon-Coles simplificado
        - Ajustes por ranking FIFA, Elo, forma reciente (últ. 5/10), H2H histórico y experiencia mundialista
        - Probabilidades por distribución de Poisson bivariada

        **Fuentes de datos:**
        - 49,405 partidos internacionales (1872-2025)
        - Sorteo y calendario oficial FIFA 2026
        """)

    st.caption("Modelo Poisson v1.0 · 22 variables")


# Routing de páginas
def go_to_detail(fixture_id: int):
    st.session_state.selected_fixture = fixture_id
    st.session_state.page = "detail"
    st.rerun()


def go_to_overview():
    st.session_state.page = "overview"
    st.rerun()


if st.session_state.page == "overview":
    from app.views.overview import render as render_overview
    render_overview(on_select=go_to_detail)

elif st.session_state.page == "detail":
    if st.session_state.selected_fixture is None:
        st.session_state.page = "overview"
        st.rerun()
    else:
        from app.views.match_detail import render as render_detail
        render_detail(
            fixture_id=st.session_state.selected_fixture,
            on_back=go_to_overview
        )
