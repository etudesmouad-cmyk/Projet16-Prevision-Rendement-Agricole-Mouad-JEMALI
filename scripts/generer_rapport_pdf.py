from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image,
    Table, TableStyle, KeepTogether, HRFlowable
)
from reportlab import Version

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "Rapport_Projet16_Previsions_Rendement_Agricole.pdf"
SCREENSHOTS = ROOT / "docs" / "screenshots" / "phase01"

# Polices Unicode fournies avec ReportLab
import reportlab
FONT_DIR = Path(reportlab.__file__).parent / "fonts"
pdfmetrics.registerFont(TTFont("Vera", str(FONT_DIR / "Vera.ttf")))
pdfmetrics.registerFont(TTFont("Vera-Bold", str(FONT_DIR / "VeraBd.ttf")))
pdfmetrics.registerFont(TTFont("Vera-Italic", str(FONT_DIR / "VeraIt.ttf")))
pdfmetrics.registerFontFamily(
    "Vera", normal="Vera", bold="Vera-Bold",
    italic="Vera-Italic", boldItalic="Vera-Bold"
)

GREEN = colors.HexColor("#205B3B")
DARK = colors.HexColor("#173D2B")
LIGHT = colors.HexColor("#EAF2EC")
GREY = colors.HexColor("#59665E")
PALE = colors.HexColor("#F4F7F4")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle", fontName="Vera-Bold", fontSize=25,
    leading=33, alignment=TA_CENTER, textColor=DARK, spaceAfter=18
))
styles.add(ParagraphStyle(
    name="CoverSub", fontName="Vera", fontSize=13,
    leading=20, alignment=TA_CENTER, textColor=GREY
))
styles.add(ParagraphStyle(
    name="Chapter", fontName="Vera-Bold", fontSize=17,
    leading=23, textColor=DARK, spaceBefore=12, spaceAfter=12,
    keepWithNext=True
))
styles.add(ParagraphStyle(
    name="Section", fontName="Vera-Bold", fontSize=12,
    leading=17, textColor=GREEN, spaceBefore=10, spaceAfter=6,
    keepWithNext=True
))
styles.add(ParagraphStyle(
    name="BodyFR", fontName="Vera", fontSize=9,
    leading=14, alignment=TA_JUSTIFY, spaceAfter=7
))
styles.add(ParagraphStyle(
    name="SmallFR", fontName="Vera", fontSize=8,
    leading=11, textColor=GREY, spaceAfter=4
))
styles.add(ParagraphStyle(
    name="CaptionFR", fontName="Vera-Italic", fontSize=8,
    leading=11, alignment=TA_CENTER, textColor=GREY, spaceAfter=9
))
styles.add(ParagraphStyle(
    name="TableHeadFR", fontName="Vera-Bold", fontSize=8,
    leading=10, textColor=colors.white
))
styles.add(ParagraphStyle(
    name="TableCellFR", fontName="Vera", fontSize=8,
    leading=11
))
styles.add(ParagraphStyle(
    name="TableCellBoldFR", fontName="Vera-Bold", fontSize=8,
    leading=11
))

def P(text, style="BodyFR"):
    return Paragraph(text, styles[style])

def chapter(title):
    return P(escape(title), "Chapter")

def section(title):
    return P(escape(title), "Section")

def bullet(text):
    return P("• " + text, "BodyFR")

def make_table(rows, widths, header=True):
    converted = []
    for i, row in enumerate(rows):
        converted.append([
            Paragraph(str(cell), styles[
                "TableHeadFR" if header and i == 0 else "TableCellFR"
            ])
            for cell in row
        ])
    table = Table(converted, colWidths=widths, repeatRows=1 if header else 0)
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D5DED7")),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), GREEN))
        if len(rows) > 1:
            commands.append(("ROWBACKGROUNDS", (0, 1), (-1, -1),
                             [colors.white, PALE]))
    table.setStyle(TableStyle(commands))
    return table

def footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(colors.HexColor("#D5DED7"))
    canvas.setLineWidth(0.5)
    canvas.line(1.8 * cm, 1.35 * cm, width - 1.8 * cm, 1.35 * cm)
    canvas.setFont("Vera", 7)
    canvas.setFillColor(GREY)
    canvas.drawString(1.8 * cm, 0.95 * cm, "Projet 16 — Prévision du rendement agricole")
    canvas.drawRightString(width - 1.8 * cm, 0.95 * cm, f"Page {doc.page}")
    canvas.restoreState()

def image_block(path, index, description):
    # Images proportionnelles, sans déformation
    img = Image(
        str(path),
        width=16.0 * cm,
        height=7.0 * cm,
        kind="bound",
        hAlign="CENTER"
    )
    filename = escape(path.name)
    caption = P(
        f"Figure {index} — {escape(description)}"
        f"<br/><font size='7'>{filename}</font>",
        "CaptionFR"
    )
    return KeepTogether([img, Spacer(1, 3), caption])

# Descriptions des preuves visuelles
DESCRIPTIONS = {
    "01": "Informations système et environnement Ubuntu sous WSL2",
    "02": "Environnement et technologies de la pile Big Data",
    "03": "Contrôle de l'espace de stockage disponible",
    "04": "Diagnostic de l'installation Hadoop et Hive",
    "05": "Diagnostic complémentaire de l'environnement de stockage",
    "06": "Inventaire des données agricoles locales",
    "07": "Première vérification de la configuration HDFS et Hive",
    "11": "Entrepôt de données et environnement Hive",
    "12": "Organisation des répertoires du projet dans HDFS",
    "14": "Contrôle de qualité et exploration du dataset Kaggle",
    "15": "Ingestion des données agricoles dans HDFS",
    "16": "Table Hive contenant les données de rendement agricole",
    "17": "Exécution d'une requête de comptage dans Hive",
    "18": "Validation de la table nettoyée et de son partitionnement",
    "20": "Lecture et analyse des données ORC avec Apache Spark",
    "22": "Chargement et utilisation d'un modèle Spark MLlib",
    "23": "Comparaison expérimentale des modèles de régression",
    "24": "Validation du modèle Random Forest sauvegardé",
    "25": "Importance des variables du modèle Random Forest",
    "26": "Interface des analyses agricoles",
    "27": "Interface d'analyse climatique fondée sur les précipitations",
    "28": "Tableau de bord des performances Machine Learning",
    "29": "Formulaire de prédiction du rendement agricole",
    "30": "Explorateur, filtres, tableau et export des observations",
    "31": "Présentation, architecture, technologies et résultats du projet",
}

GROUPS = [
    ("Environnement et préparation", ["01", "02", "03", "04", "05", "06", "07"]),
    ("HDFS et ingestion des données", ["11", "12", "14", "15"]),
    ("Entrepôt Hive et partitionnement", ["16", "17", "18"]),
    ("Traitement et analyse avec Spark", ["20"]),
    ("Machine Learning et validation", ["22", "23", "24", "25"]),
    ("Application AgriTech Dashboard", ["26", "27", "28", "29", "30", "31"]),
]

def describe(path):
    name = path.name

    exact = {
        "26-agricultural-analyses-dashboard.png":
            "Page Analyses agricoles : indicateurs et visualisations",

        "30-data-explorer-dashboard.png":
            "Explorateur de données : vue générale",
        "30-data-explorer-export.png":
            "Explorateur de données : export des observations filtrées",
        "30-data-explorer-filters.png":
            "Explorateur de données : filtres interactifs",
        "30-data-explorer-table.png":
            "Explorateur de données : tableau des observations",

        "31-about-architecture.png":
            "À propos : architecture technique du projet",
        "31-about-project-overview.png":
            "À propos : présentation générale et objectifs",
        "31-about-results.png":
            "À propos : résultats obtenus",
        "31-about-technologies.png":
            "À propos : technologies utilisées",
    }

    if name in exact:
        return exact[name]

    prefix = name[:2]
    base = DESCRIPTIONS.get(prefix, "Preuve technique du projet")

    # Distinguer les captures complémentaires d'une même série.
    if "(2)" in name:
        return base + " — vue complémentaire 2"
    if "(3)" in name:
        return base + " — vue complémentaire 3"
    if "(4)" in name:
        return base + " — vue complémentaire 4"

    return base


def build_story():
    story = []

    # Couverture
    story += [
        Spacer(1, 2.0 * cm),
        P("UNIVERSITÉ ABDELMALEK ESSAÂDI", "CoverSub"),
        Spacer(1, 0.3 * cm),
        P("FACULTÉ POLYDISCIPLINAIRE DE LARACHE", "CoverSub"),
        Spacer(1, 1.5 * cm),
        HRFlowable(width="65%", thickness=2, color=GREEN, hAlign="CENTER"),
        Spacer(1, 1.2 * cm),
        P("PROJET 16", "CoverSub"),
        Spacer(1, 0.5 * cm),
        P("Prévision du rendement agricole", "CoverTitle"),
        P("Plateforme Big Data de stockage, traitement,<br/>analyse et prédiction des rendements agricoles", "CoverSub"),
        Spacer(1, 1.0 * cm),
        HRFlowable(width="65%", thickness=1, color=GREEN, hAlign="CENTER"),
        Spacer(1, 1.4 * cm),
        P("<b>Rapport technique et académique</b>", "CoverSub"),
        Spacer(1, 0.8 * cm),
        P("Formation : Master DevOps et Cloud Computing", "CoverSub"),
        P("Réalisé par : Mouad JEMALI", "CoverSub"),
        Spacer(1, 1.4 * cm),
        P("UAE — Faculté Polydisciplinaire de Larache", "CoverSub"),
        P("Année universitaire : 2026", "CoverSub"),
        PageBreak(),
    ]

    # Sommaire indicatif
    story += [
        chapter("Sommaire"),
        P("1. Résumé exécutif", "BodyFR"),
        P("2. Contexte, problématique et objectifs", "BodyFR"),
        P("3. Architecture générale et environnement technique", "BodyFR"),
        P("4. Dataset et préparation des données", "BodyFR"),
        P("5. Stockage distribué avec HDFS", "BodyFR"),
        P("6. Entrepôt de données Hive et format ORC", "BodyFR"),
        P("7. Traitement et analyse avec Spark SQL", "BodyFR"),
        P("8. Modélisation prédictive avec Spark MLlib", "BodyFR"),
        P("9. Comparaison et interprétation des modèles", "BodyFR"),
        P("10. Application AgriTech Dashboard", "BodyFR"),
        P("11. Résultats, limites et perspectives", "BodyFR"),
        P("12. Conclusion", "BodyFR"),
        P("Annexe — 45 captures d'écran commentées", "BodyFR"),
        Spacer(1, 10),
        P("Les pages suivantes présentent la démarche technique, les résultats mesurés et les preuves visuelles collectées pendant la réalisation.", "SmallFR"),
        PageBreak(),
    ]

    # 1. Résumé
    story += [
        chapter("1. Résumé exécutif"),
        P(
            "Ce projet consiste à concevoir une chaîne de traitement Big Data "
            "destinée à l'analyse et à la prévision du rendement agricole. "
            "La solution s'appuie sur HDFS pour le stockage distribué, Hive "
            "pour la structuration de l'entrepôt, Apache Spark pour les "
            "traitements analytiques et Spark MLlib pour la modélisation "
            "prédictive. Une application Streamlit, nommée AgriTech Dashboard, "
            "permet de consulter les indicateurs et d'exploiter le modèle."
        ),
        P(
            "L'expérimentation utilise un jeu de données agricole relatif à "
            "l'Inde. Après ingestion et préparation, 19 689 observations sont "
            "conservées dans une table ORC partitionnée. Deux approches de "
            "régression ont été comparées : la régression linéaire et Random "
            "Forest. Sur le jeu de test retenu, Random Forest présente les "
            "meilleures métriques parmi les deux modèles évalués."
        ),
        section("Indicateurs clés du projet"),
        make_table([
            ["Indicateur", "Valeur"],
            ["Observations", "19 689"],
            ["Cultures", "55"],
            ["États / territoires représentés", "30"],
            ["Période", "1997–2020"],
            ["Saisons", "6"],
            ["Partitions Hive", "31"],
            ["Format analytique", "ORC"],
            ["Captures d'écran conservées", "45"],
        ], [8.0 * cm, 7.5 * cm]),
        Spacer(1, 8),
        P(
            "Le système a été développé et testé dans un environnement Ubuntu "
            "24.04 sous WSL2. Il s'agit d'une expérimentation sur une machine "
            "unique et non d'un cluster physique multi-nœuds."
        ),
        PageBreak(),
    ]

    # 2. Contexte et objectifs
    story += [
        chapter("2. Contexte, problématique et objectifs"),
        section("2.1 Contexte"),
        P(
            "L'analyse des rendements agricoles nécessite de manipuler des "
            "données hétérogènes : cultures, années, territoires, surfaces, "
            "production et indicateurs climatiques. Une architecture Big Data "
            "permet d'organiser le stockage, de structurer les données et "
            "d'effectuer des analyses reproductibles."
        ),
        section("2.2 Problématique"),
        P(
            "La problématique consiste à construire un pipeline cohérent "
            "permettant d'ingérer les données agricoles, de les stocker dans "
            "un entrepôt analytique, de calculer des indicateurs et d'entraîner "
            "un modèle capable d'estimer le rendement à partir des variables "
            "disponibles."
        ),
        section("2.3 Objectifs"),
        bullet("Mettre en place un environnement Hadoop et HDFS."),
        bullet("Importer et organiser les données agricoles dans HDFS."),
        bullet("Créer un entrepôt Hive structuré et partitionné."),
        bullet("Effectuer des analyses distribuées avec Spark SQL."),
        bullet("Comparer des modèles de régression avec Spark MLlib."),
        bullet("Sauvegarder et recharger le pipeline de prédiction."),
        bullet("Fournir une interface de consultation et de prédiction."),
        PageBreak(),
    ]

    # 3. Architecture
    story += [
        chapter("3. Architecture générale et environnement technique"),
        P(
            "L'architecture suit une chaîne de traitement en couches. "
            "Les données sources sont d'abord préparées, puis déposées dans "
            "HDFS. Hive fournit la couche d'entrepôt et le format ORC. Spark "
            "lit les données et réalise les agrégations ainsi que les "
            "expérimentations de Machine Learning. Le dashboard Streamlit "
            "consomme les données et les artefacts produits."
        ),
        section("3.1 Flux logique"),
        make_table([
            ["Couche", "Composant", "Rôle"],
            ["Source", "Dataset CSV", "Données agricoles historiques"],
            ["Stockage", "HDFS", "Stockage des fichiers et du warehouse"],
            ["Entrepôt", "Hive / ORC", "Schéma analytique et partitions"],
            ["Calcul", "Spark SQL", "Agrégations et analyses"],
            ["Modélisation", "Spark MLlib", "Entraînement et prédiction"],
            ["Restitution", "Streamlit / Zeppelin", "Exploration et visualisation"],
        ], [3.0 * cm, 4.0 * cm, 8.5 * cm]),
        section("3.2 Environnement"),
        bullet("Ubuntu 24.04.5 LTS sous Windows Subsystem for Linux 2."),
        bullet("Java 17 pour les composants Hadoop, Hive, Spark et Zeppelin."),
        bullet("Hadoop 3.5.0 et Hive 4.1.0."),
        bullet("Apache Spark / PySpark 3.5.7."),
        bullet("Python 3.12 dans un environnement virtuel."),
        bullet("Streamlit pour l'application interactive."),
        P(
            "Les composants ont été exécutés sur une seule machine WSL2. "
            "Cette configuration convient à une démonstration pédagogique, "
            "mais ne représente pas les performances d'un cluster distribué "
            "de production."
        ),
        PageBreak(),
    ]

    # 4. Dataset
    story += [
        chapter("4. Dataset et préparation des données"),
        P(
            "Le jeu de données utilisé est un fichier CSV consacré aux "
            "rendements agricoles en Inde. Il contient des informations "
            "sur les cultures, les années, les saisons, les états, les "
            "surfaces, la production, les précipitations, les engrais, "
            "les pesticides et le rendement."
        ),
        section("4.1 Variables disponibles"),
        make_table([
            ["Variable", "Description"],
            ["Crop", "Culture agricole"],
            ["Crop_Year", "Année de culture"],
            ["Season", "Saison agricole"],
            ["State", "État ou territoire"],
            ["Area", "Surface cultivée"],
            ["Production", "Production totale"],
            ["Annual_Rainfall", "Précipitations annuelles"],
            ["Fertilizer", "Quantité d'engrais"],
            ["Pesticide", "Quantité de pesticides"],
            ["Yield", "Rendement, variable cible"],
        ], [5.0 * cm, 10.5 * cm]),
        section("4.2 Dimensions"),
        P(
            "Le dataset comprend 19 689 observations, 55 cultures, 30 états "
            "et six saisons, sur la période 1997–2020."
        ),
        section("4.3 Prévention de la fuite de cible"),
        P(
            "La variable Production n'est pas utilisée comme prédicteur "
            "dans le pipeline de Machine Learning. Elle est étroitement "
            "liée au rendement et à la surface ; son inclusion risquerait "
            "de provoquer une fuite d'information vers la variable cible."
        ),
        section("4.4 Limites des données climatiques"),
        P(
            "Le dataset ne contient pas de colonne de température ni "
            "d'humidité. L'analyse climatique du projet se limite donc "
            "aux précipitations annuelles. Il ne faut pas interpréter "
            "les résultats comme une analyse météorologique complète."
        ),
        PageBreak(),
    ]

    # 5. HDFS
    story += [
        chapter("5. Stockage distribué avec HDFS"),
        P(
            "HDFS constitue la couche de stockage du pipeline. Le système "
            "de fichiers distribué sépare la gestion des métadonnées, assurée "
            "par le NameNode, et le stockage des blocs, assuré par les "
            "DataNodes."
        ),
        section("5.1 Organisation"),
        P(
            "Les données du projet sont déposées sous l'arborescence "
            "agricole HDFS. Le warehouse Hive est également stocké dans HDFS."
        ),
        section("5.2 Validation"),
        P(
            "Les captures de diagnostic, d'ingestion et de consultation "
            "documentent les étapes de mise en place. Le chemin ORC exploité "
            "par le dashboard est :"
        ),
        P(
            "<font name='Vera-Bold'>hdfs://localhost:9000/agritech/agronomie/"
            "warehouse/agriculture_dw.db/crop_yield_clean</font>",
            "SmallFR"
        ),
        P(
            "Le NameNode et le DataNode ont été démarrés dans l'environnement "
            "local. La configuration présentée reste une configuration "
            "pédagogique mono-machine."
        ),
        PageBreak(),
    ]

    # 6. Hive
    story += [
        chapter("6. Entrepôt de données Hive et format ORC"),
        P(
            "Apache Hive fournit une couche SQL au-dessus des données "
            "stockées dans HDFS. Le projet utilise une table brute et une "
            "table analytique nettoyée."
        ),
        section("6.1 Table analytique"),
        P(
            "La table finale est agriculture_dw.crop_yield_clean. "
            "Elle est enregistrée au format ORC, adapté aux traitements "
            "analytiques en colonnes."
        ),
        section("6.2 Partitionnement"),
        P(
            "La table est partitionnée par région et saison. Le projet "
            "compte 31 partitions. Le regroupement régional est une "
            "convention analytique définie pour les besoins du projet ; "
            "il ne doit pas être présenté comme une classification "
            "administrative officielle."
        ),
        section("6.3 Contrôles"),
        bullet("Vérification du nombre d'observations."),
        bullet("Contrôle du format ORC et de l'emplacement HDFS."),
        bullet("Vérification des partitions par région et saison."),
        bullet("Consultation de la table et exécution de requêtes Hive."),
        PageBreak(),
    ]

    # 7. Spark
    story += [
        chapter("7. Traitement et analyse avec Apache Spark"),
        P(
            "Spark lit la table ORC directement depuis HDFS. Spark SQL "
            "est utilisé pour effectuer les agrégations sur les régions, "
            "les cultures, les saisons et les années."
        ),
        section("7.1 Indicateurs exploratoires"),
        make_table([
            ["Indicateur", "Résultat observé"],
            ["Nombre d'observations", "19 689"],
            ["Rendement moyen global", "79,954"],
            ["Période", "1997–2020"],
            ["Nombre de cultures", "55"],
            ["Nombre de régions analytiques", "6"],
        ], [7.0 * cm, 8.5 * cm]),
        section("7.2 Résultats régionaux"),
        make_table([
            ["Région analytique", "Rendement moyen"],
            ["South", "192,604"],
            ["East", "98,829"],
            ["West", "52,448"],
            ["Northeast", "44,103"],
            ["North", "4,204"],
            ["Central", "2,683"],
        ], [7.0 * cm, 8.5 * cm]),
        P(
            "Les différences régionales doivent être interprétées avec "
            "prudence : la composition des cultures et leurs unités de "
            "rendement peuvent varier fortement."
        ),
        section("7.3 Pluviométrie et rendement"),
        P(
            "La corrélation globale observée entre les précipitations "
            "annuelles et le rendement est d'environ 0,0208. Cette valeur "
            "est très faible dans cette analyse globale. Elle ne démontre "
            "pas une relation linéaire importante entre les deux variables "
            "dans l'ensemble du dataset."
        ),
        PageBreak(),
    ]

    # 8. MLlib
    story += [
        chapter("8. Modélisation prédictive avec Spark MLlib"),
        P(
            "La variable cible est Yield. Les caractéristiques catégorielles "
            "sont la culture, l'état, la saison et la région. Les variables "
            "numériques sont l'année, la surface, les précipitations, "
            "les engrais et les pesticides."
        ),
        section("8.1 Préparation"),
        bullet("StringIndexer pour encoder les variables catégorielles."),
        bullet("OneHotEncoder pour produire des vecteurs catégoriels."),
        bullet("VectorAssembler pour construire les vecteurs de caractéristiques."),
        bullet("StandardScaler pour mettre à l'échelle les caractéristiques numériques."),
        bullet("Production est exclue des prédicteurs pour éviter la fuite de cible."),
        section("8.2 Séparation des données"),
        P(
            "Le comparatif utilise un découpage aléatoire avec une graine "
            "fixée à 42 : 15 806 observations pour l'entraînement et "
            "3 883 pour le test."
        ),
        section("8.3 Modèles évalués"),
        bullet("Régression linéaire : modèle de référence."),
        bullet("Random Forest Regressor : 30 arbres, profondeur maximale 8, "
               "minimum de 5 observations par nœud feuille selon la configuration."),
        section("8.4 Sauvegarde"),
        P(
            "Le PipelineModel Random Forest a été sauvegardé dans "
            "models/random_forest. Le modèle comporte neuf étapes de "
            "pipeline et a été rechargé pour valider sa réutilisation."
        ),
        PageBreak(),
    ]

    # 9. Comparaison
    story += [
        chapter("9. Comparaison et interprétation des modèles"),
        P(
            "Les deux modèles ci-dessous ont été comparés sur le même "
            "découpage entraînement/test. RMSE et MAE sont des mesures "
            "d'erreur, donc une valeur plus faible est préférable. "
            "Pour R², une valeur plus élevée indique une meilleure "
            "capacité explicative sur le jeu de test."
        ),
        make_table([
            ["Modèle", "RMSE", "MAE", "R²"],
            ["Régression linéaire", "447,2159", "66,5980", "0,7365"],
            ["Random Forest", "294,6672", "22,8170", "0,8856"],
        ], [5.0 * cm, 3.5 * cm, 3.5 * cm, 3.5 * cm]),
        section("9.1 Modèle retenu"),
        P(
            "Dans cette expérimentation, Random Forest obtient une RMSE "
            "et une MAE plus faibles, ainsi qu'un R² plus élevé que la "
            "régression linéaire. Il est donc retenu pour la fonctionnalité "
            "de prédiction de l'application."
        ),
        section("9.2 Importance des variables"),
        P(
            "L'importance extraite du modèle est dominée par la variable "
            "catégorielle encodée correspondant à Coconut (environ 0,7995). "
            "Cette concentration souligne l'influence de la composition "
            "du dataset et des échelles de rendement. Les importances "
            "ne prouvent pas une causalité."
        ),
        section("9.3 Précaution"),
        P(
            "Les performances mesurées sont propres au dataset et au "
            "découpage expérimental utilisés. Elles ne garantissent pas "
            "la même précision sur de nouvelles régions, de nouvelles "
            "années ou d'autres sources agricoles."
        ),
        PageBreak(),
    ]

    # 10. Dashboard
    story += [
        chapter("10. Application AgriTech Dashboard"),
        P(
            "L'application Streamlit constitue une interface complémentaire "
            "aux traitements réalisés avec Hive et Spark. Elle est organisée "
            "en sept pages accessibles depuis une navigation latérale."
        ),
        section("10.1 Dashboard principal"),
        P(
            "La page principale présente les indicateurs généraux : nombre "
            "d'observations, régions, cultures, saisons, rendement moyen "
            "et distributions analytiques."
        ),
        section("10.2 Analyses agricoles"),
        P(
            "Cette page permet de filtrer et d'étudier les rendements "
            "par région, culture, période et saison."
        ),
        section("10.3 Analyse climatique"),
        P(
            "Cette page étudie les précipitations annuelles et leur relation "
            "statistique avec le rendement. Elle ne présente pas de mesures "
            "de température ou d'humidité, absentes du dataset."
        ),
        section("10.4 Machine Learning"),
        P(
            "Cette page expose les métriques comparatives de la régression "
            "linéaire et de Random Forest, les paramètres du modèle et "
            "les importances de variables enregistrées dans le rapport CSV."
        ),
        section("10.5 Prédiction du rendement"),
        P(
            "Le formulaire utilise le PipelineModel Random Forest sauvegardé. "
            "Les caractéristiques fournies sont transformées par le pipeline "
            "avant le calcul de la prédiction."
        ),
        section("10.6 Explorateur de données"),
        P(
            "L'explorateur propose des filtres, une vue tabulaire des "
            "observations et une fonction d'export des données filtrées."
        ),
        section("10.7 À propos"),
        P(
            "La page de présentation résume les objectifs, l'architecture, "
            "les technologies, les résultats, les limites et les perspectives."
        ),
        PageBreak(),
    ]

    # 11. Limites et perspectives
    story += [
        chapter("11. Résultats, limites et perspectives"),
        section("11.1 Résultats obtenus"),
        bullet("Ingestion et stockage du dataset dans HDFS."),
        bullet("Entrepôt Hive analytique au format ORC."),
        bullet("Partitionnement par région et saison."),
        bullet("Analyses distribuées avec Spark SQL."),
        bullet("Comparaison de deux modèles de régression MLlib."),
        bullet("Sauvegarde et rechargement du modèle Random Forest."),
        bullet("Application interactive comportant sept pages."),
        section("11.2 Limites"),
        bullet("L'environnement est une installation locale sous WSL2, "
               "pas un cluster de production."),
        bullet("Le dataset ne contient pas la température ni l'humidité."),
        bullet("La corrélation globale pluie/rendement est très faible."),
        bullet("Les rendements des différentes cultures ont des échelles "
               "et distributions très différentes."),
        bullet("Les performances du modèle dépendent du dataset et du "
               "découpage de test retenu."),
        section("11.3 Perspectives"),
        bullet("Enrichir les données avec des sources météorologiques "
               "contenant température et humidité."),
        bullet("Évaluer les modèles par culture et par région."),
        bullet("Mettre en place une validation temporelle et une validation "
               "externe sur des données indépendantes."),
        bullet("Déployer la solution sur un véritable cluster distribué."),
        bullet("Automatiser l'orchestration, le suivi des modèles et "
               "la surveillance de la qualité des données."),
        PageBreak(),
    ]

    # 12. Conclusion
    story += [
        chapter("12. Conclusion"),
        P(
            "Le Projet 16 a permis de construire une chaîne complète "
            "d'exploitation de données agricoles, depuis leur ingestion "
            "dans HDFS jusqu'à leur analyse et leur utilisation dans "
            "une application de prédiction."
        ),
        P(
            "Hive et le format ORC assurent l'organisation de l'entrepôt, "
            "tandis que Spark fournit les traitements analytiques et "
            "l'environnement de Machine Learning. Parmi les modèles "
            "évalués, Random Forest obtient les meilleurs résultats "
            "sur le jeu de test utilisé."
        ),
        P(
            "L'application AgriTech Dashboard facilite la consultation "
            "des résultats et l'utilisation du modèle. Les limites "
            "relatives au dataset, à la généralisation et à l'environnement "
            "mono-machine constituent des axes d'amélioration pour une "
            "future version."
        ),
        P(
            "Les captures d'écran placées en annexe documentent les "
            "principales étapes de réalisation et les interfaces livrées."
        ),
        PageBreak(),
    ]

    # Annexe : toutes les captures
    story.append(chapter("Annexe — Captures d'écran du projet"))
    story.append(P(
        "Cette annexe regroupe les 45 captures conservées dans "
        "docs/screenshots/phase01. Les images sont reproduites sans "
        "modification de leur contenu. Les légendes décrivent leur "
        "rôle dans la réalisation du projet."
    ))
    story.append(Spacer(1, 8))

    files = sorted(SCREENSHOTS.glob("*.png"))
    if len(files) != 45:
        raise RuntimeError(
            f"45 captures attendues, {len(files)} trouvées dans {SCREENSHOTS}"
        )

    figure_number = 1
    for group_title, prefixes in GROUPS:
        group_files = [
            p for p in files if p.name[:2] in prefixes
        ]
        story.append(section(group_title))
        for path in group_files:
            story.append(image_block(path, figure_number, describe(path)))
            story.append(Spacer(1, 6))
            figure_number += 1
        story.append(Spacer(1, 8))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1, color=GREEN))
    story.append(P(
        "Fin du rapport — Projet 16 : Prévision du rendement agricole.",
        "CaptionFR"
    ))
    return story

def main():
    if not SCREENSHOTS.is_dir():
        raise FileNotFoundError(f"Dossier de captures introuvable : {SCREENSHOTS}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="Projet 16 — Prévision du rendement agricole",
        author="Mouad JEMALI",
        subject="Rapport académique Big Data, Hive, Spark et MLlib",
    )

    doc.build(
        build_story(),
        onFirstPage=footer,
        onLaterPages=footer,
    )

    print("Rapport PDF généré avec succès.")
    print(f"Fichier : {OUTPUT}")
    print(f"Version ReportLab : {Version}")
    print(f"Captures intégrées : {len(list(SCREENSHOTS.glob('*.png')))}")
    print(f"Taille : {OUTPUT.stat().st_size / (1024 * 1024):.2f} Mo")

if __name__ == "__main__":
    main()
