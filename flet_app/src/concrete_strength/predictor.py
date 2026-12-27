"""Forward pass and average of the 10 models."""
import warnings

import numpy as np
import pandas as pd

from . import config
from .activations import ACTIVATIONS
from .data_io import validate
from .features import add_features
from .model_loader import load_models


def forward(a, layers):
    for weights, bias, codes in layers:
        z = a @ weights + bias
        a = np.empty_like(z)
        for code in np.unique(codes):
            a[:, codes == code] = ACTIVATIONS[code](z[:, codes == code])
    return a


def predict(df):
    """Return the compressive strength (MPa) of each row."""
    X = add_features(df)
    models = load_models()
    total = np.zeros(len(X))
    with warnings.catch_warnings():
        # Feature-name warning raised inside scikit-learn; values are not affected.
        warnings.filterwarnings("ignore", message="X does not have valid feature names")
        for m in models:
            x = m["x_scaler"].transform(X[list(m["x_scaler"].feature_names_in_)])
            total += m["y_scaler"].inverse_transform(forward(x, m["layers"])).ravel()
    return total / len(models)


def out_of_range(df):
    flag = np.zeros(len(df), dtype=bool)
    for column, (low, high) in config.TRAINING_RANGES.items():
        flag |= ((df[column] < low) | (df[column] > high)).to_numpy()
    return flag


def predict_table(df):
    """Validate a table and append the predictions and the domain flag."""
    result = validate(df)
    result[config.PREDICTION] = predict(result)
    result["out_of_range"] = out_of_range(result)
    return result


def predict_one(values):
    """Predict one mix given as a dict of the 8 inputs."""
    return float(predict_table(pd.DataFrame([values]))[config.PREDICTION].iloc[0])
