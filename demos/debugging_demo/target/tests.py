"""Tests for the target project."""

from .calc import add, subtract, multiply, divide, compute
from .stats import mean, median, total
from .pipeline import run


def test_add():
    assert add(2, 3) == 5


def test_subtract():
    assert subtract(5, 2) == 3


def test_multiply():
    assert multiply(4, 3) == 12


def test_divide():
    assert divide(10, 2) == 5
    assert divide(10, 0) == 0  # documents buggy behavior (passes)


def test_compute_add():
    assert compute(("add", 1, 2)) == 3


def test_mean():
    assert mean([1, 2, 3, 4]) == 2.5  # fails due to D2


def test_median():
    assert median([1, 2, 3, 4, 5]) == 3


def test_total():
    assert total([1, 2, 3]) == 6


def test_pipeline():
    # items [1,2,3] -> compute mul*2 -> [2,4,6] -> total should be 12
    # buggy uses mean -> 4.0
    assert run([1, 2, 3]) == 12  # fails due to D3


def test_divide_zero_documented():
    # this test passes; documents that zero division is swallowed
    assert divide(5, 0) == 0
