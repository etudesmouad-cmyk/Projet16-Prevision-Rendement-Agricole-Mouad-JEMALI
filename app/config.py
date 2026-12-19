from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

APP_NAME = "AgriTech Dashboard"
APP_SUBTITLE = "Agricultural Yield Prediction & Analytics"
APP_AUTHOR = "By JEMALI Mouad"

HDFS_PATH = (
    "hdfs://localhost:9000/agritech/agronomie/warehouse/"
    "agriculture_dw.db/crop_yield_clean"
)

RANDOM_FOREST_PATH = PROJECT_ROOT / "models" / "random_forest"
LINEAR_REGRESSION_PATH = PROJECT_ROOT / "models" / "linear_regression"

FEATURES_CATEGORICAL = ["crop", "state", "season", "region"]
FEATURES_NUMERIC = [
    "crop_year",
    "area",
    "annual_rainfall",
    "fertilizer",
    "pesticide",
]

EXPECTED_OBSERVATIONS = 19689
