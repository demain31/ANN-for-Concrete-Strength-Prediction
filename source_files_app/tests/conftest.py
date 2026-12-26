import pandas as pd
import pytest

from concrete_strength import config


@pytest.fixture(scope="session")
def inputs():
    """First 20 rows of the external test set."""
    return pd.read_csv(config.ROOT / "data" / "test_dataset" / "external_test.csv").head(20)


@pytest.fixture(scope="session")
def expected():
    """First 20 predictions of the original notebook."""
    return pd.read_csv(config.ROOT / "notebooks" / "output" / "submission.csv").head(20)
