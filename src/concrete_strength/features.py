"""Feature engineering, identical to training."""
import numpy as np

from . import config


def add_features(df):
    X = df[config.FEATURES].astype(float).copy()
    eps = 1e-6
    binder = X["cement"] + X["slag"] + X["flyash"]
    X["w_b_ratio"] = X["water"] / (binder + eps)
    X["log_age"] = np.log1p(X["age"])
    X["cement_age"] = X["cement"] * X["log_age"]
    X["binder_richness"] = binder / (X["fineaggregate"] + X["coarseaggregate"] + eps)
    return X.drop(columns="age")
