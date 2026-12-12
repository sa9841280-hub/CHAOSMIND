from .transform import filter_nulls, map_field, group_by, flatten
from .aggregate import count_by, top_n
from .pipeline import process


def test_filter_nulls():
    assert filter_nulls([None, {"a":1}, ""]) == [{"a":1}]  # fails due to defect (keeps "")


def test_map_field():
    assert map_field([{"x":1}], "x", lambda v: v+1) == [{"x":2}]


def test_group_by():
    assert group_by([{"k":"a"},{"k":"b"},{"k":"a"}], "k") == {"a":[{"k":"a"},{"k":"a"}], "b":[{"k":"b"}]}


def test_flatten():
    assert flatten([[1,2],[3,[4]]]) == [1,2,3,4]


def test_count_by():
    assert count_by([{"k":"a"},{"k":"a"},{"k":"b"}], "k") == {"a":2, "b":1}


def test_top_n():
    assert top_n([5,1,3,2], 2) == [5,3]  # fails (returns 3)


def test_process():
    recs = [{"k":"a","v":1},{"k":"b","v":2}]
    assert process(recs, "k", 1) == [2]  # may fail
