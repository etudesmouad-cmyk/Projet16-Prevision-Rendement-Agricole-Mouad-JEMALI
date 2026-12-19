import streamlit as st

from app.utils.data import get_dashboard_data
from app.utils.styles import page_header, section_title


st.markdown(
    """
    <div style="background:linear-gradient(115deg,#123D2B,#286444);
                padding:28px 30px;border-radius:18px;margin-bottom:25px;">
        <div style="color:#BCE2C5;font-size:12px;font-weight:700;
                    letter-spacing:2px;">AGRICULTURAL INTELLIGENCE PLATFORM</div>
        <div style="color:white;font-size:30px;font-weight:800;
                    margin-top:8px;">Agricultural Yield Analytics</div>
        <div style="color:#D5E9DA;font-size:14px;margin-top:8px;">
            Explore agricultural performance, climate indicators and
            machine learning predictions.
        </div>
        <div style="color:#BCE2C5;font-size:11px;letter-spacing:1.5px;
                    margin-top:20px;">BY JEMALI Mouad</div>
    </div>
    """,
    unsafe_allow_html=True,
)

page_header(
    "OVERVIEW",
    "Dashboard principal",
    "Vue globale des données agricoles stockées dans notre entrepôt HDFS.",
)

try:
    data = get_dashboard_data()
    metrics = data["metrics"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Observations",
        f"{int(metrics['observations']):,}".replace(",", " "),
    )
    c2.metric("Régions", int(metrics["regions"]))
    c3.metric("Cultures", int(metrics["cultures"]))
    c4.metric("Saisons", int(metrics["saisons"]))

    c5, c6, c7 = st.columns(3)

    c5.metric(
        "Rendement moyen",
        f"{metrics['rendement_moyen']:,.3f}".replace(",", " "),
    )
    c6.metric("Première année", int(metrics["annee_debut"]))
    c7.metric("Dernière année", int(metrics["annee_fin"]))

    st.divider()

    left, right = st.columns(2)

    with left:
        section_title("Rendement moyen par région")
        st.bar_chart(
            data["regions"],
            x="region",
            y="rendement_moyen",
            color="#398252",
        )

    with right:
        section_title("Top 10 des cultures")
        st.bar_chart(
            data["crops"],
            x="crop",
            y="rendement_moyen",
            color="#78A96C",
        )

    st.divider()

    section_title("Répartition des observations par saison")
    st.bar_chart(
        data["seasons"],
        x="season",
        y="observations",
        color="#4B8964",
    )

    st.caption(
        "Source : entrepôt Hive / HDFS — fichiers ORC partitionnés. "
        "Agrégations calculées avec Apache Spark."
    )

except Exception as exc:
    st.error("Impossible de charger les données agricoles depuis HDFS.")
    st.code(str(exc))
    st.warning(
        "Vérifie que le NameNode et le DataNode sont actifs, "
        "et que le chemin ORC est accessible."
    )
