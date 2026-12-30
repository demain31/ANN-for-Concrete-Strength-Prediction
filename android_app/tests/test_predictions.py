from pathlib import Path

import numpy as np
import pandas as pd

from concrete_strength import config, predict_table

HERE = Path(__file__).parent


def test_matches_original_notebook():
    result = predict_table(pd.read_csv(HERE / "inputs.csv").head(20))
    expected = pd.read_csv(HERE / "expected.csv").head(20)
    np.testing.assert_allclose(result[config.PREDICTION], expected.iloc[:, -1], atol=1e-3)
