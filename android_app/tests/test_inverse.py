import pytest

from concrete_strength import predict_one
from concrete_strength.inverse import design_mix


@pytest.mark.parametrize("cement", [None, 300])
def test_design_reaches_target(cement):
    mix = design_mix(age=28, target=40, cement=cement)[0]
    assert abs(predict_one({**mix["quantities"], "age": 28}) - 40) <= 1
    if cement:
        assert mix["quantities"]["cement"] == pytest.approx(cement)
