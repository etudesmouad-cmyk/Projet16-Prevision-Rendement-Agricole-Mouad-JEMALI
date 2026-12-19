import os
import streamlit as st

from app.config import HDFS_PATH


@st.cache_resource(show_spinner="Initialisation de Spark...")
def get_spark():
    """Initialise une session Spark locale réutilisable."""

    os.environ["JAVA_HOME"] = "/usr/lib/jvm/java-17-openjdk-amd64"
    os.environ["HADOOP_CONF_DIR"] = "/usr/local/hadoop/etc/hadoop"
    os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"

    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder
        .appName("AgriTech-Dashboard")
        .master("local[1]")
        .config("spark.driver.memory", "512m")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.sql.adaptive.enabled", "false")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("ERROR")
    return spark


@st.cache_resource(show_spinner="Lecture de l'entrepôt agricole HDFS...")
def get_agriculture_df():
    """Charge une seule fois la table ORC partitionnée depuis HDFS."""

    spark = get_spark()

    df = (
        spark.read
        .option("basePath", HDFS_PATH)
        .format("orc")
        .load(HDFS_PATH)
    )

    df.cache()
    df.count()  # Matérialisation du cache
    return df


@st.cache_data(ttl=300, show_spinner=False)
def get_dashboard_data():
    """Calcule les indicateurs et agrégations du tableau de bord."""

    from pyspark.sql import functions as F

    df = get_agriculture_df()

    metrics = df.agg(
        F.count("*").alias("observations"),
        F.countDistinct("region").alias("regions"),
        F.countDistinct("crop").alias("cultures"),
        F.countDistinct("season").alias("saisons"),
        F.avg("yield").alias("rendement_moyen"),
        F.min("crop_year").alias("annee_debut"),
        F.max("crop_year").alias("annee_fin"),
    ).first().asDict()

    regions = (
        df.groupBy("region")
        .agg(
            F.count("*").alias("observations"),
            F.round(F.avg("yield"), 3).alias("rendement_moyen"),
        )
        .orderBy(F.desc("rendement_moyen"))
        .toPandas()
    )

    crops = (
        df.groupBy("crop")
        .agg(
            F.count("*").alias("observations"),
            F.round(F.avg("yield"), 3).alias("rendement_moyen"),
        )
        .orderBy(F.desc("rendement_moyen"))
        .limit(10)
        .toPandas()
    )

    seasons = (
        df.groupBy("season")
        .agg(F.count("*").alias("observations"))
        .orderBy(F.desc("observations"))
        .toPandas()
    )

    return {
        "metrics": metrics,
        "regions": regions,
        "crops": crops,
        "seasons": seasons,
    }
