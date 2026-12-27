"""Activation functions, indexed by the codes stored in the seting files."""
import numpy as np


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def leaky_relu(x):
    return np.where(x > 0, x, 0.01 * x)


def elu(x):
    return np.where(x > 0, x, np.exp(x) - 1.0)


def selu(x):
    # The training notebook calls SELU with alpha = 0.01; keep it for identical results.
    return np.where(x > 0, 1.05070 * x, 1.05070 * 0.01 * (np.exp(x) - 1.0))


ACTIVATIONS = {
    0: sigmoid,
    1: lambda x: x,
    2: np.tanh,
    3: lambda x: np.maximum(0, x),
    4: leaky_relu,
    5: elu,
    6: lambda x: x * sigmoid(x),  # swish
    7: selu,
}
