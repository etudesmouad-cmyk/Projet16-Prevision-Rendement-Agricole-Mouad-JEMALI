from pathlib import Path

import pandas as pd
import streamlit as st

from app.config import PROJECT_ROOT, RANDOM_FOREST_PATH, LINEAR_REGRESSION_PATH
from app.utils.styles import page_header, section_title


# =========================================================
# RESULTATS DE LA COMPARAISON MLlib
# Même découpage entraînement / test pour les deux modèles
# =========================================================

MODEL_RESULTS = pd.DataFrame(
    [
        {
            "Modèle": "Linear Regression",
            "RMSE": 447.2159,
            "MAE": 66.5980,
            "R²": 0.7365,
        },
        {
            "Modèle": "Random Forest",
            "RMSE": 294.6672,
            "MAE": 22.8170,
            "R²": 0.8856,
        },
    ]
)

TRAIN_SIZE = 15806
TEST_SIZE = 3883


# =========================================================
# LECTURE DE L'IMPORTANCE DES VARIABLES
# Source : résultat enregistré après entraînement MLlib
# =========================================================

@st.cache_data(ttl=300, show_spinner=False)
def load_feature_importance():
    csv_path = (
        PROJECT_ROOT
        / "reports"
        / "random_forest_feature_importance.csv"
    )

    if not csv_path.exists():
        return None

    importance = pd.read_csv(csv_path)

    required_columns = {"rang", "variable", "importance"}

    if not required_columns.issubset(importance.columns):
        return None

    importance["importance"] = pd.to_numeric(
        importance["importance"],
        errors="coerce",
    )

    importance = importance.dropna(
        subset=["rang", "variable", "importance"]
    )

    return importance.sort_values("rang")


# =========================================================
# EN-TETE
# =========================================================

page_header(
    "PREDICTIVE MODELING",
    "Machine Learning",
    "Évaluation des modèles de prédiction agricole "
    "entraînés avec Apache Spark MLlib.",
)


# =========================================================
# PRESENTATION GENERALE
# =========================================================

section_title("Vue d'ensemble de l'entraînement")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Observations d'entraînement", f"{TRAIN_SIZE:,}".replace(",", " "))

with col2:
    st.metric("Observations de test", f"{TEST_SIZE:,}".replace(",", " "))

with col3:
    st.metric("Modèles comparés", "2")

with col4:
    st.metric("Meilleur modèle", "Random Forest")

st.caption(
    "Les deux algorithmes ont été évalués sur le même découpage "
    "des données : 80 % pour l'entraînement et 20 % pour le test."
)


# =========================================================
# COMPARAISON DES MODELES
# =========================================================

section_title("Comparaison des performances")

st.markdown(
    """
    Trois indicateurs sont utilisés pour évaluer la qualité des modèles :

    - **RMSE** : pénalise davantage les erreurs de grande amplitude.
    - **MAE** : mesure l'erreur absolue moyenne.
    - **R²** : mesure la proportion de variance expliquée par le modèle.

    Pour RMSE et MAE, une valeur plus faible est préférable.
    Pour R², une valeur plus proche de 1 est préférable.
    """
)

st.dataframe(
    MODEL_RESULTS.style.format(
        {
            "RMSE": "{:.4f}",
            "MAE": "{:.4f}",
            "R²": "{:.4f}",
        }
    ),
    use_container_width=True,
    hide_index=True,
)

st.markdown("#### Résultats du Random Forest")

rf = MODEL_RESULTS.loc[
    MODEL_RESULTS["Modèle"] == "Random Forest"
].iloc[0]

lr = MODEL_RESULTS.loc[
    MODEL_RESULTS["Modèle"] == "Linear Regression"
].iloc[0]

improvement_rmse = (lr["RMSE"] - rf["RMSE"]) / lr["RMSE"] * 100
improvement_mae = (lr["MAE"] - rf["MAE"]) / lr["MAE"] * 100

metric1, metric2, metric3 = st.columns(3)

with metric1:
    st.metric(
        "RMSE",
        f'{rf["RMSE"]:.4f}',
        delta=f"-{improvement_rmse:.1f} %",
        delta_color="normal",
    )

with metric2:
    st.metric(
        "MAE",
        f'{rf["MAE"]:.4f}',
        delta=f"-{improvement_mae:.1f} %",
        delta_color="normal",
    )

with metric3:
    st.metric(
        "Coefficient R²",
        f'{rf["R²"]:.4f}',
        delta=f'{(rf["R²"] - lr["R²"]):+.4f}',
        delta_color="normal",
    )


# =========================================================
# GRAPHIQUES COMPARATIFS
# =========================================================

section_title("Visualisation comparative")

tab_rmse, tab_mae, tab_r2 = st.tabs(
    ["RMSE", "MAE", "R²"]
)

with tab_rmse:
    st.markdown("**Erreur quadratique moyenne — plus faible = meilleur**")
    chart_rmse = MODEL_RESULTS.set_index("Modèle")[["RMSE"]]
    st.bar_chart(chart_rmse, y="RMSE", color="#398252")

with tab_mae:
    st.markdown("**Erreur absolue moyenne — plus faible = meilleur**")
    chart_mae = MODEL_RESULTS.set_index("Modèle")[["MAE"]]
    st.bar_chart(chart_mae, y="MAE", color="#398252")

with tab_r2:
    st.markdown("**Coefficient de détermination — plus élevé = meilleur**")
    chart_r2 = MODEL_RESULTS.set_index("Modèle")[["R²"]]
    st.bar_chart(chart_r2, y="R²", color="#398252")


# =========================================================
# IMPORTANCE DES VARIABLES
# =========================================================

section_title("Importance des variables explicatives")

st.markdown(
    """
    Le graphique suivant présente les variables qui contribuent le plus
    aux prédictions du modèle Random Forest.

    Les valeurs sont issues du fichier de résultats généré lors
    de l'entraînement MLlib. Elles ne sont pas recalculées par le dashboard.
    """
)

importance = load_feature_importance()

if importance is None or importance.empty:
    st.warning(
        "Le fichier d'importance des variables est introuvable "
        "ou son format est invalide."
    )
else:
    top_features = importance.head(10).copy()

    top_features["importance_pct"] = (
        top_features["importance"] * 100
    )

    top_features["variable"] = (
        top_features["variable"]
        .str.replace("_vec_", " — ", regex=False)
        .str.replace("_", " ", regex=False)
    )

    top_features = top_features.sort_values(
        "importance_pct",
        ascending=True,
    )

    importance_chart = top_features[
        ["variable", "importance_pct"]
    ].reset_index(drop=True)

    st.bar_chart(
        importance_chart,
        x="importance_pct",
        y="variable",
        horizontal=True,
        x_label="Importance (%)",
        y_label="Variable",
        color="#398252",
    )

    display_importance = importance.head(10)[
        ["rang", "variable", "importance"]
    ].copy()

    display_importance["importance (%)"] = (
        display_importance["importance"] * 100
    )

    st.dataframe(
        display_importance[
            ["rang", "variable", "importance (%)"]
        ].style.format(
            {"importance (%)": "{:.3f} %"}
        ),
        use_container_width=True,
        hide_index=True,
    )

    coconut = importance.loc[
        importance["variable"] == "crop_vec_Coconut",
        "importance",
    ]

    if not coconut.empty:
        st.info(
            f"La variable associée à la culture Coconut représente "
            f"{coconut.iloc[0] * 100:.2f} % de l'importance totale "
            f"mesurée par le modèle."
        )


# =========================================================
# CONFIGURATION DU RANDOM FOREST
# =========================================================

section_title("Configuration du modèle Random Forest")

config1, config2, config3, config4 = st.columns(4)

with config1:
    st.metric("Nombre d'arbres", "30")

with config2:
    st.metric("Profondeur maximale", "8")

with config3:
    st.metric("Minimum par feuille", "5")

with config4:
    st.metric("Seed", "42")

st.markdown("#### Variables utilisées")

st.markdown(
    """
    **Variables catégorielles**
    - Culture (`crop`)
    - État (`state`)
    - Saison (`season`)
    - Région (`region`)

    **Variables numériques**
    - Année de culture (`crop_year`)
    - Surface cultivée (`area`)
    - Précipitations annuelles (`annual_rainfall`)
    - Quantité d'engrais (`fertilizer`)
    - Quantité de pesticides (`pesticide`)

    La variable `Production` est exclue des prédicteurs afin d'éviter
    une fuite d'information (*target leakage*).
    """
)


# =========================================================
# VALIDATION DES MODELES ENREGISTRES
# =========================================================

section_title("Modèles MLlib enregistrés")

model_col1, model_col2 = st.columns(2)

with model_col1:
    st.markdown("**Random Forest**")
    if Path(RANDOM_FOREST_PATH).exists():
        st.success("Modèle enregistré et répertoire présent.")
        st.caption(str(RANDOM_FOREST_PATH))
    else:
        st.error("Répertoire du modèle introuvable.")

with model_col2:
    st.markdown("**Linear Regression**")
    if Path(LINEAR_REGRESSION_PATH).exists():
        st.success("Modèle enregistré et répertoire présent.")
        st.caption(str(LINEAR_REGRESSION_PATH))
    else:
        st.error("Répertoire du modèle introuvable.")


# =========================================================
# INTERPRETATION ET LIMITES
# =========================================================

section_title("Interprétation des résultats")

st.markdown(
    f"""
    Le modèle **Random Forest** obtient les meilleures performances
    sur le jeu de test utilisé :

    - Son RMSE est inférieur de **{improvement_rmse:.1f} %**
      à celui de la régression linéaire.
    - Son MAE est inférieur de **{improvement_mae:.1f} %**.
    - Son coefficient R² atteint **{rf["R²"]:.4f}**,
      contre **{lr["R²"]:.4f}** pour Linear Regression.

    Ces résultats indiquent que Random Forest décrit mieux les relations
    présentes dans ce jeu de données et ce découpage expérimental.
    """
)

st.warning(
    "Limites : l'importance d'une variable ne démontre pas une relation "
    "causale. La forte importance de Coconut peut notamment refléter "
    "les différences d'échelle entre les cultures. Les performances "
    "mesurées sur ce jeu de test ne garantissent pas une généralisation "
    "identique à de nouvelles régions ou saisons."
)

st.caption(
    "Technologie : Apache Spark MLlib | "
    "Algorithmes : Linear Regression et Random Forest | "
    "Environnement : AgriTech Dashboard"
)
