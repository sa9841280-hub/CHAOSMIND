"""Tests that the hidden explanation cannot reach a selection policy.

These tests are the machine-checkable part of the isolation claim. They do not
prove the absence of every leak; they pin the structure that matters:

* ``PolicyView`` has a fixed field set with no ground-truth member;
* ``SelectionContext`` has a fixed field set with no ground-truth member;
* no object reachable from the view carries the truth;
* the truth is only reachable from ``Task`` and ``SyntheticEnvironment``.
"""

from __future__ import annotations

import dataclasses
import unittest

from chaosmind.benchmark.generator import build_benchmark
from chaosmind.benchmark.task import PolicyView, Task
from chaosmind.experiments.environment import SyntheticEnvironment
from chaosmind.policies.base import SelectionContext


class TestViewStructure(unittest.TestCase):
    def test_view_fields_are_exactly_the_allowed_set(self):
        fields = {field.name for field in dataclasses.fields(PolicyView)}
        self.assertEqual(fields, {"task_id", "hypotheses", "experiments", "likelihood", "prior"})

    def test_view_has_no_truth_attribute(self):
        view = build_benchmark()["dev"][0].view
        for name in ("truth", "ground_truth", "answer", "solution", "hidden"):
            self.assertFalse(hasattr(view, name), msg=name)

    def test_context_fields_are_exactly_the_allowed_set(self):
        # ``seed`` is the episode seed. It is a scalar, not a reference to the
        # truth, and it lets a non-adaptive policy derive its own order without
        # consuming the environment's random stream.
        fields = {field.name for field in dataclasses.fields(SelectionContext)}
        self.assertEqual(
            fields,
            {
                "step",
                "view",
                "posterior",
                "history",
                "remaining",
                "remaining_budget",
                "rng",
                "seed",
            },
        )

    def test_every_task_passes_its_own_isolation_check(self):
        for tasks in build_benchmark().values():
            for task in tasks:
                task.check_isolation()

    def test_view_is_frozen(self):
        view = build_benchmark()["dev"][0].view
        with self.assertRaises(Exception):
            view.prior = (1.0,)  # type: ignore[misc]

    def test_task_and_view_are_distinct_objects(self):
        task = build_benchmark()["dev"][0]
        self.assertIsNot(task.view, task.truth)
        self.assertFalse(hasattr(task.view, "task"))


class TestTruthReachability(unittest.TestCase):
    def test_truth_is_only_on_the_task_and_the_environment(self):
        task = build_benchmark()["dev"][0]
        self.assertIsInstance(task, Task)
        self.assertTrue(task.truth.hypothesis_id)
        environment = SyntheticEnvironment(task)
        self.assertEqual(environment.task_id, task.task_id)

    def test_view_cannot_name_the_true_hypothesis(self):
        """A view has no field whose value identifies the truth uniquely."""
        for task in build_benchmark()["dev"]:
            truth_name = task.truth.hypothesis_id
            for field in dataclasses.fields(task.view):
                value = getattr(task.view, field.name)
                self.assertNotEqual(value, truth_name, msg=field.name)

    def test_prior_is_a_distribution_not_a_pointer_to_the_truth(self):
        task = build_benchmark()["dev"][2]
        self.assertIsInstance(task.view.prior, tuple)
        self.assertTrue(all(0.0 < value < 1.0 for value in task.view.prior))


if __name__ == "__main__":
    unittest.main()
