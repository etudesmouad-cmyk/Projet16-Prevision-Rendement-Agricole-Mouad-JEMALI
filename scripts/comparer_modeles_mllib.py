from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import (
    StringIndexer,
    OneHotEncoder,
    VectorAssembler,
    StandardScaler
)
from pyspark.ml.regression import LinearRegression, RandomForestRegressor
from pyspark.ml.evaluation import RegressionEvaluator

spark = (
    SparkSession.builder
    .appName("Projet16-Comparaison-MLlib")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")

DATA_PATH = (
    "hdfs://localhost:9000/agritech/agronomie/"
    "warehouse/agriculture_dw.db/crop_yield_clean"
)

print("\n========== 1. CHARGEMENT DES DONNEES ==========")

df = spark.read.format("orc").load(DATA_PATH)

categorical = ["crop", "state", "season", "region"]
numeric = [
    "crop_year", "area", "annual_rainfall",
    "fertilizer", "pesticide"
]

selected = categorical + numeric + ["yield"]

df = df.select(
    *[F.col(c) for c in categorical + numeric],
    F.col("yield").cast("double").alias("label")
).dropna()

print("Observations :", df.count())

train, test = df.randomSplit([0.8, 0.2], seed=42)

print("Train :", train.count())
print("Test  :", test.count())

print("\n========== 2. PREPARATION COMMUNE ==========")

indexers = [
    StringIndexer(
        inputCol=c,
        outputCol=c + "_idx",
        handleInvalid="keep"
    )
    for c in categorical
]

encoder = OneHotEncoder(
    inputCols=[c + "_idx" for c in categorical],
    outputCols=[c + "_vec" for c in categorical],
    handleInvalid="keep"
)

numeric_assembler = VectorAssembler(
    inputCols=numeric,
    outputCol="numeric_raw",
    handleInvalid="keep"
)

scaler = StandardScaler(
    inputCol="numeric_raw",
    outputCol="numeric_scaled",
    withMean=False,
    withStd=True
)

assembler = VectorAssembler(
    inputCols=[c + "_vec" for c in categorical] + ["numeric_scaled"],
    outputCol="features",
    handleInvalid="keep"
)

preprocessing = indexers + [
    encoder,
    numeric_assembler,
    scaler,
    assembler
]

evaluator_results = {}

def evaluate_model(name, estimator):
    print(f"\n========== MODELE : {name} ==========")

    pipeline = Pipeline(stages=preprocessing + [estimator])
    fitted = pipeline.fit(train)

    predictions = fitted.transform(test)

    metrics = {}
    for metric in ["rmse", "mae", "r2"]:
        evaluator = RegressionEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName=metric
        )
        metrics[metric] = evaluator.evaluate(predictions)

    evaluator_results[name] = metrics

    print(f"RMSE : {metrics['rmse']:.4f}")
    print(f"MAE  : {metrics['mae']:.4f}")
    print(f"R2   : {metrics['r2']:.4f}")

    predictions.select(
        "label", "prediction"
    ).show(5, truncate=False)

    if name == "Random Forest":
        model_path = (
            Path(__file__).resolve().parent.parent
            / "models" / "random_forest"
        )
        fitted.write().overwrite().save(model_path.as_uri())
        print("Modèle Random Forest sauvegardé :", model_path)
        print("Sauvegarde vérifiée :", model_path.is_dir())

    return predictions


print("\n========== 3. REGRESSION LINEAIRE ==========")

evaluate_model(
    "Régression linéaire",
    LinearRegression(
        featuresCol="features",
        labelCol="label",
        maxIter=30,
        regParam=0.1,
        elasticNetParam=0.0
    )
)

print("\n========== 4. RANDOM FOREST ==========")

rf_predictions = evaluate_model(
    "Random Forest",
    RandomForestRegressor(
        featuresCol="features",
        labelCol="label",
        numTrees=30,
        maxDepth=8,
        minInstancesPerNode=5,
        seed=42
    )
)

print("\n========== 5. COMPARAISON FINALE ==========")

print(f"{'MODELE':<25} {'RMSE':>12} {'MAE':>12} {'R2':>12}")

for name, m in evaluator_results.items():
    print(
        f"{name:<25} "
        f"{m['rmse']:>12.4f} "
        f"{m['mae']:>12.4f} "
        f"{m['r2']:>12.4f}"
    )

negative_count = rf_predictions.filter(
    F.col("prediction") < 0
).count()

print("\nPrédictions négatives Random Forest :", negative_count)
print("\n========== COMPARAISON TERMINEE ==========")

spark.stop()
