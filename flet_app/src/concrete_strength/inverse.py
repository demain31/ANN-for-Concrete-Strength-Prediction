"""Mix design: backpropagate the strength error through the frozen networks to the inputs.

Weights, biases and activations are never changed; only the quantities are updated.
"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from . import config
from .activations import ACTIVATIONS
from .features import add_features
from .model_loader import load_models

# Typical specific gravities (kg/m3). Replace them with the values of your materials.
DENSITY = np.array([3150, 2900, 2300, 1000, 1100, 2650, 2600], float)
AIR = 0.02                     # assumed entrapped air (volume fraction)
WB_MIN, WB_MAX = 0.27, 0.90    # water/binder ratio, close to the training data
H = 1e-5                       # step of the numerical derivatives


def _activate(z, codes):
    out, slope = np.empty_like(z), np.empty_like(z)
    for code in np.unique(codes):
        f, c = ACTIVATIONS[code], codes == code
        out[:, c] = f(z[:, c])
        slope[:, c] = (f(z[:, c] + H) - f(z[:, c] - H)) / (2 * H)
    return out, slope


def strength_and_gradient(dosages, age):
    """Average prediction and its derivative with respect to the 7 dosages."""
    def features(values):
        return add_features(pd.DataFrame(values, columns=config.DOSAGES).assign(age=age))

    X = features(dosages)
    jacobian = np.stack([(features(dosages + H * e) - features(dosages - H * e)).to_numpy()
                         / (2 * H) for e in np.eye(7)], axis=1)  # rows x dosages x features
    total, gradient = np.zeros(len(X)), np.zeros_like(dosages)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="X does not have valid feature names")
        for model in load_models():
            scaler = model["x_scaler"]
            names = list(scaler.feature_names_in_)
            raw = X[names]
            a, cache = scaler.transform(raw), []
            for weights, bias, codes in model["layers"]:  # forward pass
                a, slope = _activate(a @ weights + bias, codes)
                cache.append((weights, slope))
            back = np.ones_like(a)
            for weights, slope in reversed(cache):        # backward pass
                back = (back * slope) @ weights.T
            x_slope = (scaler.transform(raw + H) - scaler.transform(raw - H)) / (2 * H)
            y = model["y_scaler"]
            y_slope = (y.inverse_transform(a + H) - y.inverse_transform(a - H)) / (2 * H)
            total += y.inverse_transform(a).ravel()
            order = [X.columns.get_loc(n) for n in names]
            gradient += np.einsum("ik,ijk->ij", back * x_slope * y_slope,
                                  jacobian[:, :, order])
    count = len(load_models())
    return total / count, gradient / count


def design_mix(age, target, volume=1.0, cement=None, starts=12, steps=400):
    """Return up to 3 mixes (kg for `volume` m3). `cement` is in kg for that volume."""
    low, high = np.array([config.TRAINING_RANGES[n] for n in config.DOSAGES]).T
    if not 1 <= age <= 365:
        raise ValueError("Age must be between 1 and 365 days.")
    if target <= 0 or volume <= 0:
        raise ValueError("Strength and volume must be greater than 0.")
    fixed = None if cement is None else cement / volume
    if fixed is not None and not low[0] <= fixed <= high[0]:
        raise ValueError(f"Cement must be between {low[0] * volume:g} and "
                         f"{high[0] * volume:g} kg for this volume.")
    # Start from real mixes with a similar strength and age.
    ref = pd.read_csv(Path(__file__).with_name("reference_mixes.csv"))
    distance = ((ref[config.TARGET] - target).abs() / 5
                + (np.log(ref["age"]) - np.log(age)).abs())
    if fixed is not None:
        distance += (ref["cement"] - fixed).abs() / 50
    first = ref.loc[distance.nsmallest(starts).index, config.DOSAGES].to_numpy(float)
    free = np.ones(7)
    if fixed is not None:
        first[:, 0], free[0] = fixed, 0
    span = high - low
    x, m, v = first.copy(), 0.0, 0.0
    for step in range(1, steps + 1):
        strength, grad = strength_and_gradient(x, age)
        grad = grad * ((strength - target) / 4)[:, None]
        volume_error = (x / DENSITY).sum(axis=1) + AIR - 1
        grad += 800 * volume_error[:, None] / DENSITY
        binder = x[:, :3].sum(axis=1)
        wb = x[:, 3] / binder
        excess = 200 * (np.maximum(wb - WB_MAX, 0) - np.maximum(WB_MIN - wb, 0))
        grad[:, 3] += excess / binder
        grad[:, :3] -= (excess * wb / binder)[:, None]
        grad = grad * span + 0.1 * (x - first) / span  # stay near the real mix
        grad *= free
        m = 0.9 * m + 0.1 * grad
        v = 0.999 * v + 0.001 * grad ** 2
        move = (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.999 ** step)) + 1e-8)
        rate = 0.02 * (1 - 0.95 * step / steps)
        x = np.clip(x - rate * move * span, low, high)

    strength, _ = strength_and_gradient(x, age)
    litres = (x / DENSITY).sum(axis=1) + AIR
    wb = x[:, 3] / x[:, :3].sum(axis=1)
    valid = ((np.abs(strength - target) <= 1) & (np.abs(litres - 1) <= 0.02)
             & (wb >= WB_MIN - 0.01) & (wb <= WB_MAX + 0.01))
    chosen = []
    for i in np.argsort(np.abs(strength - target)):
        if valid[i] and all(np.abs((x[i] - x[j]) / span).max() > 0.08 for j in chosen):
            chosen.append(i)
    if not chosen:
        raise ValueError("No credible mix found. Change the strength, age or cement.")
    return [{"quantities": dict(zip(config.DOSAGES, x[i] * volume)),
             "strength": float(strength[i]), "wb": float(wb[i])} for i in chosen[:3]]
