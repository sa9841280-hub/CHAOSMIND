from .machine import transition, is_terminal, retry_count, VALID
from .workflow import run_workflow, rollback


def test_transition_valid():
    assert transition("idle", "start") == "running"  # fails: returns "start"


def test_is_terminal():
    assert is_terminal("stopped") is True


def test_retry_count():
    assert retry_count(3) == 2  # fails: returns 3


def test_run_workflow():
    calls = []
    def s1(): calls.append(1); return 1
    def s2(): calls.append(2); return 2
    assert run_workflow([s1, s2], 0) == [1, 2]  # fails on retry path only


def test_rollback():
    assert rollback([1, 2, 3], 1) == [1, 2]
