from pathlib import Path

import streamlit as st
from pyspark.ml import PipelineModel
from pyspark.sql import functions as F

from app.config import RANDOM_FOREST_PATH
from app.utils.data import get_agriculture_df, get_spark
from app.utils.styles import page_header, section_title


# =========================================================
# OPTIONS ISSUES DES DONNEES AGRICOLES HDFS
# =========================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_prediction_options():
    """Récupère les catégories et statistiques depuis la table ORC."""

    df = get_agriculture_df()

    crops = [
        row["crop"]
        for row in (
            df.select("crop")
            .distinct()
            .orderBy("crop")
            .collect()
        )
    ]

    states = (
        df.select("state", "region")
        .distinct()
        .orderBy("state")
        .collect()
    )

    seasons = [
        row["season"]
        for row in (
            df.select("season")
            .distinct()
            .orderBy("season")
            .collect()
        )
    ]

    # Association réelle entre état et région.
    state_regions = {}
    for row in states:
        state_regions[row["state"]] = row["region"]

    numeric_columns = [
        "area",
        "annual_rainfall",
        "fertilizer",
        "pesticide",
    ]

    statistics = {}

    for column in numeric_columns:
        values = df.approxQuantile(
            column,
            [0.0, 0.5, 0.99, 1.0],
            0.01,
        )

        if len(values) == 4:
            minimum, median, percentile_99, maximum = values

            statistics[column] = {
                "minimum": float(minimum),
                "median": float(median),
                "percentile_99": float(percentile_99),
                "maximum": float(maximum),
            }

    years = df.agg(
        F.min("crop_year").alias("minimum"),
        F.max("crop_year").alias("maximum"),
    ).first()

    return {
        "crops": crops,
        "states": list(state_regions.keys()),
        "state_regions": state_regions,
        "seasons": seasons,
        "statistics": statistics,
        "year_min": int(years["minimum"]),
        "year_max": int(years["maximum"]),
    }


# =========================================================
# CHARGEMENT DU PIPELINE RANDOM FOREST
# =========================================================

@st.cache_resource(show_spinner="Chargement du modèle Random Forest...")
def load_random_forest():
    """Charge le PipelineModel MLlib déjà entraîné."""

    if not Path(RANDOM_FOREST_PATH).exists():
        raise FileNotFoundError(
            f"Modèle introuvable : {RANDOM_FOREST_PATH}"
        )

    return PipelineModel.load(
        Path(RANDOM_FOREST_PATH).as_uri()
    )


# =========================================================
# EXECUTION D'UNE PREDICTION
# =========================================================

def predict_yield(
    crop,
    state,
    season,
    region,
    crop_year,
    area,
    annual_rainfall,
    fertilizer,
    pesticide,
):
    """Applique le pipeline complet à une nouvelle observation."""

    spark = get_spark()
    model = load_random_forest()

    input_data = [{
        "crop": crop,
        "state": state,
        "season": season,
        "region": region,
        "crop_year": int(crop_year),
        "area": float(area),
        "annual_rainfall": float(annual_rainfall),
        "fertilizer": float(fertilizer),
        "pesticide": float(pesticide),
    }]

    input_df = spark.createDataFrame(input_data)

    predictions = model.transform(input_df)

    result = predictions.select("prediction").first()

    return float(result["prediction"])


# =========================================================
# EN-TETE
# =========================================================

page_header(
    "PREDICTIVE SIMULATION",
    "Prédiction du rendement",
    "Estime le rendement agricole à partir des caractéristiques "
    "d'une culture, de sa localisation et de ses conditions agricoles.",
)


# =========================================================
# VERIFICATION ET CHARGEMENT DES OPTIONS
# =========================================================

try:
    with st.spinner("Chargement des données agricoles depuis HDFS..."):
        options = get_prediction_options()

except Exception as error:
    st.error(
        "Impossible de récupérer les paramètres agricoles depuis HDFS."
    )
    st.exception(error)
    st.stop()


if not options["crops"] or not options["states"] or not options["seasons"]:
    st.error("Les données agricoles ne contiennent pas assez de catégories.")
    st.stop()


# =========================================================
# PRESENTATION DU MODELE
# =========================================================

section_title("Modèle de prédiction")

model_col1, model_col2, model_col3 = st.columns(3)

with model_col1:
    st.metric("Algorithme", "Random Forest")

with model_col2:
    st.metric("Nombre d'arbres", "30")

with model_col3:
    st.metric("Coefficient R²", "0.8856")

st.caption(
    "Pipeline Spark MLlib préalablement entraîné et enregistré. "
    "Aucun réentraînement n'est effectué pendant la prédiction."
)


# =========================================================
# FORMULAIRE DE SAISIE
# =========================================================

section_title("Caractéristiques de la culture")

with st.form("agricultural_prediction_form"):

    st.markdown("#### 1. Informations agricoles")

    col_crop, col_season = st.columns(2)

    with col_crop:
        selected_crop = st.selectbox(
            "Culture",
            options["crops"],
            help="Culture agricole à évaluer.",
        )

    with col_season:
        selected_season = st.selectbox(
            "Saison",
            options["seasons"],
        )

    st.markdown("#### 2. Localisation")

    col_state, col_region = st.columns(2)

    with col_state:
        selected_state = st.selectbox(
            "État",
            options["states"],
        )

    selected_region = options["state_regions"][selected_state]

    with col_region:
        st.text_input(
            "Région associée",
            value=selected_region,
            disabled=True,
            help="Région récupérée automatiquement depuis les données HDFS.",
        )

    st.markdown("#### 3. Conditions de production")

    year_col, area_col = st.columns(2)

    with year_col:
        selected_year = st.number_input(
            "Année de culture",
            min_value=options["year_min"],
            max_value=options["year_max"],
            value=options["year_max"],
            step=1,
        )

    area_stats = options["statistics"]["area"]
    rainfall_stats = options["statistics"]["annual_rainfall"]
    fertilizer_stats = options["statistics"]["fertilizer"]
    pesticide_stats = options["statistics"]["pesticide"]

    with area_col:
        selected_area = st.number_input(
            "Surface cultivée",
            min_value=0.0,
            max_value=max(area_stats["maximum"], 1.0),
            value=max(area_stats["median"], 0.0),
            step=max(area_stats["median"] * 0.05, 1.0),
            format="%.2f",
            help="Unité identique à celle du dataset.",
        )

    rainfall_col, fertilizer_col, pesticide_col = st.columns(3)

    with rainfall_col:
        selected_rainfall = st.number_input(
            "Précipitations annuelles",
            min_value=0.0,
            max_value=max(rainfall_stats["maximum"], 1.0),
            value=max(rainfall_stats["median"], 0.0),
            step=max(rainfall_stats["median"] * 0.05, 1.0),
            format="%.2f",
            help="Précipitations annuelles dans l'unité du dataset.",
        )

    with fertilizer_col:
        selected_fertilizer = st.number_input(
            "Engrais",
            min_value=0.0,
            max_value=max(fertilizer_stats["maximum"], 1.0),
            value=max(fertilizer_stats["median"], 0.0),
            step=max(fertilizer_stats["median"] * 0.05, 1.0),
            format="%.2f",
            help="Quantité d'engrais dans l'unité du dataset.",
        )

    with pesticide_col:
        selected_pesticide = st.number_input(
            "Pesticides",
            min_value=0.0,
            max_value=max(pesticide_stats["maximum"], 1.0),
            value=max(pesticide_stats["median"], 0.0),
            step=max(pesticide_stats["median"] * 0.05, 1.0),
            format="%.2f",
            help="Quantité de pesticides dans l'unité du dataset.",
        )

    submitted = st.form_submit_button(
        "Prédire le rendement",
        type="primary",
        use_container_width=True,
    )


# =========================================================
# RESULTAT DE LA PREDICTION
# =========================================================

if submitted:

    try:
        with st.spinner("Calcul de la prédiction avec Spark MLlib..."):

            predicted_yield = predict_yield(
                crop=selected_crop,
                state=selected_state,
                season=selected_season,
                region=selected_region,
                crop_year=selected_year,
                area=selected_area,
                annual_rainfall=selected_rainfall,
                fertilizer=selected_fertilizer,
                pesticide=selected_pesticide,
            )

        if predicted_yield != predicted_yield:
            st.error("Le modèle a retourné une valeur non valide.")
            st.stop()

        st.divider()
        section_title("Résultat de la prédiction")

        st.success("Prédiction calculée avec le modèle Random Forest.")

        result_col1, result_col2 = st.columns([1.2, 1])

        with result_col1:
            st.metric(
                "Rendement agricole estimé",
                f"{predicted_yield:,.4f}".replace(",", " "),
            )

        with result_col2:
            st.metric(
                "Culture sélectionnée",
                selected_crop,
            )

        st.markdown("#### Récapitulatif des paramètres")

        st.dataframe(
            {
                "Paramètre": [
                    "Culture",
                    "État",
                    "Région",
                    "Saison",
                    "Année",
                    "Surface",
                    "Précipitations annuelles",
                    "Engrais",
                    "Pesticides",
                ],
                "Valeur": [
                    selected_crop,
                    selected_state,
                    selected_region,
                    selected_season,
                    selected_year,
                    f"{selected_area:,.2f}",
                    f"{selected_rainfall:,.2f}",
                    f"{selected_fertilizer:,.2f}",
                    f"{selected_pesticide:,.2f}",
                ],
            },
            hide_index=True,
            use_container_width=True,
        )

        st.caption(
            "La prédiction est une estimation statistique issue du modèle. "
            "Elle dépend de la qualité et du domaine de couverture "
            "des données d'entraînement. Aucune garantie de rendement réel."
        )

    except Exception as error:
        st.error(
            "Une erreur est survenue pendant l'exécution de la prédiction."
        )
        st.exception(error)


# =========================================================
# INFORMATIONS ET LIMITES
# =========================================================

section_title("À propos de cette prédiction")

st.markdown(
    """
    Le système utilise le pipeline complet sauvegardé après l'entraînement
    avec Apache Spark MLlib.

    **Variables utilisées :**
    - Culture, État, Saison et Région.
    - Année de culture et surface cultivée.
    - Précipitations annuelles.
    - Quantités d'engrais et de pesticides.

    **Précautions d'interprétation :**
    - Les unités des valeurs saisies doivent correspondre à celles du dataset.
    - Une prédiction est plus fiable lorsque les paramètres restent proches
      des observations utilisées pendant l'entraînement.
    - Le modèle ne prend pas en compte la température, car cette variable
      n'est pas présente dans le dataset utilisé.
    - Le résultat est une estimation et non une garantie de production.
    """
)
