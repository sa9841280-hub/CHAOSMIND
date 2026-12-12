# Phase 2.1 — Feasibility pilot: results and blocker

Status: **pilot not executed.** The benchmark data was fetched and verified read-only; no test was
run. The blocker is the absence of an isolated Linux environment on this machine, and the rule that
third-party repository code must not run on the host.

Date: 2026-12-12. Machine: the project owner's Windows 11 HP Victus laptop.

---

## 1. Outcome in one paragraph

The protocol was audited and corrected (see
[PHASE_2_1_PROTOCOL_AUDIT.md](PHASE_2_1_PROTOCOL_AUDIT.md)). The pinned Defects4J source was cloned
and checked against the protocol. **No Defects4J command was executed**, because there is no
container runtime and no WSL distribution on this machine, the session has no administrator rights,
and installing one is a system change that needs the owner's approval and probably a reboot. Running
the project's Ant build on the host would break the security rule, so the pilot stopped at that
boundary.

---

## 2. Environment verification

Commands and their output, run from Git Bash:

```
$ docker --version
/bin/bash: line 1: docker: command not found

$ wsl.exe -l -v
The Windows Subsystem for Linux is not installed.

$ powershell ... IsInRole(Administrator)
False

$ systeminfo | grep -i "Total Physical Memory"
Total Physical Memory:  24,208 MB

$ powershell 'Get-PSDrive C'          # FreeGB
FreeGB : 91.9

$ ls "/c/Program Files" | grep -i -E "docker|virtualbox|vmware"
(nothing)

$ systeminfo | grep -i "Hyper-V Requirements"
A hypervisor has been detected.
```

| Item | Value |
| --- | --- |
| OS | Windows 11 Home Single Language |
| Model | Victus by HP Gaming Laptop 15-fa2xxx |
| RAM | 24,208 MB (24 GB) |
| Free disk on C: | 91.9 GB |
| Virtualisation | Hypervisor present (VBS running) |
| Container runtime | **None** (no Docker, no Podman) |
| Linux subsystem | **None** (no WSL distribution) |
| Virtual machine software | **None** (no VirtualBox, no VMware) |
| Administrator session | **No** |
| Java on host | **None** (`java` not found) |
| Python | 3.12.10 |
| Security software present | Avast, McAfee (may slow JVM and file I/O; unverified) |

Conclusion: the hardware is sufficient. The software environment is not.

## 3. Why the pilot stopped

1. The protocol forbids executing third-party repository code on the host. Defects4J needs to run a
   project's Ant build and its JUnit tests. That is third-party code execution.
2. There is no container runtime, no WSL, and no VM. Windows Sandbox is not available on Windows 11
   Home.
3. Installing WSL2 and a container runtime needs administrator rights and probably a reboot. The
   session has neither rights nor permission to change system settings without the owner's approval.
4. Cloning and reading source is not execution, so the dataset checks in §4 were done.

This is a blocker, not a result. Nothing in §4 is evidence about running tests.

## 4. What was verified without execution

### 4.1 Framework source

```
git clone --depth 1 --branch v3.0.1 https://github.com/rjust/defects4j.git
git rev-parse HEAD   -> 6d54320e0db5a357f9ab38a8e4d2e5aead7e1c09
git describe --tags  -> v3.0.1
du -sh               -> 343 MB
```

The clone size is the framework only. Project repositories are downloaded separately by
`defects4j init`, and that size is **unmeasured**.

### 4.2 Bug counts and metadata

Read from `framework/projects/<P>/active-bugs.csv`:

| Project | Active bugs | Metadata size | `active-bugs.csv` sha256 (first 16) |
| --- | ---: | ---: | --- |
| Lang | 61 | 6.8 MB | `a858ce1634bbc89d` |
| Time | 26 | 3.8 MB | `2ccda80e99baa4eb` |
| Math | 106 | 3.9 MB | `554606711c6466f4` |
| Chart | 26 | 16 MB | `fea0a6c1375f6fdc` |
| **Total** | **219** | 30.5 MB | |

Present for every project: `trigger_tests/<bug>`, `modified_classes/<bug>.src`,
`failing_tests/<revision>`, `relevant_tests/<bug>`, `loaded_classes/<bug>.test`, `patches/`.

Sample trigger record (`Lang`, bug 1): `--- org.apache.commons.lang3.math.NumberUtilsTest::TestLang747`
followed by the exception. Sample modified class: `org.apache.commons.lang3.math.NumberUtils`. This
confirms that the truth used by the primary metric is available before any test runs, which is what
the leakage controls assume.

### 4.3 Stratified selection rule, computed

The rule in the revised protocol was applied to the four projects: rank by
`sha256("20261212|<project>|<bug_id>")`, take the quota. Parsing and ranking 219 rows took **1.8 ms**.

Provisional, **pre-gate** lists (they become final only after the reproduction gate):

| Project | Quota | Selected bug ids |
| --- | ---: | --- |
| Lang (dev) | 10 | 63, 28, 8, 53, 40, 4, 21, 42, 61, 23 |
| Time (dev) | 6 | 5, 6, 11, 3, 14, 4 |
| Math (eval) | 16 | 7, 56, 6, 18, 66, 37, 55, 36, 87, 35, 48, 3, 88, 68, 42, 82 |
| Chart (eval) | 8 | 25, 4, 1, 12, 23, 3, 5, 6 |

No bug outcome was inspected. The ranking depends only on the project id and the bug id.

---

## 5. What the pilot still has to measure

Every item below is **unmeasured**. None of it can be inferred from the source.

| Item | How the pilot will measure it |
| --- | --- |
| Trigger behaviour on both revisions | Run the trigger test on `<id>b` and `<id>f`; compare to `trigger_tests/<id>` |
| Setup time per bug | Wall-clock around checkout plus compile, three bugs |
| Experiment time | Wall-clock per class, fresh process, three classes per bug |
| Fixed-overhead share | Same class run twice: once from a warm checkout, once after a re-checkout |
| Peak memory | `docker stats` during a class run |
| Disk use | `du -sh` of the image and of three checkouts |
| Repeatability | Same bug and class run three times; failure lists must be identical |
| Isolation | Run with `--network none`; confirm no outbound connection and no host write |
| Ant target validity | Five methods: auxiliary target vs `d4j test -t` must agree |

Planned commands, **not run**:

```bash
# one-time, needs administrator and probably a reboot
wsl --install -d Ubuntu-22.04
winget install -e --id Docker.DockerDesktop

# build (network allowed here only)
docker build -t chaosmind/d4j:3.0.1 benchmarks/phase2/docker

# pilot: three development bugs, no network, no host mount except a read-only harness
MSYS2_ARG_CONV_EXCL='*' docker run --rm --network none --read-only \
  --tmpfs /work:rw,size=4g --memory=4g --cpus=2 --pids-limit 512 \
  -v "$PWD/benchmarks/phase2:/harness:ro" \
  chaosmind/d4j:3.0.1 bash -lc \
  '/harness/scripts/pilot.sh Lang 1 3'
```

Three development bugs (Lang and Time), three classes each, one repeat each. No evaluation bug. No
1,200-episode study.

## 6. Security assessment of the plan

- The image build is the only step with network access. It fetches the pinned framework, the pinned
  project revisions and the Maven caches.
- The pilot runs with `--network none`, so benchmark code cannot reach the network, an API or a
  credential store.
- No host directory is writable from the container. The harness is mounted read-only.
- No host home directory, no SSH agent, no Docker socket.
- The checkout lives on `tmpfs` and disappears with the container.
- Remaining risks: a container escape through the runtime (accepted risk of any container);
  test code that writes outside `/work` (blocked by `--read-only`); high CPU use during a long
  build (bounded by `--cpus`).
- Antivirus on the host can slow file I/O. If runtimes look inflated, the pilot is repeated with the
  project folder excluded from scanning, and that change is recorded.

## 7. Decision

**B — needs another protocol revision.**

The protocol has now been revised: unit, budget split, stratified selection and model checks. What
remains is not a design question but an environment gate:

1. Install WSL2 and a container runtime (owner approval, administrator rights, reboot).
2. Run the container pre-flight and the five-method validation gate.
3. Run the three-bug pilot and fill §5.

A is not justified: no test has been executed, so nothing is known about overhead, repeatability or
isolation on this machine. C is not justified: the benchmark is free, MIT-licensed, open, and the
hardware fits. The gap is one container runtime.
