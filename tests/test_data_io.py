import numpy as np
import pytest

from concrete_strength import config, predict_table
from concrete_strength.data_io import read_table, save_table, validate


@pytest.mark.parametrize("name", ["mixes.csv", "mixes.xlsx"])
def test_file_prediction(tmp_path, inputs, expected, name):
    result = predict_table(read_table(save_table(inputs, tmp_path / name)))
    np.testing.assert_allclose(result[config.PREDICTION], expected[config.TARGET],
                               rtol=0, atol=1e-3)


def test_semicolon_csv(tmp_path, inputs):
    path = tmp_path / "mixes.csv"
    inputs.to_csv(path, index=False, sep=";", decimal=",")
    np.testing.assert_allclose(read_table(path)["water"], inputs["water"])


def test_column_names_ignore_case(inputs):
    assert set(config.FEATURES) <= set(validate(inputs.rename(columns=str.upper)).columns)


def test_missing_column(inputs):
    with pytest.raises(ValueError, match="Missing columns"):
        validate(inputs.drop(columns="water"))


@pytest.mark.parametrize("bad", ["abc", -1, None])
def test_invalid_value(inputs, bad):
    df = inputs.astype(object)
    df.loc[df.index[0], "water"] = bad
    with pytest.raises(ValueError, match="rows"):
        validate(df)


def test_unsupported_format(tmp_path):
    path = tmp_path / "mixes.txt"
    path.write_text("x")
    with pytest.raises(ValueError, match="Unsupported"):
        read_table(path)
