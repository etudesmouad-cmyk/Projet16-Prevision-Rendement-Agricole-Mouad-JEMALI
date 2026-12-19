import streamlit as st
from pyspark.sql import functions as F

from app.utils.data import get_agriculture_df
from app.utils.styles import page_header, section_title


@st.cache_data(ttl=300, show_spinner=False)
def get_climate_options():
    """Récupère les valeurs disponibles pour les filtres."""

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
def get_climate_data(region, crop, year_start, year_end):
    """Calcule les indicateurs climatiques avec Apache Spark."""

    df = get_agriculture_df()

    filtered = df.filter(
        (F.col("crop_year") >= year_start)
        & (F.col("crop_year") <= year_end)
        & F.col("annual_rainfall").isNotNull()
        & F.col("yield").isNotNull()
    )

    if region != "Toutes":
        filtered = filtered.filter(F.col("region") == region)

    if crop != "Toutes":
        filtered = filtered.filter(F.col("crop") == crop)

    metrics = filtered.agg(
        F.count("*").alias("observations"),
        F.round(F.avg("annual_rainfall"), 2).alias("pluie_moyenne"),
        F.round(F.min("annual_rainfall"), 2).alias("pluie_min"),
        F.round(F.max("annual_rainfall"), 2).alias("pluie_max"),
        F.round(F.corr("annual_rainfall", "yield"), 4).alias("correlation"),
        F.round(F.avg("yield"), 3).alias("rendement_moyen"),
    ).first().asDict()

    by_region = (
        filtered.groupBy("region")
        .agg(
            F.round(F.avg("annual_rainfall"), 2).alias("pluie_moyenne"),
            F.round(F.avg("yield"), 3).alias("rendement_moyen"),
            F.count("*").alias("observations"),
        )
        .orderBy(F.desc("pluie_moyenne"))
        .toPandas()
    )

    by_year = (
        filtered.groupBy("crop_year")
        .agg(
            F.round(F.avg("annual_rainfall"), 2).alias("pluie_moyenne"),
            F.round(F.avg("yield"), 3).alias("rendement_moyen"),
        )
        .orderBy("crop_year")
        .toPandas()
    )

    by_rainfall = (
        filtered.withColumn(
            "niveau_pluie",
            F.when(F.col("annual_rainfall") < 500, "Moins de 500 mm")
            .when(F.col("annual_rainfall") < 1000, "500 à 999 mm")
            .when(F.col("annual_rainfall") < 1500, "1 000 à 1 499 mm")
            .when(F.col("annual_rainfall") < 2000, "1 500 à 1 999 mm")
            .otherwise("2 000 mm et plus"),
        )
        .groupBy("niveau_pluie")
        .agg(
            F.round(F.avg("yield"), 3).alias("rendement_moyen"),
            F.round(F.avg("annual_rainfall"), 2).alias("pluie_moyenne"),
            F.count("*").alias("observations"),
        )
        .toPandas()
    )

    by_rainfall["ordre"] = by_rainfall["niveau_pluie"].map({
        "Moins de 500 mm": 1,
        "500 à 999 mm": 2,
        "1 000 à 1 499 mm": 3,
        "1 500 à 1 999 mm": 4,
        "2 000 mm et plus": 5,
    })

    by_rainfall = (
        by_rainfall.sort_values("ordre")
        .drop(columns="ordre")
        .reset_index(drop=True)
    )

    scatter = (
        filtered.withColumn(
            "pluie_tranche",
            F.floor(F.col("annual_rainfall") / 100) * 100,
        )
        .groupBy("pluie_tranche")
        .agg(
            F.round(F.avg("yield"), 3).alias("rendement_moyen"),
            F.count("*").alias("observations"),
        )
        .orderBy("pluie_tranche")
        .toPandas()
    )

    return {
        "metrics": metrics,
        "regions": by_region,
        "years": by_year,
        "rainfall": by_rainfall,
        "scatter": scatter,
    }


# ---------------------------------------------------------
# EN-TETE
# ---------------------------------------------------------

page_header(
    "CLIMATE INTELLIGENCE",
    "Analyse climatique",
    "Explore les précipitations annuelles et étudie leur "
    "relation statistique avec les rendements agricoles.",
)


# ---------------------------------------------------------
# FILTRES
# ---------------------------------------------------------

try:
    regions, crops, min_year, max_year = get_climate_options()

    section_title("Paramètres d'analyse")

    col_region, col_crop, col_year = st.columns([1, 1, 1.5])

    with col_region:
        selected_region = st.selectbox(
            "Région",
            ["Toutes"] + regions,
            key="climate_region",
        )

    with col_crop:
        selected_crop = st.selectbox(
            "Culture",
            ["Toutes"] + crops,
            key="climate_crop",
        )

    with col_year:
        selected_years = st.slider(
            "Période d'analyse",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year),
            key="climate_years",
        )

    year_start, year_end = selected_years

    with st.spinner("Analyse des précipitations avec Apache Spark..."):
        data = get_climate_data(
            selected_region,
            selected_crop,
            year_start,
            year_end,
        )

    metrics = data["metrics"]

    if not metrics["observations"]:
        st.warning(
            "Aucune observation climatique ne correspond aux filtres."
        )
        st.stop()

    # -----------------------------------------------------
    # INDICATEURS
    # -----------------------------------------------------

    st.divider()
    section_title("Indicateurs climatiques")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Observations",
        f'{metrics["observations"]:,}'.replace(",", " "),
    )

    c2.metric(
        "Précipitations moyennes",
        f'{metrics["pluie_moyenne"]:,.2f} mm'
        if metrics["pluie_moyenne"] is not None else "N/A",
    )

    c3.metric(
        "Précipitations minimales",
        f'{metrics["pluie_min"]:,.2f} mm'
        if metrics["pluie_min"] is not None else "N/A",
    )

    c4.metric(
        "Précipitations maximales",
        f'{metrics["pluie_max"]:,.2f} mm'
        if metrics["pluie_max"] is not None else "N/A",
    )

    st.caption(
        f"Sélection : {selected_region} · {selected_crop} · "
        f"{year_start}–{year_end}"
    )

    # -----------------------------------------------------
    # PRECIPITATIONS PAR REGION
    # -----------------------------------------------------

    st.divider()
    section_title("Précipitations moyennes par région")

    if not data["regions"].empty:
        st.bar_chart(
            data["regions"],
            x="region",
            y="pluie_moyenne",
            color="#398252",
            x_label="Région",
            y_label="Précipitations moyennes (mm)",
            width="stretch",
        )

        with st.expander("Consulter les statistiques régionales"):
            st.dataframe(
                data["regions"],
                width="stretch",
                hide_index=True,
            )

    # -----------------------------------------------------
    # EVOLUTION ANNUELLE
    # -----------------------------------------------------

    st.divider()
    section_title("Évolution annuelle des précipitations")

    if not data["years"].empty:
        st.line_chart(
            data["years"],
            x="crop_year",
            y="pluie_moyenne",
            color="#398252",
            x_label="Année",
            y_label="Précipitations moyennes (mm)",
            width="stretch",
        )

        with st.expander("Comparer pluie et rendement par année"):
            st.dataframe(
                data["years"],
                width="stretch",
                hide_index=True,
            )

    # -----------------------------------------------------
    # NIVEAUX DE PRECIPITATIONS
    # -----------------------------------------------------

    st.divider()
    section_title("Rendement selon le niveau de précipitations")

    st.caption(
        "Les observations sont regroupées selon cinq intervalles "
        "de précipitations annuelles."
    )

    if not data["rainfall"].empty:
        left, right = st.columns(2)

        with left:
            st.markdown("**Rendement moyen par niveau de pluie**")
            st.bar_chart(
                data["rainfall"],
                x="niveau_pluie",
                y="rendement_moyen",
                color="#78A96C",
                x_label="Niveau de précipitations",
                y_label="Rendement moyen",
                width="stretch",
            )

        with right:
            st.markdown("**Nombre d'observations par niveau**")
            st.bar_chart(
                data["rainfall"],
                x="niveau_pluie",
                y="observations",
                color="#4B8964",
                x_label="Niveau de précipitations",
                y_label="Observations",
                width="stretch",
            )

        with st.expander("Détail des intervalles"):
            st.dataframe(
                data["rainfall"],
                width="stretch",
                hide_index=True,
            )

    # -----------------------------------------------------
    # RELATION PLUIE / RENDEMENT
    # -----------------------------------------------------

    st.divider()
    section_title("Relation entre précipitations et rendement")

    correlation = metrics["correlation"]

    left, right = st.columns([1, 2])

    with left:
        st.metric(
            "Corrélation de Pearson",
            f"{correlation:.4f}" if correlation is not None else "N/A",
        )

        if correlation is not None:
            if correlation > 0.5:
                interpretation = "Association linéaire positive marquée."
            elif correlation > 0.1:
                interpretation = "Association linéaire positive faible à modérée."
            elif correlation >= -0.1:
                interpretation = "Association linéaire très faible ou quasi nulle."
            elif correlation >= -0.5:
                interpretation = "Association linéaire négative faible à modérée."
            else:
                interpretation = "Association linéaire négative marquée."

            st.info(interpretation)

    with right:
        st.markdown("**Rendement moyen selon les tranches de pluie**")

        if not data["scatter"].empty:
            st.scatter_chart(
                data["scatter"],
                x="pluie_tranche",
                y="rendement_moyen",
                size="observations",
                color="#398252",
                x_label="Précipitations (mm, tranche de 100 mm)",
                y_label="Rendement moyen",
                width="stretch",
            )

    st.caption(
        "La corrélation mesure une association linéaire, "
        "pas une relation de causalité. Les rendements peuvent "
        "également dépendre de la culture, de la région, "
        "des pratiques agricoles et d'autres facteurs."
    )

    # -----------------------------------------------------
    # SOURCE
    # -----------------------------------------------------

    st.divider()

    st.caption(
        "Source : agriculture_dw.crop_yield_clean — "
        "entrepôt ORC partitionné dans HDFS. "
        "Variable climatique utilisée : Annual_Rainfall. "
        "Agrégations et corrélation calculées avec Apache Spark."
    )

except Exception as exc:
    st.error("Une erreur est survenue pendant l'analyse climatique.")
    st.exception(exc)
    st.warning(
        "Vérifie que HDFS est accessible et que la session Spark "
        "est toujours active."
    )
