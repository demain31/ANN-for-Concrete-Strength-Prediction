"""Paths, column names, verdict thresholds and training domain."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ROOT_output = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "model"
SCALER_DIR = ROOT / "scaler"
RESULTS_DIR = ROOT_output / "output"

N_FOLDS = 10
FEATURES = ["cement", "slag", "flyash", "water", "superplasticizer",
            "coarseaggregate", "fineaggregate", "age"]
DOSAGES = FEATURES[:-1]  # kg/m3; age is in days
TARGET = "csMPa"
PREDICTION = "prediction_MPa"

# Practical choices, not a standard
TOLERANCE_MPA = 5.0
MIN_SHARE = 0.90
MIN_SAMPLES = 30

# (min, max) of data/test_dataset/train.csv
TRAINING_RANGES = {
    "cement": (102.0, 540.0),
    "slag": (0.0, 359.4),
    "flyash": (0.0, 200.0),
    "water": (121.8, 247.0),
    "superplasticizer": (0.0, 32.2),
    "coarseaggregate": (801.0, 1134.3),
    "fineaggregate": (594.0, 992.6),
    "age": (1.0, 365.0),
}
