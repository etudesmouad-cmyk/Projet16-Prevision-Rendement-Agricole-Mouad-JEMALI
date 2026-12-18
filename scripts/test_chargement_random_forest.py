from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.ml import PipelineModel

spark = (
    SparkSession.builder
    .appName("Projet16-Test-Random-Forest")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

model_path = (
    Path(__file__).resolve().parent.parent
    / "models" / "random_forest"
).as_uri()

data_path = (
    "hdfs://localhost:9000/agritech/agronomie/"
    "warehouse/agriculture_dw.db/crop_yield_clean"
)

print("\n========== 1. CHARGEMENT RANDOM FOREST ==========")

model = PipelineModel.load(model_path)

print("Modèle chargé avec succès.")
print("Nombre d'étapes :", len(model.stages))

print("\n========== 2. CHARGEMENT DES DONNEES ==========")

df = spark.read.format("orc").load(data_path)

print("Observations :", df.count())

print("\n========== 3. PREDICTIONS ==========")

predictions = model.transform(df)

predictions.select(
    "crop",
    "state",
    F.col("yield").alias("rendement_reel"),
    F.col("prediction").alias("rendement_predit")
).show(10, truncate=False)

print("\n========== 4. CONTROLE DES PREDICTIONS ==========")

negative = predictions.filter(
    F.col("prediction") < 0
).count()

print("Prédictions négatives :", negative)

print("\n========== TEST TERMINE ==========")

spark.stop()
