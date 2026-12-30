"""Yeo-Johnson scaling in NumPy, with parameters exported from the training scalers."""
import numpy as np

EPS = np.spacing(1.0)


class YeoJohnson:
    def __init__(self, params):
        self.feature_names_in_ = params["features"]
        self.lambdas = np.array(params["lambdas"])
        standardized = params["mean"] is not None
        self.mean = np.array(params["mean"]) if standardized else 0.0
        self.scale = np.array(params["scale"]) if standardized else 1.0

    def transform(self, values):
        x = np.asarray(values, float)
        out = np.empty_like(x)
        for j, lam in enumerate(self.lambdas):
            pos = x[:, j] >= 0
            p, n = x[pos, j], x[~pos, j]
            out[pos, j] = np.log1p(p) if abs(lam) < EPS else (np.power(p + 1, lam) - 1) / lam
            out[~pos, j] = (-np.log1p(-n) if abs(lam - 2) <= EPS
                            else -(np.power(1 - n, 2 - lam) - 1) / (2 - lam))
        return (out - self.mean) / self.scale

    def inverse_transform(self, values):
        y = np.asarray(values, float) * self.scale + self.mean
        out = np.empty_like(y)
        for j, lam in enumerate(self.lambdas):
            pos = y[:, j] >= 0
            p, n = y[pos, j], y[~pos, j]
            out[pos, j] = np.expm1(p) if abs(lam) < EPS else np.power(p * lam + 1, 1 / lam) - 1
            out[~pos, j] = (1 - np.exp(-n) if abs(lam - 2) <= EPS
                            else 1 - np.power(1 - (2 - lam) * n, 1 / (2 - lam)))
        return out
