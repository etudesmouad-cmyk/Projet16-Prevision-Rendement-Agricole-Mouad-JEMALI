from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("Projet16-Agriculture-Test")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

data = [
    ("Blé", "North", 450.5),
    ("Riz", "South", 1200.0),
    ("Maïs", "East", 780.2),
    ("Blé", "North", 520.0),
]

df = spark.createDataFrame(
    data,
    ["culture", "region", "rendement"]
)

print("\n===== TEST PYSPARK : DONNEES AGRICOLES =====")
df.show()

print("===== RENDEMENT MOYEN PAR REGION =====")
df.groupBy("region").avg("rendement").show()

print("===== VERSION SPARK =====")
print(spark.version)

spark.stop()
