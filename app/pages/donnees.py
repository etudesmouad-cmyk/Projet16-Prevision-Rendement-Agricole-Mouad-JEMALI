import streamlit as st
from pyspark.sql import functions as F

from app.utils.data import get_agriculture_df
from app.utils.styles import page_header, section_title


# =========================================================
# OPTIONS ET STATISTIQUES DE FILTRAGE
# =========================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_explorer_options():
    df = get_agriculture_df()

    def distinct_values(column):
        return [
            row[column]
            for row in (
                df.select(column)
                .where(F.col(column).isNotNull())
                .distinct()
                .orderBy(column)
                .collect()
            )
        ]

    years = df.agg(
        F.min("crop_year").alias("minimum"),
        F.max("crop_year").alias("maximum"),
    ).first()

    return {
        "regions": distinct_values("region"),
        "crops": distinct_values("crop"),
        "states": distinct_values("state"),
        "seasons": distinct_values("season"),
        "year_min": int(years["minimum"]),
        "year_max": int(years["maximum"]),
    }


# =========================================================
# EN-TETE DE PAGE
# =========================================================

page_header(
    "DATA MANAGEMENT",
    "Explorateur de données",
    "Explore, filtre et consulte les observations agricoles "
    "stockées dans l'entrepôt ORC sur HDFS.",
)


# =========================================================
# CHARGEMENT DES DONNEES
# =========================================================

try:
    with st.spinner("Connexion à l'entrepôt agricole HDFS..."):
        df = get_agriculture_df()
        options = get_explorer_options()

except Exception as error:
    st.error("Impossible de charger les données agricoles depuis HDFS.")
    st.exception(error)
    st.stop()


# =========================================================
# FILTRES
# =========================================================

section_title("Filtres de recherche")

st.caption(
    "Les filtres sont appliqués directement avec Apache Spark "
    "sur les données de l'entrepôt."
)

filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)

with filter_col1:
    selected_region = st.selectbox(
        "Région",
        ["Toutes"] + options["regions"],
    )

with filter_col2:
    selected_crop = st.selectbox(
        "Culture",
        ["Toutes"] + options["crops"],
    )

with filter_col3:
    selected_state = st.selectbox(
        "État",
        ["Tous"] + options["states"],
    )

with filter_col4:
    selected_season = st.selectbox(
        "Saison",
        ["Toutes"] + options["seasons"],
    )

year_range = st.slider(
    "Période d'observation",
    min_value=options["year_min"],
    max_value=options["year_max"],
    value=(options["year_min"], options["year_max"]),
    step=1,
)

# Application des filtres Spark.
filtered_df = df

if selected_region != "Toutes":
    filtered_df = filtered_df.filter(
        F.col("region") == selected_region
    )

if selected_crop != "Toutes":
    filtered_df = filtered_df.filter(
        F.col("crop") == selected_crop
    )

if selected_state != "Tous":
    filtered_df = filtered_df.filter(
        F.col("state") == selected_state
    )

if selected_season != "Toutes":
    filtered_df = filtered_df.filter(
        F.col("season") == selected_season
    )

filtered_df = filtered_df.filter(
    (F.col("crop_year") >= year_range[0])
    & (F.col("crop_year") <= year_range[1])
)


# =========================================================
# INDICATEURS SUR LA SELECTION
# =========================================================

section_title("Vue d'ensemble des données filtrées")

metrics = filtered_df.agg(
    F.count("*").alias("observations"),
    F.countDistinct("crop").alias("cultures"),
    F.countDistinct("state").alias("etats"),
    F.avg("yield").alias("rendement_moyen"),
    F.sum("production").alias("production_totale"),
    F.avg("annual_rainfall").alias("pluie_moyenne"),
).first()

metric_col1, metric_col2, metric_col3 = st.columns(3)
metric_col4, metric_col5, metric_col6 = st.columns(3)

with metric_col1:
    st.metric(
        "Observations",
        f"{metrics['observations']:,}".replace(",", " "),
    )

with metric_col2:
    st.metric("Cultures", metrics["cultures"])

with metric_col3:
    st.metric("États", metrics["etats"])

with metric_col4:
    value = metrics["rendement_moyen"]
    st.metric(
        "Rendement moyen",
        f"{value:,.3f}" if value is not None else "N/A",
    )

with metric_col5:
    value = metrics["production_totale"]
    st.metric(
        "Production totale",
        f"{value:,.2f}" if value is not None else "N/A",
    )

with metric_col6:
    value = metrics["pluie_moyenne"]
    st.metric(
        "Pluie annuelle moyenne",
        f"{value:,.2f}" if value is not None else "N/A",
    )


# =========================================================
# TABLEAU DES OBSERVATIONS
# =========================================================

st.divider()
section_title("Tableau des observations")

total_rows = int(metrics["observations"])

if total_rows == 0:
    st.warning("Aucune observation ne correspond aux filtres sélectionnés.")

else:
    page_size = st.selectbox(
        "Nombre de lignes par page",
        [25, 50, 100],
        index=0,
    )

    total_pages = max(
        1,
        (total_rows + page_size - 1) // page_size,
    )

    page_col1, page_col2 = st.columns([1, 3])

    with page_col1:
        current_page = st.number_input(
            "Page",
            min_value=1,
            max_value=total_pages,
            value=1,
            step=1,
        )

    offset = (int(current_page) - 1) * page_size

    # Collecte limitée à la page demandée.
    page_rows = (
        filtered_df
        .select(
            "crop",
            "crop_year",
            "season",
            "state",
            "region",
            "area",
            "production",
            "annual_rainfall",
            "fertilizer",
            "pesticide",
            "yield",
        )
        .orderBy(
            F.col("crop_year").desc(),
            F.col("crop"),
            F.col("state"),
        )
        .limit(offset + page_size)
        .toPandas()
        .iloc[offset:offset + page_size]
        .reset_index(drop=True)
    )

    with page_col2:
        st.caption(
            f"Affichage de {offset + 1} à "
            f"{min(offset + len(page_rows), total_rows)} "
            f"sur {total_rows:,} observations."
            .replace(",", " ")
        )

    st.dataframe(
        page_rows,
        hide_index=True,
        use_container_width=True,
        height=480,
        column_config={
            "crop": st.column_config.TextColumn("Culture"),
            "crop_year": st.column_config.NumberColumn("Année"),
            "season": st.column_config.TextColumn("Saison"),
            "state": st.column_config.TextColumn("État"),
            "region": st.column_config.TextColumn("Région"),
            "area": st.column_config.NumberColumn("Surface", format="%.2f"),
            "production": st.column_config.NumberColumn(
                "Production", format="%.2f"
            ),
            "annual_rainfall": st.column_config.NumberColumn(
                "Pluie annuelle", format="%.2f"
            ),
            "fertilizer": st.column_config.NumberColumn(
                "Engrais", format="%.2f"
            ),
            "pesticide": st.column_config.NumberColumn(
                "Pesticides", format="%.2f"
            ),
            "yield": st.column_config.NumberColumn(
                "Rendement", format="%.4f"
            ),
        },
    )

    st.caption(
        "Le tableau présente une page à la fois. "
        "Les filtres et les agrégations sont exécutés avec Spark."
    )


# =========================================================
# EXPORT CSV
# =========================================================

st.divider()
section_title("Export des données")

st.write(
    "Génère un fichier CSV contenant toutes les observations "
    "correspondant aux filtres actuellement sélectionnés."
)

if total_rows > 0:

    if st.button(
        "Générer le fichier CSV",
        type="primary",
        key="generate_agriculture_csv",
    ):
        try:
            with st.spinner("Préparation du fichier CSV..."):
                export_df = (
                    filtered_df
                    .orderBy(
                        F.col("crop_year").desc(),
                        F.col("crop"),
                    )
                    .toPandas()
                )

                csv_content = export_df.to_csv(
                    index=False,
                    encoding="utf-8-sig",
                ).encode("utf-8-sig")

                st.session_state["agriculture_export_csv"] = csv_content
                st.session_state["agriculture_export_name"] = (
                    "agriculture_donnees_filtrees.csv"
                )

            st.success(
                f"Export préparé : {total_rows:,} observations."
                .replace(",", " ")
            )

        except Exception as error:
            st.error("La génération du fichier CSV a échoué.")
            st.exception(error)

    if "agriculture_export_csv" in st.session_state:
        st.download_button(
            label="Télécharger les données CSV",
            data=st.session_state["agriculture_export_csv"],
            file_name=st.session_state.get(
                "agriculture_export_name",
                "agriculture_donnees_filtrees.csv",
            ),
            mime="text/csv",
            key="download_agriculture_csv",
            use_container_width=True,
        )

else:
    st.info("Aucune donnée à exporter avec les filtres actuels.")


# =========================================================
# INFORMATIONS TECHNIQUES
# =========================================================

st.divider()
section_title("Informations sur la source")

info_col1, info_col2 = st.columns(2)

with info_col1:
    st.markdown("**Source de données**")
    st.code(
        "Apache Hadoop HDFS\n"
        "Format : ORC\n"
        "Entrepôt : agriculture_dw\n"
        "Table : crop_yield_clean",
        language="text",
    )

with info_col2:
    st.markdown("**Traitement analytique**")
    st.code(
        "Apache Spark SQL\n"
        "Filtrage distribué\n"
        "Agrégations Spark\n"
        "Export CSV à la demande",
        language="text",
    )

st.caption(
    "AgriTech Dashboard — Data Explorer | "
    "Données agricoles issues du projet Projet 16."
)
