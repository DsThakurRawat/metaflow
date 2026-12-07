import pytest

from metaflow.exception import MetaflowException
from metaflow.plugins.timeout_decorator import TimeoutDecorator


def _secs(**attributes):
    deco = TimeoutDecorator(attributes=attributes)
    deco.init()
    return deco.secs


@pytest.mark.parametrize(
    "attributes, expected",
    [
        ({"seconds": 30}, 30),
        ({"hours": 1, "minutes": 1, "seconds": 1}, 3661),
        ({"hours": 0.5}, 1800),
        ({"minutes": 1.5}, 90),
        ({"hours": 0.5, "minutes": 1.5, "seconds": 2.5}, 1892),
        # --with timeout:hours=0.5 delivers strings
        ({"hours": "0.5"}, 1800),
        ({"minutes": "2", "seconds": "3"}, 123),
    ],
)
def test_duration_is_scaled_before_truncating(attributes, expected):
    assert _secs(**attributes) == expected


@pytest.mark.parametrize(
    "attributes",
    [
        {"seconds": -5},
        {"minutes": -1},
        {"hours": -0.5},
        {"hours": 1, "seconds": -30},
        {"seconds": "-5"},
        {"seconds": "abc"},
        {"seconds": float("nan")},
        {"seconds": float("inf")},
        {"seconds": None},
    ],
)
def test_invalid_duration_is_rejected(attributes):
    with pytest.raises(MetaflowException, match="non-negative number"):
        _secs(**attributes)


def test_zero_duration_still_asks_for_a_duration():
    deco = TimeoutDecorator(attributes={})
    deco.init()
    assert deco.secs == 0
    with pytest.raises(MetaflowException, match="Specify a duration"):
        deco.step_init(None, None, "start", [], None, None, print)
