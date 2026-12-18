from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel

spark = (
    SparkSession.builder
    .appName("Projet16-Test-Chargement-Modele")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

model_path = (
    Path(__file__).resolve().parent.parent
    / "models" / "linear_regression"
).as_uri()

data_path = (
    "hdfs://localhost:9000/agritech/agronomie/"
    "warehouse/agriculture_dw.db/crop_yield_clean"
)

print("\n========== 1. CHARGEMENT DU MODELE ==========")
model = PipelineModel.load(model_path)
print("Modèle rechargé avec succès.")
print("Nombre d'étapes du Pipeline :", len(model.stages))

print("\n========== 2. TEST DE PREDICTION ==========")
df = spark.read.format("orc").load(data_path)
sample = df.limit(5)

predictions = model.transform(sample)

predictions.select(
    "crop", "state", "yield", "prediction"
).show(truncate=False)

print("\n========== TEST TERMINE ==========")

spark.stop()
