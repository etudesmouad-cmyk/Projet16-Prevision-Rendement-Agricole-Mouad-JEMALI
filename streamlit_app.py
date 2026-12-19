import streamlit as st

from app.config import APP_NAME, APP_SUBTITLE, APP_AUTHOR
from app.utils.styles import apply_global_style


st.set_page_config(
    page_title=APP_NAME,
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_global_style()

with st.sidebar:
    st.markdown(
        f"""
        <div style="padding:12px 4px 22px 4px;">
            <div style="font-size:32px;">🌱</div>
            <div class="brand-title">{APP_NAME}</div>
            <div class="brand-subtitle">{APP_SUBTITLE}</div>
            <div class="brand-author">{APP_AUTHOR.upper()}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.caption("BIG DATA · AGRICULTURE · AI")
    st.markdown(
        """
        <div style="font-size:11px;color:#A9C7B3;padding-top:22px;">
            DATA PLATFORM<br>
            Hadoop · Hive · Spark · MLlib
        </div>
        """,
        unsafe_allow_html=True,
    )

pages = [
    st.Page(
        "app/pages/dashboard.py",
        title="Dashboard",
        icon="🌱",
        default=True,
    ),
    st.Page(
        "app/pages/analyses.py",
        title="Analyses agricoles",
        icon="📊",
    ),
    st.Page(
        "app/pages/climat.py",
        title="Analyse climatique",
        icon="🌧️",
    ),
    st.Page(
        "app/pages/machine_learning.py",
        title="Machine Learning",
        icon="🧠",
    ),
    st.Page(
        "app/pages/prediction.py",
        title="Prédiction du rendement",
        icon="🎯",
    ),
    st.Page(
        "app/pages/donnees.py",
        title="Explorateur des données",
        icon="🗃️",
    ),
    st.Page(
        "app/pages/a_propos.py",
        title="À propos du projet",
        icon="ℹ️",
    ),
]

navigation = st.navigation(pages, position="sidebar")
navigation.run()
