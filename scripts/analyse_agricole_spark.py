from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, count, round, desc

HDFS_PATH = (
    "hdfs://localhost:9000/agritech/agronomie/warehouse/"
    "agriculture_dw.db/crop_yield_clean"
)

spark = (
    SparkSession.builder
    .appName("Projet16-Agriculture-SparkSQL")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.sql.adaptive.enabled", "false")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    print("\n========== 1. LECTURE DES DONNEES ORC ==========")

    df = (
        spark.read
        .option("basePath", HDFS_PATH)
        .format("orc")
        .load(HDFS_PATH)
    )

    df.createOrReplaceTempView("agriculture")

    print("Schema des donnees :")
    df.printSchema()

    print("\n========== 2. NOMBRE D'OBSERVATIONS ==========")
    total = df.count()
    print(f"Total observations : {total}")

    print("\n========== 3. REPARTITION PAR REGION ==========")
    spark.sql("""
        SELECT region, COUNT(*) AS observations
        FROM agriculture
        GROUP BY region
        ORDER BY region
    """).show(truncate=False)

    print("\n========== 4. RENDEMENT MOYEN PAR REGION ==========")
    spark.sql("""
        SELECT
            region,
            COUNT(*) AS observations,
            ROUND(AVG(`yield`), 3) AS rendement_moyen
        FROM agriculture
        GROUP BY region
        ORDER BY rendement_moyen DESC
    """).show(truncate=False)

    print("\n========== 5. RENDEMENT PAR CULTURE ==========")
    spark.sql("""
        SELECT
            crop,
            COUNT(*) AS observations,
            ROUND(AVG(`yield`), 3) AS rendement_moyen
        FROM agriculture
        GROUP BY crop
        ORDER BY rendement_moyen DESC
        LIMIT 10
    """).show(truncate=False)

    print("\n========== 6. ANALYSE DES PRECIPITATIONS ==========")
    spark.sql("""
        SELECT
            region,
            ROUND(AVG(annual_rainfall), 2) AS pluie_moyenne,
            ROUND(AVG(`yield`), 3) AS rendement_moyen
        FROM agriculture
        GROUP BY region
        ORDER BY region
    """).show(truncate=False)

    correlation = df.stat.corr("annual_rainfall", "yield")
    print(f"Correlation pluie / rendement : {correlation:.4f}")

    print("\n========== RESULTAT FINAL ==========")
    print("Nombre d'observations attendu : 19689")
    print(f"Nombre d'observations lu      : {total}")
    print("Traitement Spark SQL termine.")

finally:
    spark.stop()
