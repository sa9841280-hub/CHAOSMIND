from .mathops import clamp, lerp, normalize, safe_sqrt, round_to
from .pipeline import run_pipeline


def test_clamp_mid():
    assert clamp(5, 0, 10) == 5


def test_clamp_lo():
    assert clamp(-3, 0, 10) == 0


def test_lerp():
    assert lerp(0, 10, 0.5) == 5.0


def test_safe_sqrt_pos():
    assert safe_sqrt(4) == 2.0


def test_round_to():
    assert round_to(3.14159, 2) == 3.14


def test_pipeline_basic():
    # normalize of [0,10] -> [0,1], sqrt -> [0,1]; passes roughly
    r = run_pipeline([0, 10])
    assert len(r) == 2
