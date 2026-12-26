import numpy as np

from concrete_strength import config, predict, predict_one


def test_matches_submission(inputs, expected):
    assert (inputs["Row ID"].to_numpy() == expected["Row ID"].to_numpy()).all()
    np.testing.assert_allclose(predict(inputs), expected[config.TARGET], rtol=0, atol=1e-3)


def test_single_value(inputs, expected):
    values = inputs.iloc[0][config.FEATURES].to_dict()
    assert abs(predict_one(values) - expected[config.TARGET].iloc[0]) < 1e-3


def test_row_order_does_not_matter(inputs):
    np.testing.assert_allclose(predict(inputs.iloc[::-1]), predict(inputs)[::-1])
