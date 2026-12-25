import numpy as np
import pytest

from concrete_strength.evaluation import metrics, robustness, verdict


def test_metrics():
    m = metrics([10, 20, 30], [12, 18, 30])
    assert m["MAE_MPa"] == pytest.approx(4 / 3)
    assert m["bias_MPa"] == pytest.approx(0)
    assert m["R2"] == pytest.approx(1 - 8 / 200)


@pytest.mark.parametrize("n, error, code", [
    (30, 1.0, "usable"), (30, 8.0, "not_usable"), (10, 1.0, "inconclusive")])
def test_verdict(n, error, code):
    y = np.linspace(20, 60, n)
    assert verdict(y, y + error).code == code


def test_no_noise_no_change(inputs):
    out = robustness(inputs, sigmas=(0,), n_rep=1)
    assert out["max_change_MPa"].iloc[0] == pytest.approx(0)
