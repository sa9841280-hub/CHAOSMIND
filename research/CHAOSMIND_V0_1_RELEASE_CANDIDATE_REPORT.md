# CHAOSMIND v0.1 Release Candidate Report

Date: 2026-12-12. Scope: repository preparation only. No commit, push, reset,
clean, or deletion of existing work was performed.

## 1. License status

- Decision: **Apache License, Version 2.0** (approved by the project owner).
- Added `LICENSE` with the official Apache License 2.0 text.
- Copyright notice: `Copyright 2026 Austin Sakthivel`. The owner has
  confirmed this as the copyright holder. The single contributor in the git
  history (`austin`) is the project owner.
- `pyproject.toml` now points `license` at `LICENSE` instead of
  "No license chosen yet".
- Updated license statements in `README.md`, `CONTRIBUTING.md` and
  `ROADMAP.md`.
- Third-party dependency check: the project uses the Python standard library
  only. `pyproject.toml` declares no dependencies and no `[dev]` extra.
  No third-party code is vendored in `src/`, `tests/` or `demos/`.
- Source header check: no existing file carried a copyright or license
  header, so there are no conflicting per-file license claims to reconcile.
- Contribution history check: all 16 commits are authored by a single
  contributor (austin); no co-authors or external
  contributions appear in history. No contributor consent beyond the owner's
  is required.
- Files that cannot safely be included under the project license: none
  identified. The experiment JSON/CSV artifacts under `experiments/` are
  generated results, not third-party code, and are covered by the same
  license.
- Remaining license note: `SECURITY.md` and historical research reports
  still mention the earlier "no license chosen" state in past-tense context;
  these are historical records and were not rewritten.

## 2. Defects4J path resolution

- Inspected `tests/test_reference_map.py`.
- Removed the hard-coded developer path
  a local Defects4J Lang-63 checkout (path redacted).
- The test now reads the optional location from the environment variable
  `CHAOSMIND_DEFECTS4J_DIR`.
- When the variable is unset or points at a missing directory, both tests in
  `TestReferenceMap` skip with a clear message:
  `optional: set CHAOSMIND_DEFECTS4J_DIR to a Defects4J Lang-63 checkout`.
- When the variable points at a valid checkout, the original assertions run
  unchanged.
- The normal test suite therefore passes on a machine without Defects4J; the
  two reference-map tests are reported as skipped, not as passed.
- No test assertion was weakened or removed.

## 3. Test results

- Command: `PYTHONPATH=src python -m unittest discover -s tests -t .`
- Without Defects4J: 194 tests collected, 192 pass, 2 skip, 0 fail.
- With `CHAOSMIND_DEFECTS4J_DIR` set to a Lang-63 checkout: 194 tests
  collected, 194 pass, 0 skip, 0 fail.
- Subset command
  `PYTHONPATH=src python -m unittest tests.test_evidence_v2 -v`: passes.
- Optional external integration tests are clearly marked as skipped when
  their dependency is absent; they never report success without running.

## 4. CI status

- File: `.github/workflows/tests.yml`.
- Triggers: push and pull request to `main`.
- Runner: `ubuntu-latest`.
- Matrix: Python 3.10 and 3.12, matching `requires-python = ">=3.10"`.
- Command: `PYTHONPATH=src python -m unittest discover -s tests -t .`.
- No secrets, no paid services, no external API credentials, no network
  beyond checkout and Python setup.
- YAML could not be parsed with a YAML library locally because PyYAML is not
  installed (and the project intentionally has no third-party dependencies).
  The file was reviewed by eye and matches the command that passes locally.
- The workflow should be confirmed green on the first push.

## 5. Fresh-checkout reproducibility

- Verified with a temporary git worktree at baseline commit `e83e327`
  (Phase 2.9), then removed the worktree:
  - `PYTHONPATH=src python -m unittest discover -s tests -t .` ran 171 tests,
    all pass.
  - `python -m chaosmind list-tasks`, `run-task --task dev-balanced-00` and
    `run --splits dev --replicates 5` all completed.
- Current working tree (release candidate) verification:
  - Full suite: 194 tests collected; 192 pass + 2 optional skips without
    Defects4J; 194 pass with Defects4J.
  - Debugging demo commands `diagnose.py`, `evaluate.py`, `discover.py`,
    `evaluate_discovery.py` all run and reproduce.
  - Generalization demo commands `harness.py` and `evaluate.py` all run and
    reproduce.
- A fresh clone of the committed history alone reproduces 171 tests plus the
  core benchmark, but not the Phase 2.10-2.12 work or the demos, because
  those files are still uncommitted. Full reproducibility requires
  committing the file set in section 6.

## 6. Exact final file list

Modified tracked files (26):

- `.gitignore`
- `ARCHITECTURE.md`
- `CONTRIBUTING.md`
- `README.md`
- `ROADMAP.md`
- `SECURITY.md`
- `architecture/DIAGNOSTIC_EVIDENCE_LAYER_V2_IMPLEMENTATION.md`
- `pyproject.toml`
- `src/chaosmind/evidence_v2/__init__.py`
- `src/chaosmind/evidence_v2/audit.py`
- `src/chaosmind/evidence_v2/collection.py`
- `src/chaosmind/evidence_v2/evidence.py`
- `src/chaosmind/evidence_v2/fusion.py`
- `src/chaosmind/evidence_v2/uncertainty.py`
- `src/chaosmind/evidence_v2/validation.py`
- `tests/test_evidence_v2.py`
- `tests/test_reference_map.py`
- `docs/EXPERIMENT_REPRODUCTION.md`
- `docs/GETTING_STARTED.md`
- `experiments/phase2/phase2_4/refmap_Lang-28.json`
- `experiments/phase2/phase2_4/refmap_Lang-63.json`
- `experiments/phase2/phase2_4/refmap_Time-5.json`
- `experiments/phase2/phase2_5/methodmap_Lang-28.json`
- `experiments/phase2/phase2_5/methodmap_Lang-63.json`
- `experiments/phase2/phase2_5/methodmap_Time-5.json`
- `research/PHASE_2_3_ENVIRONMENT_SETUP.md`

New files (45):

- `.github/workflows/tests.yml`
- `LICENSE`
- `demos/debugging_demo/DISCOVERY_REPORT.md`
- `demos/debugging_demo/REPORT.md`
- `demos/debugging_demo/diagnose.py`
- `demos/debugging_demo/discover.py`
- `demos/debugging_demo/evaluate.py`
- `demos/debugging_demo/evaluate_discovery.py`
- `demos/debugging_demo/ground_truth/defects.json`
- `demos/debugging_demo/target/__init__.py`
- `demos/debugging_demo/target/calc.py`
- `demos/debugging_demo/target/pipeline.py`
- `demos/debugging_demo/target/stats.py`
- `demos/debugging_demo/target/tests.py`
- `demos/generalization_demo/REPORT.md`
- `demos/generalization_demo/evaluate.py`
- `demos/generalization_demo/harness.py`
- `demos/generalization_demo/fixtures/dataproc/ground_truth/defects.json`
- `demos/generalization_demo/fixtures/dataproc/spec.py`
- `demos/generalization_demo/fixtures/dataproc/target/__init__.py`
- `demos/generalization_demo/fixtures/dataproc/target/aggregate.py`
- `demos/generalization_demo/fixtures/dataproc/target/pipeline.py`
- `demos/generalization_demo/fixtures/dataproc/target/tests.py`
- `demos/generalization_demo/fixtures/dataproc/target/transform.py`
- `demos/generalization_demo/fixtures/numerical/ground_truth/defects.json`
- `demos/generalization_demo/fixtures/numerical/spec.py`
- `demos/generalization_demo/fixtures/numerical/target/__init__.py`
- `demos/generalization_demo/fixtures/numerical/target/mathops.py`
- `demos/generalization_demo/fixtures/numerical/target/pipeline.py`
- `demos/generalization_demo/fixtures/numerical/target/tests.py`
- `demos/generalization_demo/fixtures/stateflow/ground_truth/defects.json`
- `demos/generalization_demo/fixtures/stateflow/spec.py`
- `demos/generalization_demo/fixtures/stateflow/target/__init__.py`
- `demos/generalization_demo/fixtures/stateflow/target/machine.py`
- `demos/generalization_demo/fixtures/stateflow/target/tests.py`
- `demos/generalization_demo/fixtures/stateflow/target/workflow.py`
- `research/CHAOSMIND_V0_1_RELEASE_CANDIDATE_REPORT.md`
- `research/CHAOSMIND_V0_1_FINAL_PUBLICATION_REVIEW.md`
- `research/CHAOSMIND_V0_1_RELEASE_PREPARATION.md`
- `research/CHAOSMIND_V0_1_TECHNICAL_REVIEW.md`
- `research/PHASE_2_10_INDEPENDENT_AUDIT.md`
- `research/PHASE_2_11_CORRECTIVE_ENGINEERING_PLAN.md`
- `research/PHASE_2_12_CORRECTIVE_IMPLEMENTATION_REPORT.md`
- `tests/fixtures/__init__.py`
- `tests/fixtures/evidence_v2_oracle.py`

Total: 71 files (26 modified + 45 new).

Files that must remain excluded (ignored):

- `**/__pycache__/` and `*.pyc`
- `demos/**/out/` (generated by the demos)
- `experiments/phase1/pilot-*/`
- Any local Defects4J checkout
- Editor, OS and virtualenv files

## 7. Remaining blockers

1. The repository has no CI history yet; the new workflow should be confirmed
   green on the first push.
2. Fresh-clone reproducibility of the full 194 tests and all demos depends on
   committing the file set in section 6. Until then, only 171 tests and the
   core prototype reproduce from `e83e327`.
3. Historical experiment artifacts under `experiments/` contain absolute local
   paths to a temporary Defects4J checkout and the git author email
   The git author email appears in commit metadata. These are known and
   were not rewritten; they are historical records, not required to run
   tests or demos.

## 8. Recommended commit message

```
Prepare CHAOSMIND v0.1 release candidate

Add Apache License 2.0, make the Defects4J reference-map test optional and
configurable via CHAOSMIND_DEFECTS4J_DIR, and add the GitHub Actions test
workflow.

Include the Phase 2.12 evidence layer v2 corrections, the debugging,
discovery and generalization demonstrations, the supporting test fixture, the
Phase 2.10-2.12 research reports, and the v0.1 technical and release
reports.

Update README, architecture, contributing, roadmap and security docs to
describe the implemented prototype, its license and its remaining limits.
Ignore generated demo output.

194 tests pass with the standard library only (192 plus 2 optional skips
without Defects4J; 194 with a Lang-63 checkout).

🤖 Generated with Codebuff
Co-Authored-By: Codebuff <noreply@codebuff.com>
```

## 9. Final decision

**A — Release candidate is ready for user-approved commit and push.**
