from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator

HDFS_PATH = (
    "hdfs://localhost:9000/agritech/agronomie/warehouse/"
    "agriculture_dw.db/crop_yield_clean"
)

spark = (
    SparkSession.builder
    .appName("Projet16-Agriculture-MLlib")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.sql.adaptive.enabled", "false")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    print("\n========== 1. CHARGEMENT DES DONNEES ==========")

    df = (
        spark.read
        .option("basePath", HDFS_PATH)
        .format("orc")
        .load(HDFS_PATH)
    )

    df = df.filter(df["yield"].isNotNull())

    print(f"Observations disponibles : {df.count()}")

    print("\n========== 2. PREPARATION DES VARIABLES ==========")

    categorical_cols = ["crop", "state", "season", "region"]

    numeric_cols = [
        "crop_year",
        "area",
        "annual_rainfall",
        "fertilizer",
        "pesticide"
    ]

    indexers = [
        StringIndexer(
            inputCol=col,
            outputCol=col + "_index",
            handleInvalid="keep"
        )
        for col in categorical_cols
    ]

    encoders = [
        OneHotEncoder(
            inputCol=col + "_index",
            outputCol=col + "_encoded",
            dropLast=True
        )
        for col in categorical_cols
    ]

    numeric_assembler = VectorAssembler(
        inputCols=numeric_cols,
        outputCol="numeric_raw"
    )

    scaler = StandardScaler(
        inputCol="numeric_raw",
        outputCol="numeric_scaled",
        withMean=True,
        withStd=True
    )

    feature_cols = (
        [col + "_encoded" for col in categorical_cols]
        + ["numeric_scaled"]
    )

    assembler = VectorAssembler(
        inputCols=feature_cols,
        outputCol="features"
    )

    print("Variables catégorielles :", categorical_cols)
    print("Variables numériques :", numeric_cols)

    print("\n========== 3. SEPARATION TRAIN / TEST ==========")

    train, test = df.randomSplit([0.8, 0.2], seed=42)

    print(f"Données d'entrainement : {train.count()}")
    print(f"Données de test        : {test.count()}")

    print("\n========== 4. CONSTRUCTION DU MODELE ==========")

    regression = LinearRegression(
        featuresCol="features",
        labelCol="yield",
        predictionCol="prediction",
        maxIter=30,
        regParam=0.1,
        elasticNetParam=0.0
    )

    pipeline = Pipeline(
        stages=indexers
        + encoders
        + [
            numeric_assembler,
            scaler,
            assembler,
            regression
        ]
    )

    print("\n========== 5. ENTRAINEMENT ==========")

    model = pipeline.fit(train)

    print("Entrainement terminé avec succès.")

    print("\n========== SAUVEGARDE DU MODELE ==========")

    MODEL_DIR = Path(__file__).resolve().parent.parent / "models" / "linear_regression"
    MODEL_PATH = MODEL_DIR.as_uri()

    model.write().overwrite().save(MODEL_PATH)

    print(f"Chemin local : {MODEL_DIR}")
    print(f"Dossier créé : {MODEL_DIR.is_dir()}")

    print("\n========== 6. PREDICTIONS ==========")

    predictions = model.transform(test)

    predictions.select(
        "crop",
        "state",
        "yield",
        "prediction"
    ).show(10, truncate=False)

    print("\n========== 7. EVALUATION ==========")

    for metric in ["rmse", "mae", "r2"]:
        evaluator = RegressionEvaluator(
            labelCol="yield",
            predictionCol="prediction",
            metricName=metric
        )

        score = evaluator.evaluate(predictions)
        print(f"{metric.upper()} : {score:.4f}")

    print("\n========== RESULTAT FINAL ==========")
    print("Pipeline Spark MLlib exécuté avec succès.")
    print("Modèle : Régression linéaire")
    print("Cible : yield")
    print("Production exclue des variables explicatives.")

finally:
    spark.stop()
