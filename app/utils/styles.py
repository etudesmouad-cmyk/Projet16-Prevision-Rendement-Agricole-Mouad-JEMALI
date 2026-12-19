import streamlit as st


def apply_global_style():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .stApp {
            background: #F5F8F5;
        }

        [data-testid="stSidebar"] {
            background: #102D24;
            border-right: 1px solid #254B39;
        }

        [data-testid="stSidebar"] * {
            color: #E7F0E9;
        }

        .brand-title {
            font-family: 'Manrope', sans-serif;
            font-size: 1.35rem;
            font-weight: 800;
            color: #FFFFFF;
            margin-bottom: 0;
        }

        .brand-subtitle {
            color: #A9C7B3;
            font-size: 0.72rem;
            margin-top: 2px;
        }

        .brand-author {
            color: #B8D9C0;
            font-size: 0.72rem;
            letter-spacing: 1.2px;
            margin-top: 8px;
        }

        .page-eyebrow {
            color: #398252;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }

        .page-title {
            color: #173B2B;
            font-family: 'Manrope', sans-serif;
            font-size: 2.1rem;
            font-weight: 800;
            margin: 0.1rem 0 0.4rem 0;
        }

        .page-description {
            color: #64756A;
            font-size: 0.95rem;
            margin-bottom: 1.5rem;
        }

        [data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E3ECE5;
            padding: 17px 19px;
            border-radius: 13px;
            box-shadow: 0 2px 9px rgba(25, 65, 43, 0.035);
        }

        [data-testid="stMetricLabel"] {
            color: #607267;
        }

        [data-testid="stMetricValue"] {
            color: #173B2B;
            font-family: 'Manrope', sans-serif;
        }

        div[data-testid="stVerticalBlock"] > div:has(> .section-heading) {
            margin-top: 0.7rem;
        }

        .section-heading {
            color: #214A34;
            font-family: 'Manrope', sans-serif;
            font-size: 1.15rem;
            font-weight: 700;
        }

        .stButton > button {
            border-radius: 9px;
            border: 1px solid #2E7548;
        }

        footer {
            visibility: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(eyebrow, title, description):
    st.markdown(
        f"""
        <div class="page-eyebrow">{eyebrow}</div>
        <div class="page-title">{title}</div>
        <div class="page-description">{description}</div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True,
    )


def render_placeholder(title, description):
    page_header("AGRITECH ANALYTICS", title, description)
    st.info(
        "Cette page sera développée dans la prochaine phase. "
        "La navigation et l'identité visuelle sont déjà en place."
    )
