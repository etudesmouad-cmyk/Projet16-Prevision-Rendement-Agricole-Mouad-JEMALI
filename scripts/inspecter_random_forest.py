from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel
import csv

spark = (
    SparkSession.builder
    .appName("Projet16-Feature-Importance")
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

print("\n========== CHARGEMENT DU MODELE ==========")
model = PipelineModel.load(model_path)
rf = model.stages[-1]

print("Modèle :", rf.__class__.__name__)
print("Nombre d'arbres :", rf.getNumTrees)
print("Profondeur maximale :", rf.getMaxDepth())
print("Nombre de variables :", rf.numFeatures)

print("\n========== RECUPERATION DES NOMS ==========")
df = spark.read.format("orc").load(data_path)
transformed = model.transform(df.limit(1))

metadata = transformed.schema["features"].metadata["ml_attr"]["attrs"]
attributes = {}
for group in metadata.values():
    for attr in group:
        attributes[attr["idx"]] = attr["name"]

print("\n========== IMPORTANCE DES VARIABLES ==========")
importances = rf.featureImportances.toArray()

ranked = sorted(
    enumerate(importances),
    key=lambda x: x[1],
    reverse=True
)

numeric_names = {
    0: "crop_year",
    1: "area",
    2: "annual_rainfall",
    3: "fertilizer",
    4: "pesticide",
}

def variable_name(idx):
    name = attributes.get(idx, f"variable_{idx}")
    for i, original in numeric_names.items():
        if name == f"numeric_scaled_{i}":
            return original
    return name

output = Path(__file__).resolve().parent.parent / "reports"
output.mkdir(exist_ok=True)

csv_path = output / "random_forest_feature_importance.csv"

with csv_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["rang", "variable", "importance"])
    for rank, (idx, importance) in enumerate(ranked, 1):
        writer.writerow([rank, variable_name(idx), float(importance)])

for rank, (idx, importance) in enumerate(ranked[:15], 1):
    print(f"{rank:02d}. {variable_name(idx):<35} {importance:.6f}")

print("\\nCSV enregistré :", csv_path)

print("\n========== TOP 10 ==========")
for idx, importance in ranked[:10]:
    print(f"{attributes.get(idx, f'variable_{idx}')}: {importance:.6f}")

print("\n========== ANALYSE TERMINEE ==========")
spark.stop()
