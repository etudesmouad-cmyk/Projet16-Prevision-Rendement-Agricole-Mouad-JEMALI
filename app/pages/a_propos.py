import streamlit as st

from app.config import (
    APP_NAME,
    APP_SUBTITLE,
    APP_AUTHOR,
    HDFS_PATH,
    EXPECTED_OBSERVATIONS,
)
from app.utils.styles import page_header, section_title


# =========================================================
# EN-TETE
# =========================================================

page_header(
    "PROJECT INFORMATION",
    "À propos du projet",
    "Découvrez la plateforme AgriTech, son architecture Big Data, "
    "ses technologies et les résultats de son système prédictif.",
)


# =========================================================
# PRESENTATION GENERALE
# =========================================================

st.markdown(
    """
    <div style="
        background: linear-gradient(120deg, #123D2B, #286544);
        padding: 30px;
        border-radius: 16px;
        color: white;
        margin-bottom: 22px;
    ">
        <div style="font-size:13px;letter-spacing:2px;color:#B8D9C0;">
            BIG DATA · AGRICULTURE · MACHINE LEARNING
        </div>
        <h2 style="color:white;margin:12px 0 8px 0;">
            AgriTech Dashboard
        </h2>
        <p style="color:#E1EFE4;font-size:16px;margin-bottom:14px;">
            Une plateforme analytique dédiée à l'exploitation des données
            agricoles et à la prévision du rendement grâce aux technologies
            Big Data et au Machine Learning.
        </p>
        <div style="font-size:12px;color:#C5DFCC;">
            PROJET 16 — PRÉVISION DU RENDEMENT AGRICOLE
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

section_title("Présentation du projet")

st.markdown(
    """
    Le projet consiste à concevoir une chaîne de traitement et d'analyse
    de données agricoles reposant sur un environnement Big Data.

    L'objectif est de collecter, stocker, préparer et analyser des
    observations agricoles, puis de construire un modèle de Machine Learning
    capable d'estimer le rendement à partir de plusieurs caractéristiques
    agronomiques, climatiques et géographiques.

    La plateforme AgriTech Dashboard fournit une interface interactive
    permettant de consulter les indicateurs, d'explorer les données,
    d'étudier les relations climatiques et d'effectuer des simulations
    de rendement.
    """
)


# =========================================================
# OBJECTIFS
# =========================================================

section_title("Objectifs principaux")

objectives = [
    (
        "01",
        "Ingestion distribuée",
        "Organiser les données agricoles dans HDFS.",
    ),
    (
        "02",
        "Entrepôt analytique",
        "Structurer les données avec Hive et le format ORC.",
    ),
    (
        "03",
        "Traitement Big Data",
        "Effectuer les transformations et agrégations avec Spark SQL.",
    ),
    (
        "04",
        "Modélisation prédictive",
        "Entraîner et comparer des modèles de régression avec Spark MLlib.",
    ),
    (
        "05",
        "Visualisation",
        "Présenter les résultats dans des interfaces interactives.",
    ),
]

for code, title, description in objectives:
    col_code, col_content = st.columns([0.12, 0.88])

    with col_code:
        st.markdown(
            f"""
            <div style="
                background:#E1EFE5;
                color:#286544;
                border-radius:10px;
                padding:10px;
                text-align:center;
                font-weight:800;
            ">{code}</div>
            """,
            unsafe_allow_html=True,
        )

    with col_content:
        st.markdown(f"**{title}**")
        st.caption(description)


# =========================================================
# ARCHITECTURE
# =========================================================

section_title("Architecture Big Data")

st.markdown(
    "La chaîne de traitement suit les étapes suivantes :"
)

st.code(
    """
        DATASET AGRICOLE
                |
                v
        INGESTION DES DONNEES
                |
                v
          APACHE HDFS
        Stockage distribué
                |
                v
           APACHE HIVE
        Entrepôt analytique
           Format ORC
                |
                v
          APACHE SPARK
        Spark SQL / PySpark
                |
                v
         SPARK MLlib
        Régression prédictive
                |
          +-----+------+
          |            |
          v            v
      ZEPPELIN     AGRITECH
      Notebooks    DASHBOARD
                   STREAMLIT
          |            |
          +-----+------+
                |
                v
       ANALYSE ET PREVISION
    """,
    language="text",
)

architecture_col1, architecture_col2 = st.columns(2)

with architecture_col1:
    st.markdown("**Stockage et préparation**")
    st.markdown(
        """
        - HDFS : stockage des données.
        - Hive : entrepôt analytique.
        - ORC : stockage en colonnes.
        - Spark SQL : transformations et analyses.
        """
    )

with architecture_col2:
    st.markdown("**Analyse et restitution**")
    st.markdown(
        """
        - Spark MLlib : entraînement des modèles.
        - Zeppelin : environnement de notebooks.
        - Streamlit : interface interactive.
        - Python : orchestration et développement.
        """
    )


# =========================================================
# TECHNOLOGIES
# =========================================================

section_title("Technologies utilisées")

technologies = [
    ("Apache Hadoop", "Stockage distribué HDFS", "BIG DATA"),
    ("Apache Hive", "Entrepôt de données et tables analytiques", "SQL"),
    ("Apache Spark", "Traitement distribué et Spark SQL", "PROCESSING"),
    ("Spark MLlib", "Algorithmes de Machine Learning", "AI / ML"),
    ("Apache Zeppelin", "Notebooks et exploration analytique", "NOTEBOOKS"),
    ("Python", "Langage de développement et traitement", "LANGUAGE"),
    ("Streamlit", "Interface web interactive", "DASHBOARD"),
    ("Ubuntu / WSL2", "Environnement de développement Linux", "SYSTEM"),
]

tech_cols = st.columns(2)

for index, (name, description, category) in enumerate(technologies):
    with tech_cols[index % 2]:
        st.markdown(
            f"""
            <div style="
                background:#FFFFFF;
                border:1px solid #E1EAE3;
                border-radius:12px;
                padding:17px;
                margin-bottom:12px;
                min-height:105px;
            ">
                <div style="
                    color:#398252;
                    font-size:10px;
                    font-weight:700;
                    letter-spacing:1px;
                ">{category}</div>
                <div style="
                    color:#173B2B;
                    font-size:17px;
                    font-weight:700;
                    margin:5px 0;
                ">{name}</div>
                <div style="color:#64756A;font-size:12px;">
                    {description}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# DATASET
# =========================================================

section_title("Jeu de données agricole")

st.markdown(
    """
    Le projet exploite un dataset agricole contenant des observations
    relatives aux cultures, aux années, aux régions, aux surfaces,
    à la production, aux précipitations, aux engrais, aux pesticides
    et aux rendements.
    """
)

data_col1, data_col2, data_col3, data_col4 = st.columns(4)

with data_col1:
    st.metric("Observations", f"{EXPECTED_OBSERVATIONS:,}".replace(",", " "))

with data_col2:
    st.metric("Cultures", "55")

with data_col3:
    st.metric("États", "30")

with data_col4:
    st.metric("Période", "1997–2020")

st.caption(
    "Source analytique : dataset agricole utilisé dans le projet. "
    "Les régions présentées dans les analyses sont des regroupements "
    "analytiques définis pour ce projet."
)


# =========================================================
# ENTREPOT HDFS
# =========================================================

section_title("Entrepôt de données")

st.markdown("**Table Hive :** `agriculture_dw.crop_yield_clean`")

st.markdown("**Emplacement HDFS :**")

st.code(HDFS_PATH, language="text")

st.markdown(
    """
    La table est stockée au format ORC et organisée selon les
    partitions analytiques Région et Saison.

    Les données sont exploitées par Spark pour les analyses et
    les traitements prédictifs.
    """
)


# =========================================================
# RESULTATS MACHINE LEARNING
# =========================================================

section_title("Résultats du Machine Learning")

st.markdown(
    """
    Deux modèles de régression ont été comparés avec le même découpage
    des données d'entraînement et de test.
    """
)

ml_col1, ml_col2 = st.columns(2)

with ml_col1:
    st.markdown("**Régression linéaire**")
    st.metric("RMSE", "447.2159")
    st.metric("MAE", "66.5980")
    st.metric("R²", "0.7365")

with ml_col2:
    st.markdown("**Random Forest**")
    st.metric("RMSE", "294.6672")
    st.metric("MAE", "22.8170")
    st.metric("R²", "0.8856")

st.success(
    "Le modèle Random Forest obtient les meilleurs résultats "
    "sur le jeu de test de la comparaison."
)

st.markdown(
    """
    Le pipeline Random Forest sauvegardé comprend les étapes de
    préparation des variables catégorielles et numériques, leur
    assemblage et le modèle de régression.

    La variable Production est exclue des prédicteurs afin d'éviter
    une fuite d'information vers la variable cible Yield.
    """
)


# =========================================================
# LIMITES ET PERSPECTIVES
# =========================================================

section_title("Limites et perspectives")

with st.expander("Limites du dataset et du modèle", expanded=True):
    st.markdown(
        """
        - Le dataset contient les précipitations annuelles, mais ne
          fournit pas de variables de température ou d'humidité.
        - Les résultats dépendent de la représentativité des données
          utilisées pour l'entraînement.
        - Les rendements de cultures différentes peuvent présenter
          des échelles très différentes.
        - Une prédiction constitue une estimation statistique et non
          une garantie de rendement réel.
        """
    )

with st.expander("Perspectives d'amélioration"):
    st.markdown(
        """
        - Intégrer des données météorologiques complémentaires.
        - Ajouter des données agricoles plus récentes.
        - Étudier des modèles spécialisés par culture ou par région.
        - Mettre en place un suivi périodique des performances.
        - Enrichir les visualisations et les outils d'aide à la décision.
        """
    )


# =========================================================
# INFORMATIONS DU PROJET
# =========================================================

section_title("Informations du projet")

info_col1, info_col2 = st.columns(2)

with info_col1:
    st.markdown(
        f"""
        **Application :** {APP_NAME}

        **Sous-titre :** {APP_SUBTITLE}

        **Réalisé par :** JEMALI Mouad
        """
    )

with info_col2:
    st.markdown(
        """
        **Formation :** Master DevOps et Cloud Computing

        **Établissement :** UAE – Faculté Polydisciplinaire de Larache

        **Projet :** Projet 16 — Prévision du rendement agricole
        """
    )

st.divider()

st.markdown(
    """
    <div style="text-align:center;padding:15px;color:#64756A;">
        <div style="font-size:20px;font-weight:800;color:#286544;">
            🌱 AgriTech Dashboard
        </div>
        <div style="font-size:11px;letter-spacing:1px;margin-top:6px;">
            AGRICULTURAL YIELD PREDICTION & ANALYTICS
        </div>
        <div style="font-size:11px;margin-top:10px;">
            BY JEMALI MOUAD
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
