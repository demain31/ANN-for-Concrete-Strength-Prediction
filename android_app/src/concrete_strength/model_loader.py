"""Load the settings, weights, masks and scalers of each fold."""
from functools import lru_cache

import json
import numpy as np

from . import config
from .scaler import YeoJohnson


def read_setting(path):
    """Return the layer sizes and the activation code of every neuron."""
    t = path.read_text().split()
    n_hidden = int(t[2])
    sizes = [int(v) for v in t[3:n_hidden + 5]]
    pos = n_hidden + 5
    n_blocks, n_out = int(t[pos]), int(t[pos + 1])
    out_sizes = [int(v) for v in t[pos + 2:pos + 2 + n_out]]
    pos += 2 + n_out
    n_types = int(t[pos])
    pos += 1 + (n_blocks + n_out) * n_types + 18 + n_hidden * n_blocks + n_out
    codes = []
    for n in sizes[1:-1]:
        block = int(round(n / n_blocks))
        repeats = [block] * (n_blocks - 1) + [n - block * (n_blocks - 1)]
        codes.append(np.repeat([int(v) for v in t[pos:pos + n_blocks]], repeats))
        pos += n_blocks
    codes.append(np.repeat([int(v) for v in t[pos:pos + n_out]], out_sizes))
    return sizes, codes


def load_fold(k):
    sizes, codes = read_setting(config.MODEL_DIR / f"seting_kfold_{k}.txt")
    weights = np.load(config.MODEL_DIR / f"w_kfold_{k}.npy")
    mask = np.load(config.MODEL_DIR / f"01table_kfold_{k}.npy")
    layers, i = [], 0
    for n_in, n_out, layer_codes in zip(sizes[:-1], sizes[1:], codes):
        n = n_in * n_out
        w = (weights[i:i + n] * mask[i:i + n]).reshape(n_in, n_out)
        layers.append((w, weights[i + n:i + n + n_out], layer_codes))
        i += n + n_out
    if i != weights.size:
        raise ValueError(f"Fold {k}: weights do not match the setting file")
    scalers = json.loads((config.SCALER_DIR / "scalers.json").read_text())
    return {
        "layers": layers,
        "x_scaler": YeoJohnson(scalers["x"][k]),
        "y_scaler": YeoJohnson(scalers["y"][k]),
    }


@lru_cache(maxsize=1)
def load_models():
    """Load the 10 folds once."""
    return tuple(load_fold(k) for k in range(config.N_FOLDS))
