"""Command-line interface.

Five commands, each with a small number of options:

    python -m chaosmind list-tasks
    python -m chaosmind run-task --task dev-easy-00 --budget-level medium
    python -m chaosmind run --splits dev,eval --replicates 20
    python -m chaosmind report --results experiments/phase1/run-XXXX
    python -m chaosmind order-bias --splits dev,eval --replicates 30

Nothing here needs a network connection, a GPU, an API key or a language model.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from chaosmind.benchmark.generator import (
    DEFAULT_DELTA,
    budget_for,
    build_benchmark,
    task_cost_summary,
)
from chaosmind.evaluation.benchmark_runner import (
    ALL_POLICIES,
    BenchmarkSpec,
    run_benchmark,
)
from chaosmind.evaluation.metrics import record_from_episode
from chaosmind.evaluation.order_bias import run_order_bias_study
from chaosmind.experiments.runner import run_episode
from chaosmind.policies import PREREGISTERED_POLICIES, build_policy
from chaosmind.reporting.report import write_report
from chaosmind.reproducibility.seeding import derive_seed


def _split_list(value: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in value.split(",") if part.strip())


def _load_tasks(splits: Sequence[str]):
    benchmark = build_benchmark()
    tasks = {}
    for split in splits:
        if split not in benchmark:
            raise ValueError(f"unknown split {split!r}; known splits: {sorted(benchmark)}")
        for task in benchmark[split]:
            tasks[task.task_id] = task
    return tasks


def cmd_list_tasks(args: argparse.Namespace) -> int:
    tasks = _load_tasks(_split_list(args.splits))
    rows = []
    for task in sorted(tasks.values(), key=lambda item: item.task_id):
        costs = task_cost_summary(task)
        rows.append(
            {
                "task_id": task.task_id,
                "split": task.split,
                "family": task.family,
                "hypotheses": len(task.view.hypotheses),
                "experiments": len(task.view.experiments),
                "noise": task.config.noise,
                "cost_spread": round(costs["max_cost"] / max(costs["min_cost"], 1e-9), 2),
                "budget_medium": budget_for(task, "medium"),
            }
        )
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    header = f"{'task_id':28} {'split':6} {'family':18} {'H':>3} {'E':>3} {'noise':>6} {'spread':>7} {'B_med':>7}"
    print(header)
    print("-" * len(header))
    for row in rows:
        print(
            f"{row['task_id']:28} {row['split']:6} {row['family']:18} "
            f"{row['hypotheses']:3d} {row['experiments']:3d} {row['noise']:6.2f} "
            f"{row['cost_spread']:7.2f} {row['budget_medium']:7.2f}"
        )
    print(f"\n{len(rows)} tasks.")
    return 0


def cmd_run_task(args: argparse.Namespace) -> int:
    tasks = _load_tasks(_split_list(args.splits))
    if args.task not in tasks:
        print(f"unknown task {args.task!r}; try `python -m chaosmind list-tasks`", file=sys.stderr)
        return 2
    task = tasks[args.task]
    budget = budget_for(task, args.budget_level)
    policies = (args.policy,) if args.policy else PREREGISTERED_POLICIES
    results = []
    for policy_name in policies:
        seed = derive_seed(task.seed, task.task_id, policy_name, args.budget_level, args.seed)
        episode = run_episode(
            task,
            build_policy(policy_name),
            budget=budget,
            delta=args.delta,
            seed=seed,
            budget_level=args.budget_level,
        )
        print(
            f"{policy_name:22} experiments={episode.n_experiments:2d} "
            f"cost={episode.total_experiment_cost:6.2f}/{budget:.2f} "
            f"stop={episode.stop_reason:14} "
            f"diagnosis={episode.final_diagnosis} correct={episode.correct} "
            f"posterior_on_truth={episode.posterior_on_truth:.3f} "
            f"selection_ms={1000.0 * episode.total_selection_seconds:.2f}"
        )
        print(f"    sequence: {' -> '.join(episode.experiment_ids) or '(none)'}")
        print(f"    outcomes: {' -> '.join(episode.outcomes) or '(none)'}")
        results.append(record_from_episode("single-task", task, episode))
    if args.json:
        payload = [record.to_row() for record in results]
        print(json.dumps(payload, indent=2, default=str))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    spec = BenchmarkSpec(
        splits=_split_list(args.splits),
        policies=_split_list(args.policies) or ALL_POLICIES,
        budget_levels=_split_list(args.budgets),
        replicates=args.replicates,
        delta=args.delta,
        max_steps=args.max_steps,
    )
    outdir = Path(args.out)
    if args.run_id:
        outdir = outdir / args.run_id
    print(f"Running benchmark: {spec.replicates} replicates, splits {spec.splits}")
    result = run_benchmark(spec, outdir=outdir, run_id=args.run_id, progress=print)
    print(f"\nWrote results to {outdir}")
    print(
        f"{len(result.records)} runs, "
        f"{sum(1 for record in result.records if record.error)} errors, "
        f"{result.duration_seconds:.1f} s wall clock"
    )
    print(
        "Next: python -m chaosmind report --results "
        f"{outdir.as_posix()} --out {outdir.as_posix()}/report.md"
    )
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    results = Path(args.results)
    summary_path = results / "summary.json"
    if not summary_path.exists():
        print(f"no summary.json in {results}", file=sys.stderr)
        return 2
    out = Path(args.out) if args.out else results / "report.md"
    path = write_report(summary_path, out)
    print(f"Wrote {path}")
    return 0


def cmd_order_bias(args: argparse.Namespace) -> int:
    outdir = Path(args.out)
    if args.run_id:
        outdir = outdir / args.run_id
    print(
        "Running Phase 1.1 order-bias study (exploratory): "
        f"{args.replicates} replicates, splits {args.splits}"
    )
    result, analysis = run_order_bias_study(
        outdir=outdir,
        run_id=args.run_id,
        splits=_split_list(args.splits),
        budget_levels=_split_list(args.budgets),
        replicates=args.replicates,
        delta=args.delta,
        progress=print,
    )
    print(f"\nWrote results to {outdir}")
    print(
        f"{len(result.records)} runs, "
        f"{sum(1 for record in result.records if record.error)} errors, "
        f"{result.duration_seconds:.1f} s wall clock"
    )
    for comparison in analysis["primary"]["scripted_vs_shuffled"]:
        print(
            f"  {comparison['split']}/{comparison['budget_level']}: scripted vs shuffled "
            f"BCCT diff {comparison['mean_diff']:+.3f} "
            f"[{comparison['ci_lower']:+.3f}, {comparison['ci_upper']:+.3f}]"
        )
    print(f"Report: {outdir.as_posix()}/order_bias.md")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chaosmind",
        description="Synthetic software-diagnosis benchmark for experiment selection.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list-tasks", help="List the benchmark tasks.")
    list_parser.add_argument("--splits", default="dev,eval")
    list_parser.add_argument("--json", action="store_true")
    list_parser.set_defaults(func=cmd_list_tasks)

    task_parser = subparsers.add_parser("run-task", help="Run one task with several policies.")
    task_parser.add_argument("--task", required=True)
    task_parser.add_argument("--splits", default="dev,eval")
    task_parser.add_argument("--budget-level", default="medium", choices=("low", "medium", "high"))
    task_parser.add_argument("--policy", default=None, help="Run a single policy only.")
    task_parser.add_argument("--seed", type=int, default=0, help="Replicate index, not a raw seed.")
    task_parser.add_argument("--delta", type=float, default=DEFAULT_DELTA)
    task_parser.add_argument("--json", action="store_true")
    task_parser.set_defaults(func=cmd_run_task)

    run_parser = subparsers.add_parser("run", help="Run the full benchmark.")
    run_parser.add_argument("--splits", default="dev,eval")
    run_parser.add_argument("--policies", default="")
    run_parser.add_argument("--budgets", default="low,medium,high")
    run_parser.add_argument("--replicates", type=int, default=20)
    run_parser.add_argument("--delta", type=float, default=DEFAULT_DELTA)
    run_parser.add_argument("--max-steps", type=int, default=40)
    run_parser.add_argument("--out", default="experiments/phase1")
    run_parser.add_argument("--run-id", default=None)
    run_parser.set_defaults(func=cmd_run)

    report_parser = subparsers.add_parser("report", help="Build a Markdown report.")
    report_parser.add_argument("--results", required=True)
    report_parser.add_argument("--out", default=None)
    report_parser.set_defaults(func=cmd_report)

    bias_parser = subparsers.add_parser(
        "order-bias",
        help="Exploratory follow-up: declared versus shuffled scripted order.",
    )
    bias_parser.add_argument("--splits", default="dev,eval")
    bias_parser.add_argument("--budgets", default="low,medium,high")
    bias_parser.add_argument("--replicates", type=int, default=30)
    bias_parser.add_argument("--delta", type=float, default=DEFAULT_DELTA)
    bias_parser.add_argument("--out", default="experiments/phase1_1")
    bias_parser.add_argument("--run-id", default=None)
    bias_parser.set_defaults(func=cmd_order_bias)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
