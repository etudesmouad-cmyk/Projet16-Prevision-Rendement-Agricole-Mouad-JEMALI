import streamlit as st
from pyspark.sql import functions as F

from app.utils.data import get_agriculture_df
from app.utils.styles import page_header, section_title


@st.cache_data(ttl=300, show_spinner=False)
def get_analysis_options():
    """Récupère les valeurs disponibles pour alimenter les filtres."""

    df = get_agriculture_df()

    regions = [
        row["region"]
        for row in (
            df.select("region")
            .distinct()
            .orderBy("region")
            .collect()
        )
    ]

    crops = [
        row["crop"]
        for row in (
            df.select("crop")
            .distinct()
            .orderBy("crop")
            .collect()
        )
    ]

    years = df.agg(
        F.min("crop_year").alias("minimum"),
        F.max("crop_year").alias("maximum"),
    ).first()

    return regions, crops, int(years["minimum"]), int(years["maximum"])


@st.cache_data(ttl=300, show_spinner=False)
def get_analysis_data(region, crop, year_start, year_end):
    """Calcule les indicateurs et graphiques avec Spark."""

    df = get_agriculture_df()

    filtered = df.filter(
        (F.col("crop_year") >= year_start)
        & (F.col("crop_year") <= year_end)
    )

    if region != "Toutes":
        filtered = filtered.filter(F.col("region") == region)

    if crop != "Toutes":
        filtered = filtered.filter(F.col("crop") == crop)

    metrics = filtered.agg(
        F.count("*").alias("observations"),
        F.round(F.avg(F.col("yield")), 3).alias("rendement_moyen"),
        F.countDistinct("region").alias("nombre_regions"),
        F.countDistinct("crop").alias("nombre_cultures"),
    ).first().asDict()

    by_region = (
        filtered.groupBy("region")
        .agg(
            F.round(F.avg(F.col("yield")), 3).alias("rendement_moyen"),
            F.count("*").alias("observations"),
        )
        .orderBy(F.desc("rendement_moyen"))
        .toPandas()
    )

    by_crop = (
        filtered.groupBy("crop")
        .agg(
            F.round(F.avg(F.col("yield")), 3).alias("rendement_moyen"),
            F.count("*").alias("observations"),
        )
        .orderBy(F.desc("rendement_moyen"))
        .limit(10)
        .toPandas()
    )

    by_year = (
        filtered.groupBy("crop_year")
        .agg(
            F.round(F.avg(F.col("yield")), 3).alias("rendement_moyen"),
            F.count("*").alias("observations"),
        )
        .orderBy("crop_year")
        .toPandas()
    )

    by_season = (
        filtered.groupBy("season")
        .agg(
            F.round(F.avg(F.col("yield")), 3).alias("rendement_moyen"),
            F.count("*").alias("observations"),
        )
        .orderBy(F.desc("rendement_moyen"))
        .toPandas()
    )

    return {
        "metrics": metrics,
        "regions": by_region,
        "crops": by_crop,
        "years": by_year,
        "seasons": by_season,
    }


# ---------------------------------------------------------
# EN-TETE
# ---------------------------------------------------------

page_header(
    "AGRICULTURAL PERFORMANCE",
    "Analyses agricoles",
    "Explore les rendements et compare les performances "
    "des cultures, des régions et des saisons.",
)


# ---------------------------------------------------------
# FILTRES
# ---------------------------------------------------------

try:
    regions, crops, min_year, max_year = get_analysis_options()

    section_title("Paramètres d'analyse")

    col_region, col_crop, col_year = st.columns([1, 1, 1.5])

    with col_region:
        selected_region = st.selectbox(
            "Région",
            ["Toutes"] + regions,
            key="analysis_region",
        )

    with col_crop:
        selected_crop = st.selectbox(
            "Culture",
            ["Toutes"] + crops,
            key="analysis_crop",
        )

    with col_year:
        selected_years = st.slider(
            "Période d'analyse",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year),
            step=1,
            key="analysis_years",
        )

    year_start, year_end = selected_years

    with st.spinner("Calcul des analyses avec Apache Spark..."):
        data = get_analysis_data(
            selected_region,
            selected_crop,
            year_start,
            year_end,
        )

    metrics = data["metrics"]

    if not metrics["observations"]:
        st.warning(
            "Aucune observation ne correspond aux filtres sélectionnés."
        )
        st.stop()

    # -----------------------------------------------------
    # INDICATEURS
    # -----------------------------------------------------

    st.divider()
    section_title("Indicateurs de la sélection")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Observations",
        f'{metrics["observations"]:,}'.replace(",", " "),
    )

    k2.metric(
        "Rendement moyen",
        f'{metrics["rendement_moyen"]:.3f}'
        if metrics["rendement_moyen"] is not None else "N/A",
    )

    k3.metric("Régions", metrics["nombre_regions"])
    k4.metric("Cultures", metrics["nombre_cultures"])

    st.caption(
        f"Filtres actifs : {selected_region} · {selected_crop} · "
        f"{year_start}–{year_end}"
    )

    # -----------------------------------------------------
    # ANALYSE REGIONALE
    # -----------------------------------------------------

    st.divider()
    section_title("Performance par région")

    if not data["regions"].empty:
        st.bar_chart(
            data["regions"],
            x="region",
            y="rendement_moyen",
            color="#398252",
        )

        with st.expander("Voir le détail des régions"):
            st.dataframe(
                data["regions"],
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("Aucune donnée régionale disponible.")

    # -----------------------------------------------------
    # ANALYSE DES CULTURES
    # -----------------------------------------------------

    st.divider()
    section_title("Classement des cultures")

    st.caption(
        "Classement des dix cultures ayant le rendement moyen "
        "le plus élevé dans la sélection actuelle."
    )

    if not data["crops"].empty:
        st.bar_chart(
            data["crops"],
            x="crop",
            y="rendement_moyen",
            color="#78A96C",
        )

        with st.expander("Voir le détail des cultures"):
            st.dataframe(
                data["crops"],
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("Aucune donnée sur les cultures disponible.")

    # -----------------------------------------------------
    # EVOLUTION ANNUELLE
    # -----------------------------------------------------

    st.divider()
    section_title("Évolution annuelle du rendement")

    if not data["years"].empty:
        st.line_chart(
            data["years"],
            x="crop_year",
            y="rendement_moyen",
            color="#398252",
        )

        with st.expander("Voir les statistiques annuelles"):
            st.dataframe(
                data["years"],
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("Aucune donnée annuelle disponible.")

    # -----------------------------------------------------
    # ANALYSE SAISONNIERE
    # -----------------------------------------------------

    st.divider()
    section_title("Comparaison des saisons")

    if not data["seasons"].empty:
        left, right = st.columns(2)

        with left:
            st.markdown("**Rendement moyen par saison**")
            st.bar_chart(
                data["seasons"],
                x="season",
                y="rendement_moyen",
                color="#4B8964",
            )

        with right:
            st.markdown("**Nombre d'observations par saison**")
            st.bar_chart(
                data["seasons"],
                x="season",
                y="observations",
                color="#78A96C",
            )
    else:
        st.info("Aucune donnée saisonnière disponible.")

    # -----------------------------------------------------
    # SOURCE
    # -----------------------------------------------------

    st.divider()

    st.caption(
        "Source : agriculture_dw.crop_yield_clean — "
        "entrepôt ORC partitionné dans HDFS. "
        "Filtres et agrégations exécutés avec Apache Spark."
    )

except Exception as exc:
    st.error("Une erreur est survenue pendant l'analyse agricole.")
    st.exception(exc)
    st.warning(
        "Vérifie que HDFS est accessible et que la session Spark "
        "est toujours active."
    )
