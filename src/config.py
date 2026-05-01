from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_INTERIM = PROJECT_ROOT / "data" / "interim"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"

OUT_FIGURES = PROJECT_ROOT / "outputs" / "figures"
OUT_TABLES = PROJECT_ROOT / "outputs" / "tables"
OUT_MODELS = PROJECT_ROOT / "outputs" / "models"

RAW_XLSX = DATA_RAW / "online_retail_II.xlsx"
CLEAN_TRANSACTIONS = DATA_INTERIM / "transactions_clean.parquet"

FEATURES_A = DATA_PROCESSED / "features_set_A_rfm.csv"
FEATURES_B = DATA_PROCESSED / "features_set_B_behavioral.csv"
FEATURES_C = DATA_PROCESSED / "features_set_C_full.csv"

RANDOM_SEED = 42
K_RANGE = range(2, 11)
